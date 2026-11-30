"""DDS textures, as the game's particles keep their atlases: the size, and cutting off empty rows.

Only block-compressed textures with the plain header (DXT1, DXT3, DXT5) and a
single level, as every atlas of the game's particles is. Such a texture is
stored as rows of 4 x 4 pixel blocks from the top down, so cutting rows off
its bottom is keeping the first rows of blocks: nothing is packed anew and
every remaining pixel stays exactly as it was.
"""
import struct

MAGIC = b"DDS "
HEADER = 128                       # MAGIC and the 124 bytes of the header
BLOCK_BYTES = {b"DXT1": 8, b"DXT3": 16, b"DXT5": 16}
_HEIGHT, _WIDTH, _LINEAR_SIZE, _MIPMAPS, _FOURCC = 12, 16, 20, 28, 84
_LINEAR_SIZE_FLAG = 0x80000        # DDSD_LINEARSIZE in the header's flags (offset 8)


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
