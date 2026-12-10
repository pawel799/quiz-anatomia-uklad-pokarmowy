# px.py pid x,y x,y ... -> mean colour 7x7 at points + row profile option
import sys
from PIL import Image
im=Image.open(f'../app/zdjecia/{sys.argv[1]}.webp').convert('RGB')
for a in sys.argv[2:]:
    if a.startswith('row'):
        _,y,x0,x1=a.split(':'); print('row',y,' '.join(f'{x}:{im.getpixel((x,int(y)))}' for x in range(int(x0),int(x1),5))); continue
    if a.startswith('col'):
        _,x,y0,y1=a.split(':'); print('col',x,' '.join(f'{y}:{im.getpixel((int(x),y))}' for y in range(int(y0),int(y1),5))); continue
    x,y=map(int,a.split(',')); px=[im.getpixel((x+i,y+j)) for i in range(-3,4) for j in range(-3,4)]
    print(a, tuple(sum(p[k] for p in px)//len(px) for k in range(3)))
