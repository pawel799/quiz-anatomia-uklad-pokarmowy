# Uzupełnienia (część A2): dodatkowe struktury na bazie S.pkl z build.py
import pickle, numpy as np, trimesh
from lib import *
from iso import Piece
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
S = pickle.load(open('S_base.pkl','rb'))
BP='BodyParts3D'; ZA='Z-Anatomy'; DER='pochodna (BodyParts3D/Z-Anatomy)'
order = list(S.keys())
def add(id, mesh, name, region, group, src, color, syn=(), approx=False, hidden=False, muscle=False, after=None, alt=None):
    if isinstance(mesh, Piece): mesh = mesh.m
    mesh = mesh.copy(); mesh.merge_vertices()
    S[id] = dict(mesh=mesh, name=name, syn=list(syn), region=region, group=group, src=src, color=color, approx=approx, hidden=hidden or muscle, muscle=muscle, nodec=approx, alt=alt)
    if id in order: return
    if after and after in order: order.insert(order.index(after)+1, id)
    else: order.append(id)
def drop(id):
    S.pop(id); order.remove(id)
def subdiv(m, n=1):
    for _ in range(n):
        v, f = trimesh.remesh.subdivide(m.vertices, m.faces); m = trimesh.Trimesh(v, f)
    return m
def geod(m, src_mask):
    e = m.edges_unique; w = m.edges_unique_length
    G = coo_matrix((np.r_[w, w], (np.r_[e[:,0], e[:,1]], np.r_[e[:,1], e[:,0]])), shape=(len(m.vertices),)*2).tocsr()
    return dijkstra(G, indices=np.where(src_mask)[0], min_only=True)
zf = lambda z: (lambda V: V[:,2] - z)
def sf(c, r):
    c = np.asarray(c, float); return lambda V: np.linalg.norm(V - c, axis=1) - r
def near_mask(m, other, pct=2):
    d,_ = cKDTree(other.vertices).query(m.vertices); return d < np.percentile(d, pct)
def tube(pts, r0, r1=None, seg=14, smooth=True):
    pts = np.asarray(pts, float)
    if smooth:  # Catmull-Rom-ish resample
        from scipy.interpolate import splprep, splev
        k = min(3, len(pts)-1); tck,_ = splprep(pts.T, s=0, k=k); pts = np.array(splev(np.linspace(0,1,40), tck)).T
    r1 = r0 if r1 is None else r1; n = len(pts)
    T = np.gradient(pts, axis=0); T /= np.linalg.norm(T,axis=1)[:,None]
    a = np.array([0,0,1.0]) if abs(T[0,2]) < 0.9 else np.array([1.0,0,0])
    N = np.cross(T[0], a); N /= np.linalg.norm(N); V=[]; 
    for i in range(n):
        N = N - T[i]*(N@T[i]); N /= np.linalg.norm(N); B = np.cross(T[i], N)
        r = r0 + (r1-r0)*i/(n-1)
        for j in range(seg):
            th = 2*np.pi*j/seg; V.append(pts[i] + r*(np.cos(th)*N + np.sin(th)*B))
    F=[]
    for i in range(n-1):
        for j in range(seg):
            a_=i*seg+j; b=i*seg+(j+1)%seg; c=(i+1)*seg+j; d=(i+1)*seg+(j+1)%seg
            F += [[a_,c,b],[b,c,d]]
    m = trimesh.Trimesh(np.array(V), np.array(F))
    # caps
    m = trimesh.util.concatenate([m, trimesh.Trimesh(np.r_[np.array(V)[:seg], [pts[0]]], [[seg, (j+1)%seg, j] for j in range(seg)]),
        trimesh.Trimesh(np.r_[np.array(V)[-seg:], [pts[-1]]], [[seg, j, (j+1)%seg] for j in range(seg)])])
    return m
def sheet(P, thick=1.2):
    """P: grid (nu, nv, 3) -> closed thin slab"""
    nu, nv, _ = P.shape; V = P.reshape(-1,3)
    F = []
    for i in range(nu-1):
        for j in range(nv-1):
            a=i*nv+j; b=a+1; c=a+nv; d=c+1; F += [[a,c,b],[b,c,d]]
    m = trimesh.Trimesh(V, F, process=False); n = m.vertex_normals
    top = trimesh.Trimesh(V + n*thick/2, F); bot = trimesh.Trimesh(V - n*thick/2, np.array(F)[:,::-1])
    return trimesh.util.concatenate([top, bot])
C = dict(muscle='#b04a4a', mucosa='#d47f8f', tooth='#f3eedd', lig='#f2e6c8')

# ---------- 1. JĘZYK: wierzchołek / trzon / korzeń + migdałek językowy + brodawki okolone ----------
tg = subdiv(S['jezyk']['mesh'], 2)
y = tg.vertices[:,1]; y0, y1 = y.min(), y.max(); L = y1 - y0
y_apex = y0 + 0.17*L; y_root = y0 + 0.64*L   # bruzda graniczna ~ granica przednich 2/3 i tylnej 1/3
nrm = tg.vertex_normals
up_back = nrm @ (np.array([0, 0.55, 0.83])/np.linalg.norm([0,0.55,0.83]))
pt = Piece(tg, {'up': nrm[:,2], 'ub': up_back})
apex, r = pt.cut(lambda V: V[:,1] - y_apex, 0)
body, root = r.cut(lambda V: V[:,1] - y_root, 0)
root.f['tons'] = np.maximum(0.45 - root.f['ub'], -1)            # grzbietowa powierzchnia nasady
tons, root2 = root.cut('tons', 0)
body.f['vall'] = np.maximum(0.55 - body.f['up'], (y_root - 7) - body.m.vertices[:,1])
vall, body2 = body.cut('vall', 0)
drop_after = 'jezyk'
add('jezyk_wierzcholek', apex, 'Wierzchołek języka', 'usta', 'Język', BP, '#d76878', syn=['koniuszek języka','szczyt języka'], approx=True, after='jezyk')
add('jezyk_trzon', body2, 'Trzon języka', 'usta', 'Język', BP, '#cf6070', approx=True, after='jezyk_wierzcholek')
add('brodawki_okolone', vall, 'Brodawki okolone', 'usta', 'Język', BP, '#e88a6a', syn=['okolica brodawek okolonych','brodawki okolone języka'], approx=True, after='jezyk_trzon')
add('jezyk_korzen', root2, 'Nasada języka', 'usta', 'Język', BP, '#bf5566', syn=['korzeń języka','nasada'], approx=True, after='brodawki_okolone')
add('migdalek_jezykowy', tons, 'Migdałek językowy', 'usta', 'Język', BP, '#c8707a', syn=['migdał językowy'], approx=True, after='jezyk_korzen')
drop('jezyk')

# ---------- 2. mięśnie rylcowo-językowy, podniebienno-językowy; łuki podniebienne ----------
sp = S['podniebienie_miekkie']['mesh']; op = S['gardlo_ustna']['mesh']
tv = tg.vertices
def side_pts(sign):
    sv = sp.vertices[(sp.vertices[:,0]*sign) > 0]
    sp_lat = sv[np.argmax(np.abs(sv[:,0]) - 0.3*sv[:,2])]                       # boczny, dolny brzeg podniebienia miękkiego
    sp_post = sv[np.argmax(np.abs(sv[:,0])*0.6 + sv[:,1]*0.8 - 0.2*sv[:,2])]     # boczno-tylny brzeg
    band = tv[(np.abs(tv[:,1] - y_root) < 4) & (tv[:,0]*sign > 0)]
    tongue_side = band[np.argmax(band[:,0]*sign)]
    mid = tv[(np.abs(tv[:,1] - (y0+0.45*L)) < 4) & (tv[:,0]*sign > 0)]; tongue_mid = mid[np.argmax(mid[:,0]*sign)]
    ov = op.vertices[(op.vertices[:,0]*sign > 0)]
    low = ov[ov[:,2] < ov[:,2].min() + 12]; phar_low = low[np.argmax(np.abs(low[:,0]) + 0.5*low[:,1])]
    return sp_lat, sp_post, tongue_side, tongue_mid, phar_low
arch_pg, arch_pp, m_pg, m_sg = [], [], [], []
for sign, tfj in [(-1,'FJ3386'), (1,'FJ3281')]:
    sp_lat, sp_post, t_side, t_mid, ph_low = side_pts(sign)
    lat = np.array([sign, 0, 0.0])
    mid = (sp_lat + t_side)/2 + lat*3 + np.array([0,0,0])
    arch_pg.append(tube([sp_lat, mid, t_side], 2.6, 2.2))
    m_pg.append(tube([sp_lat + lat*1.0, mid + lat*1.0, t_side + lat*0.8], 1.3))
    mid2 = (sp_post + ph_low)/2 + lat*2 + np.array([0, 3, 0])
    arch_pp.append(tube([sp_post, mid2, ph_low], 2.6, 2.0))
    tb = bp(tfj).vertices; sty = tb[np.argmin(tb[:,2])]
    m_sg.append(tube([sty, (sty + t_mid)/2 + np.array([0,-4,-6]), t_mid + lat*1.5], 1.4, 2.4))
add('m_rylcowo_jezykowy', trimesh.util.concatenate(m_sg), 'Mięsień rylcowo-językowy', 'usta', 'Mięśnie języka', DER, C['muscle'], syn=['rylcowo-językowy'], approx=True, muscle=True, after='m_gnykowo_jezykowy')
add('m_podniebienno_jezykowy', trimesh.util.concatenate(m_pg), 'Mięsień podniebienno-językowy', 'usta', 'Mięśnie języka', DER, C['muscle'], syn=['podniebienno-językowy'], approx=True, muscle=True, after='m_rylcowo_jezykowy')
add('luk_podniebienno_jezykowy', trimesh.util.concatenate(arch_pg), 'Łuk podniebienno-językowy', 'usta', 'Jama ustna', DER, '#e0909a', syn=['łuk przedni podniebienia','fałd podniebienno-językowy'], approx=True, after='jezyczek')
add('luk_podniebienno_gardlowy', trimesh.util.concatenate(arch_pp), 'Łuk podniebienno-gardłowy', 'gardlo', 'Gardło', DER, '#e0909a', syn=['łuk tylny podniebienia','fałd podniebienno-gardłowy'], approx=True, after='naglosnia')

# ---------- 3. podniebienie twarde (błona śluzowa na wyrostkach podniebiennych szczęk i blaszkach poziomych kości podniebiennych) ----------
bone = bp('FJ3269','FJ3375','FJ3273','FJ3379')
up_teeth = np.vstack([S[k]['mesh'].vertices for k in order if S[k]['group']=='Zęby' and 'górny' in S[k]['name']])
from matplotlib.path import Path
from scipy.spatial import ConvexHull
xy = up_teeth[:,:2]; h = ConvexHull(xy); poly = xy[h.vertices]; cen = poly.mean(0)
poly_in = cen + (poly - cen)*np.array([0.72, 0.92])       # wnętrze łuku zębowego
poly_in[:,1] = np.maximum(poly_in[:,1], xy[:,1].min()+6)
pth = Path(poly_in)
fcn = bone.triangles_center; fn = bone.face_normals
cand = (fn[:,2] < -0.45) & pth.contains_points(fcn[:,:2]) & (fcn[:,2] < up_teeth[:,2].max()+12)
# zostaw najniższą warstwę w każdej kratce 3 mm
idx = np.where(cand)[0]; keys = np.floor(fcn[idx,:2]/3).astype(int); low = {}
for i,k in zip(idx, map(tuple, keys)):
    if k not in low or fcn[i,2] < fcn[low[k],2]: low[k] = i
zmin_cell = {k: fcn[i,2] for k,i in low.items()}
keep = [i for i,k in zip(idx, map(tuple, keys)) if fcn[i,2] < zmin_cell[k] + 3]
hp = bone.submesh([np.array(keep)], append=True)
comps = sorted(hp.split(only_watertight=False), key=lambda c: -len(c.faces)); hp = trimesh.util.concatenate([c for c in comps if len(c.faces) > 0.05*len(comps[0].faces)])
hp = subdiv(hp,1); vn = hp.vertex_normals
slab = trimesh.util.concatenate([trimesh.Trimesh(hp.vertices + vn*2.2, hp.faces), trimesh.Trimesh(hp.vertices + vn*0.3, hp.faces[:,::-1])])
print('hard palate faces', len(slab.faces), slab.bounds.round())
add('podniebienie_twarde', slab, 'Podniebienie twarde', 'usta', 'Jama ustna', DER, '#e9a6ae', syn=['podniebienie kostne'], approx=True, after='dziaslo_dolne')

# ---------- 4. zęby mądrości ----------
for jaw in ['górny','dolny']:
    for side in ['prawy','lewy']:
        k1 = next(k for k in order if S[k]['name'] == f'Pierwszy ząb trzonowy {jaw} {side}')
        k2 = next(k for k in order if S[k]['name'] == f'Drugi ząb trzonowy {jaw} {side}')
        m2 = S[k2]['mesh']; c1 = S[k1]['mesh'].vertices.mean(0); c2 = m2.vertices.mean(0)
        m3 = m2.copy(); m3.vertices = (m3.vertices - c2)*0.9 + c2 + (c2 - c1)*0.92
        add('zab3_'+k2, m3, f'Trzeci ząb trzonowy {jaw} {side}', 'usta', 'Zęby', DER, C['tooth'],
            syn=[f'ząb mądrości {jaw} {side}', f'trzeci trzonowiec {jaw} {side}', f'ósemka {jaw} {side}'], approx=True, after=k2)

# ---------- 5. policzek (mięsień policzkowy), dno jamy ustnej ----------
def molars(jaw, sign):
    return np.vstack([S[k]['mesh'].vertices for k in order if S[k]['group']=='Zęby' and jaw in S[k]['name'] and 'trzonowy' in S[k]['name'] and 'przed' not in S[k]['name'] and S[k]['mesh'].vertices[:,0].mean()*sign > 0])
lip = S['warga_gorna']['mesh'].vertices
bucc = []
for sign in (-1, 1):
    U = molars('górny', sign); D = molars('dolny', sign)
    corner = lip[np.argmax(lip[:,0]*sign)]
    yb = max(U[:,1].max(), D[:,1].max()) + 9      # szew skrzydłowo-żuchwowy za ostatnim trzonowcem
    zt = U[:,2].max() + 2; zb = D[:,2].min() - 2
    nu, nv = 14, 9; G = np.zeros((nu, nv, 3))
    for i,u in enumerate(np.linspace(0,1,nu)):
        yy = corner[1] + 6 + u*(yb - corner[1] - 6)
        sel = np.vstack([U,D]); near = sel[np.abs(sel[:,1]-yy) < 5]
        xl = (np.abs(near[:,0]).max() if len(near) else np.abs(corner[0])) + 4.5
        xl = xl*(0.85+0.15*u) if u < 0.25 else xl
        for j,v in enumerate(np.linspace(0,1,nv)):
            zz = zb + v*(zt - zb); zc = corner[2]
            zz = zc + (zz - zc)*(0.35 + 0.65*min(1, u*2.5))
            bulge = 1.5*np.sin(np.pi*v)
            G[i,j] = [sign*(xl + bulge), yy, zz]
    bucc.append(sheet(G, 1.6))
add('m_policzkowy', trimesh.util.concatenate(bucc), 'Mięsień policzkowy', 'usta', 'Jama ustna', DER, C['muscle'], syn=['policzek','policzki','mięsień trębacza'], approx=True, after='warga_dolna')
add('m_zuchwowo_gnykowy', bp('FJ1562','FJ1583'), 'Mięsień żuchwowo-gnykowy', 'usta', 'Dno jamy ustnej', BP, C['muscle'], syn=['przepona jamy ustnej','dno jamy ustnej','żuchwowo-gnykowy'], muscle=True, after='m_napinacz_podniebienia')
add('m_brodkowo_gnykowy', bp('FJ1559','FJ1580'), 'Mięsień bródkowo-gnykowy', 'usta', 'Dno jamy ustnej', BP, C['muscle'], syn=['bródkowo-gnykowy'], muscle=True, after='m_zuchwowo_gnykowy')

# ---------- migdałek gardłowy (strop i ściana tylna części nosowej gardła) ----------
nph = subdiv(S['gardlo_nosowa']['mesh'],1); zv = nph.vertices
ztop = zv[:,2].max(); yback = zv[:,1].max()
f_ad = lambda V: np.maximum(1497 - V[:,2], (yback - 18) - V[:,1])
ad, rest = Piece(nph).cut(f_ad, 0)
S['gardlo_nosowa']['mesh'] = rest.m; S['gardlo_nosowa']['approx'] = True
print('adenoid faces', len(ad.m.faces), 'rest', len(rest.m.faces))
add('migdalek_gardlowy', ad, 'Migdałek gardłowy', 'gardlo', 'Gardło', DER, '#c8707a', syn=['migdał gardłowy','trzeci migdałek'], approx=True, after='gardlo_nosowa')

# ---------- 6. dwunastnica: opuszka, zgięcie dwunastniczo-czcze, brodawki ----------
sto = trimesh.util.concatenate([S[k]['mesh'] for k in ['odzwiernik','zoladek_odzwiernikowa']])
dg = S['dwunastnica_gorna']['mesh']
g = geod(dg, near_mask(dg, sto, 3)); g /= g[np.isfinite(g)].max()
bulb, sup = Piece(dg, {'t': g}).cut('t', 0.5)
add('opuszka_dwunastnicy', bulb, 'Opuszka dwunastnicy', 'brzuch', 'Dwunastnica', BP, '#e8b080', syn=['bańka dwunastnicy'], approx=True, after='odzwiernik')
S['dwunastnica_gorna']['mesh'] = sup.m; S['dwunastnica_gorna']['syn'] = ['górna część dwunastnicy']
da = S['dwunastnica_wstepujaca']['mesh']; jej = S['jelito_czcze']['mesh']
g = geod(da, near_mask(da, jej, 3))
flex, asc = Piece(da, {'d': g}).cut('d', 14)
S['dwunastnica_wstepujaca']['mesh'] = asc.m
add('zgiecie_dwunastniczo_czcze', flex, 'Zgięcie dwunastniczo-czcze', 'brzuch', 'Dwunastnica', BP, '#c07850', syn=['zgięcie dwunastniczo czcze'], approx=True, after='dwunastnica_wstepujaca')
bd = S['przew_zolciowy_wspolny']['mesh']; duo_all = trimesh.util.concatenate([S[k]['mesh'] for k in ['dwunastnica_zstepujaca','dwunastnica_gorna','dwunastnica_pozioma']])
dd,_ = cKDTree(duo_all.vertices).query(bd.vertices)
Bend = bd.vertices[dd < np.percentile(dd, 3)].mean(0)
pap = duo_all.vertices[cKDTree(duo_all.vertices).query(Bend)[1]]
print('bile duct end', Bend.round(1), 'papilla', pap.round(1), 'gap', np.linalg.norm(Bend-pap).round(1))
amp, bd_rest = Piece(subdiv(bd,1)).cut(sf(Bend, 8), 0)
S['przew_zolciowy_wspolny']['mesh'] = bd_rest.m
add('banka_watrobowo_trzustkowa', amp, 'Bańka wątrobowo-trzustkowa', 'watroba', 'Drogi żółciowe', DER, '#3f9a3a', syn=['bańka Vatera','bańka wątrobowo trzustkowa'], approx=True, after='przew_zolciowy_wspolny')
def carve_papilla(key_point, r, nid, name, syn):
    for k in ['dwunastnica_zstepujaca','dwunastnica_gorna','dwunastnica_pozioma']:
        m = S[k]['mesh']
        if np.min(np.linalg.norm(m.vertices - key_point, axis=1)) < 1.0:
            inside, rest = Piece(m).cut(sf(key_point, r), 0)
            if len(inside.m.faces) == 0: continue
            S[k]['mesh'] = rest.m
            add(nid, inside, name, 'brzuch', 'Dwunastnica', DER, '#a04848', syn=syn, approx=True, after='dwunastnica_zstepujaca'); return
carve_papilla(pap, 5.0, 'brodawka_wieksza', 'Brodawka większa dwunastnicy', ['brodawka Vatera','brodawka większa'])
apd = S['przew_trzustkowy_dod']['mesh']
dd,_ = cKDTree(duo_all.vertices).query(apd.vertices); Aend = apd.vertices[dd < np.percentile(dd,3)].mean(0)
pap2 = duo_all.vertices[cKDTree(duo_all.vertices).query(Aend)[1]]
print('minor papilla', pap2.round(1), 'dist to major', np.linalg.norm(pap2-pap).round(1))
if np.linalg.norm(pap2 - pap) > 9: carve_papilla(pap2, 3.5, 'brodawka_mniejsza', 'Brodawka mniejsza dwunastnicy', ['brodawka mniejsza'])

# ---------- 7. odbytnica: bańka; zwieracz wewnętrzny odbytu ----------
rh = S['odbytnica']['mesh']; zlo, zhi = rh.vertices[:,2].min(), rh.vertices[:,2].max()
amp_r, up_r = Piece(rh).cut(zf(zlo + 0.6*(zhi - zlo)), 0)
S['odbytnica']['mesh'] = up_r.m; S['odbytnica']['name'] = 'Odbytnica – część górna'; S['odbytnica']['syn'] = ['odbytnica','część górna odbytnicy']; S['odbytnica']['approx'] = True
add('banka_odbytnicy', amp_r, 'Bańka odbytnicy', 'brzuch', 'Jelito grube', BP, '#a8604c', syn=['bańka odbytnicza'], approx=True, after='odbytnica')
ac = S['kanal_odbytu']['mesh']; acs = ac.copy(); acs.vertices = acs.vertices + acs.vertex_normals*1.6
z_ac = ac.vertices[:,2]; part = Piece(acs).cut(zf(z_ac.min() + 0.15*np.ptp(z_ac)), 0)[1]
add('zw_wewn_odbytu', part, 'Mięsień zwieracz wewnętrzny odbytu', 'brzuch', 'Mięśnie odbytu', DER, '#c06060', syn=['zwieracz wewnętrzny odbytu'], approx=True, muscle=True, after='zw_zewn_odbytu')

# ---------- 8. segmenty wątroby I–VIII (grupa alternatywna) ----------
seg = {k: bp(*v) for k,v in dict(I=['FJ2816','FJ1858'],II=['FJ2818'],III=['FJ2819'],IV=['FJ2820'],V=['FJ2821'],VI=['FJ2822'],VII=['FJ2409'],VIII=['FJ2823','FJ2824']).items()}
ar = dict(I=1,II=2,III=3,IV=4,V=5,VI=6,VII=7,VIII=8)
cols = ['#7a3026','#9a4436','#a85040','#b85a48','#8b3a2f','#9b4a3a','#7f3428','#a04a3c']
desc = dict(I='ogoniasty', II='boczny tylny lewy', III='boczny przedni lewy', IV='przyśrodkowy lewy', V='przedni przyśrodkowy prawy', VI='przedni boczny prawy', VII='tylny boczny prawy', VIII='tylny przyśrodkowy prawy')
prev = 'watroba_ogoniasty'
for i,(k,m) in enumerate(seg.items()):
    nid = 'segment_'+k
    add(nid, m, f'Segment {k} wątroby', 'watroba', 'Segmenty wątroby', BP, cols[i], syn=[f'segment {ar[k]} wątroby', f'segment {k}', f'segment {desc[k]}'], hidden=True, after=prev, alt='seg')
    prev = nid
for k in ['watroba_prawy','watroba_lewy','watroba_czworoboczny','watroba_ogoniasty']: S[k]['alt'] = 'lobe'

# ---------- 9. więzadła wątroby, żyła wrotna ----------
liver = trimesh.util.concatenate([S[k]['mesh'] for k in ['watroba_prawy','watroba_lewy','watroba_czworoboczny','watroba_ogoniasty']])
s4 = seg['IV']; s23 = trimesh.util.concatenate([seg['II'], seg['III']])
d4,_ = cKDTree(s23.vertices).query(s4.vertices); bpts = s4.vertices[d4 < 2.5]
hull = liver.convex_hull; dh = np.abs(trimesh.proximity.signed_distance(hull, bpts)); outer = bpts[dh < 6]
cl = liver.vertices.mean(0)
# porządkuj wzdłuż krzywej w płaszczyźnie strzałkowej (od tyłu-góry do przodu-dołu)
ang = np.arctan2(outer[:,2]-cl[2], -(outer[:,1]-cl[1])); o = np.argsort(ang); outer = outer[o]
nb = 16; bins = np.array_split(np.arange(len(outer)), nb); curve = np.array([outer[b].mean(0) for b in bins if len(b)])
fal_rows = []
for p in curve:
    out = p - cl; out[0] = 0; out /= np.linalg.norm(out)
    fal_rows.append([p + out*(0.5 + 16*t) for t in np.linspace(0,1,5)])
fal = sheet(np.array(fal_rows), 1.0)
add('wiezadlo_sierpowate', fal, 'Więzadło sierpowate wątroby', 'watroba', 'Więzadła wątroby', DER, C['lig'], syn=['więzadło sierpowate'], approx=True, after='watroba_ogoniasty')
low_front = curve[np.argmin(curve[:,2] + 0.5*curve[:,1])]   # wcięcie więzadła obłego na brzegu dolnym
colon_front = S['okreznica_poprzeczna']['mesh'].vertices[:,1].min()
umb = np.array([0.0, colon_front - 14, 960.0])
rl = tube([low_front, (low_front*0.6 + umb*0.4) + np.array([0,-6,0]), umb], 2.4)
add('wiezadlo_oble', rl, 'Więzadło obłe wątroby', 'watroba', 'Więzadła wątroby', DER, '#e8d8b0', syn=['więzadło obłe'], approx=True, after='wiezadlo_sierpowate')
add('zyla_wrotna', bp('FJ1853','FJ1893','FJ1913','FJ1914','FJ2404','FJ2405','FJ3073','FJ3074','FJ3102','FJ3111','FJ3112','FJ3113','FJ3122','FJ3124','FJ3125','FJ3126','FJ3127','FJ3128'),
    'Żyła wrotna', 'watroba', 'Naczynia', BP, '#5a6ec8', syn=['żyła wrotna wątroby'], hidden=True, after='przew_trzustkowy_dod')

S2 = {k: S[k] for k in order}
for k,v in S2.items(): v.setdefault('alt', None)
pickle.dump(S2, open('S.pkl','wb'))
print('total', len(S2))
