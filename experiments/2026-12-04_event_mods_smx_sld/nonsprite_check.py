"""Helpers shared by the checks of non-sprite files: read a JSON file, list shape differences."""
import json
from pathlib import Path


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig", errors="replace"))
    except Exception:
        return None


def walk(a, b, where, out, limit=12):
    """Differences in shape between two JSON values (a: the mod's, b: the game's)."""
    if len(out) >= limit:
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append("%s: key '%s' only in the game's file" % (where, k))
            elif k not in b:
                out.append("%s: key '%s' only in the mod's file" % (where, k))
            else:
                walk(a[k], b[k], where + "/" + str(k), out, limit)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append("%s: %d entries in the mod, %d in the game" % (where, len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, "%s[%d]" % (where, i), out, limit)
