r"""The Elite Mameluke's own rider on the Savar's mailed horse, with a range ring.

The Elite Mameluke rides a camel, which moves in its own way and has 60 frames
a direction where the Savar's horse has 30 or 45. So here the rider is not
changed in place, as Shah Ismail is in ismail_on_savar.py, but carried over:

1. the horse: the Savar's frame without its rider, the hole closed with saddle
   and mail (ismail_on_savar.compose with bare=True), and what is still left
   of the Savar - shield, arm, blade - taken off (tidy);
2. the rider: cut out of the Elite Mameluke's frame (elite_rider). All there is
   in the player's colour is his; helmet, veil, mail, arms and sword are the
   grey things that hang on to it. The camel's rolls and bags are grey too,
   but they are behind him and low;
3. the middle of his robe is put a little under where the Savar's chest was
   (POSES of ismail_on_savar.py). Walking, the camel's own steps are taken out
   and the horse's put in; standing and attacking he moves as he did on the
   camel. From the front his legs go behind the horse's neck.

Each of the Mameluke's 60 frames in a direction takes the horse's frame the
earlier mods show at that moment (standing still for idle, the blow on frame
24 for the attack). Dying and lying dead are the Savar's own, with his gold in
the player's colour, as in ismail_on_savar.py.

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\elite_on_savar.py preview    pictures only
    .venv\Scripts\python.exe scripts\elite_on_savar.py            the SLD files and the mod

Written to output/33_ismail_on_savar/elite_rider:

    hero/u_cav_elite_on_savar_<animation>_x2.sld    the new unit, 60 frames a direction
    <MOD>/...                                       the mod: the Elite Mameluke's files
    preview_<animation>.png                         Elite Mameluke, Savar and the result
    parts_<animation>.png                           (with "parts") him alone and the bare horse too
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ismail_on_savar as swap  # noqa: E402
from ismail_on_savar import (Canvas, as_frame, blades, chest, closed, dilate, grow, opened,  # noqa: E402
                             robed)
from mandala import RangeRing, modinfo, run, sld  # noqa: E402
from mandala.retime import frame_order  # noqa: E402

# ---------------------------------------------------------------- settings
ROOT = swap.ROOT
ELITE = ROOT / "input/game/06_mameluke/mame_elite/u_cam_mameluke_elite_{}_x2.sld"
OUTPUT = ROOT / "output/33_ismail_on_savar/elite_rider"
HERO = "u_cav_elite_on_savar_{}_x2.sld"
MOD = "[sempire] Elite Mameluke rider on Savar horse"
LIVING = ("idleA", "walkA", "attackA")
NEUTRAL = 45            # colours less saturated than this are steel, not camel
LAP = 10                # grey things lower than this under the middle of his robe are bags
DOWN = 16               # the middle of his robe is this far below the chest of POSES
FRONT = 8               # and this much lower seen from the front, his legs behind the horse's head
SEAT = 14               # there the horse's neck begins this far below the chest
# -------------------------------------------------------------------------


def elite_rider(c, direction):
    """The Elite Mameluke without his camel, and the middle of his robe.

    All there is in the player's colour is his: robe, sleeves, trousers. Helmet,
    veil, mail and arms are grey - the camel is brown and red - and hang on to
    the robe above his lap; lower down the grey things are the camel's bags."""
    r, g, b, lum, sat = c.tones()
    team = c.team
    if team.sum() < 50:
        return team, None
    shape = team.shape
    rows = np.arange(shape[0])[:, None]
    body = opened(team, 2) if opened(team, 2).any() else team
    ys, xs = np.nonzero(body)
    mx, my = float(np.median(xs)), float(np.median(ys))
    plain = c.alpha & ~team
    near = swap.ellipse(shape, mx, my - 12, 80, 75)
    upper = rows < my + LAP
    neutral = plain & (sat < NEUTRAL) & ((lum > 70) | (r - b < 14))
    bright = plain & (lum > 150) & (sat < NEUTRAL)
    # what the camel carries is behind him: the white rolls, thick; the dark bags, lower
    # than his lap. Forward of him and low are only his head and arm when he strikes.
    columns = np.arange(shape[1])[None, :]
    angle = direction * math.pi / 8
    behind = (columns - mx) * math.cos(angle) + 2 * (rows - my) * math.sin(angle) < 4
    white = plain & (sat < NEUTRAL) & (lum > 135)
    rolls = dilate(opened(white, 2), 5) & behind & (rows > ys.min() + 6)
    light = neutral & (lum > 80) & ~rolls & (upper | ~behind)
    dark = neutral & (lum <= 80) & (upper | ~behind)        # his veil - and the camel's bags
    bags = dilate(opened(dark & ~upper, 5), 4)
    dark &= upper | ~bags
    thick = opened(light | dark, 1)                         # the reins are thinner
    thick |= dilate(opened(bright, 1), 2) & bright & ~rolls
    thick |= bright & (rows < my - 12) & ~rolls             # a raised blade seen edge-on is thin too
    skin = plain & (r > 140) & (r - b > 25) & (r - b < 110) & (g > 0.55 * r) & (g < 0.92 * r)
    gold = plain & (r > 150) & (g > 105) & (b < 0.6 * r)
    held = thick | ((skin & dilate(thick, 3)) | (gold & dilate(thick, 2))) & upper
    steel = grow(dilate(team, 2) & thick & upper, held & near)
    # the sword: a grey piece a hilt away from his arm, and the hilt between them
    loose = thick & near & ~steel & (rows < my + 45)
    sword = grow(dilate(steel, 7) & loose & (upper | bright), loose)
    hilt = closed(steel | sword, 4) & plain & dilate(sword, 6) & ~(r > 1.6 * g)    # not the red rug
    # his yellow boots at the hem
    boots = grow(dilate(team, 2) & gold, gold & dilate(team, 6))
    rider = team | steel | sword | hilt
    if boots.sum() < 90:
        rider |= boots
    rider = closed(rider, 1) & c.alpha
    return grow(team, rider), (mx, my)


def long_parts(mask, length=17):
    """What of ``mask`` holds a straight line of ``length`` pixels: a blade does, mail's glints do not."""
    found = np.zeros_like(mask)
    half = length // 2
    for sx, sy in ((1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (2, -1), (1, 2), (1, -2)):
        scale = max(abs(sx), abs(sy))
        steps = [(round(k * sx / scale), round(k * sy / scale)) for k in range(-half, half + 1)]
        whole = mask.copy()
        for dx, dy in steps:
            whole &= np.roll(mask, (dy, dx), (0, 1))
        for dx, dy in steps:
            found |= np.roll(whole, (dy, dx), (0, 1))
    return found & mask


def tidy(horse, cx, cy, direction):
    """Take off the bare horse what is left of the Savar: shield, arms, the sword."""
    r, g, b, lum, sat = horse.tones()
    shape = horse.alpha.shape
    ax, ay = cx + Canvas.AX, cy + Canvas.AY
    rows = np.arange(shape[0])[:, None]
    angle = direction * math.pi / 8
    head = (swap.ellipse(shape, ax + 45 * math.cos(angle), ay + 22 * math.sin(angle) - 8, 24, 24)
            | swap.ellipse(shape, ax + 58 * math.cos(angle), ay + 30 * math.sin(angle) + 4, 26, 26))
    plain = horse.alpha & ~horse.team
    mail = plain & (sat < 30) & (lum > 45) & (swap.roughness(horse, lum) > 18)
    junk = plain & ~closed(mail, 1) & swap.ellipse(shape, ax, ay - 8, 55, 50) & (rows < ay + 14)
    smooth_bright = plain & (lum > 165) & (sat < 46) & (swap.roughness(horse, lum, 1) < 34)
    junk |= (dilate(opened(smooth_bright, 1), 2) & smooth_bright     # his blade; the reins are thinner
             & swap.ellipse(shape, ax, ay, 100, 85))
    # a blade in the shade is grey, but all of it: mail has a dark hole every few pixels
    solid = opened(plain & (sat < 46) & (lum > 115), 1)
    junk |= dilate(long_parts(solid), 2) & plain & (lum > 100) & swap.ellipse(shape, ax, ay, 100, 85)
    junk = dilate(junk, 1) & horse.alpha & ~head
    left = horse.alpha & ~junk
    # the horse is what hangs on to its body thickly; the crumbs up in the air do not
    core = opened(left, 3)
    core = grow(core & ((rows > ay + 20) | head), core)
    left = grow(core, left & dilate(core, 4))
    junk = horse.alpha & ~left
    horse.alpha = left
    horse.rgb[junk], horse.player[junk] = 0, 0
    swap.mail_fill(horse, junk & closed(left, 5), mail & left)
    return horse


def smooth(values, around):
    """Each value as the mean of itself and its neighbours; ``around`` joins the ends."""
    values = np.asarray(values, float)
    if len(values) < 5:
        return values
    padded = np.pad(values, 2, mode="wrap" if around else "edge")
    return np.convolve(padded, np.ones(5) / 5, mode="valid")


def horse_frames(action, length=60):
    """Which of the horse's frames, counted from 0 in a direction, goes with each of the 60."""
    there = sld.frame_count(Path(str(swap.SAVAR).format(action)))
    order = frame_order(swap.pattern(action, there // 16), there)
    return [index % (there // 16) for index in order[:length]]


def direction_frames(job):
    """The new frames of one direction of one animation: all 60, or those of job[2]."""
    action, direction = job[:2]
    sld._files()
    elite = sld.read_frames(Path(str(ELITE).format(action)))
    savar = sld.read_frames(Path(str(swap.SAVAR).format(action)))
    stride, there = len(elite) // 16, len(savar) // 16
    if action not in LIVING:
        return [robed(savar[direction * there + p], action, direction, p) for p in horse_frames(action)]
    wanted = list(job[2]) if len(job) > 2 else list(range(stride))
    ismail = sld.read_frames(Path(str(swap.ISMAIL).format(action)))
    phases = horse_frames(action, stride)
    riders = [elite_rider(Canvas(elite[direction * stride + n]), direction) for n in range(stride)]
    known = [n for n, (_, at) in enumerate(riders) if at is not None]
    xs = np.interp(range(stride), known, [riders[n][1][0] for n in known])
    ys = np.interp(range(stride), known, [riders[n][1][1] for n in known])
    laps = ys.copy()                # where his lap is in each frame of his own
    if action == "walkA":           # the camel's own steps are taken out, the horse's put in
        xs, ys = smooth(xs, True), smooth(ys, True)
    else:                           # the camel stands; he moves as he did on it
        xs, ys = np.full(stride, np.median(xs)), np.full(stride, np.median(ys))
    horses, frames = {}, []
    for n in wanted:
        phase = phases[n]
        if phase not in horses:
            index = direction * there + phase
            horse, gone = swap.compose(ismail[index], savar[index], action, direction, phase, bare=True)
            horses[phase] = tidy(horse, *chest(action, direction, phase), direction)
        horse = horses[phase]
        e = Canvas(elite[direction * stride + n])
        cx, cy = chest(action, direction, phase)
        dx = int(round(cx + Canvas.AX - xs[n]))
        front = direction in (3, 4, 5)
        dy = int(round(cy + Canvas.AY + DOWN + (FRONT if front else 0) - ys[n]))
        rider = np.roll(riders[n][0], (dy, dx), (0, 1))
        if front:                   # the horse's neck and head are before his legs
            rows = np.arange(rider.shape[0])[:, None]
            legs = rows > laps[n] + dy + 4          # when he strikes, the rest of him is low too
            rider &= (rows < cy + Canvas.AY + SEAT) | ~horse.alpha | ~legs
        c = Canvas.__new__(Canvas)
        c.rgb, c.alpha = horse.rgb.copy(), horse.alpha.copy()
        c.player, c.shadow = horse.player.copy(), horse.shadow
        c.rgb[rider] = np.roll(e.rgb, (dy, dx), (0, 1))[rider]
        c.player[rider] = np.roll(e.player, (dy, dx), (0, 1))[rider]
        c.alpha |= rider
        if len(job) > 2:            # for the pictures of parts(): the pieces as well
            cut = Canvas(elite[direction * stride + n])
            cut.alpha &= riders[n][0]
            frames.append((cut, horse, c))
        else:
            frames.append(as_frame(c, savar[direction * there + phase]))
    return frames


def parts(action, moments=(0, 20, 40)):
    """A picture of the pieces: the Elite Mameluke, him alone, the bare horse, the result."""
    sld._files()
    elite = sld.read_frames(Path(str(ELITE).format(action)))
    stride = len(elite) // 16
    with ProcessPoolExecutor(max_workers=min(32, os.cpu_count() or 1)) as pool:
        made = list(pool.map(direction_frames, [(action, d, moments) for d in range(16)]))
    zoom, cw, ch, top = 2, 150, 170, 95
    sheet = Image.new("RGB", (8 * 4 * cw * zoom, 2 * len(moments) * ch * zoom), "#596252")
    for m, n in enumerate(moments):
        for d in range(16):
            shown = (Canvas(elite[d * stride + n]),) + made[d][m]
            for k, c in enumerate(shown):
                image = swap.picture(c, zoom).crop(((c.AX - cw // 2) * zoom, top * zoom,
                                                    (c.AX + cw // 2) * zoom, (top + ch) * zoom))
                sheet.paste(image, (((d % 8) * 4 + k) * cw * zoom, (m * 2 + d // 8) * ch * zoom), image)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUTPUT / f"parts_{action}.png")
    return OUTPUT / f"parts_{action}.png"


def preview(action, moments=(0, 20, 40)):
    sld._files()
    elite = sld.read_frames(Path(str(ELITE).format(action)))
    savar = sld.read_frames(Path(str(swap.SAVAR).format(action)))
    stride, there = len(elite) // 16, len(savar) // 16
    phases = horse_frames(action, stride)
    with ProcessPoolExecutor(max_workers=min(32, os.cpu_count() or 1)) as pool:
        made = list(pool.map(direction_frames, [(action, d) for d in range(16)]))
    zoom, cw, ch, top = 3, 190, 180, 90
    sheet = Image.new("RGB", (4 * 3 * cw * zoom, 4 * len(moments) * ch * zoom), "#596252")
    for m, n in enumerate(moments):
        for d in range(16):
            shown = (Canvas(elite[d * stride + n]), Canvas(savar[d * there + phases[n]]), Canvas(made[d][n]))
            for k, c in enumerate(shown):
                image = swap.picture(c, zoom).crop(((c.AX - cw // 2) * zoom, top * zoom,
                                                    (c.AX + cw // 2) * zoom, (top + ch) * zoom))
                sheet.paste(image, (((d % 4) * 3 + k) * cw * zoom, (m * 4 + d // 4) * ch * zoom), image)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sheet.save(OUTPUT / f"preview_{action}.png")
    return OUTPUT / f"preview_{action}.png"


def build():
    sld._files()
    ring = RangeRing(swap.TILES, swap.DARKNESS, swap.WIDTH)
    graphics = OUTPUT / MOD / swap.GRAPHICS
    graphics.mkdir(parents=True, exist_ok=True)
    jobs = [(action, d) for action in swap.ACTIONS for d in range(16)]
    with ProcessPoolExecutor(max_workers=min(32, os.cpu_count() or 1)) as pool:
        pieces = dict(zip(jobs, pool.map(direction_frames, jobs)))
    for action in swap.ACTIONS:
        frames = [f for d in range(16) for f in pieces[action, d]]
        frames.append(frames[-1])               # the Mameluke's files hold one frame more
        stored = sld._read_stored(Path(str(swap.SAVAR).format(action)))
        hero = OUTPUT / "hero" / HERO.format(action)
        sld.write_frames(hero, frames, overwrite=True, opacity=stored.opacity)
        print(f"{hero.name}: {len(frames)} frames", flush=True)
        for replaced in ((action, "attackB") if action == "attackA" else (action,)):
            game = Path(str(ELITE).format(replaced))
            if sld.frame_count(game) != len(frames):
                raise SystemExit(f"{game.name} has {sld.frame_count(game)} frames, made {len(frames)}")
            if action in LIVING:
                work = OUTPUT / "work" / game.stem
                work.mkdir(parents=True, exist_ok=True)
                source = work / game.name
                source.write_bytes(hero.read_bytes())
                result = run(source, work / "out", [ring], to_sld=True, overwrite=True, png=True,
                             log=print).sld
            else:
                result = hero
            (graphics / game.name).write_bytes(Path(result).read_bytes())
            print(f"-> {graphics / game.name}", flush=True)
    modinfo.write(OUTPUT / MOD / "info.json", {
        "Author": "[sempire]", "Title": MOD, "CacheStatus": 0,
        "Description": "The Elite Mameluke's own rider on the Savar's mailed horse, with its "
                       "range ring of three tiles. All six x2 animations."})


def main():
    if sys.argv[1:2] == ["parts"]:
        for action in sys.argv[2:] or LIVING:
            print(parts(action))
        return
    if sys.argv[1:2] == ["preview"]:
        for action in sys.argv[2:] or LIVING:
            print(preview(action))
        return
    build()
    for action in LIVING:
        print(preview(action))


if __name__ == "__main__":
    main()
