# Select the kicker-storey parts that lie within a distance of a traffic lane, by the corners of each part's box.
# Usage: python -I .claude/skills/caltrans-wall-spec/scripts/kickers_near_lane.py CORNERS.json LANE.npz FEET OUT.json
#   CORNERS.json  exported from the model (SKILL.md, "IFC spatial structure of the forms", step 4): [globalId, name, building, [[x,y], ... 8 corners]]
#   LANE.npz      the lane surface: arrays "verts" (n x 3, world) and "faces" (m x 3), e.g. from ifcopenshell.geom
#   FEET          the distance in feet, e.g. 12
#   OUT.json      list of globalIds within that distance of the lane, or on it
import sys, json, numpy as np
from collections import Counter, defaultdict
from matplotlib.path import Path

def main(corners, lane, feet, out):
    K = json.load(open(corners)); Z = np.load(lane); T = Z['verts'][Z['faces']]
    T = T[(np.ptp(T[:, :, 0], 1) > 1e-9) | (np.ptp(T[:, :, 1], 1) > 1e-9)]
    ec = defaultdict(int); key = lambda p: (round(p[0], 3), round(p[1], 3))
    for t in T:
        for i in range(3): ec[tuple(sorted((key(t[i]), key(t[(i + 1) % 3]))))] += 1
    BP = []
    for a, b in (e for e, c in ec.items() if c == 1):     # boundary edges of the lane, every 0.25 m
        a = np.array(a); b = np.array(b); n = max(2, int(np.hypot(*(b - a)) / 0.25) + 1)
        BP += [a + (b - a) * w for w in np.linspace(0, 1, n)]
    BP = np.array(BP); paths = [Path(t[:, :2]) for t in T]; lim = float(feet) * 0.3048
    sel = []
    for g, n, b, pts in K:
        pts = np.array(pts); d = min(np.hypot(*(BP - q).T).min() for q in pts)
        if d < 1 and any(p.contains_point(q) for q in pts for p in paths): d = 0.0
        if d < lim: sel.append((g, n.split(',')[0], d))
    json.dump([x[0] for x in sel], open(out, 'w'))
    print('%d of %d parts within %s ft (%.3f m) of the lane' % (len(sel), len(K), feet, lim))
    for k, v in Counter(x[1] for x in sel).items(): print(v, k)
    if sel: print('nearest %.2f m' % min(x[2] for x in sel))

if __name__ == '__main__':
    main(*sys.argv[1:5])
