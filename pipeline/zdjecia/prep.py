# Przygotowanie zdjęć do testu: obrót, kadr, skalowanie (max 1600 px). Współrzędne znaczników są w pikselach obrazu wyjściowego.
import json, sys, os
from PIL import Image, ImageOps
D = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(D, '..', 'zdjecia_r4')
spec = json.load(open(os.path.join(D, 'spec.json'), encoding='utf-8'))
os.makedirs(os.path.join(D, 'work'), exist_ok=True)
only = sys.argv[1:]
for p in spec:
    if only and p['id'] not in only: continue
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, p['src']))).convert('RGB')
    if p.get('crop0'): im = im.crop(tuple(p['crop0']))
    if p.get('rot'): im = im.rotate(p['rot'], expand=True)
    if p.get('crop'): im = im.crop(tuple(p['crop']))
    s = min(1.0, p.get('max', 1600) / max(im.size)); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(os.path.join(D, 'work', p['id'] + '.png')); print(p['id'], im.size)
