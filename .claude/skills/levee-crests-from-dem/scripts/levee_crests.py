"""Cut a levee alignment into segments and read each segment's crest from USGS 3DEP ground (the best
resolution the service holds at each point, 1 m wherever 1 m lidar exists).

Usage:
  python -I levee_crests.py ALIGNMENT.geojson FRAME.json OUT.json [options]
Options (defaults in brackets):
  --segment M      segment length along the line [30.48, i.e. 100 ft]; the last segment takes the remainder
  --search M       half-width of the cross-section searched for the crest [60]
  --guard M        half-width of a narrow search near the traced line [15]
  --guard-rise M   if the wide top is more than this above the narrow top, the higher ground is something
                   else (a landfill, a building pad, a hill): use the narrow top and flag the segment [1.0]
  --land right|left  which side of travel along the line is the protected land [right]
  --start-dist M   start stationing at this distance [0]
ALIGNMENT.geojson: a LineString (or a Feature holding one) in lon/lat, traced along the levee crest, in order.
Output: line length and one record per segment, positions in the frame (metres) and lon/lat:
  seg, dist0, dist1, p0, p1, top (m), top_search, top_guard, high_ground_beyond_guard, crest_off (m from the
  line, + toward land), crest_width_m (ground within 0.15 m of the top), land (median ground 10-30 m landward
  of the crest, null where there is none), water (same, waterward), mid_xy, mid_lonlat.
"""
import json, math, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import Frame, usgs_sample

def opt(a, k, d, f=float):
    return f(a[a.index(k) + 1]) if k in a else d

def main(a):
    src, frame_path, dst = a[0], a[1], a[2]
    SEG = opt(a, "--segment", 30.48); WIDE = int(opt(a, "--search", 60)); NARROW = int(opt(a, "--guard", 15))
    RISE = opt(a, "--guard-rise", 1.0); LAND = opt(a, "--land", "right", str); D0 = opt(a, "--start-dist", 0.0)
    fr = Frame(frame_path)
    g = json.load(open(src, encoding="utf-8")); g = g.get("geometry", g)
    assert g["type"] == "LineString", "alignment must be a LineString"
    line = [fr.to_xy(*p[:2]) for p in g["coordinates"]]
    cum = [0.0]
    for p, q in zip(line, line[1:]): cum.append(cum[-1] + math.dist(p, q))
    total = cum[-1]
    def along(d):
        for i in range(len(line) - 1):
            if cum[i] <= d <= cum[i + 1] and cum[i + 1] > cum[i]:
                t = (d - cum[i]) / (cum[i + 1] - cum[i]); p, q = line[i], line[i + 1]; L = cum[i + 1] - cum[i]
                return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])), ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        p, q = line[-2], line[-1]; L = math.dist(p, q); return q, ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    nseg = max(1, math.ceil(total / SEG - 0.2)); ends = [k * SEG for k in range(nseg)] + [total]
    sgn = 1 if LAND == "right" else -1
    tp = []
    for k in range(nseg):
        p, u = along((ends[k] + ends[k + 1]) / 2); n = (sgn * u[1], -sgn * u[0])      # n points to the land side
        for o in range(-WIDE, WIDE + 1): tp.append((k, o, p[0] + n[0] * o, p[1] + n[1] * o))
    z = usgs_sample([fr.to_lonlat(x, y) for _, _, x, y in tp])
    sec = {}
    for (k, o, _, _), zz in zip(tp, z): sec.setdefault(k, {})[o] = zz
    def crest(k, lim):
        r = [(o, sec[k][o]) for o in range(-lim, lim + 1) if sec[k].get(o) is not None]
        if not r: return None
        i = max(range(len(r)), key=lambda j: r[j][1]); top = r[i][1]; i0 = i1 = i
        while i0 > 0 and r[i0 - 1][1] >= top - 0.15: i0 -= 1
        while i1 < len(r) - 1 and r[i1 + 1][1] >= top - 0.15: i1 += 1
        land = [zz for o, zz in sec[k].items() if zz is not None and 10 <= o - r[i][0] <= 30]
        water = [zz for o, zz in sec[k].items() if zz is not None and 10 <= r[i][0] - o <= 30]
        return dict(top=round(top, 2), off=r[i][0], width=round(r[i1][0] - r[i0][0] + 1, 1),
                    land=round(statistics.median(land), 2) if land else None,
                    water=round(statistics.median(water), 2) if water else None)
    segs = []
    for k in range(nseg):
        cw, cn = crest(k, WIDE), crest(k, NARROW)
        if cw is None: print("segment", k + 1, "has no ground data; skipped"); continue
        flag = cn is not None and cw["top"] > cn["top"] + RISE
        c = cn if flag else cw
        p0, _ = along(ends[k]); p1, _ = along(ends[k + 1]); pm, u = along((ends[k] + ends[k + 1]) / 2)
        n = (sgn * u[1], -sgn * u[0]); mx = (pm[0] + n[0] * c["off"], pm[1] + n[1] * c["off"])
        segs.append(dict(seg=k + 1, dist0=round(D0 + ends[k], 1), dist1=round(D0 + ends[k + 1], 1),
                         p0=[round(v, 2) for v in p0], p1=[round(v, 2) for v in p1], top=c["top"], top_search=cw["top"],
                         top_guard=cn["top"] if cn else None, high_ground_beyond_guard=flag, crest_off=c["off"],
                         crest_width_m=c["width"], land=c["land"], water=c["water"], mid_xy=[round(v, 1) for v in mx],
                         mid_lonlat=[round(v, 7) for v in fr.to_lonlat(*mx)]))
    out = dict(source="USGS 3DEP 1 m (NAVD88), getSamples", alignment=os.path.basename(src), frame=fr.f, land_side=LAND,
               segment_m=SEG, search_m=WIDE, guard_m=NARROW, line_length_m=round(total, 1), segments=segs)
    json.dump(out, open(dst, "w"), indent=0)
    if not segs: sys.exit("no segment had ground data: is the line inside USGS 3DEP coverage, and in lon/lat order?")
    lo = min(segs, key=lambda s: s["top"])
    print("line %.1f m, %d segments, lowest crest %.2f m at segment %d, %d flagged" % (
        total, len(segs), lo["top"], lo["seg"], sum(s["high_ground_beyond_guard"] for s in segs)))

if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    main(sys.argv[1:])
