"""Haul road beside a wall: pavement, cut and fill from the ground before the road.

    python -I .claude/skills/haul-road/scripts/haul_road.py FOLDER/project.json

Run it from the root of the repository, after lane_edge.py. It writes the profile to profile_out of
the project file and the solids to meshes_out in the temp folder.
"""
import sys, json, pickle, os, tempfile, numpy as np, trimesh, manifold3d as m3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import haul_project as hp
PRJ = hp.load(sys.argv[1]); DES = PRJ["design"]
g = hp.geo()
face=np.load(PRJ['face']); P=face[:,:2]; S=face[:,4]
T=trimesh.Trimesh(*hp.terrain(PRJ),process=False)   # the ground before the road
print('terrain watertight',T.is_watertight,'vol %.0f'%T.volume, 'zmin %.2f'%T.vertices[:,2].min())
K=json.load(open(PRJ['krail_near']))['gore']; ks=np.array([x['s'][0] for x in K])
def frame(s):
    k=np.searchsorted(S,s)-1; k=min(max(k,0),len(S)-2)
    t=(P[k+1]-P[k]); t/=np.linalg.norm(t); o=P[k]+t*(s-S[k]); n=np.array([-t[1],t[0]]); return o,t,n
# sign of n: y<0 away from the wall, toward the road
TR=T.triangles; LO=TR[:,:,:2].min(1); HI=TR[:,:,:2].max(1)
def gz(q):
    k=np.where((LO[:,0]<=q[0])&(HI[:,0]>=q[0])&(LO[:,1]<=q[1])&(HI[:,1]>=q[1]))[0]; best=None
    for t in TR[k]:
        a,b,c=t; v0=b[:2]-a[:2]; v1=c[:2]-a[:2]; v2=np.asarray(q[:2])-a[:2]
        den=v0[0]*v1[1]-v1[0]*v0[1]
        if abs(den)<1e-12: continue
        u=(v2[0]*v1[1]-v1[0]*v2[1])/den; w=(v0[0]*v2[1]-v2[0]*v0[1])/den
        if u>=-1e-9 and w>=-1e-9 and u+w<=1+1e-9:
            z=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2]); best=z if best is None or z>best else best
    return best
DATUM=PRJ['datum_z']; S_RAMP=PRJ['s_end']
W=DES['width']; T_PAV=DES['pavement']; XS=DES['cross_fall']; CUT=DES['cut_slope']; PAD=DES['clear_feet']; CLR=DES['clear_krail']; EDGE=DES['cut_clip']
GMAX=DES['grade_max']; FILL=DES['fill_slope']
it = hp.ifctext()
ents=it.load(PRJ['source_ifc'])
G2=[m for i in PRJ['ground_elements'] for m in it.product(ents,i)['meshes'] if m[1] is not None]
def gz2(q):
    zz=[g.top_z(m,np.asarray(q[:2],float)) for m in G2]; zz=[z for z in zz if z is not None]; return max(zz) if zz else None
def soff(q):
    best=None
    for k in range(len(P)-1):
        a,b=P[k],P[k+1]; d=b-a; L=np.hypot(*d); u=d/L; tt=np.clip((q-a)@u,0,L); f=a+u*tt
        dd=np.hypot(*(q-f)); cr=u[0]*(q-a)[1]-u[1]*(q-a)[0]
        if best is None or dd<best[0]: best=(dd,S[k]+tt,np.sign(cr)*dd)
    return best[1],best[2]
fk=[(soff(f[:2]),f[:2]) for f in hp.front_feet(PRJ)]
# outermost front foot in each 2.44 m bin, ordered along the wall
bins={}
for (s_,y_),q in fk:
    b=int(s_//2.44)
    if b not in bins or y_<bins[b][1]: bins[b]=(s_,y_,q)
FT=np.array([bins[b][2] for b in sorted(bins)]); FS=np.array([bins[b][0] for b in sorted(bins)])
# wall-side road edge: offset of the foot line by PAD outward, then pushed out so that every foot is PAD or more away
d=np.r_[0,np.cumsum(np.hypot(*np.diff(FT,axis=0).T))]
sm=np.arange(0,d[-1],2.0); L=np.c_[np.interp(sm,d,FT[:,0]),np.interp(sm,d,FT[:,1])]
L=np.array([L[max(0,i-3):i+4].mean(0) for i in range(len(L))])
Tg=np.gradient(L,axis=0); Tg/=np.linalg.norm(Tg,axis=1)[:,None]; N=np.c_[-Tg[:,1],Tg[:,0]]
for k in range(len(L)):
    if abs(soff(L[k]+N[k])[1])<abs(soff(L[k])[1]): N[k]*=-1
E=L+N*PAD
for it_ in range(3):
    for k in range(len(E)):
        dm=np.hypot(*(FT-E[k]).T).min()
        if dm<PAD: E[k]=E[k]+N[k]*(PAD-dm+0.02)
    E=np.array([E[max(0,i-2):i+3].mean(0) for i in range(len(E))])
for k in range(len(E)):
    for _ in range(20):
        j=np.argmin(np.hypot(*(FT-E[k]).T)); dm=np.hypot(*(FT[j]-E[k]))
        if dm>=PAD: break
        E[k]=E[k]+N[k]*(PAD-dm+0.02)
print('road wall-side edge to nearest front kicker foot, min %.2f m'%min(np.hypot(*(FT-q).T).min() for q in E))
sE=np.array([soff(q)[0] for q in E])
# past the wall's end: straight on along the last face segment to the station s_end of the project file
tw=P[-1]-P[-2]; tw/=np.linalg.norm(tw)
dd=np.arange(2.0,S_RAMP-sE[-1]+0.01,2.0)
E=np.vstack([E,E[-1]+np.outer(dd,tw)]); N=np.vstack([N,np.repeat(N[-1:],len(dd),0)]); sE=np.r_[sE,sE[-1]+dd]
# K-rail wall-side base edge as points
KP=[];
for x in K:
    a=np.array(x['a'][:2]); b=np.array(x['b'][:2])
    for t in np.linspace(0,1,13): KP.append(a+(b-a)*t)
KP=np.array(KP)
S_K=ks[-1]+3.0; S_END=sE[-1]
lane_end=None
secs=[]
def gground(q):
    z=gz(q)
    if z is None: z=gz2(q)
    return DATUM if z is None else z
z0=np.array([gground(q) for q in E])
zr=np.where(sE>S[-1],z0,z0-0.2)
# where the road lies on the lane: road top = lane surface (merge), fitted across the road width
v_,f_=hp.lane_mesh(PRJ); TL=v_[f_]; TL=TL[(np.ptp(TL[:,:,0],1)>1e-9)|(np.ptp(TL[:,:,1],1)>1e-9)]
LLO=TL[:,:,:2].min(1); LHI=TL[:,:,:2].max(1)
def lanez(q):
    k=np.where((LLO[:,0]<=q[0])&(LHI[:,0]>=q[0])&(LLO[:,1]<=q[1])&(LHI[:,1]>=q[1]))[0]; best=None
    for t in TL[k]:
        a,b,c=t; v0=b[:2]-a[:2]; v1=c[:2]-a[:2]; v2=np.asarray(q[:2])-a[:2]; den=v0[0]*v1[1]-v1[0]*v0[1]
        if abs(den)<1e-12: continue
        u=(v2[0]*v1[1]-v1[0]*v2[1])/den; w=(v0[0]*v2[1]-v2[0]*v0[1])/den
        if u>=-1e-9 and w>=-1e-9 and u+w<=1+1e-9:
            z=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2]); best=z if best is None or z>best else best
    return best
WS=np.linspace(0,W,9); onl=np.zeros(len(E),bool); zo_l=np.full(len(E),np.nan)
for k in range(len(E)):
    zz=[(w,lanez(E[k]+N[k]*w)) for w in WS]; zz=[(w,z) for w,z in zz if z is not None]
    if not zz: continue
    onl[k]=True
    if len(zz)>=2: c1,c0=np.polyfit([w for w,_ in zz],[z for _,z in zz],1)
    else: c1,c0=-XS,zz[0][1]+XS*zz[0][0]
    zr[k]=c0; zo_l[k]=c0+c1*W
print('stations on the lane: %d, s %.1f..%.1f'%(onl.sum(),sE[onl].min(),sE[onl].max()))
print('lane surface above the road top as built: %.2f..%.2f m'%((zr-np.where(sE>S[-1],z0,z0-0.2))[onl].min(),(zr-np.where(sE>S[-1],z0,z0-0.2))[onl].max()))
z_lane=zr.copy()
for i in range(1,len(zr)): zr[i]=max(zr[i],zr[i-1]-GMAX*np.hypot(*(E[i]-E[i-1])))
for i in range(len(zr)-2,-1,-1): zr[i]=max(zr[i],zr[i+1]-GMAX*np.hypot(*(E[i]-E[i+1])))
print('lane stations moved by the grade limit: max %.3f m'%(np.abs(zr-z_lane)[onl].max()))
zr[onl]=z_lane[onl]
print('grade limit %.0f %%, fill slope %.1f:1, stations %d, s %.1f..%.1f'%(100*GMAX,FILL,len(E),sE[0],sE[-1]))
for k in range(len(E)):
    w=W
    po=E[k]+N[k]*w
    # room for the outer slope before the K-rail clearance
    if sE[k]<=S_K:
        dk=np.hypot(*(KP-po).T).min()-0.305-CLR
    else: dk=6.0
    dk=min(dk,6.0)
    secs.append(dict(s=sE[k],o=E[k],n=N[k],w=w,zi=zr[k],zo=(zo_l[k] if onl[k] else zr[k]-XS*w),ro=max(dk,0.0)))
print('road top z %.2f..%.2f'%(zr.min(),zr.max()))
print('outer edge to K-rail clearance limit, min %.2f m at s %.0f'%(min(c['ro'] for c in secs), secs[int(np.argmin([c['ro'] for c in secs]))]['s']))
def P3(sec,w,z): q=sec['o']+sec['n']*w; return [q[0],q[1],z]
def prism(polys):
    out=[]
    for a,b in zip(polys[:-1],polys[1:]):
        V=[P3(a[0],w,z) for w,z in a[1]]+[P3(b[0],w,z) for w,z in b[1]]
        out.append(trimesh.convex.convex_hull(np.array(V)))
    return out
pav=[];cutp=[];filp=[]; ret=[]
for c in secs:
    fi=c['zi']-T_PAV; fo=c['zo']-T_PAV; w=c['w']; ro=c['ro']; h=8.0
    gi=gz(P3(c,0,0)) ; go=gz(P3(c,w,0))
    pav.append((c,[(0,c['zi']),(w,c['zo']),(w,fo),(0,fi)]))
    ri=min(EDGE,h); rc=min(ro,h)
    cutp.append((c,[(-ri,fi+h),(-ri,fi+ri*CUT),(0,fi),(w,fo),(w+rc,fo+rc/CUT),(w+rc,fo+h)]))
    zl=[z for z in (gz2(P3(c,w,0)),gz2(P3(c,w+min(ro,3.0),0)),gz(P3(c,w,0)),gz(P3(c,w+min(ro,3.0),0)),gz(P3(c,w+min(ro,6.0),0))) if z is not None]
    zb=min(zl)-0.05 if zl else DATUM-0.05
    zb=min(zb,fo-0.05)
    rf=min(ro,FILL*(fo-zb))
    filp.append((c,[(0,fi),(w,fo),(w+rf,fo-rf/FILL),(w+rf,zb),(-ri,zb),(-ri,fi-ri/FILL)]))
    # retained heights: ground at the clip planes
    gI=gground(P3(c,-ri,0)); gO=gground(P3(c,w+rf,0))
    ret.append((c['s'], (fi-ri/FILL-gI) if gI is not None else 0, (gI-(fi+ri*CUT)) if gI is not None else 0, (fo-rf/FILL-gO) if gO is not None else 0))
R=np.array(ret)
print('wall-side retained fill height max %.2f m at s %.0f; wall-side retained cut height max %.2f m at s %.0f'%(R[:,1].max(),R[np.argmax(R[:,1]),0],R[:,2].max(),R[np.argmax(R[:,2]),0]))
print('outer retained fill height max %.2f m at s %.0f; stations with outer retained fill > 0.1 m: %s'%(R[:,3].max(),R[np.argmax(R[:,3]),0],[int(x) for x in R[R[:,3]>0.1,0]]))
json.dump(dict(s=[c['s'] for c in secs],zr=zr.tolist(),w=[c['w'] for c in secs],ret=R.tolist()),open(PRJ['profile_out'],'w'))
O=T.vertices.min(0)
def Ml(t):
    tt=t.copy(); tt.vertices=tt.vertices-O; return m3.Manifold(m3.Mesh(vert_properties=tt.vertices.astype(np.float32), tri_verts=tt.faces.astype(np.uint32)))
def U(ms): return m3.Manifold.batch_boolean([Ml(x) for x in ms], m3.OpType.Add)
def back(mf):
    mm=mf.to_mesh(); v=np.array(mm.vert_properties)[:,:3].astype(np.float64)+O; return trimesh.Trimesh(v,np.array(mm.tri_verts),process=False)
MT=Ml(T); MP=U(prism(pav)); MC=U(prism(cutp)); MF=U(prism(filp))
# end the road at the lane's edge on the wall side: remove everything on the lane side of that edge
from matplotlib.path import Path as _P
E0=np.load(PRJ['lane_edge'])
t0=E0[1]-E0[0]; t0/=np.linalg.norm(t0); t1=E0[-1]-E0[-2]; t1/=np.linalg.norm(t1)
EE=np.vstack([E0[0]-t0*30,E0,E0[-1]+t1*30])
Tg2=np.gradient(EE,axis=0); Tg2/=np.linalg.norm(Tg2,axis=1)[:,None]; N2=np.c_[-Tg2[:,1],Tg2[:,0]]
mid=len(EE)//2; tri=TL
cen=EE[mid]+N2[mid]*0.5
ins=any(_P(t[:,:2]).contains_point(cen) for t in TL)
if not ins: N2=-N2
FAR=EE+N2*40.0
poly=np.vstack([EE,FAR[::-1]])-O[:2]
polys=[poly.tolist()]
for t in TL:
    q=t[:,:2]-O[:2]
    if (q[1,0]-q[0,0])*(q[2,1]-q[0,1])-(q[2,0]-q[0,0])*(q[1,1]-q[0,1])<0: q=q[::-1]
    c=q.mean(0); q=c+(q-c)*1.002
    polys.append(q.tolist())
if (lambda p:np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]))(np.array(poly))<0: polys[0]=poly[::-1].tolist()
cs=m3.CrossSection(polys,m3.FillRule.Positive)
MK=m3.Manifold.extrude(cs,80.0).translate([0,0,-10.0])
print('cutter area %.0f m2'%cs.area())
MP=MP-MK; MC=MC-MK; MF=MF-MK

cut=MT^MC; Tn=MT-MC; fill=(MF-MT)-MP
tn,cu,fl,pv=back(Tn),back(cut),back(fill),back(MP)
print('pavement %.0f m3, cut %.0f m3, fill %.0f m3, terrain %.0f -> %.0f m3'%(pv.volume,cu.volume,fl.volume,T.volume,tn.volume))
print('watertight', tn.is_watertight, cu.is_watertight, fl.is_watertight, pv.is_watertight, 'faces', len(tn.faces),len(cu.faces),len(fl.faces),len(pv.faces))
pickle.dump(dict(terrain=(tn.vertices,tn.faces),cut=(cu.vertices,cu.faces),fill=(fl.vertices,fl.faces),pave=(pv.vertices,pv.faces)),open(os.path.join(tempfile.gettempdir(),PRJ['meshes_out']),'wb'))
