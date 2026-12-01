"""Move the ring of the minimap's orbit marks (map-panel.png) without redrawing it.

The minimap of every culture's map panel is marked with a grey ring and two
lines that cross at the minimap's centre (drawn first on the ORIE panel,
map-panel-phos.png, and carried over to all cultures by the orbit project,
aoe2-mods-ai/orbit): grey 140 on the black diamond, a few softer pixels on
the ring's edge. In that drawing the ring is 5 px left of the crossing and
1 px below it. This moves the ring by whole pixels, copying its own pixels,
so its look and the panel's transparency (the black diamond is see-through
on some cultures) stay exactly as they were:

* the ring is mirror-symmetric about its centre and the lines only add grey,
  so each of the ring's pixels is the darkest of its four mirror images (a
  line covers one or two of them at most);
* a line pixel is one brighter than the ring there. Only under the ring's
  solid core is a line hidden; those pixels are copied from further along
  the same half-line (each line is two half-lines from the crossing to the
  diamond's edge), by the whole-pixel step along it that repeats its pattern
  best (13 across and 7 down for a slope of 0.538). The step matches the
  line's own visible pixels to within a few percent (the upper-left
  half-line is not quite straight), and most of the hidden pixels stay
  under the moved ring anyway;
* where a line and the ring meet, the pixel is the line's, as in the drawing.

move_ring checks itself: rebuilt without a shift, the panel must come out
exactly as it went in, the ring must be symmetric where no line comes near,
and the moved ring must land on nothing but the black and the lines.

Coordinates are panel pixels; pixel (i, j) covers i..i+1, j..j+1, so the
ring's centre (475.0, 224.5) lies between columns 474 and 475, on row 224.
"""
import numpy as np
from PIL import Image

RING_CENTRE = (475.0, 224.5)    # the ring is symmetric about this point
RING_AXES = (162.5, 87.0)       # half width and half height of the ring's middle line
RING_REACH = 5.0                # px from that line that can hold ring pixels (the ring is 5 px wide)
CROSS = (480.16, 223.80)        # where the lines cross (the minimap's centre is 480.67, 223.33)
SLOPES = (0.540, -0.538)        # rough slopes of the two lines, y down
LINE = (140, 140, 140, 255)
TUBE = 3.5                      # px either side of a half-line that can hold its pixels
CENTRE_GAP = 12                 # px around the crossing, where the two lines meet, left alone
MAX_MISS = 0.05                 # the step along a line may miss this share of its visible pixels


def _ring_distance(xx, yy, centre, axes):
    """Distance in px from the ring's middle line (first order, good to a few px)."""
    u, v = (xx - centre[0]) / axes[0], (yy - centre[1]) / axes[1]
    grad = 2 * np.hypot(u / axes[0], v / axes[1])
    return np.abs(u * u + v * v - 1) / np.maximum(grad, 1e-9)


def _shifted(a, dx, dy, fill):
    """a moved by (dx, dy) whole pixels, the uncovered edge filled with fill."""
    h, w = a.shape[:2]
    out = np.empty_like(a)
    out[...] = fill
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        a[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]
    return out


class _HalfLine:
    """One half of a line, from near the crossing to the diamond's edge."""

    def __init__(self, is_line, xx, yy, slope, side, cross, zone):
        d = side * np.array([1.0, slope]) / np.hypot(1, slope)
        rel_x, rel_y = xx - cross[0], yy - cross[1]
        self.proj = rel_x * d[0] + rel_y * d[1]
        perp = np.abs(rel_x * d[1] - rel_y * d[0])
        near = (perp < TUBE) & (self.proj > CENTRE_GAP)
        seen = near & is_line & ~zone
        far = self.proj[seen].max()                           # where it ends, at the diamond's edge
        self.tube = near & (self.proj < far + 1)
        self.usable = self.tube & (self.proj > CENTRE_GAP + 2) & (self.proj < far - 1)
        ys, xs = np.nonzero(seen)
        self.slope = np.polyfit(xs + 0.5, ys + 0.5, 1)[0]
        # the whole-pixel step that repeats the line's visible pattern best
        clear = self.usable & ~zone
        best = None
        for k in range(5, 41):
            dx, dy = side * k, side * int(round(k * self.slope))
            both = clear & _shifted(clear, -dx, -dy, False)
            miss = np.count_nonzero(both & (is_line != _shifted(is_line, -dx, -dy, False)))
            rate = miss / max(np.count_nonzero(both), 1)
            if best is None or rate < best[0] - 1e-9:
                best = (rate, (dx, dy))
        self.self_miss, self.step = best

    def predict(self, i, j, is_line, unknown):
        """Is pixel (column i, row j) on the line? Read from the nearest step that is known."""
        h, w = unknown.shape
        for n in range(1, 12):
            for sign in (1, -1):
                qi, qj = i + sign * n * self.step[0], j + sign * n * self.step[1]
                if 0 <= qi < w and 0 <= qj < h and self.usable[qj, qi] and not unknown[qj, qi]:
                    return bool(is_line[qj, qi])
        raise ValueError(f"no known pixel along the line for ({i}, {j})")


def move_ring(img: Image.Image, shift=(5, -1), ring_centre=RING_CENTRE, ring_axes=RING_AXES,
              cross=CROSS, slopes=SLOPES):
    """The panel with its ring moved by shift (whole pixels), and a few numbers on what was done."""
    rgba = np.array(img.convert("RGBA"))
    h, w = rgba.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w] + 0.5
    zone = _ring_distance(xx, yy, ring_centre, ring_axes) < RING_REACH
    is_line = np.all(rgba == LINE, axis=-1)
    halves = [_HalfLine(is_line, xx, yy, s, side, cross, zone) for s in slopes for side in (-1, 1)]
    tubes = np.zeros((h, w), bool)
    for half in halves:
        tubes |= half.tube

    # the black of the diamond: the commonest pixel inside the ring, away from the lines
    u = ((xx - ring_centre[0]) / ring_axes[0]) ** 2 + ((yy - ring_centre[1]) / ring_axes[1]) ** 2
    values, counts = np.unique(rgba[(u < 0.7) & ~tubes], axis=0, return_counts=True)
    black = values[counts.argmax()]

    # the ring is its own pixels, except under a line: there, from its mirror images
    if 2 * ring_centre[0] != int(2 * ring_centre[0]) or 2 * ring_centre[1] != int(2 * ring_centre[1]):
        raise ValueError("the ring's centre must be on a whole or half pixel")
    mx, my = int(2 * ring_centre[0]) - 1, int(2 * ring_centre[1]) - 1      # column i mirrors to mx - i
    J, I = np.nonzero(zone)
    images = [(J, mx - I), (my - J, I), (my - J, mx - I)]
    pix = np.stack([rgba[b, a] for b, a in images])                       # 3 x n x 4
    clear = ~np.stack([tubes[b, a] for b, a in images])                   # no line comes near
    core = np.all(pix == LINE, axis=-1)
    # its solid core is symmetric (the soft edge pixels are not quite)
    here = is_line[J, I]
    lonely = ~tubes[J, I] & clear.all(axis=0) & (core.any(axis=0) | here) & ~(core.all(axis=0) & here)
    if np.count_nonzero(lonely) > 0.01 * np.count_nonzero(here):
        raise ValueError(f"the ring's core is not symmetric about {ring_centre} "
                         f"({int(np.count_nonzero(lonely))} pixels)")
    ring = rgba.copy()
    ring[zone] = black
    ring[J, I] = rgba[J, I]
    seen = np.zeros((h, w), bool)                     # line pixels with no ring core under them
    hidden = np.zeros((h, w), bool)                   # line pixels on the ring's core
    for k in np.nonzero(tubes[J, I] & here)[0]:
        j, i = J[k], I[k]
        use = clear[:, k] if clear[:, k].any() else np.ones(3, bool)
        if core[use, k].any():
            hidden[j, i] = True                       # the ring's core: LINE either way
        else:
            seen[j, i] = True
            grey = pix[use, k, 0].astype(int) * pix[use, k, 3]
            ring[j, i] = pix[use, k][grey.argmin()]   # what the ring has under the line

    # the lines under the ring's core, guessed by stepping along them
    known_line = (is_line & ~zone) | seen
    guessed = np.zeros((h, w), bool)
    for half in halves:
        for j, i in zip(*np.nonzero(hidden & half.tube)):
            guessed[j, i] = half.predict(i, j, known_line, hidden)
    lines = seen | guessed

    # how well the step reads lines: the ring zone's visible pixels, guessed from outside it
    misses = trials = 0
    for half in halves:
        for j, i in zip(*np.nonzero(zone & half.usable & ~hidden)):
            trials += 1
            misses += half.predict(i, j, is_line & ~zone, zone) != bool(seen[j, i])
    if trials and misses / trials > MAX_MISS:
        raise ValueError(f"the step along the lines misses {misses} of {trials} pixels")

    def build(dx, dy):
        moved = _shifted(zone, dx, dy, False)
        outside = moved & ~zone
        rest = rgba[outside]
        if np.any(~np.all(rest == black, axis=-1) & ~np.all(rest == LINE, axis=-1)):
            raise ValueError("the moved ring would land on something other than the black and the lines")
        out = rgba.copy()
        out[zone] = black
        out[moved] = _shifted(ring, dx, dy, black)[moved]
        out[lines | (outside & is_line)] = LINE
        return out

    same = build(0, 0)
    if not np.array_equal(same, rgba):
        raise ValueError(f"rebuilt in place, {int(np.any(same != rgba, axis=-1).sum())} pixels differ")
    result = build(*shift)
    report = dict(black=tuple(int(v) for v in black),
                  steps=[(hf.step, round(hf.self_miss, 3)) for hf in halves],
                  step_misses=f"{misses}/{trials}",
                  hidden_line_pixels=f"{int(guessed.sum())} of {int(hidden.sum())}",
                  changed=int(np.any(result != rgba, axis=-1).sum()))
    return Image.fromarray(result), report
