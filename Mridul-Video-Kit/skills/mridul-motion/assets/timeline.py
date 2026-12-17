"""Replace this two-shot timing test before production. Absolute seconds."""
from illustrate import *
from settings import CFG
ED=CFG['style']=='editorial'
DEMO=True
DARK={1}
SHOTS=[] # (object ID, start, end) for capture.py
def draw(d):
    if ED and d.i==1:
        d.im[:]=INK
        for j in range(4):
            f=ease((d.q-j*.16)/.45)
            d.ring(540,948,42+(4-j)*77*f,[CREAM,TEAL,RED,GOLD][j],13)
    elif ED:
        d.im[:]=(237,233,220)
        for x in range(90,991,90):d.line([x,x],[240,1510],(208,202,191))
        for y in range(240,1511,90):d.line([90,990],[y,y],(208,202,191))
        for j in range(4):
            f=ease((d.q-j*.16)/.45)
            d.box(130+205*j,1130-540*f,180,540*f,[INK,TEAL,RED,GOLD][j])
    elif d.i==0:scn_head_portal(d)
    else:scn_flower_beauty(d)
# start, end, headline, absolute onset. Use | between headline lines.
BEATS=[(0,1.5,'THINK',.18),(1.5,3,'DEEPLY',1.82)]
def cues(bus):
    for start,end,word,at in BEATS:
        if ED:
            for j in range(4):bus.tap((start+j*.16+.45)*FPS,530+j*94,.04,'panel')
        else:bus.noise((start+.33)*FPS,.56,.036,'air',45)
