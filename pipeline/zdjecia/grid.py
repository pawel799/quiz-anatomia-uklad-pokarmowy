# Podgląd z siatką: grid.py id [x0 y0 x1 y1] [skala]
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(D, 'work', sys.argv[1] + '.png')).convert('RGB')
box = tuple(map(int, sys.argv[2:6])) if len(sys.argv) >= 6 else (0, 0, im.width, im.height)
sc = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
c = im.crop(box).resize((int((box[2] - box[0]) * sc), int((box[3] - box[1]) * sc)), Image.LANCZOS)
d = ImageDraw.Draw(c); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
step = 50 if (box[2] - box[0]) > 500 else 20
for x in range(box[0] - box[0] % step, box[2], step):
    X = (x - box[0]) * sc; big = x % (step * 2) == 0
    d.line([(X, 0), (X, c.height)], fill=(0, 0, 255) if big else (150, 150, 255), width=1)
    if big: d.text((X + 2, 2), str(x), fill=(0, 0, 200), font=F)
for y in range(box[1] - box[1] % step, box[3], step):
    Y = (y - box[1]) * sc; big = y % (step * 2) == 0
    d.line([(0, Y), (c.width, Y)], fill=(255, 0, 0) if big else (255, 150, 150), width=1)
    if big: d.text((2, Y + 2), str(y), fill=(200, 0, 0), font=F)
out = '/tmp/r7/g_%s_%d_%d.png' % (sys.argv[1], box[0], box[1]); c.save(out); print(out, c.size)
