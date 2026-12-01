# Karta pracy (strona 4/4): trzy modele schematyczne budowane proceduralnie (trimesh).
#  sciana    – ściana przewodu pokarmowego, 4 odcinki jak w modelu 3B Scientific K23 (przód: warstwy, tył: komórki)
#  pierscien – pierścień limfatyczny gardła (Waldeyera)
#  grzbiet   – grzbiet języka i brodawki
# Współrzędne jak w three.js: Y w górę, +Z do przodu, jednostki ~metry.
import json, numpy as np, trimesh, sys
from shapely.geometry import Polygon
from trimesh.creation import extrude_polygon, icosphere, cylinder, revolve, capsule
rng = np.random.default_rng(7)
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
DATA = '../app/data/'

def ell(c, r, sub=2):
    m = icosphere(subdivisions=sub); m.vertices *= np.asarray(r, float); m.vertices += np.asarray(c, float); return m
def tube(a, b, r, sec=10):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return capsule(height=max(np.linalg.norm(b-a), 1e-6), radius=r, count=[sec, sec//2+2]).apply_transform(_align(a, b))
def cyl(a, b, r, sec=16):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return cylinder(radius=r, height=max(np.linalg.norm(b-a), 1e-6), sections=sec).apply_transform(_align(a, b))
def _align(a, b):
    d = b - a; L = np.linalg.norm(d); M = trimesh.geometry.align_vectors([0, 0, 1], d / L); M[:3, 3] = (a + b) / 2; return M
def cat(ms): return trimesh.util.concatenate([m for m in ms if m is not None])
def colored(m, hexc):
    m = m.copy(); c = np.array([int(hexc[i:i+2], 16) for i in (1, 3, 5)] + [255], np.uint8)
    m.visual = trimesh.visual.ColorVisuals(m, vertex_colors=np.tile(c, (len(m.vertices), 1))); return m

class Sys:
    def __init__(s, name): s.name = name; s.ents = []; s.geo = {}; s.ctx = []
    def add(s, id, name, meshes, color, syn=(), parents=(), region='all', group='', side_names=None, info=''):
        sides = []
        for side, m in meshes.items():
            if m is None: continue
            s.geo[id if side == 'C' else f'{id}__{side}'] = m; sides.append(side)
        e = dict(id=id, name=name, syn=list(syn), parents=list(parents), region=region, group=group, color=color, approx=False,
                 hidden=False, muscle=False, src='model schematyczny (karta pracy)', alt=None, sides=sides)
        if side_names: e['sideNames'] = side_names
        if info: e['info'] = info
        s.ents.append(e)
    def context(s, m, hexc, glass=False): s.ctx.append((colored(m, hexc), glass))
    def export(s, scale=1.0):
        sc = trimesh.Scene(); tot = 0
        for k, m in s.geo.items():
            m = m.copy(); m.merge_vertices(); tot += len(m.faces); sc.add_geometry(m, node_name=k, geom_name=k)
        sc.export(f'{OUT}/k_{s.name}.glb')
        if s.ctx:
            sc2 = trimesh.Scene()
            for i, (m, glass) in enumerate(s.ctx):
                nm = f'ctx{i}' + ('_glass' if glass else ''); sc2.add_geometry(m, node_name=nm, geom_name=nm); tot += len(m.faces)
            sc2.export(f'{OUT}/k_{s.name}_ctx.glb')
        json.dump(s.ents, open(DATA + s.name + '.json', 'w'), ensure_ascii=False, indent=1)
        print(s.name, 'struktur', len(s.ents), 'ścian', tot)

# =====================================================================================
# A. ŚCIANA PRZEWODU – model K23
# =====================================================================================
def sector(r0, r1, y0, y1, half, n=96):
    """Pierścień-wycinek: kąt θ mierzony od +Z w stronę +X; usunięty przód |θ| < half."""
    th = np.linspace(half, 2*np.pi - half, n)
    outer = [(r1*np.sin(t), r1*np.cos(t)) for t in th]; inner = [(r0*np.sin(t), r0*np.cos(t)) for t in th[::-1]]
    m = extrude_polygon(Polygon(outer + inner), y1 - y0)
    M = np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1.]]); m.apply_transform(M); m.invert()
    return m
def P(r, th, y): return np.array([r*np.sin(th), y, r*np.cos(th)])
def tang(th): return np.array([np.cos(th), 0, -np.sin(th)])

A = Sys('sciana')
R0 = 0.040; H = 0.085; GAP = 0.006
LAYERS = [  # id, nazwa, kolor, synonimy
 ('nablonek', 'Błona śluzowa – nabłonek', '#f2a7b5', ['błona śluzowa', 'nabłonek błony śluzowej', 'zewnętrzna tkanka śluzowa', 'śluzówka', 'nabłonek']),
 ('blaszka_wlasciwa', 'Blaszka właściwa błony śluzowej', '#f7dccb', ['blaszka właściwa']),
 ('blaszka_miesniowa', 'Blaszka mięśniowa błony śluzowej', '#b8323a', ['blaszka mięśniowa']),
 ('podsluzowa', 'Błona podśluzowa', '#f3e3a0', ['tkanka podśluzowa', 'podśluzówka']),
 ('okrezna', 'Warstwa okrężna błony mięśniowej', '#d0605a', ['warstwa okrężna mięśniowa', 'okrężna warstwa mięśniowa', 'warstwa okrężna', 'mięśniówka okrężna']),
 ('podluzna', 'Warstwa podłużna błony mięśniowej', '#8e2a2e', ['podłużna warstwa błony mięśniowej', 'warstwa podłużna mięśniowa', 'warstwa podłużna', 'mięśniówka podłużna']),
 ('zewnetrzna', 'Błona zewnętrzna', '#e3cfa6', ['przydanka', 'tkanka podsurowicza', 'błona zewnętrzna (przydanka)']),
 ('surowicza', 'Błona surowicza', '#bcd9ee', ['surowicówka', 'otrzewna trzewna']),
]
TIERS = [  # kod, nazwa, grubości warstw (8; 0 = brak)
 ('A', 'Przełyk',      [0.0065, 0.004, 0.003, 0.012, 0.011, 0.009, 0.006, 0]),
 ('B', 'Dno żołądka',  [0.003, 0.010, 0.0025, 0.010, 0.010, 0.007, 0.002, 0.003]),
 ('C', 'Jelito czcze', [0.0025, 0.0065, 0.002, 0.008, 0.008, 0.006, 0.002, 0.003]),
 ('D', 'Okrężnica',    [0.0025, 0.0095, 0.002, 0.009, 0.008, 0.004, 0.002, 0.003]),
]
SIDE_NAMES = {'A': 'przełyk', 'B': 'dno żołądka', 'C': 'jelito czcze', 'D': 'okrężnica',
              'At': 'przełyk – tył modelu', 'Bt': 'dno żołądka – tył modelu', 'Ct': 'jelito czcze – tył modelu', 'Dt': 'okrężnica – tył modelu'}
HALF = [np.radians(30 + 6*i) for i in range(8)]   # schodkowe cięcie: głębsze warstwy wystają dalej
layer_meshes = {l[0]: {} for l in LAYERS}
tier_info = {}
for ti, (code, tname, th) in enumerate(TIERS):
    y1 = -ti*(H + GAP); y0 = y1 - H
    r = R0; radii = []
    for li, t in enumerate(th):
        if t == 0: radii.append(None); continue
        layer_meshes[LAYERS[li][0]][code] = sector(r, r + t, y0, y1, HALF[li]); radii.append((r, r + t)); r += t
    if code == 'D':   # taśma okrężnicy – pogrubienie warstwy podłużnej tuż przy krawędzi cięcia
        r_lo = radii[5][1]
        ths = HALF[5] + np.radians(2)
        tb = []
        for sgn in (1, -1):
            a0, a1 = ths, ths + np.radians(16)
            seg = []
            thv = np.linspace(a0, a1, 10)
            poly_o = [(sgn*(r_lo + 0.007)*np.sin(t), (r_lo + 0.007)*np.cos(t)) for t in thv]
            poly_i = [(sgn*(r_lo - 0.0005)*np.sin(t), (r_lo - 0.0005)*np.cos(t)) for t in thv[::-1]]
            pg = Polygon(poly_o + poly_i)
            if not pg.exterior.is_ccw: pg = Polygon(pg.exterior.coords[::-1])
            m = extrude_polygon(pg, y1 - y0); m.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0], [0, 0, 0, 1.]])); m.invert()
            tb.append(m)
        layer_meshes['podluzna']['D'] = cat([layer_meshes['podluzna']['D']] + tb)
    tier_info[code] = dict(y0=y0, y1=y1, radii=radii, rout=r)
for (lid, lname, col, syn) in LAYERS:
    A.add(lid, lname, layer_meshes[lid], col, syn, region='warstwy', group='Warstwy ściany', side_names=SIDE_NAMES)

def on_face(code, li, rr, y, sgn=1, depth=0.0):
    """punkt na płaszczyźnie cięcia warstwy li (sgn=+1: strona +X, -1: strona -X)"""
    th = HALF[li] if sgn > 0 else 2*np.pi - HALF[li]
    n = -tang(th) if sgn > 0 else tang(th)          # normalna ściany cięcia (na zewnątrz bryły)
    return P(rr, th, y) + n*depth, n

# --- A: gruczoł przełykowy (w błonie podśluzowej, z przewodem do światła) ---
ti = tier_info['A']; (s0, s1) = ti['radii'][3]; ym = (ti['y0'] + ti['y1'])/2
parts = []
for sgn in (1, -1):
    for yy in (ym + 0.018, ym - 0.02):
        c, n = on_face('A', 3, (s0 + s1)/2, yy, sgn)
        for k in range(7):
            parts.append(ell(c + n*0.0005 + rng.normal(0, 0.0022, 3)*[1, 1, 1], [0.0019]*3, 1))
        p_in, _ = on_face('A', 0, R0 - 0.0005, yy, sgn)
        parts.append(tube(c + n*0.001, p_in + n*0.001, 0.0008, 8))
A_gland_front = cat(parts)
# --- B: dołeczki (na powierzchni światła) i gruczoły (na ścianie cięcia, w błonie śluzowej) ---
ti = tier_info['B']; pits = []; glands = []
for th in np.linspace(HALF[0] + 0.12, 2*np.pi - HALF[0] - 0.12, 30):
    for y in np.linspace(ti['y0'] + 0.008, ti['y1'] - 0.008, 9):
        jt = th + rng.normal(0, 0.03); jy = y + rng.normal(0, 0.002)
        c = P(R0 - 0.0002, jt, jy); n = -np.array([np.sin(jt), 0, np.cos(jt)])
        pits.append(cyl(c - n*0.0004, c + n*0.0006, 0.0011, 10))
e0 = R0; e1 = ti['radii'][1][1]
for sgn in (1, -1):
    for y in np.linspace(ti['y0'] + 0.006, ti['y1'] - 0.006, 12):
        a, n = on_face('B', 1, e0 + 0.002, y, sgn); b, _ = on_face('B', 1, e1 - 0.0008, y, sgn)
        glands.append(tube(a + n*0.0003, b + n*0.0003, 0.0011, 8))
        # dołeczek na wierzchołku gruczołu – widoczny na krawędzi
        pa, _ = on_face('B', 0, R0 + 0.0012, y, sgn); pits.append(ell(pa + n*0.0006, [0.0011]*3, 1))
B_pits = cat(pits); B_gland_front = cat(glands)
# --- C: kosmki jelitowe i krypty ---
ti = tier_info['C']; vil = []; cr = []
for th in np.linspace(HALF[0] + 0.06, 2*np.pi - HALF[0] - 0.06, 34):
    for y in np.linspace(ti['y0'] + 0.006, ti['y1'] - 0.006, 9):
        jt = th + rng.normal(0, 0.02); jy = y + rng.normal(0, 0.0015)
        a = P(R0 + 0.001, jt, jy); b = P(R0 - 0.012, jt, jy)
        vil.append(tube(a, b, 0.0021, 8))
for sgn in (1, -1):
    for y in np.linspace(ti['y0'] + 0.005, ti['y1'] - 0.005, 13):
        a, n = on_face('C', 1, R0 + 0.003, y, sgn); b, _ = on_face('C', 1, ti['radii'][1][1] - 0.0007, y, sgn)
        cr.append(tube(a + n*0.0003, b + n*0.0003, 0.0010, 8))
C_villi = cat(vil); C_crypt_front = cat(cr)
# --- D: krypty okrężnicy (proste, gęste) + ich ujścia na powierzchni ---
ti = tier_info['D']; cr = []
for sgn in (1, -1):
    for y in np.linspace(ti['y0'] + 0.004, ti['y1'] - 0.004, 17):
        a, n = on_face('D', 1, R0 + 0.0008, y, sgn); b, _ = on_face('D', 1, ti['radii'][1][1] - 0.0006, y, sgn)
        cr.append(tube(a + n*0.0003, b + n*0.0003, 0.0011, 8))
for th in np.linspace(HALF[0] + 0.1, 2*np.pi - HALF[0] - 0.1, 34):
    for y in np.linspace(ti['y0'] + 0.006, ti['y1'] - 0.006, 10):
        c = P(R0 - 0.0002, th, y); n = -np.array([np.sin(th), 0, np.cos(th)])
        cr.append(cyl(c - n*0.0004, c + n*0.0005, 0.0009, 8))
D_crypt_front = cat(cr)

# --- TYŁ: płaskorzeźby z komórkami (θ = π: tył; patrząc od tyłu, lewa strona = +X) ---
def frame(code, th, yrel):
    ti = tier_info[code]; y = ti['y0'] + yrel*(ti['y1'] - ti['y0'])
    n = np.array([np.sin(th), 0, np.cos(th)]); t = np.array([np.cos(th), 0, -np.sin(th)]); u = np.array([0, 1., 0])
    base = n*(ti['rout'] + 0.0006) + u*y
    def T(m):   # lokalne (a=w bok, b=w górę, c=na zewnątrz)
        m = m.copy(); v = m.vertices; m.vertices = base + v[:, :1]*t + v[:, 1:2]*u + v[:, 2:3]*n; return m
    return T
def plaque(T, w, h, col='#efe6d6'):
    m = trimesh.creation.box([w, h, 0.0025]); m.vertices[:, 2] += 0.00125; A.context(T(m), col)
def cellbody(c, r, sub=2): return ell(c, r, sub)
def nucleus(T, c, r): A.context(T(ell(c, r, 2)), '#3d2a6b')
L_, C_, R_ = np.pi - 0.42, np.pi, np.pi + 0.42   # lewa / środek / prawa płaskorzeźba (widok od tyłu)
back = {}
# A tył: lewa – gruczoł przełykowy (powiększenie), prawa – nabłonek wielowarstwowy płaski nierogowaciejący
T = frame('A', L_, 0.5); plaque(T, 0.040, 0.062)
g = [tube([0, 0.026, 0.004], [0, 0.002, 0.004], 0.0016)]
for k, (dx, dy) in enumerate([(-0.010, -0.006), (0.010, -0.006), (-0.006, -0.018), (0.007, -0.019), (0, -0.024), (-0.013, -0.016), (0.013, -0.015)]):
    g.append(tube([dx*0.4, 0.002 + dy*0.3, 0.004], [dx, dy, 0.004], 0.0011))
    g += [ell([dx + rng.normal(0, .002), dy + rng.normal(0, .002), 0.005], [0.0034]*3, 2) for _ in range(2)]
back['gl_A'] = T(cat(g))
T = frame('A', R_, 0.5); plaque(T, 0.042, 0.062)
st = []
for row in range(7):
    yy = -0.024 + row*0.0078; flat = 0.35 + 0.65*(1 - row/6)   # wyżej (od światła) komórki bardziej płaskie
    nC = 4 + (row > 3)
    for k in range(nC):
        x = -0.015 + k*(0.03/(nC - 1)) + (0.003 if row % 2 else 0)
        st.append(ell([x, yy, 0.0045], [0.0042, 0.0036*flat, 0.0028], 2))
        nucleus(T, [x, yy, 0.0068], [0.0014, 0.0011*flat + 0.0003, 0.0009])
back['nablonek_A'] = T(cat(st))
# B tył: środek – gruczoł dna żołądka; lewa-górna – komórka główna; prawa – okładzinowa; lewa-dolna – śluzowa szyjki
T = frame('B', C_, 0.5); plaque(T, 0.026, 0.070)
gl = [tube([0, 0.028, 0.004], [0, -0.026, 0.004], 0.0032), ell([0, 0.031, 0.004], [0.0055, 0.0025, 0.003], 2)]
back['gl_B'] = T(cat(gl))
T = frame('B', L_, 0.72); plaque(T, 0.040, 0.034)
back['k_glowna'] = T(cat([cellbody([0, 0, 0.005], [0.0085, 0.012, 0.004])] + [ell([rng.uniform(-.005, .005), rng.uniform(0.002, 0.009), 0.0085], [0.0011]*3, 1) for _ in range(14)]))
nucleus(T, [0, -0.006, 0.0085], [0.0035, 0.0035, 0.0016])
T = frame('B', R_, 0.5); plaque(T, 0.042, 0.050)
pc = trimesh.creation.cone(radius=0.013, height=0.026, sections=24); pc.vertices[:, [1, 2]] = pc.vertices[:, [2, 1]]; pc.vertices[:, 2] *= 0.35; pc.vertices[:, 2] += 0.004; pc.vertices[:, 1] -= 0.012
pc = cat([pc, ell([0, -0.006, 0.005], [0.012, 0.01, 0.0045], 2)])
back['k_okladzinowa'] = T(pc); nucleus(T, [0, -0.004, 0.0098], [0.0034, 0.0034, 0.0016])
for k in range(10):   # kanaliki wewnątrzkomórkowe
    a = rng.uniform(0, 2*np.pi); A.context(T(tube([0, -0.004, 0.0096], [0.009*np.cos(a), -0.004 + 0.008*np.sin(a), 0.0094], 0.0006, 6)), '#fff1e0')
T = frame('B', L_, 0.24); plaque(T, 0.042, 0.026)
back['k_szyjki'] = T(cellbody([0, 0, 0.0048], [0.016, 0.0065, 0.0038])); nucleus(T, [-0.008, 0, 0.0084], [0.0032, 0.0026, 0.0014])
# C tył: lewa – Panetha, środek – krypta, prawa – dokrewna
T = frame('C', C_, 0.5); plaque(T, 0.026, 0.070)
back['krypta_C'] = T(cat([tube([0, 0.026, 0.004], [0, -0.024, 0.004], 0.0042)]))
A.context(T(tube([0, 0.028, 0.0084], [0, -0.022, 0.0084], 0.0012, 8)), '#fff7ee')   # światło krypty
T = frame('C', L_, 0.5); plaque(T, 0.040, 0.060)
pn = trimesh.creation.cone(radius=0.011, height=0.034, sections=24); pn.vertices[:, [1, 2]] = pn.vertices[:, [2, 1]]; pn.vertices[:, 2] *= 0.32; pn.vertices[:, 2] += 0.004; pn.vertices[:, 1] -= 0.018
back['k_panetha'] = T(cat([pn] + [ell([rng.uniform(-.004, .004), rng.uniform(0.0, 0.010), 0.0075], [0.0016]*3, 1) for _ in range(12)]))
nucleus(T, [0, -0.012, 0.0072], [0.0032, 0.0028, 0.0014])
T = frame('C', R_, 0.5); plaque(T, 0.040, 0.060)
back['k_dokrewna'] = T(cat([cellbody([0, 0, 0.0048], [0.0085, 0.019, 0.0038])] + [ell([rng.uniform(-.005, .005), rng.uniform(-0.016, -0.006), 0.0084], [0.0010]*3, 1) for _ in range(18)]))
nucleus(T, [0, 0.004, 0.0085], [0.0033, 0.0036, 0.0014])
# D tył: lewa – enterocyt, środek – krypta okrężnicy, prawa – komórka kubkowa
T = frame('D', C_, 0.5); plaque(T, 0.026, 0.070)
back['krypta_D'] = T(tube([0, 0.026, 0.004], [0, -0.024, 0.004], 0.0042))
A.context(T(tube([0, 0.028, 0.0084], [0, -0.022, 0.0084], 0.0012, 8)), '#fff7ee')
T = frame('D', L_, 0.5); plaque(T, 0.036, 0.064)
en = [trimesh.creation.box([0.012, 0.042, 0.007])]; en[0].vertices[:, 2] += 0.0045
en += [cyl([x, 0.021, 0.0045], [x, 0.0245, 0.0045], 0.0005, 6) for x in np.linspace(-0.0055, 0.0055, 9)]   # rąbek szczoteczkowy
back['enterocyt'] = T(cat(en)); nucleus(T, [0, -0.008, 0.0083], [0.0028, 0.0045, 0.0013])
T = frame('D', R_, 0.5); plaque(T, 0.036, 0.064)
prof = np.array([[0.0005, -0.026], [0.0035, -0.024], [0.003, -0.012], [0.006, -0.004], [0.010, 0.006], [0.0105, 0.016], [0.008, 0.022], [0.0005, 0.024]])
gob = revolve(prof, sections=24); gob.vertices[:, [1, 2]] = gob.vertices[:, [2, 1]]; gob.vertices[:, 2] *= 0.42; gob.vertices[:, 2] += 0.0048; gob.invert()
back['k_kubkowa'] = T(gob); nucleus(T, [0, -0.017, 0.0068], [0.0022, 0.0032, 0.0012])
A.context(T(ell([0, 0.008, 0.008], [0.0075, 0.010, 0.0016], 2)), '#e8fbff')   # ziarna śluzu

A.add('gruczol_przelykowy', 'Gruczoł przełykowy', {'A': A_gland_front, 'At': back['gl_A']}, '#2e86de',
      ['gruczoły przełykowe', 'gruczoł przełyku', 'gruczoł przełykowy (powiększenie)'], region='struktury', group='Przełyk', side_names=SIDE_NAMES)
A.add('nablonek_plaski', 'Nabłonek wielowarstwowy płaski nierogowaciejący', {'At': back['nablonek_A']}, '#fab1a0',
      ['nabłonek wielowarstwowy płaski', 'nabłonek płaski wielowarstwowy nierogowaciejący'], region='komorki', group='Przełyk', side_names=SIDE_NAMES)
A.add('doleczki', 'Dołeczki żołądkowe', {'B': B_pits}, '#5a2348', ['dołeczek żołądkowy', 'dołki żołądkowe'], region='struktury', group='Dno żołądka', side_names=SIDE_NAMES)
A.add('gruczol_dna', 'Gruczoł śluzowy dna żołądka', {'B': B_gland_front, 'Bt': back['gl_B']}, '#7b68ee',
      ['gruczoł dna żołądka', 'gruczoły dna żołądka', 'gruczoł żołądkowy właściwy', 'gruczoł śluzowy żołądka'], region='struktury', group='Dno żołądka', side_names=SIDE_NAMES)
A.add('k_glowna', 'Komórka główna', {'Bt': back['k_glowna']}, '#5b7bd5', ['komórka pepsynowa', 'komórki główne'], region='komorki', group='Dno żołądka', side_names=SIDE_NAMES)
A.add('k_okladzinowa', 'Komórka okładzinowa', {'Bt': back['k_okladzinowa']}, '#ff9f68', ['komórki okładzinowe', 'komórka okładzinowa żołądka'], region='komorki', group='Dno żołądka', side_names=SIDE_NAMES)
A.add('k_szyjki', 'Komórka śluzowa szyjki', {'Bt': back['k_szyjki']}, '#7fd1e8', ['komórka szyjkowa śluzowa', 'komórki śluzowe szyjki', 'komórka śluzowa szyjki gruczołu'], region='komorki', group='Dno żołądka', side_names=SIDE_NAMES)
A.add('kosmki', 'Kosmki jelitowe', {'C': C_villi}, '#ff8fab', ['kosmek jelitowy', 'kosmki'], region='struktury', group='Jelito czcze', side_names=SIDE_NAMES)
A.add('krypta', 'Krypta jelitowa', {'C': C_crypt_front, 'Ct': back['krypta_C']}, '#6c5ce7', ['krypty jelitowe', 'krypta jelita cienkiego', 'gruczoł jelitowy'], region='struktury', group='Jelito czcze', side_names=SIDE_NAMES)
A.add('k_panetha', 'Komórka Panetha', {'Ct': back['k_panetha']}, '#e84393', ['komórka ziarnista Panetha', 'komórki Panetha'], region='komorki', group='Jelito czcze', side_names=SIDE_NAMES)
A.add('k_dokrewna', 'Komórka dokrewna', {'Ct': back['k_dokrewna']}, '#c9a227', ['komórka endokrynna', 'komórka enteroendokrynna', 'komórki dokrewne'], region='komorki', group='Jelito czcze', side_names=SIDE_NAMES)
A.add('krypta_okreznicy', 'Krypta jelitowa okrężnicy', {'D': D_crypt_front, 'Dt': back['krypta_D']}, '#00a8a8', ['krypta okrężnicy', 'krypty okrężnicy', 'krypty jelitowe okrężnicy'], parents=['Krypta jelitowa'], region='struktury', group='Okrężnica', side_names=SIDE_NAMES)
A.add('enterocyt', 'Enterocyt', {'Dt': back['enterocyt']}, '#e17055', ['komórka wchłaniająca', 'enterocyty', 'kolonocyt'], region='komorki', group='Okrężnica', side_names=SIDE_NAMES)
A.add('k_kubkowa', 'Komórka kubkowa', {'Dt': back['k_kubkowa']}, '#81ecec', ['komórki kubkowe', 'komórka kubkowa okrężnicy'], region='komorki', group='Okrężnica', side_names=SIDE_NAMES)
# odcinki – pierścienie-etykiety pod każdym piętrem (klikalne)
for code, tname, _ in TIERS:
    ti = tier_info[code]
    ring = sector(R0 - 0.002, ti['rout'] + 0.003, ti['y0'] - 0.0035, ti['y0'] - 0.0005, np.radians(28))
    A.add('odc_' + code, tname, {code: ring}, '#9aa5b1', [f'odcinek {code}', f'{tname} (odcinek {code})'] + (['ściana przełyku'] if code == 'A' else []),
          region='odcinki', group='Odcinki', info=f'Odcinek {code} modelu (pierścień pod piętrem).')
A.context(cyl([0, tier_info['D']['y0'] - 0.012, 0], [0, tier_info['D']['y0'] - 0.004, 0], 0.11, 64), '#5d6d7e')   # podstawa
A.export()

# =====================================================================================
# B. PIERŚCIEŃ LIMFATYCZNY GARDŁA (Waldeyera) – widok od przodu, jak na schemacie
# =====================================================================================
B = Sys('pierscien')
def pad(c, r, n, spread, rough=0.25, sub=2):
    ms = [ell(c, r, sub)]
    for _ in range(n): ms.append(ell(np.asarray(c) + rng.normal(0, 1, 3)*spread, np.asarray(r)*rng.uniform(0.25, 0.4), 1))
    return cat(ms)
ph = cyl([0, -0.06, -0.012], [0, 0.07, -0.012], 0.045, 48); ph = ph.slice_plane([0, 0, -0.012], [0, 0, -1], cap=False)   # tylna połowa gardła
B.context(ph, '#e9b7a9', glass=True)
B.context(trimesh.creation.torus(0.040, 0.0012, 64, 8).apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0])).apply_translation([0, 0.005, -0.004]), '#ffffff')   # pierścień (linia)
tongue = ell([0, -0.056, 0.01], [0.030, 0.012, 0.03], 3); B.context(tongue, '#d9827a')
palate = ell([0, 0.032, 0.02], [0.034, 0.004, 0.03], 3); B.context(palate, '#e6a199', glass=True)
uvula = ell([0, 0.018, -0.002], [0.004, 0.009, 0.004], 2); B.context(uvula, '#e6a199')
for s in (-1, 1):
    B.context(trimesh.creation.torus(0.0065, 0.0022, 24, 10).apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [0, 1, 0])).apply_translation([s*0.040, 0.042, -0.006]), '#e9a89c')   # wał trąbkowy
    for (p0, p1, p2) in (([s*0.006, 0.026, 0.008], [s*0.026, 0.020, 0.008], [s*0.024, -0.034, 0.006]),      # łuk podniebienno-językowy
                         ([s*0.006, 0.024, -0.006], [s*0.036, 0.018, -0.012], [s*0.036, -0.034, -0.014])):  # łuk podniebienno-gardłowy
        pts = [(1-t)**2*np.array(p0) + 2*(1-t)*t*np.array(p1) + t**2*np.array(p2) for t in np.linspace(0, 1, 14)]
        B.context(cat([tube(pts[i], pts[i+1], 0.0016, 8) for i in range(13)]), '#e7a59a')
folds = [tube([x, 0.066, -0.035], [x*1.05, 0.052, -0.040], 0.0042) for x in np.linspace(-0.016, 0.016, 6)]
B.add('m_gardlowe', 'Migdałki gardłowe', {'C': cat(folds + [ell([0, 0.060, -0.038], [0.022, 0.009, 0.006], 2)])}, '#e67e22',
      ['migdałek gardłowy', 'migdał gardłowy', 'trzeci migdałek'], group='Migdałki')
B.add('m_trabkowe', 'Migdałki trąbkowe', {'L': pad([0.037, 0.034, -0.012], [0.006, 0.007, 0.005], 6, 0.003), 'R': pad([-0.037, 0.034, -0.012], [0.006, 0.007, 0.005], 6, 0.003)}, '#9b59b6',
      ['migdałek trąbkowy', 'migdał trąbkowy'], group='Migdałki')
def palat(s):
    m = ell([s*0.030, -0.003, -0.004], [0.0075, 0.014, 0.008], 3)
    pits_ = [cyl(np.array([s*0.0225, -0.003 + dy, -0.004 + dz]), np.array([s*0.0205, -0.003 + dy, -0.004 + dz]), 0.0011, 8) for dy, dz in rng.uniform(-0.008, 0.008, (7, 2))]
    return cat([m] + pits_)
B.add('m_podniebienne', 'Migdałki podniebienne', {'L': palat(1), 'R': palat(-1)}, '#e74c3c', ['migdałek podniebienny', 'migdał podniebienny'], group='Migdałki')
lt = [ell([x, -0.040 + 0.002*np.cos(x*200), z], [0.0045, 0.0028, 0.0045], 2) for x in np.linspace(-0.024, 0.024, 8) for z in np.linspace(-0.008, 0.008, 4)]
B.add('m_jezykowe', 'Migdałki językowe', {'C': cat([m.apply_translation(rng.normal(0, 0.001, 3)) for m in lt])}, '#27ae60',
      ['migdałek językowy', 'migdał językowy'], group='Migdałki')
B.export()

# =====================================================================================
# C. GRZBIET JĘZYKA I BRODAWKI
# =====================================================================================
G = Sys('grzbiet')
L0, L1 = -0.060, 0.055            # z: nasada (tył) … koniuszek (przód)
def hw(v):                         # połowa szerokości wzdłuż długości v∈[0,1] (0 = tył)
    return 0.031*np.sqrt(np.clip(1 - ((v - 0.42)/0.58)**2, 0, 1))**0.75 * np.clip(v/0.05, 0, 1)**0.5
def ytop(u, v): return 0.019*(np.clip(1 - u**2, 0, 1))**0.45*(0.6 + 0.4*np.sin(np.pi*np.clip(v, 0, 1))**0.5)*np.clip(1.15 - v, 0, 1)**0.3
def surf(x, z):
    v = (z - L0)/(L1 - L0); w = max(hw(v), 1e-6); u = np.clip(x/w, -1, 1); return ytop(u, v)
def snorm(x, z, e=1e-4):
    gx = (surf(x + e, z) - surf(x - e, z))/(2*e); gz = (surf(x, z + e) - surf(x, z - e))/(2*e); n = np.array([-gx, 1, -gz]); return n/np.linalg.norm(n)
NU, NV = 90, 140
us = np.linspace(-1, 1, NU); vs = np.linspace(0, 1, NV)
def grid(top=True):
    Vv = []
    for v in vs:
        for u in us:
            x = u*hw(v); z = L0 + v*(L1 - L0)
            y = ytop(u, v) if top else -0.012*(np.clip(1 - u**2, 0, 1))**0.5*np.clip(np.sin(np.pi*v), 0, 1)**0.4
            Vv.append([x, y, z])
    return np.array(Vv)
F = []
for j in range(NV - 1):
    for i in range(NU - 1):
        a = j*NU + i; F += [[a, a + NU, a + 1], [a + 1, a + NU, a + NU + 1]]
F = np.array(F)
top = trimesh.Trimesh(grid(True), F[:, ::-1], process=False)
bot = trimesh.Trimesh(grid(False), F, process=False)
APEX = np.array([0.0, -0.014]); ARM = np.array([0.026, 0.006])     # bruzda graniczna: wierzchołek (tył, pośrodku) i końce ramion
def vline(x): return APEX[1] + abs(x)/ARM[0]*(ARM[1] - APEX[1])
fc = top.triangles_center
body_mask = fc[:, 2] > np.array([vline(x) for x in fc[:, 0]])
body = top.submesh([np.where(body_mask)[0]], append=True); root = top.submesh([np.where(~body_mask)[0]], append=True)
G.context(bot, '#c96f69')
def onS(x, z, h=0.0): return np.array([x, surf(x, z) + h, z])
G.add('trzon', 'Trzon języka', {'C': body}, '#e08a80', ['trzon', 'grzbiet trzonu języka', 'część przedbruzdowa języka'], group='Język')
# migdałek językowy: powierzchnia nasady + grudki chłonne
foll = [root]
for _ in range(70):
    z = rng.uniform(L0 + 0.006, APEX[1] - 0.002); x = rng.uniform(-1, 1)*hw((z - L0)/(L1 - L0))*0.8
    if z > vline(x) - 0.003: continue
    foll.append(ell(onS(x, z, 0.0004), [0.0032, 0.0018, 0.0032], 2))
G.add('migdalek_jezykowy', 'Migdałek językowy', {'C': cat(foll)}, '#b85c8a', ['migdał językowy', 'migdałki językowe'], group='Nasada języka')
# bruzda graniczna (V)
pts = [np.array([x, 0, vline(x)]) for x in np.linspace(-ARM[0], ARM[0], 41)]
G.add('bruzda_graniczna', 'Bruzda graniczna', {'C': cat([tube(onS(pts[i][0], pts[i][2], 0.0002), onS(pts[i+1][0], pts[i+1][2], 0.0002), 0.0011, 8) for i in range(40) if abs(pts[i][0]) > 0.0025 or abs(pts[i+1][0]) > 0.0025])},
      '#5b2333', ['bruzda graniczna języka', 'bruzda końcowa'], group='Grzbiet języka')
G.add('otwor_slepy', 'Otwór ślepy', {'C': cat([cyl(onS(0, APEX[1], -0.0008), onS(0, APEX[1], 0.0007), 0.0026, 20),
      trimesh.creation.torus(0.0028, 0.0007, 24, 8).apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0])).apply_translation(onS(0, APEX[1], 0.0006))])},
      '#2d1320', ['otwór ślepy języka'], group='Grzbiet języka')
G.add('bruzda_posrodkowa', 'Bruzda pośrodkowa', {'C': cat([tube(onS(0, z, 0.0001), onS(0, z + 0.004, 0.0001), 0.0009, 8) for z in np.arange(APEX[1] + 0.009, L1 - 0.012, 0.004)])},
      '#6b2a3a', ['bruzda pośrodkowa języka', 'bruzda środkowa języka'], group='Grzbiet języka')
cv = []
for x in np.linspace(-0.020, 0.020, 9):
    z = vline(x) + 0.0055; c = onS(x, z)
    cv.append(cyl(c - [0, 0.0006, 0], c + [0, 0.0016, 0], 0.0024, 20))
    cv.append(trimesh.creation.torus(0.0034, 0.0006, 24, 8).apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [1, 0, 0])).apply_translation(c + [0, 0.0005, 0]))
G.add('br_okolone', 'Brodawki okolone języka', {'C': cat(cv)}, '#f39c12', ['brodawki okolone', 'brodawka okolona'], group='Brodawki')
lf = {}
for side, s in (('L', 1), ('R', -1)):
    fl = []
    for k, z in enumerate(np.linspace(-0.004, 0.012, 6)):
        v = (z - L0)/(L1 - L0); x = s*hw(v)*0.97
        fl.append(tube([x, 0.0005, z], [x, 0.0095*(1 - 0.0*k), z + 0.0008], 0.0010, 8))
    lf[side] = cat(fl)
G.add('br_lisciaste', 'Brodawki liściaste języka', lf, '#c0392b', ['brodawki liściaste', 'brodawka liściasta'], group='Brodawki')
gz = []
for _ in range(95):
    z = rng.uniform(vline(0) + 0.012, L1 - 0.003); v = (z - L0)/(L1 - L0)
    u = np.sign(rng.uniform(-1, 1))*rng.uniform(0.15, 0.95)**0.6
    x = u*hw(v)
    if z < vline(x) + 0.008: continue
    c = onS(x, z); n = snorm(x, z)
    gz.append(cyl(c - n*0.0003, c + n*0.0012, 0.0006, 8)); gz.append(ell(c + n*0.0016, [0.0015, 0.0009, 0.0015], 1))
G.add('br_grzybowate', 'Brodawki grzybowate', {'C': cat(gz)}, '#e0245e', ['brodawki grzybowate języka', 'brodawka grzybowata'], group='Brodawki')
nt = []; cone = trimesh.creation.cone(radius=0.00055, height=0.0016, sections=5)
for _ in range(1500):
    z = rng.uniform(vline(0) + 0.010, L1 - 0.002); v = (z - L0)/(L1 - L0); x = rng.uniform(-0.88, 0.88)*hw(v)
    if z < vline(x) + 0.008: continue
    c = onS(x, z, -0.0002); n = snorm(x, z); M = trimesh.geometry.align_vectors([0, 0, 1], n); M[:3, 3] = c
    nt.append(cone.copy().apply_transform(M))
G.add('br_nitkowate', 'Brodawki nitkowate', {'C': cat(nt)}, '#f6e7e1', ['brodawki nitkowate języka', 'brodawka nitkowata'], group='Brodawki')
pal = {}
for side, s in (('L', 1), ('R', -1)):
    m = ell([s*0.034, 0.006, -0.040], [0.006, 0.011, 0.009], 3)
    pal[side] = cat([m] + [cyl([s*0.0285, 0.006 + dy, -0.040 + dz], [s*0.0270, 0.006 + dy, -0.040 + dz], 0.0010, 8) for dy, dz in rng.uniform(-0.006, 0.006, (6, 2))])
G.add('migdalek_podniebienny', 'Migdałek podniebienny', {'L': pal['L'], 'R': pal['R']}, '#e74c3c', ['migdałki podniebienne', 'migdał podniebienny'], group='Nasada języka')
# nagłośnia – liść z tyłu, uniesiony
th = np.linspace(0, np.pi, 40); prof = np.c_[0.016*np.sin(th)**0.8*np.r_[np.ones(20), np.linspace(1, 0.55, 20)], 0.028*(1 - np.cos(th))/2]
Vv = []; Fe = []
for i, (w, h) in enumerate(prof):
    for j, u in enumerate(np.linspace(-1, 1, 21)):
        x = u*w; y = 0.002 + h; z = L0 - 0.010 - 0.006*h/0.028 - 0.004*(1 - u**2)*(h/0.028)
        Vv.append([x, y, z])
for i in range(len(prof) - 1):
    for j in range(20):
        a = i*21 + j; Fe += [[a, a + 1, a + 21], [a + 1, a + 22, a + 21]]
leaf = trimesh.Trimesh(np.array(Vv), np.array(Fe)); leaf2 = leaf.copy(); leaf2.vertices[:, 2] -= 0.002; leaf2.invert()
G.add('naglosnia', 'Nagłośnia', {'C': cat([leaf, leaf2])}, '#f5d6a0', ['chrząstka nagłośniowa'], group='Nasada języka')
G.export()
