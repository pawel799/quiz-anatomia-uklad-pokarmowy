import sys
from PIL import Image
p=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 3
im=Image.open(f'/workspace/anatomia-quiz/notes_r10/sbs/{p}.jpg'); H=344
rows=im.height//H
for k in range(0,rows,n):
    im.crop((0,k*H,im.width,min(im.height,(k+n)*H))).save(f'/tmp/r10/{p}_{k//n}.jpg',quality=88); print(f'/tmp/r10/{p}_{k//n}.jpg')
