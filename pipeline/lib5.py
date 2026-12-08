# Wspólne narzędzia rundy 5 (nowe sekcje 3D). Współrzędne wyjściowe jak w three.js: Y w górę, +Z do przodu,
# −X = prawa strona pacjenta, jednostki: metry. BodyParts3D (mm, Z w górę, −Y do przodu) → bp2t().
import json, os, sys, re, glob, numpy as np, trimesh, fast_simplification
from trimesh.creation import icosphere, cylinder, capsule, revolve, extrude_polygon
from shapely.geometry import Polygon
OUT = os.environ.get('R5OUT', '/tmp/r5'); DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'data')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)

# ---------- źródła ----------
_zs = {}
def zs(f):
    if f not in _zs: _zs[f] = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'za', f + '.glb'))
    return _zs[f]
def za_raw(name, f='visc'):
    s = zs(f); ms = []
    for n in s.graph.nodes_geometry:
        if n == name or (n.startswith(name + '_') and re.fullmatch(r'[0-9a-f]{6}', n[len(name) + 1:])):
            T, g = s.graph.get(n); m = s.geometry[g].copy(); m.apply_transform(T); ms.append(m)
    if not ms: raise KeyError(name)
    m = trimesh.util.concatenate(ms); m.vertices *= 1000; return m
def za(name, f='visc'):
    """Z-Anatomy → układ BodyParts3D (mm)."""
    m = za_raw(name, f); M = np.eye(4); M[:3, :3] = [[1, 0, 0], [0, 0, -1], [0, 1, 0]]; M[:3, 3] = [0, -99, -66]; m.apply_transform(M); return m
_bpcache = {}
def bp(*fids):
    ms = []
    for fid in fids:
        if fid not in _bpcache:
            here = os.path.dirname(os.path.abspath(__file__))
            f = (glob.glob(f'{here}/partof/*/{fid}.obj') + glob.glob(f'{here}/isa/*/{fid}.obj'))[0]
            _bpcache[fid] = trimesh.load(f, process=True)
        ms.append(_bpcache[fid].copy())
    return trimesh.util.concatenate(ms)
def bp2t(m, center):
    """mm BodyParts3D → metry three.js względem środka center (mm, układ BP)."""
    v = (np.asarray(m.vertices) - center) / 1000.0
    return trimesh.Trimesh(np.c_[v[:, 0], v[:, 2], -v[:, 1]], m.faces, process=False)
def P2t(p, center):
    p = (np.asarray(p, float) - center) / 1000.0; return np.array([p[0], p[2], -p[1]])

# ---------- geometria ----------
def dec(m, n):
    if len(m.faces) <= n: return m
    v, f = fast_simplification.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32), target_reduction=1 - n / len(m.faces))
    return trimesh.Trimesh(v, f)
def ell(c, r, sub=3):
    m = icosphere(subdivisions=sub); m.vertices *= np.asarray(r, float); m.vertices += np.asarray(c, float); return m
def _align(a, b):
    d = b - a; L = np.linalg.norm(d); M = trimesh.geometry.align_vectors([0, 0, 1], d / L); M[:3, 3] = (a + b) / 2; return M
def tube(a, b, r, sec=12):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return capsule(height=max(np.linalg.norm(b - a), 1e-7), radius=r, count=[sec, sec // 2 + 2]).apply_transform(_align(a, b))
def cyl(a, b, r, sec=16):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return cylinder(radius=r, height=max(np.linalg.norm(b - a), 1e-7), sections=sec).apply_transform(_align(a, b))
def cat(ms): ms = [m for m in ms if m is not None and len(m.faces)]; return trimesh.util.concatenate(ms) if ms else None
def catmull(pts, n=12):
    P = np.asarray(pts, float); P = np.vstack([P[0], P, P[-1]]); out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return np.array(out)
def sweep(path, r, sec=12, smooth=True, cap=True, n=8):
    """Rura wzdłuż ścieżki (r: liczba albo lista promieni dla punktów ścieżki po wygładzeniu)."""
    pts = catmull(path, n) if smooth else np.asarray(path, float)
    R = np.full(len(pts), r, float) if np.isscalar(r) else np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(r)), r)
    T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
    N = np.cross(T[0], up); N /= np.linalg.norm(N); V = []; F = []
    for i, p in enumerate(pts):
        if i: N = N - T[i] * (N @ T[i]); N /= np.linalg.norm(N) + 1e-12
        B = np.cross(T[i], N)
        for k in range(sec):
            a = 2 * np.pi * k / sec; V.append(p + R[i] * (np.cos(a) * N + np.sin(a) * B))
    for i in range(len(pts) - 1):
        for k in range(sec):
            a, b, c, d = i * sec + k, i * sec + (k + 1) % sec, (i + 1) * sec + k, (i + 1) * sec + (k + 1) % sec
            F += [[a, c, b], [b, c, d]]
    V = np.array(V)
    if cap:
        c0 = len(V); c1 = c0 + 1; V = np.vstack([V, pts[0], pts[-1]]); L = (len(pts) - 1) * sec
        for k in range(sec): F += [[c0, k, (k + 1) % sec], [c1, L + (k + 1) % sec, L + k]]
    return trimesh.Trimesh(V, np.array(F), process=False)
def slice_keep(m, origin, normal, cap=False):
    """Zostawia część siatki po stronie normal (przekrój)."""
    try:
        r = trimesh.intersections.slice_mesh_plane(m, normal, origin, cap=cap)
    except Exception:
        r = trimesh.intersections.slice_mesh_plane(m, normal, origin, cap=False)
    return r
def smooth(m, it=5):
    m = m.copy(); trimesh.smoothing.filter_taubin(m, iterations=it); return m
def colored(m, hexc):
    m = m.copy(); c = np.array([int(hexc[i:i + 2], 16) for i in (1, 3, 5)] + [255], np.uint8)
    m.visual = trimesh.visual.ColorVisuals(m, vertex_colors=np.tile(c, (len(m.vertices), 1))); return m

# ---------- sekcja ----------
class Sec:
    """Sekcja: wpisy (id, nazwa, siatki per strona) w metrach three.js. center: przesunięcie końcowe (wyśrodkowanie)."""
    def __init__(s, name, src='', cap=6000):
        s.name = name; s.ents = []; s.geo = {}; s.ctx = []; s.src = src; s.cap = cap
    def add(s, id, name, meshes, color, syn=(), parents=(), region='all', group='', approx=False, src=None, info='', view=None,
            opt=None, side_names=None, cap=None, hidden=False, flat=False):
        if not isinstance(meshes, dict): meshes = {'C': meshes}
        sides = []
        assert not any(e['id'] == id for e in s.ents), id
        for side, m in meshes.items():
            if m is None or not len(m.faces): continue
            m = dec(m, cap or s.cap)
            if flat: m = m.copy(); m.unmerge_vertices(); m.metadata['flat'] = True
            s.geo[id if side == 'C' else f'{id}__{side}'] = m; sides.append(side)
        assert sides, id
        e = dict(id=id, name=name, syn=list(syn), parents=list(parents), region=region, group=group, color=color, approx=bool(approx),
                 hidden=hidden, muscle=False, src=src if src is not None else s.src, alt=None, sides=sides)
        for k, v in (('sideNames', side_names), ('info', info), ('view', view), ('opt', opt)):
            if v: e[k] = v
        s.ents.append(e)
    def context(s, m, hexc, glass=False, cap=8000, flat=False, view=None):
        if m is not None and len(m.faces):
            m = dec(m, cap).copy()
            if flat: m.unmerge_vertices()
            s.ctx.append((colored(m, hexc), glass, view))
    def export(s, recenter=True):
        allv = np.vstack([m.vertices for m in s.geo.values()])
        c = (allv.max(0) + allv.min(0)) / 2 if recenter else np.zeros(3)
        sc = trimesh.Scene(); tot = 0
        for k, m in s.geo.items():
            fl = m.metadata.get('flat'); m = trimesh.Trimesh(m.vertices - c, m.faces, process=not fl)
            if not fl: m.remove_unreferenced_vertices()
            tot += len(m.faces); sc.add_geometry(m, node_name=k, geom_name=k)
        sc.export(f'{OUT}/{s.name}.glb')
        if s.ctx:
            sc2 = trimesh.Scene()
            for i, (m, glass, view) in enumerate(s.ctx):
                m = trimesh.Trimesh(m.vertices - c, m.faces, visual=m.visual, process=False); nm = f'ctx{i}' + ('_glass' if glass else '') + (f'__v_{view}' if view else ''); sc2.add_geometry(m, node_name=nm, geom_name=nm); tot += len(m.faces)
            sc2.export(f'{OUT}/{s.name}_ctx.glb')
        names = [e['name'].lower() for e in s.ents]; dup = {n for n in names if names.count(n) > 1}
        assert not dup, dup
        json.dump(s.ents, open(os.path.join(DATA, s.name + '.json'), 'w'), ensure_ascii=False, indent=1)
        print(s.name, 'struktur', len(s.ents), 'ścian', tot, 'ctx', len(s.ctx))
        return c

# ---------- objętości (marching cubes) ----------
from scipy import ndimage as ndi
def grid(lo, hi, h):
    xs = [np.arange(lo[i], hi[i] + h / 2, h) for i in range(3)]
    X, Y, Z = np.meshgrid(*xs, indexing='ij'); return X, Y, Z, np.array([x[0] for x in xs]), h
def vol_mesh(mask, origin, h, sigma=1.0, level=0.5):
    from skimage.measure import marching_cubes
    f = ndi.gaussian_filter(np.pad(mask.astype(np.float32), 2), sigma) if sigma else np.pad(mask.astype(np.float32), 2)
    if f.max() < level: return None
    v, fa, _, _ = marching_cubes(f, level)
    v = (v - 2) * h + origin
    m = trimesh.Trimesh(v, fa[:, ::-1], process=True)
    return m
