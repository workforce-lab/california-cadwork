"""Read the IFC as text: world position of every IfcReferent, grouped by its alignment.
Usage: python align.py model.ifc out.json"""
import re, sys, json, math
src, out = sys.argv[1], sys.argv[2]
ent = {}
pat = re.compile(r"^#(\d+)=\s*([A-Z0-9]+)\((.*)\);\s*$")
buf = ""
for line in open(src, encoding="utf-8", errors="replace"):
    buf += line.strip()
    if not buf.endswith(";"):
        continue
    m = pat.match(buf)
    buf = ""
    if m:
        ent[int(m.group(1))] = (m.group(2), m.group(3))

def args(s):
    out, depth, cur, q = [], 0, "", False
    for ch in s:
        if ch == "'" :
            q = not q
        if not q and ch == "(":
            depth += 1
        if not q and ch == ")":
            depth -= 1
        if not q and ch == "," and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return out

def ref(a):
    a = a.strip()
    return int(a[1:]) if a.startswith("#") else None

def pt(i):
    t, a = ent[i]
    return [float(x) for x in args(a)[0].strip("()").split(",")]

def dirn(i):
    t, a = ent[i]
    return [float(x) for x in args(a)[0].strip("()").split(",")]

def norm(v):
    l = math.sqrt(sum(x * x for x in v)); return [x / l for x in v]

def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]

def axis(i):
    t, a = ent[i]
    aa = args(a)
    o = pt(ref(aa[0]))
    if len(o) == 2: o.append(0.0)
    z = norm(dirn(ref(aa[1]))) if t == "IFCAXIS2PLACEMENT3D" and ref(aa[1]) else [0, 0, 1]
    xa = ref(aa[2]) if t == "IFCAXIS2PLACEMENT3D" else ref(aa[1])
    x = norm(dirn(xa)) if xa else [1, 0, 0]
    if len(x) == 2: x.append(0.0)
    y = cross(z, x); x = cross(y, z)
    return [[x[0], y[0], z[0], o[0]], [x[1], y[1], z[1], o[1]], [x[2], y[2], z[2], o[2]], [0, 0, 0, 1]]

def mul(A, B):
    return [[sum(A[r][k] * B[k][c] for k in range(4)) for c in range(4)] for r in range(4)]

def place(i):
    t, a = ent[i]
    if t != "IFCLOCALPLACEMENT":
        raise ValueError(t)
    aa = args(a)
    M = axis(ref(aa[1]))
    rel = ref(aa[0])
    return mul(place(rel), M) if rel else M

# nesting: alignment -> referents (IfcRelNests or IfcRelPositions)
parent = {}
for i, (t, a) in ent.items():
    if t in ("IFCRELNESTS", "IFCRELAGGREGATES", "IFCRELPOSITIONS"):
        aa = args(a)
        host = ref(aa[4]); kids = [ref(x) for x in aa[5].strip("()").split(",") if x.strip().startswith("#")]
        for k in kids:
            parent.setdefault(k, []).append((t, host))

al = {i: args(a)[2].strip("'") for i, (t, a) in ent.items() if t == "IFCALIGNMENT"}
def top(i, seen=0):
    for t, h in parent.get(i, []):
        if h in al: return h
        r = top(h, seen + 1) if seen < 6 else None
        if r: return r
    return None

rows = []
for i, (t, a) in ent.items():
    if t == "IFCREFERENT":
        aa = args(a)
        name = aa[2].strip("'")
        M = place(ref(aa[5]))
        h = top(i)
        rows.append(dict(id=i, name=name, desc=aa[4].strip("'"), alignment=al.get(h, None), x=M[0][3], y=M[1][3], z=M[2][3]))
json.dump(rows, open(out, "w"), indent=0)
from collections import Counter
print(Counter(r["alignment"] for r in rows))
for r in sorted(rows, key=lambda r: (str(r["alignment"]), r["name"])):
    if r["alignment"] == "New SR 99" or r["alignment"] is None:
        print(r["alignment"], r["name"], round(r["x"], 2), round(r["y"], 2), round(r["z"], 2), r["desc"])
