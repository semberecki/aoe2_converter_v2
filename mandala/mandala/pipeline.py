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
                overwrite: bool = False, pictures: Optional[str] = None) -> Path:
    """Apply the operations to every frame of an SLX project.

    The new project is written to ``out_dir/<name>/``. Its pictures are named
    as in the source; with ``pictures`` (".png" or ".bmp") they get that ending
    and are stored in that format. A copy of the SLD the source was made from,
    if the source has one, goes along. Returns the path of the new ``.slx`` file.
    """
    project = slx.read_project(source)
    folder = Path(out_dir) / project.name
    if folder.resolve() == project.folder.resolve():
        raise slx.SlxError(f"{folder}: the output would replace the source project")
    with slx.SlxWriter(folder, project.name, project.header, overwrite) as writer:
        for entry, frame in project.frames():
            for operation in operations:
                frame = operation(frame)
            writer.add(frame, slx.with_ending(entry.image_name, pictures),
                       slx.with_ending(entry.mask_name, pictures))
        if project.original.is_file():
            writer.keep_original(project.original)
    return writer.path


def run(source: PathLike, out_dir: PathLike, operations: Sequence[Operation],
        to_sld: bool = False, overwrite: bool = False, log: Optional[Log] = None,
        png: bool = True) -> Result:
    """Run the whole pipeline on one ``.sld`` file or SLX project.

    ``png`` stores the pictures of everything written as PNG (the default) or,
    when False, as BMP.
    """
    say = log or (lambda message: None)

    def converter_says(line: str) -> None:
        # the converter's own account of the step, without what is said here already
        line = line.strip()
        if line and not line.startswith(("Reading ", "wrote ")):
            say(f"  {line}")

    source, out_dir = Path(source), Path(out_dir)
    if source.suffix.lower() == ".sld":
        say(f"{source.name}: SLD -> SLX")
        source = sld.sld_to_slx(source, out_dir / "org", overwrite, png=png)
    project = slx.read_project(source)
    if project.has_damage_masks():
        say(f"{project.name}: damage masks are not carried over to the result")
    say(f"{project.name}: {len(project.entries)} frames")
    new_slx = process_slx(project.path, out_dir, operations, overwrite,
                          pictures=".png" if png else ".bmp")
    new_sld = None
    if to_sld:
        say(f"{project.name}: SLX -> SLD")
        if not project.original.is_file():
            say("  no copy of the original SLD in the source project: the SLD is packed anew "
                "as a whole, which changes some of the unit's pixels a little. Start from "
                "the .sld file to avoid that.")
        new_sld = sld.slx_to_sld(new_slx, out_dir, overwrite, log=converter_says)
    return Result(new_slx, new_sld, len(project.entries))
