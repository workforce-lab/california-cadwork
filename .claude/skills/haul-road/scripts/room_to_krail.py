"""Room from the haul road's wall-side edge to the K-rail clearance line, at stations along the wall.

    python -I .claude/skills/haul-road/scripts/room_to_krail.py FOLDER/project.json

Run it from the root of the repository, before laying the road.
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

K2=json.load(open(PRJ['krail_lane']))['gore']
KC=[]
for x in K2:
    a=np.array(x['a'][:2]); b=np.array(x['b'][:2])
    for t in np.linspace(0,1,13): KC.append(a+(b-a)*t)
KC=np.array(KC)
room=np.array([np.hypot(*(KC-q).T).min()-0.305-CLR for q in E])
ys=np.array([soff(q)[1] for q in E])
for k in range(0,len(E),5): print('s %6.1f  wall-side edge y %6.2f  room to K-rail clearance %6.2f'%(sE[k],ys[k],room[k]))
print('stations with room < 4.3:', sE[room<4.3].min() if (room<4.3).any() else None, sE[room<4.3].max() if (room<4.3).any() else None, 'min room %.2f at s %.1f'%(room.min(),sE[np.argmin(room)]))
