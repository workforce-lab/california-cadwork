"""Checks on the generated form components: clashes between members, intrusion into the concrete,
and the reference integrity of the IFC text."""
import sys, re, pickle, itertools
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = pickle.load(open(sys.argv[1], "rb"))
el, site, meta = d["el"], d["site"], d["meta"]
O, T, N = site["O"], site["T"], site["N"]
K = np.array([0, 0, 1.0])
n = len(el)
C = np.array([e["a"] + e["ax"] * e["L"] / 2 for e in el])
AX = np.array([[e["xd"], e["yd"], e["ax"]] for e in el])            # n x 3 x 3
H = np.array([[e["xdim"] / 2, e["ydim"] / 2, e["L"] / 2] for e in el])
# AABB prefilter
ext = np.abs(AX).transpose(0, 2, 1) @ H[:, :, None]
ext = ext[:, :, 0]
lo, hi = C - ext, C + ext
TOL = 0.001
cand = []
for i in range(n):
    m = np.all((lo[i] < hi[i + 1:] - TOL) & (hi[i] > lo[i + 1:] + TOL), axis=1)
    cand += [(i, i + 1 + j) for j in np.where(m)[0]]
print("elements", n, "AABB candidate pairs", len(cand))
def sat(i, j):
    """penetration depth of two oriented boxes (<=0 means separated)."""
    A, B = AX[i], AX[j]
    axes = list(A) + list(B) + [np.cross(a, b) for a in A for b in B]
    t = C[j] - C[i]
    pen = 1e9
    for ax in axes:
        l = np.linalg.norm(ax)
        if l < 1e-9:
            continue
        ax = ax / l
        ra = np.abs(A @ ax) @ H[i]; rb = np.abs(B @ ax) @ H[j]
        p = ra + rb - abs(t @ ax)
        if p <= 0:
            return p
        pen = min(pen, p)
    return pen
skip = lambda a, b: ("tie" in a and "sheathing" in b) or ("tie" in b and "sheathing" in a) or \
                    ("hold-down" in a and "sheathing" in b) or ("hold-down" in b and "sheathing" in a)
from collections import Counter
bad = Counter(); worst = {}
for i, j in cand:
    a, b = el[i]["name"], el[j]["name"]
    if skip(a, b):
        continue
    p = sat(i, j)
    if p > TOL:
        key = tuple(sorted((a, b)))
        bad[key] += 1
        if p > worst.get(key, (0,))[0]:
            worst[key] = (p, i, j)
print("clashing pairs (penetration > 1 mm):", sum(bad.values()))
for key, c in bad.most_common(40):
    p, i, j = worst[key]
    li = (C[i] - O) @ T, (C[i] - O) @ N, C[i][2] - O[2]
    print(f"  {c:4d} x  {key[0]}  <->  {key[1]}   worst {p*1000:.1f} mm near s={li[0]:.2f} y={li[1]:.2f} z={li[2]:.2f}")

# intrusion into concrete (stem, footing) and ground penetration summary
Lu = meta["Lu"]
def tow(s): return np.interp(s, site["st_s"], site["st_tow"])
def in_stem(s, y, z):
    tw = tow(s)
    if not (0 < s < Lu) or z <= 0 or z >= tw or y <= 0:
        return False
    if z >= tw - site["CORB_DROP"]:
        return y < site["CORB_Y"]
    zn = tw - site["NECK_DROP"]
    if z >= zn:
        return y < site["NECK_Y"] + (z - zn) * (site["CORB_Y"] - site["NECK_Y"]) / (site["NECK_DROP"] - site["CORB_DROP"])
    return y < site["B0"] - (site["B0"] - site["NECK_Y"]) * z / zn
def in_foot(s, y, z):
    if not (0 < s < Lu):
        return False
    return (site["TOE"] < y < site["HEEL"] and site["FT_BOT"] < z < 0) or (site["KEY_Y0"] < y < site["KEY_Y1"] and site["KEY_BOT"] < z <= site["FT_BOT"])
g = np.linspace(-1, 1, 7)
intr = Counter()
for i, e in enumerate(el):
    if "tie" in e["name"] or "hold-down" in e["name"]:
        continue
    sh = np.maximum(H[i] - 0.0015, 0)
    is_poly = e["shape"] == "poly"
    for a, b, c in itertools.product(np.linspace(-1, 1, 61) if is_poly else g, np.linspace(-1, 1, 25) if is_poly else g,
                                     g if is_poly else np.linspace(-1, 1, 41)):
        if is_poly:      # sample inside the polygon only
            qx, qy = a * sh[0], b * sh[1]
            poly = e["poly"]; inside = False
            for k in range(len(poly)):
                x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % len(poly)]
                if (y1 > qy) != (y2 > qy) and qx < x1 + (qy - y1) * (x2 - x1) / (y2 - y1):
                    inside = not inside
            if not inside:
                continue
        p = C[i] + AX[i].T @ (sh * np.array([a, b, c]))
        s, y, z = (p - O) @ T, (p - O) @ N, p[2] - O[2]
        if in_stem(s, y, z):
            intr[(e["name"], "stem")] += 1; break
        if in_foot(s, y, z):
            intr[(e["name"], "footing")] += 1; break
print("elements intruding into concrete:", dict(intr))

# IFC reference integrity
if len(sys.argv) > 2:
    txt = open(sys.argv[2], encoding="ascii").read()
    ids = set(int(x) for x in re.findall(r"^#(\d+)=", txt, re.M))
    refs = set(int(x) for x in re.findall(r"[(,]#(\d+)", txt))
    print("IFC entities", len(ids), "dangling refs", sorted(refs - ids)[:10], "non-ascii", sum(ord(c) > 127 for c in txt))
    guids = re.findall(r"^#\d+=IFC[A-Z0-9]+\('([0-9A-Za-z_$]{22})'", txt, re.M)
    print("GlobalIds", len(guids), "unique", len(set(guids)), "first chars ok", all(g[0] in "0123" for g in guids))
    cnt = Counter(re.findall(r"^#\d+=(IFC[A-Z0-9]+)\(", txt, re.M))
    print({k: v for k, v in cnt.most_common(30)})
    bad_lines = [l for l in txt.splitlines()[7:-2] if not re.match(r"^#\d+=IFC[A-Z0-9]+\(.*\);$", l)]
    print("malformed lines", len(bad_lines), bad_lines[:3])
    print("size", len(txt))

fail = bool(sum(bad.values())) or bool(intr)
if len(sys.argv) > 2:
    fail = fail or bool(refs - ids) or len(guids) != len(set(guids)) or bool(bad_lines)
sys.exit(1 if fail else 0)
