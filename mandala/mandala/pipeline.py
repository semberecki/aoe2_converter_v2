"""Pipelines: SLD -> SLX -> operations on every frame -> SLX -> SLD.

The operations always work on an SLX project; the SLD steps at either end are
optional and done by the smx-converter (see :mod:`mandala.sld`).

Files in the output folder ``out``::

    out/<name>/<name>.slx + pictures    the result
    out/<name>.sld                      the result as SLD, when asked for
    out/org/<name>/<name>.slx           the unchanged frames, when the source was an SLD

The pictures are PNG files unless BMP is asked for: the same pixels, but a
frame with a range ring is some 30 KB as PNG and 6.3 MB as BMP.

A project made from an SLD carries a copy of that SLD (``<name>.sld.original``),
and so does the result. The converter uses it to write the result back to an
SLD without loss: whatever the operations did not change comes back exactly.

The frames of an animation are shared out between several processes, one for
every core of the computer (up to 32) unless ``workers`` says otherwise (see
:mod:`mandala.workers`). The files written are the same either way.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Sequence, Tuple

from . import sld, slx, workers as processes
from .frame import Frame
from .slx import PathLike

Operation = Callable[[Frame], Frame]
Log = Callable[[str], None]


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
    operations: Tuple[Operation, ...]
    pictures: Optional[str]
    overwrite: bool

    def do(self, index: int) -> slx.FrameEntry:
        """Read a frame, apply the operations and write its pictures."""
        entry = self.project.entries[index]
        frame = self.project.load(entry)
        for operation in self.operations:
            frame = operation(frame)
        return slx.write_frame(self.folder, frame, slx.with_ending(entry.image_name, self.pictures),
                               slx.with_ending(entry.mask_name, self.pictures), self.overwrite)


_job: Optional[_Job] = None         # in a process started for a job: that job


def _start(job: _Job) -> None:
    global _job
    _job = job


def _do(index: int) -> slx.FrameEntry:
    return _job.do(index)


def process_slx(source: PathLike, out_dir: PathLike, operations: Sequence[Operation],
                overwrite: bool = False, pictures: Optional[str] = None,
                workers: Optional[int] = None) -> Path:
    """Apply the operations to every frame of an SLX project.

    The new project is written to ``out_dir/<name>/``. Its pictures are named
    as in the source; with ``pictures`` (".png" or ".bmp") they get that ending
    and are stored in that format. A copy of the SLD the source was made from,
    if the source has one, goes along. Returns the path of the new ``.slx`` file.

    ``workers`` is the number of processes the frames may be shared out
    between: None for one a core (up to :data:`mandala.workers.USUAL_LIMIT`),
    1 for this process alone. Operations that
    cannot be handed to another process (a lambda, a function defined inside
    another) are applied in this one.
    """
    project = slx.read_project(source)
    folder = Path(out_dir) / project.name
    if folder.resolve() == project.folder.resolve():
        raise slx.SlxError(f"{folder}: the output would replace the source project")
    job = _Job(project, folder, tuple(operations), pictures, overwrite)
    frames = range(len(project.entries))
    count = processes.worker_count(len(frames), workers)
    if count > 1 and not processes.can_be_sent(job):
        count = 1
    with slx.SlxWriter(folder, project.name, project.header, overwrite) as writer:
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
        png: bool = True, workers: Optional[int] = None) -> Result:
    """Run the whole pipeline on one ``.sld`` file or SLX project.

    ``png`` stores the pictures of everything written as PNG (the default) or,
    when False, as BMP. ``workers`` is the number of processes to use at most:
    None for one a core (up to :data:`mandala.workers.USUAL_LIMIT`), 1 for
    this process alone.
    """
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
        say(f"{source.name}: SLD -> SLX")
        source = sld.sld_to_slx(source, out_dir / "org", overwrite, png=png, workers=workers)
    project = slx.read_project(source)
    say(f"{project.name}: {len(project.entries)} frames")
    new_slx = process_slx(project.path, out_dir, operations, overwrite,
                          pictures=".png" if png else ".bmp", workers=workers)
    new_sld = None
    if to_sld:
        say(f"{project.name}: SLX -> SLD")
        if not project.original.is_file():
            say("  no copy of the original SLD in the source project: the SLD is packed anew "
                "as a whole, which changes some of the unit's pixels a little. Start from "
                "the .sld file to avoid that.")
        new_sld = sld.slx_to_sld(new_slx, out_dir, overwrite, log=converter_says,
                                 workers=workers)
    return Result(new_slx, new_sld, len(project.entries))
