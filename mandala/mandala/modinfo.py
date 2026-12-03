"""Writing a mod's ``info.json`` so that the game keeps it readable.

The game rewrites every mod's ``info.json`` when it registers the mod, and it
does not keep the escaping of a double quote inside a text: it either cuts
the description at the first ``"`` or writes the quote unescaped, so that the
file is no longer JSON (seen 2026-12-03 on two installed mods). So no text of
an ``info.json`` written here holds an ASCII double quote: quoted words get
typographic quotes, "like this" -> “like this”.
"""
import json
import re
from pathlib import Path
from typing import Union

OPEN, CLOSE = "“", "”"


def plain(text: str) -> str:
    """``text`` with every ASCII double quote made typographic: pairs as “...”, a lone one as ”."""
    text = re.sub(r'"([^"\n]*)"', OPEN + r"\1" + CLOSE, text)
    return text.replace('"', CLOSE)


def clean(value):
    """``value`` (an info.json's content) with :func:`plain` applied to every text in it."""
    if isinstance(value, str):
        return plain(value)
    if isinstance(value, dict):
        return {clean(key): clean(item) for key, item in value.items()}
    if isinstance(value, list):
        return [clean(item) for item in value]
    return value


def write(path: Union[str, Path], info: dict, compact: bool = False) -> None:
    """Write ``info`` as the mod's info.json at ``path``, without ASCII double quotes in its texts.

    ``compact`` writes it on one line, as the game does; otherwise indented.
    """
    content = clean(info)
    text = (json.dumps(content, ensure_ascii=False, separators=(",", ":")) if compact
            else json.dumps(content, ensure_ascii=False, indent=1))
    Path(path).write_text(text, encoding="utf-8")
