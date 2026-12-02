# Reduce one IfcPolygonalFaceSet of triangles to about TARGET triangles by vertex clustering.
# The face set and its IfcCartesianPointList3D keep their entity numbers; the first TARGET face
# entity numbers are reused and the rest deleted. Text statements only, no IFC library.
# Untouched statements are written byte for byte. Coordinates of the new points are written to 0.1 mm.
# Usage: python -I decimate_mesh.py IN.ifc OUT.ifc FACESET_ENTITY_NUMBER TARGET_TRIANGLES
import re, sys, numpy as np
src, dst, FS, target = sys.argv[1], sys.argv[2], int(sys.argv[3].lstrip('#')), int(sys.argv[4])
lines = open(src, 'r', encoding='latin-1', newline='').read().split('\n')
stmts = []; cur = []
for ln in lines:
    cur.append(ln)
    s = ''.join(l.rstrip('\r') for l in cur)
    if not s.startswith('#') or s.endswith(';'): stmts.append(cur); cur = []
if cur: stmts.append(cur)
idre = re.compile(r'^#(\d+)\s*=\s*([A-Z0-9_]+)\(')
body = lambda st: ''.join(l.rstrip('\r') for l in st)
info = {}
for i, st in enumerate(stmts):
    m = idre.match(st[0])
    if m: info[int(m.group(1))] = (i, m.group(2))
assert info[FS][1] == 'IFCPOLYGONALFACESET', f'#{FS} is {info[FS][1]}, not IFCPOLYGONALFACESET'
fsb = body(stmts[info[FS][0]])
refs = [int(r) for r in re.findall(r'#(\d+)', fsb.split('(', 1)[1])]
PL, order = refs[0], refs[1:]
assert info[PL][1] == 'IFCCARTESIANPOINTLIST3D'
# the faces and point list must belong to this face set alone
users = {x: 0 for x in [PL] + order}
for eid, (i, c) in info.items():
    if eid == FS: continue
    for r in re.findall(r'#(\d+)', body(stmts[i]).split('(', 1)[1]):
        if int(r) in users: users[int(r)] += 1
shared = [x for x, n in users.items() if n]
assert not shared, f'entities also used elsewhere: {shared[:5]}'
pts = np.array([[float(v) for v in p.split(',')] for p in re.findall(r'\(([^()]+)\)', body(stmts[info[PL][0]]).split('(', 1)[1])])
tl = [[int(v) for v in re.findall(r'\d+', body(stmts[info[f][0]]).split('(', 1)[1])] for f in order]
assert all(len(t) == 3 for t in tl), 'face set has faces that are not triangles'
tri = np.array(tl) - 1
lo = pts.min(0)
def cluster(h):
    key = np.floor((pts - lo) / h).astype(np.int64)
    uk, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    newp = np.zeros((len(uk), 3)); np.add.at(newp, inv, pts); newp /= np.bincount(inv)[:, None]
    t = inv[tri]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    _, first = np.unique(np.sort(t, 1), axis=0, return_index=True); t = t[np.sort(first)]
    used = np.unique(t); remap = -np.ones(len(newp), int); remap[used] = np.arange(len(used))
    return newp[used], remap[t]
a, b = 0.001, 2.0          # cell size in model units; binary search for the target count
for _ in range(40):
    h = (a * b) ** 0.5; P, T = cluster(h)
    if len(T) > target: a = h
    else: b = h
P, T = cluster(b)
print(f'in: {len(pts):,} points, {len(tri):,} triangles; cell {b:.4f} -> {len(P):,} points, {len(T):,} triangles')
print('bounding box before', pts.min(0).round(3), pts.max(0).round(3))
print('bounding box after ', P.min(0).round(3), P.max(0).round(3))
fmt = lambda v: f'{v:.4f}'.rstrip('0')
plist = '#%d= IFCCARTESIANPOINTLIST3D((%s),$);' % (PL, ','.join('(%s,%s,%s)' % tuple(fmt(c) for c in p) for p in P))
fids = sorted(order)[:len(T)]
newfs = re.sub(r'\(#[\d,#]+\)', '(' + ','.join('#%d' % f for f in fids) + ')', fsb, count=1)
facel = {f: '#%d= IFCINDEXEDPOLYGONALFACE((%d,%d,%d));' % (f, *(T[i] + 1)) for i, f in enumerate(fids)}
drop = set(order)
out = []
for st in stmts:
    m = idre.match(st[0]); eid = int(m.group(1)) if m else None
    eol = '\r' if st[-1].endswith('\r') else ''
    if eid == PL: out.append(plist + eol)
    elif eid == FS: out.append(newfs + eol)
    elif eid in facel: out.append(facel[eid] + eol)
    elif eid in drop: continue
    else: out.extend(st)
open(dst, 'w', encoding='latin-1', newline='').write('\n'.join(out))
print(f'face lines kept {len(fids):,}, deleted {len(order) - len(fids):,}')
