"""FormatForge conversion and validation logic."""

from pillow_heif import register_heif_opener

# SO-6: all core consumers must see the same decoder before opening any image.
register_heif_opener(thumbnails=False)
