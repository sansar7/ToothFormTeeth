"""Overview sheet of the sixteen tooth types, cut from their plates: buccal view, occlusal view and
faciolingual section of each, in arch order.

    python3 -B generator/overview.py PLATES_DIR OUT.png [SCALE] [--font FILE]

PLATES_DIR holds <key>/<key>_plate.png for every type: a build folder or designs/. make_library.py draws the
published overview_16_types.png this way from the build it assembles.
"""
import os, sys, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import teeth as TEETH
import common as C

NAME = 'overview_16_types.png'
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
def caption(key):
    """'#1 / #16 third molar': the Universal numbers of the right and left tooth and the type without its arch."""
    i=TEETH.info(key)
    return '#%d / #%d %s'%(i['universal'],i['universal_left'],i['type_name'].split(' ',1)[1])
# the right side of each arch from the back to the midline, as the sheet shows it
UPPER=[k for k in reversed(TEETH.ORDER) if TEETH.info(k)['arch']=='upper']
LOWER=[k for k in reversed(TEETH.ORDER) if TEETH.info(k)['arch']=='lower']
def strip(im):
    a=np.asarray(im).astype(int); nb=(np.abs(a-np.array(BG)).sum(axis=2)>30)
    r=np.nonzero(nb.any(axis=1))[0]; c=np.nonzero(nb.any(axis=0))[0]
    return im.crop((c[0],r[0],c[-1]+1,r[-1]+1))
def cut_label(im):   # paint out the text label at the top-left of a view (cool grey text; the tooth is warm grey)
    a=np.asarray(im).copy(); top=a[:40].astype(int)
    text=(top[...,2]>=top[...,0]+4)&(top.sum(axis=2)>300)
    top[text]=BG; a[:40]=top.astype(a.dtype)
    return Image.fromarray(a)
def make(src, out, scale=0.5, font_path=None):
    """Draws the sheet from the plates in src and saves it to out; returns its size in pixels."""
    missing=[k for k in TEETH.ORDER if not os.path.exists(os.path.join(src,k,'%s_plate.png'%k))]
    if missing:
        raise SystemExit('%s: plate(s) missing for %s'%(src,', '.join(missing)))
    path=C.find_font(font_path)
    font=ImageFont.truetype(path, 30); big=ImageFont.truetype(path, 40)
    rows=[]
    for title,group in (('Maxillary teeth (right side shown; roots up)',UPPER),('Mandibular teeth (right side shown; crowns up)',LOWER)):
        cells=[]
        for key in group:
            v,s=pieces('%s/%s/%s_plate.png'%(src,key,key))
            fac=strip(cut_label(v[0])); occ=strip(cut_label(v[4])); sec=strip(cut_label(s[0]))
            cells.append((caption(key),fac,occ,sec))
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
    canvas=canvas.resize((int(W*scale),int(H*scale)), Image.LANCZOS); canvas.save(out)
    return canvas.size
def main():
    ap=argparse.ArgumentParser(description='Draws one sheet of all sixteen tooth types (buccal view, occlusal view and '
                               'faciolingual section of each, in arch order) from their plates. make_library.py draws the '
                               'published %s this way; use this to look at a build or at designs/.'%NAME)
    ap.add_argument('src',help='folder with <key>/<key>_plate.png for every type (a build folder or designs/)')
    ap.add_argument('out',help='PNG file to write')
    ap.add_argument('scale',nargs='?',type=float,default=0.5,help='scale of the sheet (default 0.5, as published)')
    ap.add_argument('--font',help='TrueType font for the captions (default: Helvetica on macOS; required elsewhere)')
    a=ap.parse_args()
    print(make(a.src,a.out,a.scale,a.font))
if __name__=='__main__':
    main()
