# K. Serce – Z-Anatomy (CardioVascular) + płatki przednie zastawek z BodyParts3D (dopasowane przesunięciem).
from lib5 import *
Z = lambda n: za(n, 'cardio')
def off_fit(bp_ref, za_ref):  # przesunięcie BP -> Z-Anatomy na podstawie pary odpowiadających siatek
    return za_ref.centroid - bp_ref.centroid
def clipz(m, z0=None, z1=None):
    if z0 is not None: m = slice_keep(m, [0, 0, z0], [0, 0, 1])
    if z1 is not None: m = slice_keep(m, [0, 0, z1], [0, 0, -1])
    return m
LV, RV = Z('Left ventricle'), Z('Right ventricle')
# przegroda międzykomorowa: część ściany lewej komory leżąca przy prawej komorze (granice przybliżone)
from scipy.spatial import cKDTree
tr = cKDTree(RV.vertices); d, _ = tr.query(LV.triangles_center)
sep_f = d < 7.0
SEP = LV.submesh([np.where(sep_f)[0]], append=True); LVw = LV.submesh([np.where(~sep_f)[0]], append=True)
mit_post = Z('Posterior leaflet of left atrioventricular valve'); tri_sept = Z('Septal leaflet of right atrioventricular valve')
mit_ant = bp('FJ2420'); mit_ant.vertices += off_fit(bp('FJ2432'), mit_post)
tri_ant = bp('FJ2421'); tri_ant.vertices += off_fit(bp('FJ2436'), tri_sept)
pap = {'P': cat([Z('Anterior papillary muscle of right ventricle'), Z('Inferior papillary muscle of right ventricle'), Z('Septal papillary muscle of right ventricle')]),
       'L': Z('Inferior papillary muscle of left ventricle')}
# struny ścięgniste: w Z-Anatomy płatki zastawek przedsionkowo-komorowych mają przyrośnięte nici.
# Dzielimy siatkę płatków: ściany leżące dalej niż ~45% drogi od pierścienia do mięśni brodawkowatych = struny (granice przybliżone).
def split_chords(leaf, papm, frac=0.22):
    pc = papm.centroid; v = leaf.vertices; dd = np.linalg.norm(v - pc, axis=1)
    top = v[dd > np.percentile(dd, 85)].mean(0); ax = pc - top; L = np.linalg.norm(ax); ax /= L
    t = (leaf.triangles_center - top) @ ax / L
    f = t > frac
    return leaf.submesh([np.where(~f)[0]], append=True), (leaf.submesh([np.where(f)[0]], append=True) if f.any() else None)
TRI = cat([Z('Inferior leaflet of right atrioventricular valve'), tri_sept])
tri_v, tri_c = split_chords(TRI, pap['P']); mit_v, mit_c = split_chords(mit_post, pap['L'])
ch = {'P': tri_c, 'L': mit_c}
allm = cat([LV, RV, Z('Left atrium'), Z('Right atrium')]); C = (allm.bounds[0] + allm.bounds[1]) / 2
T = lambda m: bp2t(m, C)
S = Sec('serce', src='Z-Anatomy (CC BY-SA 4.0); płatki przednie zastawek: BodyParts3D 4.0', cap=8000)
PL = {'P': 'prawa część serca', 'L': 'lewa część serca'}
S.add('przedsionek_prawy', 'Przedsionek prawy', T(Z('Right atrium')), '#5d7fc9', ['prawy przedsionek'], region='jamy', group='Jamy serca')
S.add('przedsionek_lewy', 'Przedsionek lewy', T(Z('Left atrium')), '#d0675e', ['lewy przedsionek'], region='jamy', group='Jamy serca')
S.add('komora_prawa', 'Komora prawa', T(RV), '#7c97d6', ['prawa komora'], region='jamy', group='Jamy serca')
S.add('komora_lewa', 'Komora lewa', T(LVw), '#c4473d', ['lewa komora'], region='jamy', group='Jamy serca')
S.add('przegroda', 'Przegroda międzykomorowa', T(SEP), '#a83a5a', ['przegroda komorowa', 'przegroda międzykomorowa serca'], region='jamy', group='Jamy serca', approx=True,
      info='Wyznaczona jako część ściany lewej komory przylegająca do prawej komory.')
S.add('aorta', 'Aorta', T(cat([Z('Ascending aorta'), Z('Aortic arch'), clipz(Z('Thoracic aorta'), 1200)])), '#d63a2f', ['aorta wstępująca', 'łuk aorty', 'tętnica główna'], region='naczynia', group='Naczynia')
S.add('pien_plucny', 'Pień płucny', T(cat([Z('Pulmonary trunk'), Z('Bifurcation of pulmonary trunk')])), '#4b6fd0', ['pień płucny serca', 'tętnica płucna'], region='naczynia', group='Naczynia')
S.add('zyla_glowna_gorna', 'Żyła główna górna', T(Z('Superior vena cava')), '#2f56a8', ['żyła czcza górna'], region='naczynia', group='Naczynia')
S.add('zyla_glowna_dolna', 'Żyła główna dolna', T(clipz(Z('Inferior vena cava (thoracic part)'), 1150)), '#2f56a8', ['żyła czcza dolna'], region='naczynia', group='Naczynia')
S.add('zyly_plucne', 'Żyły płucne', {'P': T(cat([Z('Right superior pulmonary vein'), Z('Right inferior pulmonary vein')])), 'L': T(cat([Z('Left superior pulmonary vein'), Z('Left inferior pulmonary vein')]))},
      '#d9625a', ['żyła płucna', 'żyły płucne prawe', 'żyły płucne lewe'], region='naczynia', group='Naczynia', side_names={'P': 'prawe', 'L': 'lewe'})
S.add('t_wiencowe', 'Tętnice wieńcowe', {'P': T(cat([Z('Right coronary artery'), Z('Right inferolateral branch of right coronary artery')])),
      'L': T(cat([Z('Left coronary artery'), Z('Anterior interventricular artery'), Z('Circumflex artery of heart'), Z('Septal branches of anterior interventricular artery')]))},
      '#ff5a3c', ['tętnica wieńcowa', 'tętnica wieńcowa prawa', 'tętnica wieńcowa lewa', 'naczynia wieńcowe'], region='naczynia', group='Naczynia', side_names={'P': 'prawa', 'L': 'lewa'})
S.add('zastawka_trojdzielna', 'Zastawka trójdzielna', T(cat([tri_v, tri_ant])), '#f1e4c4', ['zastawka przedsionkowo-komorowa prawa', 'zastawka trójdzielna serca'], region='wnetrze', group='Wnętrze serca')
S.add('zastawka_dwudzielna', 'Zastawka dwudzielna', T(cat([mit_v, mit_ant])), '#f1e4c4', ['zastawka mitralna', 'zastawka przedsionkowo-komorowa lewa'], region='wnetrze', group='Wnętrze serca')
S.add('m_brodawkowate', 'Mięśnie brodawkowate', {k: T(v) for k, v in pap.items()}, '#b23a3a', ['mięsień brodawkowaty'], region='wnetrze', group='Wnętrze serca', side_names={'P': 'prawa komora', 'L': 'lewa komora'})
S.add('struny', 'Struny ścięgniste', {k: T(v) for k, v in ch.items()}, '#e0b84a', ['nici ścięgniste', 'struna ścięgnista'], region='wnetrze', group='Wnętrze serca', approx=True,
      side_names={'P': 'prawa komora', 'L': 'lewa komora'}, info='Wydzielone z siatek płatków zastawek (część bliżej mięśni brodawkowatych).')
# tło: zastawki półksiężycowate, zatoka wieńcowa, tętnice płucne, pień ramienno-głowowy, żyły ramienno-głowowe
S.context(T(cat([Z(n) for n in ['Anterior semilunar leaflet of pulmonary valve', 'Left semilunar leaflet of pulmonary valve', 'Right semilunar leaflet of pulmonary valve', 'Left coronary leaflet', 'Right coronary leaflet', 'Non-coronary leaflet']])), '#e9dcc0')
S.context(T(cat([Z('Left pulmonary artery'), Z('Right pulmonary artery')])), '#6d86c9')
S.context(T(cat([Z('Brachiocephalic trunk')])), '#d9706a')
S.context(T(cat([Z('Coronary sinus'), Z('Inferior vein of left ventricle')])), '#5470b0')
S.export()
