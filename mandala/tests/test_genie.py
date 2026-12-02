"""Reading the data file's sound table."""
import struct
import unittest

from mandala import genie


def _text(name: str) -> bytes:
    return genie.MARK + struct.pack("<H", len(name)) + name.encode("latin-1")


def _sound(number: int, items) -> bytes:
    out = struct.pack("<hhhih", number, 0, len(items), 300000, 100)
    for name, probability, civilization in items:
        out += _text(name) + struct.pack("<ihhh", 5000 + number, probability, civilization, -1)
    return out


TABLE = [[],
         [("ready.wav", 100, -1)],
         [("wolfattack1", 50, -1), ("wolfattack2", 50, -1)],
         [("Play_Mace_Attack", 100, 3)]]


def _data(prefix: bytes = b"VER 8.9\0" + b"\x01\x00\x00\x00" * 5 + b"\x00\x00\x07\x00") -> bytes:
    body = struct.pack("<H", len(TABLE)) + b"".join(_sound(n, items) for n, items in enumerate(TABLE))
    return prefix + body + b"\x09\x52\x01\x00\x00\x00"       # the graphics' count and so on follow


class SoundTableTests(unittest.TestCase):
    def test_every_sound_and_item_is_read(self):
        found = genie.sounds(_data())
        self.assertEqual([s.id for s in found], [0, 1, 2, 3])
        self.assertEqual(found[0].items, ())
        self.assertEqual([i.file for i in found[2].items], ["wolfattack1", "wolfattack2"])
        self.assertEqual(found[3].items[0], genie.SoundItem("Play_Mace_Attack", 100, 3))

    def test_names_lose_only_wav(self):
        self.assertEqual(genie.sound_names(_data()), {"ready", "wolfattack1", "wolfattack2", "Play_Mace_Attack"})

    def test_zeros_before_the_table_are_not_taken_for_it(self):
        found = genie.sounds(_data(b"VER 8.9\0" + b"\x00" * 64 + b"\x05\x00\x00\x00\x01\x00"))
        self.assertEqual(len(found), len(TABLE))

    def test_no_table(self):
        with self.assertRaises(ValueError):
            genie.sounds(b"VER 8.9\0" + b"\x00" * 100)


if __name__ == "__main__":
    unittest.main()
