r"""The Mameluke shown as Shah Ismail's rider on the Savar's mailed horse, with a range ring.

Shah Ismail and the Savar have the same horse under them: the same number of
frames in every animation and the same horse in the same place in each. So
the rider can change horses frame by frame, with no moving about:

1. the Savar's rider is cut out of the Savar's frame (gold armour, shield,
   helmet, sword), which leaves the horse with a hole;
2. Shah Ismail's rider is cut out of his frame (robe in the player's colour,
   cape, turban, sword) and laid over the same place;
3. what is left of the hole is the saddle from Ismail's frame where his shows
   one, mail copied from beside the hole where his horse's coat shows, and
   nothing where neither frame has a horse.

Which pixel is rider and which is horse is told by colour and by where the
rider's chest is; the chest's place in each animation is in POSES (taken from
white_mameluke.py, measured there on the Savar by hand).

Run it with the project's Python, from any folder:

    .venv\Scripts\python.exe scripts\ismail_on_savar.py preview    pictures only, a few frames
    .venv\Scripts\python.exe scripts\ismail_on_savar.py            the SLD files and the mod

Written to OUTPUT:

    hero/u_cav_ismail_on_savar_<animation>_x2.sld   the new unit, frames as the Savar has them
    <MOD>/...                                       the mod: the Mameluke's files, 60 frames a
                                                    direction, ring of 3 tiles on the living ones
    preview_<animation>_<frame>.png                 Ismail, Savar and the result side by side,
                                                    one frame in the 16 directions
"""
import math
import os
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mandala import RangeRing, each, evenly, modinfo, run, sld  # noqa: E402
from mandala.retime import frame_order, synced  # noqa: E402

# ---------------------------------------------------------------- settings
ROOT = PROJECT.parent
ISMAIL = ROOT / "input/game/06_mameluke/ismail/u_cav_hero_ismail_{}_x2.sld"
SAVAR = ROOT / "input/game/32_white_mameluke/u_cav_savar_{}_x2.sld"
MAMELUKE = ROOT / "input/game/06_mameluke/mame/u_cam_mameluke_{}_x2.sld"   # the files replaced
OUTPUT = ROOT / "output/33_ismail_on_savar"
HERO = "u_cav_ismail_on_savar_{}_x2.sld"
MOD = "[sempire] Ismail on Savar horse Mameluke v2"
GRAPHICS = Path("resources/_common/drs/graphics")
ACTIONS = ("idleA", "walkA", "attackA", "deathA", "decayA")
TILES, DARKNESS, WIDTH = 3, 51, 3       # the ring, as in mameluke_heroes.py

# Where the rider's chest is: (frame, x seen from the side, x seen from the
# front, y), from the anchor, for the unit facing right. Between the frames
# listed it is interpolated; chest() turns it to the direction.
POSES = {
    "idleA": [(0, 4, -2, -84)],
    "walkA": [(0, 8, -2, -86), (5, 5, -1, -90), (10, 3, -2, -93),
              (15, 2, -2, -92), (20, 7, -1, -85), (25, 11, -1, -82), (29, 8, -2, -85)],
    "attackA": [(0, 4, -2, -84), (5, 4, -2, -85), (9, 2, 0, -88), (13, 1, 1, -89),
                (15, 4, 0, -87), (17, 11, -4, -78), (19, 12, -7, -77),
                (22, 11, -6, -77), (25, 10, -4, -80), (29, 4, -2, -84)],
    "deathA": [(0, 4, -2, -84), (4, 1, -1, -81), (8, 9, 5, -85), (12, 17, 7, -89),
               (14, 6, 5, -87), (16, -15, -13, -74), (18, -17, -37, -43),
               (20, -13, -52, -25), (22, -4, -71, 10), (24, 2, -81, 28),
               (26, 4, -83, 33), (28, 4, -84, 36), (44, 4, -84, 36)],
    "decayA": [(0, 4, -84, 36), (5, 4, -84, 37), (10, 4, -84, 41),
               (18, 4, -84, 47), (29, 4, -84, 56)],
}
# -------------------------------------------------------------------------


def chest(action, direction, phase):
    keys = np.asarray(POSES[action], float)
    side, front, level = (np.interp(phase, keys[:, 0], column) for column in keys.T[1:])
    angle = direction * math.pi / 8
    c, s = math.cos(angle), math.sin(angle)
    return side * c + front * s, level + 0.5 * (side * s + front * (1 - c))


# ------------------------------------------------------------ mask tools
def _filter(mask, kind, r):
    picture = Image.fromarray(mask.astype(np.uint8) * 255).filter(kind(2 * r + 1))
    return np.asarray(picture) > 0


def dilate(mask, r=1):
    return _filter(mask, ImageFilter.MaxFilter, r) if r else mask


def erode(mask, r=1):
    # MinFilter treats what is beyond the edge as the edge itself: pad first
    padded = np.pad(mask, r)
    return _filter(padded, ImageFilter.MinFilter, r)[r:-r, r:-r] if r else mask


def opened(mask, r=1):
    return dilate(erode(mask, r), r) & mask


def closed(mask, r=1):
    padded = np.pad(mask, r + 1)
    return erode(dilate(padded, r), r)[r + 1:-r - 1, r + 1:-r - 1]


def grow(seed, within):
    """Everything of ``within`` that hangs together with ``seed``."""
    now = seed & within
    while True:
        more = dilate(now) & within
        if more.sum() == now.sum():
            return now
        now = more


def filled(mask):
    """``mask`` with what it encloses."""
    outside = ~mask
    border = np.zeros_like(mask)
    border[0], border[-1], border[:, 0], border[:, -1] = True, True, True, True
    return ~grow(border, outside)


def ellipse(shape, cx, cy, rx, ry):
    y, x = np.ogrid[:shape[0], :shape[1]]
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1


# ---------------------------------------------------------------- canvas
class Canvas:
    """A frame's layers on a canvas that has the anchor at (AX, AY)."""
    AX, AY, W, H = 240, 240, 480, 400

    def __init__(self, frame):
        self.rgb = np.zeros((self.H, self.W, 3), np.uint8)
        self.alpha = np.zeros((self.H, self.W), bool)
        self.player = np.zeros((self.H, self.W), np.uint8)
        self.shadow = np.zeros((self.H, self.W), np.uint8)
        top, left = self.AY - frame.anchor_y, self.AX - frame.anchor_x
        if top < 0 or left < 0 or top + frame.height > self.H or left + frame.width > self.W:
            raise ValueError("a frame is larger than the working canvas")
        place = np.s_[top:top + frame.height, left:left + frame.width]
        self.rgb[place], self.alpha[place] = frame.rgb, frame.alpha
        if frame.player is not None:
            self.player[place] = frame.player
        if frame.shadow is not None:
            self.shadow[place] = frame.shadow
        self.rgb[~self.alpha] = 0
        self.player[~self.alpha] = 0

    @property
    def team(self):
        return self.alpha & (self.player > 0)

    def tones(self):
        rgb = self.rgb.astype(int)
        lum = (rgb[..., 0] * 3 + rgb[..., 1] * 6 + rgb[..., 2]) // 10
        return rgb[..., 0], rgb[..., 1], rgb[..., 2], lum, rgb.max(-1) - rgb.min(-1)


def box_mean(values, r):
    """Mean over the (2r+1) x (2r+1) pixels around each."""
    padded = np.pad(values.astype(float), r + 1)
    sums = padded.cumsum(0).cumsum(1)
    n = 2 * r + 1
    total = sums[n:, n:] - sums[:-n, n:] - sums[n:, :-n] + sums[:-n, :-n]
    return total[:values.shape[0], :values.shape[1]] / (n * n)


def roughness(c, lum, r=2):
    """How much the brightness changes around a pixel: high on mail and on the turban."""
    inside = box_mean(c.alpha, r)
    mean = box_mean(np.where(c.alpha, lum, 0), r) / np.maximum(inside, 1e-6)
    square = box_mean(np.where(c.alpha, lum * lum, 0), r) / np.maximum(inside, 1e-6)
    return np.sqrt(np.maximum(square - mean * mean, 0))


def blades(c, lum, sat, level=172, least=15):
    """Long narrow bright pieces: a sword's blade (and the Savar's white reins).

    Mail has bright dots too, but they do not hang together in a line."""
    bright = c.alpha & ~c.team & (lum > level) & (sat < 50)
    narrow = bright & ~opened(bright, 2)
    found = np.zeros_like(narrow)
    todo = set(zip(*np.nonzero(narrow)))
    while todo:
        start = todo.pop()
        piece, edge = [start], [start]
        while edge:
            y, x = edge.pop()
            for near in ((y - 1, x - 1), (y - 1, x), (y - 1, x + 1), (y, x - 1),
                         (y, x + 1), (y + 1, x - 1), (y + 1, x), (y + 1, x + 1)):
                if near in todo:
                    todo.remove(near)
                    piece.append(near)
                    edge.append(near)
        ys, xs = np.array(piece).T
        length = max(np.ptp(ys), np.ptp(xs)) + 1
        if length >= least and len(piece) <= 5 * length:
            found[ys, xs] = True
    return found


def thin_parts(c, bright):
    """Blades and the like: narrow against the sky, or narrow and bright on the horse."""
    plain = c.alpha & ~c.team
    return (plain & ~opened(plain, 2)) | (bright & ~opened(bright, 2))


def ismail_rider(c, cx, cy, action, direction, savar_alpha):
    """Shah Ismail without his horse. (cx, cy) is where the Savar's chest is."""
    r, g, b, lum, sat = c.tones()
    shape, team = c.alpha.shape, c.team
    cx, cy = cx + c.AX, cy + c.AY
    rows = np.arange(shape[0])[:, None]
    fallen = action == "decayA" or (action == "deathA" and cy > c.AY - 40)
    upright = action in ("idleA", "walkA")
    from_behind = 10 <= direction <= 14
    rear = 9 <= direction <= 15             # the horse's head is beyond him

    # the robe: the large piece in the player's colour (the horse's straps are narrow,
    # the plate on its head is far off)
    cloth = opened(team, 2)
    if rear and not fallen:
        # the horse's head is up beside him there, with its bridle in the player's colour:
        # narrower than his arms
        wide = opened(team, 3)
        robe = grow(wide & ellipse(shape, cx, cy + 8, 22, 30), wide & ellipse(shape, cx, cy + 5, 32, 42))
        robe = dilate(robe, 2) & cloth
    else:
        robe = grow(cloth & ellipse(shape, cx, cy + 8, 22, 30), cloth & ellipse(shape, cx, cy + 5, 40, 42))
    if not robe.any():
        return robe
    ys, xs = np.nonzero(robe)
    mx, my = xs.mean(), ys.mean()

    # cape: white that touches the robe and is not lower than the saddle - below
    # that the white is the horse's coat
    white = c.alpha & ~team & (lum > 140) & (sat < 46)
    seat = c.AY + chest("idleA", direction, 0)[1] + 14 if not fallen else shape[0]
    reach = white & ellipse(shape, mx, my, 40, 40) & (rows < seat)
    if not fallen and direction not in (3, 4, 5):
        # the white cloth over the horse's rump is not his (from the front he hides it)
        angle = direction * math.pi / 8
        rump_x = c.AX - 38 * math.cos(angle)
        rump_y = c.AY - 59 - 19 * math.sin(angle)
        columns = np.arange(shape[1])[None, :]
        reach &= ~((abs(columns - rump_x) < 28) & (abs(rows - rump_y) < 21))
    if rear and not fallen:
        # the skirt of the robe lies on the saddle; white below it is the horse's rump cloth
        reach &= rows < ys.max() - 3
    cape = grow(reach & dilate(robe, 3), reach)

    # turban: the only bright thing with a pattern
    rough = roughness(c, lum)
    turban = c.alpha & ~team & (lum > 110) & (rough > 26) & ellipse(shape, mx, my - 26, 36, 44) & (rows < my)
    turban = grow(opened(closed(turban, 2), 2), closed(turban, 2) | white & dilate(turban, 2))
    if fallen:
        turban &= ellipse(shape, mx, my, 30, 30)
    elif turban.any():
        # a ball; the white next to it may be the horse's ears
        # (its pattern is the strongest, and it is the highest patterned thing he has)
        core = turban & (rough > 34)
        ty, tx = np.nonzero(core if core.any() else turban)
        top = ty < ty.min() + 16
        turban &= ellipse(shape, np.median(tx[top]), np.median(ty[top]), 11.5, 11.5)
        ball = opened(turban, 3)            # the ears are narrow
        if rear and ball.any():
            turban &= dilate(ball, 2)

    rider = robe | cape | turban
    if upright:
        seed = c.alpha & ellipse(shape, cx, cy - 10, 17, 24)
        if rear:
            seed = closed(seed & (cloth | ((lum > 140) & (sat < 40))), 2) & c.alpha
            if direction not in (11, 12, 13):       # his face shows a little
                seed |= c.alpha & ellipse(shape, cx, cy - 25, 9, 10)
        rider |= seed
    # from behind the horse's head is up beside him: of the rider only turban, cape and
    # robe show, and what is dark between them is the horse
    rider = closed(rider, 1 if rear else 3) & c.alpha
    # what stands clear of the whole Savar, horse and man, is no horse
    clear = c.alpha & ~dilate(savar_alpha, 2) & (rows < seat + 10)
    bright = c.alpha & ~team & (lum > 200) & (sat < 36)
    loose = clear.copy()
    if not rear:                            # from behind the thin things up here are ears and bridle
        loose |= thin_parts(c, bright) & ~team & ellipse(shape, mx, my, 75, 75)
    loose |= blades(c, lum, np.where(rough > 30, 99, sat), 190)     # the rope at the saddle is rough
    rider |= grow(dilate(rider, 4) & loose, loose)
    rider = closed(rider, 1 if rear else 2) & c.alpha
    if rear and not fallen:
        # the horse's mane and head are dark; up here nothing of him is, seen from behind
        rider &= ~(c.alpha & ~team & (lum < 80) & (rows < cy + 5))
        rider = grow(robe | cape | turban, rider)
    if direction in (11, 12, 13) and not fallen and turban.any():
        # straight from behind the horse's ears stand over his head: nothing of him does
        sword = dilate(blades(c, lum, np.where(rough > 30, 99, sat), 190), 1)
        rider &= (rows >= np.nonzero(turban)[0].min()) | sword
    return rider


def savar_rider(c, cx, cy, action, direction):
    r, g, b, lum, sat = c.tones()
    shape, team = c.alpha.shape, c.team
    cx, cy = cx + c.AX, cy + c.AY
    fallen = action == "decayA" or (action == "deathA" and cy > c.AY - 40)
    gold = opened(c.alpha & ~team & (r - b > 45) & (g > 0.62 * r) & (r > 95), 1)
    near = ellipse(shape, cx, cy, 36, 34)
    if fallen:
        seed = c.alpha & ellipse(shape, cx, cy, 12, 10)
    else:
        seed = c.alpha & (ellipse(shape, cx, cy - 20, 9, 11) | ellipse(shape, cx, cy - 2, 12, 15))
    # the shield's face is in the player's colour; so is the band on the horse's neck,
    # which is all there is of that colour up here when the shield is seen from behind
    rider = seed | (gold & near)
    # the shield from behind: dark, inside its golden rim
    rim = closed(gold & ellipse(shape, cx, cy, 46, 44), 2)
    rider |= opened(c.alpha & ~team & (lum < 100) & filled(rim) & ellipse(shape, cx, cy, 46, 44), 1)
    if 4 <= direction <= 10:
        rider |= opened(team, 1) & near
    # the blade: bright and smooth, where mail is bright and rough
    smooth = c.alpha & ~team & (lum > 165) & (sat < 46) & (roughness(c, lum, 1) < 34)
    bright = smooth | (c.alpha & ~team & (lum > 200) & (sat < 36))
    thin = thin_parts(c, bright) & ~team & ellipse(shape, cx, cy, 80, 80)
    thin |= blades(c, lum, sat)
    rider |= grow(dilate(rider, 4) & thin, thin)
    return dilate(closed(rider, 2), 1) & c.alpha


def mail_fill(c, wanted, source):
    """Fill ``wanted`` with the horse's mail from ``source`` pixels a short way off."""
    left = wanted.copy()
    offsets = sorted(((dx, dy) for dx in range(-36, 37, 3) for dy in range(-36, 37, 3) if dx or dy),
                     key=lambda o: o[0] ** 2 + 2 * o[1] ** 2)
    for _ in range(6):
        if not left.any():
            break
        best, found = None, 0
        for dx, dy in offsets:
            usable = left & np.roll(source, (dy, dx), (0, 1))
            count = int(usable.sum())
            if count > found:
                best, found = (dx, dy, usable), count
                if count == left.sum():
                    break
        if best is None:
            break
        dx, dy, usable = best
        c.rgb[usable] = np.roll(c.rgb, (dy, dx), (0, 1))[usable]
        c.player[usable] = 0
        c.alpha |= usable
        left &= ~usable
    while left.any():                        # what no offset reached: from the neighbours
        ring = left & dilate(c.alpha & ~left)
        if not ring.any():
            break
        for y, x in zip(*np.nonzero(ring)):
            ys, xs = slice(max(y - 1, 0), y + 2), slice(max(x - 1, 0), x + 2)
            known = c.alpha[ys, xs] & ~left[ys, xs]
            c.rgb[y, x] = c.rgb[ys, xs][known].mean(0)
        c.alpha |= ring
        left &= ~ring


def compose(ismail_frame, savar_frame, action, direction, phase, parts=False, bare=False):
    """The Savar's frame with Shah Ismail's rider in the saddle.

    With ``bare`` nobody is put in the saddle and the whole hole is closed as well as
    it can be (for another rider, see elite_on_savar.py); the canvas and what was cut
    out of the Savar's frame are returned."""
    i, s = Canvas(ismail_frame), Canvas(savar_frame)
    cx, cy = chest(action, direction, phase)
    fallen = action == "decayA" or (action == "deathA" and cy > -40)
    rider = ismail_rider(i, cx, cy, action, direction, s.alpha)
    gone = savar_rider(s, cx, cy, action, direction)

    shape = s.alpha.shape
    ax, ay = cx + s.AX, cy + s.AY
    ismail_horse = i.alpha & ~rider
    if not fallen:
        # what the Savar shows clear of where Ismail's horse is, up by the rider,
        # is not horse: the shield's back, the sword, an arm
        rows = np.arange(shape[0])[:, None]
        beside = ellipse(shape, ax, ay, 70, 60) & (rows < ay + 28)
        sr, sg, sb, slum, ssat = s.tones()
        mail = (ssat < 26) & (slum > 45) & ~thin_parts(s, s.alpha & ~s.team & (slum > 200))
        if 9 <= direction <= 15:
            # seen from behind the horse's head is up there too, and the two horses
            # do not always hold it the same way: leave it alone
            angle = direction * math.pi / 8
            beside = beside & ~ellipse(shape, ax + 45 * math.cos(angle),
                                       ay + 22 * math.sin(angle) - 8, 22, 22)
        gone |= s.alpha & ~s.team & ~mail & beside & ~dilate(ismail_horse, 6) & ~rider
        # and where Ismail's frame has nothing at all, not even mail is horse
        gone |= s.alpha & ellipse(shape, ax, ay, 60, 56) & beside & ~dilate(i.alpha, 8)
        gone = dilate(closed(gone, 1), 1) & s.alpha
    horse = s.alpha & ~gone
    horse = grow(opened(horse, 2), horse)       # no crumbs left hanging in the air
    gone = s.alpha & ~horse
    s.alpha = horse.copy()
    s.rgb[gone], s.player[gone] = 0, 0
    hole = gone if bare else gone & ~rider
    r, g, b, lum, sat = i.tones()
    # Ismail's saddle shows where the Savar's rider hid his own
    saddle = (hole & ismail_horse & ~i.team & ((sat >= 34) | (lum < 95))
              & ellipse(shape, ax, ay + 22, 26, 16))
    s.rgb[saddle], s.alpha[saddle] = i.rgb[saddle], True
    # the horse's body: where Ismail's horse is, or the hole lies inside the Savar's
    body = hole & ~saddle & (ismail_horse | closed(horse, 6 if bare else 4))
    sr, sg, sb, slum, ssat = (Canvas.tones(s))
    mail_source = horse & ~s.team & (ssat < 30) & (slum > 40)
    mail_fill(s, body, mail_source)
    if bare:
        return s, gone

    s.rgb[rider], s.player[rider], s.alpha[rider] = i.rgb[rider], i.player[rider], True
    if parts:
        return s, i, rider, gone
    return s


def robed(frame, action, direction, phase):
    """The Savar's frame with his gold armour in the player's colour.

    For dying and lying dead: there the two units move differently (Ismail's
    horse still rears when the Savar's is down), so the riders cannot change
    places. The Savar keeps his own fall and gets the colour of Ismail's robe."""
    cx, cy = chest(action, direction, phase)
    rgb = frame.rgb.astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    player = np.zeros(frame.alpha.shape, np.uint8) if frame.player is None else frame.player.copy()
    gold = frame.alpha & (player == 0) & (r - b > 45) & (g > 0.62 * r) & (r > 95)
    gold = opened(gold, 1) & ellipse(gold.shape, cx + frame.anchor_x, cy + frame.anchor_y, 34, 32)
    player[gold] = 255
    return replace(frame, player=player, raw=None)


def as_frame(c, like):
    """A canvas as a frame for the SLD writer, cut to what is drawn, along the blocks."""
    drawn = c.alpha | (c.shadow > 0)
    ys, xs = np.nonzero(drawn)
    # the anchor stays on the grid of 4 x 4 blocks it had
    top = (ys.min() - c.AY % 4) // 4 * 4 + c.AY % 4
    left = (xs.min() - c.AX % 4) // 4 * 4 + c.AX % 4
    bottom = top + -(-(ys.max() + 1 - top) // 4) * 4
    right = left + -(-(xs.max() + 1 - left) // 4) * 4
    place = np.s_[top:bottom, left:right]
    return replace(like, anchor_x=c.AX - left, anchor_y=c.AY - top, rgb=c.rgb[place].copy(),
                   alpha=c.alpha[place].copy(), player=c.player[place].copy(),
                   shadow=c.shadow[place].copy(), raw=None)


# --------------------------------------------------------------- pictures
def picture(c, zoom=3):
    files = sld._files()                    # noqa: F841 - puts smxconv on the path
    from smxconv.convert import tint_blue
    rgb = c.rgb.copy()
    team = c.team
    rgb[team] = tint_blue(rgb[team], c.player[team])
    ys, xs = np.nonzero(c.alpha)
    image = Image.fromarray(np.dstack((rgb, c.alpha.astype(np.uint8) * 255)))
    return image.resize((image.width * zoom, image.height * zoom), Image.NEAREST)


def preview(action, phases=(0,), directions=range(16), zoom=3, name=None):
    ismail = sld.read_frames(Path(str(ISMAIL).format(action)))
    savar = sld.read_frames(Path(str(SAVAR).format(action)))
    stride = len(savar) // 16
    cw, ch, top = 190, 180, 90              # the part of the canvas shown
    rows = [(d, p) for p in phases for d in directions]
    per_row = 4
    sheet = Image.new("RGB", (per_row * 3 * cw * zoom, -(-len(rows) // per_row) * ch * zoom), "#596252")
    for n, (d, p) in enumerate(rows):
        fi, fs = ismail[d * stride + p], savar[d * stride + p]
        if action in ("deathA", "decayA"):
            result = Canvas(robed(fs, action, d, p))
        else:
            result = compose(fi, fs, action, d, p)
        for k, c in enumerate((Canvas(fi), Canvas(fs), result)):
            image = picture(c, zoom).crop(((c.AX - cw // 2) * zoom, top * zoom,
                                           (c.AX + cw // 2) * zoom, (top + ch) * zoom))
            sheet.paste(image, (((n % per_row) * 3 + k) * cw * zoom, (n // per_row) * ch * zoom), image)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    target = OUTPUT / (name or f"preview_{action}.png")
    sheet.save(target)
    return target


# ------------------------------------------------------------------ build
def some_frames(job):
    """The new frames ``first`` to ``last`` of an animation (one process does one such piece)."""
    action, first, last = job
    sld._files()
    ismail = sld.read_frames(Path(str(ISMAIL).format(action)))
    savar = sld.read_frames(Path(str(SAVAR).format(action)))
    stride = len(savar) // 16
    frames = []
    for index in range(first, last):
        fi, fs = ismail[index], savar[index]
        direction, phase = divmod(index % (stride * 16), stride)
        if action in ("deathA", "decayA"):
            frames.append(robed(fs, action, direction, phase))
        else:
            frames.append(as_frame(compose(fi, fs, action, direction, phase), fs))
    return frames


def build_heroes(workers):
    sld._files()                            # the frames that come back are smxconv.s
    jobs = []
    for action in ACTIONS:
        there = sld.frame_count(Path(str(SAVAR).format(action)))
        if sld.frame_count(Path(str(ISMAIL).format(action))) != there:
            raise SystemExit(f"{action}: Shah Ismail and the Savar differ in the number of frames")
        step = max(1, there // 16 // 3)
        jobs += [(action, first, min(first + step, there)) for first in range(0, there, step)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pieces = list(pool.map(some_frames, jobs))
    for action in ACTIONS:
        frames = [f for job, piece in zip(jobs, pieces) if job[0] == action for f in piece]
        stored = sld._read_stored(Path(str(SAVAR).format(action)))
        target = OUTPUT / "hero" / HERO.format(action)
        sld.write_frames(target, frames, overwrite=True, opacity=stored.opacity)
        print(f"{target.name}: {len(frames)} frames", flush=True)


def pattern(action, length):
    if action == "idleA":
        return each(1, times=60)            # stands still, as the Mameluke of the earlier mod
    if action == "attackA":
        return synced(length, 60, 15, 24)   # the Savar's blow on 15, the Mameluke's on 24
    return evenly(length, 60)


def build_mod():
    ring = RangeRing(TILES, DARKNESS, WIDTH)
    graphics = OUTPUT / MOD / GRAPHICS
    graphics.mkdir(parents=True, exist_ok=True)
    work = OUTPUT / "work"
    for action in ACTIONS:
        hero = OUTPUT / "hero" / HERO.format(action)
        there = sld.frame_count(hero)
        order = frame_order(pattern(action, there // 16), there)
        for replaced in ((action, "attackB") if action == "attackA" else (action,)):
            name = Path(str(MAMELUKE).format(replaced)).stem
            wanted = sld.frame_count(Path(str(MAMELUKE).format(replaced)))
            if len(order) != wanted:
                raise SystemExit(f"{name}: the game has {wanted} frames, the list gives {len(order)}")
            picked = sld.pick_frames(hero, work / "retimed" / f"{name}.sld", order, True)
            if action in ("idleA", "walkA", "attackA"):
                result = run(picked.path, work, [ring], to_sld=True, overwrite=True, png=True,
                             log=print).sld
            else:
                result = picked.path
            (graphics / f"{name}.sld").write_bytes(Path(result).read_bytes())
            print(f"-> {graphics / name}.sld", flush=True)
    modinfo.write(OUTPUT / MOD / "info.json", {
        "Author": "[sempire]", "Title": MOD, "CacheStatus": 0,
        "Description": "The Mameluke as Shah Ismail's rider on the Savar's mailed horse, with "
                       "its range ring of three tiles. All six x2 animations."})


def main():
    if sys.argv[1:2] == ["preview"]:
        for wanted in sys.argv[2:] or ("idleA:0",):       # as walkA:8 - animation and frame
            action, _, phase = wanted.partition(":")
            print(preview(action, (int(phase or 0),), name=f"preview_{action}_{int(phase or 0)}.png"))
        return
    build_heroes(min(32, os.cpu_count() or 1))
    build_mod()
    for action, phase in (("idleA", 0), ("walkA", 8), ("attackA", 12), ("attackA", 18),
                          ("deathA", 20), ("decayA", 10)):
        print(preview(action, (phase,), name=f"preview_{action}_{phase}.png"))


if __name__ == "__main__":
    main()
