"""DDS textures: the particles' atlases (size, cutting off empty rows) and the unit icons' pixels.

Atlases: only block-compressed textures with the plain header (DXT1, DXT3,
DXT5) and a single level, as every atlas of the game's particles is. Such a
texture is stored as rows of 4 x 4 pixel blocks from the top down, so cutting
rows off its bottom is keeping the first rows of blocks: nothing is packed
anew and every remaining pixel stays exactly as it was.

Unit icons (``widgetui/textures/ingame/units/NNN_50730.dds``): 256 x 256,
uncompressed, 4 bytes a pixel, the order of the bytes given by the header's
four masks (the game's icons: red, green, blue, alpha). ``read_rgba`` and
``rgba_file`` read and write those; a file written under the header it was
read with comes back byte for byte. The game's newer icons (255 of 794 on
2026-12-01) are DXT5 instead; ``decoded_rgba`` reads either kind, and an icon
written back goes out uncompressed under ``rgba_header`` (the game takes both).
"""
import struct

import numpy as np

MAGIC = b"DDS "
HEADER = 128                       # MAGIC and the 124 bytes of the header
BLOCK_BYTES = {b"DXT1": 8, b"DXT3": 16, b"DXT5": 16}
_HEIGHT, _WIDTH, _LINEAR_SIZE, _MIPMAPS, _FOURCC = 12, 16, 20, 28, 84
_LINEAR_SIZE_FLAG = 0x80000        # DDSD_LINEARSIZE in the header's flags (offset 8)
_PF_FLAGS, _RGB_BITS, _MASKS = 80, 88, 92   # in the pixel format: flags, bits a pixel, R G B A masks
_PF_RGB = 0x40                     # DDPF_RGB: uncompressed
_BYTE_MASKS = (0xFF, 0xFF00, 0xFF0000, 0xFF000000)


def _channel_bytes(data):
    """For red, green, blue and alpha: which byte of a pixel holds it."""
    flags, = struct.unpack_from("<I", data, _PF_FLAGS)
    bits, = struct.unpack_from("<I", data, _RGB_BITS)
    masks = struct.unpack_from("<IIII", data, _MASKS)
    if not flags & _PF_RGB or bits != 32 or sorted(masks) != sorted(_BYTE_MASKS):
        raise ValueError("not an uncompressed texture of 4 bytes a pixel, one byte for each of R, G, B, A")
    return [_BYTE_MASKS.index(m) for m in masks]


def read_rgba(data):
    """(header, pixels) of an uncompressed 32-bit DDS: its 128 header bytes and an RGBA uint8 array (h, w, 4)."""
    width, height, _ = info(data)
    order = _channel_bytes(data)
    if len(data) < HEADER + width * height * 4:
        raise ValueError("the file is shorter than its header says")
    raw = np.frombuffer(data, np.uint8, width * height * 4, HEADER).reshape(height, width, 4)
    return bytes(data[:HEADER]), raw[..., order].copy()


def rgba_header(width, height):
    """The 128 header bytes of an uncompressed RGBA texture, as the game's uncompressed unit icons have them."""
    header = bytearray(HEADER)
    header[:4] = MAGIC
    struct.pack_into("<IIIIIII", header, 4, 124, 0x2100F, height, width, width * 4, 1, 1)
    struct.pack_into("<IIII", header, 76, 32, _PF_RGB | 0x1, 0, 32)     # pixel format: RGB with alpha
    struct.pack_into("<IIII", header, _MASKS, *_BYTE_MASKS)               # bytes R, G, B, A
    struct.pack_into("<I", header, 108, 0x1000)                          # DDSCAPS_TEXTURE
    return bytes(header)


def decoded_rgba(data):
    """(header, pixels) of an uncompressed or a DXT1/3/5 texture; for a compressed one the pixels as
    Pillow decodes them and ``rgba_header``, so that ``rgba_file`` writes it uncompressed."""
    width, height, fourcc = info(data)
    if fourcc not in BLOCK_BYTES:
        return read_rgba(data)
    import io
    from PIL import Image
    rgba = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA")).copy()
    return rgba_header(width, height), rgba


def rgba_file(header, rgba):
    """The bytes of a DDS file: ``header`` as ``read_rgba`` gave it, with these RGBA pixels."""
    width, height, _ = info(header)
    rgba = np.asarray(rgba)
    if rgba.shape != (height, width, 4) or rgba.dtype != np.uint8:
        raise ValueError(f"pixels must be uint8 ({height}, {width}, 4), not {rgba.dtype} {rgba.shape}")
    raw = np.empty_like(rgba)
    raw[..., _channel_bytes(header)] = rgba
    return bytes(header) + raw.tobytes()


def info(data):
    """(width, height, format) of a DDS file's bytes, the format as b"DXT5" etc."""
    if data[:4] != MAGIC:
        raise ValueError("not a DDS file")
    height, width = struct.unpack_from("<II", data, _HEIGHT)
    return width, height, data[_FOURCC:_FOURCC + 4]


def cut_height(data, height):
    """The DDS file's bytes with only its top ``height`` rows of pixels (a multiple of 4)."""
    width, old_height, fourcc = info(data)
    if fourcc not in BLOCK_BYTES:
        raise ValueError(f"only {', '.join(f.decode() for f in BLOCK_BYTES)} can be cut, not {fourcc!r}")
    if struct.unpack_from("<I", data, _MIPMAPS)[0] > 1:
        raise ValueError("a texture with mipmaps cannot be cut")
    if height % 4 or not 0 < height <= old_height:
        raise ValueError(f"height {height}: must be a multiple of 4, from 4 to {old_height}")
    row_bytes = (width + 3) // 4 * BLOCK_BYTES[fourcc]
    size = height // 4 * row_bytes
    if len(data) < HEADER + (old_height + 3) // 4 * row_bytes:
        raise ValueError("the file is shorter than its header says")
    header = bytearray(data[:HEADER])
    struct.pack_into("<I", header, _HEIGHT, height)
    flags = struct.unpack_from("<I", header, 8)[0]
    if flags & _LINEAR_SIZE_FLAG:
        struct.pack_into("<I", header, _LINEAR_SIZE, size)
    return bytes(header) + data[HEADER:HEADER + size]
