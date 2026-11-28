import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def render(items, fn, azim=-90, elev=0, size=8):
  fig=plt.figure(figsize=(size,size)); ax=fig.add_subplot(111,projection='3d')
  allv=[]
  L=np.array([0.3,-1,0.5]); L/=np.linalg.norm(L)
  for m,c in items:
    tri=m.vertices[m.faces]; n=m.face_normals
    sh=0.35+0.65*np.clip(np.abs(n@L),0,1)
    col=np.array(matplotlib.colors.to_rgb(c))[None,:]*sh[:,None]
    pc=Poly3DCollection(tri,facecolors=np.clip(col,0,1),linewidths=0); ax.add_collection3d(pc); allv.append(m.vertices)
  v=np.vstack(allv); c=(v.max(0)+v.min(0))/2; r=np.ptp(v,0).max()/2
  ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
  ax.view_init(elev=elev,azim=azim); ax.set_proj_type('ortho'); ax.set_box_aspect((1,1,1))
  plt.tight_layout(); plt.savefig(fn,dpi=80); plt.close()
