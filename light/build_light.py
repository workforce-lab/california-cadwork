# Text-line build of a light test copy. No IFC library. Untouched statements are written byte for byte.
import re, sys, numpy as np
src, dst, target = sys.argv[1], sys.argv[2], int(sys.argv[3])
FS, PL, F0, F1 = 20335, 254912, 20336, 254911
data = open(src,'r',encoding='latin-1',newline='').read()
lines = data.split('\n')   # each keeps its '\r'
# group lines into statements
stmts=[]; cur=[]; 
for ln in lines:
    cur.append(ln)
    s=''.join(l.rstrip('\r') for l in cur)
    if not s.startswith('#') or s.endswith(';'):
        stmts.append(cur); cur=[]
if cur: stmts.append(cur)
idre=re.compile(r'^#(\d+)\s*=')
def sid(st):
    m=idre.match(st[0]); return int(m.group(1)) if m else None
body=lambda st:''.join(l.rstrip('\r') for l in st)
byid={sid(st):i for i,st in enumerate(stmts) if sid(st) is not None}
# read tree mesh
pts=np.array([[float(v) for v in p.split(',')] for p in re.findall(r'\(([^()]+)\)', body(stmts[byid[PL]]).split('(',1)[1])])
fsb=body(stmts[byid[FS]])
order=[int(r) for r in re.findall(r'#(\d+)',fsb.split('(',1)[1])][1:]
assert len(order)==F1-F0+1 and set(order)==set(range(F0,F1+1))
def faceidx(f):
    b0=body(stmts[byid[f]]); return [int(v) for v in re.findall(r'\d+', b0.split('(',1)[1])]
tl=[faceidx(f) for f in order]
assert all(len(t)==3 for t in tl), [t for t in tl if len(t)!=3][:3]
tri=np.array(tl)-1
print('in: points',len(pts),'faces',len(tri))
lo=pts.min(0); hi=pts.max(0); print('bbox',lo.round(3),hi.round(3))
def cluster(h):
    key=np.floor((pts-lo)/h).astype(np.int64)
    uk,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    newp=np.zeros((len(uk),3)); np.add.at(newp,inv,pts); newp/=np.bincount(inv)[:,None]
    t=inv[tri]
    ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t=t[ok]
    _,first=np.unique(np.sort(t,1),axis=0,return_index=True); t=t[np.sort(first)]
    used=np.unique(t); remap=-np.ones(len(newp),int); remap[used]=np.arange(len(used))
    return newp[used], remap[t]
a,b=0.001,2.0
for _ in range(40):
    h=(a*b)**0.5; P,T=cluster(h)
    if len(T)>target: a=h
    else: b=h
P,T=cluster(b); print(f'cell {b*100:.1f} cm -> points {len(P)} faces {len(T)}')
print('new bbox',P.min(0).round(3),P.max(0).round(3))
fmt=lambda v: (f'{v:.4f}'.rstrip('0'))
plist='#%d= IFCCARTESIANPOINTLIST3D((%s),$);'%(PL, ','.join('(%s,%s,%s)'%tuple(fmt(c) for c in p) for p in P))
fids=list(range(F0,F0+len(T)))
newfs=re.sub(r'\(#[\d,#]+\)', '('+','.join('#%d'%f for f in fids)+')', fsb, count=1)
assert newfs.startswith('#%d='%FS) and '#%d'%PL in newfs
facel={f:'#%d= IFCINDEXEDPOLYGONALFACE((%d,%d,%d));'%(f,*(T[i]+1)) for i,f in enumerate(fids)}
fl=re.compile(r'-?\d+\.\d*(?:E[-+]?\d+)?')
def rnd(m): return fmt(float(m.group()))
out=[]; nrounded=0
for st in stmts:
    i=sid(st); eol='\r' if st[-1].endswith('\r') else ''
    if i==PL: out.append(plist+eol); continue
    if i==FS: out.append(newfs+eol); continue
    if i is not None and F0<=i<=F1:
        if i in facel: out.append(facel[i]+eol)
        continue
    if i is not None and re.match(r'^#\d+\s*=\s*IFCCARTESIANPOINT(LIST3D|LIST2D)?\(',st[0]):
        b0=body(st); head,args=b0.split('(',1); nb=head+'('+fl.sub(rnd,args)
        if nb!=b0: nrounded+=1; out.append(nb+eol); continue
    out.extend(st)
open(dst,'w',encoding='latin-1',newline='').write('\n'.join(out))
print('rounded point statements',nrounded)
