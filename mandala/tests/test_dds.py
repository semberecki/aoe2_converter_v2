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


if __name__ == "__main__":
    unittest.main()
