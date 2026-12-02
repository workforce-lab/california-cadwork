# Clear width between two K-rail lines, per section, and its lane-width tier.
# Usage: python -I .claude/skills/k-rail/scripts/lane_width_tiers.py SECTIONS.json BARRIER.npy LANES OUT.json
#   SECTIONS.json  list of [name, [x,y,z] start, [x,y,z] end] of each K-rail section of the line to colour
#                  (export it from the model: the origin of each section's placement, and 6.045 m along its local z)
#   BARRIER.npy    world vertices (n x 3) of the K-rail on the other side of the lanes
#                  (e.g. ifcopenshell.geom with use-world-coords of the barrier elements)
#   LANES          number of lanes between the two lines, e.g. 2
#   OUT.json       per section: name, clear width (m, ft), lane width (ft), tier, colour
import sys, json, numpy as np

FT = 0.3048
HALF_BASE = 0.305   # half the K-rail base width, 610 mm (skill k-rail)
TIERS = [  # (lowest lane width in ft for the tier, tier, RGB colour); checked from the top down
    (12.0, '12 ft lane, standard', (0, 170, 0)),
    (11.0, '11 ft lane, standard practice in staged construction', (255, 140, 0)),
    (10.0, '10 to 11 ft lane, committee concurrence', (255, 220, 0)),
    (0.0,  'under 10 ft, below the minimum, no go', (220, 0, 0)),
]

def tier(lane_ft):
    for lo, name, rgb in TIERS:
        if lane_ft >= lo: return name, rgb

def main(sec_path, bar_path, lanes, out_path):
    S = json.load(open(sec_path)); V = np.load(bar_path)[:, :2]; lanes = int(lanes)
    out = []
    for name, a, b in S:
        a = np.array(a[:2]); b = np.array(b[:2])
        pts = [a + (b - a) * t for t in np.linspace(0, 1, 7)]
        # plan distance from the section's centre line to the nearest barrier vertex, less half the base:
        # the clear width from this section's traffic-side base edge to the other barrier's facing base
        clear = min(np.hypot(*(V - q).T).min() for q in pts) - HALF_BASE
        lane = clear / FT / lanes
        t, rgb = tier(lane)
        out.append(dict(name=name, clear_m=round(clear, 3), clear_ft=round(clear / FT, 2), lane_ft=round(lane, 2), tier=t, rgb=rgb))
    json.dump(out, open(out_path, 'w'), indent=1)
    from collections import Counter
    for k, v in Counter(o['tier'] for o in out).items(): print(v, k)
    print('narrowest clear width %.2f ft' % min(o['clear_ft'] for o in out))

if __name__ == '__main__':
    main(*sys.argv[1:5])
