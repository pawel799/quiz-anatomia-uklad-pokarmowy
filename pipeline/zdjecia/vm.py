# vm.py pid [R] -> /tmp/r9/<pid>_m.jpg : per-marker zoomed crops with crosshair + 50px grid coords
import sys,os,json
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__))
p=sys.argv[1]; R=int(sys.argv[2]) if len(sys.argv)>2 else 180
A=json.load(open(os.path.join(D,'ann.json'),encoding='utf-8'))[p]
im=Image.open(os.path.join(D,'..','app','zdjecia',p+'.webp')).convert('RGB')
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
S=340; cols=4; items=A['items']
sheet=Image.new('RGB',(cols*S,((len(items)+cols-1)//cols)*(S+24)),'white')
for i,it in enumerate(items):
    x,y=it['x'],it['y']; box=(x-R,y-R,x+R,y+R)
    c=Image.new('RGB',(2*R,2*R),(40,40,40)); c.paste(im.crop((max(0,box[0]),max(0,box[1]),min(im.width,box[2]),min(im.height,box[3]))),(max(0,-box[0]),max(0,-box[1])))
    c=c.resize((S,S),Image.LANCZOS); d=ImageDraw.Draw(c); k=S/(2*R)
    for g in range((box[0]//50+1)*50,box[2],50):
        X=(g-box[0])*k; d.line([(X,0),(X,6)],fill=(0,255,255)); d.text((X+1,6),str(g),fill=(0,255,255),font=f2)
    for g in range((box[1]//50+1)*50,box[3],50):
        Y=(g-box[1])*k; d.line([(0,Y),(6,Y)],fill=(0,255,255)); d.text((7,Y-6),str(g),fill=(0,255,255),font=f2)
    m=S/2
    for a,b in [((m-40,m),(m-7,m)),((m+7,m),(m+40,m)),((m,m-40),(m,m-7)),((m,m+7),(m,m+40))]:
        d.line([a,b],fill=(0,0,0),width=4); d.line([a,b],fill=(0,255,0),width=2)
    d.ellipse([m-2,m-2,m+2,m+2],fill=(255,0,255))
    X=(i%cols)*S; Y=(i//cols)*(S+24); sheet.paste(c,(X,Y))
    ImageDraw.Draw(sheet).text((X+4,Y+S+3),f"{i+1}. {it['name']} ({x},{y})"[:42],fill=(150,0,0),font=F)
out=f'/tmp/r9/{p}_m.jpg'; sheet.save(out,quality=85); print(out,sheet.size)
