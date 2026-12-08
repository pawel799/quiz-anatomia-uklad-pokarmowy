# D. Pęcherz moczowy (mężczyzna) – BodyParts3D 4.0 (pęcherz, gruczoł krokowy, pęcherzyki nasienne, moczowody, cewka) + Z-Anatomy (nasieniowody).
# Ściana pęcherza (błona mięśniowa, śluzowa z fałdami), trójkąt i ujścia – odtworzone na podstawie kształtu pęcherza (granice przybliżone).
from lib5 import *
from scipy.spatial import cKDTree
rng = np.random.default_rng(3)
B = bp('FJ3149')
NECK = np.array([-1.0, -81.0, 793.0]); UO = {'R': np.array([-16.5, -76.0, 807.0]), 'L': np.array([15.5, -76.0, 807.0])}
h = 0.7; lo = B.bounds[0] - 6; hi = B.bounds[1] + 6
X, Y, Z, org, _ = grid(lo, hi, h)
P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
# wnętrze: najbliższa ściana + znak z normalnej (siatka niezamknięta)
pq = trimesh.proximity.ProximityQuery(B)
inside = trimesh.ray.ray_triangle.RayMeshIntersector(B).contains_points(P) if B.is_watertight else None
if inside is None:
    Bw = B.convex_hull if False else trimesh.Trimesh(*trimesh.remesh.subdivide(B.vertices, B.faces))
    vx = Bw.voxelized(h); M = vx.matrix
    M = ndi.binary_erosion(ndi.binary_fill_holes(ndi.binary_dilation(np.pad(M, 3), iterations=2)), iterations=2)
    pts = vx.indices_to_points(np.argwhere(M) - 3)
    inside = np.zeros(len(P), bool); ijk = np.round((pts - org) / h).astype(int)
    ok = np.all((ijk >= 0) & (ijk < np.array(X.shape)), 1); ijk = ijk[ok]
    I = np.zeros(X.shape, bool); I[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = True
else: I = inside.reshape(X.shape)
I = ndi.binary_closing(I, iterations=2)
D = ndi.distance_transform_edt(I) * h
# szum na fałdy błony śluzowej
nz = ndi.gaussian_filter(rng.normal(size=X.shape), 3.2); nz = (nz - nz.mean()) / nz.std()
# trójkąt pęcherza (płaszczyzna przez ujścia i szyjkę)
tri = np.array([UO['R'], UO['L'], NECK]); tri = tri.mean(0) + (tri - tri.mean(0)) * 1.25
def in_tri(p, a, b, c, pad=2.0):
    n = np.cross(b - a, c - a); n /= np.linalg.norm(n)
    q = p - np.outer((p - a) @ n, n)
    def side(u, v, w): return np.cross(v - u, q - u) @ n
    cen = (a + b + c) / 3; s = [side(a, b, c), side(b, c, a), side(c, a, b)]
    near = np.abs((p - a) @ n) < 9
    return near & (s[0] > -pad * np.linalg.norm(b - a)) & (s[1] > -pad * np.linalg.norm(c - b)) & (s[2] > -pad * np.linalg.norm(a - c))
TRI = in_tri(P, *tri, pad=0.0).reshape(X.shape)
YCUT = -92.0   # otwarcie: usunięta przednia część ściany
post = (Y > YCUT)
WALL = 3.2
near_o = (np.min([np.linalg.norm(P - u, axis=1) for u in UO.values()], 0) < 5).reshape(X.shape)
fold = np.clip(nz, 0, None) * 1.4 * (~TRI) * (~near_o)
mus = I & (D <= WALL - 0.9) & post
muc = I & (D > WALL - 0.9) & (D <= WALL + 0.5) & post
tri_m = muc & TRI
muc_f = muc & ~TRI
from scipy.ndimage import map_coordinates
def rugae(m):
    m = m.copy(); v = m.vertices; ijk = ((v - org) / h).T
    f = map_coordinates(nz, ijk, order=1, mode='nearest'); t = map_coordinates(TRI.astype(float) + near_o, ijk, order=1, mode='nearest')
    amp = np.clip(f - 0.2, 0, None) * 1.5 * np.clip(1 - t, 0, 1)
    m.vertices = v + m.vertex_normals * amp[:, None]; return smooth(m, 2)
def V(mask, s=0.8):
    m = vol_mesh(mask, org, h, sigma=s); return smooth(m, 6) if m is not None else m
# ujścia moczowodów i ujście wewnętrzne cewki – pierścienie na wewnętrznej powierzchni
def inner_pt(p):
    idx = np.argwhere(I & (np.abs(D - WALL) < 0.5)); pts = idx * h + org
    return pts[np.argmin(np.linalg.norm(pts - p, axis=1))]
def ring(c, nrm, r, rr):
    nrm = nrm / np.linalg.norm(nrm); a = np.cross(nrm, [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(nrm, a)
    t = np.linspace(0, 2 * np.pi, 33); pts = c + r * (np.outer(np.cos(t), a) + np.outer(np.sin(t), b))
    return sweep(pts, rr, sec=8, smooth=False)
cen = np.array(np.argwhere(I).mean(0)) * h + org
uo_m = {}
for s, p in UO.items():
    q = inner_pt(p); n_ = (cen - q) / np.linalg.norm(cen - q); uo_m[s] = ring(q + n_ * 0.6, q - cen, 2.0, 0.7)
nq = inner_pt(NECK); nn = (cen - nq) / np.linalg.norm(cen - nq); neck_m = ring(nq + nn * 1.3, nq - cen, 2.8, 0.8)
# części pęcherza (widok "Części") – podział powierzchni zewnętrznej
OUT = V(I, 1.0)
fc = OUT.triangles_center
apex = OUT.vertices[np.argmax(-OUT.vertices[:, 1] + 0.6 * OUT.vertices[:, 2])]
zc = OUT.centroid[2]
lab = np.full(len(fc), 'trzon', object)
lab[(fc[:, 1] > OUT.centroid[1] + 4) & (fc[:, 2] < zc + 4)] = 'dno'
lab[np.linalg.norm(fc - apex, axis=1) < 16] = 'szczyt'
lab[np.linalg.norm(fc - NECK, axis=1) < 11] = 'szyjka'
PART = {k: OUT.submesh([np.where(lab == k)[0]], append=True) for k in ['trzon', 'dno', 'szczyt', 'szyjka']}
# narządy sąsiednie
def clipz(m, z0=None, z1=None):
    if z0 is not None: m = slice_keep(m, [0, 0, z0], [0, 0, 1])
    if z1 is not None: m = slice_keep(m, [0, 0, z1], [0, 0, -1])
    return m
ure = {'R': clipz(bp('FJ3146'), None, 880), 'L': clipz(bp('FJ3144'), None, 880)}
uret = slice_keep(clipz(bp('FJ3148'), 770, 795), [0, -98, 0], [0, 1, 0])
dd = {'R': za('Ductus deferens.r', 'visc'), 'L': za('Ductus deferens.l', 'visc')}
dd = {k: slice_keep(slice_keep(v, [0, -120, 0], [0, 1, 0]), [0, 0, 780], [0, 0, 1]) for k, v in dd.items()}
allm = cat([B, bp('FJ3139')]); C = (allm.bounds[0] + allm.bounds[1]) / 2
T = lambda m: bp2t(m, C)
S = Sec('pecherz', src='BodyParts3D 4.0 (CC BY-SA 2.1 JP) / Z-Anatomy (CC BY-SA 4.0)', cap=9000)
PN = {'trzon': ('Trzon pęcherza', ['trzon']), 'dno': ('Dno pęcherza', ['dno']), 'szczyt': ('Szczyt pęcherza', ['szczyt', 'wierzchołek pęcherza']), 'szyjka': ('Szyjka pęcherza', ['szyjka'])}
PC = {'trzon': '#d98a6a', 'dno': '#b8664c', 'szczyt': '#e8b090', 'szyjka': '#a0503c'}
for k, m in PART.items():
    S.add(f'p_{k}', PN[k][0], T(m), PC[k], PN[k][1], ['Pęcherz moczowy'], region='pecherz', group='Części pęcherza', view='czesci', approx=True)
S.add('bl_miesniowa', 'Błona mięśniowa pęcherza', T(V(mus)), '#c7745c', ['błona mięśniowa', 'mięsień wypieracz', 'wypieracz'], ['Pęcherz moczowy'], region='pecherz', group='Ściana i wnętrze', view='wnetrze', approx=True)
S.add('bl_sluzowa', 'Błona śluzowa pęcherza (fałdy)', T(rugae(V(muc_f, 0.8))), '#f0b4a0', ['błona śluzowa', 'fałdy błony śluzowej', 'fałdy pęcherza'], ['Pęcherz moczowy'], region='pecherz', group='Ściana i wnętrze', view='wnetrze', approx=True)
S.add('trojkat', 'Trójkąt pęcherza', T(V(tri_m, 0.6)), '#f5d6a0', ['trójkąt pęcherzowy', 'trójkąt Lieutauda'], ['Pęcherz moczowy'], region='pecherz', group='Ściana i wnętrze', view='wnetrze', approx=True,
      info='Gładkie pole błony śluzowej między ujściami moczowodów a ujściem wewnętrznym cewki moczowej.')
S.add('ujscia_moczowodow', 'Ujście moczowodu', {k: T(v) for k, v in uo_m.items()}, '#7a3b8f', ['ujścia moczowodów', 'ujście moczowodowe'], ['Pęcherz moczowy'], region='pecherz', group='Ściana i wnętrze', view='wnetrze', approx=True,
      side_names={'R': 'prawe', 'L': 'lewe'})
S.add('ujscie_cewki', 'Ujście wewnętrzne cewki moczowej', T(neck_m), '#3f6fb0', ['ujście wewnętrzne cewki', 'ujście cewki'], ['Pęcherz moczowy'], region='pecherz', group='Ściana i wnętrze', view='wnetrze', approx=True)
S.add('prostata', 'Gruczoł krokowy', T(bp('FJ3139')), '#c99a6a', ['prostata', 'stercz'], region='okolica', group='Narządy sąsiednie')
S.add('cewka_sterczowa', 'Cewka moczowa – część sterczowa', T(uret), '#e9d27f', ['część sterczowa cewki', 'cewka sterczowa', 'cewka moczowa'], region='okolica', group='Narządy sąsiednie')
S.add('pecherzyki_nasienne', 'Pęcherzyki nasienne', {'R': T(bp('FJ3143')), 'L': T(bp('FJ3137'))}, '#b6a35a', ['pęcherzyk nasienny'], region='okolica', group='Narządy sąsiednie', side_names={'R': 'prawy', 'L': 'lewy'})
S.add('nasieniowody', 'Nasieniowód', {k: T(v) for k, v in dd.items()}, '#d7c9a0', ['nasieniowody'], region='okolica', group='Narządy sąsiednie', side_names={'R': 'prawy', 'L': 'lewy'})
S.add('moczowody', 'Moczowód', {k: T(v) for k, v in ure.items()}, '#efd77c', ['moczowody'], region='okolica', group='Narządy sąsiednie', side_names={'R': 'prawy', 'L': 'lewy'})
S.context(T(bp('FJ3288', 'FJ3152')), '#e6dcc4', glass=True, cap=12000)
S.context(T(clipz(bp('FJ2571'), None, 860)), '#b98a7a', glass=True, cap=3000)
S.export()
