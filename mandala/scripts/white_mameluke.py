"""Two x2 Mameluke overlays. Each recolors just the rider's cuirass.

The source skin and animation stay paired through all sixteen directions.
Rebuild with the project's Python from the mandala folder.
"""
import math
import shutil
import struct
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from mandala import each, evenly, modinfo, sld
from mandala.range_ring import ring_points
from mandala.retime import frame_order, synced
from mameluke_heroes import JARL_ATTACK, SOURCE as MAMELUKE, TILES, WIDTH, DARKNESS

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "input/game/32_white_mameluke"
OUTPUT = ROOT / "output/32_white_mameluke"
OLD_MOD = ROOT / "output/06_mameluke"
GRAPHICS = Path("resources/_common/drs/graphics")
MODS = {"Jarl": "[sempire] White Armor Mameluke", "Savar": "[sempire] White Cuirass Savar Mameluke"}
ACTIONS = ("idleA", "walkA", "attackA", "deathA", "decayA")
# Key poses are (source frame, side-view x, front-view x, side-view y).
# Positions are relative to the unit anchor. Rotating that point in the
# game's 2:1 view follows the armor even when the horse and rider separate.
POSES = {
    "Jarl": {
        "idleA": [(0, 4,-3,-79)],
        "walkA": [(0,5,-2,-85),(5,5,-1,-86),(10,6,-1,-89),(15,5,-2,-87),
                  (20,5,-3,-83),(25,5,-3,-81),(29,5,-2,-84)],
        "attackA": [(0,4,-3,-79),(5,7,-1,-81),(11,6,0,-82),(14,7,-2,-81),
                    (17,15,-5,-74),(20,18,-7,-72),(22,18,-7,-72),
                    (25,9,-4,-74),(28,4,-3,-78),(29,4,-3,-79)],
        "deathA": [(0,4,-3,-79),(7,4,-3,-77),(14,17,7,-86),(20,-1,-1,-78),
                   (24,-11,-38,-43),(28,-2,-58,0),(32,5,-74,26),
                   (36,5,-76,30),(40,5,-76,30),(59,5,-76,30)],
        "decayA": [(0,5,-76,30),(5,5,-76,31),(10,5,-76,36),(16,5,-76,43),
                   (29,5,-76,55)],
    },
    "Savar": {
        "idleA": [(0,4,-2,-84)],
        "walkA": [(0,8,-2,-86),(5,5,-1,-90),(10,3,-2,-93),
                  (15,2,-2,-92),(20,7,-1,-85),(25,11,-1,-82),(29,8,-2,-85)],
        "attackA": [(0,4,-2,-84),(5,4,-2,-85),(9,2,0,-88),(13,1,1,-89),
                    (15,4,0,-87),(17,11,-4,-78),(19,12,-7,-77),
                    (22,11,-6,-77),(25,10,-4,-80),(29,4,-2,-84)],
        "deathA": [(0,4,-2,-84),(4,1,-1,-81),(8,9,5,-85),(12,17,7,-89),
                   (14,6,5,-87),(16,-15,-13,-74),(18,-17,-37,-43),
                   (20,-13,-52,-25),(22,-4,-71,10),(24,2,-81,28),
                   (26,4,-83,33),(28,4,-84,36),(44,4,-84,36)],
        "decayA": [(0,4,-84,36),(5,4,-84,37),(10,4,-84,41),
                   (18,4,-84,47),(29,4,-84,56)],
    },
}


def source_file(skin, action):
    if skin == "Jarl":
        return MAMELUKE / "jarl-previkings" / f"u_cav_hero_jarl_{action}_x2.sld"
    return SOURCE / f"u_cav_savar_{action}_x2.sld"


def chest(skin, action, direction, phase):
    keys = np.asarray(POSES[skin][action])
    side, front, level = (np.interp(phase, keys[:, 0], column) for column in keys.T[1:])
    angle = direction * math.pi / 8
    c, s = math.cos(angle), math.sin(angle)
    return side*c + front*s, level + 0.5*(side*s + front*(1-c))


def ramp(value, low, high):
    return np.clip((value-low)/(high-low), 0, 1)


def torso(frame, skin, action, direction, phase):
    """Recolor visible body armor inside the projected torso, then pack its cells."""
    cx, cy = chest(skin, action, direction, phase)
    cx += frame.anchor_x
    cy += frame.anchor_y
    y, x = np.ogrid[:frame.height, :frame.width]
    rx, ry = (15, 17) if skin == "Jarl" else (13, 12)
    fallen = action == "decayA" or (action == "deathA" and phase >= (30 if skin == "Jarl" else 22))
    if fallen:
        rx, ry = 10, 8
    distance = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
    area = distance < 1
    rgb = frame.rgb.astype(np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    # Bronze on the body is browner than the polished gold on the shield,
    # and warmer than the grey helmet and the steel blade.
    area &= frame.alpha & (r-b > 6) & (r-g > 1) & (g >= b) & (g < 165)
    if frame.player is not None:
        team = (frame.player > 0) & frame.alpha
        nearby = Image.fromarray(team.astype(np.uint8)*255).filter(ImageFilter.BoxBlur(4))
        area &= ~team & (np.asarray(nearby) < 110)
    if not area.any():
        return frame
    codec = sld._files()
    box = (0, 0, frame.width, frame.height)
    cells = codec._blocks_view(area, box)
    used = cells.any(axis=(2, 3))
    mask = cells[used].reshape(-1, 16)
    rgb_cells = codec._blocks_view(frame.rgb, box)
    before = rgb_cells[used].reshape(-1,16,3)
    opaque = codec._blocks_view(frame.alpha, box)[used].reshape(-1,16)
    target = before.copy()
    lum = before[mask] @ np.array([0.30,0.59,0.11])
    steel = np.interp(lum, [0,14,32,55,80,110,160,230,255],
                      [9,40,103,167,205,228,244,251,255])
    silver = np.clip(np.stack((steel,steel+1,steel+2),axis=-1),0,255)
    falloff = codec._blocks_view(1-ramp(distance,0.64,1),box)[used].reshape(-1,16)
    target[mask] = before[mask] + falloff[mask,None] * (silver-before[mask])
    blocks = codec.encode_bc1(target, opaque)
    after, coverage = codec.decode_bc1(blocks)
    # BC1 stores four shared colors per tile. At the boundary, retain the
    # original tile if recompression would visibly tint a neighboring object.
    error = np.abs(after.astype(float)-before).max(axis=-1)
    safe = np.all((error <= 22) | mask | ~opaque,axis=1)
    if not np.array_equal(coverage, opaque):
        raise ValueError("BC1 changed the rider silhouette")
    rows, cols = np.nonzero(used)
    rows, cols = rows[safe], cols[safe]
    rgb_cells[rows,cols] = after[safe].reshape(-1,4,4,3)
    frame.raw["main"].blocks[rows,cols] = blocks[safe]
    return frame


def pattern(skin, action, length):
    if action == "idleA":
        return each(1,times=60)
    if action == "attackA":
        # The installed game's Savar swing sound is on 15; the Mameluke
        # releases its projectile on 24. Both attack filenames share the swing.
        return JARL_ATTACK if skin == "Jarl" else synced(length,60,15,24)
    return evenly(length,60)


@lru_cache(maxsize=16)
def ring_canvas(ax_mod, ay_mod):
    yy, xx = ring_points(TILES, WIDTH)
    ax = ((-int(xx.min())+3)//4)*4 + ax_mod
    ay = ((-int(yy.min())+3)//4)*4 + ay_mod
    w = ((ax+int(xx.max())+4)//4)*4
    h = ((ay+int(yy.max())+4)//4)*4
    shadow = np.zeros((h,w),np.uint8)
    shadow[yy+ay,xx+ax] = DARKNESS
    return ax, ay, shadow


def encode(frame, living):
    codec = sld._files()
    if not living:
        return codec._encode_frame(frame, 0, codec.Original(frame.raw))
    ax, ay, ring = ring_canvas(frame.anchor_x%4, frame.anchor_y%4)
    left, top = ax-frame.anchor_x, ay-frame.anchor_y
    h,w = ring.shape
    place = np.s_[top:top+frame.height,left:left+frame.width]
    shadow = ring.copy()
    if frame.shadow is not None:
        shadow[place] = np.maximum(shadow[place],frame.shadow)
    def expanded(a):
        if a is None:
            return None
        out = np.zeros((h,w)+a.shape[2:],a.dtype)
        out[place] = a
        return out
    enlarged = replace(frame, anchor_x=ax, anchor_y=ay, rgb=expanded(frame.rgb),
                       alpha=expanded(frame.alpha), player=expanded(frame.player),
                       shadow=shadow, damage=expanded(frame.damage), damage_alpha=expanded(frame.damage_alpha))
    return codec._encode_frame(enlarged, 0, codec.Original(frame.raw, top//4,left//4))


def build(skin, action):
    sprite = sld._read_stored(source_file(skin,action))
    stride = len(sprite.frames)//16
    order = frame_order(pattern(skin,action,stride),len(sprite.frames))
    name = f"u_cam_mameluke_{action}_x2.sld"
    if len(order) != sld.frame_count(MAMELUKE/"mame"/name):
        raise ValueError(f"{name}: wrong frame count")
    graphic = OUTPUT/MODS[skin]/GRAPHICS/name
    graphic.parent.mkdir(parents=True,exist_ok=True)
    part = graphic.with_suffix(".part")
    with part.open("wb") as stream:
        stream.write(struct.pack("<4sHHHHI",b"SLDX",4,len(order),0,16,sprite.opacity))
        last = None
        for dest, src in enumerate(order):
            if last != src:
                direction, phase = divmod(src%(stride*16),stride)
                f = torso(sprite.frames[src],skin,action,direction,phase)
                packed = encode(f,action in ("idleA","walkA","attackA"))
                last = src
            stream.write(packed[:10] + struct.pack("<H",dest) + packed[12:])
    part.replace(graphic)
    if action == "attackA":
        shutil.copyfile(graphic,graphic.with_name(name.replace("attackA","attackB")))
    print(skin,action,flush=True)


def portrait(f):
    from smxconv.convert import tint_blue
    rgb = f.rgb.copy()
    if f.player is not None:
        colored = f.alpha & (f.player>0)
        rgb[colored] = tint_blue(rgb[colored], f.player[colored])
    im = Image.fromarray(np.dstack((rgb,f.alpha.astype(np.uint8)*255)))
    return im.crop(im.getbbox())


def idle_samples(path):
    # The mod writes independent frames. Decode just the three requested
    # directions without holding 961 ring-sized canvases in memory.
    import tempfile
    data = path.read_bytes()
    pos = 16
    chosen = {n*60 for n in (2,7,11)}
    images = []
    with tempfile.TemporaryDirectory() as tmp:
        sample = Path(tmp)/"pose.sld"
        for index in range(max(chosen)+1):
            start = pos
            flags = data[pos+8]
            pos += 12
            for bit in (1,2,4,8,16):
                if flags & bit:
                    size, = struct.unpack_from("<I",data,pos)
                    pos += (size+3) & ~3
            if index in chosen:
                sample.write_bytes(data[:6]+struct.pack("<H",1)+data[8:16]+data[start:pos])
                images.append(portrait(sld.read_frames(sample)[0]))
    return images


def preview():
    cols = []
    for skin in MODS:
        if skin=="Jarl":
            original = idle_samples(OLD_MOD/"u_cam_mameluke_idleA_x2.sld")
        else:
            frames = sld.read_frames(source_file(skin,"idleA"))
            original = [portrait(frames[n*(len(frames)//16)]) for n in (2,7,11)]
        mod = OUTPUT/MODS[skin]
        edited = idle_samples(mod/GRAPHICS/"u_cam_mameluke_idleA_x2.sld")
        cols.extend([(skin,original),(skin+" · white torso",edited)])
        thumb = Image.new("RGB",(256,256),"#596252")
        im = edited[0].resize((edited[0].width*2,edited[0].height*2),0)
        im.thumbnail(thumb.size)
        thumb.paste(im,((256-im.width)//2,(256-im.height)//2),im)
        thumb.save(mod/"thumbnail.png")
    sheet = Image.new("RGB",(1120,900),"#596252")
    draw=ImageDraw.Draw(sheet)
    try:
        font=ImageFont.truetype("arial.ttf",22)
    except OSError:
        font=ImageFont.load_default()
    for col,(label,images) in enumerate(cols):
        x=140+col*280
        draw.text((x,15),label,font=font,fill="white",anchor="mt")
        for row,im in enumerate(images):
            im=im.resize((im.width*2,im.height*2),0)
            sheet.paste(im,(x-im.width//2,180+row*280-im.height//2),im)
    sheet.save(OUTPUT/"comparison.png")


def main():
    with ProcessPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(build,skin,action) for skin in MODS for action in ACTIONS]
        for job in jobs:
            job.result()
    for skin,title in MODS.items():
        modinfo.write(OUTPUT/title/"info.json",{
            "Author":"[sempire]","Title":title,"CacheStatus":0,
            "Description":f"The regular Mameluke as the {skin} with a white torso cuirass. "
                          "Includes its three-tile range ring and all six x2 animations. Use one "
                          "white-torso variant above the Jarl Mameluke mod to keep its Shah Ismail elite."})
    preview()


if __name__ == "__main__":
    main()
