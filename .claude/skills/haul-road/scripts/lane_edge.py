import numpy as np, pickle, sys
from collections import defaultdict, Counter
SP=sys.argv[1]; B=sys.argv[2]
G=pickle.load(open(SP+'/geo.pkl','rb')); v=G[388978][2]; fa=G[388978][3]
F=np.load(B+'/face.npy'); P=F[:,:2]
# weld vertices
key=np.round(v,3); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); V=u; FA=inv[fa]
nz=np.cross(V[FA[:,1]]-V[FA[:,0]],V[FA[:,2]]-V[FA[:,0]]); nn=nz/np.linalg.norm(nz,axis=1)[:,None]
top=FA[np.nan_to_num(np.abs(nn[:,2]))>0.3]; print('verts',len(V),'faces',len(FA),'top',len(top))
c=Counter(tuple(sorted(e)) for f in top for e in ((f[0],f[1]),(f[1],f[2]),(f[2],f[0])))
be=[e for e,k in c.items() if k==1]; adj=defaultdict(list)
for a,b in be: adj[a].append(b); adj[b].append(a)
print('boundary edges',len(be),'degree counts',Counter(len(x) for x in adj.values()))
# chain loop
st=be[0][0]; loop=[st]; prev=None; cur=st
while True:
    nx=[w for w in adj[cur] if w!=prev]
    if not nx: break
    prev,cur=cur,nx[0]
    if cur==st: break
    loop.append(cur)
print('loop length',len(loop),'of',len(adj))
L=V[loop][:,:2]
D=np.hypot(*(L[:,None]-L[None]).transpose(2,0,1)); i,j=np.unravel_index(D.argmax(),D.shape)
i,j=sorted((i,j)); c1=L[i:j+1]; c2=np.vstack([L[j:],L[:i+1]])[::-1]
def trim(a,b):
    d=np.array([np.hypot(*(b-q).T).min() for q in a]); return a[d>2.0]
c1t=trim(c1,c2); c2t=trim(c2,c1)
def dface(a): return np.mean([np.hypot(*(P-q).T).min() for q in a[::max(1,len(a)//50)]])
print('chain lengths',len(c1t),len(c2t),'mean dist to RW3 face',dface(c1t),dface(c2t))
gore=c1t if dface(c1t)<dface(c2t) else c2t
# orient from SE (near face start) to NW
if np.hypot(*(gore[0]-P[0]))>np.hypot(*(gore[-1]-P[0])): gore=gore[::-1]
z={}
np.save(SP+'/g38_gore_edge.npy',gore); print('gore edge pts',len(gore),'length %.1f'%np.hypot(*np.diff(gore,axis=0).T).sum(), gore[0].round(1),gore[-1].round(1))
