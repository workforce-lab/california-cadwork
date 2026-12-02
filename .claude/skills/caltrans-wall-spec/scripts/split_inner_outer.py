# Assign each wall-form element to the inner form (back face) or the outer form (front face).
# Usage: python -I .claude/skills/caltrans-wall-spec/scripts/split_inner_outer.py INDEX.json FACE.npy SITE OUT.json
#   INDEX.json  exported from the model (SKILL.md, "IFC spatial structure of the forms", step 1): [globalId, name, storey, site, [x,y,z] world centre, building]
#   FACE.npy    the wall's front (exposed) face line, rows [x, y, z, top, s]
#   SITE        the name of the site whose form building is split
#   OUT.json    {globalId: [side, storey]}, side "inner" or "outer"
# Rule: an element whose centre lies behind the stem mid-line is in the inner form; in front of it, the outer form.
# The stem mid-line is the mean offset of the form ties, in 2 m bins along the wall. Ties and top spreaders go with
# the outer form, the form set second, which closes the wall.
import sys, json, numpy as np
from collections import Counter

WITH_OUTER = ('Wall form tie', 'Wall form top spreader')

def offsets(C, F):
    P = F[:, :2]; S = F[:, 4]; A = P[:-1]; B = P[1:]; d = B - A; L = np.hypot(*d.T); u = d / L[:, None]
    best = np.full(len(C), 1e9); y = np.zeros(len(C)); s = np.zeros(len(C))
    for k in range(len(A)):
        t = np.clip((C - A[k]) @ u[k], 0, L[k]); f = A[k] + np.outer(t, u[k]); dd = np.hypot(*(C - f).T)
        cr = u[k, 0] * (C - A[k])[:, 1] - u[k, 1] * (C - A[k])[:, 0]; m = dd < best
        best[m] = dd[m]; y[m] = np.sign(cr[m]) * dd[m]; s[m] = S[k] + t[m]
    return s, y   # s along the face from its first point; y > 0 behind the front face

def main(index, face, site, out):
    D = [o for o in json.load(open(index)) if o[3] == site]
    s, y = offsets(np.array([o[4][:2] for o in D]), np.load(face))
    tie = np.array([o[1].startswith('Wall form tie') for o in D])
    if not tie.any(): raise SystemExit('no form ties found to give the stem mid-line')
    ts, ty = s[tie], y[tie]; bins = np.arange(ts.min(), ts.max() + 2, 2.0); idx = np.digitize(ts, bins)
    bs = [ts[idx == i].mean() for i in np.unique(idx)]; by = [ty[idx == i].mean() for i in np.unique(idx)]
    mid = np.interp(s, bs, by)
    A = {}
    for i, o in enumerate(D):
        side = 'outer' if o[1].startswith(WITH_OUTER) else ('inner' if y[i] > mid[i] else 'outer')
        A[o[0]] = [side, o[2]]
    json.dump(A, open(out, 'w'))
    for k, v in sorted(Counter(tuple(v) for v in A.values()).items()): print(v, *k)
    print('stem mid-line %.2f to %.2f m behind the front face; %d elements' % (min(by), max(by), len(A)))

if __name__ == '__main__':
    main(*sys.argv[1:5])
