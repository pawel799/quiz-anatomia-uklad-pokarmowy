# Generuje app/zdjecia/<id>.webp: inpaint zasłon (napisy/numery) + skala. final.py [id...]
import sys, os, json
import cv2, numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, '..', 'app', 'zdjecia'); os.makedirs(OUT, exist_ok=True)
A = json.load(open(os.path.join(D, 'ann.json'), encoding='utf-8'))
ids = sys.argv[1:] or list(A)
for pid in ids:
    im = cv2.imread(os.path.join(D, 'work', pid + '.png'))
    h, w = im.shape[:2]
    m = np.zeros((h, w), np.uint8)
    P = A[pid].get('pad', 6)
    for x0, y0, x1, y1 in A[pid].get('cover', []):
        x0, y0, x1, y1 = x0 - P, y0 - P, x1 + P, y1 + P
        m[max(0, int(y0)):min(h, int(y1)), max(0, int(x0)):min(w, int(x1))] = 255
    if A[pid].get('clean') and m.any():
        # atrament (linie odnośników) tuż przy zasłonie też do maski, żeby inpaint nie rozmazywał końcówek kresek
        ring = cv2.dilate(m, np.ones((13, 13), np.uint8)) & ~m
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.int16)
        bg = cv2.medianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 31).astype(np.int16)
        ink = ((bg - g) > 28).astype(np.uint8) * 255
        m = m | (ink & ring)
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    out = cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA) if m.any() else im
    # duże zasłony: gładkie tło z inpaintu w małej skali (bez smug Telea) + lekki szum papieru
    big = np.zeros((h, w), np.uint8)
    for x0, y0, x1, y1 in A[pid].get('cover', []):
        if (x1 - x0) * (y1 - y0) > 15000: big[max(0, int(y0 - P)):int(y1 + P), max(0, int(x0 - P)):int(x1 + P)] = 255
    if big.any():
        k = 8; sm = cv2.resize(im, (w // k, h // k), interpolation=cv2.INTER_AREA)
        mm = cv2.dilate(cv2.resize(m, (w // k, h // k), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8))
        sm = cv2.inpaint(sm, mm, 3, cv2.INPAINT_NS)
        up = cv2.GaussianBlur(cv2.resize(sm, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 6).astype(np.float32)
        up += np.random.default_rng(1).normal(0, 1.6, up.shape).astype(np.float32)
        sel = (big > 0) & (m > 0)
        out = out.copy(); out[sel] = np.clip(up[sel], 0, 255).astype(np.uint8)
    # lekkie wygładzenie łat, żeby nie było widać smug
    if m.any():
        bl = cv2.GaussianBlur(out, (0, 0), 3)
        mm = cv2.GaussianBlur(m, (0, 0), 2).astype(np.float32)[..., None] / 255
        out = (out * (1 - mm) + bl * mm).astype(np.uint8)
    p = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    fn = os.path.join(OUT, pid + '.webp'); p.save(fn, 'WEBP', quality=80, method=6)
    print(pid, p.size, os.path.getsize(fn) // 1024, 'KB')
