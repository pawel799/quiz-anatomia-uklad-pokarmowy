# Weryfikacja: rysuje zasłony (cover) i znaczniki z nazwami. render.py id [skala]
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(D, 'ann.json'), encoding='utf-8'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
for pid in (sys.argv[1:2] if len(sys.argv) > 1 and sys.argv[1] != 'all' else list(A)):
    a = A[pid]; fw = os.path.join(D, '..', 'app', 'zdjecia', pid + '.webp'); im = Image.open(fw if os.path.exists(fw) else os.path.join(D, 'work', pid + '.png')).convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')
    for x0, y0, x1, y1 in a.get('cover', []):
        d.rectangle([x0, y0, x1, y1], outline=(0, 150, 0, 120), width=1)
    for i, it in enumerate(a['items']):
        x, y = it['x'], it['y']
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 0, 200, 230), outline=(0, 0, 0, 255), width=2)
        t = f"{i + 1}. {it['name']}"; tw = d.textlength(t, font=F)
        tx = min(max(4, x + 10), im.width - tw - 4); ty = min(max(2, y - 20), im.height - 18)
        d.rectangle([tx - 2, ty - 1, tx + tw + 2, ty + 17], fill=(255, 255, 255, 215)); d.text((tx, ty), t, fill=(160, 0, 120), font=F)
    sc = float(sys.argv[2]) if len(sys.argv) > 2 else min(1.0, 1100 / max(im.size))
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    import time; out = f'/tmp/r7/v_{pid}_{int(time.time()*10)%100000}.png'; im.save(out); print(out)
