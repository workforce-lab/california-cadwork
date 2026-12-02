"""Replace the tree and the hawk with a pole named Tree and a ball named Hawk above it.
Usage: python -I pole_ball.py IN.ifc OUT.ifc TREE HAWK
TREE and HAWK are the entity numbers of the two elements. Text edit only, no IFC library.
The tree's face set becomes a pole of radius 0.15 m from the tree's base up to the ball.
The hawk becomes a ball of radius 0.6 m at its centre: the centre of its own face set, or,
when the hawk is an aggregate of parts, the origin of its placement; the parts keep their
GlobalIds and lose their shapes. Geometry left unused by the edit is removed."""
import re, sys, math
IN, OUT, TREE, HAWK = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
raw = open(IN, encoding="utf-8", errors="surrogateescape").read().splitlines(keepends=True)
L, idx = {}, {}
for i, ln in enumerate(raw):
    m = re.match(r"#(\d+)=\s*(\w+)\((.*)\);\s*$", ln)
    if m:
        L[int(m.group(1))] = [m.group(2), m.group(3)]; idx[int(m.group(1))] = i
refs = lambda a: [int(x) for x in re.findall(r"#(\d+)", a)]
nums = lambda s: [float(x) for x in re.findall(r"-?\d+(?:\.\d*)?(?:E-?\d+)?", s)]
def norm(v): n = math.sqrt(sum(t*t for t in v)); return [t/n for t in v]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def mat(i):
    r = refs(L[i][1]); loc = nums(L[r[0]][1])
    z = norm(nums(L[r[1]][1])) if len(r) > 1 else [0, 0, 1]
    x = norm(nums(L[r[2]][1])) if len(r) > 2 else [1, 0, 0]
    y = cross(z, x); x = cross(y, z)
    return [[x[0], y[0], z[0], loc[0]], [x[1], y[1], z[1], loc[1]], [x[2], y[2], z[2], loc[2]]]
def mul(A, B): return [[sum(A[r][k]*B[k][c] for k in range(3)) + (A[r][3] if c == 3 else 0) for c in range(4)] for r in range(3)]
def world(pl):
    a = L[pl][1]; r = refs(a)
    return mat(r[0]) if a.startswith("$") else mul(world(r[0]), mat(r[1]))
def fwd(M, p): return [M[r][0]*p[0] + M[r][1]*p[1] + M[r][2]*p[2] + M[r][3] for r in range(3)]
def inv(M, p):
    d = [p[r] - M[r][3] for r in range(3)]
    return [M[0][c]*d[0] + M[1][c]*d[1] + M[2][c]*d[2] for c in range(3)]
def args(el): return L[el][1].split(",")
def placement(el): return int(args(el)[5].strip("#"))
def shape(el):
    s = args(el)[6].strip()
    return None if s == "$" else int(s.strip("#"))
def faceset(el):
    """The element's one face set and its point list, or None."""
    s = shape(el)
    if s is None: return None
    reps = refs(L[s][1])
    if len(reps) != 1: return None
    items = refs(L[reps[0]][1])[1:]
    if len(items) != 1 or L[items[0]][0] != "IFCPOLYGONALFACESET": return None
    fs = items[0]; pl = refs(L[fs][1])[0]
    P = [tuple(map(float, t)) for t in re.findall(r"\((-?[\d.E-]+),(-?[\d.E-]+),(-?[\d.E-]+)\)", L[pl][1])]
    return reps[0], fs, pl, P
removed = set()
def setline(k, cls, a): L[k] = [cls, a]; raw[idx[k]] = "#%d= %s(%s);\n" % (k, cls, a)
def setarg(el, i, v):
    a = args(el); a[i] = v; setline(el, L[el][0], ",".join(a))
nxt = max(L) + 1
new = []
def add(cls, a):
    global nxt
    k = nxt; nxt += 1; L[k] = [cls, a]; new.append("#%d= %s(%s);\n" % (k, cls, a)); return k
f4 = lambda v: "%.4f" % v
ptlist = lambda P: "(" + ",".join("(" + ",".join(f4(t) for t in p) + ")" for p in P) + "),$"
tris = lambda T: "(" + ",".join("(" + ",".join(str(t) for t in tri) + ")" for tri in T) + ")"
# The tree
tree = faceset(TREE); assert tree, "the tree has no single face set"
trep, tfs, tpl, TP = tree
Mt = world(placement(TREE))
tbase = min(p[2] for p in TP)
# The hawk
Mh = world(placement(HAWK))
R = 0.6
hawk = faceset(HAWK)
if hawk:
    hrep, hfs, hpl, HP = hawk
    c = [(min(p[i] for p in HP) + max(p[i] for p in HP)) / 2 for i in range(3)]
else:
    c = [0.0, 0.0, 0.0]
cw = fwd(Mh, c)
# The ball
rings, segs = 8, 16
ball = [(c[0], c[1], c[2] + R)]
for i in range(1, rings):
    th = math.pi * i / rings
    for j in range(segs):
        ph = 2 * math.pi * j / segs
        ball.append((c[0] + R*math.sin(th)*math.cos(ph), c[1] + R*math.sin(th)*math.sin(ph), c[2] + R*math.cos(th)))
ball.append((c[0], c[1], c[2] - R))
ring = lambda i, j: 2 + (i - 1) * segs + (j % segs)
BT = [(1, ring(1, j), ring(1, j + 1)) for j in range(segs)]
for i in range(1, rings - 1):
    for j in range(segs):
        BT += [(ring(i, j), ring(i + 1, j), ring(i + 1, j + 1)), (ring(i, j), ring(i + 1, j + 1), ring(i, j + 1))]
BT += [(len(ball), ring(rings - 1, j + 1), ring(rings - 1, j)) for j in range(segs)]
# The pole, in the tree's coordinates, under the ball
base = inv(Mt, [cw[0], cw[1], fwd(Mt, [0, 0, tbase])[2]])
top = inv(Mt, [cw[0], cw[1], cw[2] - R])
n = 16
pole = [(base[0] + 0.15*math.cos(2*math.pi*k/n), base[1] + 0.15*math.sin(2*math.pi*k/n), base[2]) for k in range(n)]
pole += [(top[0] + 0.15*math.cos(2*math.pi*k/n), top[1] + 0.15*math.sin(2*math.pi*k/n), top[2]) for k in range(n)]
pole += [tuple(base), tuple(top)]
PT = []
for k in range(n):
    a, b = k + 1, (k + 1) % n + 1
    PT += [(a, b, n + b), (a, n + b, n + a), (2*n + 1, b, a), (2*n + 2, n + a, n + b)]
removed |= set(refs(L[tfs][1])[1:])
setline(tpl, "IFCCARTESIANPOINTLIST3D", ptlist(pole))
setline(tfs, "IFCTRIANGULATEDFACESET", "#%d,$,.T.,%s,$" % (tpl, tris(PT)))
if hawk:
    removed |= set(refs(L[hfs][1])[1:])
    setline(hpl, "IFCCARTESIANPOINTLIST3D", ptlist(ball))
    setline(hfs, "IFCTRIANGULATEDFACESET", "#%d,$,.T.,%s,$" % (hpl, tris(BT)))
else:
    ctx = refs(L[trep][1])[0]
    bpl = add("IFCCARTESIANPOINTLIST3D", ptlist(ball))
    bfs = add("IFCTRIANGULATEDFACESET", "#%d,$,.T.,%s,$" % (bpl, tris(BT)))
    brep = add("IFCSHAPEREPRESENTATION", "#%d,'Body','Tessellation',(#%d)" % (ctx, bfs))
    bshape = add("IFCPRODUCTDEFINITIONSHAPE", "$,$,(#%d)" % brep)
    setarg(HAWK, 6, "#%d" % bshape)
    parts = []
    for k, (cls, a) in L.items():
        if cls == "IFCRELAGGREGATES" and refs(a)[1] == HAWK:
            parts += refs(a)[2:]
    for p in parts:
        s = shape(p)
        if s is not None:
            removed.add(s); setarg(p, 6, "$")
setarg(TREE, 2, "'Tree'"); setarg(HAWK, 2, "'Hawk'")
# Remove geometry the edit left unused: start from what the edit cut off, and remove an entity
# when nothing that stays refers to it. A styled item goes with the item it styles.
dead = set()
refby = {}
for k, (cls, a) in L.items():
    for r in refs(a): refby.setdefault(r, set()).add(k)
todo = list(removed)
while todo:
    k = todo.pop()
    if k in dead or k not in L: continue
    if refby.get(k, set()) - dead:
        users = refby[k] - dead
        if all(L[u][0] == "IFCSTYLEDITEM" for u in users):
            for u in users: dead.add(u); todo += refs(L[u][1])
        else:
            continue
    dead.add(k); todo += refs(L[k][1])
for k in dead:
    if k in idx: raw[idx[k]] = None
end = max(i for i, l in enumerate(raw) if l is not None and l.startswith("ENDSEC"))
raw[end:end] = new
open(OUT, "w", encoding="utf-8", errors="surrogateescape", newline="").write("".join(l for l in raw if l is not None))
print("ball centre (world) %.3f %.3f %.3f, radius %.2f m" % (cw[0], cw[1], cw[2], R))
print("pole from z %.3f to %.3f (world), radius 0.15 m" % (fwd(Mt, base)[2], fwd(Mt, top)[2]))
print("lines removed:", len(dead), "lines added:", len(new))
