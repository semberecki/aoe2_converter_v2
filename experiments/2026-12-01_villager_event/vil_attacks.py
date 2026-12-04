import sys, collections
sys.path.insert(0, sys.argv[1] + "/new_mandala/mandala")
from mandala import genie
data = genie.load(sys.argv[1] + "/new_mandala/input_data/4_units_animals/villager_event/game/empires2_x2_p1.dat")
for sex in ("male", "female"):
    for task in ("villager", "lumberjack", "hunter", "shepherd", "builder", "farmer", "forager", "fisherman", "miner_gold", "miner_stone"):
        name = f"u_vil_{sex}_{task}_attackA_x1"
        for g in genie.graphics(data, name):
            users = collections.Counter(a.unit for a in genie.attacks(data, g.id))
            proj = {a.projectile for a in genie.attacks(data, g.id)}
            print(f"{name:36s} id {g.id:5d} frames {g.frames:3d} x {g.angles} dur {g.frame_duration:.4f} hits {g.sound_frames} projectiles {sorted(proj)} used by {dict(users)}")
