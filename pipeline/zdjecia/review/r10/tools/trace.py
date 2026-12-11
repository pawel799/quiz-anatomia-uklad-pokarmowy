# trace.py img x,y[,dir] ... : follow a thin dark leader line from seed; prints end point
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
im=np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
sm=gaussian_filter(im,0.8); bg=gaussian_filter(im,6)
dark=bg-sm   # positive where darker than surroundings
def trace(x,y,d=1,maxgap=5):
    pts=[(x,y)]; slope=0.0; gap=0; cx,cy=x,float(y)
    while 0<cx+d<im.shape[1]-1:
        cx+=d; py=cy+slope*d
        cand=[(dark[int(round(py))+k,cx],int(round(py))+k) for k in range(-2,3) if 0<=int(round(py))+k<im.shape[0]]
        v,yy=max(cand)
        if v>12:
            gap=0; cy=yy if abs(yy-py)<=2 else py
            pts.append((cx,cy))
            if len(pts)>8: 
                (x0,y0),(x1,y1)=pts[-8],pts[-1]; slope=0.7*slope+0.3*((y1-y0)/(x1-x0))
        else:
            gap+=1; cy=py
            if gap>maxgap: break
    return pts
for a in sys.argv[2:]:
    p=a.split(','); x,y=int(p[0]),int(p[1]); d=int(p[2]) if len(p)>2 else 1
    pts=trace(x,y,d); print(a,'->',pts[-1][0],round(pts[-1][1]),'len',len(pts))
