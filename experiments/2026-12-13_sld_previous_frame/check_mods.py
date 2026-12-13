"""Which mod files carry the pixels of the wrong reading of flag 0x80?

    python check_mods.py list  <mods folder> <game graphics folder> <list.tsv>
    python check_mods.py check <data folder> <report.tsv> [processes]

list   goes through the SLD files of every "[sempire]" mod, looks up the game's file of the
       same name and writes the pairs whose game file has a flagged frame after a flagged
       frame (only there the two readings can differ). Quick: reads the headers only.
check  wants <data>/list.tsv, <data>/mods/<number>.sld and <data>/game/<name>: reads the
       game's file both ways and the mod's file as the game shows it, and counts, over the
       pixels where the two readings differ, whether the mod has the old or the new reading.
"""
import os
import struct
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "smx-converter")))


def chained(path):
    """(frames, flagged frames, longest run of flagged frames) of the main layer; None if unreadable"""
    try:
        buf = open(path, "rb").read()
        if buf[:4] != b"SLDX":
            return None
        _v, n, _z, unknown, _o = struct.unpack_from("<HHHHI", buf, 4)
        pos = 14 if unknown == 14 else 16
        run = worst = flagged = 0
        for _ in range(n):
            ftype = buf[pos + 8]
            pos += 12
            fl = 0
            for bit in (1, 2, 4, 8, 16):
                if not ftype & bit:
                    continue
                (size,) = struct.unpack_from("<I", buf, pos)
                if bit != 4:
                    fl |= buf[pos + 4 + (8 if bit in (1, 2) else 0)]
                pos += (size + 3) & ~3
            flagged += bool(fl & 0x80)
            run = run + 1 if fl & 0x80 else 0
            worst = max(worst, run)
        return n, flagged, worst
    except (OSError, struct.error, IndexError):
        return None


def make_list(mods, game, target):
    names = {f.lower(): f for f in os.listdir(game)}
    rows = []
    summary = {}
    for mod in sorted(os.listdir(mods)):
        if not mod.startswith("[sempire]"):
            continue
        s = summary.setdefault(mod, [0, 0, 0])
        for d, _, files in os.walk("\\\\?\\" + os.path.abspath(os.path.join(mods, mod))):
            for f in sorted(files):
                if not f.lower().endswith(".sld"):
                    continue
                s[0] += 1
                original = names.get(f.lower())
                if original is None:
                    s[1] += 1
                    continue
                c = chained(os.path.join(game, original))
                if c is None or c[2] < 2:
                    continue
                s[2] += 1
                rows.append((mod, os.path.join(d, f)[4:], os.path.join(game, original)))
    with open(target, "w", encoding="utf-8") as fh:
        for i, (mod, path, original) in enumerate(rows):
            fh.write(f"{i}\t{mod}\t{path}\t{original}\n")
    for mod, (n, unknown, cand) in summary.items():
        if n:
            print(f"{n:4d} SLD files, {unknown:4d} with no game file of that name, {cand:4d} to check  {mod}")
    print(len(rows), "pairs ->", target)


def frames(path, both):
    """Yield (anchor_x, anchor_y, picture read the new way, picture read the old way or None):
    pictures are height x width x 4, RGB of an invisible pixel 0."""
    import numpy as np
    from smxconv import sld as S
    buf = open(path, "rb").read()
    _v, n, _z, unknown, _o = struct.unpack_from("<HHHHI", buf, 4)
    pos = 14 if unknown == 14 else 16
    before = whole = None
    for _ in range(n):
        w, h, ax, ay, ftype, _ff, _idx = struct.unpack_from("<HHhhBBH", buf, pos)
        pos += 12
        new = np.zeros((h, w, 4), np.uint8)
        old = np.zeros((h, w, 4), np.uint8) if both else None
        for bit in (1, 2, 4, 8, 16):
            if not ftype & bit:
                continue
            data, pos = S._read_chunk(buf, pos)
            if bit != 1:
                continue
            layer = S._Layer(data, True)
            rgb, opaque = S.decode_bc1(layer.blocks)
            rgb[~opaque] = 0
            vals = np.concatenate([rgb, (opaque * 255).astype(np.uint8)[..., None]], axis=-1)
            S._place(new, layer, vals, whole)
            if both:
                S._place(old, layer, vals, before)
                before = old
            if not layer.flags & 0x80:
                whole = new
        yield ax, ay, new, old


def check(job):
    import numpy as np
    data, number, mod, path, original = job
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    try:
        game = frames(os.path.join(data, "game", original.replace("\\", "/").rsplit("/", 1)[-1]), True)
        made = list(frames(os.path.join(data, "mods", number + ".sld"), False))
        count = differing = px = is_old = is_new = neither = bad_frames = 0
        for i, (ax, ay, new, old) in enumerate(game):
            count += 1
            d = (new != old).any(-1)
            if not d.any():
                continue
            differing += 1
            if i >= len(made):
                continue
            mx, my, m, _ = made[i]
            ys, xs = np.nonzero(d)
            ty, tx = ys - ay + my, xs - ax + mx
            ok = (ty >= 0) & (ty < m.shape[0]) & (tx >= 0) & (tx < m.shape[1])
            got = np.zeros((len(ys), 4), np.int16)
            got[ok] = m[ty[ok], tx[ok]]
            o, nw = old[ys, xs].astype(np.int16), new[ys, xs].astype(np.int16)
            do, dn = np.abs(got - o).sum(1), np.abs(got - nw).sum(1)
            # the mod's pixel counts for a reading when it is clearly the nearer one and near
            # (a file packed anew differs by a few units in every colour)
            a = (do < dn) & (do <= 48)
            b = (dn < do) & (dn <= 48)
            px += len(ys)
            is_old += int(a.sum())
            is_new += int(b.sum())
            neither += int((~a & ~b).sum())
            bad_frames += int(a.sum()) > int(b.sum())
        return (mod, name, count, len(made), differing, px, is_old, is_new, neither, bad_frames, "")
    except Exception as problem:                     # one bad file must not stop the rest
        return (mod, name, 0, 0, 0, 0, 0, 0, 0, 0, f"{type(problem).__name__}: {problem}")


def run_check(data, target, processes):
    jobs = []
    for line in open(os.path.join(data, "list.tsv"), encoding="utf-8"):
        number, mod, path, original = line.rstrip("\n").split("\t")
        jobs.append((data, number, mod, path, original))
    with Pool(processes) as pool, open(target, "w", encoding="utf-8") as fh:
        fh.write("mod\tfile\tframes game\tframes mod\tframes where readings differ\tpixels differing\t"
                 "mod = old reading\tmod = new reading\tneither\tframes mostly old\tproblem\n")
        for done, row in enumerate(pool.imap_unordered(check, jobs, chunksize=1), 1):
            fh.write("\t".join(str(v) for v in row) + "\n")
            if done % 50 == 0:
                print(done, "of", len(jobs), flush=True)
    print("->", target)


if __name__ == "__main__":
    if sys.argv[1] == "list":
        make_list(*sys.argv[2:5])
    else:
        run_check(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 24)
