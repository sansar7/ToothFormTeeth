"""Overview sheet of the sixteen tooth types, cut from their plates: buccal view, occlusal view and
faciolingual section of each, in arch order.

    python3 -B generator/overview.py <folder with <key>/<key>_plate.png: a build folder or designs/> <out.png> [scale]
"""
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
BG=(27,29,34)
def runs(mask, gap=18, minlen=30):
    out=[]; start=None; last=None
    for i,v in enumerate(mask):
        if v:
            if start is None: start=i
            last=i
        elif start is not None and i-last>gap:
            if last-start>minlen: out.append((start,last+1))
            start=None
    if start is not None and last-start>minlen: out.append((start,last+1))
    return out
def pieces(path):
    im=Image.open(path).convert('RGB'); a=np.asarray(im).astype(int)
    nb=(np.abs(a-np.array(BG)).sum(axis=2)>30)
    bands=runs(nb.any(axis=1), gap=6, minlen=40)
    def cols(b):
        sub=nb[b[0]:b[1]]
        return [im.crop((c0,b[0],c1,b[1])) for c0,c1 in runs(sub.any(axis=0), gap=22, minlen=30)]
    return cols(bands[0]), cols(bands[-1])
src=sys.argv[1]; out=sys.argv[2]; scale=float(sys.argv[3]) if len(sys.argv)>3 else 0.5
upper=[('max_m3','#1 / #16 third molar'),('max_m2','#2 / #15 second molar'),('max_m1','#3 / #14 first molar'),('max_pm2','#4 / #13 second premolar'),('max_pm1','#5 / #12 first premolar'),('max_canine','#6 / #11 canine'),('max_lateral','#7 / #10 lateral incisor'),('max_central','#8 / #9 central incisor')]
lower=[('man_m3','#32 / #17 third molar'),('man_m2','#31 / #18 second molar'),('man_m1','#30 / #19 first molar'),('man_pm2','#29 / #20 second premolar'),('man_pm1','#28 / #21 first premolar'),('man_canine','#27 / #22 canine'),('man_lateral','#26 / #23 lateral incisor'),('man_central','#25 / #24 central incisor')]
try: font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 30); big=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 40)
except Exception: font=big=ImageFont.load_default()
def strip(im):
    a=np.asarray(im).astype(int); nb=(np.abs(a-np.array(BG)).sum(axis=2)>30)
    r=np.nonzero(nb.any(axis=1))[0]; c=np.nonzero(nb.any(axis=0))[0]
    return im.crop((c[0],r[0],c[-1]+1,r[-1]+1))
def cut_label(im):   # paint out the text label at the top-left of a view (cool grey text; the tooth is warm grey)
    a=np.asarray(im).copy(); top=a[:40].astype(int)
    text=(top[...,2]>=top[...,0]+4)&(top.sum(axis=2)>300)
    top[text]=BG; a[:40]=top.astype(a.dtype)
    return Image.fromarray(a)
rows=[]
for title,group in (('Maxillary teeth (right side shown; roots up)',upper),('Mandibular teeth (right side shown; crowns up)',lower)):
    cells=[]
    for key,name in group:
        v,s=pieces('%s/%s/%s_plate.png'%(src,key,key))
        fac=strip(cut_label(v[0])); occ=strip(cut_label(v[4])); sec=strip(cut_label(s[0]))
        cells.append((name,fac,occ,sec))
    cw=max(max(c[1].width,c[2].width,c[3].width) for c in cells)+60
    h1=max(c[1].height for c in cells); h2=max(c[2].height for c in cells); h3=max(c[3].height for c in cells)
    W=cw*len(cells); H=70+50+h1+30+h2+30+h3+30
    row=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(row); d.text((20,14),title,fill=(225,228,235),font=big)
    for i,(name,fac,occ,sec) in enumerate(cells):
        x=i*cw; d.text((x+12,78),name,fill=(190,196,208),font=font)
        y=120; row.paste(fac,(x+(cw-fac.width)//2,y+(h1-fac.height)//2)); y+=h1+30
        row.paste(occ,(x+(cw-occ.width)//2,y+(h2-occ.height)//2)); y+=h2+30
        row.paste(sec,(x+(cw-sec.width)//2,y+(h3-sec.height)//2))
    rows.append(row)
W=max(r.width for r in rows); H=sum(r.height for r in rows)+20
canvas=Image.new('RGB',(W,H),BG); y=0
for r in rows: canvas.paste(r,(0,y)); y+=r.height+20
canvas=canvas.resize((int(W*scale),int(H*scale)), Image.LANCZOS); canvas.save(out); print(canvas.size)
