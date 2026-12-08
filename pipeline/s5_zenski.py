# E. Układ rozrodczy żeński – model uproszczony (narządy wymodelowane) w miednicy BodyParts3D 4.0; przekrój pośrodkowy, lewa połowa.
from lib5 import *
import pickle
S4 = pickle.load(open('S4.pkl', 'rb'))
h = 0.8
lo = np.array([-30.0, -150, 735]); hi = np.array([75.0, -30, 885])
X, Y, Z, org, _ = grid(lo, hi, h); P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
def path_samples(pts, n=80):
    return catmull(np.array(pts, float), n)
def blob(path, rx, rt, n=70):
    """Suma elipsoid wzdłuż osi: rx(t) – szerokość (oś x), rt(t) – grubość w płaszczyźnie strzałkowej. Zwraca maskę i parametr t."""
    A = path_samples(path, n); tt = np.linspace(0, 1, len(A))
    best = np.full(len(P), np.inf); tpar = np.zeros(len(P))
    for a, t in zip(A, tt):
        q = ((P[:, 0] - a[0]) / rx(t)) ** 2 + ((P[:, 1] - a[1]) / rt(t)) ** 2 + ((P[:, 2] - a[2]) / rt(t)) ** 2
        m = q < best; best[m] = q[m]; tpar[m] = t
    return (best <= 1).reshape(X.shape), tpar.reshape(X.shape)
UAX = [[0, -50, 789], [0, -55, 801], [0, -62, 816], [0, -72, 834], [0, -84, 853]]
def u_rx(t): return 11 + 14 * np.clip((t - 0.3) / 0.5, 0, 1) ** 0.7 - 2 * np.clip((t - 0.85) / 0.15, 0, 1)
def u_rt(t): return 9.5 + 9 * np.clip((t - 0.3) / 0.35, 0, 1) ** 0.8
UT, Tu = blob(UAX, u_rx, u_rt)
CAV, _ = blob(UAX[:4] + [[0, -80, 847]], lambda t: 2.0 + 15 * np.clip((t - 0.35) / 0.6, 0, 1) ** 1.3, lambda t: 1.6 + 1.2 * np.clip((t - 0.35) / 0.6, 0, 1))
CAV &= UT
ENDO = ndi.binary_dilation(CAV, iterations=3) & UT & ~CAV & (Tu > 0.33)
MYO = UT & ~CAV & ~ENDO
VAX = [[0, -50, 795], [0, -60, 778], [0, -74, 766], [0, -90, 756], [0, -104, 749]]
VG, Tv = blob(VAX, lambda t: 15 - 3 * t, lambda t: 9 - 2 * t)
VL, _ = blob(VAX, lambda t: 11 - 3 * t, lambda t: 5.5 - 3.5 * np.clip(t * 3, 0, 1))
VL |= VG & ndi.binary_dilation(UT & (Tu < 0.1), iterations=4)   # sklepienia wokół części pochwowej szyjki
VWALL = VG & ~VL & ~UT
cerv_c = np.array(UAX[0])
ANT_F = VWALL & (Tv < 0.22) & (Y < cerv_c[1] - 3)
VW = VWALL & ~ANT_F & (Tv < 0.985)
INTRO = VWALL & (Tv >= 0.985)
def VM(mask, s=0.7, it=3):
    mask = mask & (X >= 0)
    m = vol_mesh(mask, org, h, sigma=s); return smooth(m, it) if m is not None else None
def half(m, x0=0.0): return slice_keep(m, [x0, 0, 0], [1, 0, 0], cap=True)
# części macicy
SZY = MYO & (Tu < 0.3); DNO = MYO & (Tu > 0.86); TRZ = MYO & ~SZY & ~DNO
# przydatki lewe
cornu = np.array([19.0, -80, 850])
ov = ell([44, -54, 852], [8, 14, 9])
tube_p = np.array([cornu, [30, -78, 860], [44, -72, 868], [55, -60, 868], [57, -48, 860]])
tube = sweep(catmull(tube_p, 10), 2.6)
inf_c = np.array([56, -44, 857]); inf_d = np.array([0.1, 0.6, -0.5]); inf_d /= np.linalg.norm(inf_d)
lejek = trimesh.creation.cone(radius=7, height=9, sections=24)
lejek.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], -inf_d)); lejek.apply_translation(inf_c + inf_d * 9)
lejek = cat([lejek])
fimb = []
rng = np.random.default_rng(2)
a = np.cross(inf_d, [1, 0, 0]); a /= np.linalg.norm(a); b = np.cross(inf_d, a)
for k in range(9):
    ang = 2 * np.pi * k / 9; base = inf_c + inf_d * 9 + 6.5 * (np.cos(ang) * a + np.sin(ang) * b)
    tip = base + inf_d * rng.uniform(5, 9) + 3 * (np.cos(ang) * a + np.sin(ang) * b)
    fimb.append(sweep(np.array([base, (base + tip) / 2 + rng.normal(size=3), tip]), 0.9, sec=6))
fimb = cat(fimb)
lig_ov = sweep(catmull(np.array([[17, -74, 843], [28, -66, 846], [37, -59, 849]]), 8), 2.0)
# zewnętrzne
clit = cat([ell([0, -134, 765], [3.2, 3.6, 3.6]), sweep(np.array([[0, -133, 767], [0, -127, 774], [0, -121, 779]]), 2.6)])
labia = sweep(catmull(np.array([[5.5, -136, 760], [7.5, -122, 752], [7.5, -108, 747], [5, -96, 746]]), 10), 2.4)
labia.vertices[:, 0] = 5 + (labia.vertices[:, 0] - 6.5) * 0.45   # spłaszczenie (cienki fałd)
bart = ell([9, -94, 751], [3.5, 4.5, 3.5])
ddv = sweep(np.array([[0, -131, 771.5], [0, -124, 775.5], [0, -116, 776], [0, -110, 777.5]]), 1.5)
uret = sweep(catmull(np.array([[-1, -80, 793], [-0.5, -96, 782], [0, -108, 771], [0, -115, 763]]), 10), 3.0)
uret_or = sweep(np.array([[0, -116, 761.8] + 3.2 * np.array([0, np.cos(t), np.sin(t)]) * [0, 0.5, 1] for t in np.linspace(0, 2 * np.pi, 25)]), 0.7, sec=6, smooth=False)
symph = ell([0, -119, 791], [3.4, 10, 13])
def clipz(m, z0=None, z1=None):
    if z0 is not None: m = slice_keep(m, [0, 0, z0], [0, 0, 1])
    if z1 is not None: m = slice_keep(m, [0, 0, z1], [0, 0, -1])
    return m
C = np.array([10.0, -90, 800]); T = lambda m: bp2t(m, C)
S = Sec('zenski', src='Model uproszczony (opracowanie własne) w miednicy BodyParts3D 4.0 (CC BY-SA 2.1 JP)', cap=7000)
G1, G2, G3 = 'Narządy płciowe wewnętrzne', 'Narządy płciowe zewnętrzne', 'Narządy sąsiednie'
UM = ['Macica']
S.add('jajnik', 'Jajnik', T(ov), '#e9c27a', ['jajniki'], region='wewn', group=G1, approx=True)
S.add('jajowod', 'Jajowód', T(tube), '#e48fb0', ['jajowody', 'trąbka maciczna'], region='wewn', group=G1, approx=True)
S.add('lejek', 'Lejek jajowodu', T(lejek), '#d070a0', ['lejek'], ['Jajowód'], region='wewn', group=G1, approx=True)
S.add('strzepki', 'Strzępki jajowodu', T(fimb), '#b65a90', ['strzępki'], ['Jajowód'], region='wewn', group=G1, approx=True)
S.add('wiez_jajnika', 'Więzadło właściwe jajnika', T(lig_ov), '#8fb08a', ['więzadło jajnika'], region='wewn', group=G1, approx=True)
S.add('dno_macicy', 'Dno macicy', T(VM(DNO)), '#d0706a', ['dno'], UM, region='wewn', group=G1, approx=True)
S.add('trzon_macicy', 'Trzon macicy', T(VM(TRZ)), '#c45f5a', ['trzon'], UM, region='wewn', group=G1, approx=True)
S.add('szyjka_macicy', 'Szyjka macicy', T(VM(SZY)), '#a84f4c', ['szyjka'], UM, region='wewn', group=G1, approx=True)
S.add('endometrium', 'Błona śluzowa macicy', T(VM(ENDO, 0.6)), '#f3a0a8', ['endometrium', 'błona śluzowa'], UM, region='wewn', group=G1, approx=True)
S.add('pochwa', 'Pochwa', T(VM(VW)), '#e3a39a', [], region='wewn', group=G1, approx=True)
S.add('sklepienie', 'Sklepienie przednie pochwy', T(VM(ANT_F, 0.6)), '#f0c070', ['sklepienie pochwy'], ['Pochwa'], region='wewn', group=G1, approx=True)
S.add('ujscie_pochwy', 'Ujście pochwy', T(VM(INTRO, 0.6, 1)), '#9a5ab0', ['wejście do pochwy'], ['Pochwa'], region='zewn', group=G2, approx=True)
S.add('lechtaczka', 'Łechtaczka', T(half(clit)), '#e07a9a', [], region='zewn', group=G2, approx=True)
S.add('wargi_mniejsze', 'Wargi sromowe mniejsze', T(labia), '#e8a8a0', ['warga sromowa mniejsza'], region='zewn', group=G2, approx=True)
S.add('bartholin', 'Gruczoł przedsionkowy większy (Bartholina)', T(bart), '#8a7fc8', ['gruczoł Bartholina', 'gruczoł przedsionkowy większy'], region='zewn', group=G2, approx=True)
S.add('zyla_lechtaczki', 'Żyła grzbietowa głęboka łechtaczki', T(half(ddv, -0.3)), '#3f62b0', ['żyła grzbietowa łechtaczki'], region='zewn', group=G2, approx=True)
BL = bp('FJ3149'); BL.vertices = (BL.vertices - [0, -81, 790]) * [0.85, 0.8, 0.75] + [0, -88, 790]
S.add('pecherz', 'Pęcherz moczowy', T(half(BL)), '#d9a06a', ['pęcherz'], region='sasiednie', group=G3)
S.add('cewka', 'Cewka moczowa', T(half(uret, -0.3)), '#f0d84a', ['cewka'], region='sasiednie', group=G3, approx=True)
S.add('ujscie_cewki', 'Ujście zewnętrzne cewki moczowej', T(uret_or), '#3f8fb0', ['ujście cewki', 'ujście zewnętrzne cewki'], region='zewn', group=G2, approx=True)
pub = bp('FJ3288'); pv = pub.triangles_center; keep = (pv[:, 1] < -95) & (pv[:, 2] < 830)
S.add('kosc_lonowa', 'Kość łonowa', T(pub.submesh([np.where(keep)[0]], append=True)), '#e9dfc6', ['kość łonowa lewa'], region='sasiednie', group=G3)
S.add('spojenie', 'Spojenie łonowe', T(half(symph)), '#9fc4d8', ['spojenie'], region='sasiednie', group=G3, approx=True)
S.add('odbytnica', 'Odbytnica', T(half(cat([S4['odbytnica']['mesh'], S4['banka_odbytnicy']['mesh']]))), '#b98a7a', ['bańka odbytnicy'], region='sasiednie', group=G3)
S.add('odbyt', 'Odbyt (kanał odbytu)', T(half(S4['kanal_odbytu']['mesh'])), '#9c6a5e', ['odbyt', 'kanał odbytu'], region='sasiednie', group=G3)
S.add('esica', 'Esica', T(half(clipz(S4['okreznica_esowata']['mesh'], None, 880))), '#c9a06a', ['okrężnica esowata'], region='sasiednie', group=G3)
S.add('n_biodrowe', 'Naczynia biodrowe zewnętrzne', {'A': T(bp('FJ3466')), 'V': T(bp('FJ3484', 'FJ3522', 'FJ3523', 'FJ3524'))}, '#c0504a', ['tętnica biodrowa zewnętrzna', 'żyła biodrowa zewnętrzna', 'naczynia biodrowe'],
      region='sasiednie', group=G3, side_names={'A': 'tętnica', 'V': 'żyła'})
S.context(T(slice_keep(pub.submesh([np.where(~keep)[0]], append=True), [0, 0, 760], [0, 0, 1])), '#e9dfc6', glass=True, cap=6000)
S.context(T(bp('FJ3393')), '#e9dfc6', glass=True, cap=6000)
S.export()
