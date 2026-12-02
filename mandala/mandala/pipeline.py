"""Pipelines: SLD -> SLX -> operations on every frame -> SLX -> SLD.

The operations always work on an SLX project; the SLD steps at either end are
optional and done by the smx-converter (see :mod:`mandala.sld`).

Files in the output folder ``out``::

    out/<name>/<name>.slx + pictures    the result
    out/<name>.sld                      the result as SLD, when asked for
    out/org/<name>/<name>.slx           the unchanged frames, when the source was an SLD

``<name>`` is the name of the source - of the ``.sld`` file or of the SLX
project - unless another is given: a sprite is found by the game under the
name of its file, and a source does not always carry the name it is to have
there.

The pictures are PNG files unless BMP is asked for: the same pixels, but a
frame with a range ring is some 30 KB as PNG and 6.3 MB as BMP.

A project made from an SLD carries a copy of that SLD (``<name>.sld.original``),
and so does the result. The converter uses it to write the result back to an
SLD without loss: whatever the operations did not change comes back exactly.

An operation takes a frame and returns the new frame. One that does something
else to every frame (:class:`mandala.label.Labels`) says so with an attribute
``numbered = True`` and is then also given the frame's number, from 0.
:class:`EachFrame` gives every frame operations of its own.

The frames of an animation are shared out between several processes, one for
every core of the computer (up to 32) unless ``workers`` says otherwise (see
:mod:`mandala.workers`). The files written are the same either way.
"""
from __future__ import annotations

import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Sequence, Tuple

from . import sld, slx, workers as processes
from .frame import Frame
from .slx import PathLike

Operation = Callable[[Frame], Frame]
Log = Callable[[str], None]


def _apply(operation: Operation, frame: Frame, index: int) -> Frame:
    if getattr(operation, "numbered", False):
        return operation(frame, index)     # it does something else to every frame
    return operation(frame)


@dataclass(frozen=True)
class EachFrame:
    """Frame operation: frame N goes through the operations ``operations[N]``, in
    order (none: it stays as it is). For frames that each need something of their
    own - another scale, another place."""
    operations: Tuple[Tuple[Operation, ...], ...]
    numbered = True

    def __call__(self, frame: Frame, index: int) -> Frame:
        if index >= len(self.operations):
            raise ValueError(f"there are no operations for frame {index + 1}: only for "
                             f"{len(self.operations)}")
        for operation in self.operations[index]:
            frame = _apply(operation, frame, index)
        return frame


@dataclass(frozen=True)
class Result:
    slx: Path                       # the .slx file of the result
    sld: Optional[Path]             # the result as SLD, if one was written
    frames: int


@dataclass(frozen=True)
class _Job:
    """What is done to every frame of a project, and where the result goes."""
    project: slx.SlxProject
    folder: Path
    name: str                       # of the new project
    operations: Tuple[Operation, ...]
    pictures: Optional[str]
    overwrite: bool

    def named(self, picture: str) -> str:
        """What a picture of the source is called in the new project."""
        if picture.startswith(self.project.name):       # as pictures are: <project>_01.png
            picture = self.name + picture[len(self.project.name):]
        return slx.with_ending(picture, self.pictures)

    def do(self, index: int) -> slx.FrameEntry:
        """Read a frame, apply the operations and write its pictures."""
        entry = self.project.entries[index]
        frame = self.project.load(entry)
        for operation in self.operations:
            frame = _apply(operation, frame, index)
        return slx.write_frame(self.folder, frame, self.named(entry.image_name),
                               self.named(entry.mask_name), self.overwrite)


_job: Optional[_Job] = None         # in a process started for a job: that job


def _start(job: _Job) -> None:
    global _job
    _job = job


def _do(index: int) -> slx.FrameEntry:
    return _job.do(index)


def _checked(name: Optional[str]) -> Optional[str]:
    """A name given for a result, if it can be the name of a file."""
    if name is not None and (not name or Path(name).name != name or Path(name).suffix):
        raise ValueError(f"'{name}' cannot name a result: give a plain name, without a "
                         f"folder and without an ending")
    return name


def process_slx(source: PathLike, out_dir: PathLike, operations: Sequence[Operation],
                overwrite: bool = False, pictures: Optional[str] = None,
                workers: Optional[int] = None, name: Optional[str] = None) -> Path:
    """Apply the operations to every frame of an SLX project.

    The new project is written to ``out_dir/<name>/``. It and its pictures are
    named as the source, or after ``name`` if one is given; with ``pictures``
    (".png" or ".bmp") the pictures get that ending and are stored in that
    format. A copy of the SLD the source was made from, if the source has one,
    goes along. Returns the path of the new ``.slx`` file.

    ``workers`` is the number of processes the frames may be shared out
    between: None for one a core (up to :data:`mandala.workers.USUAL_LIMIT`),
    1 for this process alone. Operations that
    cannot be handed to another process (a lambda, a function defined inside
    another) are applied in this one.
    """
    project = slx.read_project(source)
    name = _checked(name) or project.name
    folder = Path(out_dir) / name
    if folder.resolve() == project.folder.resolve():
        raise slx.SlxError(f"{folder}: the output would replace the source project")
    job = _Job(project, folder, name, tuple(operations), pictures, overwrite)
    frames = range(len(project.entries))
    count = processes.worker_count(len(frames), workers)
    if count > 1 and not processes.can_be_sent(job):
        count = 1
    with slx.SlxWriter(folder, name, project.header, overwrite) as writer:
        if count > 1:
            with processes.pool(count, _start, (job,)) as pool:
                for entry in pool.map(_do, frames):         # in the frames' order
                    writer.list_frame(entry)
        else:
            for index in frames:
                writer.list_frame(job.do(index))
        if project.original.is_file():
            writer.keep_original(project.original)
    return writer.path


def run(source: PathLike, out_dir: PathLike, operations: Sequence[Operation],
        to_sld: bool = False, overwrite: bool = False, log: Optional[Log] = None,
        png: bool = True, workers: Optional[int] = None,
        name: Optional[str] = None) -> Result:
    """Run the whole pipeline on one ``.sld`` file or SLX project.

    ``png`` stores the pictures of everything written as PNG (the default) or,
    when False, as BMP. ``workers`` is the number of processes to use at most:
    None for one a core (up to :data:`mandala.workers.USUAL_LIMIT`), 1 for
    this process alone. ``name`` names everything that is written - the
    result, its SLD, and the unchanged frames of a source SLD; left out, it is
    the name of the source.
    """
    name = _checked(name)
    say = log or (lambda message: None)
    if workers is None:
        workers = processes.usual()

    def converter_says(line: str) -> None:
        # the converter's own account of the step, without what is said here already
        line = line.strip()
        if line and not line.startswith(("Reading ", "wrote ")):
            say(f"  {line}")

    source, out_dir = Path(source), Path(out_dir)
    if source.suffix.lower() == ".sld":
        say(f"{source.name}: SLD -> SLX" + (f", as {name}" if name else ""))
        with tempfile.TemporaryDirectory() as temp:
            if name and name != source.stem:
                # the converter names a project after the file it is given
                source = Path(shutil.copyfile(source, Path(temp) / f"{name}.sld"))
            source = sld.sld_to_slx(source, out_dir / "org", overwrite, png=png, workers=workers)
    project = slx.read_project(source)
    name = name or project.name
    say(f"{name}: {len(project.entries)} frames")
    new_slx = process_slx(project.path, out_dir, operations, overwrite,
                          pictures=".png" if png else ".bmp", workers=workers, name=name)
    new_sld = None
    if to_sld:
        say(f"{name}: SLX -> SLD")
        if not project.original.is_file():
            say("  no copy of the original SLD in the source project: the SLD is packed anew "
                "as a whole, which changes some of the unit's pixels a little. Start from "
                "the .sld file to avoid that.")
        new_sld = sld.slx_to_sld(new_slx, out_dir, overwrite, log=converter_says,
                                 workers=workers)
    return Result(new_slx, new_sld, len(project.entries))
