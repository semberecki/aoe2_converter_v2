"""Check SLDs written by scripts/unit_icons.py against the game's SLDs they were made from.

Run on super from the mandala folder:
    .venv/bin/python ../experiments/2026-12-03_animal_icons_check/check_icons.py GROUP ...
    .venv/bin/python ../experiments/2026-12-03_animal_icons_check/check_icons.py stand-ins

For a group without operations before the icon, per frame: every pixel of the
icon is there, in the icon's colours, not player colour; the unit's shape is
the same; nothing differs from the source away from the icon (its box grown to
SLD blocks). For a group that is scaled first (unlurable), the same against the
source scaled by this program: the icon complete, the unit's shape as scaled,
nothing new away from the icon.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, "scripts")


def laid(frame, left, top, width, height):
    y, x = top - frame.anchor_y, left - frame.anchor_x

    def put(layer, shape, kind):
        out = np.zeros((height, width) + shape, kind)
        if layer is not None:
            out[y:y + frame.height, x:x + frame.width] = layer
        return out

    return (put(frame.alpha, (), bool), put(frame.rgb, (3,), np.uint8),
            put(frame.player, (), np.uint8), put(frame.shadow, (), np.uint8))


def expected_frames(source, before, org):
    """The source's frames as the operations before the icon leave them, as the converter's frames.

    Without such operations: the game's SLD as it is. With them: the SLX project
    the pipeline started from (``org``), with the operations applied.
    """
    from mandala import sld, slx
    if not before:
        return sld.read_frames(source), True
    from smxconv import frame_from_images
    project = slx.read_project(org)
    frames = []
    for entry in project.entries:
        frame = project.load(entry)
        for operation in before:
            frame = operation(frame)
        frames.append(frame_from_images(frame.image, frame.mask, anchor=frame.anchor))
    return frames, False


def check(job):
    source, result, icon, before, org = job
    from mandala import sld
    sld._smxconv()
    (was, exact), now = expected_frames(source, before, org), sld.read_frames(result)
    if len(was) != len(now):
        return result.name, [f"{len(was)} frames became {len(now)}"], {}
    problems = []
    stats = dict(frames=len(now), over_unit=0, changed_near=0, overlap_frames=0,
                 colour_error=0.0, colour_pixels=0)
    px = icon.pixels() if icon else None
    half = px.width // 2 - getattr(icon, "shift", 0) if px else 0     # the icon's left of the anchor
    for index, (old, new) in enumerate(zip(was, now)):
        top_needed = icon.top if icon else 0
        left = max(old.anchor_x, new.anchor_x, half)
        top = max(old.anchor_y, new.anchor_y, top_needed)
        width = left + max(old.width - old.anchor_x, new.width - new.anchor_x,
                           (px.width - half) if px else 0)
        height = top + max(old.height - old.anchor_y, new.height - new.anchor_y,
                           (px.height - icon.top) if px else 0)
        o_alpha, o_rgb, o_player, o_shadow = laid(old, left, top, width, height)
        n_alpha, n_rgb, n_player, n_shadow = laid(new, left, top, width, height)
        solid = np.zeros((height, width), bool)
        near = np.zeros((height, width), bool)
        if px:
            where = (slice(top - icon.top, top - icon.top + px.height),
                     slice(left - half, left - half + px.width))
            solid[where] = px.solid
            near[max(0, where[0].start - 3):where[0].stop + 3,
                 max(0, where[1].start - 3):where[1].stop + 3] = True
            if not n_alpha[solid].all():
                problems.append(f"frame {index}: {int((~n_alpha[solid]).sum())} icon pixels missing")
            if n_player[solid].any():
                problems.append(f"frame {index}: icon pixels in player colour")
            wanted = np.zeros((height, width, 3), np.uint8)
            wanted[where] = px.colour
            stats["colour_error"] += float(np.abs(n_rgb[solid].astype(int) - wanted[solid]).sum())
            stats["colour_pixels"] += int(solid.sum()) * 3
        if not np.array_equal(n_alpha & ~solid, o_alpha & ~solid):
            problems.append(f"frame {index}: the unit's shape is not as expected "
                            f"({int(((n_alpha ^ o_alpha) & ~solid).sum())} pixels)")
        rest = ~solid
        if exact:
            differs = rest & ((((n_rgb != o_rgb).any(axis=2) | (n_player != o_player)) & o_alpha)
                              | (n_shadow != o_shadow))
        else:
            # packed anew: colours may move by SLD's rounding, shadows exist where expected
            differs = rest & (((np.abs(n_rgb.astype(int) - o_rgb).max(axis=2) > 24) & o_alpha)
                              | ((n_shadow > 0) != (o_shadow > 0)))
        if (differs & ~near).any():
            problems.append(f"frame {index}: {int((differs & ~near).sum())} pixels changed away "
                            f"from the icon")
        stats["changed_near"] += int(differs.sum())
        covered = int((solid & o_alpha).sum())
        stats["over_unit"] += covered
        stats["overlap_frames"] += covered > 0
    return result.name, problems, stats


def stand_ins():
    """The jobs of scripts/stand_in_animals.py: each result against the animal it shows (retimed)."""
    import stand_in_animals as s
    from pathlib import Path
    from mandala import sld
    work, heights = [], {}
    for folder, replaced, instead, animations in s.ANIMALS:
        for animation, shown, pattern, icon in animations:
            name = (s.GAME / replaced.format(animation)).stem
            source = Path(str(instead).format(shown))
            if pattern is not s.AS_IT_IS:
                source = s.OUTPUT / folder / "retimed" / f"{name}.sld"
            result = s.OUTPUT / folder / f"{name}.sld"
            if icon is None:
                same = source.read_bytes() == result.read_bytes()
                print(f"{result.name}: no icon, {'the same bytes as' if same else 'DIFFERS from'} "
                      f"{source.name}, {sld.frame_count(result)} frames")
                continue
            work.append((source, result, s.placed(icon, heights), (), None))
    # the Golden Sheep mod's sheep, with the herdables' icon (scripts/golden_sheep_icons.py)
    import golden_sheep_icons as g
    for name in g.ANIMATIONS:
        work.append((g.SOURCE / f"{name}.sld", g.OUTPUT / f"{name}.sld", s.placed(g.ICON, heights),
                     (), None))
    return work


def main():
    import unit_icons as u
    if sys.argv[1:] == ["stand-ins"]:
        work = stand_ins()
    else:
        jobs, _ = u.plan(u.chosen(sys.argv[1:]))
        work = [(job.source, u.OUTPUT / job.source.parent.name / job.source.name, job.icon,
                 tuple(op for op in job.operations if op is not job.icon),
                 u.OUTPUT / job.source.parent.name / "org" / job.source.stem) for job in jobs]
    bad = frames = 0
    with ProcessPoolExecutor(24) as pool:
        for name, problems, stats in pool.map(check, work):
            frames += stats.get("frames", 0)
            print(f"{name}: {stats.get('frames')} frames, icon over the unit in "
                  f"{stats.get('overlap_frames')} ({stats.get('over_unit')} px), changed beside the "
                  f"icon {stats.get('changed_near')} px, icon colour off by "
                  f"{stats.get('colour_error', 0) / max(1, stats.get('colour_pixels', 0)):.2f}",
                  flush=True)
            for problem in problems[:5]:
                print("   PROBLEM", problem)
            bad += bool(problems)
    print(f"checked {len(work)} animations, {frames} frames: {bad} with problems")


if __name__ == "__main__":
    main()
