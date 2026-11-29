"""Pipelines: SLD -> SLX -> operations on every frame -> SLX -> SLD.

The operations always work on an SLX project; the SLD steps at either end are
optional and done by the smx-converter (see :mod:`mandala.sld`).

Files in the output folder ``out``::

    out/<name>/<name>.slx + bitmaps     the result
    out/<name>.sld                      the result as SLD, when asked for
    out/org/<name>/<name>.slx           the unchanged frames, when the source was an SLD
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Sequence

from . import sld, slx
from .frame import Frame
from .slx import PathLike

Operation = Callable[[Frame], Frame]
Log = Callable[[str], None]


@dataclass(frozen=True)
class Result:
    slx: Path                       # the .slx file of the result
    sld: Optional[Path]             # the result as SLD, if one was written
    frames: int


def process_slx(source: PathLike, out_dir: PathLike, operations: Sequence[Operation],
                overwrite: bool = False) -> Path:
    """Apply the operations to every frame of an SLX project.

    The new project is written to ``out_dir/<name>/``, its bitmaps named as in
    the source. Returns the path of the new ``.slx`` file.
    """
    project = slx.read_project(source)
    folder = Path(out_dir) / project.name
    if folder.resolve() == project.folder.resolve():
        raise slx.SlxError(f"{folder}: the output would replace the source project")
    with slx.SlxWriter(folder, project.name, project.header, overwrite) as writer:
        for entry, frame in project.frames():
            for operation in operations:
                frame = operation(frame)
            writer.add(frame, entry.image_name, entry.mask_name)
    return writer.path


def run(source: PathLike, out_dir: PathLike, operations: Sequence[Operation],
        to_sld: bool = False, overwrite: bool = False, log: Optional[Log] = None) -> Result:
    """Run the whole pipeline on one ``.sld`` file or SLX project."""
    say = log or (lambda message: None)
    source, out_dir = Path(source), Path(out_dir)
    if source.suffix.lower() == ".sld":
        say(f"{source.name}: SLD -> SLX")
        source = sld.sld_to_slx(source, out_dir / "org", overwrite)
    project = slx.read_project(source)
    if project.has_damage_masks():
        say(f"{project.name}: damage masks are not carried over to the result")
    say(f"{project.name}: {len(project.entries)} frames")
    new_slx = process_slx(project.path, out_dir, operations, overwrite)
    new_sld = None
    if to_sld:
        say(f"{project.name}: SLX -> SLD")
        new_sld = sld.slx_to_sld(new_slx, out_dir, overwrite)
    return Result(new_slx, new_sld, len(project.entries))
