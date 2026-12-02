"""DDS textures: the particles' atlases (size, cutting off empty rows, writing DXT5) and the unit icons' pixels.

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


# ---------------------------------------------------------------- writing DXT5
# A DXT5 block is 4 x 4 pixels in 16 bytes: the alpha as two 8-bit end values and a 3-bit index
# a pixel, then the colour as two 5:6:5 end values and a 2-bit index a pixel. Pillow writes DXT5
# too, but with end values taken from the block's extremes only; for the soft glows of the
# particles that costs about twice the error of the TexturePacker atlases the mods were made
# with (alpha 1.9 against 0.9 on the relic sun), and up to 96 in blue. The encoder below fits
# the end values (alpha: both of the format's modes, a least-squares refinement; colour: the
# principal axis, weighted by alpha because the colour of a faint pixel hardly shows, and two
# least-squares refinements), which brings it to the level of those atlases or below.
_A8 = np.array([[7, 0], [0, 7], [6, 1], [5, 2], [4, 3], [3, 4], [2, 5], [1, 6]]) / 7.0
_A6 = np.array([[5, 0], [0, 5], [4, 1], [3, 2], [2, 3], [1, 4]]) / 5.0
_C4 = np.array([1.0, 0.0, 2 / 3, 1 / 3])          # the share of the first end colour, by index
_CHUNK = 1 << 15                                     # blocks encoded at a time (memory)


def dxt5_header(width, height):
    """The 128 header bytes of a single-level DXT5 texture, field for field as the game's particle
    atlases (and those TexturePacker wrote for the official mods) have them."""
    header = bytearray(HEADER)
    header[:4] = MAGIC
    struct.pack_into("<IIIIIII", header, 4, 124, 0xA1007, height, width, width * height, 1, 1)
    struct.pack_into("<IIc3s", header, 76, 32, 0x4, b"D", b"XT5")     # pixel format: FourCC DXT5
    struct.pack_into("<I", header, 108, 0x1000)                         # DDSCAPS_TEXTURE
    return bytes(header)


def dxt5_file(rgba):
    """The bytes of a DXT5 DDS file of these RGBA pixels (uint8, height and width multiples of 4)."""
    rgba = np.asarray(rgba)
    height, width = rgba.shape[:2]
    if rgba.dtype != np.uint8 or rgba.ndim != 3 or rgba.shape[2] != 4 or height % 4 or width % 4:
        raise ValueError(f"pixels must be uint8 (h, w, 4) with h and w multiples of 4, not {rgba.dtype} {rgba.shape}")
    blocks = rgba.reshape(height // 4, 4, width // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4)
    out = np.empty((len(blocks), 16), np.uint8)
    for start in range(0, len(blocks), _CHUNK):
        part = blocks[start:start + _CHUNK]
        out[start:start + len(part), :8] = _alpha_blocks(part[..., 3].astype(np.float64))
        out[start:start + len(part), 8:] = _colour_blocks(part[..., :3].astype(np.float64),
                                                          part[..., 3].astype(np.float64))
    return dxt5_header(width, height) + out.tobytes()


def _nearest(values, palette):
    """Index of the nearest palette entry for every value, and the summed squared error a block.
    values (n, 16), palette (n, k)."""
    distance = (values[:, :, None] - palette[:, None, :]) ** 2
    index = distance.argmin(2)
    return index, np.take_along_axis(distance, index[:, :, None], 2)[:, :, 0].sum(1)


def _alpha_palettes(first, second):
    """The 8 alpha values a block decodes to: 8 interpolated if first > second, else 6 and 0, 255."""
    eight = first[:, None] * _A8[:, 0] + second[:, None] * _A8[:, 1]
    six = first[:, None] * _A6[:, 0] + second[:, None] * _A6[:, 1]
    six = np.concatenate([six, np.zeros((len(first), 1)), np.full((len(first), 1), 255.0)], 1)
    return np.where((first > second)[:, None], eight, six)


def _alpha_blocks(alpha):
    """The 8 alpha bytes of every block; alpha (n, 16) floats."""
    n = len(alpha)
    high, low = alpha.max(1), alpha.min(1)
    candidates = [(high, low)]                                   # 8 values between the extremes
    index, _ = _nearest(alpha, _alpha_palettes(high, low))
    weights = _A8[index]                                         # (n, 16, 2)
    matrix = np.einsum("nik,nil->nkl", weights, weights)
    target = np.einsum("nik,ni->nk", weights, alpha)
    solvable = np.abs(np.linalg.det(matrix)) > 1e-9
    matrix[~solvable] = np.eye(2)
    fitted = np.rint(np.clip(np.linalg.solve(matrix, target[..., None])[..., 0], 0, 255))
    keep = solvable & (fitted[:, 0] > fitted[:, 1])
    candidates.append((np.where(keep, fitted[:, 0], high), np.where(keep, fitted[:, 1], low)))
    inner = (alpha > 0) & (alpha < 255)                          # 6 values between the inner
    any_inner = inner.any(1)                                     # extremes, and 0 and 255
    inner_low = np.where(any_inner, np.where(inner, alpha, 255).min(1), 0)
    inner_high = np.where(any_inner, np.where(inner, alpha, 0).max(1), 0)
    candidates.append((inner_low, inner_high))
    best_error = np.full(n, np.inf)
    first, second, best_index = np.zeros(n), np.zeros(n), np.zeros((n, 16), np.int64)
    for a, b in candidates:
        index, error = _nearest(alpha, _alpha_palettes(a, b))
        better = error < best_error
        best_error[better], first[better], second[better] = error[better], a[better], b[better]
        best_index[better] = index[better]
    packed = (best_index.astype(np.uint64) << (3 * np.arange(16, dtype=np.uint64))).sum(1)
    out = np.empty((n, 8), np.uint8)
    out[:, 0], out[:, 1] = first, second
    for k in range(6):
        out[:, 2 + k] = (packed >> np.uint64(8 * k)) & np.uint64(0xFF)
    return out


def _to_565(colour):
    """End colours (n, 3) as 5:6:5 levels (n, 3) ints."""
    return np.rint(np.clip(colour, 0, 255) * np.array([31, 63, 31]) / 255).astype(np.int64)


def _from_565(levels):
    """5:6:5 levels (n, 3) as the 8-bit colours a decoder makes of them."""
    r, g, b = levels[:, 0], levels[:, 1], levels[:, 2]
    return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], 1).astype(np.float64)


def _colour_fit(rgb, weight, first, second):
    """Indices and alpha-weighted error a block for the end colours (5:6:5 levels)."""
    a, b = _from_565(first), _from_565(second)
    palette = a[:, None, :] * _C4[None, :, None] + b[:, None, :] * (1 - _C4)[None, :, None]   # (n, 4, 3)
    distance = ((rgb[:, :, None, :] - palette[:, None, :, :]) ** 2).sum(3)                   # (n, 16, 4)
    index = distance.argmin(2)
    error = (np.take_along_axis(distance, index[:, :, None], 2)[:, :, 0] * weight).sum(1)
    return index, error


def _colour_blocks(rgb, alpha):
    """The 8 colour bytes of every block; rgb (n, 16, 3), alpha (n, 16) floats."""
    n = len(rgb)
    weight = alpha / 255 + 0.01
    mean = (rgb * weight[..., None]).sum(1) / weight.sum(1)[:, None]
    offset = rgb - mean[:, None, :]
    covariance = np.einsum("ni,nij,nik->njk", weight, offset, offset)
    axis = np.ones((n, 3)) / np.sqrt(3)
    for _ in range(8):
        turned = np.einsum("njk,nk->nj", covariance, axis)
        length = np.linalg.norm(turned, axis=1)
        axis = np.where(length[:, None] > 1e-9, turned / np.maximum(length, 1e-9)[:, None], axis)
    along = np.einsum("nij,nj->ni", offset, axis)
    seen = alpha > 0
    seen = np.where(seen.any(1)[:, None], seen, True)            # a clear block: all its pixels
    top = np.where(seen, along, -np.inf).max(1)
    bottom = np.where(seen, along, np.inf).min(1)
    first = _to_565(mean + axis * top[:, None])
    second = _to_565(mean + axis * bottom[:, None])
    index, error = _colour_fit(rgb, weight, first, second)
    for _ in range(2):                                           # least squares on the indices
        share = _C4[index]                                       # (n, 16)
        w0 = (weight * share * share).sum(1)
        w01 = (weight * share * (1 - share)).sum(1)
        w1 = (weight * (1 - share) * (1 - share)).sum(1)
        x0 = (weight[..., None] * share[..., None] * rgb).sum(1)
        x1 = (weight[..., None] * (1 - share)[..., None] * rgb).sum(1)
        det = w0 * w1 - w01 * w01
        ok = np.abs(det) > 1e-9
        det = np.where(ok, det, 1)
        new_first = _to_565((w1[:, None] * x0 - w01[:, None] * x1) / det[:, None])
        new_second = _to_565((w0[:, None] * x1 - w01[:, None] * x0) / det[:, None])
        new_index, new_error = _colour_fit(rgb, weight, new_first, new_second)
        better = ok & (new_error < error)
        first[better], second[better] = new_first[better], new_second[better]
        index[better], error[better] = new_index[better], new_error[better]
    value0 = (first[:, 0] << 11) | (first[:, 1] << 5) | first[:, 2]
    value1 = (second[:, 0] << 11) | (second[:, 1] << 5) | second[:, 2]
    swap = value0 < value1                       # the four-colour mode needs the larger value first
    value0, value1 = np.where(swap, value1, value0), np.where(swap, value0, value1)
    index = np.where(swap[:, None], np.array([1, 0, 3, 2])[index], index)
    index[value0 == value1] = 0
    packed = (index.astype(np.uint64) << (2 * np.arange(16, dtype=np.uint64))).sum(1)
    out = np.empty((n, 8), np.uint8)
    out[:, 0], out[:, 1] = value0 & 0xFF, value0 >> 8
    out[:, 2], out[:, 3] = value1 & 0xFF, value1 >> 8
    for k in range(4):
        out[:, 4 + k] = (packed >> np.uint64(8 * k)) & np.uint64(0xFF)
    return out
