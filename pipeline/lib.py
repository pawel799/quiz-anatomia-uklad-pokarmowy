import trimesh,numpy as np,glob
_s={}
def zs(f):
  if f not in _s: _s[f]=trimesh.load(f'za/{f}.glb')
  return _s[f]
import re
def za(name,f='visc'):
  s=zs(f); ms=[]
  for n in s.graph.nodes_geometry:
    if n==name or (n.startswith(name+'_') and re.fullmatch(r'[0-9a-f]{6}',n[len(name)+1:])):
      T,g=s.graph.get(n); m=s.geometry[g].copy(); m.apply_transform(T); ms.append(m)
  if not ms: return None
  m=trimesh.util.concatenate(ms); m.vertices*=1000; return m
def bp(*fids):
  ms=[]
  for fid in fids:
    f=(glob.glob(f'partof/*/{fid}.obj')+glob.glob(f'isa/*/{fid}.obj'))[0]
    ms.append(trimesh.load(f,process=True))
  return trimesh.util.concatenate(ms)

def base_tf():
  # Z-Anatomy (mm, Y-up) -> BodyParts3D (mm, Z-up, -Y anterior)
  M=np.eye(4); M[:3,:3]=[[1,0,0],[0,0,-1],[0,1,0]]; M[:3,3]=[0,-99,-66]; return M
def za_bp(name,f='visc'):
  m=za(name,f)
  if m is None: return None
  m.apply_transform(base_tf()); return m
def fit(za_names, bp_mesh, f='visc', scale=False):
  import trimesh.registration as R
  src=trimesh.util.concatenate([za_bp(n,f) for n in za_names])
  pts=src.sample(4000) if len(src.faces) else src.vertices
  M,_,cost=R.icp(pts, bp_mesh, initial=np.eye(4), threshold=1e-6, max_iterations=60, reflection=False, scale=scale)
  return M,cost
def landmark(jname, target, f='visc'):
  m=za_bp(jname,f)
  if m is None: return None
  v=m.vertices
  # cluster into two ends along principal axis
  c=v.mean(0); u,s,vt=np.linalg.svd(v-c); ax=vt[0]; t=(v-c)@ax
  e1=v[t<=np.percentile(t,15)].mean(0); e2=v[t>=np.percentile(t,85)].mean(0)
  d1=abs(trimesh.proximity.signed_distance(target,[e1])[0]); d2=abs(trimesh.proximity.signed_distance(target,[e2])[0])
  return e1 if d1<d2 else e2
