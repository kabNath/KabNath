#!/usr/bin/env python3
"""Original schematic motion illustrations. No runtime JS or external assets.
Run: python render_motion.py --out assets/profile/projects
Dependencies: Pillow with WebP animation support and NumPy.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
from functools import lru_cache
import argparse, math, json, hashlib, os
import numpy as np
from concurrent.futures import ProcessPoolExecutor
W,H=960,560
N=48
FPS=12
TAU=math.tau
ROOT=Path(__file__).resolve().parent
FONTDIR=ROOT/'fonts' if (ROOT/'fonts').is_dir() else Path('/usr/share/fonts/truetype/artifacts')
def rgb(c):
    if isinstance(c,tuple): return c[:3]
    c=c.lstrip('#')
    return tuple(int(c[i:i+2],16) for i in (0,2,4))
def mix(a,b,t):
    return tuple(int(x+(y-x)*max(0,min(1,t))) for x,y in zip(rgb(a),rgb(b)))
def rgba(c,a=255): return (*rgb(c),int(a))
def clamp(x): return max(0,min(1,x))
def lerp(a,b,t): return a+(b-a)*t
def ease(x): x=clamp(x); return x*x*(3-2*x)
@lru_cache(None)
def ft(size,weight='regular'):
    names={'regular':('inter/Inter_400Regular.ttf','DejaVuSans.ttf'),
           'bold':('inter/Inter_700Bold.ttf','DejaVuSans-Bold.ttf'),
           'display':('space-grotesk/SpaceGrotesk_700Bold.ttf','DejaVuSans-Bold.ttf'),
           'mono':('mono/DejaVuSansMono.ttf','DejaVuSansMono.ttf')}
    p,f=names[weight]
    try:return ImageFont.truetype(str(FONTDIR/p),size)
    except OSError:return ImageFont.truetype(f,size)
META={
'boussole':('Boussole','LLM / DATA ENGINEERING','Question → SQL / RAG → evidence-checked answer','#42d9ee','#3a68ff'),
'vidimus':('Vidimus','AI ASSURANCE','Trace hashes → Merkle root → signed attestation','#b5a0ff','#7058fa'),
'spec-conformance-agent':('Spec Conformance Agent','AGENTIC / 3GPP & O-RAN','Clause retrieval → evidence guards → review or verdict','#42d9ee','#446aff'),
'gpu-ai-ran-phy-lab':('GPU AI-RAN PHY Lab','GPU / WIRELESS PHY','OFDM pilots → LS / MMSE → channel reconstruction','#83e6a9','#168b90'),
'cuda-phy-channel-estimation':('CUDA Channel Estimation','GPU KERNEL ENGINEERING','Complex GEMM · naive / tiled / cuBLAS','#b4e879','#1da69a'),
'sionna-link-adaptation-drl':('Sionna Link Adaptation','DEEP RL / RADIO','SNR + ACK/NACK → MCS selection → feedback','#55e2d4','#2979df'),
'federated-csi-feedback':('Federated CSI Feedback','DISTRIBUTED LEARNING','Local CsiNet updates → FedAvg → global model','#71d9ff','#8066ee'),
'camoe':('CAMoE','CHANNEL-AWARE MODEL ROUTING','Channel quality conditions the local / remote expert gate','#60e5c1','#5b71e8'),
'frix':('FRIX','EXECUTION RESEARCH','Order book replay → child orders → cost attribution','#ffc57a','#ef9360'),
'market-regime-engine':('Market Regime Engine','QUANTITATIVE ML / RISK','Market features → regime → allocation & risk controls','#ffc87e','#dc7c59'),
'ai-capital':('AI-Capital','SYSTEMATIC ALLOCATION','Cross-asset scoring → top-3 → risk-bounded weights','#f7c56e','#dc8b52')
}
@lru_cache(None)
def background(key,light):
    a,b=map(rgb,META[key][-2:])
    y,x=np.ogrid[:H,:W]
    if light:
        base=np.zeros((H,W,3),dtype=float)+np.array((246,249,252))
        intensity=.10*np.exp(-(((x-770)/390)**2+((y-230)/260)**2))
        base=base*(1-intensity[:,:,None])+np.array(a)*intensity[:,:,None]
        intensity=.05*np.exp(-(((x-40)/280)**2+((y-390)/230)**2))
        base=base*(1-intensity[:,:,None])+np.array(b)*intensity[:,:,None]
    else:
        base=np.zeros((H,W,3),dtype=float)+np.array((9,18,33))
        intensity=.16*np.exp(-(((x-715)/410)**2+((y-270)/250)**2))
        base=base*(1-intensity[:,:,None])+np.array(a)*intensity[:,:,None]
        intensity=.12*np.exp(-(((x-150)/350)**2+((y-370)/240)**2))
        base=base*(1-intensity[:,:,None])+np.array(b)*intensity[:,:,None]
    im=Image.fromarray(np.uint8(base),'RGB')
    d=ImageDraw.Draw(im)
    line=mix((246,249,252) if light else (11,20,36),a,.13 if light else .10)
    for xx in range(40,960,28):
        for yy in range(148,470,28):
            d.ellipse((xx,yy,xx+1,yy+1),fill=line)
    return im

class Canvas:
    def __init__(self,key,light,t):
        self.key=key;self.light=light;self.t=t
        self.im=background(key,light).copy();self.d=ImageDraw.Draw(self.im)
        self.raw=rgb(META[key][-2]);self.raw2=rgb(META[key][-1])
        self.a=mix(self.raw,(14,74,109),.55) if light else self.raw
        self.b=mix(self.raw2,(32,45,85),.18) if light else self.raw2
        if light and key in ('frix','market-regime-engine','ai-capital'):
            self.a=(139,87,32); self.b=(157,73,36)
        self.bg=(246,249,252) if light else (12,22,40)
        self.panel=(232,240,246) if light else (19,34,53)
        self.panel2=(216,229,239) if light else (26,43,66)
        self.edge=(172,190,207) if light else (57,83,105)
        self.fg=(20,35,53) if light else (239,246,255)
        self.muted=(66,86,106) if light else (161,183,205)
        self.green=(12,123,84) if light else (95,232,167)
        self.red=(174,51,63) if light else (255,124,132)
        self.gold=(151,94,18) if light else (255,193,103)
        self.header()
    def txt(self,x,y,s,sz=20,c=None,w='regular',anchor='lt'):
        self.d.text((x,y),s,font=ft(sz,w),fill=c or self.fg,anchor=anchor,stroke_width=0)
    def line(self,pts,c=None,width=2):self.d.line(pts,fill=c or self.edge,width=width,joint='curve')
    def rr(self,b,r=10,fill=None,outline=None,width=1):self.d.rounded_rectangle(b,r,fill=fill,outline=outline,width=width)
    def circ(self,x,y,r,fill,outline=None,width=1): self.d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=width)
    def poly(self,pts,c,outline=None): self.d.polygon(pts,fill=c,outline=outline)
    def header(self):
        self.rr((15,15,944,544),22,outline=mix(self.edge,self.bg,.29),width=1)
        self.rr((32,31,37,106),2,fill=self.a)
        title,tag,subtitle,*_=META[self.key]
        self.txt(55,31,tag,17,self.a,'mono')
        self.txt(54,58,title,40,self.fg,'display')
        self.line([(35,120),(925,120)],mix(self.edge,self.bg,.36))
        self.line([(35,470),(925,470)],mix(self.edge,self.bg,.36))
        self.txt(39,490,subtitle,23,self.fg,'bold')
    def pulse(self,off=0):return .5+.5*math.cos(TAU*(self.t-off))
    def glowdot(self,x,y,c,r=5):
        if not self.light:
            # Soft layered halo; opaque flat primitives keep frame compression stable.
            for rad,f in [(r+9,.16),(r+5,.32),(r+2,.58)]:
                self.circ(x,y,rad,mix(self.panel,c,f))
        else:self.circ(x,y,r+3,mix(self.bg,c,.17))
        self.circ(x,y,r,c);self.circ(x-1,y-1,max(1,r/3),mix(c,(255,255,255),.85))
    def flow(self,pts,c=None,offset=0,active=True,dash=False,packets=1,reverse=False):
        c=c or self.a
        route=mix(self.bg,c,.48 if self.light else .36)
        if dash:
            for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
                L=math.hypot(x2-x1,y2-y1)
                for s in range(0,int(L),12):
                    k=min(1,(s+6)/max(L,1));j=s/max(L,1)
                    self.line([(lerp(x1,x2,j),lerp(y1,y2,j)),(lerp(x1,x2,k),lerp(y1,y2,k))],route,2)
        else:self.line(pts,route,3)
        x1,y1=pts[1] if reverse else pts[-2]; x2,y2=pts[0] if reverse else pts[-1]; ang=math.atan2(y2-y1,x2-x1)
        self.poly([(x2,y2),(x2-11*math.cos(ang-.4),y2-11*math.sin(ang-.4)),(x2-11*math.cos(ang+.4),y2-11*math.sin(ang+.4))],route)
        if active:
            lengths=[math.dist(p,q) for p,q in zip(pts,pts[1:])]; total=sum(lengths)
            for j in range(packets):
                f=(self.t*1.0-offset+j/packets)%1
                if reverse:f=1-f
                dist=f*total
                for (x1,y1),(x2,y2),L in zip(pts,pts[1:],lengths):
                    if dist<=L or L==lengths[-1] and dist<=L+.01:
                        k=dist/max(L,1);self.glowdot(lerp(x1,x2,k),lerp(y1,y2,k),c,4);break
                    dist-=L
    def pill(self,x,y,s,c=None,sz=16):
        c=c or self.a; f=ft(sz,'bold'); w=int(f.getlength(s))+20
        self.rr((x,y,x+w,y+30),8,fill=mix(self.panel,c,.13),outline=mix(self.panel,c,.5))
        self.txt(x+w/2,y+15,s,sz,c,'bold','mm')
        return w
    def block(self,x,y,w,h,label,sub=None,c=None,active=0,icon=None):
        c=c or self.a
        shade=mix(self.panel,c,.10+.12*active)
        self.rr((x+4,y+7,x+w+4,y+h+7),13,fill=mix(self.bg,(2,9,20) if not self.light else self.edge,.40))
        self.rr((x,y,x+w,y+h),13,fill=shade,outline=mix(self.edge,c,.3+.5*active),width=2)
        self.rr((x+1,y+1,x+w-1,y+6),3,fill=mix(shade,c,.28))
        if icon: icon(x+w/2,y+31,c)
        if icon:
            self.txt(x+w/2,y+h-28,label,19,self.fg,'bold','mm')
        elif sub:
            self.txt(x+w/2,y+h/2-9,label,20,self.fg,'bold','mm')
            self.txt(x+w/2,y+h/2+15,sub,15,self.muted,'regular','mm')
        else:self.txt(x+w/2,y+h/2,label,20,self.fg,'bold','mm')
    def iso(self,x,y,w,d,h,c=None,tiles=0,level=0.):
        # Isometric raised chip / tile. (x,y) denotes the upper rear corner.
        c=c or self.a
        p=[(x,y),(x+w,y+d*.48),(x+w-d*.80,y+d),(x-d*.80,y+d*.52)]
        q=[(xx,yy+h) for xx,yy in p]
        # contact shadow, then faces and rim lighting
        self.poly([(xx+5,yy+h+7) for xx,yy in p],mix(self.bg,self.edge,.28))
        self.poly([p[1],p[2],q[2],q[1]],mix(self.panel,c,.35),self.edge)
        self.poly([p[2],p[3],q[3],q[2]],mix(self.panel,c,.19),self.edge)
        self.poly(p,mix(self.panel,c,.25+.25*level),mix(c,self.edge,.27))
        self.line([p[0],p[1],p[2]],mix(c,self.fg,.28),2)
        if tiles:
            for i in range(1,tiles):
                s=i/tiles
                self.line([(lerp(p[0][0],p[1][0],s),lerp(p[0][1],p[1][1],s)),(lerp(p[3][0],p[2][0],s),lerp(p[3][1],p[2][1],s))],mix(self.panel,c,.4),1)
                self.line([(lerp(p[0][0],p[3][0],s),lerp(p[0][1],p[3][1],s)),(lerp(p[1][0],p[2][0],s),lerp(p[1][1],p[2][1],s))],mix(self.panel,c,.4),1)
        return p
    def db(self,x,y,c):
        w,h=58,40
        self.d.rectangle((x-w/2,y-13,x+w/2,y+16),fill=mix(self.panel,c,.23),outline=c,width=2)
        for dy in [16,5,-7]:
            self.d.arc((x-w/2,y+dy-9,x+w/2,y+dy+9),0,180,fill=c,width=2)
        self.d.ellipse((x-w/2,y-22,x+w/2,y-4),fill=mix(self.panel,c,.35),outline=c,width=2)
    def document(self,x,y,c):
        self.rr((x-21,y-25,x+21,y+23),4,fill=mix(self.panel,c,.23),outline=c,width=2)
        for i in range(4): self.line([(x-12,y-13+8*i),(x+11-(i%2)*5,y-13+8*i)],c,2)
    def chip(self,x,y,c):
        self.rr((x-21,y-21,x+21,y+21),5,fill=mix(self.panel,c,.20),outline=c,width=2)
        self.rr((x-11,y-11,x+11,y+11),3,fill=mix(self.panel,c,.65))
        for i in [-14,-5,5,14]:
            self.line([(x+i,y-28),(x+i,y-21)],c,2);self.line([(x+i,y+21),(x+i,y+28)],c,2)
            self.line([(x-28,y+i),(x-21,y+i)],c,2);self.line([(x+21,y+i),(x+28,y+i)],c,2)
    def check(self,x,y,c):self.line([(x-13,y),(x-3,y+10),(x+16,y-13)],c,5)
    def graph(self,x,y,c):
        nodes=[(-21,12),(0,-19),(20,10),(0,17)]
        for i,j in [(0,1),(1,2),(0,3),(3,2),(1,3)]:
            self.line([(x+nodes[i][0],y+nodes[i][1]),(x+nodes[j][0],y+nodes[j][1])],c,2)
        for xx,yy in nodes:self.circ(x+xx,y+yy,5,mix(self.panel,c,.58),c)
    def matrix(self,x,y,cols,rows,size,c,mode='wave',shift=0):
        step=size+3
        self.rr((x-8,y-8,x+cols*step+4,y+rows*step+4),9,fill=self.panel,outline=self.edge)
        for j in range(rows):
            for i in range(cols):
                if mode=='pilot':v=1 if (i%3==0 and j%2==0) else .10+.2*self.pulse((i+j)*.07)
                elif mode=='heat':v=.12+.82*math.exp(-((j-(rows-1)*(.48+.27*math.sin(i*.55+shift)))**2)/3)*(0.6+.4*self.pulse(i*.035))
                elif mode=='naive':v=.88 if (i+j*cols)==int(self.t*rows*cols)% (rows*cols) else .15
                elif mode=='tiled':v=.9 if ((i//2+j//2*math.ceil(cols/2))==int(self.t*math.ceil(cols/2)*math.ceil(rows/2))) else .18
                elif mode=='cublas':v=.36+.60*self.pulse((i+j)*.08)
                else:v=.18+.74*self.pulse((i+j)*.10+shift)
                self.rr((x+i*step,y+j*step,x+i*step+size,y+j*step+size),2,fill=mix(self.panel2,c,v))
    def spark(self,box,vals,color=None,p=1,baseline=True):
        x,y,w,h=box;c=color or self.a
        if baseline:
            for u in (0,.5,1): self.line([(x,y+h*u),(x+w,y+h*u)],mix(self.edge,self.bg,.38),1)
        pts=[(x+w*i/(len(vals)-1),y+h*(1-v)) for i,v in enumerate(vals)]
        if p<1:
            n=max(2,int(len(pts)*p));pts=pts[:n]
        self.line(pts,c,3)
        self.glowdot(*pts[-1],c,3)

def boussole(c):
    # Question panel; dashboard path is deliberately not the independent adapter service.
    c.flow([(169,282),(204,282)],offset=0)
    c.flow([(337,255),(361,255),(361,209),(393,209)],offset=.10)
    c.flow([(337,309),(361,309),(361,359),(393,359)],c.b,offset=.34)
    c.flow([(557,209),(579,209),(579,273),(616,273)],offset=.43)
    c.flow([(557,359),(579,359),(579,315),(616,315)],c.b,offset=.55)
    c.flow([(741,294),(773,294)],c.green,offset=.75)
    c.block(38,239,131,88,'Question',sub='BI dashboard',active=c.pulse(0))
    c.block(204,233,133,115,'Ollama',c=c.a,active=c.pulse(.14),icon=c.chip)
    c.block(393,157,164,105,'Read-only SQL',c=c.a,active=c.pulse(.35),icon=c.db)
    c.block(393,307,164,105,'Hybrid RAG',c=c.b,active=c.pulse(.49),icon=c.document)
    c.block(616,239,125,111,'Verify',c=c.green,active=c.pulse(.62),icon=c.check)
    x,y=773,219; c.rr((x,y,921,371),13,fill=c.panel,outline=c.green,width=2)
    c.txt(x+12,y+12,'ANSWER',17,c.green,'mono')
    for i in range(3):
        c.line([(x+12,y+47+16*i),(x+125-i*13,y+47+16*i)],mix(c.muted,c.green,.3),3)
    c.line([(x+11,y+96),(x+135,y+96)],c.edge)
    c.pill(x+11,y+106,'Rows + cites',c.green,15)
    c.txt(40,425,'Separate 1.5B adapter serving:',17,c.muted,'bold')
    c.pill(322,416,'SQL / GGUF',c.a);c.pill(457,416,'Agent / BF16',c.b)
    c.pill(632,416,'OTel traces',c.green)

def vidimus(c):
    # four leaves and two parent nodes form a visible hash tree
    leaves=[(87,365),(202,365),(317,365),(432,365)]; parents=[(144,258),(375,258)]; root=(260,170)
    for i,(x,y) in enumerate(leaves):
        px,py=parents[i//2];c.flow([(x,y-19),(x,310),(px,310),(px,py+23)],offset=.10+i*.045)
    for i,(px,py) in enumerate(parents): c.flow([(px,py-23),(px,211),(260,211),(260,191)],offset=.36+i*.10)
    for i,(x,y) in enumerate(leaves):
        c.block(x-46,y-22,92,51,'Trace '+str(i+1),c=c.b,active=c.pulse(i*.10))
        c.txt(x,405,'hash',16,c.muted,'mono','mt')
    for i,(x,y) in enumerate(parents):c.block(x-49,y-23,98,46,'Hash '+str(i+1),active=c.pulse(.40+i*.08))
    c.block(199,146,122,48,'Merkle root',active=c.pulse(.55))
    c.flow([(321,170),(546,170),(546,222)],offset=.56)
    c.block(477,222,147,104,'Ed25519',c=c.a,active=c.pulse(.66),icon=c.document)
    c.txt(551,343,'Signed report',17,c.muted,'regular','mt')
    c.flow([(624,274),(691,274)],c=c.b,offset=.76,dash=True)
    c.block(691,206,229,135,'Offline verifier',c=c.green,active=c.pulse(.87),icon=c.check)
    c.pill(716,359,'Pinned key',c.green)
    c.txt(731,398,'Integrity ≠ identity',18,c.muted,'bold')
    c.txt(42,439,'Tamper-evident traces  /  bootstrap CI  /  judge agreement',18,c.muted)

def spec(c):
    c.flow([(187,275),(237,275)],offset=0)
    c.flow([(367,275),(402,275)],offset=.20)
    c.flow([(569,249),(619,249),(619,214),(670,214)],c.green,offset=.49)
    c.flow([(569,302),(619,302),(619,371),(670,371)],c.gold,offset=.68)
    for i in range(3):
        c.rr((54+i*7,178-i*7,182+i*7,350-i*7),7,fill=c.panel,outline=c.edge)
    c.txt(118,198,'3GPP / O-RAN',16,c.a,'bold','mt')
    for i in range(5):c.line([(72,232+i*18),(164-(i%3)*14,232+i*18)],c.muted,2)
    c.txt(118,326,'+ device docs',16,c.fg,'bold','mt')
    c.block(237,223,130,104,'Neo4j',c=c.a,active=c.pulse(.2),icon=c.graph)
    c.txt(302,349,'Clause walk',17,c.muted,'bold','mt')
    c.flow([(302,223),(302,166),(405,166)],c.b,offset=.15,dash=True)
    c.pill(405,150,'Qdrant fallback',c.b)
    c.rr((402,206,569,340),12,fill=c.panel,outline=c.a,width=2)
    c.txt(485,222,'GUARDS',19,c.a,'bold','mt')
    for i,(label,cc) in enumerate([('Exact excerpt',c.green),('Normative gap',c.a),('Cross-model',c.b)]):
        y=255+i*27;c.circ(419,y+7,4,cc);c.txt(430,y,label,16,c.fg,'bold')
    c.block(670,163,248,100,'Commit verdict',c=c.green,active=c.pulse(.62),icon=c.check)
    c.block(670,322,248,98,'Human review',sub='Insufficient evidence',c=c.gold,active=c.pulse(.88))
    c.txt(39,438,'Bounded LangGraph workflow  ·  signed records via Vidimus',18,c.muted)

def airan(c):
    # Actual pilot-estimation path: sparse pilots, estimator and dense reconstructed map.
    c.txt(145,153,'OFDM PILOTS',18,c.a,'mono','mt')
    c.matrix(52,187,10,7,15,c.a,'pilot')
    c.txt(145,331,'Received grid',17,c.muted,'bold','mt')
    c.flow([(236,256),(287,256)],offset=.10)
    c.block(287,176,152,88,'LS',sub='Y / X',active=c.pulse(.2))
    c.flow([(363,264),(363,289)],c.b,offset=.35)
    c.iso(337,299,98,73,16,c.b,tiles=5,level=c.pulse(.4))
    c.txt(363,394,'GPU MMSE',20,c.fg,'bold','mt')
    c.txt(363,420,'cuSolver / cuBLAS',16,c.muted,'regular','mt')
    c.flow([(439,341),(479,341),(479,249),(515,249)],offset=.56)
    c.txt(614,153,'CHANNEL ESTIMATE',18,c.a,'mono','mt')
    c.matrix(525,187,10,7,15,c.green,'heat',.5)
    c.txt(614,331,'Reconstructed H',17,c.muted,'bold','mt')
    c.flow([(710,253),(754,253)],c.green,offset=.78)
    c.rr((754,170,917,370),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(835,187,'REFERENCE',18,c.a,'mono','mt')
    c.spark((771,229,127,74),[.23+.53*math.sin(.17*i+.6)**2 for i in range(24)],c.green)
    c.spark((771,229,127,74),[.24+.51*math.sin(.17*i+.6)**2 for i in range(24)],c.a)
    c.txt(835,322,'Numerical check',17,c.fg,'bold','mt')
    c.txt(835,345,'CPU vs CUDA',16,c.muted,'regular','mt')
    c.txt(39,438,'Schematic grid  ·  CPU reference / CUDA estimator / link simulation',17,c.muted)

def cuda(c):
    # One operation, three real implementation variants: intentional visual differentiation.
    c.txt(480,140,'H_mmse  =  W × H_ls',26,c.fg,'mono','mt')
    xs=[66,361,656]; modes=['naive','tiled','cublas'];labels=['Naive','Shared-memory tiled','cuBLAS CGEMM']
    subs=['One thread / output','2D block reuse','Library scheduling']; speeds=['Scalar','Tile','Library']
    for i,x in enumerate(xs):
        c.rr((x-20,179,x+247,421),14,fill=c.panel,outline=mix(c.edge,c.a,.28 if i<2 else .8),width=2)
        c.txt(x+113,194,labels[i],21,c.fg,'bold','mt')
        c.matrix(x+21,234,10,5,15,c.a if i<2 else c.green,modes[i])
        c.txt(x+113,335,subs[i],16,c.muted,'regular','mt')
        c.txt(x+113,366,speeds[i],30,c.a if i<2 else c.green,'display','mt')
        c.txt(x+113,401,'schematic compute',13,c.muted,'mono','mt')
    c.txt(39,442,'RTX 4090 case study · complex64 · shared-memory & cache locality',17,c.muted)

def tower(c,x,y,col):
    c.iso(x-30,y+81,70,35,10,col)
    c.line([(x,y),(x,y+100)],col,5)
    c.line([(x-25,y+100),(x,y+12),(x+25,y+100)],col,3)
    for z in [42,67,90]:c.line([(x-10-z*.13,y+z),(x+10+z*.13,y+z)],col,2)
    for r in [26,42,58]:
        c.d.arc((x-r,y-r,x+r,y+r),-64,64,fill=mix(c.bg,col,.72),width=2)
    c.rr((x-8,y-13,x+8,y+13),3,fill=col)

def sionna(c):
    c.txt(145,145,'BASE STATION',17,c.a,'mono','mt');tower(c,145,215,c.a)
    c.rr((399,221,457,318),10,fill=c.panel,outline=c.a,width=2)
    c.rr((407,233,449,303),5,fill=mix(c.panel,c.a,.18))
    c.circ(428,310,2,c.a);c.txt(428,331,'UE',17,c.fg,'bold','mt')
    good=c.pulse(.18)>.36
    sig=c.a if good else c.gold
    for j in range(4):
        x=213+49*j
        h=18+10*c.pulse(j*.14)
        c.d.arc((x-h,260-h,x+h,260+h),-75,75,fill=mix(c.bg,sig,.75),width=3)
    c.flow([(196,208),(428,208),(428,222)],sig,offset=.0)
    c.flow([(399,296),(305,296),(305,362),(145,362),(145,320)],c.green if good else c.red,offset=.35)
    c.pill(218,375,'ACK' if good else 'NACK',c.green if good else c.red)
    c.txt(218,160,'Varying SNR',18,c.muted,'bold')
    c.spark((220,188,151,33),[.5+.38*math.sin(i*.5+TAU*c.t) for i in range(18)],sig,baseline=False)
    c.flow([(457,270),(510,270)],offset=.52)
    c.rr((510,151,914,421),13,fill=c.panel,outline=c.edge,width=2)
    c.txt(530,167,'MCS POLICY LOOP',18,c.a,'mono')
    labels=['PPO','OLLA','Random']
    for i,label in enumerate(labels):
        c.txt(530,211+i*50,label,19,c.fg,'bold')
        for j in range(28):
            v=int((12+8*math.sin(TAU*c.t+i*.9))) if i!=2 else int((8+5*math.sin(2*TAU*c.t)))
            c.rr((630+j*9,208+i*50,636+j*9,231+i*50),2,fill=(c.a if i==0 else c.b if i==1 else c.muted) if j==v else c.panel2)
    c.txt(530,378,'28-index MCS action space',17,c.muted,'regular')
    c.txt(39,442,'NumPy BLER simulator · Sionna backend integration path',17,c.muted)

def federated(c):
    clients=[(48,165),(48,316),(742,165),(742,316)]
    hub=(480,284); recv=c.t<.52
    for i,(x,y) in enumerate(clients):
        sx=x+166 if i<2 else x;sy=y+54; hx=405 if i<2 else 555
        c.flow([(sx,sy),(hx,sy),(hx,284)],c.a if recv else c.b,offset=i*.11,active=True,reverse=not recv)
    for i,(x,y) in enumerate(clients):
        c.rr((x,y,x+166,y+105),11,fill=c.panel,outline=c.edge,width=2)
        c.matrix(x+12,y+14,6,4,10,c.a if i%2==0 else c.b,'heat',i*.75)
        c.chip(x+130,y+46,c.b)
        c.txt(x+11,y+82,'Client '+str(i+1),16,c.fg,'bold')
    c.iso(440,230,100,80,24,c.b,tiles=4,level=c.pulse(.35))
    c.txt(480,193,'FedAvg',27,c.fg,'display','mt')
    c.txt(480,344,'Global weights',19,c.fg,'bold','mt')
    c.pill(398,373,'Aggregate' if recv else 'Broadcast',c.a if recv else c.b)
    c.txt(480,434,'Raw CSI stays local; model updates travel.',18,c.muted,'regular','mt')

def camoe(c):
    quality=.5+.5*math.sin(TAU*c.t);good=quality>.46
    c.block(42,231,126,92,'Query',sub='Edge device',active=c.pulse(.0))
    c.flow([(168,276),(220,276)],offset=.08)
    c.block(220,222,149,109,'Router',c=c.a,active=c.pulse(.25),icon=c.chip)
    c.rr((208,146,382,195),10,fill=c.panel,outline=c.edge)
    c.txt(218,154,'LINK QUALITY',14,c.muted,'mono')
    for j in range(10):
        c.rr((219+15*j,176,229+15*j,185),2,fill=c.green if j<int(quality*10)+1 else c.panel2)
    c.flow([(369,252),(404,252),(404,202),(446,202)],c.green,offset=.3,active=not good)
    c.flow([(369,297),(404,297),(404,361),(614,361)],c.a,offset=.44,active=good)
    c.block(446,157,177,91,'Local fallback',sub='On-device expert',c=c.green,active=1 if not good else 0)
    c.txt(503,316,'Wireless hop',16,c.muted,'mono','mt')
    for i in range(3):
        r=16+i*10;c.d.arc((526-r,358-r,526+r,358+r),-70,70,fill=mix(c.bg,c.a,.76 if good else .22),width=2)
    c.rr((614,273,917,427),13,fill=c.panel,outline=c.a if good else c.edge,width=2)
    c.txt(766,289,'REMOTE SPECIALISTS',17,c.a,'mono','mt')
    for i in range(3):
        x=637+i*92
        c.iso(x+20,326,52,38,12,c.b,tiles=3,level=(1. if good and i==int(c.t*3)%3 else 0.))
        c.txt(x+34,393,'E'+str(i+1),16,c.fg,'bold','mt')
    c.txt(39,440,'Synthetic MoE experiment · channel-aware vs blind and decoy controls',17,c.muted)

def frix(c):
    c.rr((40,152,325,418),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(57,166,'LIMIT ORDER BOOK',18,c.a,'mono')
    c.txt(57,199,'ASK SIDE',15,c.red,'mono')
    for i in range(5):
        w=30+20*i+8*c.pulse(i*.09)
        y=220+i*12;c.rr((183,y,183+w,y+9),3,fill=mix(c.panel,c.red,.47))
    c.line([(55,285),(309,285)],c.edge,2); c.txt(55,276,'SPREAD',14,c.muted,'mono')
    c.txt(57,307,'BID SIDE',15,c.green,'mono')
    for i in range(5):
        w=27+20*i+9*c.pulse(.3+i*.09);y=328+i*12
        c.rr((183-w,y,183,y+9),3,fill=mix(c.panel,c.green,.53))
    c.flow([(325,282),(365,282)],offset=.15)
    c.rr((365,152,650,418),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(382,166,'CHILD ORDERS',18,c.a,'mono')
    c.txt(382,200,'Classical / RL / LLM',17,c.muted,'bold')
    for i in range(3):
        yy=244+i*48;c.line([(382,yy),(632,yy)],c.edge,2)
        for j in range(7):
            x=386+36*j;h=(13+8*((j+i)%3));active=j<=int(c.t*7)
            c.rr((x,yy-h,x+13,yy+4),3,fill=mix(c.panel2,c.a if i==0 else c.b,.8 if active else .2))
    c.txt(382,390,'Queue · latency · fills',16,c.muted)
    c.flow([(650,282),(690,282)],offset=.62)
    c.rr((690,152,919,418),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(704,166,'COST COMPONENTS',17,c.a,'mono')
    ys=[218,277,336]; labs=['Price impact','Fees','Adverse selection']; cs=[c.a,c.b,c.red]
    for i,(y,lab,col) in enumerate(zip(ys,labs,cs)):
        c.txt(704,y,lab,18,c.fg,'bold')
        c.rr((704,y+28,894,y+41),5,fill=mix(c.panel,col,.13),outline=mix(c.panel,col,.5))
        c.rr((704,y+28,704+(55+25*i)*(0.74+.22*c.pulse(i*.13)),y+41),5,fill=col)
    c.txt(39,441,'Conceptual execution replay · no comparative performance implied',17,c.muted)

def regime(c):
    c.rr((40,157,293,423),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(57,172,'6 MARKET FEATURES',17,c.a,'mono')
    labels=['Trend','Mid momentum','Long momentum','Realised vol','Vol acceleration','Drawdown']
    for i,label in enumerate(labels):
        y=212+i*33;c.txt(54,y,label,15,c.fg,'bold'); c.spark((186,y+1,92,16),[.48+.35*math.sin(j*.7+TAU*c.t+i*.7) for j in range(11)],c.a,baseline=False)
    c.flow([(293,287),(327,287)],offset=.15)
    c.rr((327,157,568,423),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(346,172,'REGIME CLASSIFIER',17,c.a,'mono')
    states=['BULL','NEUTRAL','BEAR','CRISIS'];cs=[c.green,c.b,c.gold,c.red]
    stage=int(c.t*4)%4
    for i,(s,col) in enumerate(zip(states,cs)):
        y=212+i*49
        c.rr((344,y,550,y+37),7,fill=mix(c.panel,col,.27 if i==stage else .05),outline=col if i==stage else c.edge,width=2 if i==stage else 1)
        c.circ(360,y+18,5,col if i==stage else c.edge)
        c.txt(374,y+18,s,18,col if i==stage else c.muted,'bold','lm')
    c.flow([(568,289),(604,289)],cs[stage],offset=.62)
    c.rr((604,157,919,423),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(622,172,'ALLOCATION + MONITOR',17,c.a,'mono')
    for i,label in enumerate(['Inverse-vol weights','Volatility target','Exposure cap']):
        y=212+i*43;c.circ(631,y+8,5,c.green);c.txt(646,y,label,18,c.fg,'bold')
    c.rr((621,347,901,400),9,fill=mix(c.panel,c.red if stage==3 else c.green,.20),outline=c.red if stage==3 else c.green,width=2)
    c.txt(761,373,'HALT / REVIEW' if stage==3 else 'Risk checks active',21,c.red if stage==3 else c.green,'bold','mm')
    c.txt(39,443,'Illustration of regime transitions, not a trading signal or backtest',17,c.muted)

def capital(c):
    c.rr((40,158,304,423),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(55,173,'CROSS-ASSET UNIVERSE',17,c.a,'mono')
    syms=['SPY','QQQ','IWM','EFA','DBC','BTC','GLD','TIP','BIL']
    for i,sym in enumerate(syms):
        x=55+(i%3)*81;y=216+(i//3)*58
        select=(i+int(c.t*3))%3==0 and i<6
        c.rr((x,y,x+72,y+44),7,fill=mix(c.panel,c.a,.22 if select else .04),outline=c.a if select else c.edge,width=2 if select else 1)
        c.txt(x+36,y+11,sym,15,c.fg,'bold','mt')
        c.line([(x+10,y+31),(x+60,y+31)],c.edge,2)
        c.line([(x+10,y+31),(x+10+49*(.30+.5*c.pulse(i*.09)),y+31)],c.a,3)
    c.flow([(304,280),(341,280)],offset=.12)
    c.block(341,190,191,88,'Momentum',sub='Rank + time series',active=c.pulse(.2))
    c.flow([(437,278),(437,310)],offset=.41)
    c.block(341,310,191,88,'Top 3 + filter',sub='Correlation check',active=c.pulse(.42))
    c.flow([(532,353),(565,353),(565,281),(601,281)],offset=.58)
    c.rr((601,158,920,423),12,fill=c.panel,outline=c.edge,width=2)
    c.txt(618,173,'RISK-BOUNDED WEIGHTS',17,c.a,'mono')
    # Illustrative allocation segments are not labelled percentages.
    cols=[c.a,c.b,c.green,c.muted]
    for i,col in enumerate(cols):
        y=219+i*31;c.rr((621,y,642,y+20),4,fill=col)
        c.txt(655,y+10,['Inv. volatility','Per-asset caps','Vol target','Hard cap'][i],16,c.fg,'bold','lm')
    x=621
    widths=[.29+.08*math.sin(TAU*c.t),.25,.18,.28-.08*math.sin(TAU*c.t)]
    for v,col in zip(widths,cols):
        w=int(277*v);c.rr((x,353,x+w-2,378),4,fill=col);x+=w
    c.txt(621,395,'Paper-trading workflow',17,c.muted,'regular')
    c.txt(39,441,'Scheduled rebalance · crisis and drawdown monitoring',18,c.muted)

SCENES=dict(zip(META,[boussole,vidimus,spec,airan,cuda,sionna,federated,camoe,frix,regime,capital]))
def frame(key,light,t):
    c=Canvas(key,light,t);SCENES[key](c);return c.im
def render_one(task):
    key,light,out=task;out=Path(out)
    suffix='-light' if light else ''
    anim=out/(key+'-anim'+suffix+'.webp')
    still=out/(key+suffix+'.webp')
    frames=[frame(key,light,i/N) for i in range(N)]
    frames[17].save(still,'WEBP',quality=87,method=5)
    frames[0].save(anim,'WEBP',save_all=True,append_images=frames[1:],duration=round(1000/FPS),loop=0,quality=76,method=4,minimize_size=True)
    with Image.open(anim) as im:
        assert im.size==(W,H) and im.is_animated and im.n_frames>=24,(anim,im.n_frames)
        hashes=set()
        for i in range(im.n_frames): im.seek(i); hashes.add(hashlib.sha256(im.convert('RGB').tobytes()).hexdigest())
        assert len(hashes)>=24,(anim,len(hashes))
        n=im.n_frames
    return {'key':key,'theme':'light' if light else 'dark','animated':anim.name,'still':still.name,'frames':n,'bytes':anim.stat().st_size,'distinct':len(hashes)}
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'assets/profile/projects'));p.add_argument('--workers',type=int,default=3);p.add_argument('--only',choices=list(META));a=p.parse_args();out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    tasks=[(k,l,str(out)) for k in META if not a.only or k==a.only for l in [False,True]]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        rs=list(pool.map(render_one,tasks))
    (out/'motion-manifest.json').write_text(json.dumps(rs,indent=2))
    for r in rs:print(r['animated'],r['frames'],r['bytes']//1024,'KiB',flush=True)
if __name__=='__main__':main()
