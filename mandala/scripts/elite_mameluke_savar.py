"""Render the game's original Elite Mameluke on the current Savar horse (x2).

Run with mandala's Python and opencv-python-headless. Rider outlines are in
input/game/34_elite_mameluke_savar. The Savar tracings and saddle reconstruction
are shared with the regular Ismail rider swap. The throw is timed to the elite unit's projectile.
"""
import json
import struct
import tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import ismail_savar as horse
from mandala import modinfo, sld
from mandala.retime import synced
from white_mameluke import GRAPHICS, encode, portrait

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "input/game/34_elite_mameluke_savar"
ELITE = ROOT / "input/game/06_mameluke/mame_elite"
OUTPUT = ROOT / "output/34_elite_mameluke_savar"
TITLE = "[sempire] Elite Mameluke on Savar Horse"
MOD = OUTPUT / TITLE
ACTIONS = ("idleA", "walkA", "attackA", "deathA", "decayA")
SAVAR_INPUTS = (horse.SOURCE/"riders.json", *(horse.path("Savar",a)
                for a in ("idleA","walkA","deathA","decayA")))
ORIGIN = np.array([horse.AX, horse.AY])

def attack_order():
    """Zero-based sprite poses for the Elite Mameluke's 60 simulation frames."""
    # VER 8.9, unit 556 (UDERV), graphic 1787, projectile 736: frame delay 12
    # at 1/60 s per frame. The Saladin record uses the same graphic with delay 30.
    # In the source the hand drives the sword forward on pose 32. Play the
    # downswing and follow-through one-to-one; retime only preparation and recovery.
    first_swing, release_pose, release_tick, follow_end = 27,32,12,39
    start_tick=release_tick-(release_pose-first_swing)
    windup=[n-1 for n in synced(first_swing+1,start_tick+1,first_swing+1,start_tick+1)]
    swing=list(range(first_swing+1,follow_end+1))
    remaining=60-len(windup)-len(swing)
    recovery=[follow_end+n for n in synced(59-follow_end,remaining,1,1)]
    return windup+swing+recovery


def filename(action):
    return f"u_cam_mameluke_elite_{action}_x2.sld"


@lru_cache(maxsize=1)
def tracings():
    return json.loads((SOURCE / "rider.json").read_text())


def drawn(pose, direction, art):
    import cv2
    pts = [tuple(map(int, pair.split(","))) for pair in tracings()[pose][direction].split()]
    origin = (90, 140) if pose == "idle" else (120, 110)
    poly = (np.array(pts) + ORIGIN - origin).astype(np.int32)
    matte = np.zeros(horse.SHAPE, np.uint8)
    cv2.fillPoly(matte, [poly], 255)
    return matte & art[:, :, 3]


def mounted_seed(ref, target, neutral, moving):
    """Match the common patterned coat before transporting the idle tracing."""
    import cv2
    base, _ = ref
    art, _ = target
    by,bx = np.nonzero((base[:,:,4]>60) & (neutral>0))
    y,x = np.nonzero(art[:,:,4]>60)
    if not len(x) or not len(bx):
        return horse.transfer(ref,target,neutral)
    shift = np.rint([np.median(x)-np.median(bx),np.median(y)-np.median(by)]).astype(int)
    shift = np.clip(shift,-20,20)
    if moving:
        return horse.transfer(ref,target,neutral)
    fit = np.roll(neutral,tuple(shift[::-1]),axis=(0,1))
    # Small changes of gait move the sword and boots relative to the coat.
    # Optical flow follows them, with a registered pose to preserve their tips.
    tracked = horse.transfer(ref,target,neutral)
    fit &= art[:,:,3]
    return (tracked | (fit & cv2.dilate(tracked,np.ones((7,7),np.uint8))))


def clear_camel_tack(art, matte):
    """Split the red saddle, pale baggage and reins away from the woven blue coat."""
    import cv2
    r,g,b=art[:,:,:3].astype(np.int16).transpose(2,0,1)
    team=(art[:,:,4]>15)
    y,x=np.nonzero(matte)
    if not len(x):
        return matte
    bounds=np.s_[max(0,y.min()-9):y.max()+10,max(0,x.min()-9):x.max()+10]
    r,g,b,team,mat=r[bounds],g[bounds],b[bounds],team[bounds],matte[bounds].copy()
    distance=cv2.distanceTransform((~team).astype(np.uint8),cv2.DIST_L2,5)
    red=(r-g>48)&(r>1.55*g)&(r-b>45)&~team
    saddle=cv2.dilate(red.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))>0
    steel=(np.abs(r-b)<42)&(np.abs(r-g)<28)&(np.abs(g-b)<26)
    mat[~team & (red | (saddle & (distance>2.5) & ~steel))]=0
    # A camel's muzzle or a rein can cross the blade in front views.
    # Steel is grey and the rider's hand remains close to his coloured sleeve.
    earth=(r-b>20)&(r>=g)&(g>=b-3)
    mat[(distance>13)&earth&~steel]=0
    n,labels,stats,_=cv2.connectedComponentsWithStats(mat)
    for label in range(1,n):
        region=labels==label
        if not np.any(team[region]) and distance[region].min()>4:
            _,_,w,h,area=stats[label]
            blade=(max(w,h)>=5 and area/max(w,h)<7 and np.mean(steel[region])>0.42)
            if not blade:
                mat[region]=0
    result=np.zeros_like(matte)
    result[bounds]=mat
    return result


def elite_masks(action, direction, seq, neutral):
    import cv2
    ref, idle = neutral
    if action in ("idleA","walkA"):
        return [clear_camel_tack(item[0],mounted_seed(ref,item,idle,False)) for item in seq]
    if action.startswith("attack"):
        masks=horse.segment("Elite",action,direction,seq,neutral,None)
    else:
        keys={0:mounted_seed(ref,seq[0],idle,True),24:mounted_seed(ref,seq[24],idle,True)}
        for p in (34,38,43,59):
            keys[p]=drawn(str(p),direction,seq[p][0])
        masks=[None]*len(seq)
        for (start,a),(end,b) in zip(sorted(keys.items()), sorted(keys.items())[1:]):
            middle=(start+end)//2
            masks[start],masks[end]=a,b
            for p in range(start+1,middle+1):
                masks[p]=horse.transfer(seq[p-1],seq[p],masks[p-1])
            for p in range(end-1,middle,-1):
                masks[p]=horse.transfer(seq[p+1],seq[p],masks[p+1])
    if action.startswith("attack"):
        # A thin, fast scimitar can jump completely outside its previous silhouette.
        # Recover exposed blade/arm pixels touching the moving rider, while the
        # bridle and the camel's head stay on the original mount.
        mount=(ref[0][:,:,3]>0) & (idle==0)
        exclusion=cv2.dilate(mount.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
        for idx,(art,_) in enumerate(seq):
            team=(art[:,:,4]>45)
            nearby=cv2.dilate(team.astype(np.uint8),np.ones((37,37),np.uint8)).astype(bool)
            masks[idx][team]=255
            airborne=(~exclusion & (art[:,:,3]>0))
            _,groups=cv2.connectedComponents((airborne | (masks[idx]>0)).astype(np.uint8))
            hits=np.unique(groups[(masks[idx]>0) & nearby])
            masks[idx][airborne & np.isin(groups,hits[hits!=0])]=255
            masks[idx]=clear_camel_tack(art,masks[idx])
    else:
        for idx in range(35):
            masks[idx]=clear_camel_tack(seq[idx][0],masks[idx])
    return masks


def facing_refs(frames, final=False):
    stride=len(frames)//16
    return [horse.layers(frames[(d+int(final))*stride-int(final)]) for d in range(16)]


def saddle_motion(seq):
    """Track tack in adjacent Savar frames and close the stride at its loop point."""
    import cv2
    ax,ay=ORIGIN
    region=np.s_[ay-94:ay-17,ax-45:ax+46]
    grey=[cv2.cvtColor(view[region],cv2.COLOR_RGB2GRAY) for _,view in seq]
    deltas=[]
    for i,base in enumerate(grey):
        area=np.zeros_like(base)
        area[22:59,22:69]=seq[i][0][region][22:59,22:69,3]
        pts=cv2.goodFeaturesToTrack(base,60,0.015,3,mask=area)
        nxt=grey[(i+1)%len(seq)]
        fwd,ok,_=cv2.calcOpticalFlowPyrLK(base,nxt,pts,None,winSize=(13,13),maxLevel=2)
        back,ok2,_=cv2.calcOpticalFlowPyrLK(nxt,base,fwd,None,winSize=(13,13),maxLevel=2)
        keep=(ok.ravel()>0)&(ok2.ravel()>0)&(np.linalg.norm(back-pts,axis=2).ravel()<0.8)
        if np.count_nonzero(keep)<3:
            raise ValueError(f"Too few saddle landmarks in Savar walk frame {i}")
        deltas.append(np.median((fwd-pts)[keep,0],axis=0))
    deltas=np.asarray(deltas)
    position=np.cumsum(deltas-deltas.mean(axis=0),axis=0)
    position=np.roll(position,1,axis=0)
    position=(np.roll(position,1,axis=0)+2*position+np.roll(position,-1,axis=0))/4
    return np.rint(position-position.mean(axis=0)).astype(int)


@lru_cache(maxsize=1)
def blade_tracings():
    return json.loads((SOURCE/"savar_walk_blade.json").read_text())


def walk_rider_mask(art, matte, direction):
    """Separate the camel reins from the rider's hands and curved blade."""
    import cv2
    table=blade_tracings()
    offset=ORIGIN-table["elite_origin"]
    def polygon(line):
        return (np.array([list(map(int,p.split(","))) for p in line.split()])+offset).astype(np.int32)
    result=matte.copy()
    key=str(direction)
    for outline in table["elite_reins"].get(key,[]):
        cv2.fillPoly(result,[polygon(outline)],0)
    if key in table["elite_blade"]:
        blade=np.zeros_like(matte)
        cv2.fillPoly(blade,[polygon(table["elite_blade"][key])],255)
        color=art[:,:,:3].astype(np.int16)
        steel=(color.max(axis=2)-color.min(axis=2)<74)&(art[:,:,4]<12)
        result|=blade & art[:,:,3] & (steel.astype(np.uint8)*255)
    # Skin and leather share colours with the tack. Restore the original pixels
    # inside the traced wrists and fingers after cutting away the reins.
    hands=np.zeros_like(matte)
    cv2.fillPoly(hands,[polygon(line) for line in table["elite_hands"][direction]],255)
    result|=hands & art[:,:,3]
    return result


def savar_blade_curve(direction, phase):
    table=blade_tracings()
    def points(line):
        return np.array([list(map(int,p.split(","))) for p in line.split()])
    if phase is None:
        curve=points(table["idle"][direction])
    else:
        phases=table["phases"]+[30]
        lower=np.searchsorted(phases,phase,side="right")-1
        outlines=table["walk"][direction]
        fraction=(phase-phases[lower])/(phases[lower+1]-phases[lower])
        curve=(1-fraction)*points(outlines[lower])+fraction*points(outlines[(lower+1)%len(outlines)])
    return np.rint(curve+ORIGIN-table["origin"]).astype(np.int32)


def clean_walk_mounts(direction, walk, neutral, rider_masks, idle_mask):
    """Uncover the mail under the Savar blade before repairing the saddle or adding the elite."""
    import cv2
    seq=[*walk,neutral]
    masks=[*rider_masks,idle_mask]
    ax,ay=ORIGIN
    region=np.s_[ay-145:ay-22,ax-90:ax+90]
    origin=np.array([ax-90,ay-145])
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    sources=[]
    for i,((art,view),rider) in enumerate(zip(seq,masks)):
        raw=art[region]
        curve=savar_blade_curve(direction,i if i<len(walk) else None)
        band=np.zeros(raw.shape[:2],np.uint8)
        cv2.polylines(band,[(curve-origin).astype(np.int32)],False,255,15)
        grey=cv2.cvtColor(view[region],cv2.COLOR_RGB2GRAY)
        color=raw[:,:,:3].astype(np.int16)
        bright=(grey>99)&(color.max(axis=2)-color.min(axis=2)<80)&(raw[:,:,4]<12)
        ridge=grey.astype(np.int16)-cv2.GaussianBlur(grey,(0,0),3).astype(np.int16)
        seeds=(bright & (ridge>9) & (band>0) & (raw[:,:,3]>0)).astype(np.uint8)
        hole=(cv2.dilate(seeds,kernel)>0)&(band>0)
        silhouette=cv2.inpaint(raw[:,:,3],hole.astype(np.uint8),4,cv2.INPAINT_NS)
        guide=cv2.inpaint(grey,hole.astype(np.uint8),4,cv2.INPAINT_TELEA)
        valid=(raw[:,:,3]>0)&~hole&(rider[region]==0)
        sources.append((raw,hole,silhouette,guide,valid))
    cleaned=[]
    for i,(raw,hole,silhouette,guide,_) in enumerate(sources):
        art=seq[i][0].copy()
        dst=art[region]
        dst[hole]=0
        fill=hole & (raw[:,:,3]>0) & (silhouette>=128)
        y,x=np.nonzero(fill)
        if len(y):
            # First extrapolate adjacent real texture for pixels hidden throughout
            # the stride. Prefer registered, exposed mail from another pose wherever possible.
            known=(~hole)&(raw[:,:,3]>0)&(masks[i][region]==0)
            _,labels=cv2.distanceTransformWithLabels((~known).astype(np.uint8),cv2.DIST_L2,5,
                                                     labelType=cv2.DIST_LABEL_PIXEL)
            ky,kx=np.nonzero(known)
            owners=np.zeros((labels.max()+1,2),np.int32)
            owners[labels[ky,kx]]=np.column_stack((ky,kx))
            my,mx=owners[labels[y,x]].T
            height,width=guide.shape
            ry=np.clip(2*my-y,0,height-1)
            rx=np.clip(2*mx-x,0,width-1)
            usable=known[ry,rx]
            dst[y,x]=raw[np.where(usable,ry,my),np.where(usable,rx,mx)]
            best=np.full(len(y),np.inf)
            for step in (5,-5,9,-9,14):
                j=(i+step)%len(walk)
                donor,_,_,other,valid=sources[j]
                flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(guide,other,None)
                dx=np.rint(x+flow[y,x,0]).astype(int).clip(0,width-1)
                dy=np.rint(y+flow[y,x,1]).astype(int).clip(0,height-1)
                error=np.zeros(len(y))
                for oy,ox in ((-5,0),(5,0),(0,5),(0,-5)):
                    a=guide[(y+oy).clip(0,height-1),(x+ox).clip(0,width-1)].astype(int)
                    b=other[(dy+oy).clip(0,height-1),(dx+ox).clip(0,width-1)].astype(int)
                    error+=np.abs(a-b)
                better=valid[dy,dx]&(error<best)
                dst[y[better],x[better]]=donor[dy[better],dx[better]]
                best[better]=error[better]
        cleaned.append(art)
    return cleaned[:-1],cleaned[-1]


def lower_coat(art, matte):
    """Find both edges of the lower coat, including split skirts in front views."""
    y,x=np.nonzero((art[:,:,4]>60)&(matte>0))
    lo,hi=np.percentile(y,[56,94])
    strip=x[(y>=lo)&(y<=hi)]
    left,right=np.percentile(strip,[6,94])
    return np.array([(left+right)/2,(lo+hi)/2]),left,right


def seated_attack(seq, masks, idle_art, idle_mask):
    """Keep the boots and skirt at the saddle while allowing the upper body to swing."""
    import cv2
    center,left,right=lower_coat(idle_art,idle_mask)
    centers=np.array([lower_coat(art,mask)[0] for (art,_),mask in zip(seq,masks)])
    corrections=np.clip(center-centers,[-9,-7],[9,7])
    padded=np.pad(corrections,((2,2),(0,0)),mode="edge")
    offsets=np.rint(sum(w*padded[i:i+len(seq)] for i,w in enumerate((1,4,6,4,1)))/16).astype(int)
    y,x=np.ogrid[:horse.SHAPE[0],:horse.SHAPE[1]]
    leg_zone=(y>=round(center[1]))&(x>=left-7)&(x<=right+7)
    planted=leg_zone&(idle_mask>0)
    for i,((art,_),matte) in enumerate(zip(seq,masks)):
        dx,dy=offsets[i]
        moving=np.roll(art,(dy,dx),axis=(0,1))
        mask=np.roll(matte,(dy,dx),axis=(0,1))
        # The blade can cross below the belt. Keep the exposed length outside the
        # legs, while clearing moving coat and boots at the edge of the fixed skirt.
        fabric=((moving[:,:,4]>40)&(mask>0)).astype(np.uint8)
        near_fabric=cv2.dilate(fabric,np.ones((9,9),np.uint8))>0
        mask[(y>=round(center[1])) & (leg_zone|near_fabric)]=0
        moving[planted]=idle_art[planted]
        mask[planted]=255
        yield moving,mask


def build(action):
    import cv2
    cv2.setNumThreads(1)
    if action=="decayA":
        return build_decay()
    living=action!="deathA"
    horse_action="idleA" if action.startswith("attack") else action
    camel=sld.read_frames(ELITE/filename(action))
    savar=sld.read_frames(horse.path("Savar",horse_action))
    if len(camel)!=961:
        raise ValueError(f"{action} has {len(camel)} native frames")
    hi=facing_refs(savar if horse_action=="idleA" else sld.read_frames(horse.path("Savar","idleA")))
    ei=facing_refs(camel if action=="idleA" else sld.read_frames(ELITE/filename("idleA")))
    if not living:
        hd=facing_refs(savar,True)
        ed=facing_refs(camel,True)
    stride=len(savar)//16
    dest=MOD/GRAPHICS/filename(action)
    dest.parent.mkdir(parents=True,exist_ok=True)
    part=dest.with_suffix(".part")
    with part.open("wb") as stream:
        stream.write(struct.pack("<4sHHHHI",b"SLDX",4,len(camel),0,16,255))
        for d in range(16):
            ref=hi[d]
            old=horse.traced("Savar","idle",d,ref[0])
            native=drawn("idle",d,ei[d][0])
            held_pose=action in ("walkA","idleA")
            e=[ei[d]] if held_pose else horse.poses(camel,d)
            h=horse.poses(savar,d,1 if horse_action=="idleA" else None)
            hdead=edead=None
            if not living:
                hdead=(hd[d],horse.traced("Savar","fallen",d,hd[d][0]))
                edead=(ed[d],drawn("59",d,ed[d][0]))
            hm=horse.segment("Savar",horse_action,d,h,(ref,old),hdead)
            fixed_mask=clear_camel_tack(ei[d][0],native)
            if action=="walkA":
                fixed_mask=walk_rider_mask(ei[d][0],fixed_mask,d)
            em=[fixed_mask] if held_pose else elite_masks(action,d,e,(ei[d],native))
            swing=seated_attack(e,em,ei[d][0],fixed_mask) if action=="attackA" else None
            other=(8-d)%16
            opp=horse.exposed_horse(hi[other][0],horse.traced("Savar","idle",other,hi[other][0]))
            mirror=np.roll(opp[:,::-1],1,axis=1)
            edge=np.array([list(map(int,p.split(","))) for p in horse.tracings()["saddle_edge"][d].split()])
            edge+=ORIGIN-[100,128]
            home=horse.rider_center(old)
            if action=="walkA":
                gait=saddle_motion(h)
                saddle_patch=cv2.dilate(old,np.ones((9,9),np.uint8))>0
                walk_art,idle_art=clean_walk_mounts(d,h,ref,hm,old)
                neutral_mount=horse.horse_layer(idle_art,old,True,mirror,edge)
            angle=d*np.pi/8
            seat=np.array([-15*np.cos(angle),18-8*np.sin(angle)])
            if not living:
                rest=horse.rider_center(hdead[1])-horse.rider_center(edead[1])
            horses={}
            attack_frames=[]
            for p in range(60):
                if action=="deathA":
                    hp=int(np.rint(np.interp(p,[0,30,34,38,43,51,59],[0,0,18,23,29,39,stride-1])))
                    if 0<hp<18:
                        hp=0
                else:
                    hp=int(np.rint(p*(len(h)-1)/59))
                if hp not in horses:
                    mounted=living or (action=="deathA" and hp==0)
                    source,mask=(ref[0],old) if action=="deathA" and hp==0 else (h[hp][0],hm[hp])
                    offset=np.rint(np.clip(horse.rider_center(mask)-home,-12,12)).astype(int) if mounted else 0
                    if action=="walkA":
                        offset=gait[hp]
                        source=walk_art[hp]
                    horses[hp]=horse.horse_layer(source,mask,mounted,mirror if mounted else None,
                                                  edge+offset if mounted else None)
                    if action=="walkA":
                        delta=tuple(gait[hp][::-1])
                        patch=np.roll(saddle_patch,delta,axis=(0,1))
                        horses[hp][patch]=np.roll(neutral_mount,delta,axis=(0,1))[patch]
                mount=horses[hp]
                shift=seat.copy()
                if action=="walkA":
                    shift+=gait[hp]
                if action=="deathA":
                    t=np.clip((p-31)/12,0,1)
                    shift=(1-t)*seat+t*rest
                front=None
                if not living and p>=43 and 6<=d<=10:
                    front=(h[hp][0][:,:,3]>0)&(hm[hp]==0)
                rp=0 if held_pose else p
                rider,rider_mask=next(swing) if swing is not None else (e[rp][0],em[rp])
                art=horse.composite(mount,rider,rider_mask,shift,front)
                frame=horse.game_frame(art,savar[d*stride+hp])
                packed=encode(frame,living)
                if d==0 and p==0:
                    first=packed
                if swing is not None:
                    attack_frames.append(packed)
                else:
                    stream.write(packed[:10]+struct.pack("<H",d*60+p)+packed[12:])
            if attack_frames:
                for tick,pose in enumerate(attack_order()):
                    packed=attack_frames[pose]
                    stream.write(packed[:10]+struct.pack("<H",d*60+tick)+packed[12:])
        stream.write(first[:10]+struct.pack("<H",960)+first[12:])
    part.replace(dest)
    print(action,flush=True)


def build_decay():
    """Sink the final composite at the native decay rate, including the dismounted rider."""
    import cv2
    src=sld.read_frames(ELITE/filename("decayA"))
    shadows=sld.read_frames(horse.path("Savar","decayA"))
    stride=len(shadows)//16
    dest=MOD/GRAPHICS/filename("decayA")
    keyframes=samples(MOD/GRAPHICS/filename("deathA"),{d*60+59 for d in range(16)})
    yy,xx=np.indices(horse.SHAPE)
    part=dest.with_suffix(".part")
    with part.open("wb") as stream:
        stream.write(struct.pack("<4sHHHHI",b"SLDX",4,len(src),0,16,255))
        for d in range(16):
            body=horse.layers(keyframes[d*60+59])[0]
            visible=body[:,:,3]>0
            depth=cv2.distanceTransform(visible.astype(np.uint8),cv2.DIST_L2,5)
            # Keep coherent patches of mail and cloth as the low edges sink.
            grain=2*np.sin(xx/5.4+yy/8.1)+2*np.cos(yy/4.7-xx/7.9)
            relief=depth-0.18*(yy-horse.AY)+grain
            y,x=np.nonzero(visible)
            order=np.argsort(relief[visible],kind="stable")
            y,x=y[order],x[order]
            counts=np.array([np.count_nonzero(src[d*60+p].alpha) for p in range(60)])
            coverage=np.minimum.accumulate(np.clip(counts/counts[0],0,1))
            for p,fraction in enumerate(coverage):
                omitted=min(len(x)-1,round(len(x)*(1-fraction)))
                px,py=x[omitted:],y[omitted:]
                down=round(14*(1-fraction))
                art=np.zeros_like(body)
                art[py+down,px]=body[py,px]
                frame=horse.game_frame(art,shadows[d*stride+round(p*(stride-1)/59)])
                packed=encode(frame,False)
                if d==0 and p==0: first=packed
                stream.write(packed[:10]+struct.pack("<H",d*60+p)+packed[12:])
        stream.write(first[:10]+struct.pack("<H",960)+first[12:])
    part.replace(dest)
    print("decayA",flush=True)


def samples(file, indices):
    """Read selected rendered frames without expanding a full sheet of range rings."""
    data=file.read_bytes()
    pos=16
    result={}
    with tempfile.TemporaryDirectory() as tmp:
        sample=Path(tmp)/"one.sld"
        for index in range(struct.unpack_from("<H",data,6)[0]):
            start=pos
            flags=data[pos+8]
            pos+=12
            for bit in (1,2,4,8,16):
                if flags&bit:
                    size=struct.unpack_from("<I",data,pos)[0]
                    pos+=(size+3)&~3
            if index in indices:
                sample.write_bytes(data[:6]+struct.pack("<H",1)+data[8:16]+data[start:pos])
                result[index]=sld.read_frames(sample)[0]
        if pos!=len(data):
            raise ValueError(f"Unexpected data after last frame of {file}")
    return result


def preview():
    facing=(0,7,11)
    native=sld.read_frames(ELITE/filename("idleA"))
    swap=samples(MOD/GRAPHICS/filename("idleA"),{d*60 for d in facing})
    stock=sld.read_frames(horse.path("Savar","idleA"))
    sheet=Image.new("RGB",(780,740),"#596252")
    draw=ImageDraw.Draw(sheet)
    try: font=ImageFont.truetype("arial.ttf",19)
    except OSError: font=ImageFont.load_default()
    for col,(label,src,n) in enumerate((("Original Elite Mameluke",native,60),("Elite rider on Savar horse",swap,60),("Original Savar",stock,len(stock)//16))):
        x=col*260+130
        draw.text((x,12),label,font=font,fill="white",anchor="mt")
        for row,d in enumerate(facing):
            img=portrait(src[d*n])
            img=img.resize((img.width*2,img.height*2),0)
            img.thumbnail((245,218),Image.Resampling.NEAREST)
            sheet.paste(img,(x-img.width//2,47+row*225+(218-img.height)//2),img)
            if col==1 and row==0:
                thumb=Image.new("RGB",(256,256),"#596252")
                thumb.paste(img,((256-img.width)//2,(256-img.height)//2),img)
                thumb.save(MOD/"thumbnail.png")
    sheet.save(OUTPUT/"comparison.png")
    from animal_previews import on_grass, GRASS
    # Six seconds loops both clocks exactly: five 1.2 s walk cycles and three
    # attacks with a 2 s base reload. At 40 ms per GIF frame, release is tick 5.
    frames=[Image.new("RGB",(704,346),GRASS) for _ in range(150)]
    for col,(action,d,label) in enumerate((("walkA",0,"Walk"),("attackA",7,"Attack"))):
        if action=="walkA":
            phases=[(i*2)%60 for i in range(len(frames))]
        else:
            phases=[min(59,((i%50)*12)//5) for i in range(len(frames))]
        poses=samples(MOD/GRAPHICS/filename(action),{d*60+p for p in phases})
        if action=="walkA":
            detail=Image.new("RGB",(576,238),GRASS)
            for col_index,(f,label,dx,dy) in enumerate(((native[0],"Original elite rider",0,0),
                                                       (poses[0],"Corrected walk",-15,18))):
                x,y=f.anchor_x+dx-16,f.anchor_y+dy-128
                art=Image.fromarray(on_grass(f)).crop((x,y,x+96,y+68))
                detail.paste(art.resize((288,204),Image.Resampling.NEAREST),(col_index*288,34))
                ImageDraw.Draw(detail).text((col_index*288+144,6),label,font=font,fill="white",anchor="mt")
            detail.save(OUTPUT/"walk-hands.png")
        for i,sheet in enumerate(frames):
            f=poses[d*60+phases[i]]
            ground=Image.fromarray(on_grass(f))
            crop=ground.crop((f.anchor_x-88,f.anchor_y-145,f.anchor_x+88,f.anchor_y+15))
            sheet.paste(crop.resize((352,320),Image.Resampling.NEAREST),(col*352,26))
            ImageDraw.Draw(sheet).text((col*352+176,3),label,fill="white",anchor="mt",font=font)
    frames[0].save(OUTPUT/"motion.gif",save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=2)
    modinfo.write(MOD/"info.json",{"Title":TITLE,"Author":"[sempire]","CacheStatus":0,
                  "Description":"The original Elite Mameluke rider on the Savar's armored horse, with a scimitar attack and a three-tile range ring."})


def main():
    for path in SAVAR_INPUTS:
        if not path.is_file():
            raise FileNotFoundError(path)
    with ProcessPoolExecutor(max_workers=3) as pool:
        list(pool.map(build,ACTIONS[:-1]))
    build("decayA")
    preview()
    (MOD/GRAPHICS/filename("attackB")).unlink(missing_ok=True)


if __name__=="__main__":
    main()
