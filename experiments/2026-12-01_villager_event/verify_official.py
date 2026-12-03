"""Check the rebuilt stew and banquet frame by frame against the game's and the official files.

Death: every frame but the last of a direction is the game's, the last is the official
picture of that direction, what follows the directions is the game's. Decay: the official
frames (less LEADING), as many as the game's file has. Pictures compared on the anchor,
player colour and shadow included. Also: every direction of a decay starts with a full frame.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/mandala"))
sys.path.insert(0, str(ROOT / "new_mandala/mandala/scripts"))
sys.path.insert(0, str(ROOT / "new_mandala/experiments/2026-12-01_villager_event"))
import smxconv
import villager_event_mods as ve
from official_food import same
from mandala import genie

data = genie.load(ve.DATA)
bad = 0
checked = 0
for job in ve.jobs(data):
    if job.kind == "boxer":
        continue
    out = smxconv.read_sprite(job.target).frames
    game = smxconv.read_sprite(job.game).frames
    src = smxconv.read_sprite(job.source).frames[job.leading:]
    sp = len(src) // 16
    if len(out) != len(game):
        print(f"{job.target.name}: {len(out)} frames, the game's {len(game)}")
        bad += 1
        continue
    if job.kind == "death":
        expected = []
        for d in range(16):
            expected += game[d * job.per:(d + 1) * job.per - 1] + [src[d * sp + sp - 1]]
        expected += game[16 * job.per:]
    else:
        expected = src[:len(game)] + [src[-1]] * max(0, len(game) - len(src))
        starts = [d for d in range(16) if not out[d * job.per].alpha.any()]
        if starts:
            print(f"{job.target.name}: directions {starts} begin empty")
            bad += 1
    wrong = [i for i, (a, b) in enumerate(zip(out, expected)) if not same(a, b)]
    checked += len(out)
    if wrong:
        print(f"{job.target.name}: {len(wrong)} frames differ, e.g. {wrong[:5]}")
        bad += 1
print(f"{checked} frames checked, {bad} files with problems")
