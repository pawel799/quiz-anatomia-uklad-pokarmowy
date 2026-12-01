# Układ mięśniowy (Z-Anatomy, CC BY-SA 4.0) + szkielet jako tło
import json, re, numpy as np, trimesh, fast_simplification, collections, os
from lib import za, zs
from muscles_spec import M, KEEP
M = [m for m in M if m[0] in KEEP]
_mz = [m for m in M if m[0].startswith('m_miedzyzebrowe')]   # jedna pozycja: „Mięśnie międzyżebrowe” (jak na rycinie)
M = [m for m in M if not m[0].startswith('m_miedzyzebrowe')]
M.insert([i for i, m in enumerate(M) if m[0] == 'm_zebaty_przedni'][0] + 1,
         ('m_miedzyzebrowe', 'Mięśnie międzyżebrowe', _mz[0][2], 2, sum([m[4] for m in _mz], []), ['mięśnie międzyżebrowe zewnętrzne', 'mięśnie międzyżebrowe wewnętrzne', 'międzyżebrowe'], []))
assert len(M) == len(KEEP) - 1, (len(M), len(KEEP))
def dec(m, n):
    if len(m.faces) <= n: return m
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1-n/len(m.faces))
    return trimesh.Trimesh(v, f)
names = {re.sub(r'_[0-9a-f]{6}$', '', n) for n in zs('musc').graph.nodes_geometry}   # nazwy węzłów Z-Anatomy bez sufiksu
COL = {1: '#c8574f', 2: '#b0473f', 3: '#8f3a34'}
REG = {'glowa':'Głowa','szyja':'Szyja','tulow':'Klatka piersiowa i brzuch','grzbiet':'Grzbiet','kg':'Kończyna górna','kd':'Kończyna dolna'}
ents = []; geoms = {}
for (id, nm, reg, layer, bases, syn, parents) in M:
    parts = {}
    for side, suf in (('L','.l'), ('R','.r'), ('C','')):
        ms = [za(b+suf, 'musc') for b in bases if (b+suf) in names]
        ms = [m for m in ms if m is not None and len(m.faces)]
        if ms: parts[side] = trimesh.util.concatenate(ms)
    if 'L' in parts or 'R' in parts: parts.pop('C', None)
    assert parts, id
    raw = sum(len(p.faces) for p in parts.values())
    cap = 4500 if raw > 40000 else 3000
    for s, p in parts.items():
        p.merge_vertices(); geoms[id if s == 'C' else f'{id}__{s}'] = dec(p, cap)
    col = '#e3d9b8' if id in ('czepiec_sciegnisty','kresa_biala','sciegno_pietowe') else COL[layer]
    ents.append(dict(id=id, name=nm, syn=syn, parents=parents, region=reg, group=REG[reg], layer=layer, color=col,
                     approx=False, hidden=False, muscle=True, src='Z-Anatomy', sides=sorted(parts)))
# kość gnykowa – klikalna
hy = za('Hyoid bone', 'skel'); hy.merge_vertices(); geoms['kosc_gnykowa'] = dec(hy, 3000)
ents.append(dict(id='kosc_gnykowa', name='Kość gnykowa', syn=['gnykowa'], parents=[], region='szyja', group='Kości (punkty orientacyjne)', layer=2,
                 color='#eee6cf', approx=False, hidden=False, muscle=False, src='Z-Anatomy', sides=['C']))
# szkielet tło
s = zs('skel'); bones = collections.defaultdict(list)
for n in s.graph.nodes_geometry:
    b = re.sub(r'_[0-9a-f]{6}$', '', n)
    if re.search(r'\.(i|t|j|e\d*[lr]|o\d*[lr]|g)$', b) or b.startswith('('): continue
    if re.search(r'muscle|ligament|membrane|tendon|fascia|bursa|disc|meniscus|canine|incisor|premolar|molar|Incus|Malleus|Stapes|cells of ethmoid|Sinus|Hyoid', b, re.I): continue
    T, g = s.graph.get(n); m = s.geometry[g].copy(); m.apply_transform(T); bones[b].append(m)
sk = trimesh.util.concatenate([trimesh.util.concatenate(v) for v in bones.values()]); sk.vertices *= 1000
sk.merge_vertices(); print('skeleton raw', len(sk.faces)); sk = dec(sk, 140000)
# centrowanie (wspólne dla mięśni i szkieletu), mm -> m; Z-Anatomy: Y w górę, +Z do przodu, -X = prawa strona
allv = np.vstack([g.vertices for g in geoms.values()] + [sk.vertices]); c = (allv.max(0) + allv.min(0)) / 2
def tf(m): return trimesh.Trimesh((m.vertices - c) / 1000.0, m.faces, process=False)
scene = trimesh.Scene(); tot = 0
for k, g in geoms.items():
    g = tf(g); tot += len(g.faces); scene.add_geometry(g, node_name=k, geom_name=k)
scene.export('musc_raw.glb')
sc2 = trimesh.Scene(); sc2.add_geometry(tf(sk), node_name='szkielet', geom_name='szkielet'); sc2.export('skel_raw.glb')
json.dump(ents, open('../app/data/miesniowy.json','w'), ensure_ascii=False, indent=1)
print('muscle entries', len(ents), 'meshes', len(geoms), 'faces', tot, 'skeleton', len(sk.faces))
