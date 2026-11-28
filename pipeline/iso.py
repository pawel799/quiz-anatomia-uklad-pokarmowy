import numpy as np, trimesh
def split_iso(m, val, thr=0.0):
    """Cut mesh along the iso-line val==thr (val: per-vertex scalar). Returns (below, above, newval_below, newval_above)."""
    V = m.vertices.copy(); F = m.faces; s = val - thr
    s = np.where(np.abs(s) < 1e-9, 1e-9, s)
    newV = [V]; newS = [s]; nV = len(V); cache = {}
    def edge_pt(a, b):
        key = (min(a,b), max(a,b))
        if key in cache: return cache[key]
        nonlocal nV
        t = s[a] / (s[a] - s[b]); p = V[a] + t*(V[b]-V[a])
        newV.append(p[None]); newS.append(np.array([0.0])); cache[key] = nV; nV += 1
        return cache[key]
    neg, pos = [], []
    sg = s[F] > 0
    cnt = sg.sum(1)
    for f, c in zip(F[cnt==0], cnt[cnt==0]): pass
    neg.extend(F[cnt==0].tolist()); pos.extend(F[cnt==3].tolist())
    for f in F[(cnt==1)|(cnt==2)]:
        p = s[f] > 0
        # find the lone vertex
        lone = np.where(p != (p.sum()>=2))[0][0] if p.sum() in (1,2) else None
        i0 = lone; i1 = (i0+1)%3; i2 = (i0+2)%3
        a, b, c = f[i0], f[i1], f[i2]
        ab = edge_pt(a, b); ac = edge_pt(a, c)
        tri_lone = [a, ab, ac]; quad = [[ab, b, c], [ab, c, ac]]
        if s[a] > 0: pos.append(tri_lone); neg.extend(quad)
        else: neg.append(tri_lone); pos.extend(quad)
    VV = np.vstack(newV); SS = np.concatenate(newS) + thr
    def mk(faces):
        faces = np.array(faces, dtype=np.int64).reshape(-1,3)
        mm = trimesh.Trimesh(VV, faces, process=False)
        used = np.unique(faces); remap = -np.ones(len(VV), int); remap[used] = np.arange(len(used))
        return trimesh.Trimesh(VV[used], remap[faces], process=False), SS[used]
    (A, sa), (B, sb) = mk(neg), mk(pos)
    return A, B, sa, sb

class Piece:
    """mesh + named per-vertex fields that get interpolated through cuts"""
    def __init__(self, m, fields=None):
        self.m = m; self.f = fields or {}
    def cut(self, field, thr):
        """returns (below, above) Pieces"""
        val = self.f[field] if isinstance(field, str) else field(self.m.vertices)
        # cut, then re-interpolate every stored field on new vertices (positional fields recomputed if callable stored)
        A, B, sa, sb = split_iso(self.m, val, thr)
        out = []
        for M in (A, B):
            nf = {}
            for k, v in self.f.items():
                # interpolate by nearest original vertices barycentric approx: use linear interp along the cut edges via KD nearest of 2
                nf[k] = _interp(self.m, v, M.vertices)
            out.append(Piece(M, nf))
        return out[0], out[1]
def _interp(m, vals, pts):
    from scipy.spatial import cKDTree
    t = cKDTree(m.vertices); d, i = t.query(pts, k=2)
    w = 1.0/np.maximum(d, 1e-9); w /= w.sum(1)[:,None]
    exact = d[:,0] < 1e-7
    out = (vals[i]*w).sum(1); out[exact] = vals[i[exact,0]]
    return out
