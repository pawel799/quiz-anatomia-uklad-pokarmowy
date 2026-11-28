# Runda 3: usunięcie zębów, nowe struktury z karty pracy, pola parent (nazwy nadrzędne akceptowane w quizie)
import pickle, numpy as np, trimesh
from lib import bp
S = pickle.load(open('S.pkl','rb'))
BP='BodyParts3D'; DER='pochodna (BodyParts3D/Z-Anatomy)'
order = list(S.keys())
def add(id, mesh, name, region, group, src, color, syn=(), approx=False, hidden=False, after=None, parts=None, parent=None):
    if mesh is not None: mesh = mesh.copy(); mesh.merge_vertices()
    S[id] = dict(mesh=mesh, parts=parts, name=name, syn=list(syn), region=region, group=group, src=src, color=color,
                 approx=approx, hidden=hidden, muscle=False, nodec=approx, alt=None, parent=parent)
    if id in order: return
    if after and after in order: order.insert(order.index(after)+1, id)
    else: order.append(id)
def ell(c, r, sub=3):
    m = trimesh.creation.icosphere(subdivisions=sub); m.vertices *= np.asarray(r, float); m.vertices += np.asarray(c, float); return m

# 1. zęby out
for k in [k for k in order if S[k]['group'] == 'Zęby']:
    S.pop(k); order.remove(k)

# 2. nowe struktury
add('sledziona', bp('FJ2561'), 'Śledziona', 'brzuch', 'Śledziona (narząd układu chłonnego)', BP, '#8e3b5a',
    syn=[], after='okreznica_esowata')
lar = bp('FJ2808','FJ2440','FJ2775','FJ2792','FJ2786','FJ2804','FJ2790')
add('krtan', lar, 'Krtań', 'gardlo', 'Krtań', BP, '#c9b9a0', syn=['chrząstki krtani','krtań z chrząstkami'], after='naglosnia')
add('kosc_gnykowa', bp('FJ2772'), 'Kość gnykowa', 'gardlo', 'Kości (punkty orientacyjne)', BP, '#e8e0c8', syn=['gnykowa'], after='krtan')
add('t_watrobowa_wlasciwa', bp('FJ3081'), 'Tętnica wątrobowa właściwa', 'watroba', 'Naczynia', BP, '#d0342c', syn=['tętnica wątrobowa'], after='zyla_wrotna')
add('t_watrobowa_wspolna', bp('FJ3078'), 'Tętnica wątrobowa wspólna', 'watroba', 'Naczynia', BP, '#e0503f', after='t_watrobowa_wlasciwa')
S['zyla_wrotna']['hidden'] = False

# ujście gardłowe trąbki słuchowej (parzyste) – boczna ściana części nosowej gardła
nph = S['gardlo_nosowa']['mesh']; V = nph.vertices
zc = V[:,2].min() + 0.55*np.ptp(V[:,2]); yc = V[:,1].min() + 0.45*np.ptp(V[:,1])
parts = {}
for side, sgn in (('R', -1), ('L', 1)):
    band = V[abs(V[:,2]-zc) < 3]
    x = band[:,0].min() if sgn < 0 else band[:,0].max()
    ring = trimesh.creation.torus(major_radius=3.6, minor_radius=1.6, major_sections=24, minor_sections=10)
    ring.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [0,1,0]))
    ring.vertices += [x, yc, zc]
    parts[side] = ring
add('ujscie_trabki', None, 'Ujście gardłowe trąbki słuchowej', 'gardlo', 'Gardło', DER, '#f2c14e',
    syn=['ujście trąbki słuchowej','ujście gardłowe trąbki Eustachiusza','ujście trąbki Eustachiusza'], approx=True,
    after='migdalek_gardlowy', parts=parts)

# mięso podjęzykowe (parzyste) – przy ujściu przewodu ślinianki podżuchwowej
parts = {}
for side, k in (('R','przew_podzuchwowy_p'), ('L','przew_podzuchwowy_l')):
    v = S[k]['mesh'].vertices; e = v[v[:,1].argmin()]
    parts[side] = ell(e + [0, -1.5, 1.5], [2.6, 2.2, 1.8])
add('mieso_podjezykowe', None, 'Mięso podjęzykowe', 'usta', 'Ślinianki', DER, '#f08a8a',
    syn=['mięsko podjęzykowe','brodawka podjęzykowa','ujście przewodu ślinianki podżuchwowej','mięso podjęzykowe z ujściem przewodu ślinianki podżuchwowej'],
    approx=True, after='przew_podzuchwowy_l', parts=parts)

# więzadła trójkątne wątroby – cienkie płaty przy tylno-górnych końcach płatów
def tri_lig(liver, side):
    v = liver.vertices
    top = v[v[:,2] > np.percentile(v[:,2], 70)]
    tip = top[top[:,0].argmin()] if side == 'R' else top[top[:,0].argmax()]
    back = top[top[:,1] > np.percentile(top[:,1], 60)]
    tip = back[back[:,0].argmin()] if side == 'R' else back[back[:,0].argmax()]
    sgn = -1 if side == 'R' else 1
    A = tip + [-sgn*28, 4, 6]; B = tip + [sgn*10, 6, 10]; C = tip + [-sgn*8, 12, 2]
    P = np.array([A, B, C]); n = np.cross(B-A, C-A); n /= np.linalg.norm(n)
    Vv = np.r_[P + 0.8*n, P - 0.8*n]
    F = [[0,1,2],[3,5,4],[0,3,1],[1,3,4],[1,4,2],[2,4,5],[2,5,0],[0,5,3]]
    m = trimesh.Trimesh(Vv, F); m.fix_normals()
    return trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 3.0)
for side, lob, nm in (('R','watroba_prawy','prawe'), ('L','watroba_lewy','lewe')):
    v, f = tri_lig(S[lob]['mesh'], side)
    add(f'wiezadlo_trojkatne_{side.lower()}', trimesh.Trimesh(v, f), f'Więzadło trójkątne {nm} wątroby', 'watroba', 'Więzadła wątroby', DER, '#d8c27a',
        syn=[f'więzadło trójkątne {nm}'], approx=True, after='wiezadlo_oble')

# 3. synonimy i nazwy nadrzędne (akceptowane w quizie z dopiskiem)
def syn(id, *s):
    for x in s:
        if x not in S[id]['syn']: S[id]['syn'].append(x)
syn('sl_podjezykowa_p', 'gruczoł podjęzykowy prawy'); syn('sl_podjezykowa_l', 'gruczoł podjęzykowy lewy')
syn('przew_przyuszniczy_p', 'przewód ślinianki przyusznej prawej'); syn('przew_przyuszniczy_l', 'przewód ślinianki przyusznej lewej')
syn('przew_podzuchwowy_p', 'przewód ślinianki podżuchwowej prawej'); syn('przew_podzuchwowy_l', 'przewód ślinianki podżuchwowej lewej')
syn('zoladek_wpust', 'wpust żołądka'); syn('jelito_slepe', 'kątnica')
syn('kanal_odbytu', 'odbyt'); syn('odbytnica', 'odbytnica')
syn('segment_III', 'segment przedni boczny lewy'); syn('segment_VI', 'segment boczny przedni prawy')
syn('segment_VII', 'segment boczny tylny prawy'); syn('segment_VIII', 'segment przyśrodkowy tylny prawy')
syn('segment_V', 'segment przyśrodkowy przedni prawy'); syn('segment_II', 'segment tylny boczny lewy')
syn('przew_zolciowy_wspolny', 'przewód żółciowy wspólny')
PAR = {
 'Język': ['jezyk_wierzcholek','jezyk_trzon','brodawki_okolone','jezyk_korzen'],
 'Gardło': ['gardlo_nosowa','gardlo_ustna','gardlo_krtaniowa'],
 'Migdałek': ['migdalek_p','migdalek_l','migdalek_gardlowy','migdalek_jezykowy'],
 'Żołądek': ['zoladek_wpust','zoladek_dno','zoladek_trzon','zoladek_odzwiernikowa','odzwiernik'],
 'Dwunastnica': ['opuszka_dwunastnicy','dwunastnica_gorna','dwunastnica_zstepujaca','dwunastnica_pozioma','dwunastnica_wstepujaca'],
 'Trzustka': ['trzustka_glowa','trzustka_hak','trzustka_szyjka','trzustka_trzon','trzustka_ogon'],
 'Pęcherzyk żółciowy': ['pecherzyk_szyjka','pecherzyk_trzon','pecherzyk_dno'],
 'Wątroba': ['watroba_prawy','watroba_lewy','watroba_czworoboczny','watroba_ogoniasty'] + [f'segment_{r}' for r in 'I II III IV V VI VII VIII'.split()],
 'Segment boczny prawy': ['segment_VI','segment_VII'],
 'Ślinianka przyuszna': ['sl_przyuszna_p','sl_przyuszna_l'],
 'Ślinianka podżuchwowa': ['sl_podzuchwowa_p','sl_podzuchwowa_l'],
 'Ślinianka podjęzykowa': ['sl_podjezykowa_p','sl_podjezykowa_l'],
 'Przewód ślinianki przyusznej': ['przew_przyuszniczy_p','przew_przyuszniczy_l'],
 'Przewód ślinianki podżuchwowej': ['przew_podzuchwowy_p','przew_podzuchwowy_l'],
 'Gruczoł podjęzykowy': ['sl_podjezykowa_p','sl_podjezykowa_l'],
 'Podniebienie': ['podniebienie_twarde','podniebienie_miekkie'],
 'Okrężnica': ['okreznica_wstepujaca','okreznica_poprzeczna','okreznica_zstepujaca','okreznica_esowata','zgiecie_prawe','zgiecie_lewe'],
 'Odbytnica': ['banka_odbytnicy'],
 'Więzadło trójkątne wątroby': ['wiezadlo_trojkatne_r','wiezadlo_trojkatne_l'],
 'Tętnica wątrobowa': ['t_watrobowa_wspolna'],
}
for k in S: S[k].setdefault('parent', None); S[k]['parents'] = []
for p, ids in PAR.items():
    for i in ids: S[i]['parents'].append(p)
S = {k: S[k] for k in order}
for k in S:
    if S[k].get('parts') is None: S[k]['parts'] = None
pickle.dump(S, open('S3.pkl','wb'))
print('total', len(S), 'removed teeth; new:', [k for k in ['sledziona','krtan','kosc_gnykowa','t_watrobowa_wlasciwa','t_watrobowa_wspolna','ujscie_trabki','mieso_podjezykowe','wiezadlo_trojkatne_r','wiezadlo_trojkatne_l'] if k in S])
