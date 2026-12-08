# B. Nerka – przekrój czołowy (model schematyczny, wzorowany na rycinie 5.2, planszy i modelu 3B K13 – strefa A).
# Powierzchnia przekroju projektowana w 2D (shapely), każda struktura jako „wkładka” o głębokości 4 mm,
# za nią tylna połowa nerki (bryła). build_kidney() używane też w sekcji „Nefron” jako strefa A.
from lib5 import *
from shapely.geometry import Point, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
def ext(poly, z0, z1):
    out = []
    geoms = poly.geoms if hasattr(poly, 'geoms') else [poly]
    for g in geoms:
        if g.is_empty or g.area < 1e-9 or g.geom_type != 'Polygon': continue
        m = extrude_polygon(g.simplify(0.00005), z1 - z0); m.vertices[:, 2] += z0; out.append(m)
    return cat(out)
def bean():
    e = affinity.scale(Point(0, 0).buffer(1, 128), 0.030, 0.056)
    notch = affinity.scale(Point(0.036, 0).buffer(1, 64), 0.015, 0.019)
    return e.difference(notch).buffer(0.003, 64).buffer(-0.003, 64)
def build_kidney():
    K = bean(); D = 0.004
    rim = K.difference(K.buffer(-0.0011))
    inner = K.buffer(-0.0011)
    sinus = affinity.scale(Point(0.0175, 0).buffer(1, 96), 0.0115, 0.028).union(affinity.scale(Point(0.032, 0).buffer(1, 64), 0.012, 0.016)).intersection(inner)
    sinus = sinus.buffer(0.002).buffer(-0.002)
    medzone = K.buffer(-0.0082).difference(sinus)
    C0 = np.array([0.016, 0.0])
    angs = np.radians([64, 90, 116, 142, 168, 194, 220, 246, 272, 296])
    pyrs, paps, apex, dirs = [], [], [], []
    for a in angs:
        d = np.array([np.cos(a), np.sin(a) * 1.55]); d /= np.linalg.norm(d); dirs.append(d)
        nrm = np.array([-d[1], d[0]])
        # wierzchołek na brzegu zatoki
        r_in = 0.0
        for r in np.linspace(0.0, 0.04, 400):
            if not sinus.contains(Point(*(C0 + d * r))): r_in = r; break
        A = C0 + d * (r_in - 0.0012)
        base = C0 + d * (r_in + 0.03)
        w = 0.0040 + 0.0012 * abs(np.sin(a))
        tri = Polygon([A + nrm * 0.0014, base + nrm * w * 1.4, base - nrm * w * 1.4, A - nrm * 0.0014]).buffer(0.0009)
        p = tri.intersection(medzone.union(Point(*A).buffer(0.0024)))
        cap = Point(*(A + d * 0.0006)).buffer(0.0024)
        paps.append(p.intersection(cap)); pyrs.append(p.difference(cap)); apex.append(A)
    pyr = unary_union(pyrs); pap = unary_union(paps)
    columns = medzone.difference(pyr).difference(pap)
    cortex_ring = inner.difference(K.buffer(-0.0082)).difference(sinus)
    rays = []
    for A, d in zip(apex, dirs):
        nrm = np.array([-d[1], d[0]])
        for k in (-3, -2, -1, 0, 1, 2, 3):
            p0 = A + d * 0.010 + nrm * k * 0.0017; p1 = p0 + d * 0.03
            rays.append(LineString([p0, p1]).buffer(0.00035))
    rays = unary_union(rays).intersection(K.buffer(-0.0032)).intersection(cortex_ring)
    cortex = cortex_ring.difference(rays)
    # kielichy
    hubs = [np.array([0.0215, 0.0145]), np.array([0.0195, -0.0005]), np.array([0.0215, -0.0155])]
    pel_c = np.array([0.029, -0.003])
    cmin = []
    for A, d in zip(apex, dirs):
        cup = Point(*A).buffer(0.0042).difference(Point(*(A - d * 0.0003)).buffer(0.0026)).difference(Polygon([A + np.array([-d[1], d[0]]) * 0.01 - d * 0.0008, A - np.array([-d[1], d[0]]) * 0.01 - d * 0.0008, A - np.array([-d[1], d[0]]) * 0.01 + d * 0.01, A + np.array([-d[1], d[0]]) * 0.01 + d * 0.01]).difference(Point(*A).buffer(0.0042)) if False else Polygon())
        cup = Point(*A).buffer(0.0043).difference(Point(*A).buffer(0.0026))
        # tylko połowa od strony zatoki (miseczka obejmuje brodawkę)
        half = Polygon([A + np.array([-d[1], d[0]]) * 0.02 + d * 0.0012, A - np.array([-d[1], d[0]]) * 0.02 + d * 0.0012,
                        A - np.array([-d[1], d[0]]) * 0.02 - d * 0.02, A + np.array([-d[1], d[0]]) * 0.02 - d * 0.02])
        cup = cup.intersection(half)
        hub = min(hubs, key=lambda h: np.linalg.norm(h - A))
        neck = LineString([A - d * 0.0035, hub]).buffer(0.0019)
        cmin.append(cup.union(neck))
    cmin = unary_union(cmin).difference(pap)
    cmaj = unary_union([LineString([h, pel_c - np.array([0.003, 0])]).buffer(0.0030) for h in hubs])
    pelvis = affinity.scale(Point(*pel_c).buffer(1, 64), 0.0075, 0.0105).union(LineString([pel_c, [0.040, -0.016]]).buffer(0.004))
    pelvis = pelvis.intersection(K.buffer(0.02))
    cmaj = cmaj.difference(pelvis); cmin = cmin.difference(cmaj).difference(pelvis)
    # naczynia na przekroju: tętnica (czerwona) i żyła (niebieska) – międzypłatowe w słupach, łukowate u podstaw piramid
    art, ven = [], []
    for i in range(len(angs) - 1):
        am = (angs[i] + angs[i + 1]) / 2; d = np.array([np.cos(am), np.sin(am) * 1.55]); d /= np.linalg.norm(d)
        nrm = np.array([-d[1], d[0]])
        r_in = next(r for r in np.linspace(0, 0.04, 400) if not sinus.contains(Point(*(C0 + d * r))))
        p1 = C0 + d * (r_in - 0.002); p2 = C0 + d * (r_in + 0.0105)
        for lst, off, wid in ((art, 0.0006, 0.00042), (ven, -0.0006, 0.00055)):
            lst.append(LineString([p1 + nrm * off, p2 + nrm * off]).buffer(wid))
            # łukowate: łuki wzdłuż podstaw sąsiednich piramid
            for j in (i, i + 1):
                dj = dirs[j]; q = C0 + dj * (r_in + 0.0105) + (np.array([0, 0]))
                lst.append(LineString([p2 + nrm * off, (p2 + q) / 2 + dj * 0.001, q]).buffer(wid * 0.8))
        art.append(LineString([C0 + d * (r_in - 0.002), [0.024, 0.008]]).buffer(0.0006))
        ven.append(LineString([C0 + d * (r_in - 0.002) + np.array([0, -0.0012]), [0.024, 0.0015]]).buffer(0.0008))
    art.append(LineString([[0.024, 0.008], [0.036, 0.009]]).buffer(0.0018))
    ven.append(LineString([[0.024, 0.0015], [0.036, 0.003]]).buffer(0.0024))
    art = unary_union(art).intersection(inner.union(sinus)); ven = unary_union(ven).intersection(inner.union(sinus)).difference(art)
    for nm in ('cmin', 'cmaj', 'pelvis'):
        pass
    art = art.difference(cmaj).difference(pelvis); ven = ven.difference(cmaj).difference(pelvis)
    zat = sinus.difference(cmin).difference(cmaj).difference(pelvis).difference(art).difference(ven).difference(pap).difference(pyr)
    columns = columns.difference(art).difference(ven); pyr = pyr.difference(art).difference(ven); cortex = cortex.difference(art).difference(ven)
    # tylna połowa nerki: bryła za wkładkami
    X, Y, Z, org, h = grid([-0.034, -0.060, -0.024], [0.034, 0.060, 0.0], 0.0006)
    from shapely import vectorized
    inside2d = vectorized.contains(K, X[:, :, 0], Y[:, :, 0])
    dist2d = ndi.distance_transform_edt(np.pad(inside2d, 1))[1:-1, 1:-1] * h
    depth = 0.021 * np.sqrt(np.clip(dist2d / 0.016, 0, 1)) ** 0.9
    body = inside2d[:, :, None] & (-Z <= depth[:, :, None]) & (Z <= -D + 0.0004)
    back = vol_mesh(body, org, h, sigma=1.0)
    lay = lambda P, d=D: ext(P, -d, 0.0)
    out = {
        'torebka': cat([lay(rim), back]), 'kora': lay(cortex), 'promienie': lay(rays, D * 0.9), 'piramidy': lay(pyr), 'brodawka': lay(pap),
        'slup': lay(columns), 'kielich_mniejszy': lay(cmin, D * 1.15), 'kielich_wiekszy': lay(cmaj, D * 1.3), 'zatoka': lay(zat),
        't_nerkowa': lay(art, D * 1.1), 'z_nerkowa': lay(ven, D * 1.05),
    }
    # miedniczka + moczowód, tętnica i żyła poza nerką: bryły 3D (połowa tylna przy wnęce)
    out['miedniczka'] = cat([lay(pelvis, D * 1.6), sweep([[0.040, -0.016, -0.0035], [0.046, -0.026, -0.005], [0.047, -0.034, -0.006]], [0.0042, 0.0034, 0.0030], 16)])
    out['moczowod'] = sweep([[0.047, -0.034, -0.006], [0.046, -0.050, -0.007], [0.042, -0.075, -0.008], [0.040, -0.095, -0.008]], 0.0026, 14)
    out['t_nerkowa'] = cat([out['t_nerkowa'], sweep([[0.034, 0.009, -0.002], [0.048, 0.011, -0.003], [0.066, 0.012, -0.004]], 0.0022, 14)])
    out['z_nerkowa'] = cat([out['z_nerkowa'], sweep([[0.034, 0.003, -0.0045], [0.048, 0.002, -0.0060], [0.066, 0.001, -0.0070]], 0.0030, 14)])
    return out
ENT = [  # id, nazwa, kolor, synonimy, grupa
 ('torebka', 'Torebka włóknista nerki', '#ddd0c2', ['torebka nerki', 'torebka włóknista'], 'Miąższ nerki'),
 ('kora', 'Kora nerki', '#c4614e', ['istota korowa', 'istota korowa nerki', 'kora'], 'Miąższ nerki'),
 ('promienie', 'Promienie rdzeniowe', '#eaa08a', ['promienie rdzenne', 'promień rdzeniowy'], 'Miąższ nerki'),
 ('piramidy', 'Rdzeń nerki (piramidy nerkowe)', '#93332c', ['rdzeń nerki', 'piramidy nerkowe', 'piramida nerkowa', 'istota rdzenna', 'piramidy'], 'Miąższ nerki'),
 ('brodawka', 'Brodawka nerkowa', '#6a211d', ['brodawki nerkowe'], 'Miąższ nerki'),
 ('slup', 'Słup nerkowy', '#d98a72', ['słupy nerkowe', 'słupy Bertina'], 'Miąższ nerki'),
 ('kielich_mniejszy', 'Kielich nerkowy mniejszy', '#f2d98a', ['kielichy nerkowe mniejsze', 'kielich mniejszy'], 'Drogi moczowe'),
 ('kielich_wiekszy', 'Kielich nerkowy większy', '#e6c25a', ['kielichy nerkowe większe', 'kielich większy'], 'Drogi moczowe'),
 ('miedniczka', 'Miedniczka nerkowa', '#d3a53b', ['miedniczka'], 'Drogi moczowe'),
 ('moczowod', 'Moczowód', '#e0bd68', [], 'Drogi moczowe'),
 ('zatoka', 'Zatoka nerkowa', '#f7f1dc', ['zatoka nerki', 'tkanka tłuszczowa zatoki nerkowej'], 'Drogi moczowe'),
 ('t_nerkowa', 'Tętnica nerkowa', '#d63a2f', ['tętnice nerkowe', 'gałęzie tętnicy nerkowej'], 'Naczynia'),
 ('z_nerkowa', 'Żyła nerkowa', '#3561c4', ['żyły nerkowe', 'dopływy żyły nerkowej'], 'Naczynia'),
]
REG = {'Miąższ nerki': 'miazsz', 'Drogi moczowe': 'drogi', 'Naczynia': 'naczynia'}
APPROX = ('promienie', 'slup', 'zatoka')
if __name__ == '__main__':
    parts = build_kidney()
    S = Sec('nerka', src='model schematyczny – przekrój czołowy nerki (ryc. 5.2, plansza, model 3B K13 – strefa A)', cap=9000)
    for id, nm, col, syn, g in ENT:
        S.add(id, nm, parts[id], col, syn, group=g, region=REG[g], approx=id in APPROX, flat=id not in ('moczowod', 'torebka'))
    S.export(recenter=False)
