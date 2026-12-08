# F. Układ rozrodczy męski – przekrój pośrodkowy (lewa połowa), BodyParts3D 4.0 + Z-Anatomy; moszna, napletek, gruczoł opuszkowo-cewkowy,
# więzadła, spojenie i ciało krocza – modele uproszczone (granice przybliżone).
from lib5 import *
import pickle
S4 = pickle.load(open('S4.pkl', 'rb'))
h = 0.8
def solid(m, hh=h, s=0.8, cut=None):
    vx = m.voxelized(hh); M = np.pad(vx.matrix, 4)
    M = ndi.binary_erosion(ndi.binary_fill_holes(ndi.binary_dilation(M, iterations=2)), iterations=2) | M
    org = vx.indices_to_points(np.array([[-4, -4, -4]]))[0]
    if cut is not None:
        xs = org[0] + np.arange(M.shape[0]) * hh; M = M & (xs >= cut)[:, None, None]
    return smooth(vol_mesh(M, org, hh, sigma=s), 4)
def half(m, x0=0.0): return slice_keep(m, [x0, 0, 0], [1, 0, 0], cap=True)
CC, CS, GL = bp('FJ3132'), bp('FJ3133'), bp('FJ3134')
# powłoki: skóra prącia + napletek, moszna – z pola odległości
lo = np.minimum.reduce([CC.bounds[0], GL.bounds[0], bp('FJ3142').bounds[0]]) - 10; hi = np.maximum.reduce([CC.bounds[1], GL.bounds[1], bp('FJ3138').bounds[1]]) + 10
X, Y, Z, org, _ = grid(lo, hi, h); P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
def mask_of(m):
    vx = m.voxelized(h); M = np.pad(vx.matrix, 3)
    M = ndi.binary_erosion(ndi.binary_fill_holes(ndi.binary_dilation(M, iterations=2)), iterations=2) | M
    pts = vx.indices_to_points(np.argwhere(M) - 3); ijk = np.round((pts - org) / h).astype(int)
    ok = np.all((ijk >= 0) & (ijk < np.array(X.shape)), 1); ijk = ijk[ok]; O = np.zeros(X.shape, bool); O[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = True; return O
Mpen = mask_of(cat([CC, CS, GL])); Mgl = mask_of(GL)
Dp = ndi.distance_transform_edt(~Mpen) * h
skin = (Dp > 1.6) & (Dp < 3.0) & (Z < 785) & (Y < -112)
Dg = ndi.distance_transform_edt(~Mgl) * h
prep = skin & (Dg < 5.0)
skin_p = skin & ~prep
Mtes = mask_of(cat([bp('FJ3142'), bp('FJ3138'), bp('FJ3141'), bp('FJ3136')]))
Dt = ndi.distance_transform_edt(~ndi.binary_closing(ndi.binary_dilation(Mtes, iterations=4), iterations=6)) * h
scr = (Dt > 0.5) & (Dt < 2.2) & (Z < 735)
# bez przegrody (zasłaniałaby jądro w przekroju)
#scr |= (np.abs(X) < 0.8) & (Dt == 0) & (Z < 728) & ~ndi.binary_dilation(Mtes, iterations=2)   # przegroda moszny
def VM(mask, s=0.7, cut=None):
    if cut is not None: mask = mask & (X >= cut)
    m = vol_mesh(mask, org, h, sigma=s); return smooth(m, 3) if m is not None else None
# punkty orientacyjne
v = CC.vertices; sel = (v[:, 1] > -152) & (v[:, 1] < -142); dors = v[sel][np.argmax(v[sel][:, 2])]
symph = ell([0, -119, 791], [3.4, 10, 13])
lig_inf = sweep(np.array([[-10, -116, 777], [-4, -118, 773.5], [0, -118.5, 772.8], [4, -118, 773.5], [10, -116, 777]]), 2.0)
lig_susp = hull_ = trimesh.convex.convex_hull(np.array([[-1.5, -131, 793], [1.5, -131, 793], [-1.5, -131, 781], [1.5, -131, 781],
                                                         [-1.5, dors[1] + 4, dors[2] + 1.5], [1.5, dors[1] + 4, dors[2] + 1.5], [-1.5, dors[1] - 2, dors[2] + 1.5], [1.5, dors[1] - 2, dors[2] + 1.5]], float))
perin = ell([0, -63, 762], [7, 8, 6.5])
cowper = ell([6, -83, 766], [3.2, 3.2, 3.0])
def clipz(m, z0=None, z1=None):
    if z0 is not None: m = slice_keep(m, [0, 0, z0], [0, 0, 1])
    if z1 is not None: m = slice_keep(m, [0, 0, z1], [0, 0, -1])
    return m
CTR = np.array([0.0, -95, 770]); C = CTR
T = lambda m: bp2t(m, C)
S = Sec('meski', src='BodyParts3D 4.0 (CC BY-SA 2.1 JP) / Z-Anatomy (CC BY-SA 4.0)', cap=7000)
G1, G2, G3 = 'Gonada i drogi nasienne', 'Prącie i moszna', 'Narządy sąsiednie'
S.add('jadro', 'Jądro', T(bp('FJ3138')), '#e7d4a8', ['jądra'], region='gonada', group=G1, info='Pokazano lewe jądro (przekrój pośrodkowy – lewa połowa ciała).')
S.add('najadrze', 'Najądrze', T(bp('FJ3136')), '#c6a35c', [], region='gonada', group=G1)
S.add('nasieniowod', 'Nasieniowód', T(za('Ductus deferens.l', 'visc')), '#d7c9a0', ['nasieniowody'], region='gonada', group=G1)
S.add('pecherzyk_nasienny', 'Pęcherzyk nasienny', T(bp('FJ3137')), '#b6a35a', ['pęcherzyki nasienne'], region='gonada', group=G1)
S.add('prostata', 'Gruczoł krokowy', T(solid(bp('FJ3139'), cut=0.0)), '#c99a6a', ['prostata', 'stercz'], region='gonada', group=G1)
S.add('cowper', 'Gruczoł opuszkowo-cewkowy (Cowpera)', T(cowper), '#a07ac0', ['gruczoł opuszkowo-cewkowy', 'gruczoł Cowpera', 'gruczoły Cowpera'], region='gonada', group=G1, approx=True)
S.add('cewka', 'Cewka moczowa', T(bp('FJ3148')), '#f0d84a', ['cewka'], region='gonada', group=G1)
S.add('cialo_jamiste', 'Ciało jamiste prącia', T(solid(CC, cut=0.0)), '#c86a6a', ['ciała jamiste', 'ciało jamiste'], ['Prącie'], region='pracie', group=G2)
S.add('cialo_gabczaste', 'Ciało gąbczaste prącia', T(solid(CS, cut=0.0)), '#e09a8a', ['ciało gąbczaste'], ['Prącie'], region='pracie', group=G2)
S.add('zoladz', 'Żołądź prącia', T(solid(GL, cut=0.0)), '#e8a0a8', ['żołądź'], ['Prącie'], region='pracie', group=G2)
S.add('pracie', 'Prącie', T(VM(skin_p, cut=0.0)), '#e3c0a8', ['penis', 'skóra prącia'], region='pracie', group=G2, approx=True,
      info='Zaznaczone jako powłoka skórna trzonu; wewnątrz ciała jamiste i ciało gąbczaste.')
S.add('napletek', 'Napletek', T(VM(prep, cut=0.0)), '#d8a890', [], ['Prącie'], region='pracie', group=G2, approx=True)
S.add('moszna', 'Moszna', T(VM(scr, cut=20.5)), '#cfa58e', [], region='pracie', group=G2, approx=True, info='Model uproszczony: worek skórny otaczający jądro i najądrze.')
S.add('pecherz', 'Pęcherz moczowy', T(solid(bp('FJ3149'), cut=0.0)), '#d98a6a', ['pęcherz'], region='sasiednie', group=G3)
S.add('moczowod', 'Moczowód', T(clipz(bp('FJ3144'), None, 900)), '#efd77c', ['moczowody'], region='sasiednie', group=G3)
pub = bp('FJ3288'); pv = pub.triangles_center; keep = (pv[:, 1] < -95) & (pv[:, 2] < 830)
S.add('kosc_lonowa', 'Kość łonowa', T(pub.submesh([np.where(keep)[0]], append=True)), '#e9dfc6', ['kość łonowa lewa'], region='sasiednie', group=G3)
S.add('spojenie', 'Spojenie łonowe', T(half(symph)), '#9fc4d8', ['spojenie'], region='sasiednie', group=G3, approx=True)
S.add('wiez_wieszadlowe', 'Więzadło wieszadłowe prącia', T(half(lig_susp)), '#7fb08a', ['więzadło wieszadłowe'], region='sasiednie', group=G3, approx=True)
S.add('wiez_lonowe_dolne', 'Więzadło łonowe dolne', T(half(lig_inf)), '#5f9a8a', ['więzadło łukowate łonowe', 'więzadło łonowe łukowate'], region='sasiednie', group=G3, approx=True)
S.add('cialo_krocza', 'Ciało krocza', T(half(perin)), '#8a7fb8', ['środek ścięgnisty krocza'], region='sasiednie', group=G3, approx=True)
S.add('odbytnica', 'Odbytnica', T(half(cat([S4['odbytnica']['mesh'], S4['banka_odbytnicy']['mesh']]))), '#b98a7a', ['bańka odbytnicy'], region='sasiednie', group=G3)
S.add('odbyt', 'Odbyt (kanał odbytu)', T(half(S4['kanal_odbytu']['mesh'])), '#9c6a5e', ['odbyt', 'kanał odbytu', 'kanał odbytniczy'], region='sasiednie', group=G3)
S.add('esica', 'Esica', T(clipz(S4['okreznica_esowata']['mesh'], None, 880)), '#c9a06a', ['okrężnica esowata'], region='sasiednie', group=G3)
S.context(T(slice_keep(pub.submesh([np.where(~keep)[0]], append=True), [0, 0, 760], [0, 0, 1])), '#e9dfc6', glass=True, cap=6000)
S.context(T(bp('FJ3393')), '#e9dfc6', glass=True, cap=6000)
S.export()
