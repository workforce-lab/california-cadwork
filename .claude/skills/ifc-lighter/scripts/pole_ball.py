"""Replace the tree's and the hawk's meshes with a pole named Tree and a ball named Hawk.
Usage: python -I pole_ball.py IN.ifc OUT.ifc TREE_ELEMENT HAWK_ELEMENT
Text edit only: the two face sets become IfcTriangulatedFaceSet on their own point lists,
the old faces are removed, and every other line is kept as it is."""
import re, sys, math
IN, OUT, TREE, HAWK = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
raw = open(IN, encoding="utf-8", errors="surrogateescape").read().splitlines(keepends=True)
L = {}
idx = {}
for i, ln in enumerate(raw):
    m = re.match(r"#(\d+)=\s*(\w+)\((.*)\);\s*$", ln)
    if m:
        L[int(m.group(1))] = (m.group(2), m.group(3)); idx[int(m.group(1))] = i
refs = lambda a: [int(x) for x in re.findall(r"#(\d+)", a)]
nums = lambda s: [float(x) for x in re.findall(r"-?\d+(?:\.\d*)?(?:E-?\d+)?", s)]
def norm(v): n = math.sqrt(sum(t*t for t in v)); return [t/n for t in v]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def mat(i):
    r = refs(L[i][1]); loc = nums(L[r[0]][1])
    z = norm(nums(L[r[1]][1])) if len(r) > 1 else [0,0,1]
    x = norm(nums(L[r[2]][1])) if len(r) > 2 else [1,0,0]
    y = cross(z, x); x = cross(y, z)
    return [[x[0],y[0],z[0],loc[0]],[x[1],y[1],z[1],loc[1]],[x[2],y[2],z[2],loc[2]]]
def mul(A,B): return [[sum(A[r][k]*B[k][c] for k in range(3)) + (A[r][3] if c == 3 else 0) for c in range(4)] for r in range(3)]
def world(pl):
    a = L[pl][1]; r = refs(a)
    if a.startswith("$"): return mat(r[0])
    return mul(world(r[0]), mat(r[1]))
def fwd(M,p): return [M[r][0]*p[0]+M[r][1]*p[1]+M[r][2]*p[2]+M[r][3] for r in range(3)]
def inv(M,p):
    d = [p[r]-M[r][3] for r in range(3)]
    return [M[0][c]*d[0]+M[1][c]*d[1]+M[2][c]*d[2] for c in range(3)]
def element(el):
    r = refs(L[el][1]); M = world(r[1])
    rep = refs(L[r[2]][1])[0]; fs = refs(L[rep][1])[-1]
    assert L[fs][0] == "IFCPOLYGONALFACESET", L[fs][0]
    pl = refs(L[fs][1])[0]
    P = [tuple(map(float, t)) for t in re.findall(r"\((-?[\d.E-]+),(-?[\d.E-]+),(-?[\d.E-]+)\)", L[pl][1])]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    faces = [f for f in refs(L[fs][1])[1:] if L[f][0] == "IFCINDEXEDPOLYGONALFACE"]
    return M, fs, pl, lo, hi, faces
Mt, fst, plt, lot, hit, ft = element(TREE)
Mh, fsh, plh, loh, hih, fh = element(HAWK)
# Ball: at the hawk's centre, radius half the hawk's largest extent, capped at 0.6 m.
c = [(lo + hi) / 2 for lo, hi in zip(loh, hih)]
R = min(0.6, max(h - l for l, h in zip(loh, hih)) / 2)
cw = fwd(Mh, c)
# Pole: radius 0.15 m, under the ball, from the tree's base up to the bottom of the ball.
base = inv(Mt, [cw[0], cw[1], fwd(Mt, [0, 0, lot[2]])[2]])
top = inv(Mt, [cw[0], cw[1], cw[2] - R])
def f4(v): return "%.4f" % v
def ptlist(P): return "(" + ",".join("(" + ",".join(f4(t) for t in p) + ")" for p in P) + ")"
def tris(T): return "(" + ",".join("(" + ",".join(str(t) for t in tri) + ")" for tri in T) + ")"
n = 16
pole = [(base[0] + 0.15*math.cos(2*math.pi*k/n), base[1] + 0.15*math.sin(2*math.pi*k/n), base[2]) for k in range(n)]
pole += [(top[0] + 0.15*math.cos(2*math.pi*k/n), top[1] + 0.15*math.sin(2*math.pi*k/n), top[2]) for k in range(n)]
pole += [tuple(base), tuple(top)]
PT = []
for k in range(n):
    a, b = k + 1, (k + 1) % n + 1
    PT += [(a, b, n + b), (a, n + b, n + a), (2*n + 1, b, a), (2*n + 2, n + a, n + b)]
rings, segs = 8, 16
ball = [(c[0], c[1], c[2] + R)]
for i in range(1, rings):
    th = math.pi * i / rings
    for j in range(segs):
        ph = 2 * math.pi * j / segs
        ball.append((c[0] + R*math.sin(th)*math.cos(ph), c[1] + R*math.sin(th)*math.sin(ph), c[2] + R*math.cos(th)))
ball.append((c[0], c[1], c[2] - R))
BT = []; ring = lambda i, j: 2 + (i - 1) * segs + (j % segs)
for j in range(segs): BT.append((1, ring(1, j), ring(1, j + 1)))
for i in range(1, rings - 1):
    for j in range(segs):
        BT += [(ring(i, j), ring(i + 1, j), ring(i + 1, j + 1)), (ring(i, j), ring(i + 1, j + 1), ring(i, j + 1))]
last = len(ball)
for j in range(segs): BT.append((last, ring(rings - 1, j + 1), ring(rings - 1, j)))
def setline(k, cls, args): raw[idx[k]] = "#%d= %s(%s);\n" % (k, cls, args)
setline(plt, "IFCCARTESIANPOINTLIST3D", ptlist(pole) + ",$")
setline(fst, "IFCTRIANGULATEDFACESET", "#%d,$,.T.,%s,$" % (plt, tris(PT)))
setline(plh, "IFCCARTESIANPOINTLIST3D", ptlist(ball) + ",$")
setline(fsh, "IFCTRIANGULATEDFACESET", "#%d,$,.T.,%s,$" % (plh, tris(BT)))
for k in ft + fh: raw[idx[k]] = None
# Names: the pole is "Tree", the ball is "Hawk".
for el, name in ((TREE, "Tree"), (HAWK, "Hawk")):
    a = L[el][1]; parts = a.split(",", 3)
    parts[2] = "'%s'" % name
    setline(el, L[el][0], ",".join(parts))
open(OUT, "w", encoding="utf-8", errors="surrogateescape", newline="").write("".join(l for l in raw if l is not None))
print("ball centre (world) %.3f %.3f %.3f, radius %.2f m" % (cw[0], cw[1], cw[2], R))
print("pole from z %.3f to %.3f (world), radius 0.15 m" % (fwd(Mt, base)[2], fwd(Mt, top)[2]))
print("removed faces:", len(ft) + len(fh))
