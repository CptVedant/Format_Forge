"""OpenCL compression preparation with the Windows GPU driver and no SDK dependency."""

import ctypes as ct
import logging
import os
import struct
import zlib
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from threading import local

from PIL import Image, ImageOps, PngImagePlugin

from app.config.defaults import Settings
from app.core.validator import InputValidator

FORMATS = ("JPEG", "PNG", "WebP")
_logger = logging.getLogger(__name__)

# Each work item writes one pixel. Chroma samples cover a clipped 2x2 block.
_KERNEL = b"""
__kernel void prepare(__global const uchar4 *pixels, __global uchar *out,
                      int width, int height, int mode, int background) {
    int i = get_global_id(0);
    int x = i % width, y = i / width, n = width * height;
    uchar4 p = pixels[i];
    if (mode == 0) {
        // PNG Paeth predictor. Break ties in left, above, diagonal order.
        int start = y * (4 * width + 1);
        if (x == 0) out[start] = 4;
        int4 left = x ? convert_int4(pixels[i-1]) : (int4)(0);
        int4 above = y ? convert_int4(pixels[i-width]) : (int4)(0);
        int4 corner = x && y ? convert_int4(pixels[i-width-1]) : (int4)(0);
        int4 estimate = left + above - corner;
        uint4 dl = abs_diff(estimate, left);
        uint4 du = abs_diff(estimate, above);
        uint4 dc = abs_diff(estimate, corner);
        int4 prediction = select(corner, above, du <= dc);
        prediction = select(prediction, left, dl <= min(du, dc));
        vstore4(p - convert_uchar4(prediction), 0, out + start + 1 + 4*x);
    } else if (mode == 1) {
        // JPEG full-range BT.601, composited before the transform.
        int3 rgb = (convert_int3(p.xyz)*p.w + background*(255-p.w) + 127)/255;
        int r = rgb.x, g = rgb.y, b = rgb.z;
        out[i] = (19595*r + 38470*g + 7471*b + 32768) >> 16;
        out[n+i] = convert_uchar_sat(128 + ((-11059*r - 21709*g + 32768*b + 32768) >> 16));
        out[2*n+i] = convert_uchar_sat(128 + ((32768*r - 27439*g - 5329*b + 32768) >> 16));
    } else if (mode == 2) {
        // WebP limited-range BT.601, with a full-resolution alpha plane.
        int stride = (width+1)/2, plane = stride*((height+1)/2);
        out[i] = 16 + ((16839*p.x + 33059*p.y + 6420*p.z + 32768) >> 16);
        out[n+2*plane+i] = p.w;
        if ((x | y) & 1) return;
        int3 sum = (int3)(0);
        int count = 0;
        for (int dy=0; dy<2 && y+dy<height; ++dy)
            for (int dx=0; dx<2 && x+dx<width; ++dx) {
                uchar4 sample = pixels[i+dy*width+dx];
                sum += convert_int3(sample.xyz) * sample.w;
                count += sample.w;
            }
        int3 rgb = (sum + count/2) / max(count, 1);
        int j = n + (y/2)*stride + x/2;
        out[j] = 128 + ((-9714*rgb.x - 19070*rgb.y + 28784*rgb.z + 32768) >> 16);
        out[j+plane] = 128 + ((28784*rgb.x - 24103*rgb.y - 4681*rgb.z + 32768) >> 16);
    } else {
        // Lossless WebP accepts packed BGRA directly.
        vstore4(p.zyxw, i, out);
    }
}
"""


class GpuError(Exception):
    """Device or image cannot use the optional acceleration path."""


Ptr = ct.c_void_p
Size = ct.c_size_t
UInt = ct.c_uint
Int = ct.c_int
Flags = ct.c_uint64


def check(code):
    if code:
        raise GpuError(f"OpenCL error {code}")


def bind(lib, name, result, *args):
    fn = getattr(lib, "cl" + name)
    fn.argtypes = args
    fn.restype = result
    return fn


def create(fn, *args):
    error = Int()
    handle = fn(*args, ct.byref(error))
    check(error.value)
    if not handle:
        raise GpuError("OpenCL returned an empty handle")
    return handle


class Device:
    """Share one compiled program. Each worker owns its own queue and kernel arguments."""

    def __init__(self, lib, device):
        self.lib = lib
        self.local = local()
        self.context = create(bind(lib, "CreateContext", Ptr, Ptr, UInt, Ptr, Ptr, Ptr, Ptr),
                              None, 1, ct.byref(device), None, None)
        try:
            source = ct.c_char_p(_KERNEL)
            self.program = create(bind(lib, "CreateProgramWithSource", Ptr, Ptr, UInt, Ptr, Ptr, Ptr),
                                  self.context, 1, ct.byref(source), None)
            check(bind(lib, "BuildProgram", Int, Ptr, UInt, Ptr, Ptr, Ptr, Ptr)(
                self.program, 1, ct.byref(device), None, None, None))
            self.device = device
            self.allocate = bind(lib, "CreateBuffer", Ptr, Ptr, Flags, Size, Ptr, Ptr)
            self.release = bind(lib, "ReleaseMemObject", Int, Ptr)
            self.set_arg = bind(lib, "SetKernelArg", Int, Ptr, UInt, Size, Ptr)
            self.launch = bind(lib, "EnqueueNDRangeKernel", Int, Ptr, Ptr, UInt, Ptr, Ptr, Ptr, UInt, Ptr, Ptr)
            self.read = bind(lib, "EnqueueReadBuffer", Int, Ptr, Ptr, UInt, Size, Size, Ptr, UInt, Ptr, Ptr)
            name = ct.create_string_buffer(512)
            check(bind(lib, "GetDeviceInfo", Int, Ptr, UInt, Size, Ptr, Ptr)(
                device, 0x102B, len(name), name, None))
            self.name = name.value.decode(errors="replace")
        except Exception:
            self.close()
            raise

    def close(self):
        if hasattr(self, "program"):
            self.lib.clReleaseProgram(Ptr(self.program))
        self.lib.clReleaseContext(Ptr(self.context))

    def run(self, data, width, height, mode, background=0):
        n = width * height
        if len(data) != 4*n or not 0 < n <= 32_000_000:
            raise GpuError("Image exceeds the GPU buffer limit")
        if not hasattr(self.local, "worker"):
            self.local.worker = Commands(self)
        worker = self.local.worker
        src = create(self.allocate, self.context, 4 | 32, len(data), ct.c_char_p(data))
        try:
            size = (4*n + height, 3*n, 2*n + 2*((width+1)//2)*((height+1)//2), 4*n)[mode]
            dest = create(self.allocate, self.context, 2, size, None)
            try:
                args = (Ptr(src), Ptr(dest), Int(width), Int(height), Int(mode), Int(background))
                for index, value in enumerate(args):
                    check(self.set_arg(worker.kernel, index, ct.sizeof(value), ct.byref(value)))
                check(self.launch(worker.queue, worker.kernel, 1, None, ct.byref(Size(n)), None, 0, None, None))
                result = ct.create_string_buffer(size)
                check(self.read(worker.queue, dest, 1, 0, size, result, 0, None, None))
                return result.raw
            finally:
                self.release(dest)
        finally:
            self.release(src)


class Commands:
    def __init__(self, device):
        self.lib = device.lib
        self.queue = create(bind(self.lib, "CreateCommandQueue", Ptr, Ptr, Ptr, Flags, Ptr),
                            device.context, device.device, 0)
        self.kernel = create(bind(self.lib, "CreateKernel", Ptr, Ptr, ct.c_char_p, Ptr),
                             device.program, b"prepare")

    def __del__(self):
        if hasattr(self, "kernel"):
            self.lib.clReleaseKernel(Ptr(self.kernel))
        if hasattr(self, "queue"):
            self.lib.clReleaseCommandQueue(Ptr(self.queue))


@lru_cache(maxsize=1)
def detect_gpu():
    """Require a GPU device and a known-answer conversion for each operation."""
    if os.name != "nt":
        return None
    try:
        lib = ct.WinDLL("OpenCL.dll", winmode=0x800)
        platforms = (Ptr * 16)()
        check(bind(lib, "GetPlatformIDs", Int, UInt, Ptr, Ptr)(16, platforms, None))
        devices_for = bind(lib, "GetDeviceIDs", Int, Ptr, Flags, UInt, Ptr, Ptr)
        for platform in filter(None, platforms):
            devices = (Ptr * 16)()
            if devices_for(platform, 4, 16, devices, None):
                continue
            for handle in filter(None, devices):
                try:
                    gpu = Device(lib, Ptr(handle))
                except (GpuError, OSError):
                    _logger.warning("OpenCL initialization failed", exc_info=True)
                    continue
                try:
                    red = bytes([255, 0, 0, 255])
                    expected = ([4, *red], [76, 85, 255], [82, 90, 240, 255], [0, 0, 255, 255])
                    for mode, sample in enumerate(expected):
                        if gpu.run(red, 1, 1, mode) != bytes(sample):
                            raise GpuError(f"OpenCL self-test failed for mode {mode}")
                    return gpu
                except (GpuError, OSError):
                    _logger.warning("OpenCL probe failed", exc_info=True)
                    gpu.close()
    except (AttributeError, OSError, GpuError):
        _logger.info("OpenCL unavailable", exc_info=True)
    return None


def prepare_image(source: Path, settings: Settings) -> tuple[bytes, str, str]:
    """Return filtered PNG or planar/packed pixels ready for the selected encoder."""
    gpu = detect_gpu()
    if gpu is None:
        raise GpuError("No working OpenCL GPU")
    fmt = settings.output_format
    with Image.open(source) as original:
        if original.mode not in ("RGB", "RGBA", "L", "LA", "P") or original.width * original.height > 32_000_000:
            raise GpuError("Use the native CPU path for this source")
        frame = ImageOps.exif_transpose(original).convert("RGBA")
        width, height = frame.size
        dimensions = f"{width}x{height}"
        pixels = frame.tobytes()
        frame.close()
    if fmt == "JPEG":
        InputValidator.validate_background(settings.jpeg_background)
        background = 255 if settings.jpeg_background == "White" else 0
        return gpu.run(pixels, width, height, 1, background), dimensions, "yuvj444p"
    if fmt == "WebP":
        if settings.quality == 100:
            return gpu.run(pixels, width, height, 3), dimensions, "bgra"
        return gpu.run(pixels, width, height, 2), dimensions, "yuva420p"
    if fmt != "PNG":
        raise ValueError("Unsupported GPU operation.")
    filtered = gpu.run(pixels, width, height, 0)
    del pixels
    with BytesIO() as output:
        output.write(bytes.fromhex("89504e470d0a1a0a"))
        PngImagePlugin.putchunk(output, b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        PngImagePlugin.putchunk(output, b"IDAT", zlib.compress(filtered, settings.compression_effort))
        PngImagePlugin.putchunk(output, b"IEND", b"")
        return output.getvalue(), dimensions, "PNG"
