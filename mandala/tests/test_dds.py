import io
import struct
import unittest

import numpy as np
from PIL import Image

from mandala import dds


def texture(width, height, fourcc=b"DXT5", mipmaps=1, seed=1):
    """A DDS file's bytes: random blocks under a header like the game's atlases have."""
    block = dds.BLOCK_BYTES.get(fourcc, 16)
    size = (width // 4) * (height // 4) * block
    header = bytearray(124)
    struct.pack_into("<IIIIIII", header, 0, 124, 0x81007, height, width, size, 1, mipmaps)
    struct.pack_into("<II4s", header, 72, 32, 4, fourcc)       # the pixel format
    struct.pack_into("<I", header, 104, 0x1000)                 # DDSCAPS_TEXTURE
    blocks = np.random.default_rng(seed).integers(0, 256, size, np.uint8).tobytes()
    return dds.MAGIC + bytes(header) + blocks


def pixels(data):
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGBA"))


class CutHeightTests(unittest.TestCase):
    def test_the_top_rows_come_back_exactly(self):
        before = texture(16, 24)
        after = dds.cut_height(before, 8)
        self.assertEqual(dds.info(after), (16, 8, b"DXT5"))
        np.testing.assert_array_equal(pixels(after), pixels(before)[:8])

    def test_the_header_states_the_new_size(self):
        after = dds.cut_height(texture(16, 24), 8)
        self.assertEqual(len(after), dds.HEADER + 2 * 4 * 16)
        self.assertEqual(struct.unpack_from("<I", after, 20)[0], 2 * 4 * 16)

    def test_dxt1_has_blocks_of_eight_bytes(self):
        before = texture(16, 16, b"DXT1")
        after = dds.cut_height(before, 4)
        self.assertEqual(len(after), dds.HEADER + 4 * 8)
        np.testing.assert_array_equal(pixels(after), pixels(before)[:4])

    def test_the_whole_height_changes_nothing(self):
        before = texture(8, 8)
        self.assertEqual(dds.cut_height(before, 8), before)

    def test_what_cannot_be_cut(self):
        with self.assertRaises(ValueError):
            dds.cut_height(texture(8, 8), 6)                    # not whole blocks
        with self.assertRaises(ValueError):
            dds.cut_height(texture(8, 8), 12)                   # taller than it is
        with self.assertRaises(ValueError):
            dds.cut_height(texture(8, 8, mipmaps=4), 4)
        with self.assertRaises(ValueError):
            dds.cut_height(texture(8, 8, b"DX10"), 4)
        with self.assertRaises(ValueError):
            dds.cut_height(b"PNG " + bytes(200), 4)


def uncompressed(width, height, masks=(0xFF, 0xFF00, 0xFF0000, 0xFF000000), seed=2):
    """An uncompressed 32-bit DDS file like the game's unit icons (their masks: R, G, B, A)."""
    header = bytearray(124)
    struct.pack_into("<IIIIII", header, 0, 124, 0x2100F, height, width, width * 4, 1)
    struct.pack_into("<IIII", header, 72, 32, 0x41, 0, 32)     # pixel format: size, RGB + alpha, bits
    struct.pack_into("<IIII", header, 88, *masks)
    struct.pack_into("<I", header, 104, 0x1000)
    raw = np.random.default_rng(seed).integers(0, 256, width * height * 4, np.uint8).tobytes()
    return dds.MAGIC + bytes(header) + raw


class UncompressedTests(unittest.TestCase):
    def test_read_and_written_back_byte_for_byte(self):
        for masks in [(0xFF, 0xFF00, 0xFF0000, 0xFF000000), (0xFF0000, 0xFF00, 0xFF, 0xFF000000)]:
            data = uncompressed(8, 4, masks)
            header, rgba = dds.read_rgba(data)
            self.assertEqual(rgba.shape, (4, 8, 4))
            self.assertEqual(dds.rgba_file(header, rgba), data)

    def test_the_masks_say_which_byte_is_which(self):
        data = uncompressed(4, 4, (0xFF0000, 0xFF00, 0xFF, 0xFF000000))     # B, G, R, A in a pixel
        _, rgba = dds.read_rgba(data)
        first = data[dds.HEADER:dds.HEADER + 4]
        self.assertEqual(tuple(rgba[0, 0]), (first[2], first[1], first[0], first[3]))

    def test_pillow_sees_the_same_pixels(self):
        data = uncompressed(8, 8, (0xFF0000, 0xFF00, 0xFF, 0xFF000000))
        _, rgba = dds.read_rgba(data)
        np.testing.assert_array_equal(rgba, pixels(data))

    def test_a_new_header_reads_back(self):
        header = dds.rgba_header(8, 4)
        self.assertEqual(len(header), dds.HEADER)
        rgba = np.random.default_rng(3).integers(0, 256, (4, 8, 4), np.uint8)
        data = dds.rgba_file(header, rgba)
        np.testing.assert_array_equal(dds.read_rgba(data)[1], rgba)
        np.testing.assert_array_equal(pixels(data), rgba)

    def test_a_compressed_texture_is_decoded_and_written_uncompressed(self):
        data = texture(8, 8, b"DXT5")
        header, rgba = dds.decoded_rgba(data)
        np.testing.assert_array_equal(rgba, pixels(data))
        self.assertEqual(header, dds.rgba_header(8, 8))
        plain = uncompressed(8, 8)
        self.assertEqual(dds.rgba_file(*dds.decoded_rgba(plain)), plain)

    def test_what_cannot_be_read_or_written(self):
        with self.assertRaises(ValueError):
            dds.read_rgba(texture(8, 8))                        # compressed
        header, rgba = dds.read_rgba(uncompressed(8, 8))
        with self.assertRaises(ValueError):
            dds.rgba_file(header, rgba[:4])                     # not the header's size
        with self.assertRaises(ValueError):
            dds.rgba_file(header, rgba.astype(float))


if __name__ == "__main__":
    unittest.main()
