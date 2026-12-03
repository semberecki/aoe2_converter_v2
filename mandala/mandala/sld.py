"""SLD <-> SLX, done by the smx-converter (its ``smxconv`` package).

``smxconv`` is used when it is installed. Otherwise it is taken from the
folder named by the environment variable ``SMX_CONVERTER_DIR`` or, failing
that, from a folder ``smx-converter`` found next to one of this project's
parent folders.
"""
from __future__ import annotations

import os
import struct
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Callable, Optional, Sequence

from .slx import PathLike

ENV_VAR = "SMX_CONVERTER_DIR"
SIGNATURE = b"SLDX"                     # the first bytes of every SLD file


class SldError(RuntimeError):
    """A conversion the smx-converter could not do (bad file, existing output, ...)."""


class ConverterNotFound(SldError):
    pass


def _candidates():
    if os.environ.get(ENV_VAR):
        yield Path(os.environ[ENV_VAR])
    for parent in Path(__file__).resolve().parents:
        yield parent / "smx-converter"


def _smxconv():
    try:
        import smxconv
        return smxconv
    except ImportError:
        pass
    for folder in _candidates():
        if (folder / "smxconv" / "__init__.py").is_file():
            sys.path.insert(0, str(folder))
            import smxconv
            return smxconv
    raise ConverterNotFound(
        "SLD files need the smx-converter. Install it (pip install -e <its folder>) "
        f"or set {ENV_VAR} to its folder.")


def _convert(function: str, source: PathLike, out_dir: PathLike, overwrite: bool,
             **options) -> Path:
    smxconv = _smxconv()
    options = {name: value for name, value in options.items() if value is not None}
    try:
        return Path(getattr(smxconv, function)(source, out_dir, overwrite=overwrite, **options))
    except smxconv.ConvertError as problem:
        raise SldError(str(problem)) from problem
    except TypeError as problem:
        if "unexpected keyword argument" not in str(problem):
            raise
        # an smx-converter from before PNG pictures, exact write-back or several processes
        raise SldError(f"the smx-converter that was found is too old for this ({problem}); "
                       f"update it") from problem


def _several(workers: int) -> Optional[int]:
    """``workers`` as the converter is to be told: nothing at all for 1, its own way of working."""
    return None if workers == 1 else workers


def sld_to_slx(source: PathLike, out_dir: PathLike, overwrite: bool = False,
               png: bool = True, workers: int = 1) -> Path:
    """SLD -> SLX project ``out_dir/<name>/<name>.slx``. Returns the ``.slx`` path.

    The pictures are PNG files, or BMP with ``png=False``. The converter also
    puts a copy of the SLD into the project (``<name>.sld.original``).
    ``workers`` is the number of processes it may share the frames out between.
    """
    return _convert("sld_to_slx", source, out_dir, overwrite, png=True if png else None,
                    workers=_several(workers))


def read_frames(source: PathLike) -> list:
    """The frames of an SLD file as the smx-converter reads them, each cut down
    to what is drawn in it: ``anchor_x``, ``anchor_y``, ``alpha`` (which pixels
    belong to the picture), ``rgb``, ``player``, ``shadow``.
    """
    _smxconv()
    from smxconv import sld as sld_format
    return sld_format.read_sld(os.fspath(source), crop=True).frames


def slx_frames(source: PathLike) -> list:
    """The frames of an SLD or SMX file as an SLX project made from it would hold
    them, without writing one: a list of :class:`mandala.frame.Frame`.

    A building's damage mask is there in both forms, also when it comes from an
    SMX file (which stores no SLD damage colours of its own: they are worked
    out as the converter does when it writes that SMX as an SLD).
    """
    from .frame import Frame                        # here: frame does not need the converter
    smxconv = _smxconv()
    try:
        sprite = smxconv.read_sprite(source)
    except smxconv.ConvertError as problem:
        raise SldError(str(problem)) from problem
    frames = []
    for frame in sprite.frames:
        if frame.damage is None:
            frame.damage, frame.damage_alpha = frame.damage_rgb()
        pictures = smxconv.frame_images(frame)
        frames.append(Frame(pictures.image, pictures.mask, (frame.anchor_x, frame.anchor_y),
                            pictures.damage, pictures.sld_damage))
    return frames


def slx_to_sld(source: PathLike, out_dir: PathLike, overwrite: bool = False,
               original: Optional[PathLike] = None,
               log: Optional[Callable[[str], None]] = None, workers: int = 1) -> Path:
    """SLX project -> ``out_dir/<name>.sld``. Returns the SLD path.

    With the SLD the project was made from, everything that was not changed
    comes back exactly. The converter finds the copy in the project folder on
    its own; ``original`` names another file. ``log`` gets the converter's
    messages, which say how much was taken over unchanged. ``workers`` is the
    number of processes it may share the frames out between.
    """
    return _convert("slx_to_sld", source, out_dir, overwrite,
                    original=None if original is None else os.fspath(original), log=log,
                    workers=_several(workers))


def frame_count(source: PathLike) -> int:
    """How many frames an SLD file has, as its first bytes say."""
    try:
        with open(source, "rb") as handle:
            head = handle.read(8)
    except OSError as problem:
        raise SldError(f"{source}: cannot be read ({problem.strerror})") from problem
    if len(head) < 8 or head[:4] != SIGNATURE:
        raise SldError(f"{source}: not an SLD file")
    return struct.unpack_from("<H", head, 6)[0]


@dataclass(frozen=True)
class Picked:
    """An SLD written by :func:`pick_frames` or :func:`write_frames`."""
    path: Path
    frames: int
    blocks: int             # the blocks of 4 x 4 pixels it holds
    packed_anew: int        # those of them that are not, byte for byte, the source's


def _files():
    """The converter's SLD reader and writer, checked to be new enough."""
    _smxconv()
    try:
        from smxconv import sld as files
        files.Original                              # noqa: B018 - only there in new versions
        return files
    except (ImportError, AttributeError) as problem:
        raise SldError(f"the smx-converter that was found is too old for this ({problem}); "
                       f"update it") from problem


def read_stored(source: PathLike) -> list:
    """The frames of an SLD file, each with its blocks as the file stores them
    (``frame.raw``), so that :func:`write_frames` can take them over unchanged.
    Each frame's canvas is cut down to what is drawn in it, along the blocks.
    """
    return _read_stored(source).frames


def _read_stored(source: PathLike):
    source = Path(source)
    if not source.is_file():
        raise SldError(f"{source}: no such file")
    files = _files()
    try:
        return files.read_sld(os.fspath(source), keep_raw=True, crop=True)
    except (TypeError, AttributeError) as problem:
        raise SldError(f"the smx-converter that was found is too old for this ({problem}); "
                       f"update it") from problem
    except (ValueError, IndexError, OSError, struct.error) as problem:
        raise SldError(f"cannot read {source}: {problem}") from problem


def read_sprite_frames(source: PathLike) -> list:
    """The frames of an SLD, SMX or SLX file as the smx-converter reads them
    (``anchor_x``, ``anchor_y``, ``rgb``, ``alpha``, ``player``, ``shadow``).
    """
    smxconv = _smxconv()
    try:
        return smxconv.read_sprite(source).frames
    except smxconv.ConvertError as problem:
        raise SldError(str(problem)) from problem


def write_frames(target: PathLike, frames: Sequence, overwrite: bool = False,
                 opacity: int = 255) -> Picked:
    """Write the SLD ``target`` from frames in the converter's form, in this order.

    A frame read by :func:`read_stored` is written as its file has it: its
    blocks are taken over byte for byte. Any other frame (from an SMX file, or
    changed) is packed. ``Picked.packed_anew`` counts the blocks packed.
    """
    target, frames = Path(target), list(frames)
    if target.suffix.lower() != ".sld":
        raise ValueError(f"{target}: the file to write must end in .sld")
    if not frames:
        raise ValueError("no frames to write")
    if target.exists() and not overwrite:
        raise FileExistsError(f"{target} already exists - it was not replaced. "
                              f"Allow overwriting or choose another output folder.")
    smxconv = _smxconv()
    files = _files()

    def original(_index, frame):
        return frame, (None if frame.raw is None else files.Original(frame.raw))

    target.parent.mkdir(parents=True, exist_ok=True)
    # written under another name first, so that a run that is stopped does not
    # leave half a file behind
    part = target.with_name(target.name + ".part")
    try:
        tally = files.write_sld(os.fspath(part), smxconv.Sprite(frames, opacity),
                                originals=original)
        os.replace(part, target)
    finally:
        if part.exists():
            part.unlink()
    blocks = sum(total for _kept, total in tally.values())
    kept = sum(kept for kept, _total in tally.values())
    return Picked(target, len(frames), blocks, blocks - kept)


def move(source: PathLike, target: PathLike, right: int = 0, down: int = 0,
         overwrite: bool = False) -> Picked:
    """Write the SLD ``target`` as ``source``, every frame drawn ``right`` and ``down``
    pixels further from its anchor (negative: left, up).

    Only the anchors change: every block of 4 x 4 pixels is taken over byte for
    byte, by any number of pixels (the pipeline would pack a frame anew when
    it moves by other than a multiple of 4).
    """
    source, target = Path(source), Path(target)
    if target.suffix.lower() != ".sld":
        raise ValueError(f"{target}: the file to write must end in .sld")
    stored = _read_stored(source)
    frames = [replace(frame, anchor_x=frame.anchor_x - right,
                                  anchor_y=frame.anchor_y - down) for frame in stored.frames]
    return write_frames(target, frames, overwrite, stored.opacity)


def pick_frames(source: PathLike, target: PathLike, frames: Sequence[int],
                overwrite: bool = False) -> Picked:
    """Write the SLD ``target`` from frames of the SLD ``source``.

    ``frames`` lists the source's frames, counted from 0, in the order the new
    file is to have them. A frame can be listed several times, or not at all.

    Every frame is written as the source has it: its blocks of 4 x 4 pixels
    are taken over byte for byte, nothing is packed a second time. Only its
    canvas is cut down to what is drawn in it, along the grid of those blocks.
    ``Picked.packed_anew`` counts the blocks for which that was not possible -
    none, for the game's files (since the converter's fix of 2026-12-03 also
    for the mills whose damage blocks reach past the building).
    """
    source, target, frames = Path(source), Path(target), list(frames)
    if target.suffix.lower() != ".sld":
        raise ValueError(f"{target}: the file to write must end in .sld")
    if not frames:
        raise ValueError("no frames were picked")
    if target.exists() and not overwrite:
        raise FileExistsError(f"{target} already exists - it was not replaced. "
                              f"Allow overwriting or choose another output folder.")
    stored = _read_stored(source)
    there = len(stored.frames)
    for index in frames:
        if not 0 <= index < there:
            raise ValueError(f"{source.name} has the frames 0 to {there - 1}; "
                             f"there is no frame {index}")
    return write_frames(target, [stored.frames[index] for index in frames], overwrite,
                        stored.opacity)
