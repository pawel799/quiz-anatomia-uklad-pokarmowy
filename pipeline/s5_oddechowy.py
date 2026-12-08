# I. Układ oddechowy – Z-Anatomy (płuca, płaty, oskrzela, naczynia) + BodyParts3D 4.0 (krtań, tchawica).
# Segmenty: płaty podzielone wokselowo wg najbliższego oskrzela segmentowego (granice przybliżone).
from lib5 import *
V = lambda n: za(n, 'visc'); Cd = lambda n: za(n, 'cardio')
from scipy.spatial import cKDTree
def hull(pts): return trimesh.convex.convex_hull(np.array(pts, float))
def fold(sx, zc, med, base, h):
    P = [[sx * x, y, zc] for x, y in med]
    for x, y in base: P += [[sx * x, y, zc - h[0]], [sx * x, y, zc + h[1]]]
    return hull(P)
def ellring(c, a, b, n=24):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.c_[c[0] + a * np.cos(t), c[1] + b * np.sin(t), np.full(n, c[2])]
# --- krtań ---
vf = {s: fold(sx, 1404, [(0.6, -113), (3.0, -102)], [(3, -112), (10, -106), (9.5, -101)], (4, 3)) for s, sx in (('R', -1), ('L', 1))}
vest = {s: fold(sx, 1411, [(2.2, -113), (6.0, -101)], [(4, -112), (11, -106), (11.5, -100)], (2.5, 2.5)) for s, sx in (('R', -1), ('L', 1))}
przedsionek = hull(np.vstack([ellring((0, -107, 1413.5), 4.0, 6.5), ellring((0, -108, 1424), 8.0, 8.5)]))
podglosniowa = hull(np.vstack([ellring((0, -107, 1402.5), 1.6, 5.5), ellring((0, -104, 1389), 8.0, 7.0)]))
# --- tchawica, błona zewnętrzna (powłoka na dolnej połowie, model uproszczony) ---
tr = bp('FJ2541')
adv = tr.copy(); adv.vertices += adv.vertex_normals * 1.3; adv = slice_keep(adv, [0, 0, 1335], [0, 0, -1]); adv = slice_keep(adv, [0, 0, 1290], [0, 0, 1])
# --- płuca, płaty ---
LOBES = {('R', 'g'): 'Superior lobe of right lung', ('R', 's'): 'Middle lobe of right lung', ('R', 'd'): 'Inferior lobe of right lung',
         ('L', 'g'): 'Superior lobe of left lung', ('L', 'd'): 'Inferior lobe of left lung'}
LB = {k: V(n) for k, n in LOBES.items()}
SEGB = {  # (strona, płat): [(id, nazwa, [oskrzela])]
 ('R', 'g'): [('S1', ['Apical segmental bronchus of right lung (BI)']), ('S2', ['Posterior segmental bronchus of right lung (BII)']), ('S3', ['Anterior segmental bronchus of right lung (BIII)'])],
 ('R', 's'): [('S4', ['Lateral segmental bronchus of right lung (BIV)']), ('S5', ['Medial segmental bronchus of right lung (BV)'])],
 ('R', 'd'): [('S6', ['Superior segmental bronchus of right lung (BVI)']), ('S7', ['Medial basal segmental bronchus of right lung (BVII)']), ('S8', ['Anterior basal segmental bronchus of right lung (BVIII)']),
              ('S9', ['Lateral basal segmental bronchus of right lung (BIX)']), ('S10', ['Posterior basal segmental bronchus of right lung (BX)'])],
 ('L', 'g'): [('S1+2', ['Apicoposterior segmental bronchus of left lung (BI+BII)']), ('S3', ['Anterior segmental bronchus of left lung (BIII)']),
              ('S4', ['Superior lingular segmental bronchus of left lung (BIV)']), ('S5', ['Inferior lingular segmental bronchus of left lung (BV)'])],
 ('L', 'd'): [('S6', ['Superior segmental bronchus of left lung (BVI)']), ('S7+8', ['Medial basal segmental bronchus of left lung (BVII)', 'Anterior basal segmental bronchus of left lung (BVIII)', '(Anteromedial basal segmental bronchus of left lung)']),
              ('S9', ['Lateral basal segmental bronchus of left lung (BIX)']), ('S10', ['Posterior basal segmental bronchus of left lung (BX)'])],
}
LOBAR = {('R', 'g'): 'Right superior lobar bronchus', ('R', 's'): 'Middle lobar bronchus.r', ('R', 'd'): 'Right inferior lobar bronchus',
         ('L', 'g'): 'Left superior lobar bronchus', ('L', 'd'): 'Left inferior lobar bronchus'}
def seeds(bnames, lobar):
    pts = []; lc = V(lobar).centroid
    for n in bnames:
        b = V(n); v = b.vertices; c = v.mean(0)
        d = np.linalg.svd(v - c)[2][0]
        if d @ (c - lc) < 0: d = -d
        tip = v[np.argmax((v - c) @ d)]
        pts.append(np.vstack([v, tip + np.outer(np.linspace(0, 70, 30), d)]))
    return np.vstack(pts)
H = 2.2
def split_lobe(key):
    m = LB[key]; vx = m.voxelized(H); M = np.pad(vx.matrix, 4)
    D = ndi.binary_dilation(M, iterations=2)
    votes = sum(np.stack([ndi.binary_fill_holes(np.take(D, i, axis=ax)) for i in range(D.shape[ax])], axis=ax).astype(int) for ax in range(3))
    M = ndi.binary_erosion((votes >= 2) | ndi.binary_fill_holes(D), iterations=2) | M
    ii = np.argwhere(M) - 4; pts = vx.indices_to_points(ii) if hasattr(vx, 'indices_to_points') else trimesh.transform_points(ii * 1.0, vx.transform)
    segs = SEGB[key]; S_ = [seeds(b, LOBAR[key]) for _, b in segs]
    lab = np.vstack([np.full(len(s), i) for i, s in enumerate(S_)]).ravel() if False else np.concatenate([np.full(len(s), i) for i, s in enumerate(S_)])
    _, idx = cKDTree(np.vstack(S_)).query(pts); lab = lab[idx]
    lo = pts.min(0); ijk = np.round((pts - lo) / H).astype(int); shp = ijk.max(0) + 1
    out = {}
    for i, (sid, _) in enumerate(segs):
        mask = np.zeros(shp, bool); sel = ijk[lab == i]; mask[sel[:, 0], sel[:, 1], sel[:, 2]] = True
        mm = vol_mesh(mask, lo, H, sigma=0.9)
        if mm is not None: out[sid] = smooth(mm, 4) if 'smooth' in globals() else mm
    return out
SEGM = {k: split_lobe(k) for k in SEGB}
SEGNAME = {
 ('R', 'S1'): 'Segment szczytowy (S1) płuca prawego', ('R', 'S2'): 'Segment tylny (S2) płuca prawego', ('R', 'S3'): 'Segment przedni (S3) płuca prawego',
 ('R', 'S4'): 'Segment boczny (S4) płuca prawego', ('R', 'S5'): 'Segment przyśrodkowy (S5) płuca prawego', ('R', 'S6'): 'Segment górny (S6) płuca prawego',
 ('R', 'S8'): 'Segment podstawny przedni (S8) płuca prawego', ('R', 'S9'): 'Segment podstawny boczny (S9) płuca prawego',
 ('L', 'S1+2'): 'Segment szczytowo-tylny (S1+2) płuca lewego', ('L', 'S3'): 'Segment przedni (S3) płuca lewego', ('L', 'S4'): 'Segment języczkowy górny (S4) płuca lewego',
 ('L', 'S5'): 'Segment języczkowy dolny (S5) płuca lewego', ('L', 'S6'): 'Segment górny (S6) płuca lewego', ('L', 'S7+8'): 'Segment podstawny przednio-przyśrodkowy (S7+8) płuca lewego',
 ('L', 'S9'): 'Segment podstawny boczny (S9) płuca lewego',
}
SEGCOL = ['#e8a0a0', '#9fc6e8', '#b6dca0', '#e8cf8f', '#c7a8e0', '#8fd6cf', '#f0b88a', '#a8b4e8', '#dca0c8', '#cfe08f']
# --- naczynia ---
itv = {s: sweep(np.array([[sx * 14, -111, 1390], [sx * 6, -116, 1378], [sx * 2.5, -119, 1362], [3, -124, 1347], [6, -126, 1338]]), 1.4) for s, sx in (('R', -1), ('L', 1))}
allm = cat(list(LB.values()) + [bp('FJ2808')]); C = (allm.bounds[0] + allm.bounds[1]) / 2
T = lambda m: bp2t(m, C)
S = Sec('oddechowy', src='Z-Anatomy (CC BY-SA 4.0) / BodyParts3D 4.0 (CC BY-SA 2.1 JP)', cap=6000)
LR = {'R': 'prawa', 'L': 'lewa'}; KR = ['Krtań']
S.add('ch_tarczowata', 'Chrząstka tarczowata', T(bp('FJ2808')), '#cfe0e8', ['tarczowata'], KR, region='krtan', group='Krtań')
S.add('ch_pierscieniowata', 'Chrząstka pierścieniowata', T(bp('FJ2440')), '#b9d3df', ['pierścieniowata'], KR, region='krtan', group='Krtań')
S.add('ch_nalewkowate', 'Chrząstki nalewkowate', {'R': T(bp('FJ2792')), 'L': T(bp('FJ2775'))}, '#9cc0d2', ['chrząstka nalewkowata', 'nalewkowate'], KR, region='krtan', group='Krtań', side_names={'R': 'prawa', 'L': 'lewa'})
S.add('naglosnia', 'Nagłośnia (chrząstka nagłośniowa)', T(bp('FJ2770')), '#e8d88f', ['nagłośnia', 'chrząstka nagłośniowa', 'nagłośniowa'], KR, region='krtan', group='Krtań')
S.add('przedsionek_krtani', 'Przedsionek krtani', T(przedsionek), '#f3c1c1', ['przedsionek'], KR, region='krtan', group='Krtań', approx=True, info='Przestrzeń od wejścia do krtani do fałdów przedsionkowych (model przestrzeni powietrznej).')
S.add('fald_przedsionkowy', 'Fałd przedsionkowy', {k: T(v) for k, v in vest.items()}, '#e59a8f', ['fałdy przedsionkowe', 'fałd głosowy rzekomy', 'struna głosowa rzekoma'], KR, region='krtan', group='Krtań', approx=True, side_names={'R': 'prawy', 'L': 'lewy'})
S.add('fald_glosowy', 'Fałd głosowy', {k: T(v) for k, v in vf.items()}, '#f5f0e0', ['fałdy głosowe', 'struna głosowa', 'struny głosowe'], KR, region='krtan', group='Krtań', approx=True, side_names={'R': 'prawy', 'L': 'lewy'})
S.add('jama_podglosniowa', 'Jama podgłośniowa', T(podglosniowa), '#f0d2b8', ['podgłośnia'], KR, region='krtan', group='Krtań', approx=True, info='Przestrzeń poniżej fałdów głosowych do dolnego brzegu chrząstki pierścieniowatej (model przestrzeni powietrznej).')
S.add('tchawica', 'Tchawica', T(tr), '#d7e6ee', [], region='drogi', group='Drogi oddechowe')
S.add('blona_zewn_tchawicy', 'Błona zewnętrzna tchawicy', T(adv), '#c8b59a', ['przydanka tchawicy', 'błona zewnętrzna'], region='drogi', group='Drogi oddechowe', approx=True, info='Pokazana jako powłoka na dolnym odcinku tchawicy (model uproszczony).')
S.add('oskrzele_glowne', 'Oskrzele główne', {'R': T(V('Right main bronchus')), 'L': T(V('Left main bronchus'))}, '#b9d0e6', ['oskrzela główne', 'oskrzele główne prawe', 'oskrzele główne lewe'], region='drogi', group='Drogi oddechowe', side_names=LR)
S.add('oskrzele_gorne', 'Oskrzele płatowe górne', {'R': T(V('Right superior lobar bronchus')), 'L': T(V('Left superior lobar bronchus'))}, '#9fbfe0', ['oskrzela płatowe górne'], region='drogi', group='Drogi oddechowe', side_names=LR)
S.add('oskrzele_srodkowe', 'Oskrzele płatowe środkowe', T(V('Middle lobar bronchus.r')), '#8fb3dc', ['oskrzela płatowe środkowe'], region='drogi', group='Drogi oddechowe')
S.add('oskrzele_dolne', 'Oskrzele płatowe dolne', {'R': T(V('Right inferior lobar bronchus')), 'L': T(V('Left inferior lobar bronchus'))}, '#7fa7d6', ['oskrzela płatowe dolne'], region='drogi', group='Drogi oddechowe', side_names=LR)
S.add('pluco_prawe', 'Płuco prawe', T(cat([LB[('R', k)] for k in 'gsd'])), '#e9a7a0', ['prawe płuco'], region='pluca', group='Płuca', view='pluca')
S.add('pluco_lewe', 'Płuco lewe', T(cat([LB[('L', k)] for k in 'gd'])), '#e2a0b4', ['lewe płuco'], region='pluca', group='Płuca', view='pluca')
PN = {'g': 'górny', 's': 'środkowy', 'd': 'dolny'}; PC = {'g': '#e8b0a0', 's': '#b8d6a0', 'd': '#a0bce0'}
for (sd, k), m in LB.items():
    lung = 'prawego' if sd == 'R' else 'lewego'
    S.add(f'plat_{k}_{sd}', f'Płat {PN[k]} płuca {lung}', T(m), PC[k], [f'płat {PN[k]} {"prawy" if sd == "R" else "lewy"}', f'{"prawy" if sd == "R" else "lewy"} płat {PN[k]}'],
          ['Płuco prawe' if sd == 'R' else 'Płuco lewe'], region='pluca', group='Płaty płuc', view='platy')
i = 0
for (sd, k), d in SEGM.items():
    for sid, m in d.items():
        nm = SEGNAME.get((sd, sid))
        if nm is None:
            S.context(T(m), '#9a9a9a', view='seg'); continue
        stem = nm.split(' (')[0]; side = 'prawe' if sd == 'R' else 'lewe'
        S.add(f'seg_{sd}_{sid.replace("+", "_")}', nm, T(m), SEGCOL[i % 10], [f'{sid} {side}', f'{sid} płuca {"prawego" if sd == "R" else "lewego"}', f'{stem} {side}', f'{stem} {sid} {side}'],
              [f'Płat {PN[k]} płuca {"prawego" if sd == "R" else "lewego"}'], region='pluca', group='Segmenty płuc', view='seg', approx=True)
        i += 1
S.add('z_tarczowa_dolna', 'Żyła tarczowa dolna', {k: T(v) for k, v in itv.items()}, '#4d6fb8', ['żyły tarczowe dolne'], region='naczynia', group='Naczynia', approx=True, side_names={'R': 'prawa', 'L': 'lewa'},
      info='Przebieg odtworzony schematycznie: od dolnego bieguna tarczycy do żyły ramienno-głowowej lewej.')
S.add('t_podobojczykowa', 'Tętnica podobojczykowa', {'R': T(Cd('Right subclavian artery')), 'L': T(Cd('Left subclavian artery'))}, '#d0473c', ['tętnice podobojczykowe'], region='naczynia', group='Naczynia', side_names=LR)
S.add('z_podobojczykowa', 'Żyła podobojczykowa', {'R': T(Cd('Right subclavian vein')), 'L': T(Cd('Left subclavian vein'))}, '#3f62b0', ['żyły podobojczykowe'], region='naczynia', group='Naczynia', side_names=LR)
S.add('z_glowna_gorna', 'Żyła główna górna', T(Cd('Superior vena cava')), '#2f56a8', ['żyła czcza górna'], region='naczynia', group='Naczynia')
S.add('pien_plucny', 'Pień płucny', T(cat([Cd('Pulmonary trunk'), Cd('Bifurcation of pulmonary trunk')])), '#5a7fd6', ['tętnica płucna'], region='naczynia', group='Naczynia')
# tło
S.context(T(cat([V(n) for b in SEGB.values() for _, ns in b for n in ns] + [V('Intermediate bronchus.r')])), '#b9d0e6')
S.context(T(V('Thyroid gland')), '#c9544a', glass=True, cap=3000)
S.context(T(cat([Cd('Left brachiocephalic vein'), Cd('Right brachiocephalic vein'), Cd('Internal jugular vein.l'), Cd('Internal jugular vein.r')])), '#5f7fbf', cap=4000)
S.context(T(cat([Cd('Ascending aorta'), Cd('Aortic arch'), Cd('Brachiocephalic trunk'), Cd('Left common carotid artery'), Cd('Right common carotid artery'), Cd('Left pulmonary artery'), Cd('Right pulmonary artery')])), '#d9706a', cap=6000)
S.context(T(cat([Cd(n) for n in ['Right atrium', 'Left atrium', 'Right ventricle', 'Left ventricle']])), '#b86a62', glass=True, cap=6000)
S.export()
