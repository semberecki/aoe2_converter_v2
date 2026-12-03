"""Which files of the v1 mods still load, and the festive spearman vs units as heroes (scratch)."""
from pathlib import Path

LOCAL = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\local")
SUB = Path(r"C:\Users\Piotr\Games\Age of Empires 2 DE\76561198162687738\mods\subscribed")


def files(root):
    return {p.relative_to(root).as_posix().lower(): p for p in root.rglob("*") if p.is_file()}


pairs = [
    ("[sempire] map 21749_Simplified Minimap Colors", "[sempire] map 21749_Simplified Minimap Colors v2"),
    ("[sempire] 14940_GABES Vibrant Color Palette", "[sempire] 14940_GABES Vibrant Color Palette v2"),
    ("[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia",
     "[sempire] 17248_0xDB Ten Five One Grid + Dark Snow Ice Green Arabia v2"),
]
for v1, v2 in pairs:
    a, b = files(LOCAL / v1), files(LOCAL / v2)
    only = sorted(set(a) - set(b) - {"info.json", "thumbnail.jpg", "thumbnail.png"})
    print(f"== {v1}: {len(a)} files, {len(only)} not in v2")
    dirs = {}
    for n in only:
        d = n.rsplit("/", 1)[0] if "/" in n else "."
        dirs.setdefault(d, []).append(n.rsplit("/", 1)[-1])
    for d, names in dirs.items():
        print(f"   {d}: {len(names)}: {', '.join(names[:12])}{' ...' if len(names) > 12 else ''}")
    only2 = sorted(set(b) - set(a))
    print(f"   v2 only: {len(only2)}: {', '.join(n.rsplit('/', 1)[-1] for n in only2[:15])}")

print()
fest = files(LOCAL / "[sempire] official 52159_[Carnival2022] Festive Spearman Line - fixed")
hero = files(LOCAL / "[sempire] units as heroes resynced")
lost = sorted(n.rsplit("/", 1)[-1] for n in set(fest) & set(hero))
kept = sorted(n.rsplit("/", 1)[-1] for n in set(fest) - set(hero) if n.endswith(".sld"))
print("festive files that units as heroes overrides:", lost)
print("festive files that still show:", kept)
heroes_inf = sorted(n.rsplit("/", 1)[-1] for n in hero if "spearman" in n or "pikeman" in n or "halberdier" in n)
print("units as heroes spear-line files:", heroes_inf)
