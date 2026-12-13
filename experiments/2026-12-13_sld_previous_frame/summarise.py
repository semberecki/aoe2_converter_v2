"""Sum mods_report.tsv by mod."""
import csv, sys
from collections import defaultdict
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
mods = defaultdict(list)
for r in rows: mods[r["mod"]].append(r)
print(f"{'files':>5} {'old':>5} {'new':>5} {'?':>4} {'px old':>9} {'px new':>9} {'px neither':>10} {'worst file: old px per frame':40s} mod")
for mod, rs in sorted(mods.items()):
    old = new = unk = 0; po = pn = pq = 0; worst = (0, "")
    for r in rs:
        o, n, q = int(r["mod = old reading"]), int(r["mod = new reading"]), int(r["neither"])
        po += o; pn += n; pq += q
        if r["frames game"] != r["frames mod"] or q > 3 * (o + n): unk += 1
        elif o > n: old += 1
        else: new += 1
        per = o / max(1, int(r["frames where readings differ"]))
        if per > worst[0]: worst = (per, r["file"])
    print(f"{len(rs):5d} {old:5d} {new:5d} {unk:4d} {po:9d} {pn:9d} {pq:10d} {worst[1][:30]:30s} {worst[0]:8.0f}  {mod[:70]}")
