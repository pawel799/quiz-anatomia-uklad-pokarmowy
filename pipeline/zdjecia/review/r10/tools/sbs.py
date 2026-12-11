# sbs.py pid [R] -> notes_r10/sbs/<pid>.jpg : per marker: model crop (crosshair) | model context | labelled reference (work png, labels visible)
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
B='/workspace/anatomia-quiz/'; Z=B+'zdjecia_src/'
A=json.load(open(Z+'ann.json',encoding='utf-8'))
PAIR=json.load(open(B+'notes_r10/pairs.json',encoding='utf-8'))
pid=sys.argv[1]; R=int(sys.argv[2]) if len(sys.argv)>2 else 45
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
im=Image.open(B+f'app/zdjecia/{pid}.webp').convert('RGB')
refs=PAIR[pid]['refs']; manual=PAIR[pid].get('manual',{})
S=300
def crop(img,x,y,r):
    c=Image.new('RGB',(2*r,2*r),(40,40,40)); bx=(x-r,y-r,x+r,y+r)
    c.paste(img.crop((max(0,bx[0]),max(0,bx[1]),min(img.width,bx[2]),min(img.height,bx[3]))),(max(0,-bx[0]),max(0,-bx[1])))
    return c.resize((S,S),Image.LANCZOS)
def cross(c,col=(0,255,0)):
    d=ImageDraw.Draw(c); m=S/2
    for a,b in [((m-40,m),(m-7,m)),((m+7,m),(m+40,m)),((m,m-40),(m,m-7)),((m,m+7),(m,m+40))]:
        d.line([a,b],fill=(0,0,0),width=4); d.line([a,b],fill=col,width=2)
    d.ellipse([m-2,m-2,m+2,m+2],fill=(255,0,255))
def ring(c,r=14):
    d=ImageDraw.Draw(c); m=S/2; d.ellipse([m-r,m-r,m+r,m+r],outline=(0,0,0),width=5); d.ellipse([m-r,m-r,m+r,m+r],outline=(255,255,0),width=3)
cache={}
def refimg(r):
    if r not in cache:
        p=Z+f'work/{r}.png'; cache[r]=Image.open(p if os.path.exists(p) else B+f'app/zdjecia/{r}.webp').convert('RGB')
    return cache[r]
items=A[pid]['items']; H=S+44
sheet=Image.new('RGB',(3*S+20,len(items)*H),'white'); d=ImageDraw.Draw(sheet)
for i,it in enumerate(items):
    y0=i*H; a=crop(im,it['x'],it['y'],R); cross(a); b=crop(im,it['x'],it['y'],R*4); cross(b,(255,255,0))
    sheet.paste(a,(0,y0)); sheet.paste(b,(S+10,y0))
    ref=None
    mk=manual.get(it['name'])
    if mk: ref=mk
    else:
        for r in refs:
            for jt in A.get(r,{}).get('items',[]):
                if jt['name']==it['name']: ref=[r,jt['x'],jt['y']]; break
            if ref: break
    if ref and isinstance(ref,list):
        rr=refimg(ref[0]); c=crop(rr,ref[1],ref[2],ref[3] if len(ref)>3 else 110); ring(c); sheet.paste(c,(2*S+20,y0)); rt=f'wzór: {ref[0]} ({ref[1]},{ref[2]})'
    else:
        d.rectangle([2*S+20,y0,3*S+20,y0+S],fill=(245,235,235)); txt=ref if isinstance(ref,str) else 'BRAK ryciny z tym podpisem'
        import textwrap
        for k,l in enumerate(textwrap.wrap(txt,34)): d.text((2*S+28,y0+10+18*k),l,fill=(120,0,0),font=f2)
        rt='wzór: '+('opis' if ref else 'brak')
    d.text((4,y0+S+4),f"{i+1}. {it['name']} ({it['x']},{it['y']})",fill=(150,0,0),font=F)
    d.text((S+14,y0+S+24),'model – kontekst',fill=(90,90,90),font=f2); d.text((2*S+24,y0+S+24),rt[:44],fill=(0,90,0),font=f2)
os.makedirs(B+'notes_r10/sbs',exist_ok=True)
out=B+f'notes_r10/sbs/{pid}.jpg'; sheet.save(out,quality=85); print(out,sheet.size)
