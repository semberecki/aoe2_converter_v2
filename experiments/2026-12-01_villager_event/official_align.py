"""Do the official decays keep the game's directions? For each direction's frames, the SMX frame
(of the same direction) each is most like; '.' = empty frame, '=' = same frame number as the SMX."""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "smx-converter"))
sys.path.insert(0, str(ROOT / "new_mandala/experiments/2026-12-01_villager_event"))
import smxconv
from official_map import overlap

SRC = ROOT / "new_mandala/input_data/4_units_animals/villager_event"
GR = "resources/_common/drs/graphics"
OFF_STEW = SRC / "60286_[Villager] Herdable Stew" / GR
OFF_BANQ = SRC / "60287_[Villager] Boar Banquet" / GR
SMX_STEW = SRC / "[sempire] sld 94072_Villager Event - Herdable Stew" / GR / "smx"
SMX_BANQ = SRC / "[sempire] sld 94070_Villager Event - Boar Banquet" / GR / "smx"


def row(off, smx, per, d):
    out = []
    for k in range(per):
        f = off[d * per + k]
        if not f.alpha.any():
            out.append(".")
            continue
        cands = range(d * per, d * per + per)
        j = max(cands, key=lambda c: overlap(f, smx[c])[0]) - d * per
        out.append("=" if j == k else str(j))
    return " ".join(out)


for label, off_path, smx_path, per in (
        ("cow decay (30)", OFF_STEW / "a_herd_cow_brown_decayA_x1.sld", SMX_STEW / "a_herd_cow_brown_decayA_x1.smx", 30),
        ("turkey decay (45)", OFF_STEW / "a_herd_turkey_decayA_x1.sld", SMX_STEW / "a_herd_turkey_decayA_x1.smx", 45),
        ("goat decay (60)", OFF_STEW / "a_herd_goat_decayA_x1.sld", SMX_STEW / "a_herd_goat_decayA_x1.smx", 60),
        ("boar decayA (30)", OFF_BANQ / "a_hunt_boar_decayA_x1.sld", SMX_BANQ / "a_hunt_boar_decayA_x1.smx", 30)):
    off, smx = smxconv.read_sprite(off_path).frames, smxconv.read_sprite(smx_path).frames
    empty_smx = [k for k in range(per) if not smx[k].alpha.any()]
    print(f"\n{label}: official {len(off)}, SMX {len(smx)} frames; SMX direction 0 empty at {empty_smx}")
    for d in (0, 1, 7, 15):
        print(f"  direction {d:2d}: {row(off, smx, per, d)}")
    tail = off[16 * per:]
    print(f"  after the 16 directions: {len(tail)} frames, empty {[not t.alpha.any() for t in tail]}")
