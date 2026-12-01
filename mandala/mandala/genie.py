"""Reading a little of the game's data file (``resources/_common/dat/empires2_x2_p1.dat``).

Only what the timing of animations needs, found by name rather than by parsing
the whole file:

* a graphic (an animation) by the name of its sprite file: its number, how
  many frames it has a direction, how long a frame lasts, and on which frames
  it plays a sound (a blow, a shot);
* the units that attack with a graphic, and on which frame of it they let
  their projectile go (the "frame delay"; 0 for units that strike).

The file is raw deflate. A graphic record is laid out as: name, file name,
particle effect name (each ``0x0A60``, length, text), sprite number (int32),
three flag bytes, player colour (int16), a flag byte, four coordinates
(int16), the number of deltas (uint16), sound (int16), wwise sound (int32),
"angle sounds used" (byte), frames (uint16), angles (uint16), speed, frame
duration, replay delay (float), sequence type (byte), id (int16), two bytes,
16 bytes a delta, and - with angle sounds - three (frame, sound (int16), wwise
sound (int32)) for every angle. It is so in the data of 2022 (VER 7.5) and of
2026 (VER 8.9).

The units are found the other way round: where a unit's record names the
graphic as its attack graphic, the combat values before that number are read
(max range, blast width, reload time (float), projectile (int16), accuracy
(int16), break-off (byte), frame delay (int16), displacement (3 floats), blast
level (byte), min range, dispersion (float)). Places where the number occurs
by chance are left out by checking those values make sense, so this is a
search, not a parse: check what it finds against what is known.
"""
from __future__ import annotations

import re
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

MARK = b"`\n"           # 0x0A60: what comes before every text in the file


def load(path) -> bytes:
    """The data file, unpacked."""
    return zlib.decompress(Path(path).read_bytes(), -15)


def version(data: bytes) -> str:
    return data[:8].rstrip(b"\0").decode("ascii", "replace")


@dataclass(frozen=True)
class Graphic:
    id: int
    name: str
    file: str
    frames: int                 # a direction
    angles: int
    frame_duration: float       # seconds
    # the frames a sound is played on, numbered as the file has them (whether from 0 or
    # from 1 is not written anywhere; units' frame delays are numbered the same way)
    sound_frames: Tuple[int, ...]

    @property
    def seconds(self) -> float:
        return self.frames * self.frame_duration


@dataclass(frozen=True)
class Attack:
    unit: str                   # the unit's internal name, as found before its record's combat values
    max_range: float
    reload_time: float
    projectile: int
    frame_delay: int


def _text(name: str) -> bytes:
    return MARK + struct.pack("<H", len(name)) + name.encode("latin-1")


def graphics(data: bytes, file_name: str) -> List[Graphic]:
    """Every graphic whose sprite file is ``file_name`` (e.g. ``u_cav_cavalier_attackA_x1``)."""
    found = []
    for match in re.finditer(re.escape(_text(file_name) + MARK), data):
        start = match.start()
        name = ""
        named = re.search(rb"`\n(..)([ -~]+)\Z", data[max(0, start - 80):start], re.S)
        if named and struct.unpack("<H", named.group(1))[0] == len(named.group(2)):
            name = named.group(2).decode("latin-1")
        p = match.end() - 2
        length, = struct.unpack_from("<H", data, p + 2)
        p += 4 + length                         # particle effect name
        p += 4 + 3 + 2 + 1 + 8                  # sprite, flags, player colour, flag, coordinates
        deltas, = struct.unpack_from("<H", data, p)
        p += 2
        _sound, _wwise, angle_sounds = struct.unpack_from("<hiB", data, p)
        p += 7
        frames, angles = struct.unpack_from("<HH", data, p)
        p += 4
        _speed, duration, _replay = struct.unpack_from("<fff", data, p)
        p += 12 + 1
        number, = struct.unpack_from("<h", data, p)
        p += 2 + 2 + 16 * deltas
        sounds = set()
        if angle_sounds:
            for _angle in range(angles):
                values = struct.unpack_from("<" + "hhi" * 3, data, p)
                p += 24
                sounds |= {values[k] for k in (0, 3, 6) if values[k + 1] != -1}
        found.append(Graphic(number, name, file_name, frames, angles, duration, tuple(sorted(sounds))))
    return found


def attacks(data: bytes, graphic_id: int) -> List[Attack]:
    """The unit records that look like attacking with the graphic ``graphic_id``."""
    found = []
    for match in re.finditer(re.escape(struct.pack("<h", graphic_id)), data):
        at = match.start()
        if at < 40:
            continue
        max_range, _blast, reload_time = struct.unpack_from("<fff", data, at - 40)
        projectile, accuracy = struct.unpack_from("<hh", data, at - 28)
        frame_delay, = struct.unpack_from("<h", data, at - 23)
        min_range, = struct.unpack_from("<f", data, at - 8)
        if not (0 <= max_range <= 30 and 0.1 <= reload_time <= 20 and 0 <= accuracy <= 100
                and 0 <= frame_delay <= 200 and 0 <= min_range <= 20):
            continue
        names = re.findall(rb"`\n..([A-Za-z0-9_ ()\-]{3,40})", data[max(0, at - 1500):at], re.S)
        unit = names[-1].decode("latin-1") if names else "?"
        found.append(Attack(unit, round(max_range, 3), round(reload_time, 3), projectile, frame_delay))
    return found


def pair_count(data: bytes, first: int, second: int) -> int:
    """How often the graphic numbers ``first``, ``second`` stand next to each other - in a unit's
    record that is its two standing graphics (first the one it shows, second the other)."""
    return len(re.findall(re.escape(struct.pack("<hh", first, second)), data))
