"""SLX projects: an ``.slx`` text file plus two pictures per frame.

    SLX 0.5
    <number of frames>
    <anchor x>,<anchor y>
    <data mask picture>
    <image picture>
    ...

The pictures are BMP or PNG files, as their names say. A PNG holds the same
pixels as the BMP would - magenta background, nothing see-through - in a much
smaller file.

A building's frame can have a damage mask as well. It is not listed in the
``.slx`` file but found by its name, the data mask's with ``_dmg`` added
(``house_01d.bmp`` -> ``house_01d_dmg.bmp``); the smx-converter's own picture
of an SLD's damage colours is named ``..._dmg_sld``. Both are read with the
frame and written with it.

Frames are read and written one at a time, so a project never has to fit into
memory as a whole (an animation can have close to a thousand frames).

A project made from an SLD by the smx-converter also holds a copy of that SLD,
``<name>.sld.original``. With it the converter can write the project back to an
SLD without loss, so the copy is passed on to every project made from this one.
"""
from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, List, Optional, Tuple, Union

import numpy as np
from PIL import Image

from .frame import Frame

PathLike = Union[str, Path]

HEADER = "SLX 0.5"
CRLF = "\r\n"                           # SLX Studio writes Windows line ends
PICTURE_ENDINGS = (".bmp", ".png")
ORIGINAL_SUFFIX = ".sld.original"       # the smx-converter's name for its copy of the SLD


class SlxError(ValueError):
    pass


def damage_name(mask_name: str) -> str:
    """SLX Studio's name for a frame's damage mask: the data mask's, with ``_dmg``."""
    mask = Path(mask_name)
    return str(mask.with_name(mask.stem + "_dmg" + mask.suffix))


def sld_damage_name(mask_name: str) -> str:
    """The smx-converter's name for a frame's SLD damage colours."""
    mask = Path(mask_name)
    return str(mask.with_name(mask.stem + "_dmg_sld" + mask.suffix))


def with_ending(name: str, ending: Optional[str]) -> str:
    """A picture's file name with another ending (".png", ".bmp"); None leaves it as it is."""
    if ending is None:
        return name
    if ending not in PICTURE_ENDINGS:
        raise ValueError(f"pictures are stored as .bmp or .png, not '{ending}'")
    return str(Path(name).with_suffix(ending))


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

    @property
    def original(self) -> Path:
        """Where the copy of the SLD this project was made from lies, if there is one."""
        return self.folder / (self.name + ORIGINAL_SUFFIX)

    def load(self, entry: FrameEntry) -> Frame:
        def if_there(name: str) -> Optional[np.ndarray]:
            path = self.folder / name
            return _read_bitmap(path) if path.is_file() else None

        return Frame(_read_bitmap(self.folder / entry.image_name),
                     _read_bitmap(self.folder / entry.mask_name), entry.anchor,
                     if_there(damage_name(entry.mask_name)),
                     if_there(sld_damage_name(entry.mask_name)))

    def frames(self) -> Iterator[Tuple[FrameEntry, Frame]]:
        for entry in self.entries:
            yield entry, self.load(entry)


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
        """Write a frame's pictures (see :func:`write_frame`) and list the frame."""
        self.list_frame(write_frame(self.folder, frame, image_name, mask_name, self.overwrite))

    def list_frame(self, entry: FrameEntry) -> None:
        """List a frame whose pictures :func:`write_frame` has put into the folder already.

        Frames are listed in the order they are added, whoever wrote the pictures
        and when: several processes can write them at the same time.
        """
        self.entries.append(entry)

    def keep_original(self, source: PathLike) -> Path:
        """Put a copy of the SLD the frames come from into the project (see the module's notes)."""
        target = self.folder / (self.path.stem + ORIGINAL_SUFFIX)
        self._check_free(target)
        shutil.copyfile(source, target)
        return target

    def close(self) -> Path:
        write_index(self.path, self.header, self.entries)
        return self.path

    def _check_free(self, target: Path) -> None:
        _check_free(target, self.overwrite)

    def __enter__(self) -> "SlxWriter":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        if exc_type is None:
            self.close()


def write_frame(folder: PathLike, frame: Frame, image_name: str, mask_name: str,
                overwrite: bool = False) -> FrameEntry:
    """Write a frame's pictures into ``folder``; the ending of each name picks BMP or PNG.

    The damage masks, if the frame has any, are named after the data mask.
    Nothing existing is replaced unless ``overwrite`` is set. Returns the frame
    as the ``.slx`` file is to list it.
    """
    folder = Path(folder)
    for name, picture in ((image_name, frame.image), (mask_name, frame.mask),
                          (damage_name(mask_name), frame.damage),
                          (sld_damage_name(mask_name), frame.sld_damage)):
        target = folder / name
        if target.suffix.lower() not in PICTURE_ENDINGS:
            raise SlxError(f"{name}: pictures are stored as .bmp or .png")
        _check_free(target, overwrite)
        if picture is not None:
            Image.fromarray(picture).save(target)
        elif target.is_file():
            # a damage mask of the project being replaced: left there, it
            # would be taken for this frame's
            target.unlink()
        if overwrite:
            # the same picture in the other format, from the project being
            # replaced, would only take up room next to the new one
            for ending in PICTURE_ENDINGS:
                twin = target.with_suffix(ending)
                if ending != target.suffix.lower() and twin.is_file():
                    twin.unlink()
    return FrameEntry(frame.anchor, mask_name, image_name)


def _check_free(target: Path, overwrite: bool) -> None:
    if not overwrite and target.exists():
        raise FileExistsError(f"{target} already exists - it was not replaced. "
                              f"Allow overwriting (--overwrite) or choose another "
                              f"output folder.")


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
