#!/usr/bin/env python3
"""Rotating 3D network globe on a white cyan-wave backdrop, original animated composition."""
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
from functools import lru_cache
from scipy.spatial import ConvexHull
from render_motion import ft
import numpy as np
import math,hashlib,json,struct,io,shutil,argparse
ROOT=Path(__file__).resolve().parent
W,H=1600,420
OW,OH=1200,315
N=54; DURATION=100; S=2
X0,X1=455,1130
SW=(X1-X0)*S
TAU=math.tau
rng=np.random.default_rng(74)
# Quasi-uniform spherical mesh with irregular nodes. Rotate the 3D coordinates, not a 2D image.
n=234
i=np.arange(n)
z=1-2*(i+.5)/n
a=i*math.pi*(3-math.sqrt(5))
points=np.c_[np.sqrt(1-z*z)*np.cos(a),z,np.sqrt(1-z*z)*np.sin(a)]
points+=rng.normal(0,.037,points.shape)
points/=np.linalg.norm(points,axis=1)[:,None]
edges=sorted({tuple(sorted((int(x),int(y)))) for f in ConvexHull(points).simplices for x,y in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))})
radii=rng.uniform(1.1,3.1,n)
hot=set(rng.choice(n,37,replace=False))
packet_ids=rng.choice(len(edges),36,replace=False)
@lru_cache(None)
def background():
    im=Image.open(ROOT/'hero-source/wave-backdrop.png').convert('RGB')
    w,h=im.size;crop_h=round(w*H/W);y0=h-crop_h
    im=im.crop((0,y0,w,h)).resize((W,H),Image.Resampling.LANCZOS)
    arr=np.array(im,dtype=np.float32)
    near=np.min(arr,axis=2);white=np.clip((near-246)/7,0,1);arr+=(255-arr)*white[...,None]
    y,x=np.ogrid[:H,:W];edge=np.clip(np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))/27,0,1)
    arr=255-(255-arr)*edge[...,None]
    return Image.fromarray(np.uint8(np.round(arr)))
def ease(v):
    v=np.clip(v,0,1);return v*v*(3-2*v)
def coord(a):return ((float(a[0])-X0)*S,float(a[1])*S)
def dot(d,x,y,r,c):
    d.ellipse((S*(x-X0-r),S*(y-r),S*(x-X0+r),S*(y+r)),fill=c)
def line(d,pts,c,w=1):
    d.line([coord(p) for p in pts],fill=c,width=max(1,round(w*S)),joint='curve')
def col(a,b,t):
    return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
def ppoint(path,t):
    lens=[math.dist(a,b) for a,b in zip(path,path[1:])];l=t*sum(lens)
    for a,b,d in zip(path,path[1:],lens):
        if l<=d:return (a[0]+(b[0]-a[0])*l/d,a[1]+(b[1]-a[1])*l/d)
        l-=d
    return path[-1]
@lru_cache(None)
def composition():
    """The side waves, lettering and backdrop do not change between frames."""
    im=background().copy().convert('RGBA')
    layer=Image.new('RGBA',(W*S,H*S));g=ImageDraw.Draw(layer)
    for k in range(6):
        pts=[(x*S,(309+29*math.sin(TAU*(x/W*1.25+.11*k))+13*math.sin(TAU*x/W*2.1)+k*3)*S) for x in range(28,W-27,7)]
        g.line(pts,fill=(27,175,231,18+3*k),width=1)
    ink=(13,40,68,255)
    def label(x,y,lines,anchor='lm'):
        for k,txt in enumerate(lines):
            g.text((x*S,(y+k*43)*S),txt,font=ft(42*S,'display'),fill=ink,anchor=anchor)
    label(474,165,['LLM & Agentic','Systems'],'rm')
    label(1126,103,['GPU Computing'])
    label(1126,276,['ML Systems'])
    return Image.alpha_composite(im,layer.resize((W,H),Image.Resampling.LANCZOS))
def draw_frame(i):
    t=i/N
    im=composition().copy()
    layer=Image.new('RGBA',(SW,H*S));g=ImageDraw.Draw(layer)
    glow=Image.new('RGBA',(SW,H*S));gd=ImageDraw.Draw(glow)
    # A slightly tilted 3D rotation and perspective projection.
    theta=TAU*t+.31;c,s=math.cos(theta),math.sin(theta)
    rot=np.array([[c,0,s],[0,1,0],[-s,0,c]])
    tilt=.18;C,T=math.cos(tilt),math.sin(tilt)
    tilted=points@rot.T@np.array([[1,0,0],[0,C,-T],[0,T,C]]).T
    depth=tilted[:,2]
    radius=166
    # Project all vertices with perspective and preserve a fully round sphere silhouette.
    factor=radius*3.65/(3.65-depth);p=np.c_[800+tilted[:,0]*factor,197-tilted[:,1]*factor]
    # Three softly curved lateral connection paths, drawn beneath the globe.
    paths=[
      [(492,188),(542,188),(570,204),(641,204)],
      [(956,138),(1011,138),(1046,103),(1104,103)],
      [(960,244),(1019,244),(1050,276),(1104,276)]]
    for k,path in enumerate(paths):
        line(g,path,(16,143,202,135),1.15)
        dot(g,*path[0],2.6,(0,150,219,220));dot(g,*path[-1],2.6,(0,150,219,220))
        for j in range(5):
            q=(t*2.0+k*.28-j*.038)%1
            x,y=ppoint(path,q);dot(g,x,y,2.6 if j==0 else 1.6,(0,173,242,int(220*(1-j/6))))
            if j==0:dot(gd,x,y,8,(0,181,255,150))
    # Back-facing network edges are deliberately pale; front-facing connections are crisp.
    for x,y in sorted(edges,key=lambda e:float((depth[e[0]]+depth[e[1]])/2)):
        d=float((depth[x]+depth[y])/2)
        f=max(0.,min(1.,(d+.25)/1.25))
        rgb=col((115,189,222),(36,62,81),f)
        alpha=int(27+165*f)
        line(g,[p[x],p[y]],(*rgb,alpha),.65+.55*f)
    # Draw nodes back-to-front, with a few higher-connectivity points larger.
    for q in np.argsort(depth):
        x,y=p[q];d=depth[q];f=max(0.,min(1.,(d+.33)/1.33))
        r=radii[q]*(.67+.57*f)
        rgb=col((114,189,218),(30,53,72),f);dot(g,x,y,r,(*rgb,int(85+160*f)))
        if q in hot:
            b=(.5+.5*math.sin(TAU*(t*2+q*.137)))**2
            dot(gd,x,y,r+6+3*b,(0,176,255,int((55+115*b)*(.4+.6*f))))
            dot(g,x,y,max(1.7,r*.8),(0,157,224,int(100+155*b)))
    # Visible packets traverse genuine edges in the rotating graph.
    for j,eidx in enumerate(packet_ids):
        a,b=edges[eidx];d=(depth[a]+depth[b])/2
        if d<-.2:continue
        q=(t*3.0+j*.129)%1;pos=p[a]*(1-q)+p[b]*q
        r=1.8+1.1*max(0,d)
        dot(gd,*pos,r+5,(0,188,255,150));dot(g,*pos,r,(0,154,224,240));dot(g,*pos,r*.44,(239,255,255,250))
    # Smaller irregular cyan satellite nodes around the sphere emphasize depth without unrelated icons.
    for j in range(15):
        a=TAU*j/15+t*TAU
        x=800+math.cos(a)*(183+9*math.sin(j*5));y=197+math.sin(a)*(167+12*math.cos(j*3))
        if y<11 or y>389:continue
        q=int((j*17+3)%n);d=depth[q]
        if math.dist((x,y),p[q])<115:
            line(g,[p[q],(x,y)],(72,180,219,65),.65)
        b=.5+.5*math.sin(TAU*(t*2+j*.21))
        dot(gd,x,y,6,(36,180,243,int(80+70*b)));dot(g,x,y,2.2,(20,162,222,int(110+90*b)))
    halo=Image.new('RGBA',(SW,H*S),(30,180,247,0))
    halo.putalpha(glow.getchannel('A').filter(ImageFilter.GaussianBlur(5*S)))
    crop=im.crop((X0,0,X1,H))
    crop=Image.alpha_composite(crop,halo.resize((X1-X0,H),Image.Resampling.LANCZOS))
    crop=Image.alpha_composite(crop,layer.resize((X1-X0,H),Image.Resampling.LANCZOS))
    im.paste(crop,(X0,0))
    a=np.array(im.convert('RGB'))
    a[:8]=255;a[-8:]=255;a[:,:8]=255;a[:,-8:]=255
    return Image.fromarray(a)
def render(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        frames=[im.resize((OW,OH),Image.Resampling.LANCZOS) for im in pool.map(draw_frame,range(N))]
    print('Rendered',len(frames),'continuous rotation frames',flush=True)
    still=out/'hero.webp';anim=out/'hero-anim.webp'
    frames[16].save(still,'WEBP',quality=87,method=5)
    frames[0].save(anim,'WEBP',save_all=True,append_images=frames[1:],duration=DURATION,loop=0,quality=70,method=4,minimize_size=True)
    with Image.open(anim) as im:
        hs=set();blanks=[];edge=True;duration=0
        for j in range(im.n_frames):
            im.seek(j);a=np.asarray(im.convert('RGB'));hs.add(hashlib.sha256(a.tobytes()).hexdigest());duration+=im.info['duration']
            if np.all(a==255):blanks.append(j)
            edge &= all(np.min(e)>=250 for e in (a[0],a[-1],a[:,0],a[:,-1]))
        n=im.n_frames;print('frames',n,'distinct',len(hs),'blank',blanks,'duration',duration,'near-white outer edges (lossy codec)',edge,flush=True)
        assert n==N and len(hs)==n and not blanks and edge and duration==N*DURATION
    shutil.copyfile(still,out/'hero-light.webp');shutil.copyfile(anim,out/'hero-anim-light.webp')
    result=[{'key':'hero','theme':k,'animated':'hero-anim'+s+'.webp','still':'hero'+s+'.webp','size':[OW,OH],'frames':n,'distinct':n,'bytes':anim.stat().st_size,'duration_ms':duration,'background':'#FFFFFF','scene':'Original continuously rotating 3D network mesh, cyan wave backdrop and animated light pulses around three professional specialties'} for k,s in [('dark',''),('light','-light')]]
    (out/'hero-manifest.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'assets/profile'));p.add_argument('--preview',action='store_true');a=p.parse_args()
    if a.preview:
        draw_frame(8).save(ROOT/'review/hero-globe-preview.png')
    else:render(a.out)
