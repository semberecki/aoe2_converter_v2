"""Small edits to the game's interface layout files (widgetui/*.json), done on the text.

A layout is JSON: widgets, each ``{"Widget": {"Type": ..., "Name": ...,
"ChildWidgets": [...]}}``. Editing the text instead of loading and writing
it again keeps everything else in a file as it was - spacing, tabs, the
order of keys - so a mod's file differs from its earlier version only where
it was edited.

    text = widget_block(game_text, "StatIconHpLoss")         # the widget, as the game writes it
    text = insert_after(mod_text, "StatIconHpRegeneration", block)
    text = set_value(text, ("ViewPort", "width"), 200, widget="StatIconRange")
    text = add_value(text, ("AccessibilityTextOverride",), "IDS_SED2_TITLE_MENU",
                     widget="Menu", after="ViewPort")         # a key the widget lacks
    get_value(text, ("Collection", "ViewPort", "height"))     # from the top of the file

A path is a list of keys and list indices; with ``widget`` it starts inside
that widget's ``"Widget"`` object, otherwise at the top of the file. Names
of widgets must be unique in the file (child labels are reached through
their parent: ``("ChildWidgets", 0, "Widget", "ViewPort", "yorigin")``).
"""
import json
import re


def _skip_string(text: str, i: int) -> int:
    """Index after the string that starts at text[i] (a double quote)."""
    i += 1
    while text[i] != '"':
        i += 2 if text[i] == "\\" else 1
    return i + 1


def _skip_space(text: str, i: int) -> int:
    while text[i] in " \t\r\n":
        i += 1
    return i


def _value_end(text: str, i: int) -> int:
    """Index after the JSON value that starts at text[i]."""
    if text[i] == '"':
        return _skip_string(text, i)
    if text[i] in "{[":
        depth = 0
        while True:
            c = text[i]
            if c == '"':
                i = _skip_string(text, i)
                continue
            if c in "{[":
                depth += 1
            elif c in "}]":
                depth -= 1
                if depth == 0:
                    return i + 1
            i += 1
    m = re.compile(r"[^,\]}\s]+").match(text, i)          # number, true, false, null
    return m.end()


def _members(text: str, start: int):
    """(key or index, value start, value end) of the object or list at text[start]."""
    opening = text[start]
    i = _skip_space(text, start + 1)
    index = 0
    while text[i] not in "}]":
        if opening == "{":
            key_end = _skip_string(text, i)
            key = json.loads(text[i:key_end])
            i = _skip_space(text, _skip_space(text, key_end) + 1)      # past the colon
        else:
            key, index = index, index + 1
        end = _value_end(text, i)
        yield key, i, end
        i = _skip_space(text, end)
        if text[i] == ",":
            i = _skip_space(text, i + 1)


def _find(text: str, start: int, path) -> tuple:
    """(start, end) of the value at path below the object or list at text[start]."""
    end = _value_end(text, start)
    for step in path:
        for key, s, e in _members(text, start):
            if key == step:
                start, end = s, e
                break
        else:
            raise KeyError(f"{step!r} not found (path {tuple(path)})")
    return start, end


def _wrapper(text: str, name: str) -> tuple:
    """(start, end) of the ``{"Widget": {...}}`` element of the widget called name."""
    found = []

    def walk(start):
        if text[start] not in "{[":
            return
        members = list(_members(text, start))
        if text[start] == "{":
            for key, s, e in members:
                if key == "Widget" and text[s] == "{":
                    names = [json.loads(text[a:b]) for k, a, b in _members(text, s) if k == "Name"]
                    if names == [name]:
                        found.append((start, _value_end(text, start)))
        for _, s, _ in members:
            walk(s)

    walk(_skip_space(text, 0))
    if len(found) != 1:
        raise KeyError(f"{len(found)} widgets called {name!r}")
    return found[0]


def _start(text: str, widget) -> int:
    if widget is None:
        return _skip_space(text, 0)
    return _find(text, _wrapper(text, widget)[0], ["Widget"])[0]


def widget_block(text: str, name: str) -> str:
    """The text of the widget called name, from its opening to its closing brace."""
    start, end = _wrapper(text, name)
    return text[start:end]


def has_widget(text: str, name: str) -> bool:
    try:
        _wrapper(text, name)
    except KeyError:
        return False
    return True


def insert_after(text: str, sibling: str, block: str) -> str:
    """text with block put into the list of widgets right after the widget called sibling.

    The block goes on a line of its own, indented as the sibling, with the
    file's line ends (CRLF in the game's files)."""
    start, end = _wrapper(text, sibling)
    line_start = text.rfind("\n", 0, start) + 1
    indent = text[line_start:start] if not text[line_start:start].strip() else ""
    newline = "\r\n" if "\r\n" in text else "\n"
    block = block.replace("\r\n", "\n").replace("\n", newline)
    return text[:end] + "," + newline + indent + block + text[end:]


def get_value(text: str, path, widget: str = None):
    """The value at path, as Python."""
    s, e = _find(text, _start(text, widget), path)
    return json.loads(text[s:e])


def set_value(text: str, path, value, widget: str = None) -> str:
    """text with the value at path replaced (by a number, string or boolean)."""
    s, e = _find(text, _start(text, widget), path)
    return text[:s] + json.dumps(value) + text[e:]


def add_value(text: str, path, value, widget: str = None, after: str = None) -> str:
    """text with a new key (the last of path) put into the object path leads to.

    It goes on a line of its own right after the member called after (the
    last member if None), indented as that member's line."""
    *parent, key = path
    start, _ = _find(text, _start(text, widget), parent)
    members = list(_members(text, start))
    if any(k == key for k, _, _ in members):
        raise KeyError(f"{key!r} is there already")
    anchors = [m for m in members if m[0] == after] if after is not None else members[-1:]
    if not anchors:
        raise KeyError(f"{after!r} not found")
    _, value_start, value_end = anchors[0]
    line_start = text.rfind("\n", 0, value_start) + 1
    line = text[line_start:value_start]
    indent = line[:len(line) - len(line.lstrip())]
    newline = "\r\n" if "\r\n" in text else "\n"
    member = f"{json.dumps(key)}: {json.dumps(value)}"
    return text[:value_end] + "," + newline + indent + member + text[value_end:]
