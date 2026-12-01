# Runda 4: poprawki wątroby wg atlasu + nowe struktury do zakładek Wątroba / Trzustka / Jama ustna i język
import pickle, numpy as np, trimesh
from lib import bp
S = pickle.load(open('S3.pkl', 'rb'))
BP = 'BodyParts3D'; DER = 'pochodna (BodyParts3D/Z-Anatomy)'
order = list(S.keys())
def add(id, mesh, name, region, group, src, color, syn=(), approx=False, hidden=False, after=None, parts=None, parents=()):
    if mesh is not None: mesh = mesh.copy(); mesh.merge_vertices()
    S[id] = dict(mesh=mesh, parts=parts, name=name, syn=list(syn), region=region, group=group, src=src, color=color,
                 approx=approx, hidden=hidden, muscle=False, nodec=approx, alt=None, parent=None, parents=list(parents))
    if id not in order:
        if after and after in order: order.insert(order.index(after)+1, id)
        else: order.append(id)
def chain(pts, r):
    pts = np.asarray(pts, float); ms = []
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a; L = np.linalg.norm(d)
        if L < 1e-6: continue
        c = trimesh.creation.capsule(height=L, radius=r, count=[12, 6]); M = trimesh.geometry.align_vectors([0, 0, 1], d/L); M[:3, 3] = (a+b)/2
        ms.append(c.apply_transform(M))
    return trimesh.util.concatenate(ms)

# --- 1. wątroba: płat ogoniasty i segmenty wg atlasu ---
# BodyParts3D zawiera nakładające się siatki „hepatovenous segment”: FJ1858 (IX) pokrywa się z FJ2823, a FJ2409 (VII) z FJ2822.
# Sprawdzone położenia (BP3D: −x = prawa pacjenta, −y = przód, z = góra):
#   FJ2816 caudate lobe – tył, przy żyle głównej dolnej  → płat ogoniasty = segment I
#   FJ2823 – tył/góra prawej części  → segment VII;  FJ2824 – przód/góra → segment VIII
#   FJ2822 – tył/dół → segment VI;   FJ2821 – przód/dół → segment V
seg = {k: bp(*v) for k, v in dict(I=['FJ2816'], II=['FJ2818'], III=['FJ2819'], IV=['FJ2820'], V=['FJ2821'], VI=['FJ2822'], VII=['FJ2823'], VIII=['FJ2824']).items()}
for k in ['VI', 'VII']:
    print(k, seg[k].vertices.mean(0).round(1))
chd = bp('FJ3079'); zporta = chd.vertices[:, 2].max()
s4 = seg['IV']; fc = s4.triangles_center
low = np.where(fc[:, 2] < zporta)[0]; up = np.where(fc[:, 2] >= zporta)[0]
IVb = s4.submesh([low], append=True); IVa = s4.submesh([up], append=True)
S['watroba_ogoniasty']['mesh'] = seg['I'].copy()
S['watroba_prawy']['mesh'] = trimesh.util.concatenate([seg['V'], seg['VI'], seg['VII'], seg['VIII'], IVa])
S['watroba_czworoboczny']['mesh'] = IVb.copy()
names = dict(I=['segment 1 wątroby', 'segment I', 'segment ogoniasty'],
             II=['segment 2 wątroby', 'segment II', 'segment tylny boczny lewy', 'segment boczny tylny lewy'],
             III=['segment 3 wątroby', 'segment III', 'segment przedni boczny lewy', 'segment boczny przedni lewy'],
             V=['segment 5 wątroby', 'segment V', 'segment przedni dolny prawy', 'segment przedni przyśrodkowy prawy', 'segment przyśrodkowy przedni prawy'],
             VI=['segment 6 wątroby', 'segment VI', 'segment tylny dolny prawy', 'segment przedni boczny prawy', 'segment boczny przedni prawy'],
             VII=['segment 7 wątroby', 'segment VII', 'segment tylny górny prawy', 'segment tylny boczny prawy', 'segment boczny tylny prawy'],
             VIII=['segment 8 wątroby', 'segment VIII', 'segment przedni górny prawy', 'segment tylny przyśrodkowy prawy', 'segment przyśrodkowy tylny prawy'])
for k, syn in names.items():
    S['segment_'+k]['mesh'] = seg[k].copy(); S['segment_'+k]['syn'] = syn
col4 = S['segment_IV']['color']; i4 = order.index('segment_IV'); order.remove('segment_IV'); S.pop('segment_IV')
add('segment_IVa', IVa, 'Segment IVa wątroby', 'watroba', 'Segmenty wątroby', BP, col4,
    syn=['segment IVa', 'segment 4a wątroby', 'segment przyśrodkowy lewy górny', 'segment przyśrodkowy lewy'], hidden=True, parents=['Segment IV wątroby', 'Wątroba'])
add('segment_IVb', IVb, 'Segment IVb wątroby', 'watroba', 'Segmenty wątroby', BP, '#c06a55',
    syn=['segment IVb', 'segment 4b wątroby', 'segment czworoboczny', 'segment przyśrodkowy lewy dolny'], hidden=True, parents=['Segment IV wątroby', 'Wątroba'])
for k in ['segment_IVa', 'segment_IVb']:
    order.remove(k); order.insert(i4, k); i4 += 1
    S[k]['alt'] = 'seg'

# --- 2. naczynia: żyła główna dolna, żyły wątrobowe ---
ivc = bp('FJ3441', 'FJ3659'); ivc = ivc.slice_plane([0, 0, 1000], [0, 0, 1], cap=True).slice_plane([0, 0, 1192], [0, 0, -1], cap=True)
add('zyla_glowna_dolna', ivc, 'Żyła główna dolna', 'watroba', 'Naczynia', BP, '#3b5bb5', syn=['żyła czcza dolna'], after='zyla_wrotna')
add('zyly_watrobowe', bp('FJ2414', 'FJ2415', 'FJ2416'), 'Żyły wątrobowe', 'watroba', 'Naczynia', BP, '#5f7fd8',
    syn=['żyła wątrobowa', 'żyła wątrobowa prawa, pośrodkowa i lewa'], after='zyla_glowna_dolna')
# --- 3. więzadło wieńcowe (przybliżone): dwie blaszki ograniczające pole nagie na tylno-górnej powierzchni płata prawego ---
liver = trimesh.util.concatenate([S[k]['mesh'] for k in ['watroba_prawy', 'watroba_lewy', 'watroba_czworoboczny', 'watroba_ogoniasty']])
V = liver.vertices; cl = V.mean(0)
def rim(theta_deg, xs):
    pts = []
    for x in xs:
        sl = V[np.abs(V[:, 0] - x) < 2.5]
        if len(sl) < 20: continue
        c = sl.mean(0); d = np.array([0, np.cos(np.radians(theta_deg)), np.sin(np.radians(theta_deg))])
        rel = sl - c; rel[:, 0] = 0; nr = np.linalg.norm(rel, axis=1) + 1e-9
        cosang = rel @ d / nr; cand = sl[cosang > np.cos(np.radians(10))]
        if not len(cand): continue
        p = cand[np.argmax((cand - c) @ d)]; pts.append(p + d*1.6)
    return np.array(pts)
xr = np.linspace(-100, -22, 18)
up_l = rim(62, xr); lo_l = rim(12, xr)
cor = trimesh.util.concatenate([chain(up_l, 1.7), chain(lo_l, 1.7), chain([up_l[0], lo_l[0]], 1.7)])
add('wiezadlo_wiencowe', cor, 'Więzadło wieńcowe wątroby', 'watroba', 'Więzadła wątroby', DER, '#e0c070',
    syn=['więzadło wieńcowe'], approx=True, after='wiezadlo_oble')

# --- 4. jama ustna: wędzidełko języka, fałd podjęzykowy (przybliżone) ---
mp = S['mieso_podjezykowe']['parts']; cR = mp['R'].vertices.mean(0); cL = mp['L'].vertices.mean(0); car = (cR + cL)/2
tg = trimesh.util.concatenate([S['jezyk_wierzcholek']['mesh'], S['jezyk_trzon']['mesh']]); tv = tg.vertices
mid = tv[np.abs(tv[:, 0] - car[0]) < 2.5]
def under(yoff):
    y = mid[:, 1].min() + yoff; band = mid[np.abs(mid[:, 1] - y) < 2.0]; return band[band[:, 2].argmin()]
U1 = under(9); U2 = under(24)
F1 = car + [0, 1.5, -0.5]; F2 = car + [0, 13, -3]
quad = np.array([F1, U1, U2, F2]); n = np.array([1.0, 0, 0])
Vq = np.r_[quad + 0.6*n, quad - 0.6*n]
Fq = [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]]
fr = trimesh.Trimesh(Vq, Fq); fr.fix_normals(); v_, f_ = trimesh.remesh.subdivide_to_size(fr.vertices, fr.faces, 2.0)
add('wedzidelko_jezyka', trimesh.Trimesh(v_, f_), 'Wędzidełko języka', 'usta', 'Jama ustna', DER, '#f19a9a', syn=['wędzidełko'], approx=True, after='mieso_podjezykowe')
parts = {}
for side, gk, cc in (('R', 'sl_podjezykowa_p', cR), ('L', 'sl_podjezykowa_l', cL)):
    gv = S[gk]['mesh'].vertices; c0 = gv.mean(0); u, s_, vt = np.linalg.svd(gv - c0); ax = vt[0]
    if ax[1] < 0: ax = -ax
    t = (gv - c0) @ ax; pts = []
    for q in np.linspace(np.percentile(t, 5), np.percentile(t, 95), 9):
        sl = gv[np.abs(t - q) < 2.5]; pts.append(sl[sl[:, 2].argmax()] + [0, 0, 1.4])
    pts = np.array(pts); pts = pts[np.argsort(pts[:, 1])]
    parts[side] = chain(np.r_[[cc + [0, 1.0, 0.8]], pts], 1.5)
add('fald_podjezykowy', None, 'Fałd podjęzykowy', 'usta', 'Ślinianki', DER, '#f4a7a7', syn=['fałd podjęzykowy języka'], approx=True, after='wedzidelko_jezyka', parts=parts)
S['mieso_podjezykowe']['name'] = 'Mięsko podjęzykowe'
S['mieso_podjezykowe']['syn'] = ['mięso podjęzykowe', 'brodawka podjęzykowa', 'ujście przewodu ślinianki podżuchwowej', 'mięsko podjęzykowe z ujściem przewodu ślinianki podżuchwowej']
S = {k: S[k] for k in order}
for k in S:
    S[k].setdefault('parents', [])
    if 'parts' not in S[k]: S[k]['parts'] = None
pickle.dump(S, open('S4.pkl', 'wb'))
print('S4', len(S), 'IVC faces', len(ivc.faces), 'coronary pts', len(up_l), len(lo_l))
