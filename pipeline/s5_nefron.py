# C. Nefron i ciałko nerkowe – model schematyczny wzorowany na modelu 3B Scientific K13 (strefy A–F).
# Strefa A = przekrój nerki (z s5_nerka.build_kidney, pomniejszony). Strefy B–F budowane proceduralnie.
# Wpisy o tej samej nazwie w kilku strefach to jeden wpis z kilkoma „stronami” (litera strefy).
from lib5 import *
from s5_nerka import build_kidney, ENT as KENT
from shapely.geometry import box as sbox, Point
rng = np.random.default_rng(5)
E = {}            # id -> dict(name, color, syn, parents, info, approx, group, meshes{side: [m]})
def put(id, side, m, name=None, color=None, syn=(), parents=(), info='', approx=False, group=''):
    if m is None: return
    e = E.setdefault(id, dict(name=name, color=color, syn=list(syn), parents=list(parents), info=info, approx=approx, group=group, meshes={}))
    if name and not e['name']: e['name'] = name
    e['meshes'].setdefault(side, []).append(m)
CTX = []
def ctx(m, c, glass=False): CTX.append((m, c, glass))
OFF = {'A': -0.33, 'B': -0.205, 'C': -0.09, 'D': 0.035, 'E': 0.155, 'F': 0.285}
def at(side, m, dy=0.0):
    m = m.copy(); m.vertices += [OFF[side], dy, 0]; return m
def block(x0, x1, y0, y1, d=0.03, z1=0.0): return trimesh.creation.box(extents=[x1 - x0, y1 - y0, d], transform=trimesh.transformations.translation_matrix([(x0 + x1) / 2, (y0 + y1) / 2, z1 - d / 2]))
def poly_block(poly, d=0.03, z1=0.0):
    m = extrude_polygon(poly, d); m.vertices[:, 2] += z1 - d; return m
def coil(c, R, t0, t1, n=9, wob=0.35, z=0.0, seed=0):
    r = np.random.default_rng(seed); ts = np.linspace(t0, t1, n * 3)
    pts = [[c[0] + R * (1 + wob * np.sin(5 * t + r.uniform(0, 1))) * np.cos(t), c[1] + R * (1 + wob * np.cos(4 * t)) * np.sin(t), z + 0.4 * R * wob * np.sin(3 * t)] for t in ts]
    return pts
def T(pts, r, sec=10, n=6): return sweep(pts, r, sec, n=n)
# kolory jak w modelu K13
COL = dict(prox='#d8d2c6', thin='#a9bf6e', dist='#e6b13a', conn='#f0d27a', coll='#f6f2ea', art='#d23a2f', vein='#3b63c4', glom='#c8463a',
           bow='#e2bd62', cap='#a8456a', vr='#b04050')
# ============ A: przekrój nerki (pomniejszony) ============
kp = build_kidney()
SA = 0.62
for id, nm, col, syn, g in KENT:
    m = kp[id].copy(); m.vertices *= SA; m.vertices[:, 1] += 0.06
    put('A_' + id if False else id, 'A', at('A', m), nm, col, syn, approx=id in ('promienie', 'slup', 'zatoka'), group='Strefa A – nerka')
# ============ B: kora i rdzeń ============
w, H = 0.07, 0.105
put('piramidy', 'B', at('B', block(-w / 2, w / 2, 0.0, 0.048)))
put('kora', 'B', at('B', block(-w / 2, w / 2, 0.048, H, d=0.028, z1=-0.002)))
rays = []; lab = sbox(-w / 2, 0.048, w / 2, H - 0.002)
for x in (-0.022, 0.0, 0.022):
    r = sbox(x - 0.0035, 0.048, x + 0.0035, H - 0.006); rays.append(r); lab = lab.difference(r)
    # promień rdzeniowy przechodzi w rdzeń – prążki w rdzeniu
put('promienie', 'B', at('B', cat([poly_block(r, 0.0024, 0.0004) for r in rays])))
put('labirynt', 'B', at('B', poly_block(lab, 0.002, 0.0)), 'Labirynt korowy (labirynt nerkowy)', '#c96a58', ['labirynt korowy', 'labirynt nerkowy', 'labirynt kory nerki'], approx=True)
cs = []
for x in (-0.033, -0.011, 0.011, 0.033):
    for y in (0.058, 0.072, 0.086, 0.099):
        if abs(x) > 0.031 and y > 0.095: continue
        cs.append(ell([x + rng.uniform(-0.002, 0.002), y + rng.uniform(-0.002, 0.002), 0.0004], [0.0028] * 3, 2))
put('cialko', 'B', at('B', cat(cs)), 'Ciałko nerkowe', '#c0392b', ['ciałka nerkowe', 'ciałko nerkowe Malpighiego', 'ciałko Malpighiego'])
# prążki rdzenia (ciemniejsze pasma – tło)
ctx(at('B', cat([block(x - 0.0012, x + 0.0012, 0.002, 0.047, d=0.001, z1=0.0006) for x in np.linspace(-0.03, 0.03, 13)])), '#7c2723')
# ============ C: płat nerki z nefronami ============
H = 0.13; yb = 0.08
lobe_med = Polygon([(-0.038, yb), (0.038, yb), (0.016, 0.018), (0.008, 0.004), (0.0, 0.0), (-0.008, 0.004), (-0.016, 0.018)]).buffer(0.003).buffer(-0.003)
lobe_cor = sbox(-0.04, yb, 0.04, H).buffer(0.002).buffer(-0.002)
put('piramidy', 'C', at('C', poly_block(lobe_med)))
put('kora', 'C', at('C', poly_block(lobe_cor)))
z = 0.0012
# naczynia łukowate i międzyzrazikowe
put('t_lukowata', 'C', at('C', T([[-0.04, yb + 0.002, z], [0.0, yb + 0.0035, z], [0.04, yb + 0.002, z]], 0.0021)), 'Tętnica łukowata', COL['art'], ['tętnice łukowate'])
put('z_lukowata', 'C', at('C', T([[-0.04, yb - 0.0035, z], [0.0, yb - 0.002, z], [0.04, yb - 0.0035, z]], 0.0024)), 'Żyła łukowata', COL['vein'], ['żyły łukowate'])
for x in (-0.03, 0.032):
    put('t_miedzyzrazikowa', 'C', at('C', T([[x, yb + 0.003, z], [x + 0.001, yb + 0.025, z], [x - 0.001, H - 0.004, z]], 0.0013)), 'Tętnica międzyzrazikowa', COL['art'], ['tętnice międzyzrazikowe'])
    put('z_miedzyzrazikowa', 'C', at('C', T([[x + 0.004, yb - 0.002, z], [x + 0.005, yb + 0.025, z], [x + 0.003, H - 0.004, z]], 0.0015)), 'Żyła międzyzrazikowa', COL['vein'], ['żyły międzyzrazikowe'])
# nefrony: (x ciałka, y ciałka, dno pętli)
NEPH = [(-0.016, 0.118, 0.062), (-0.003, 0.100, 0.035), (-0.020, 0.087, 0.014)]
cd_x = 0.020
for i, (cx, cy, yl) in enumerate(NEPH):
    big = i == 1
    if big:
        put('torebka_bowmana', 'C', at('C', ell([cx, cy, z], [0.0042] * 3, 3)), 'Torebka Bowmana', COL['bow'], ['torebka kłębuszka', 'torebka kłębuszka nerkowego', 'torebka Bowmana-Szumlańskiego'])
        put('klebuszek', 'C', at('C', ell([cx, cy, z + 0.0022], [0.0030, 0.0030, 0.0026], 3)), 'Kłębuszek nerkowy', COL['glom'], ['kłębuszek', 'kłębek naczyniowy', 'sieć naczyń włosowatych kłębuszka'])
    else:
        put('cialko', 'C', at('C', ell([cx, cy, z], [0.0036] * 3, 3)))
    pc = coil([cx - 0.006, cy - 0.004, z], 0.0045, 0.4, 5.6, n=8, seed=i)
    pc = [[cx - 0.002, cy - 0.0035, z]] + pc + [[cx - 0.010, cy - 0.012, z]]
    ps = [[cx - 0.010, cy - 0.012, z], [cx - 0.010, yl + 0.012, z]]
    th = [[cx - 0.010, yl + 0.012, z], [cx - 0.009, yl + 0.002, z], [cx - 0.006, yl - 0.002, z], [cx - 0.003, yl + 0.002, z], [cx - 0.002, yl + 0.010, z]]
    ds = [[cx - 0.002, yl + 0.010, z], [cx - 0.001, cy - 0.006, z]]
    dc = [[cx - 0.001, cy - 0.006, z]] + coil([cx + 0.006, cy - 0.003, z], 0.0040, 3.6, 8.6, n=7, seed=10 + i)
    cn = [dc[-1], [cd_x - 0.004, cy - 0.008, z], [cd_x, cy - 0.014, z]]
    put('k_blizszy', 'C', at('C', cat([T(pc, 0.0016), T(ps, 0.0016, n=2)])), 'Kanalik bliższy', COL['prox'], ['kanalik proksymalny', 'cewka bliższa', 'kanaliki bliższe'])
    put('odcinek_cienki', 'C', at('C', T(th, 0.0010)), 'Odcinek cienki kanalika', COL['thin'], ['odcinek cienki', 'odcinek cienki pętli nefronu', 'cienka część pętli Henlego', 'kanalik cienki'],
        parents=['Pętla nefronu (Henlego)'], info='Część pętli nefronu (Henlego): kanalik prosty bliższy → odcinek cienki (ramię zstępujące i wstępujące) → kanalik prosty dalszy.')
    put('k_dalszy', 'C', at('C', cat([T(ds, 0.0014, n=2), T(dc, 0.0014)])), 'Kanalik dalszy', COL['dist'], ['kanalik dystalny', 'cewka dalsza', 'kanaliki dalsze'])
    put('k_laczacy', 'C', at('C', T(cn, 0.0013, n=4)), 'Kanalik łączący', COL['conn'], ['kanaliki łączące', 'odcinek łączący'])
put('k_zbiorcze', 'C', at('C', T([[cd_x, H - 0.006, z], [cd_x, 0.06, z], [0.012, 0.03, z], [0.003, 0.012, z]], 0.0019)), 'Kanaliki zbiorcze', COL['coll'], ['kanalik zbiorczy', 'cewki zbiorcze', 'kanaliki zbierające'])
put('przewod_brodawkowy', 'C', at('C', T([[0.003, 0.012, z], [0.0, 0.0, z]], 0.0024, n=3)), 'Przewód brodawkowy', '#fbf8f0', ['przewody brodawkowe', 'przewód Belliniego'])
vr = []
for k, x in enumerate((-0.026, -0.022, -0.012, -0.008)):
    y0 = yb - 0.004; y1 = 0.03 + 0.008 * k
    vr.append(T([[x, y0, z], [x + 0.0005, y1, z], [x + 0.002, y1 - 0.003, z], [x + 0.0035, y1, z], [x + 0.004, y0, z]], 0.0008, n=4))
put('naczynia_proste', 'C', at('C', cat(vr)), 'Naczynia proste', COL['vr'], ['naczynia proste rdzenia', 'vasa recta'])
# ============ D: nefron ============
ctx(at('D', block(-0.04, 0.04, 0.0, 0.065)), '#c98a7c'); ctx(at('D', block(-0.04, 0.04, 0.065, 0.13)), '#e3b2a4')
z = 0.0018; cx, cy = -0.012, 0.112
put('cialko', 'D', at('D', ell([cx, cy, z], [0.0058] * 3, 3)))
pc = [[cx - 0.004, cy - 0.005, z]] + coil([cx - 0.011, cy - 0.010, z], 0.0068, 0.5, 6.2, n=10, seed=3) + [[-0.020, 0.082, z]]
put('k_kretty_blizszy', 'D', at('D', T(pc, 0.0024)), 'Kanalik kręty bliższy', COL['prox'], ['część kręta kanalika bliższego', 'kanalik proksymalny kręty', 'cewka kręta bliższa', 'kanalik kręty I rzędu'])
put('k_prosty_blizszy', 'D', at('D', T([[-0.020, 0.082, z], [-0.019, 0.046, z]], 0.0024, n=2)), 'Kanalik prosty bliższy', COL['prox'], ['część prosta kanalika bliższego', 'gruba część zstępująca pętli nefronu'],
    parents=['Ramię zstępujące pętli nefronu', 'Pętla nefronu (Henlego)'], info='Ramię zstępujące pętli nefronu (Henlego) tworzą kanalik prosty bliższy i zstępująca część odcinka cienkiego.')
put('odcinek_cienki', 'D', at('D', T([[-0.019, 0.046, z], [-0.018, 0.016, z], [-0.012, 0.008, z], [-0.006, 0.016, z], [-0.005, 0.034, z]], 0.0013)))
put('k_prosty_dalszy', 'D', at('D', T([[-0.005, 0.034, z], [-0.004, 0.090, z]], 0.0022, n=2)), 'Kanalik prosty dalszy', COL['dist'], ['część prosta kanalika dalszego', 'gruba część wstępująca pętli nefronu'],
    parents=['Ramię wstępujące pętli nefronu', 'Pętla nefronu (Henlego)'], info='Ramię wstępujące pętli nefronu (Henlego) tworzą wstępująca część odcinka cienkiego i kanalik prosty dalszy.')
dc = [[-0.004, 0.090, z], [-0.006, cy - 0.008, z]] + coil([cx + 0.012, cy - 0.006, z], 0.0060, 3.4, 8.8, n=9, seed=7)
put('k_kretty_dalszy', 'D', at('D', T(dc, 0.0022)), 'Kanalik kręty dalszy', COL['dist'], ['część kręta kanalika dalszego', 'kanalik dystalny kręty', 'cewka kręta dalsza', 'kanalik kręty II rzędu'])
put('k_laczacy', 'D', at('D', T([dc[-1], [0.020, 0.100, z], [0.026, 0.094, z]], 0.0020, n=4)))
put('k_zbiorcze', 'D', at('D', T([[0.026, 0.126, z], [0.026, 0.004, z]], 0.0028, n=2)))
put('t_lukowata', 'D', at('D', T([[-0.04, 0.067, z], [0.04, 0.067, z]], 0.0026, n=2)))
put('z_lukowata', 'D', at('D', T([[-0.04, 0.061, z], [0.04, 0.061, z]], 0.0030, n=2)))
put('t_miedzyzrazikowa', 'D', at('D', T([[-0.032, 0.067, z], [-0.031, 0.10, z], [-0.026, 0.125, z]], 0.0017)))
put('z_miedzyzrazikowa', 'D', at('D', T([[-0.036, 0.061, z], [-0.036, 0.10, z], [-0.032, 0.126, z]], 0.0019)))
# naczynia włosowate okołokanalikowe: siateczka wokół kanalików
cap = []
for k in range(26):
    a = rng.uniform(-0.034, 0.016); b = rng.uniform(0.075, 0.125)
    p0 = [a, b, z + 0.0026]; p1 = [a + rng.uniform(-0.01, 0.01), b + rng.uniform(-0.008, 0.008), z + 0.0026]; p2 = [p1[0] + rng.uniform(-0.008, 0.008), p1[1] + rng.uniform(-0.008, 0.008), z + 0.0022]
    cap.append(T([p0, p1, p2], 0.00045, sec=6, n=4))
for x in (-0.016, -0.008):
    cap.append(T([[x, 0.058, z + 0.0025], [x + 0.001, 0.02, z + 0.0025], [x + 0.004, 0.012, z + 0.0025], [x + 0.006, 0.02, z + 0.0025], [x + 0.006, 0.058, z + 0.0025]], 0.0005, sec=6, n=4))
put('naczynia_wlosowate', 'D', at('D', cat(cap)), 'Naczynia włosowate', COL['cap'], ['naczynia włosowate okołokanalikowe', 'sieć naczyń włosowatych', 'kapilary'])
# ============ E: ciałko nerkowe i kanaliki (3 przekroje) ============
ctx(at('E', block(-0.04, 0.045, 0.0, 0.13)), '#e2b3a6')
z = 0.002; cx, cy = -0.004, 0.106
bow = ell([cx, cy, z], [0.0085] * 3, 3); bow = slice_keep(bow, [0, 0, z + 0.001], [0, 0, -1])
put('torebka_bowmana', 'E', at('E', bow))
glo = [T([[cx + 0.004 * np.cos(t), cy + 0.004 * np.sin(t), z + 0.002], [cx + 0.0055 * np.cos(t + 0.6), cy + 0.0055 * np.sin(t + 0.6), z + 0.003], [cx + 0.002 * np.cos(t + 1.3), cy + 0.002 * np.sin(t + 1.3), z + 0.004]], 0.0011, sec=8, n=4) for t in np.linspace(0, 2 * np.pi, 9)[:-1]]
put('klebuszek', 'E', at('E', cat(glo)))
put('t_doprowadzajaca', 'E', at('E', T([[-0.040, 0.124, z + 0.002], [-0.015, 0.121, z + 0.002], [cx - 0.002, cy + 0.006, z + 0.003]], 0.0019)), 'Tętniczka doprowadzająca', COL['art'], ['naczynie doprowadzające', 'tętniczka doprowadzająca kłębuszka'])
put('t_odprowadzajaca', 'E', at('E', T([[cx + 0.002, cy + 0.006, z + 0.003], [0.012, 0.122, z + 0.002], [0.045, 0.125, z + 0.002]], 0.0016)), 'Tętniczka odprowadzająca', COL['art'], ['naczynie odprowadzające', 'tętniczka odprowadzająca kłębuszka'])
pc = [[cx, cy - 0.008, z]] + coil([cx - 0.014, cy - 0.004, z], 0.0075, -1.0, 5.0, n=10, seed=21) + [[-0.016, 0.084, z]]
put('k_kretty_blizszy', 'E', at('E', T(pc, 0.0026)))
put('k_prosty_blizszy', 'E', at('E', T([[-0.016, 0.084, z], [-0.012, 0.052, z]], 0.0026, n=2)))
put('odcinek_cienki', 'E', at('E', T([[-0.012, 0.052, z], [-0.011, 0.012, z], [-0.007, 0.006, z], [-0.003, 0.012, z], [-0.002, 0.040, z]], 0.0013)))
put('k_prosty_dalszy', 'E', at('E', T([[-0.002, 0.040, z], [0.000, 0.088, z]], 0.0024, n=2)))
dc = [[0.000, 0.088, z], [cx + 0.008, cy - 0.006, z]] + coil([cx + 0.016, cy - 0.006, z], 0.0068, 3.6, 8.4, n=8, seed=23)
put('k_kretty_dalszy', 'E', at('E', T(dc, 0.0024)))
# trzy przekroje kanalików (krążki po prawej): bliższy (z rąbkiem), cienki, dalszy
def disc_ring(c, r0, r1, n_cells, col_entry, side='E', bb=True, brush=False):
    ring = Point(0, 0).buffer(r1, 64).difference(Point(0, 0).buffer(r0, 64))
    m = poly_block(ring, 0.004, 0.003); m.vertices[:, :2] += c[:2]
    put(col_entry, side, at('E', m))
    # jądra komórek
    nuc = [ell([c[0] + (r0 + r1) / 2 * np.cos(t), c[1] + (r0 + r1) / 2 * np.sin(t), 0.0034], [0.0007] * 3, 1) for t in np.linspace(0, 2 * np.pi, n_cells + 1)[:-1]]
    ctx(at('E', cat(nuc)), '#6b3f8f')
    if bb:
        b = poly_block(Point(0, 0).buffer(r1 + 0.0006, 64).difference(Point(0, 0).buffer(r1, 64)), 0.0042, 0.0032); b.vertices[:, :2] += c[:2]
        put('blona_podstawna', 'E', at('E', b), 'Błona podstawna', '#f3e9c8', ['błona podstawna kanalika', 'błona podstawna nabłonka'])
    if brush:
        bru = poly_block(Point(0, 0).buffer(r0, 64).difference(Point(0, 0).buffer(r0 - 0.0009, 64)), 0.0040, 0.0034); bru.vertices[:, :2] += c[:2]
        put('rabek', 'E', at('E', bru), 'Rąbek szczoteczkowy', '#f6d6e0', ['rąbek szczoteczkowy kanalika bliższego', 'mikrokosmki', 'brzeżek szczoteczkowy'])
    ctx(at('E', ell([c[0], c[1], 0.0], [r1 + 0.0015, r1 + 0.0015, 0.0015], 2)), '#d9c7b2')
disc_ring([0.030, 0.078], 0.0034, 0.0078, 12, 'k_prosty_blizszy', brush=True)
disc_ring([0.030, 0.050], 0.0040, 0.0058, 9, 'odcinek_cienki')
disc_ring([0.030, 0.022], 0.0045, 0.0076, 12, 'k_prosty_dalszy')
for y in (0.078, 0.050, 0.022):     # linie łączące przekroje z kanalikami
    ctx(at('E', T([[0.005 if y != 0.078 else -0.010, y, z], [0.022, y, z]], 0.0003, sec=6, n=2)), '#8a6d5a')
# ============ F: budowa ciałka nerkowego ============
c = np.array([0.0, 0.055, 0.0]); R = 0.036
ctx(at('F', poly_block(sbox(-0.05, 0.0, 0.05, 0.12).difference(Point(0, 0.055).buffer(R - 0.0005, 64)), d=0.03, z1=-0.0005)), '#e3b5a8')
outer = ell(c, [R, R, R * 0.6], 4); inner = ell(c, [R - 0.0055, R - 0.0055, R * 0.6 - 0.0055], 4); inner.invert()
caps_m = slice_keep(cat([outer, inner]), [0, 0, 0.0], [0, 0, -1])
put('torebka_bowmana', 'F', at('F', caps_m))
# kłębuszek: pętle naczyń włosowatych
loops = []
for k in range(34):
    d0 = rng.normal(size=3); d0[2] = abs(d0[2]) * 0.5; d0 /= np.linalg.norm(d0)
    pts = [c + [0, 0.018, 0.004]]
    for j in range(5): pts.append(c + d0 * rng.uniform(0.008, 0.024) * np.array([1, 1, 0.6]) + rng.normal(size=3) * 0.003)
    pts.append(c + [0, 0.018, 0.004])
    loops.append(T(pts, 0.0019, sec=8, n=5))
glom = cat(loops); glom = slice_keep(glom, [0, 0, 0.012], [0, 0, -1])
put('klebuszek', 'F', at('F', glom))
pod = []
for k in range(70):
    m = loops[k % len(loops)]; p = m.vertices[rng.integers(len(m.vertices))]
    if p[2] > 0.011: continue
    pod.append(ell(p + (p - c) / (np.linalg.norm(p - c) + 1e-9) * 0.0012, [0.0016, 0.0013, 0.0011], 1))
put('podocyty', 'F', at('F', cat(pod)), 'Podocyty', '#f1ece1', ['podocyt', 'komórki podocytarne', 'blaszka trzewna torebki', 'komórki nabłonka trzewnego'])
put('t_doprowadzajaca', 'F', at('F', T([[-0.05, 0.112, 0.004], [-0.020, 0.104, 0.004], [-0.004, 0.084, 0.004], [0.0, 0.074, 0.004]], 0.0042)))
put('t_odprowadzajaca', 'F', at('F', T([[0.0, 0.074, 0.004], [0.006, 0.086, 0.004], [0.020, 0.104, 0.004], [0.05, 0.112, 0.004]], 0.0036)))
dt = T([[-0.05, 0.097, 0.0], [-0.02, 0.098, 0.002], [0.0, 0.097, 0.003], [0.02, 0.098, 0.002], [0.05, 0.097, 0.0]], 0.0055, sec=16)
dt = slice_keep(dt, [0, 0, 0.003], [0, 0, -1])
put('k_dalszy', 'F', at('F', dt))
put('plamka_gesta', 'F', at('F', T([[-0.007, 0.0915, 0.003], [0.007, 0.0915, 0.003]], 0.0022, n=3)), 'Plamka gęsta', '#d98f2b', ['macula densa', 'plamka gęsta kanalika dalszego'])
mes = [ell([rng.uniform(-0.006, 0.006), rng.uniform(0.084, 0.091), 0.004 + rng.uniform(-0.002, 0.002)], [0.0018, 0.0014, 0.0014], 1) for _ in range(9)]
put('mezangium_zewn', 'F', at('F', cat(mes)), 'Komórki mezangialne zewnątrzkłębuszkowe', '#9b6fb5', ['komórki mezangium zewnątrzkłębuszkowego', 'komórki Goormaghtigha', 'komórki mezangialne pozakłębuszkowe', 'komórki mezangialne'])
pt = T([[0.0, c[1] - R + 0.001, 0.0], [0.002, 0.010, 0.0], [0.0, -0.006, 0.0]], 0.0062, sec=16, n=4)
put('k_blizszy', 'F', at('F', pt))
ring = lambda y, r: T([[r * np.cos(t), y, r * 0.6 * np.sin(t) + 0.0] for t in np.linspace(0.15, np.pi - 0.15, 12)], 0.0011, sec=8, n=3)
put('biegun_naczyniowy', 'F', at('F', ring(c[1] + R - 0.002, 0.009)), 'Biegun naczyniowy', '#ff8f6b', ['biegun naczyniowy ciałka nerkowego'], approx=True,
    info='Miejsce, w którym do ciałka wchodzi tętniczka doprowadzająca i wychodzi tętniczka odprowadzająca.')
put('biegun_moczowy', 'F', at('F', ring(c[1] - R + 0.002, 0.0085)), 'Biegun moczowy', '#ffd36b', ['biegun moczowy ciałka nerkowego', 'biegun kanalikowy'], approx=True,
    info='Miejsce, w którym z torebki Bowmana odchodzi kanalik bliższy.')
# ---- podstawa ----
ctx(block(-0.40, 0.35, -0.012, 0.0, d=0.11, z1=0.05), '#f3f3f1')
# ---- eksport ----
FLAT = {'kora', 'piramidy', 'promienie', 'labirynt', 'slup', 'brodawka', 'zatoka', 'kielich_mniejszy', 'kielich_wiekszy', 'blona_podstawna', 'rabek'}
S = Sec('nefron', src='model schematyczny wzorowany na modelu 3B Scientific K13 (strefy A–F)', cap=7000)
REG = {}
for id, e in E.items():
    sides = {s: cat(ms) for s, ms in e['meshes'].items()}
    S.add(id, e['name'], sides, e['color'], e['syn'], parents=e['parents'], info=e['info'], approx=e['approx'], group=e['group'] or 'Struktury',
          side_names={k: f'strefa {k}' for k in 'ABCDEF'}, flat=id in FLAT)
for m, col, glass in CTX: S.context(m, col, glass, cap=20000, flat=True)
S.export(recenter=True)
