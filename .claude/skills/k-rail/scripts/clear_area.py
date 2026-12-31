# Clear area behind each K-rail section: how far the back toe stands from a drop or a slope, against the Caltrans table.
# Usage: python -I .claude/skills/k-rail/scripts/clear_area.py SECTIONS.json GROUND.npz SIDE HELD OUT.json
#   SECTIONS.json  list of [name, [x,y,z] start, [x,y,z] end] of each section's base center line, in meters
#                  (the same export as for lane_width_tiers.py)
#   GROUND.npz     verts (n x 3) and faces (m x 3), world coordinates, in meters: the ground, the pavement and the decks on or
#                  beside which the line stands, without anything above the road, such as an overpass
#   SIDE           left or right: the side away from traffic, seen from the section's start to its end. Check it against the
#                  lane, because the wrong side measures toward traffic and can pass a line that is too near.
#   HELD           free, 2 or 4: free-standing, or the number of stakes or anchor bolts in each 20 ft section
#   OUT.json       per section: the distance from the back toe to the top of the first drop of each depth, and the result
# A drop is an edge or a slope steeper than 4:1. The clear area ends at its top (Bridge Design Memo 13.1, page 1), and its depth
# is measured down from the base of the K-rail. Where the drop starts under the K-rail, the distance is 0.
# The script does not see these, so check them by hand: fixed objects, falsework, and the edge of a bridge deck 8 ft or less
# above the ground (the table asks for its third width at a deck edge of any height).
import sys, json, numpy as np

FT = 0.3048
HALF_BASE = 0.305         # half the K-rail base width, 610 mm (skill k-rail)
STEP, REACH = 0.05, 8.0   # ft: step and reach of the search behind the back toe; 8 ft is the largest width of the K-rail row
LOOK = 40.0               # ft: how far a slope that starts within REACH is followed; at 4:1 it is 8 ft deep after 32 ft
WINDOW = 4.0              # ft: ground that falls more than 1 ft over this width is steeper than 4:1
LEAST = 0.15              # ft: a smaller fall is not counted as a drop (the least height difference of section 7-1.04, page 92)
# least width in ft for a drop of 3 ft or less, of more than 3 ft up to 8 ft, and of more than 8 ft or the edge of a deck:
# Caltrans Standard Specifications, 2026 edition, section 12-3.20C(1), page 175, K-rail row (None: N/A in the table)
WIDTH = {'free': (2.0, 3.0, 8.0), '2': (1.0, 1.0, 3.0), '4': (None, None, 3.0)}
DROPS = ('a drop of 3 ft or less', 'a drop of 3 to 8 ft', 'a drop of more than 8 ft or an edge')
KEYS = ('to_drop_of_3_ft_or_less', 'to_drop_of_3_to_8_ft', 'to_drop_over_8_ft_or_edge')
KS = np.round(np.arange(0.0, LOOK + STEP / 2, STEP), 2)
BASE = np.linspace(-HALF_BASE, HALF_BASE, 41)      # m: from the toe on the traffic side to the back toe

def heights(T, lo, hi, P):
    """highest z of the triangles T at each plan point of P, or nan where there is none"""
    near = (lo <= P.max(0) + 1e-9).all(1) & (hi >= P.min(0) - 1e-9).all(1); z = np.full(len(P), -np.inf)
    for a, b, c in T[near]:
        u, v, w = b[:2] - a[:2], c[:2] - a[:2], P - a[:2]; den = u[0] * v[1] - v[0] * u[1]
        if abs(den) < 1e-12: continue
        s = (w[:, 0] * v[1] - v[0] * w[:, 1]) / den; t = (u[0] * w[:, 1] - w[:, 0] * u[1]) / den
        k = (s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9)
        z[k] = np.maximum(z[k], (a[2] + s * (b[2] - a[2]) + t * (c[2] - a[2]))[k])
    return np.where(np.isinf(z), np.nan, z)

def steep(d, i): return (d[i] - d[i - 1]) / STEP > 0.25 + 1e-6

def top_of(d, i):
    """from point i, where the ground is low, back toward the toe as long as the ground there is steeper than 4:1"""
    while i > 0:
        j = max(i - int(round(WINDOW / STEP)), 0)
        if (d[i] - d[j]) / (KS[i] - KS[j]) <= 0.25 and not steep(d, i): break
        i -= 1
    return i

def first_low(d):
    """the point before the first fall of more than LEAST that is steeper than 4:1, or None"""
    i = 1
    while i < len(d) and KS[i] <= REACH + STEP:
        k = i
        while k < len(d) and steep(d, k): k += 1
        if d[k - 1] - d[i - 1] > LEAST: return i - 1
        i = k + 1
    return None

def station(d):
    """d: depth of the ground below the base, in ft, along KS. The distance to the top of the first drop of each depth, or None."""
    gap = np.where(np.isnan(d))[0]
    if len(gap):                             # the ground of the mesh ends behind the toe: an edge, if it is near or on a slope
        g = gap[0]; d = d[:g + 1].copy(); d[g] = 99.0 if KS[g] <= REACH + STEP or top_of(d, g - 1) < g - 1 else d[g - 1]
    mid, deep = (next((top_of(d, i) for i in np.where(d > ft)[0][:1]), None) for ft in (3.0, 8.0))
    if mid is not None and deep is not None and mid >= deep: mid = None          # one slope or edge counts at its full depth
    low = first_low(d)
    if low is not None and any(x is not None and low >= x for x in (mid, deep)): low = None
    return [None if x is None or KS[x] > REACH else float(KS[x]) for x in (low, mid, deep)]

def main(sec_path, ground_path, side, held, out_path):
    S = json.load(open(sec_path)); g = np.load(ground_path); T = g['verts'][g['faces']]; lo, hi = T[:, :, :2].min(1), T[:, :, :2].max(1)
    sign = {'left': 1, 'right': -1}[side]; width = WIDTH[held]; out = []; above = 0.0
    for name, a, b in S:
        a, b = np.array(a, float), np.array(b, float); u = (b - a)[:2] / np.hypot(*(b - a)[:2]); n = np.array([-u[1], u[0]]) * sign
        found, missing, high = [], 0, 0.0
        for t in np.linspace(0.02, 0.98, 13):
            q = a + (b - a) * t; d, under = [(q[2] - heights(T, lo, hi, q[:2] + np.outer(k, n))) / FT for k in (HALF_BASE + KS * FT, BASE)]
            if not d[0] > -0.5: missing += 1                 # no ground under the toe, or something above it: not measured
            else:
                high = max(high, d[0]); under = under[~np.isnan(under)]
                if first_low(under) is not None: d[0] = min(d[0], under.min())       # the drop starts under the K-rail
                found.append(station(d))
        dist = [min((f[i] for f in found if f[i] is not None), default=None) for i in range(3)]
        near = ['%.2f ft to %s, the table asks for %g ft' % (x, n, w) for x, n, w in zip(dist, DROPS, width) if None not in (x, w) and x < w]
        none = ['%.2f ft to %s' % (x, n) for x, n, w in zip(dist, DROPS, width) if x is not None and w is None]
        if not found: res = 'NOT MEASURED: no ground in the mesh under the toe, or something else above it'
        elif near: res = 'TOO NEAR: ' + '; '.join(near)
        elif none: res = 'NO WIDTH in the table for 4 stakes or bolts: ' + '; '.join(none)
        else: res = 'meets the table for drops'
        if found and missing: res += ' (part of the section is not measured)'
        if high > 0.5: res += ' (the toe stands up to %.1f ft above the mesh)' % high
        above = max(above, high); out.append(dict(name=name, **dict(zip(KEYS, dist)), result=res))
    json.dump(out, open(out_path, 'w'), indent=1)
    for o in out: print('%-6s %s' % (o['name'], o['result']))
    c = lambda w: sum(o['result'].startswith(w) for o in out)
    print('%d sections, measured on their %s side: %d too near, %d with no width in the table, %d not measured, %d meet the table for drops.'
          % (len(out), side, c('TOO NEAR'), c('NO WIDTH'), c('NOT MEASURED'), c('meets')))
    if above > 0.5: print('Where the toe stands above the mesh, the pavement under the K-rail may be missing from it: its edge is then not measured.')
    print('Not checked: fixed objects, falsework, a deck edge 8 ft or less above the ground. The plans and the engineer of record decide.')

if __name__ == '__main__':
    main(*sys.argv[1:6])
