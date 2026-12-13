"""Put Shah Ismail on the Savar's mail-covered horse for the regular Mameluke.

Uses opencv-python-headless for optical flow and the hand-drawn facings in
input/game/33_ismail_on_savar/riders.json. Render with the mandala Python.
"""
import json
import shutil
import struct
import tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from mandala import modinfo, sld
from mandala.retime import evenly
from mameluke_heroes import ISMAIL_ATTACK, SOURCE as MAMELUKE
from white_mameluke import GRAPHICS, encode, idle_samples, portrait

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "input/game/33_ismail_on_savar"
HORSE = ROOT / "input/game/32_white_mameluke"
OUTPUT = ROOT / "output/33_ismail_on_savar/rider_swap"
TITLE = "[sempire] Ismail on Savar Horse"
MOD = OUTPUT / TITLE
ACTIONS = ("idleA", "walkA", "attackA", "deathA", "decayA")
AX, AY = 224, 214
SHAPE = (376, 448)
FLOOR = np.array([59, 106, 77], np.uint8)


def path(skin, action):
    if skin == "Savar":
        return HORSE / f"u_cav_savar_{action}_x2.sld"
    return MAMELUKE / "ismail" / f"u_cav_hero_ismail_{action}_x2.sld"


def layers(frame):
    from smxconv.convert import tint_blue
    rows, cols = np.nonzero(frame.alpha)
    y = rows + AY - frame.anchor_y
    x = cols + AX - frame.anchor_x
    if y.min() < 0 or y.max() >= SHAPE[0] or x.min() < 0 or x.max() >= SHAPE[1]:
        raise ValueError("Sprite exceeds working canvas")
    # RGB, silhouette and player color in the same coordinate system.
    art = np.zeros((*SHAPE, 5), np.uint8)
    art[y, x, :3] = frame.rgb[rows, cols]
    art[y, x, 3] = 255
    if frame.player is not None:
        art[y, x, 4] = frame.player[rows, cols]
    view = art[:, :, :3].copy()
    tinted = art[:, :, 4] > 0
    view[tinted] = tint_blue(view[tinted], art[:, :, 4][tinted])
    view[art[:, :, 3] == 0] = FLOOR
    return art, view


@lru_cache(maxsize=1)
def tracings():
    return json.loads((SOURCE / "riders.json").read_text())


def traced(skin, pose, direction, art):
    import cv2
    table = tracings()
    points = [[int(v) for v in pair.split(",")] for pair in table[f"{skin}_{pose}"][direction].split()]
    origin = np.array(table[pose + "_anchor"])
    polygon = np.asarray(points, np.int32) + np.array([AX, AY], np.int32) - origin
    mask = np.zeros(SHAPE, np.uint8)
    cv2.fillPoly(mask, [polygon.astype(np.int32)], 255)
    return mask & art[:, :, 3]


def transfer(source, target, mask):
    """Transport a traced matte between poses, using motion and nearby matching colors."""
    import cv2
    old, old_view = source
    new, new_view = target
    occupied = (old[:, :, 3] | new[:, :, 3]) > 0
    yy, xx = np.nonzero(occupied)
    top, bottom = max(0, yy.min()-8), min(SHAPE[0], yy.max()+9)
    left, right = max(0, xx.min()-8), min(SHAPE[1], xx.max()+9)
    region = np.s_[top:bottom, left:right]
    previous = cv2.cvtColor(old_view[region], cv2.COLOR_RGB2GRAY)
    current = cv2.cvtColor(new_view[region], cv2.COLOR_RGB2GRAY)
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(current, previous, None)
    y, x = np.nonzero(new[region][:, :, 3])
    fx = np.rint(x + flow[y, x, 0]).astype(int)
    fy = np.rint(y + flow[y, x, 1]).astype(int)
    colors = new_view[region][y, x].astype(np.int32)
    reference = old_view[region].astype(np.int32)
    alpha = old[region][:, :, 3]
    labels = mask[region]
    best = np.full(len(y), 1e8)
    picked = np.zeros(len(y), np.uint8)
    for dx, dy in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-2,-2),(-2,2),(2,-2),(2,2),
                   (-4,0),(4,0),(0,-4),(0,4)):
        ix = np.clip(fx+dx, 0, right-left-1)
        iy = np.clip(fy+dy, 0, bottom-top-1)
        diff = np.abs(reference[iy, ix] - colors)
        cost = diff.sum(axis=1) + 10*(abs(dx)+abs(dy)) + 10000*(alpha[iy, ix] == 0)
        use = cost < best
        picked[use] = labels[iy[use], ix[use]]
        best[use] = cost[use]
    missing = best >= 10000
    if missing.any():
        _, nearest = cv2.distanceTransformWithLabels((alpha==0).astype(np.uint8),
                        cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        lut = np.zeros(nearest.max()+1, np.uint8)
        lut[nearest[alpha>0]] = labels[alpha>0]
        iy = np.clip(fy[missing], 0, bottom-top-1)
        ix = np.clip(fx[missing], 0, right-left-1)
        picked[missing] = lut[nearest[iy,ix]]
    result = np.zeros(SHAPE, np.uint8)
    result[y+top,x+left] = picked
    return result


def segment(skin, action, direction, seq, neutral, final):
    import cv2
    if action == "decayA":
        base, mask = final
        # The decay is the fallen pose sinking into the ground. Register the
        # original colors at every height rather than tracking vanishing limbs.
        art, view = base
        opacity = art[:,:,3] > 0
        out = []
        for new, new_view in seq:
            y,x = np.nonzero(new[:,:,3])
            diff = []
            for down in range(40):
                sy = np.maximum(0,y-down)
                err = np.abs(view[sy,x].astype(np.int16)-new_view[y,x]).sum(axis=1)
                diff.append(np.minimum(err + (~opacity[sy,x])*100, 160).mean())
            down = int(np.argmin(diff))
            moved = np.zeros(SHAPE,np.uint8)
            moved[y,x] = mask[np.maximum(0,y-down),x]
            out.append(moved)
        return out
    initial = transfer(neutral[0], seq[0], neutral[1]) if action != "idleA" else neutral[1]
    if action == "idleA":
        return [initial]
    end = final[1] if action == "deathA" else transfer(neutral[0], seq[-1], neutral[1])
    keys = {0:initial, len(seq)-1:end}
    if action == "deathA":
        at_rest = 30 if skin=="Savar" else 38
        keys[at_rest] = transfer(final[0], seq[at_rest], final[1])
    for key in range(6,len(seq)-1,6):
        if action == "walkA":
            keys[key] = transfer(neutral[0], seq[key], neutral[1])
    guides = tracings().get(f"{skin}_{action}", {})
    for key, outlines in guides.items():
        p = int(key)
        if outlines[direction]:
            pts = np.array([[int(v) for v in pair.split(",")] for pair in outlines[direction].split()])
            painted = np.zeros(SHAPE,np.uint8)
            cv2.fillPoly(painted, [(pts + [AX-120, AY-110]).astype(np.int32)],255)
            keys[p] = painted & seq[p][0][:,:,3]
    result = [None]*len(seq)
    for (lo, a), (hi, b) in zip(sorted(keys.items()), sorted(keys.items())[1:]):
        result[lo], result[hi] = a, b
        forward = a
        for p in range(lo+1,hi):
            forward = transfer(seq[p-1], seq[p], forward)
            result[p] = forward
        backward = b
        for p in range(hi-1,lo,-1):
            backward = transfer(seq[p+1], seq[p], backward)
            t = (p-lo)/(hi-lo)
            # Signed distance interpolation suppresses edge speckle and
            # switches continuously between the two independent tracks.
            def signed(m):
                fg=(m>0).astype(np.uint8)
                return cv2.distanceTransform(fg,cv2.DIST_L2,3) - cv2.distanceTransform(1-fg,cv2.DIST_L2,3)
            forward = result[p]
            merged = ((1-t)*signed(forward)+t*signed(backward)>0).astype(np.uint8)*seq[p][0][:,:,3]
            nearest = forward if t < 0.5 else backward
            result[p] = nearest if np.count_nonzero(merged)<0.72*np.count_nonzero(nearest) else merged
    if skin=="Ismail" and action=="attackA":
        # A one-pixel sword can travel farther than its own width in a
        # frame. Restore airborne ink directly from Ismail's attack.
        neutral_horse = (neutral[0][0][:,:,3]>0) & (neutral[1]==0)
        near_horse = cv2.dilate(neutral_horse.astype(np.uint8),
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))>0
        air = ~near_horse & (np.arange(SHAPE[0])[:,None] < AY-46)
        for p,(art,_) in enumerate(seq):
            result[p][air] |= art[:,:,3][air]
    return result


def rider_center(mask):
    import cv2
    dt = cv2.distanceTransform((mask>0).astype(np.uint8),cv2.DIST_L2,5)
    y,x = np.nonzero(dt)
    if not len(y):
        return np.array([AX,AY])
    weights = dt[y,x]**2
    return np.array([np.average(x,weights=weights),np.average(y,weights=weights)])


def exposed_horse(art, rider):
    import cv2
    horse = art.copy()
    horse[rider > 0] = 0
    count, labels, stats, _ = cv2.connectedComponentsWithStats(horse[:, :, 3])
    for i in range(1, count):
        x, y, w, h, size = stats[i]
        if y+h < AY-38 and (size < 65 or min(w,h) <= 4):
            horse[labels == i] = 0
    return horse


def horse_layer(art, rider, seated, mirror=None, edge=None):
    """Recover the saddle area hidden by the old shield, robe and boots."""
    import cv2
    horse = exposed_horse(art, rider)
    visible = horse[:,:,3]
    if not visible.any():
        return horse
    # Close short cuts through the reins or mail. At the saddle, continue the
    # mail from the exposed panels on either side under the replacement rider.
    envelope = cv2.morphologyEx(visible,cv2.MORPH_CLOSE,
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(31,19)))
    repair = rider > 0
    if seated:
        hull = cv2.convexHull(cv2.findNonZero(visible))
        cv2.fillConvexPoly(envelope, hull, 255)
        if edge is not None:
            xs = np.arange(edge[0,0],edge[-1,0]+1)
            ys = np.interp(xs,edge[:,0],edge[:,1])
            scan = np.arange(SHAPE[0])[:,None]
            above = scan < ys
            crop = np.s_[:,xs[0]:xs[-1]+1]
            envelope[crop][above] = 0
            horse[crop][above] = 0
            # A shield can hide the entire top contour between neck and
            # saddle. Restore that contour before sampling the mail below it.
            spans = (scan >= ys) & (scan <= ys+19) & np.any(visible[crop]>0, axis=0)
            envelope[crop][spans] = 255
            repair[crop] |= spans
        if mirror is not None:
            use = repair & (visible==0) & (mirror[:,:,3]>0) & (envelope>0)
            horse[use] = mirror[use]
    fill = (envelope>0) & (visible==0) & repair
    if fill.any():
        y,x = np.nonzero(fill)
        _, near = cv2.distanceTransformWithLabels((visible==0).astype(np.uint8),cv2.DIST_L2,5,
                                                  labelType=cv2.DIST_LABEL_PIXEL)
        sy,sx = np.nonzero(visible)
        lut=np.empty((near.max()+1,2),np.int32)
        lut[near[sy,sx]] = np.column_stack((sy,sx))
        py,px = lut[near[y,x]].T
        # Reflect the known texture across the seam to retain chain-mail detail.
        qy = np.clip(2*py-y,0,SHAPE[0]-1)
        qx = np.clip(2*px-x,0,SHAPE[1]-1)
        good = visible[qy,qx]>0
        horse[y,x] = horse[np.where(good,qy,py),np.where(good,qx,px)]
    return horse


def composite(mount, rider, matte, shift, front):
    horse = mount.copy()
    y,x = np.nonzero(matte)
    dx,dy = np.rint(shift).astype(int)
    xx,yy = x+dx,y+dy
    keep = (xx>=0)&(xx<SHAPE[1])&(yy>=0)&(yy<SHAPE[0])
    x,y,xx,yy=x[keep],y[keep],xx[keep],yy[keep]
    if front is not None:
        keep=~front[yy,xx]
        x,y,xx,yy=x[keep],y[keep],xx[keep],yy[keep]
    horse[yy,xx] = rider[y,x]
    return horse


def recoil(seated, direction, phase):
    """Rear about the back hooves until the two native dismount poses meet."""
    import cv2
    angle = direction * np.pi / 8
    forward = np.array([np.cos(angle), 0.5*np.sin(angle)])
    pivot = np.array([AX, AY]) - 29 * forward
    lift = np.interp(phase,[0,5,11,16,24,27],[0,0.12,0.57,0.46,0.9,1])
    transform = cv2.getRotationMatrix2D(tuple(pivot), 12 * forward[0] * lift, 1)
    transform[1,2] -= 8 * abs(forward[1]) * lift
    return cv2.warpAffine(seated, transform, (SHAPE[1],SHAPE[0]), flags=cv2.INTER_NEAREST)


def game_frame(art, original):
    from smxconv.model import Frame
    shadow = np.zeros(SHAPE,np.uint8)
    if original.shadow is not None:
        y,x = np.nonzero(original.shadow)
        shadow[y+AY-original.anchor_y,x+AX-original.anchor_x] = original.shadow[y,x]
    f=Frame(AX,AY,art[:,:,:3].copy(),art[:,:,3]>0,player=art[:,:,4].copy(),shadow=shadow,
            flags=original.flags)
    f=f.cropped(align=4).padded(4)
    f.raw={}
    return f


def poses(frames, d, count=None):
    n=len(frames)//16
    return [layers(f) for f in frames[d*n:d*n+(count or n)]]


def build(action):
    import cv2
    cv2.setNumThreads(1)
    living = action in ("idleA","walkA","attackA")
    horse_action = "idleA" if action=="attackA" else action
    skins=("Savar","Ismail")
    paths=[path("Savar",horse_action),path("Ismail",action)]
    fs=[sld.read_frames(p) for p in paths]
    def references(skin, act, last):
        k=skins.index(skin)
        frames = fs[k] if paths[k]==path(skin,act) else sld.read_frames(path(skin,act))
        n=len(frames)//16
        return [layers(frames[(d+int(last))*n-int(last)]) for d in range(16)]
    neutral=[references(s,"idleA",False) for s in skins] if action!="decayA" else [None,None]
    final=[references(s,"deathA",True) for s in skins] if not living else [None,None]
    n = len(fs[1])//16
    timeline = [0]*60 if action=="idleA" else (
        [p-1 for p in ISMAIL_ATTACK] if action=="attackA" else [p-1 for p in evenly(n,60)])
    directory=MOD/GRAPHICS
    directory.mkdir(parents=True,exist_ok=True)
    name=directory/f"u_cam_mameluke_{action}_x2.sld"
    expected=sld.frame_count(MAMELUKE/"mame"/name.name)
    if expected!=961:
        raise ValueError("Unexpected Mameluke timing")
    part=name.with_suffix(".part")
    with part.open("wb") as stream:
        stream.write(struct.pack("<4sHHHHI",b"SLDX",4,expected,0,16,255))
        first=None
        for d in range(16):
            seq=[]; masks=[]
            for k,skin in enumerate(skins):
                act=horse_action if k==0 else action
                frames=poses(fs[k],d,1 if act=="idleA" else None)
                idle=None if neutral[k] is None else (neutral[k][d],traced(skin,"idle",d,neutral[k][d][0]))
                dead=None if final[k] is None else (final[k][d],traced(skin,"fallen",d,final[k][d][0]))
                seq.append(frames)
                masks.append(segment(skin,act,d,frames,idle,dead))
            rest_shift=np.zeros(2) if living else (
                rider_center(traced("Savar","fallen",d,final[0][d][0])) -
                rider_center(traced("Ismail","fallen",d,final[1][d][0])))
            last=None
            mirror=None
            edge=None
            if living or action=="deathA":
                other=(8-d)%16
                reflected=neutral[0][other][0]
                reflected_mask=traced("Savar","idle",other,reflected)
                mirror=np.roll(exposed_horse(reflected,reflected_mask)[:,::-1],1,axis=1)
                edge=np.array([[int(v) for v in p.split(",")] for p in tracings()["saddle_edge"][d].split()])
                edge += [AX-100,AY-128]
                home=rider_center(traced("Savar","idle",d,neutral[0][d][0]))
            if action=="deathA":
                base_horse = horse_layer(neutral[0][d][0],traced("Savar","idle",d,neutral[0][d][0]),
                                         True,mirror,edge)
                seated = composite(base_horse,neutral[1][d][0],traced("Ismail","idle",d,neutral[1][d][0]),
                                   (0,-2),None)
            for index,ip in enumerate(timeline):
                if action=="deathA" and ip<27:
                    # The stock death animations turn in opposite directions before
                    # dismounting. Keep the rider seated through the initial recoil.
                    if ip!=last:
                        art=recoil(seated,d,ip)
                        f=game_frame(art,fs[0][d*(len(fs[0])//16)])
                        packed=encode(f,False)
                        if first is None: first=packed
                        last=ip
                    stream.write(packed[:10]+struct.pack("<H",d*60+index)+packed[12:])
                    continue
                if ip!=last:
                    if action=="deathA":
                        hp=int(np.rint(np.interp(ip,[0,8,18,24,28,32,36,44],[0,6,12,16,19,23,28,44])))
                    else:
                        hp=min(ip,len(seq[0])-1)
                    mounted = living or (action=="deathA" and hp<9)
                    offset=np.rint(np.clip(rider_center(masks[0][hp])-home,-12,12)).astype(int) if mounted else 0
                    horse=horse_layer(seq[0][hp][0],masks[0][hp],living or (action=="deathA" and hp<16),
                                      mirror if mounted else None,edge+offset if mounted else None)
                    rider=seq[1][ip][0]
                    front=None
                    shift=np.array([0.,-2.])
                    if not living:
                        t=1 if action=="decayA" else np.clip((ip-15)/20,0,1)
                        if action=="deathA" and 0<t<1:
                            current=rider_center(masks[0][hp])-rider_center(masks[1][ip])
                            shift=(1-t)*shift+t*current
                        else:
                            shift=(1-t)*shift+t*rest_shift
                        if t>0.85 and 5<=d<=10:
                            front=(seq[0][hp][0][:,:,3]>0)&(masks[0][hp]==0)
                    art=composite(horse,rider,masks[1][ip],shift,front)
                    f=game_frame(art,fs[0][d*(len(fs[0])//16)+hp])
                    packed=encode(f,living)
                    if first is None: first=packed
                    last=ip
                stream.write(packed[:10]+struct.pack("<H",d*60+index)+packed[12:])
        stream.write(first[:10]+struct.pack("<H",960)+first[12:])
    part.replace(name)
    if action=="attackA":
        shutil.copyfile(name,name.with_name(name.name.replace("attackA","attackB")))
    print(action,flush=True)


def preview():
    original=[]
    for skin in ("Savar","Ismail"):
        frames=sld.read_frames(path(skin,"idleA"))
        n=len(frames)//16
        original.append([portrait(frames[n*d]) for d in (2,7,11)])
    edited=idle_samples(MOD/GRAPHICS/"u_cam_mameluke_idleA_x2.sld")
    sheet=Image.new("RGB",(900,900),"#596252")
    draw=ImageDraw.Draw(sheet)
    try: font=ImageFont.truetype("arial.ttf",22)
    except OSError: font=ImageFont.load_default()
    for col,(label,imgs) in enumerate(zip(("Savar","Ismail on Savar horse","Shah Ismail"),(original[0],edited,original[1]))):
        cx=150+col*300
        draw.text((cx,17),label,fill="white",font=font,anchor="mt")
        for r,im in enumerate(imgs):
            im=im.resize((im.width*2,im.height*2),0)
            sheet.paste(im,(cx-im.width//2,180+280*r-im.height//2),im)
    sheet.save(OUTPUT/"comparison.png")
    thumb=Image.new("RGB",(256,256),"#596252")
    im=edited[0].resize((edited[0].width*2,edited[0].height*2),0)
    im.thumbnail(thumb.size)
    thumb.paste(im,((256-im.width)//2,(256-im.height)//2),im)
    thumb.save(MOD/"thumbnail.png")
    motion_preview(font)


def motion_preview(font):
    """Render the packaged animations at a fixed ground anchor in each cell."""
    from animal_previews import on_grass, GRASS

    tiles = []
    for action, facing in (("walkA", 0), ("attackA", 7)):
        file = MOD / GRAPHICS / f"u_cam_mameluke_{action}_x2.sld"
        data = file.read_bytes()
        pos = 16
        poses = {}
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp) / "frame.sld"
            for idx in range(facing*60+60):
                start = pos
                flags = data[pos+8]
                pos += 12
                for bit in (1, 2, 4, 8, 16):
                    if flags & bit:
                        pos += (struct.unpack_from("<I",data,pos)[0]+3) & ~3
                phase = idx - facing*60
                if phase < 0 or phase % 2:
                    continue
                sample.write_bytes(data[:6]+struct.pack("<H",1)+data[8:16]+data[start:pos])
                f = sld.read_frames(sample)[0]
                image = Image.fromarray(on_grass(f))
                cell = image.crop((f.anchor_x-90, f.anchor_y-160, f.anchor_x+90, f.anchor_y+32))
                poses[phase] = cell.resize((270,288), Image.Resampling.NEAREST)
        tiles.append(poses)
    frames = []
    for t in range(0,60,2):
        sheet = Image.new("RGB",(540,314),GRASS)
        draw = ImageDraw.Draw(sheet)
        for col, (label, phase) in enumerate((("Walk",t*2%60), ("Attack",t))):
            sheet.paste(tiles[col][phase],(270*col,26))
            draw.text((135+270*col,2),label,fill="white",font=font,anchor="mt")
        frames.append(sheet)
    frames[0].save(OUTPUT/"motion.gif",save_all=True,append_images=frames[1:],
                   duration=65,loop=0,disposal=2)


def main():
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(build,ACTIONS))
    preview()
    modinfo.write(MOD/"info.json",{"Title":TITLE,"Author":"[sempire]","CacheStatus":0,
        "Description":"Shah Ismail carries his scimitar on the Savar's armored horse. Replaces the "
                      "regular Mameluke's six x2 animations and shows its three-tile range ring."})


if __name__=="__main__":
    main()

