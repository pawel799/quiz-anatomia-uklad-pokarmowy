# worksheet check: per marker crop from work png (labels+leader lines visible) with crosshair
import sys,json
from PIL import Image, ImageDraw, ImageFont
B='/workspace/anatomia-quiz/'; A=json.load(open(B+'zdjecia_src/ann.json'))
p=sys.argv[1]; R=int(sys.argv[2]) if len(sys.argv)>2 else 30
im=Image.open(B+f'zdjecia_src/work/{p}.png').convert('RGB')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
S=220; it=A[p]['items']; cols=5
sh=Image.new('RGB',(cols*S,((len(it)+cols-1)//cols)*(S+20)),'white'); d=ImageDraw.Draw(sh)
for i,t in enumerate(it):
    x,y=t['x'],t['y']; c=Image.new('RGB',(2*R,2*R),(40,40,40)); bx=(x-R,y-R,x+R,y+R)
    c.paste(im.crop((max(0,bx[0]),max(0,bx[1]),min(im.width,bx[2]),min(im.height,bx[3]))),(max(0,-bx[0]),max(0,-bx[1])))
    c=c.resize((S,S),Image.LANCZOS); e=ImageDraw.Draw(c); m=S/2
    for a,b in [((m-30,m),(m-6,m)),((m+6,m),(m+30,m)),((m,m-30),(m,m-6)),((m,m+6),(m,m+30))]: e.line([a,b],fill=(0,255,0),width=2)
    e.ellipse([m-2,m-2,m+2,m+2],fill=(255,0,255))
    X,Y=(i%cols)*S,(i//cols)*(S+20); sh.paste(c,(X,Y)); d.text((X+3,Y+S+2),f'{i+1}. {t["name"]}'[:30],fill=(150,0,0),font=F)
sh.save(f'/tmp/r10/ws_{p}.jpg',quality=85); print(p,len(it))
