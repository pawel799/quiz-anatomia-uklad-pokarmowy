import pickle, json, numpy as np, trimesh, fast_simplification, os
S = pickle.load(open('S.pkl','rb'))
def dec(m, n):
    if len(m.faces) <= n: return m
    v,f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1-n/len(m.faces))
    return trimesh.Trimesh(v, f)
allv = np.vstack([v['mesh'].vertices for v in S.values()])
center = (allv.max(0)+allv.min(0))/2
scene = trimesh.Scene(); meta = []
tot = 0
for k, v in S.items():
    m = v['mesh'].copy()
    cap = 24000 if k.startswith('watroba_prawy') else 12000 if (k.startswith('siec_') or k.startswith('krezka_jel') or k.startswith('okreznica') or k.startswith('jelito')) else 6000 if v['muscle'] else 10000
    if not v.get('nodec'): m = dec(m, cap)
    m.remove_unreferenced_vertices()
    vv = (m.vertices - center) / 1000.0
    vv = np.c_[vv[:,0], vv[:,2], -vv[:,1]]   # BP3D (Z-up, -Y anterior) -> three.js (Y-up, +Z anterior)
    m = trimesh.Trimesh(vv, m.faces, process=False)
    tot += len(m.faces)
    scene.add_geometry(m, node_name=k, geom_name=k)
    meta.append(dict(id=k, name=v['name'], syn=v['syn'], region=v['region'], group=v['group'], color=v['color'], approx=v['approx'], hidden=v['hidden'], muscle=v['muscle'], src=v['src'], alt=v.get('alt')))
print('faces', tot, 'structures', len(meta))
os.makedirs('../app/models', exist_ok=True); os.makedirs('../app/data', exist_ok=True)
scene.export('/tmp/raw.glb')
json.dump(meta, open('../app/data/structures.json','w'), ensure_ascii=False, indent=1)
