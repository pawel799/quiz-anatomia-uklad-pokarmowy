# J. Pęcherzyki płucne – model schematyczny (wg typowej ryciny: oskrzelik końcowy → oskrzeliki oddechowe → woreczki pęcherzykowe).
from lib5 import *
rng = np.random.default_rng(11)
def P(*a): return np.array(a, float)
def helix(a, b, r, turns, rr=0.0011):
    a, b = P(*a), P(*b); d = b - a; L = np.linalg.norm(d); u = d / L
    v1 = np.cross(u, [0, 0, 1.0]); v1 = v1 / np.linalg.norm(v1) if np.linalg.norm(v1) > 1e-6 else np.array([1.0, 0, 0]); v2 = np.cross(u, v1)
    t = np.linspace(0, 1, int(60 * turns)); ang = 2 * np.pi * turns * t
    pts = a + np.outer(t, d) + r * (np.outer(np.cos(ang), v1) + np.outer(np.sin(ang), v2))
    return sweep(pts, rr, sec=6, smooth=False)
# szkielet drzewa (metry)
TB = [P(0, 0.16, 0), P(0, 0.085, 0)]                       # oskrzelik końcowy
RB = {'l': [P(0, 0.085, 0), P(-0.03, 0.055, 0.005), P(-0.055, 0.03, 0.0)], 'r': [P(0, 0.085, 0), P(0.03, 0.055, -0.004), P(0.055, 0.03, 0.0)]}
ENDS = {'l1': P(-0.09, 0.0, 0.01), 'l2': P(-0.04, -0.03, 0.0), 'r1': P(0.04, -0.03, 0.0), 'r2': P(0.095, 0.005, -0.01)}
DUCT = {k: (RB['l'][-1] if k[0] == 'l' else RB['r'][-1], c) for k, c in ENDS.items()}
def sac_pts(c, n=13, R=0.024):
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    return [c + R * 0.62 * x for x in d] + [c]
SAC = {k: sac_pts(c) for k, c in ENDS.items()}
RA = 0.0135
def sac_mesh(k, open_front=False):
    ms = [ell(p, RA, 2) for p in SAC[k]]
    m = cat(ms)
    if open_front: m = cat([slice_keep(x, [0, 0, ENDS[k][2] + 0.004], [0, 0, -1]) for x in ms])
    return m
# oskrzeliki
term = sweep(np.array(TB), 0.011)
resp = cat([sweep(np.array(p), 0.0075) for p in RB.values()])
ducts = cat([sweep(np.array([a, (a + c) / 2 + rng.normal(size=3) * 0.004, c]), 0.006) for a, c in DUCT.values()])
# pęcherzyki na ścianach oskrzelików oddechowych + w otwartym woreczku
buds = []
for p in RB.values():
    for t in np.linspace(0.35, 0.95, 4):
        seg = p[1] if t < 0.5 else p[2]; q = p[0] + (seg - p[0]) * t if t < 0.5 else p[1] + (p[2] - p[1]) * (t - 0.5) * 2
        n = rng.normal(size=3); n[2] = abs(n[2]) + 0.4; n /= np.linalg.norm(n)
        buds.append(ell(q + n * 0.0075, 0.0055, 2))
alv_open = sac_mesh('r2', open_front=True)
# naczynia: gałęzie tętnicy płucnej (niebieskie, krew odtlenowana) i żyła płucna (czerwona)
def vessel(off, ends, r0, r1):
    trunk = [P(off, 0.17, -0.016), P(off, 0.09, -0.016)]
    out = [sweep(np.array(trunk), r0)]
    for k, c in ends.items():
        a = trunk[-1]; mid = (a + c) / 2 + P(0, 0, -0.012)
        out.append(sweep(np.array([a, mid, c + P(0, 0.006, -0.016)]), r1))
    return cat(out)
art = vessel(-0.016, ENDS, 0.006, 0.0034)
vein = vessel(0.018, {k: c + P(0.004, -0.004, 0) for k, c in ENDS.items()}, 0.0065, 0.0036)
# sploty naczyń włosowatych na woreczku l1 i l2: losowe łuki na powierzchni pęcherzyków
def capnet(k, nper=4):
    out = []
    for p in SAC[k][:-1]:
        for _ in range(nper):
            a = rng.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, rng.normal(size=3)); b /= np.linalg.norm(b)
            ang = np.linspace(0, rng.uniform(1.2, 2.4), 14)
            pts = p + RA * 1.04 * (np.outer(np.cos(ang), a) + np.outer(np.sin(ang), b))
            out.append(sweep(pts, 0.00055, sec=5, smooth=False))
    return cat(out)
caps = cat([capnet('l1', 8), capnet('l2', 6)])
# włókna sprężyste: faliste nici wokół woreczka r1
def elast(k, n=10):
    out = []
    for _ in range(n):
        a = rng.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, rng.normal(size=3)); b /= np.linalg.norm(b)
        ang = np.linspace(0, 2 * np.pi, 60); rad = 0.024 * 0.62 + RA * 1.02 + 0.0012 * np.sin(ang * 9)
        out.append(sweep(ENDS[k] + np.outer(rad * np.cos(ang), a) + np.outer(rad * np.sin(ang), b), 0.0005, sec=5, smooth=False))
    return cat(out)
elas = elast('r1')
# mięśniówka gładka: spiralne pasma na oskrzeliku końcowym i oddechowych
musc = cat([helix(TB[0], TB[1], 0.0118, 7, 0.0013)] + [helix(p[0], p[1], 0.0082, 3, 0.001) for p in RB.values()])
# makrofagi pęcherzykowe: drobne nieregularne komórki w otwartych pęcherzykach
mac = cat([ell(p + P(0, 0, -0.003) + rng.normal(size=3) * 0.003, [0.0028, 0.0022, 0.0022], 2) for p in SAC['r2'][:6]])
S = Sec('pecherzyki', src='Model schematyczny (opracowanie własne wg ryciny podręcznikowej)', cap=9000)
S.add('oskrzelik_koncowy', 'Oskrzelik końcowy', term, '#d7c2a6', ['oskrzelik terminalny'], region='drogi', group='Drogi oddechowe', approx=True)
S.add('oskrzeliki_oddechowe', 'Oskrzeliki oddechowe', resp, '#e3cdb0', ['oskrzelik oddechowy'], region='drogi', group='Drogi oddechowe', approx=True)
S.add('pecherzyki', 'Pęcherzyki płucne', cat(buds + [alv_open]), '#f3b9b0', ['pęcherzyk płucny', 'pęcherzyki'], region='pecherzyki', group='Pęcherzyki', approx=True,
      info='Pokazane na ścianach oskrzelików oddechowych i w otwartym woreczku pęcherzykowym (z prawej).')
S.add('woreczki', 'Woreczki pęcherzykowe', {'A': sac_mesh('l1'), 'B': sac_mesh('l2'), 'C': sac_mesh('r1')}, '#eaa49b', ['woreczek pęcherzykowy'], region='pecherzyki', group='Pęcherzyki', approx=True,
      side_names={'A': '1', 'B': '2', 'C': '3'})
S.add('t_plucna', 'Tętnica płucna (gałęzie)', art, '#4a6cc8', ['gałęzie tętnicy płucnej', 'tętnica płucna', 'tętniczka płucna'], region='naczynia', group='Naczynia', approx=True,
      info='Doprowadza krew odtlenowaną z prawej komory do sieci naczyń włosowatych pęcherzyków.')
S.add('z_plucna', 'Żyła płucna', vein, '#c8423a', ['żyłka płucna', 'gałęzie żyły płucnej'], region='naczynia', group='Naczynia', approx=True,
      info='Odprowadza krew utlenowaną do lewego przedsionka.')
S.add('mm_gladka', 'Mięśniówka gładka', musc, '#b5655a', ['mięśnie gładkie', 'mięśnie gładkie oskrzelików'], region='sciana', group='Ściana i sieć', approx=True)
S.add('wl_sprezyste', 'Włókna sprężyste', elas, '#e4c64a', ['włókna elastyczne', 'włókna sprężyste pęcherzyków'], region='sciana', group='Ściana i sieć', approx=True)
S.add('sploty', 'Sploty naczyń włosowatych', caps, '#8a3fa0', ['naczynia włosowate', 'sieć naczyń włosowatych', 'kapilary'], region='sciana', group='Ściana i sieć', approx=True)
S.add('makrofagi', 'Makrofagi pęcherzykowe', mac, '#6d8f3a', ['makrofag', 'komórki pyłowe', 'makrofagi'], region='pecherzyki', group='Pęcherzyki', approx=True)
S.context(ducts, '#e8c7b4')
S.export()
