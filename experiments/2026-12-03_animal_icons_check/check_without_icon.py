"""A group's results against the same operations without the icon: away from the icon, nothing
may differ. For groups whose frames are packed into the SLD anew (scaled, ringed), where
check_icons.py's comparison with the game's file is too strict.

Run on super from the mandala folder:
    .venv/bin/python ../experiments/2026-12-03_animal_icons_check/check_without_icon.py GROUP

The results without the icon are written to without_icon/<group> in this folder and deleted
when the check is done.
"""
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, "scripts")
sys.path.insert(0, str(HERE))
from check_ring_chickens import check  # noqa: E402 - (reference, result, icon) -> pixels away from icon


def main():
    import unit_icons as u
    from mandala import run
    group = sys.argv[1]
    jobs, _ = u.plan(u.chosen([group]))
    reference = HERE / "without_icon" / group
    try:
        work = []
        for job in jobs:
            before = [op for op in job.operations if op is not job.icon]
            result = run(job.source, reference, before, to_sld=True, overwrite=True, png=False)
            work.append((result.sld, u.OUTPUT / job.source.parent.name / job.source.name, job.icon))
        with ProcessPoolExecutor(16) as pool:
            for name, said in pool.map(check, work):
                print(f"{name}: {said}", flush=True)
    finally:
        shutil.rmtree(HERE / "without_icon", ignore_errors=True)


if __name__ == "__main__":
    main()
