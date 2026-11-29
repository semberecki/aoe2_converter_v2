"""Command line: ``python -m mandala <command> ...``."""
from __future__ import annotations

import argparse
import sys
import time
from typing import List, Optional

from . import compare, pipeline, sld, slx
from .farms import LAYOUTS, LINE_WIDTH, FarmOutlines
from .icon import TOP, Icon
from .range_ring import STROKE_WIDTH, RangeRing


def _add_pipeline_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("sources", nargs="+", metavar="SOURCE",
                        help="an .slx file, a folder holding one, or an .sld file")
    parser.add_argument("-o", "--out", required=True, metavar="FOLDER",
                        help="output folder; each result goes to FOLDER/<name>/<name>.slx")
    parser.add_argument("--sld", action="store_true",
                        help="also write the result as FOLDER/<name>.sld")
    parser.add_argument("--bmp", action="store_true",
                        help="store the pictures as BMP instead of PNG (the same pixels in "
                             "far larger files)")
    parser.add_argument("--name", metavar="NAME",
                        help="name the result NAME instead of after its source, e.g. after "
                             "the game's file it is to replace (with one SOURCE only)")
    parser.add_argument("--overwrite", action="store_true",
                        help="replace existing files (without it nothing existing is touched)")
    parser.add_argument("--workers", type=int, metavar="N",
                        help="share the frames out between at most N processes (default: one "
                             "a core, up to 32; 1: no other processes). The result is the same.")


def _run_pipeline(args: argparse.Namespace, operations) -> int:
    if args.name and len(args.sources) > 1:
        raise ValueError("--name names one result: give one SOURCE with it")
    for source in args.sources:
        started = time.perf_counter()
        result = pipeline.run(source, args.out, operations, to_sld=args.sld,
                              overwrite=args.overwrite, log=print, png=not args.bmp,
                              workers=args.workers, name=args.name)
        print(f"  -> {result.slx}")
        if result.sld:
            print(f"  -> {result.sld}")
        print(f"  {result.frames} frames in {time.perf_counter() - started:.1f} s")
    return 0


def _range(args: argparse.Namespace) -> int:
    return _run_pipeline(args, [RangeRing(args.tiles, args.darkness, args.width,
                                          args.footprint)])


def _farms(args: argparse.Namespace) -> int:
    return _run_pipeline(args, [FarmOutlines(farms=LAYOUTS[args.around], darkness=args.darkness,
                                             width=args.width)])


def _icon(args: argparse.Namespace) -> int:
    return _run_pipeline(args, [Icon(args.picture, args.width, args.top)])


def _compare(args: argparse.Namespace) -> int:
    different = other_layout = 0
    for diff in compare.compare_projects(args.first, args.second):
        other_layout += not diff.same_layout
        if diff.same_pixels:
            continue
        different += 1
        left, top, right, bottom = diff.box
        counts = f"{diff.image_pixels} image and {diff.mask_pixels} mask"
        if diff.damage_pixels:
            counts = (f"{diff.image_pixels} image, {diff.mask_pixels} mask and "
                      f"{diff.damage_pixels} damage mask")
        print(f"frame {diff.index}: {counts} pixels differ, all within "
              f"x {left}..{right}, y {top}..{bottom} of the anchor")
    if other_layout:
        print(f"{other_layout} frames differ in size or anchor; "
              f"they were laid over each other at the anchor")
    if different:
        print(f"{different} frames differ in their pixels")
    elif other_layout:
        print("the pixels are the same")
    else:
        print("identical")
    return 1 if different or other_layout else 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="mandala", description="Sprite tools for AoE2 DE mods.")
    commands = parser.add_subparsers(dest="command", required=True)

    ring = commands.add_parser("range", help="draw a range ring around a unit",
                               description="Draw a range ring on every frame of a sprite.")
    _add_pipeline_options(ring)
    ring.add_argument("--tiles", type=float, required=True,
                      help="the unit's range in tiles (mangonel: 7)")
    ring.add_argument("--darkness", type=int, default=255,
                      help="how dark the ring is, 0-255 (default: 255, black)")
    ring.add_argument("--width", type=float, default=STROKE_WIDTH,
                      help="thickness of the ring in pixels (default: %(default)g)")
    ring.add_argument("--footprint", type=float, default=1,
                      help="tiles along each side of what stands in the middle; the range "
                           "counts from their edge (default: 1, a unit; town center: 4)")
    ring.set_defaults(run=_range)

    farms = commands.add_parser(
        "farms", help="draw the farms that fit around a town center, mill or folwark",
        description="Draw the outlines of the eight farms around a building on every "
                    "frame of its sprite.")
    _add_pipeline_options(farms)
    farms.add_argument("--around", choices=sorted(LAYOUTS), default="town-center",
                       help="the building, which decides where the farms lie "
                            "(default: %(default)s)")
    farms.add_argument("--darkness", type=int, default=255,
                       help="how dark the lines are, 0-255 (default: 255, black)")
    farms.add_argument("--width", type=float, default=LINE_WIDTH,
                       help="thickness of the lines in pixels (default: %(default)g)")
    farms.set_defaults(run=_farms)

    icon = commands.add_parser("icon", help="draw an icon above a unit",
                               description="Draw an icon above the unit on every frame of a "
                                           "sprite.")
    _add_pipeline_options(icon)
    icon.add_argument("--picture", required=True, metavar="FILE",
                      help="the icon: a PNG file, see-through around the icon; pure blue "
                           "(0,0,255) in it becomes the player's colour")
    icon.add_argument("--width", type=int, metavar="N",
                      help="scale the icon to N pixels across (default: as large as it is)")
    icon.add_argument("--top", type=int, default=TOP, metavar="N",
                      help="the icon's top edge is N pixels above the anchor "
                           "(default: %(default)s)")
    icon.set_defaults(run=_icon)

    cmp_ = commands.add_parser("compare", help="compare two SLX projects frame by frame")
    cmp_.add_argument("first", help="an .slx file or a folder holding one")
    cmp_.add_argument("second")
    cmp_.set_defaults(run=_compare)

    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (slx.SlxError, sld.SldError, FileExistsError, ValueError) as problem:
        print(f"error: {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
