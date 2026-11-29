"""SLX projects: an ``.slx`` text file plus two bitmaps per frame.

    SLX 0.5
    <number of frames>
    <anchor x>,<anchor y>
    <data mask bitmap>
    <image bitmap>
    ...

Frames are read and written one at a time, so a project never has to fit into
memory as a whole (an animation can have close to a thousand frames).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, List, Tuple, Union

import numpy as np
from PIL import Image

from .frame import Frame

PathLike = Union[str, Path]

HEADER = "SLX 0.5"
CRLF = "\r\n"                           # SLX Studio writes Windows line ends


class SlxError(ValueError):
    pass


@dataclass(frozen=True)
class FrameEntry:
    """One frame as the ``.slx`` file lists it."""
    anchor: Tuple[int, int]
    mask_name: str
    image_name: str


@dataclass(frozen=True)
class SlxProject:
    path: Path                          # the .slx file
    header: str
    entries: Tuple[FrameEntry, ...]

    @property
    def name(self) -> str:
        return self.path.stem

    @property
    def folder(self) -> Path:
        return self.path.parent

    def load(self, entry: FrameEntry) -> Frame:
        return Frame(_read_bitmap(self.folder / entry.image_name),
                     _read_bitmap(self.folder / entry.mask_name), entry.anchor)

    def frames(self) -> Iterator[Tuple[FrameEntry, Frame]]:
        for entry in self.entries:
            yield entry, self.load(entry)

    def has_damage_masks(self) -> bool:
        """Do the frames come with damage bitmaps (buildings)?"""
        return any((self.folder / (Path(entry.mask_name).stem + suffix)).is_file()
                   for entry in self.entries[:1] for suffix in ("_dmg.bmp", "_dmg_sld.bmp"))


def find_slx(source: PathLike) -> Path:
    """The ``.slx`` file meant by ``source``: the file itself or the only one in a folder."""
    source = Path(source)
    if source.is_dir():
        found = sorted(source.glob("*.slx"))
        if len(found) != 1:
            raise SlxError(f"{source}: expected one .slx file in the folder, found {len(found)}")
        return found[0]
    if not source.is_file():
        raise SlxError(f"{source}: no such file")
    return source


def read_project(source: PathLike) -> SlxProject:
    path = find_slx(source)
    lines = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()]
    lines = [line for line in lines if line]
    if not lines or not lines[0].upper().startswith("SLX"):
        raise SlxError(f"{path}: not an SLX file (missing 'SLX' header)")
    try:
        count = int(lines[1])
    except (IndexError, ValueError):
        raise SlxError(f"{path}: frame count is missing") from None
    if len(lines) < 2 + 3 * count:
        raise SlxError(f"{path}: lists {count} frames but describes only {(len(lines) - 2) // 3}")
    entries: List[FrameEntry] = []
    for i in range(count):
        anchor, mask_name, image_name = lines[2 + 3 * i: 5 + 3 * i]
        try:
            x, y = (int(value) for value in anchor.split(","))
        except ValueError:
            raise SlxError(f"{path}: bad anchor '{anchor}' for frame {i + 1}") from None
        entries.append(FrameEntry((x, y), mask_name, image_name))
    return SlxProject(path, lines[0], tuple(entries))


class SlxWriter:
    """Writes a project frame by frame; the ``.slx`` file is written on :meth:`close`.

    Nothing existing is replaced unless ``overwrite`` is set.
    """

    def __init__(self, folder: PathLike, name: str, header: str = HEADER,
                 overwrite: bool = False) -> None:
        self.folder = Path(folder)
        self.path = self.folder / f"{name}.slx"
        self.header = header
        self.overwrite = overwrite
        self.entries: List[FrameEntry] = []
        self._check_free(self.path)
        self.folder.mkdir(parents=True, exist_ok=True)

    def add(self, frame: Frame, image_name: str, mask_name: str) -> None:
        for name, picture in ((image_name, frame.image), (mask_name, frame.mask)):
            target = self.folder / name
            self._check_free(target)
            Image.fromarray(picture).save(target)
        self.entries.append(FrameEntry(frame.anchor, mask_name, image_name))

    def close(self) -> Path:
        write_index(self.path, self.header, self.entries)
        return self.path

    def _check_free(self, target: Path) -> None:
        if not self.overwrite and target.exists():
            raise FileExistsError(f"{target} already exists - it was not replaced. "
                                  f"Allow overwriting (--overwrite) or choose another "
                                  f"output folder.")

    def __enter__(self) -> "SlxWriter":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        if exc_type is None:
            self.close()


def write_index(path: PathLike, header: str, entries: List[FrameEntry]) -> None:
    """Write the ``.slx`` text file itself."""
    lines = [header, str(len(entries))]
    for entry in entries:
        lines += [f"{entry.anchor[0]},{entry.anchor[1]}", entry.mask_name, entry.image_name]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(CRLF.join(lines) + CRLF)


def _read_bitmap(path: Path) -> np.ndarray:
    if not path.is_file():
        raise SlxError(f"bitmap not found: {path}")
    with Image.open(path) as picture:
        return np.asarray(picture.convert("RGB"))
