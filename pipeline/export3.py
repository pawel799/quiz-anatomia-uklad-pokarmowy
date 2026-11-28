import pickle, json, numpy as np, trimesh, fast_simplification
S = pickle.load(open('S3.pkl','rb'))
def dec(m, n):
    if len(m.faces) <= n: return m
    v,f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1-n/len(m.faces))
    return trimesh.Trimesh(v, f)
def meshes(v):
    return {'C': v['mesh']} if v.get('parts') is None else v['parts']
allv = np.vstack([p.vertices for v in S.values() for p in meshes(v).values()])
center = (allv.max(0)+allv.min(0))/2
scene = trimesh.Scene(); meta = []; tot = 0
for k, v in S.items():
    cap = 24000 if k.startswith('watroba_prawy') else 12000 if (k.startswith('siec_') or k.startswith('krezka_jel') or k.startswith('okreznica') or k.startswith('jelito')) else 6000 if v['muscle'] else 10000
    sides = []
    for s, m in meshes(v).items():
        m = m.copy()
        if not v.get('nodec'): m = dec(m, cap)
        m.remove_unreferenced_vertices()
        vv = (m.vertices - center) / 1000.0
        vv = np.c_[vv[:,0], vv[:,2], -vv[:,1]]
        m = trimesh.Trimesh(vv, m.faces, process=False); tot += len(m.faces)
        nn = k if s == 'C' else f'{k}__{s}'
        scene.add_geometry(m, node_name=nn, geom_name=nn); sides.append(s)
    meta.append(dict(id=k, name=v['name'], syn=v['syn'], parents=v.get('parents', []), region=v['region'], group=v['group'], color=v['color'],
                     approx=v['approx'], hidden=v['hidden'], muscle=v['muscle'], src=v['src'], alt=v.get('alt'), sides=sides))
print('faces', tot, 'structures', len(meta))
scene.export('pok_raw.glb')
json.dump(meta, open('../app/data/pokarmowy.json','w'), ensure_ascii=False, indent=1)
