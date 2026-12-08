# G. Zapłodnienie i pierwsze dni ciąży – model schematyczny (przekrój czołowy macicy i jajowodu, oś czasu) + powiększone komórki płciowe.
from lib5 import *
from shapely.geometry import Polygon, Point, LineString
from trimesh.creation import extrude_polygon
rng = np.random.default_rng(7)
def slab(poly, z0, z1):
    gs = getattr(poly, 'geoms', [poly]); out = []
    for g in gs:
        if g.area < 1e-8: continue
        m = extrude_polygon(g, z1 - z0); m.vertices[:, 2] += z0; out.append(m)
    return cat(out)
def P(*a): return np.array(a, float)
# --- macica (przekrój czołowy) ---
outer = Polygon([(-0.034, 0.045), (-0.028, 0.056), (0.0, 0.062), (0.028, 0.056), (0.034, 0.045), (0.030, 0.0), (0.016, -0.030), (0.012, -0.060), (-0.012, -0.060), (-0.016, -0.030), (-0.030, 0.0)]).buffer(0.004).buffer(-0.004)
cav = Polygon([(-0.022, 0.046), (0.022, 0.046), (0.004, -0.010), (0.0025, -0.058), (-0.0025, -0.058), (-0.004, -0.010)]).buffer(0.0015)
endo = cav.buffer(0.0035).intersection(outer).difference(cav)
myo = outer.difference(cav.buffer(0.0035))
neck_y = -0.022
from shapely.geometry import box
trz = myo.intersection(box(-1, neck_y, 1, 1)); szy = myo.intersection(box(-1, -1, 1, neck_y))
D0, D1 = -0.012, 0.0
vag = Polygon([(-0.015, -0.058), (0.015, -0.058), (0.017, -0.105), (-0.017, -0.105)]).difference(Polygon([(-0.004, -0.060), (0.004, -0.060), (0.007, -0.106), (-0.007, -0.106)]))
# --- jajowód lewy (po lewej stronie ryciny) i jajnik ---
TP = catmull(np.array([[-0.033, 0.047, -0.006], [-0.055, 0.058, -0.006], [-0.080, 0.060, -0.006], [-0.100, 0.050, -0.006], [-0.112, 0.032, -0.006]]), 12)
tube = sweep(TP, 0.0045)
inf_c = P(-0.112, 0.030, -0.006); dirv = P(-0.25, -1, 0); dirv /= np.linalg.norm(dirv)
lejek = trimesh.creation.cone(radius=0.010, height=0.012, sections=28)
lejek.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], -dirv)); lejek.apply_translation(inf_c + dirv * 0.012)
fimb = []
a = np.cross(dirv, [0, 0, 1.0]); a /= np.linalg.norm(a); b = np.cross(dirv, a)
for k in range(11):
    ang = 2 * np.pi * k / 11; base = inf_c + dirv * 0.012 + 0.0095 * (np.cos(ang) * a + np.sin(ang) * b)
    tip = base + dirv * rng.uniform(0.007, 0.012) + 0.004 * (np.cos(ang) * a + np.sin(ang) * b)
    fimb.append(sweep(np.array([base, (base + tip) / 2 + rng.normal(size=3) * 0.0015, tip]), 0.0012, sec=6))
OVC = P(-0.095, -0.012, -0.006)
ov = ell(OVC, [0.024, 0.014, 0.012], 3)
graaf = ell(OVC + P(-0.006, 0.010, 0.005), [0.0075, 0.0075, 0.0075])
foll = cat([ell(OVC + P(dx, dy, 0.0095), [0.0028] * 3, 2) for dx, dy in [(0.012, 0.002), (0.006, -0.006), (-0.004, -0.007), (0.015, -0.004)]])
# --- etapy (powiększone, przed jajowodem) ---
def cellball(c, r, n, rr):
    if n == 1: return ell(c, [r] * 3)
    pts = [c + r * 0.55 * d / np.linalg.norm(d) for d in rng.normal(size=(n, 3))]
    return cat([ell(p, [rr] * 3, 2) for p in pts])
FZ = 0.006
def on_tube(t): return TP[int(t * (len(TP) - 1))] + P(0, 0, FZ)
released = cat([ell(inf_c + dirv * 0.024 + P(0, 0, 0.004), [0.0032] * 3), cat([ell(inf_c + dirv * 0.024 + P(0, 0, 0.004) + 0.0042 * d / np.linalg.norm(d), [0.0009] * 3, 1) for d in rng.normal(size=(18, 3))])])
fert_c = on_tube(0.72)
sperm_small = cat([sweep(np.array([fert_c + P(0.006 + 0.001 * i, 0.004 * np.sin(i), 0.002) for i in range(8)]), 0.0003, sec=5) for _ in range(1)])
fert = cat([ell(fert_c, [0.0034] * 3), sperm_small])
zyg_c = on_tube(0.55); zyg = cat([ell(zyg_c, [0.0034] * 3), ell(zyg_c + P(-0.0012, 0, 0.0028), [0.001] * 3, 1), ell(zyg_c + P(0.0012, 0, 0.0028), [0.001] * 3, 1)])
d23 = cellball(on_tube(0.38), 0.0034, 4, 0.0019)
d4 = cellball(on_tube(0.15), 0.0034, 16, 0.0013)
bl_c = P(-0.012, 0.030, 0.002)
blast = cat([slice_keep(ell(bl_c, [0.0042] * 3), bl_c, [0, 0, -1]), ell(bl_c + P(0.0018, 0.0015, -0.0005), [0.0018, 0.0016, 0.0016], 2)])
imp_c = P(0.016, 0.044, -0.004)
impl = cat([ell(imp_c, [0.004, 0.004, 0.004]), ell(imp_c + P(0.002, 0.003, 0.0), [0.003, 0.0022, 0.003], 2)])
path_ctx = sweep(np.vstack([inf_c + dirv * 0.024, TP[::-1][::3], [bl_c, imp_c]]) + P(0, 0, 0.0005), 0.0005, sec=5)
# --- plemnik (powiększony) ---
SX, SY = 0.10, 0.065
head = ell(P(SX, SY, 0), [0.010, 0.0065, 0.0035])
head_half = slice_keep(head, P(SX, SY, 0), [0, 0, -1])
acro = slice_keep(ell(P(SX - 0.003, SY, 0), [0.0085, 0.0068, 0.0038]), P(SX - 0.001, SY, 0), [-1, 0, 0])
nuc_s = ell(P(SX + 0.0008, SY, 0.0003), [0.0068, 0.0045, 0.0022])
neck = cyl(P(SX + 0.0098, SY, 0), P(SX + 0.0125, SY, 0), 0.0014)
mid0, mid1 = P(SX + 0.0125, SY, 0), P(SX + 0.034, SY, 0)
midp = cyl(mid0, mid1, 0.0017)
t = np.linspace(0, 1, 320); ang = 2 * np.pi * 11 * t
mito = sweep(np.c_[mid0[0] + (mid1[0] - mid0[0]) * t, SY + 0.0021 * np.cos(ang), 0.0021 * np.sin(ang)], 0.0006, sec=5, smooth=False)
tx = np.linspace(SX + 0.034, SX + 0.105, 80); tail = sweep(np.c_[tx, SY + 0.004 * np.sin((tx - tx[0]) * 110) * np.linspace(0.2, 1, 80), np.zeros(80)], 0.0009, sec=8)
# --- komórka jajowa (powiększona, przecięta) ---
OX, OY = 0.135, -0.035
oc = P(OX, OY, 0)
cyto = slice_keep(ell(oc, [0.020] * 3, 4), oc, [0, 0, -1], cap=True)
nuc_o = ell(oc + P(0.004, 0.003, -0.002), [0.0055] * 3)
zp = slice_keep(cat([ell(oc, [0.0245] * 3, 4)]), oc, [0, 0, -1])
zpi = cat([zp])
pb = ell(oc + P(-0.010, 0.019, -0.004), [0.0032] * 3, 2)
cor = []
for d in rng.normal(size=(150, 3)):
    d /= np.linalg.norm(d)
    if d[2] > 0.15: continue
    rr = rng.uniform(0.027, 0.034); cor.append(ell(oc + d * rr, [0.0022, 0.0018, 0.0018], 1))
cor = cat(cor)
S = Sec('zaplodnienie', src='Model schematyczny (opracowanie własne wg ryciny podręcznikowej)', cap=6000)
G0, G1, G2, G3 = 'Narządy', 'Etapy (oś czasu)', 'Plemnik', 'Komórka jajowa'
M = ['Macica']
S.add('jajnik', 'Jajnik', ov, '#e9c27a', [], region='droga', group=G0, approx=True)
S.add('pech_graafa', 'Pęcherzyk dojrzały (Graafa)', graaf, '#f2dd9a', ['pęcherzyk Graafa', 'pęcherzyk dojrzały'], ['Jajnik'], region='droga', group=G1, approx=True, info='Etap 1: dojrzały pęcherzyk jajnikowy tuż przed owulacją.')
S.add('pech_dojrzewajace', 'Pęcherzyki dojrzewające', foll, '#f5eac0', ['pęcherzyk dojrzewający', 'pęcherzyki jajnikowe'], ['Jajnik'], region='droga', group=G1, approx=True)
S.add('uwolniona', 'Uwolniona komórka jajowa', released, '#fbe3c8', ['owulacja', 'komórka jajowa uwolniona'], region='droga', group=G1, approx=True, info='Etap 2: owulacja – komórka jajowa trafia do lejka jajowodu.')
S.add('lejek', 'Lejek jajowodu', cat([lejek, cat(fimb)]), '#d070a0', ['lejek', 'strzępki'], ['Jajowód'], region='droga', group=G0, approx=True)
S.add('jajowod', 'Jajowód', tube, '#e48fb0', ['jajowody'], region='droga', group=G0, approx=True)
S.add('zaplodnienie', 'Zapłodnienie', fert, '#f7c46a', ['zapłodnienie w bańce jajowodu'], region='droga', group=G1, approx=True, info='Etap 3: zwykle w bańce jajowodu, do ok. 24 h po owulacji.')
S.add('zygota', 'Zygota (ok. 30 h)', zyg, '#f0a860', ['zygota', 'zygota 30 h'], region='droga', group=G1, approx=True, info='Etap 4: zygota – po ok. 30 h pierwszy podział.')
S.add('dzien23', 'Bruzdkowanie: 2–3 dzień', d23, '#e8904a', ['2–3 dzień', '2-3 dzień', 'dzień 2–3', 'bruzdkowanie', 'stadium 4 blastomerów'], region='droga', group=G1, approx=True, info='Etap 5: kolejne podziały (blastomery), zarodek wędruje jajowodem.')
S.add('dzien4', 'Morula: 4 dzień', d4, '#d9783a', ['4 dzień', 'dzień 4', 'morula'], region='droga', group=G1, approx=True, info='Etap 6: morula dociera do macicy.')
S.add('blastocysta', 'Blastocysta: 5 dzień', blast, '#c9682e', ['5 dzień', 'dzień 5', 'blastocysta', 'blastocysta 5 dzień'], region='droga', group=G1, approx=True, info='Etap 7: blastocysta (trofoblast + węzeł zarodkowy) w jamie macicy.')
S.add('zagniezdzenie', 'Zagnieżdżenie: 7–8 dzień', impl, '#b0562a', ['zagnieżdżenie', 'implantacja', '7–8 dzień', '7-8 dzień', 'nidacja'], region='droga', group=G1, approx=True, info='Etap 8: blastocysta zagnieżdża się w błonie śluzowej macicy.')
S.add('trzon', 'Trzon macicy', slab(trz, D0, D1), '#c45f5a', ['trzon'], M, region='droga', group=G0, approx=True, flat=True)
S.add('szyjka', 'Szyjka macicy', slab(szy, D0, D1), '#a84f4c', ['szyjka'], M, region='droga', group=G0, approx=True, flat=True)
S.add('endometrium', 'Błona śluzowa macicy', slab(endo, D0, D1 + 0.0006), '#f3a0a8', ['endometrium', 'błona śluzowa'], M, region='droga', group=G0, approx=True, flat=True)
S.add('pochwa', 'Pochwa', slab(vag, D0, D1), '#e3a39a', [], region='droga', group=G0, approx=True, flat=True)
S.add('akrosom', 'Akrosom', acro, '#7fb0e0', ['akrosom plemnika'], ['Plemnik', 'Główka'], region='plemnik', group=G2, approx=True)
S.add('glowka', 'Główka plemnika', head_half, '#e8eef5', ['główka'], ['Plemnik'], region='plemnik', group=G2, approx=True)
S.add('jadro_plemnika', 'Jądro plemnika', nuc_s, '#4a5fa8', ['jądro komórkowe plemnika'], ['Plemnik', 'Główka'], region='plemnik', group=G2, approx=True)
S.add('szyjka_plemnika', 'Szyjka plemnika', neck, '#a0a8b8', [], ['Plemnik'], region='plemnik', group=G2, approx=True)
S.add('wstawka', 'Wstawka', midp, '#c9b48a', ['wstawka plemnika', 'część środkowa'], ['Plemnik'], region='plemnik', group=G2, approx=True)
S.add('mitochondria', 'Mitochondria (wstawki)', mito, '#d0603a', ['mitochondria', 'mitochondria plemnika'], ['Plemnik', 'Wstawka'], region='plemnik', group=G2, approx=True)
S.add('witka', 'Witka', tail, '#cfd6e0', ['witka plemnika', 'ogonek'], ['Plemnik'], region='plemnik', group=G2, approx=True)
S.add('oslonka', 'Osłonka przejrzysta', zp, '#cfe6f0', ['zona pellucida'], ['Komórka jajowa'], region='oocyt', group=G3, approx=True)
S.add('wieniec', 'Wieniec promienisty', cor, '#e8c890', ['corona radiata', 'komórki wieńca promienistego'], ['Komórka jajowa'], region='oocyt', group=G3, approx=True)
S.add('cytoplazma', 'Cytoplazma komórki jajowej', cyto, '#f6dcc8', ['cytoplazma', 'ooplazma'], ['Komórka jajowa'], region='oocyt', group=G3, approx=True)
S.add('jadro_oocytu', 'Jądro komórki jajowej', nuc_o, '#8a5fb0', ['jądro', 'jądro komórkowe'], ['Komórka jajowa'], region='oocyt', group=G3, approx=True)
S.add('cialko', 'Pierwsze ciałko kierunkowe', pb, '#b0c870', ['ciałko kierunkowe', 'ciałko biegunowe'], ['Komórka jajowa'], region='oocyt', group=G3, approx=True)
S.context(path_ctx, '#9aa8b8')
S.export(recenter=False)
