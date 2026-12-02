"""Stem height by footing step, from the stem mesh: the exposed face has a bottom and a top
vertex at the same plan position at every mesh station. The footing levels are in the project file
("site": "footing_levels")."""
import os, sys, pickle, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PRJ = project.need()
LEVELS = tuple(PRJ["site"]["footing_levels"])
d = pickle.load(open(sys.argv[1], "rb"))
prods = {p["id"]: p for p in d["products"]}
v, f = prods[PRJ["elements"]["stem"]]["meshes"][0]
key = collections.defaultdict(list)
for p in v:
    key[(round(p[0], 2), round(p[1], 2))].append(p[2])
rows = []
for (x, y), zs in key.items():
    if len(zs) >= 2 and max(zs) - min(zs) > 3.0:
        rows.append((x, y, min(zs), max(zs)))
rows = np.array(rows)
# order along the wall from the end with the largest x
o = rows[np.argmax(rows[:, 0])]
dist = np.hypot(rows[:, 0] - o[0], rows[:, 1] - o[1])
rows = rows[np.argsort(dist)]
path = np.r_[0, np.cumsum(np.hypot(np.diff(rows[:, 0]), np.diff(rows[:, 1])))]
print("stations on the exposed face:", len(rows), "| length along the face %.1f m" % path[-1])
out = []
for base in LEVELS:
    m = np.abs(rows[:, 2] - base) < 1e-3
    h = rows[m, 3] - rows[m, 2]
    print("base %.1f: path %.1f..%.1f m (%.1f m), stem height %.2f..%.2f m, top of wall %.2f..%.2f" % (
        base, path[m].min(), path[m].max(), path[m].max() - path[m].min(), h.min(), h.max(), rows[m, 3].min(), rows[m, 3].max()))
    out.append(dict(base=base, s0=float(path[m].min()), s1=float(path[m].max()), hmin=float(h.min()), hmax=float(h.max())))
print("other base levels:", sorted(set(np.round(rows[:, 2], 3)) - set(LEVELS)))
pickle.dump(dict(zones=out, length=float(path[-1])), open(sys.argv[2], "wb"))
