import json, numpy as np, trimesh, pickle
from lib import *
import networkx as nx
from iso import Piece, split_iso
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import coo_matrix

S = {}   # id -> dict(mesh, name, syn, region, group, src, color, approx)
def add(id, mesh, name, region, group, src, color, syn=(), approx=False, hidden=False, muscle=False):
    nodec = approx or isinstance(mesh, Piece)
    if isinstance(mesh, Piece): mesh = mesh.m
    mesh = mesh.copy(); mesh.merge_vertices()
    S[id] = dict(mesh=mesh, name=name, syn=list(syn), region=region, group=group, src=src, color=color, approx=approx, hidden=hidden, muscle=muscle, nodec=nodec)
    if muscle: S[id]['hidden'] = True
def zf(z):
    return lambda V: V[:,2] - z
def pf(o, n):
    o = np.asarray(o, float); n = np.asarray(n, float); n = n/np.linalg.norm(n)
    return lambda V: (V - o) @ n
def sf(c, r):
    c = np.asarray(c, float)
    return lambda V: np.linalg.norm(V - c, axis=1) - r


def sub(m, mask_faces):
    return m.submesh([np.where(mask_faces)[0]], append=True)
def subdiv(m, n=1):
    for _ in range(n):
        v, f = trimesh.remesh.subdivide(m.vertices, m.faces); m = trimesh.Trimesh(v, f)
    return m
def geod(m, src_mask):
    e = m.edges_unique; w = m.edges_unique_length
    G = coo_matrix((np.r_[w, w], (np.r_[e[:,0], e[:,1]], np.r_[e[:,1], e[:,0]])), shape=(len(m.vertices),)*2).tocsr()
    d = dijkstra(G, indices=np.where(src_mask)[0], min_only=True)
    return d
def fparam(m, vals):  # per-face average of per-vertex value
    return vals[m.faces].mean(1)

BP='BodyParts3D'; ZA='Z-Anatomy'
C = dict(tube='#d98c8c', colon='#c98a6e', liver='#8b3a2f', gb='#4f8a3c', duct='#5aa64a', panc='#e8c070', gland='#e8d49a', tooth='#f3eedd', gum='#e58a96', tongue='#cf6070', muscle='#b04a4a', peri='#f0e0a0', phar='#d47f8f', lip='#d86a72')

# ---------- JAMA USTNA ----------
lip = bp('FJ2814'); comps = [c for c in lip.split(only_watertight=False) if len(c.faces) > 50]
lip = trimesh.util.concatenate(comps)
# split upper/lower lip by the oral fissure: horizontal plane at the level of the angle of mouth (z of lateral-most points)
xs = lip.vertices[:,0]; lat = lip.vertices[(xs < xs.min()+3) | (xs > xs.max()-3)]
zc = lat[:,2].mean()
lo, hi = Piece(subdiv(lip,1)).cut(zf(zc), 0)
add('warga_gorna', hi, 'Warga górna', 'usta', 'Jama ustna', BP, C['lip'], syn=['warga gorna'], approx=True)
add('warga_dolna', lo, 'Warga dolna', 'usta', 'Jama ustna', BP, C['lip'], syn=['warga dolna'], approx=True)
add('dziaslo_gorne', bp('FJ1252'), 'Dziąsło górne', 'usta', 'Jama ustna', BP, C['gum'], syn=['dziąsło szczęki','dziąsła górne','dziąsło górnej szczęki'])
add('dziaslo_dolne', bp('FJ1253'), 'Dziąsło dolne', 'usta', 'Jama ustna', BP, C['gum'], syn=['dziąsło żuchwy','dziąsła dolne'])
add('jezyk', bp('FJ2761'), 'Język', 'usta', 'Jama ustna', BP, C['tongue'])
add('m_brodkowo_jezykowy', bp('FJ2738','FJ2750'), 'Mięsień bródkowo-językowy', 'usta', 'Mięśnie języka', BP, C['muscle'], syn=['bródkowo-językowy','mięsień bródkowo językowy'], muscle=True)
add('m_gnykowo_jezykowy', bp('FJ2739','FJ2751'), 'Mięsień gnykowo-językowy', 'usta', 'Mięśnie języka', BP, C['muscle'], syn=['gnykowo-językowy','mięsień gnykowo językowy'], muscle=True)
add('m_jezyczka', bp('FJ2762'), 'Mięsień języczka', 'usta', 'Mięśnie podniebienia', BP, C['muscle'], muscle=True)
add('m_dzwigacz_podniebienia', bp('FJ2741','FJ2753'), 'Mięsień dźwigacz podniebienia miękkiego', 'usta', 'Mięśnie podniebienia', BP, C['muscle'], syn=['dźwigacz podniebienia miękkiego','mięsień dźwigacz zasłony podniebienia','dźwigacz zasłony podniebienia'], muscle=True)
add('m_napinacz_podniebienia', bp('FJ2748','FJ2760'), 'Mięsień napinacz podniebienia miękkiego', 'usta', 'Mięśnie podniebienia', BP, C['muscle'], syn=['napinacz podniebienia miękkiego','mięsień napinacz zasłony podniebienia','napinacz zasłony podniebienia'], muscle=True)

# teeth
TN = {'central secondary incisor':'Siekacz przyśrodkowy','lateral secondary incisor':'Siekacz boczny','secondary canine':'Kieł','first secondary premolar':'Pierwszy ząb przedtrzonowy','second secondary premolar':'Drugi ząb przedtrzonowy','first secondary molar':'Pierwszy ząb trzonowy','second secondary molar':'Drugi ząb trzonowy'}
TS = {'Siekacz przyśrodkowy':['siekacz centralny','siekacz środkowy','jedynka'],'Siekacz boczny':['dwójka'],'Kieł':['ząb kłowy','trójka'],'Pierwszy ząb przedtrzonowy':['pierwszy przedtrzonowiec','przedtrzonowiec pierwszy','czwórka'],'Drugi ząb przedtrzonowy':['drugi przedtrzonowiec','przedtrzonowiec drugi','piątka'],'Pierwszy ząb trzonowy':['pierwszy trzonowiec','trzonowiec pierwszy','szóstka'],'Drugi ząb trzonowy':['drugi trzonowiec','trzonowiec drugi','siódemka']}
for line in open('fj_index.tsv'):
    fid, fma, en, path = line.rstrip('\n').split('\t')
    if not en.endswith('tooth') or not (en.startswith('Left') or en.startswith('Right')): continue
    side = 'prawy' if en.startswith('Right') else 'lewy'
    jaw = 'górny' if ' upper ' in en else 'dolny'
    key = en.split(' upper ' if jaw=='górny' else ' lower ')[1].replace(' tooth','')
    base = TN[key]
    if base == 'Kieł': nm = f'Kieł {jaw} {side}'
    else: nm = f'{base} {jaw} {side}'
    syn = [f'{s} {jaw} {side}' for s in TS[base]]
    if base=='Kieł': syn += [f'kieł {side} {jaw}']
    add('zab_'+fid, bp(fid), nm, 'usta', 'Zęby', BP, C['tooth'], syn=syn)

# Z-Anatomy head structures -> fit to BP3D soft tissue
M0 = np.load('M_head.npy')
def zah(n, f='visc', M=None):
    m = za_bp(n, f); m.apply_transform(M if M is not None else MH); return m
import trimesh.registration as R
src = trimesh.util.concatenate([zah(n, M=M0) for n in ['Tongue','Sublingual gland.r','Sublingual gland.l','Submandibular gland.r','Submandibular gland.l','Epiglottis']])
dst = bp('FJ2761','FJ2765','FJ2767','FJ2766','FJ2768','FJ2770')
M1,_,cost = R.icp(src.sample(5000), dst, max_iterations=80, threshold=1e-6, scale=False)
print('head soft fit', cost)
MH = M1 @ M0
add('podniebienie_miekkie', zah('Soft palate'), 'Podniebienie miękkie', 'usta', 'Jama ustna', ZA, C['phar'], syn=['zasłona podniebienna','podniebienie miekkie'])
add('jezyczek', zah('Uvula of palate'), 'Języczek', 'usta', 'Jama ustna', ZA, C['phar'], syn=['języczek podniebienny'])
for sfx, side, sd in [('.r','prawa','prawy'),('.l','lewa','lewy')]:
    k = 'p' if sfx=='.r' else 'l'
    add('sl_przyuszna_'+k, zah('Parotid gland'+sfx), f'Ślinianka przyuszna {side}', 'usta', 'Ślinianki', ZA, C['gland'], syn=[f'gruczoł przyuszny {sd}'])
    add('sl_przyuszna_dod_'+k, zah('(Accessory parotid gland)'+sfx), f'Ślinianka przyuszna dodatkowa {side}', 'usta', 'Ślinianki', ZA, C['gland'], syn=[f'dodatkowa ślinianka przyuszna {side}', f'gruczoł przyuszny dodatkowy {sd}'])
    add('przew_przyuszniczy_'+k, zah('Parotid duct'+sfx), f'Przewód przyuszniczy {sd}', 'usta', 'Ślinianki', ZA, C['duct'], syn=[f'przewód ślinianki przyusznej {sd}', f'przewód Stenona {sd}', f'przewód przyuszny {sd}'])
    add('sl_podzuchwowa_'+k, bp('FJ2768' if k=='p' else 'FJ2766'), f'Ślinianka podżuchwowa {side}', 'usta', 'Ślinianki', BP, C['gland'], syn=[f'gruczoł podżuchwowy {sd}'])
    add('przew_podzuchwowy_'+k, zah('Submandibular duct'+sfx), f'Przewód podżuchwowy {sd}', 'usta', 'Ślinianki', ZA, C['duct'], syn=[f'przewód Whartona {sd}', f'przewód ślinianki podżuchwowej {sd}'])
    add('sl_podjezykowa_'+k, bp('FJ2767' if k=='p' else 'FJ2765'), f'Ślinianka podjęzykowa {side}', 'usta', 'Ślinianki', BP, C['gland'], syn=[f'gruczoł podjęzykowy {sd}'])
    add('migdalek_'+k, zah('Palatine tonsil'+sfx, f='lymph'), f'Migdałek podniebienny {sd}', 'gardlo', 'Gardło', ZA, '#c8707a', syn=[f'migdał podniebienny {sd}'])

# ---------- GARDŁO, PRZEŁYK ----------
add('gardlo_nosowa', zah('Nasopharynx'), 'Część nosowa gardła', 'gardlo', 'Gardło', ZA, C['phar'], syn=['nosowa część gardła','nosogardło','nosogardziel'])
add('gardlo_ustna', zah('Oropharynx'), 'Część ustna gardła', 'gardlo', 'Gardło', ZA, C['phar'], syn=['ustna część gardła'])
add('gardlo_krtaniowa', zah('Laryngopharynx'), 'Część krtaniowa gardła', 'gardlo', 'Gardło', ZA, C['phar'], syn=['krtaniowa część gardła','krtanio-gardło'])
add('naglosnia', bp('FJ2770'), 'Nagłośnia', 'gardlo', 'Gardło', BP, '#e9d7c0')
add('zw_gardla_gorny', bp('FJ2747','FJ2759'), 'Mięsień zwieracz gardła górny', 'gardlo', 'Mięśnie gardła', BP, C['muscle'], syn=['zwieracz gardła górny','zwieracz górny gardła','mięsień zwieracz górny gardła'], muscle=True)
add('zw_gardla_srodkowy', bp('FJ2742','FJ2754'), 'Mięsień zwieracz gardła środkowy', 'gardlo', 'Mięśnie gardła', BP, C['muscle'], syn=['zwieracz gardła środkowy','zwieracz środkowy gardła','mięsień zwieracz środkowy gardła'], muscle=True)
add('zw_gardla_dolny', bp('FJ2740','FJ2752'), 'Mięsień zwieracz gardła dolny', 'gardlo', 'Mięśnie gardła', BP, C['muscle'], syn=['zwieracz gardła dolny','zwieracz dolny gardła','mięsień zwieracz dolny gardła'], muscle=True)
add('m_rylcowo_gardlowy', bp('FJ2746','FJ2758'), 'Mięsień rylcowo-gardłowy', 'gardlo', 'Mięśnie gardła', BP, C['muscle'], syn=['rylcowo-gardłowy'], muscle=True)
add('m_podniebienno_gardlowy', bp('FJ2743','FJ2755'), 'Mięsień podniebienno-gardłowy', 'gardlo', 'Mięśnie gardła', BP, C['muscle'], syn=['podniebienno-gardłowy'], muscle=True)
add('m_trabkowo_gardlowy', bp('FJ2745','FJ2757'), 'Mięsień trąbkowo-gardłowy', 'gardlo', 'Mięśnie gardła', BP, C['muscle'], syn=['trąbkowo-gardłowy'], muscle=True)
add('szew_gardla', bp('FJ2749'), 'Szew gardła', 'gardlo', 'Mięśnie gardła', BP, '#e0c0a0', muscle=True)
eso = bp('FJ2563')
add('przelyk', eso, 'Przełyk', 'gardlo', 'Przełyk', BP, C['tube'])


# ---------- ŻOŁĄDEK ----------
st_bp = bp('FJ2564')
Mst,_,cost = R.icp(za_bp('Stomach').sample(5000), st_bp, max_iterations=80, threshold=1e-6); print('stomach fit', cost)
def zat(n, M, f='visc'):
    m = za_bp(n, f); m.apply_transform(M); return m
st = zat('Stomach', Mst)
duo = bp('FJ2573')
# esophageal orifice: lowest end of esophagus
ev = eso.vertices; E = ev[ev[:,2] < ev[:,2].min()+6].mean(0)
# pylorus point: stomach verts nearest to duodenum
from scipy.spatial import cKDTree
dd,_ = cKDTree(duo.vertices).query(st.vertices); P = st.vertices[dd < np.percentile(dd,1.5)].mean(0)
dE = geod(st, np.linalg.norm(st.vertices-E,axis=1) < np.linalg.norm(st.vertices-E,axis=1).min()+4)
dP = geod(st, np.linalg.norm(st.vertices-P,axis=1) < np.linalg.norm(st.vertices-P,axis=1).min()+4)
t = dE/(dE+dP)
A = trimesh.transform_points([landmark('Angular incisure.j', za_bp('Stomach'))], Mst)[0]
N = trimesh.transform_points([landmark('Cardiac notch.j', za_bp('Stomach'))], Mst)[0]
iA = np.argmin(np.linalg.norm(st.vertices-A,axis=1)); tA = t[iA]
print('E',E.round(1),'P',P.round(1),'A',A.round(1),'tA',tA,'N',N.round(1))
nP = P - st.vertices.mean(0); nP /= np.linalg.norm(nP)
rest, pyl = Piece(st).cut(pf(P - 9*nP, nP), 0)
proj = st.vertices @ nP; Lst = proj.max() - proj.min()
# pyloric part (antrum + canal): distal ~30% of the stomach's long axis, but never proximal to the angular-incisure landmark
off = max(0.30 * Lst, (P - A) @ nP + 8)
print('pyloric part length along axis', off, 'of', Lst)
rest, ant = rest.cut(pf(P - off*nP, nP), 0)
card, rest = rest.cut(sf(E, 20), 0)
body, fund = rest.cut(zf(N[2]), 0)
add('zoladek_wpust', card, 'Część wpustowa żołądka', 'brzuch', 'Żołądek', ZA, '#d77a86', syn=['wpust','wpust żołądka','część wpustowa'], approx=True)
add('zoladek_dno', fund, 'Dno żołądka', 'brzuch', 'Żołądek', ZA, '#e0909a', syn=['sklepienie żołądka','dno'], approx=True)
add('zoladek_trzon', body, 'Trzon żołądka', 'brzuch', 'Żołądek', ZA, '#e8a0a8', syn=['trzon'], approx=True)
add('zoladek_odzwiernikowa', ant, 'Część odźwiernikowa żołądka', 'brzuch', 'Żołądek', ZA, '#d88894', syn=['część odźwiernikowa','jama odźwiernikowa','przedsionek odźwiernika'], approx=True)
add('odzwiernik', pyl, 'Odźwiernik', 'brzuch', 'Żołądek', ZA, '#b85d6b', syn=['kanał odźwiernika','zwieracz odźwiernika'], approx=True)

# ---------- DWUNASTNICA ----------
du = subdiv(duo, 1)
dd,_ = cKDTree(st.vertices).query(du.vertices); s0 = dd < np.percentile(dd, 2)
jej = bp(*[f'FJ{i}' for i in range(2606,2629)])
dj,_ = cKDTree(jej.vertices).query(du.vertices); s1 = dj < np.percentile(dj, 2)
d0 = geod(du, s0); d1 = geod(du, s1); tdu = d0/(d0+d1)
# centerline by bins
nb = 40; bins = np.minimum((tdu*nb).astype(int), nb-1)
cl = np.array([du.vertices[bins==b].mean(0) for b in range(nb)])
dirs = np.gradient(cl, axis=0); dirs /= np.linalg.norm(dirs,axis=1)[:,None]
# smooth dirs
from scipy.ndimage import uniform_filter1d
ds = uniform_filter1d(dirs, 5, axis=0); ds /= np.linalg.norm(ds,axis=1)[:,None]
b1 = next(b for b in range(nb) if ds[b,2] < -0.75)
b2 = next(b for b in range(b1,nb) if abs(ds[b,0]) > abs(ds[b,2]))
b3 = next(b for b in range(b2,nb) if ds[b,2] > 0.6)
print('duo bins', b1, b2, b3)
pdu = Piece(du, {'t': tdu})
d_sup, r1 = pdu.cut('t', b1/nb); d_desc, r2 = r1.cut('t', b2/nb); d_hor, d_asc = r2.cut('t', b3/nb)
add('dwunastnica_gorna', d_sup, 'Część górna dwunastnicy', 'brzuch', 'Dwunastnica', BP, '#e0a070', syn=['opuszka dwunastnicy','górna część dwunastnicy'], approx=True)
add('dwunastnica_zstepujaca', d_desc, 'Część zstępująca dwunastnicy', 'brzuch', 'Dwunastnica', BP, '#d89060', syn=['zstępująca część dwunastnicy'], approx=True)
add('dwunastnica_pozioma', d_hor, 'Część pozioma dwunastnicy', 'brzuch', 'Dwunastnica', BP, '#e0a070', syn=['część dolna dwunastnicy','pozioma część dwunastnicy','dolna część dwunastnicy'], approx=True)
add('dwunastnica_wstepujaca', d_asc, 'Część wstępująca dwunastnicy', 'brzuch', 'Dwunastnica', BP, '#d89060', syn=['wstępująca część dwunastnicy'], approx=True)

# ---------- JELITO CIENKIE ----------
add('jelito_czcze', jej, 'Jelito czcze', 'brzuch', 'Jelito cienkie', BP, '#e7b0a0')
ile = bp(*[f'FJ{i}' for i in range(2574,2599)], *[f'FJ{i}' for i in range(2600,2606)])
add('jelito_krete', ile, 'Jelito kręte', 'brzuch', 'Jelito cienkie', BP, '#dba090')
icj = bp('FJ2599')
add('ujscie_kretniczo_katnicze', icj, 'Ujście krętniczo-kątnicze', 'brzuch', 'Jelito cienkie', BP, '#a05050', syn=['zastawka krętniczo-kątnicza','połączenie krętniczo-kątnicze','zastawka Bauhina'])

# ---------- JELITO GRUBE ----------
asc = subdiv(bp('FJ2566'),1); tr = subdiv(bp('FJ2572'),1); de = subdiv(bp('FJ2567'),1)
zcut = icj.vertices[:,2].mean()
fa = asc.triangles_center
def closest_pair(a, b):
    d,i = cKDTree(b.vertices).query(a.vertices); k = np.argmin(d); return (a.vertices[k]+b.vertices[i[k]])/2
RF = closest_pair(asc, tr); LF = closest_pair(tr, de)
# sigmoid vs descending: label by nearest Z-Anatomy mesh after fitting
# sigmoid: from the point where the descending colon (centerline) stops descending in the left iliac fossa and turns medially toward the pelvis
rec0 = bp('FJ2571')
dtr,_ = cKDTree(tr.vertices).query(de.vertices); dre,_ = cKDTree(rec0.vertices).query(de.vertices)
g0 = geod(de, dtr < np.percentile(dtr,2)); g1 = geod(de, dre < np.percentile(dre,2)); tde = g0/(g0+g1)
nb2 = 50; bb = np.minimum((tde*nb2).astype(int), nb2-1)
cl2 = np.array([de.vertices[bb==b].mean(0) for b in range(nb2)])
d2 = np.gradient(cl2, axis=0); d2 = uniform_filter1d(d2, 5, axis=0); d2 /= np.linalg.norm(d2,axis=1)[:,None]
for b in range(nb2): print('de', b, cl2[b].round(0), d2[b].round(2))
bs = next(b for b in range(10, nb2) if d2[b,0] < -0.5)
print('sigmoid starts at bin', bs, cl2[bs].round())
fd = de.triangles_center
is_sig = np.minimum((fparam(de, tde)*nb2).astype(int), nb2-1) >= bs
FR = 32
pa_ = Piece(asc); cec, ascr = pa_.cut(zf(zcut), 0)
flr_a, asc_main = ascr.cut(sf(RF, FR), 0)
flr_t, tr_r = Piece(tr).cut(sf(RF, FR), 0)
fll_t, tr_main = tr_r.cut(sf(LF, FR), 0)
pde = Piece(de, {'t': tde})
de_up, sig = pde.cut('t', bs/nb2)
fll_d, de_main = de_up.cut(sf(LF, FR), 0)
add('jelito_slepe', cec, 'Jelito ślepe', 'brzuch', 'Jelito grube', BP, '#c48a70', syn=['kątnica'], approx=True)
add('wyrostek', bp('FJ2565'), 'Wyrostek robaczkowy', 'brzuch', 'Jelito grube', BP, '#b06a5a', syn=['wyrostek','wyrostek robaczkowaty'])
add('okreznica_wstepujaca', asc_main, 'Okrężnica wstępująca', 'brzuch', 'Jelito grube', BP, C['colon'], syn=['wstępująca okrężnica'])
add('zgiecie_prawe', trimesh.util.concatenate([flr_a.m, flr_t.m]), 'Zgięcie prawe okrężnicy', 'brzuch', 'Jelito grube', BP, '#a86a50', syn=['zgięcie wątrobowe','zgięcie wątrobowe okrężnicy','prawe zgięcie okrężnicy'], approx=True)
add('okreznica_poprzeczna', tr_main, 'Okrężnica poprzeczna', 'brzuch', 'Jelito grube', BP, '#d49a7e', syn=['poprzeczna okrężnica'])
add('zgiecie_lewe', trimesh.util.concatenate([fll_t.m, fll_d.m]), 'Zgięcie lewe okrężnicy', 'brzuch', 'Jelito grube', BP, '#a86a50', syn=['zgięcie śledzionowe','zgięcie śledzionowe okrężnicy','lewe zgięcie okrężnicy'], approx=True)
add('okreznica_zstepujaca', de_main, 'Okrężnica zstępująca', 'brzuch', 'Jelito grube', BP, C['colon'], syn=['zstępująca okrężnica'])
add('okreznica_esowata', sig, 'Okrężnica esowata', 'brzuch', 'Jelito grube', BP, '#d49a7e', syn=['esica','esowata'], approx=True)
rec = subdiv(bp('FJ2571'),1); pr = bp('FJ2546','FJ2551')
dpr,_ = cKDTree(pr.vertices).query(rec.vertices)
zj = rec.vertices[dpr < np.percentile(dpr,5)][:,2].max()   # anorectal junction ~ upper edge of puborectalis sling contact
print('anorectal z', zj, 'rectum zmin', rec.vertices[:,2].min())
rec_lo, rec_hi = Piece(rec).cut(zf(zj), 0)
add('odbytnica', rec_hi, 'Odbytnica', 'brzuch', 'Jelito grube', BP, '#b8705a')
add('kanal_odbytu', rec_lo, 'Kanał odbytu', 'brzuch', 'Jelito grube', BP, '#9a5a48', syn=['kanał odbytniczy','odbyt'], approx=True)
add('zw_zewn_odbytu', bp('FJ2543','FJ2548'), 'Mięsień zwieracz zewnętrzny odbytu', 'brzuch', 'Mięśnie odbytu', BP, C['muscle'], syn=['zwieracz zewnętrzny odbytu'], muscle=True)
add('m_lonowo_odbytniczy', pr, 'Mięsień łonowo-odbytniczy', 'brzuch', 'Mięśnie odbytu', BP, C['muscle'], syn=['łonowo-odbytniczy'], muscle=True)
add('tasma_wolna', bp('FJ2568'), 'Taśma wolna', 'brzuch', 'Jelito grube', BP, '#f0d8b0', syn=['taśma wolna okrężnicy'])
add('tasma_krezkowa', bp('FJ2569'), 'Taśma krezkowa', 'brzuch', 'Jelito grube', BP, '#f0d8b0', syn=['taśma krezkowa okrężnicy'])
add('tasma_sieciowa', bp('FJ2570'), 'Taśma sieciowa', 'brzuch', 'Jelito grube', BP, '#f0d8b0', syn=['taśma sieciowa okrężnicy'])

# ---------- OTRZEWNA ----------
add('krezka_jelita_cienkiego', bp('FJ3396'), 'Krezka jelita cienkiego', 'brzuch', 'Otrzewna', BP, C['peri'], syn=['krezka'], hidden=True)
add('krezka_okreznicy_poprzecznej', bp('FJ3398'), 'Krezka okrężnicy poprzecznej', 'brzuch', 'Otrzewna', BP, C['peri'], hidden=True)
add('krezka_wyrostka', bp('FJ3397'), 'Krezka wyrostka robaczkowego', 'brzuch', 'Otrzewna', BP, C['peri'], hidden=True)
Mom,_,cost = R.icp(trimesh.util.concatenate([za_bp('Stomach'), za_bp('Transverse colon')]).sample(6000), trimesh.util.concatenate([st_bp, bp('FJ2572')]), max_iterations=80, threshold=1e-6); print('omentum fit', cost)
add('siec_wieksza', zat('Greater omentum', Mom), 'Sieć większa', 'brzuch', 'Otrzewna', ZA, C['peri'], hidden=True)
add('siec_mniejsza', zat('Lesser omentum', Mom), 'Sieć mniejsza', 'brzuch', 'Otrzewna', ZA, C['peri'], hidden=True)

# ---------- WĄTROBA ----------
seg = {k: bp(*v) for k,v in dict(II=['FJ2818'],III=['FJ2819'],IV=['FJ2820'],V=['FJ2821'],VI=['FJ2822'],VII=['FJ2409'],VIII=['FJ2823','FJ2824'],IX=['FJ1858'],C=['FJ2816']).items()}
chd = bp('FJ3079')
zporta = chd.vertices[:,2].max()  # confluence of hepatic ducts ~ porta hepatis level
s4 = seg['IV']; q4, u4 = Piece(s4).cut(zf(zporta), 0)
print('porta z', zporta, 'IV z range', s4.vertices[:,2].min(), s4.vertices[:,2].max())
add('watroba_prawy', trimesh.util.concatenate([seg['V'],seg['VI'],seg['VII'],seg['VIII'], u4.m]), 'Płat prawy wątroby', 'watroba', 'Wątroba', BP, C['liver'], syn=['prawy płat wątroby'], approx=True)
add('watroba_lewy', trimesh.util.concatenate([seg['II'],seg['III']]), 'Płat lewy wątroby', 'watroba', 'Wątroba', BP, '#9a4436', syn=['lewy płat wątroby'])
add('watroba_czworoboczny', q4, 'Płat czworoboczny wątroby', 'watroba', 'Wątroba', BP, '#a85040', syn=['płat czworoboczny'], approx=True)
add('watroba_ogoniasty', trimesh.util.concatenate([seg['C'],seg['IX']]), 'Płat ogoniasty wątroby', 'watroba', 'Wątroba', BP, '#7a3026', syn=['płat ogoniasty'])

# ---------- PĘCHERZYK I DROGI ŻÓŁCIOWE ----------
gb = subdiv(bp('FJ2817'),1); cy = bp('FJ3080')
dcy,_ = cKDTree(cy.vertices).query(gb.vertices); nk = gb.vertices[np.argmin(dcy)]
c0 = gb.vertices.mean(0); ax = c0 - nk; ax /= np.linalg.norm(ax)
tg = (gb.vertices - nk) @ ax; tg = (tg - tg.min())/(np.ptp(tg)); pg_ = Piece(gb, {'t': tg}); gneck, gr = pg_.cut('t', 0.22); gbody, gfund = gr.cut('t', 0.72)
add('pecherzyk_szyjka', gneck, 'Szyjka pęcherzyka żółciowego', 'watroba', 'Pęcherzyk żółciowy', BP, '#3f7a30', syn=['szyjka pęcherzyka'], approx=True)
add('pecherzyk_trzon', gbody, 'Trzon pęcherzyka żółciowego', 'watroba', 'Pęcherzyk żółciowy', BP, '#4f8a3c', syn=['trzon pęcherzyka'], approx=True)
add('pecherzyk_dno', gfund, 'Dno pęcherzyka żółciowego', 'watroba', 'Pęcherzyk żółciowy', BP, '#62a04c', syn=['dno pęcherzyka'], approx=True)
add('przew_pecherzykowy', cy, 'Przewód pęcherzykowy', 'watroba', 'Drogi żółciowe', BP, C['duct'], syn=['przewód pęcherzyka żółciowego'])
add('przew_watrobowy_wspolny', chd, 'Przewód wątrobowy wspólny', 'watroba', 'Drogi żółciowe', BP, C['duct'], syn=['wspólny przewód wątrobowy'])
add('przew_watrobowy_prawy', bp('FJ3123'), 'Przewód wątrobowy prawy', 'watroba', 'Drogi żółciowe', BP, C['duct'], syn=['prawy przewód wątrobowy'])
add('przew_watrobowy_lewy', bp('FJ3096'), 'Przewód wątrobowy lewy', 'watroba', 'Drogi żółciowe', BP, C['duct'], syn=['lewy przewód wątrobowy'])
add('drogi_wewnatrzwatrobowe', bp('FJ1883','FJ3071','FJ3072','FJ3088','FJ3089','FJ3090','FJ3103','FJ3104','FJ3105','FJ3108','FJ3109','FJ3110','FJ3094'), 'Wewnątrzwątrobowe drogi żółciowe', 'watroba', 'Drogi żółciowe', BP, '#78c060', syn=['drogi żółciowe wewnątrzwątrobowe','przewodziki żółciowe'], hidden=False)
Mpd,_,cost = R.icp(trimesh.util.concatenate([za_bp('Duodenum'), za_bp('Pancreas'), za_bp('Gallbladder')]).sample(6000), trimesh.util.concatenate([duo, bp('FJ1895'), bp('FJ2817')]), max_iterations=80, threshold=1e-6); print('pancreatoduod fit', cost)
add('przew_zolciowy_wspolny', zat('Bile duct', Mpd), 'Przewód żółciowy wspólny', 'watroba', 'Drogi żółciowe', ZA, C['duct'], syn=['przewód żółciowy','przewód żółciowy wspólny'])

# ---------- TRZUSTKA ----------
pa = subdiv(bp('FJ1895'),1); zpa = za_bp('Pancreas')
L = {k: trimesh.transform_points([landmark(n+'.j', zpa)], Mpd)[0] for k,n in dict(glowa='Head of pancreas', szyjka='Neck of pancreas', trzon='Body of pancreas', ogon='Tail of pancreas', hak='Uncinate process of pancreas').items()}
print({k:v.round() for k,v in L.items()})
fcp = pa.triangles_center
# order along the gland: head -> neck -> body -> tail; assign by nearest landmark on the main axis, uncinate competes only within head
xmax = pa.vertices[:,0].max(); xn = L['szyjka'][0]
dmin_hn = lambda V: np.minimum(np.linalg.norm(V-L['glowa'],axis=1), np.linalg.norm(V-L['szyjka'],axis=1))
unc_f = lambda V: np.maximum(np.linalg.norm(V-L['hak'],axis=1) - dmin_hn(V), V[:,0] - (xn+9))
p_unc, r = Piece(pa).cut(unc_f, 0)
p_head, r = r.cut(lambda V: V[:,0] - (xn-9), 0)
p_neck, r = r.cut(lambda V: V[:,0] - (xn+9), 0)
p_body, p_tail = r.cut(lambda V: V[:,0] - (xmax-28), 0)
print('pancreas x', pa.vertices[:,0].min(), xmax, 'neck', xn)
add('trzustka_glowa', p_head, 'Głowa trzustki', 'watroba', 'Trzustka', BP, '#e8c070', approx=True)
add('trzustka_hak', p_unc, 'Wyrostek haczykowaty trzustki', 'watroba', 'Trzustka', BP, '#d8b060', syn=['wyrostek haczykowaty'], approx=True)
add('trzustka_szyjka', p_neck, 'Szyjka trzustki', 'watroba', 'Trzustka', BP, '#f0d080', approx=True)
add('trzustka_trzon', p_body, 'Trzon trzustki', 'watroba', 'Trzustka', BP, '#e8c070', approx=True)
add('trzustka_ogon', p_tail, 'Ogon trzustki', 'watroba', 'Trzustka', BP, '#d8b060', approx=True)
add('przew_trzustkowy', bp('FJ1896'), 'Przewód trzustkowy', 'watroba', 'Trzustka', BP, '#c9a040', syn=['przewód trzustkowy główny','przewód Wirsunga'])
add('przew_trzustkowy_dod', zat('Accessory pancreatic duct', Mpd), 'Przewód trzustkowy dodatkowy', 'watroba', 'Trzustka', ZA, '#c9a040', syn=['przewód Santoriniego','dodatkowy przewód trzustkowy'])

for k,v in S.items(): print(k, len(v['mesh'].faces))
pickle.dump(S, open('S.pkl','wb'))
