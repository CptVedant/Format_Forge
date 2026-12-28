# FormatForge 1.0.0 Windows x64 component review

Local build, 2026-12-27. This inventory uses Nuitka's module report, extracted DLLs and fonts, package notices, Python runtime probes and Pillow features. Links identify upstream sources. The ZIP includes the available installation notices under licenses/. Legal review remains open.

| Component and source | Licence or notice |
| --- | --- |
| [FormatForge](https://github.com/CptVedant/Format_Forge) 1.0.0 | MIT, LICENSE |
| [CPython](https://github.com/python/cpython) 3.11.18 and standard extensions | PSF and incorporated notices in CPython.txt |
| [Tcl](https://github.com/tcltk/tcl) and [Tk](https://github.com/tcltk/tk) 8.6.15 | Tcl/Tk permissive terms. The installed runtime supplies tk8.6.txt only. Confirm separate Tcl notice. |
| [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) 6.0.0, themes, icon and shapes font 0.001 | MIT package. Confirm coverage of shapes font, which lacks a separate embedded licence. |
| [Roboto](https://github.com/googlefonts/roboto-2) Regular and Medium 2.137 | Apache-2.0 in font metadata, Google Inc. 2011. Text in packaging/LICENSE.APACHE |
| [darkdetect](https://github.com/albertosottile/darkdetect) 0.8.0 | BSD-3-Clause |
| [packaging](https://github.com/pypa/packaging) 26.4 | Apache-2.0 or BSD-2-Clause |
| [tkinterdnd2](https://pypi.org/project/tkinterdnd2/0.7.0/) 0.7.0 | MIT wrapper |
| [TkDND](https://github.com/petasis/tkdnd) 2.10.3 | Permissive terms included verbatim in tkdnd.tcl |
| [OpenSSL](https://github.com/openssl/openssl) 3.5.10, libcrypto and libssl | Apache-2.0 |
| [libffi](https://github.com/libffi/libffi) ABI 8 | MIT |
| [zlib](https://github.com/madler/zlib) DLL 1.3.1, Python build reports 1.4 | zlib |
| [Expat](https://github.com/libexpat/libexpat) 2.9.0 | MIT |
| [bzip2](https://sourceware.org/bzip2/), [liblzma](https://github.com/tukaani-project/xz), [libmpdec](https://www.bytereef.org/mpdecimal/) in Python extensions | bzip2 licence, XZ component terms, BSD-2-Clause respectively |
| [Microsoft VC runtime](https://visualstudio.microsoft.com/license-terms/) vcruntime140.dll 14.44.35211.0 | Proprietary Microsoft redistribution terms. Confirm applicable runtime grant. |

## Image libraries

[Pillow 13.0.0](https://github.com/python-pillow/Pillow) uses MIT-CMU. See licenses/Pillow/LICENSE for the wheel notices. The standalone extensions are _imaging, _imagingcms, _imagingtk, _webp and _avif.

| Source and version | Licence or notice |
| --- | --- |
| [libjpeg-turbo](https://github.com/libjpeg-turbo/libjpeg-turbo) 3.2.0 | IJG, BSD and zlib terms. This software is based in part on the work of the Independent JPEG Group. |
| [OpenJPEG](https://github.com/uclouvain/openjpeg) 2.5.4 | BSD-2-Clause |
| [libtiff](https://gitlab.com/libtiff/libtiff) 4.7.2 | libtiff licence |
| [zlib-ng](https://github.com/zlib-ng/zlib-ng) 2.3.3 | zlib |
| [Little CMS](https://github.com/mm2/Little-CMS) 2.19.1 per notice, API reports 2.19 | MIT |
| [libwebp](https://chromium.googlesource.com/webm/libwebp/) 1.6.0 | BSD-3-Clause and patent terms |
| [libavif](https://github.com/AOMediaCodec/libavif) 1.4.2 | BSD-2-Clause and incorporated notices |
| [dav1d](https://code.videolan.org/videolan/dav1d) 1.5.3-0-gb546257 and [libaom](https://aomedia.googlesource.com/aom/) 3.14.1 reported by _avif | BSD-2-Clause with component exceptions, AOM BSD-2-Clause and patent terms respectively |
| [libyuv](https://chromium.googlesource.com/libyuv/libyuv/) | BSD-3-Clause per bundled notice |

Additional wheel notices cover [Brotli](https://github.com/google/brotli) 1.2.0 (MIT), [FreeType](https://freetype.org/) 2.14.3 (FTL or GPL), [HarfBuzz](https://github.com/harfbuzz/harfbuzz) 14.5.0 (MIT-style), [libpng](https://github.com/pnggroup/libpng) 1.6.58 (PNG licence) and [XZ](https://github.com/tukaani-project/xz) 5.8.4 (component-specific terms). A wheel notice alone does not prove inclusion. The archive has no _imagingft extension.

Before publication, verify static dependency versions and linkage where unavailable, source correspondence, font rights, runtime grants and any missing notices. [Nuitka](https://github.com/Nuitka/Nuitka) 4.4.4 compiled the application. [FFmpeg](https://ffmpeg.org/) and FFprobe are external. Setup can install the [Gyan Essentials build](https://www.gyan.dev/ffmpeg/builds/) 9.0.2 (GPLv3 or later) separately.
