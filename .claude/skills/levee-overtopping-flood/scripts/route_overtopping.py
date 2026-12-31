"""Route a tide over the low segments of a levee and report the highest water level behind it (level-pool routing).

Usage:
  python -I route_overtopping.py GRID.txt SEGMENTS.json [SEGMENTS2.json ...] --open-water X Y
         (--tide TIDE.json [--peak P] [--window H] | --still LEVEL --hours H) [--C 1.45]
         [--exclude POLYGONS.json] [--out RESULT.json]

  GRID.txt       ground nodes "x y z" (dem_grid.py)
  SEGMENTS.json  levee segments with p0, p1, top (levee-crests-from-dem); every file is a barrier on the grid,
                 and weir flow is computed over the segments of the FIRST file only (the levee that faces the water)
  --open-water   a point in the open water (Bay, river, lake), frame metres
  --tide         a series {"series": [[hours, level m], ...]} (noaa_tide.py); --peak raises or lowers the whole
                 curve so its highest value is P (a design tide with the shape of an observed one); --window keeps
                 H hours either side of the peak (default 8)
  --still        hold the open water at LEVEL for --hours H (an upper bound: no tide falls)
  --exclude      polygons [[[x, y], ...], ...] kept out of the fill, such as a river channel that the open water
                 would otherwise follow behind the levee (use the same file as flood_extent.py)
  --C            weir coefficient, SI, broad-crested 1.45-1.7 (default 1.45); run both ends for a range

Method: over each segment whose crest is below the higher of the two water levels, Q = C L H^1.5, H = higher water -
crest, both ways, reduced by the Villemonte factor (1 - (Hd/H)^1.5)^0.385 when the lower side is above the crest.
The water behind is one level over the basin that the overtopped segments drain to: the grid cells reached from
their land side, without crossing a levee line, below that level (floodgrid.py). Volume V(h) is tabulated in 2 cm
steps, 1 minute time steps. No waves, rain, pumps, culverts, breaches or seepage.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floodgrid import Grid

def opt(a, k, n=1, d=None):
    if k not in a: return d
    i = a.index(k); v = a[i + 1:i + 1 + n]; del a[i:i + 1 + n]; return v if n > 1 else v[0]

def main():
    a = sys.argv[1:]
    ow = opt(a, "--open-water", 2); tide = opt(a, "--tide"); peak = opt(a, "--peak"); win = float(opt(a, "--window", d=8))
    still = opt(a, "--still"); hours = float(opt(a, "--hours", d=6)); C = float(opt(a, "--C", d=1.45)); out = opt(a, "--out"); ex = opt(a, "--exclude")
    if not ow or len(a) < 2 or not (tide or still): sys.exit(__doc__)
    if tide:
        ser = json.load(open(tide))["series"]; ipk = max(range(len(ser)), key=lambda i: ser[i][1]); t0, z0 = ser[ipk]
        dz = float(peak) - z0 if peak is not None else 0.0
        bay = [(t - t0, z + dz) for t, z in ser if -win <= t - t0 <= win]
    else:
        L = float(still); bay = [(0.0, L), (hours, L)]
    g = Grid(a[0], a[1:], exclude=ex); front = [s for s in g.segs if s["file"] == a[1]]
    top_bay = max(z for _, z in bay)
    open_wet = g.fill([g.cell_at(tuple(map(float, ow)))], top_bay)
    low = [dict(s, length_m=math.dist(s["p0"], s["p1"])) for s in front if s["top"] < top_bay]
    res = dict(open_water_peak_m=round(top_bay, 3), C=C, segments_overtopped=[s.get("seg") for s in low])
    if not low:
        res.update(peak_level_behind_m=None, note="open water never reaches a crest"); return finish(res, out)
    zmin = min(g.cells[k]["zmin"] for k in g.cells if k not in open_wet and k not in g.excluded)
    levels = [round(zmin + 0.02 * n, 3) for n in range(int((top_bay - zmin) / 0.02) + 2)]
    seeds = g.land_seeds(low, open_wet)
    VOL = []
    for h in levels:
        pools = [p for p in (g.downhill_pool(c, h, open_wet) for c in seeds) if p is not None]
        VOL.append(g.volume(g.fill(pools, h, avoid=open_wet), h))
    def V(h):
        if h <= levels[0]: return 0.0
        k = min(int((h - levels[0]) / 0.02), len(levels) - 2)
        return VOL[k] + (VOL[k + 1] - VOL[k]) * (h - levels[k]) / 0.02
    def Hof(v):
        lo, hi = levels[0], levels[-1]
        for _ in range(50):
            m = (lo + hi) / 2; lo, hi = (m, hi) if V(m) < v else (lo, m)
        return (lo + hi) / 2
    dt = 1 / 60; t = bay[0][0]; k = 0; h = levels[0]; v = 0.0; hmax = h; first = None; tmax = None
    while t < bay[-1][0]:
        while bay[k + 1][0] <= t: k += 1
        (ta, za), (tb, zb) = bay[k], bay[k + 1]; B = za + (zb - za) * (t - ta) / (tb - ta)
        q = 0.0
        for s in low:
            up, dn = max(B, h), min(B, h); H = up - s["top"]
            if H <= 0: continue
            f = C * s["length_m"] * H ** 1.5
            if dn > s["top"]: f *= max(0.0, 1 - ((dn - s["top"]) / H) ** 1.5) ** 0.385
            q += f if B > h else -f
        if q > 0 and first is None: first = t
        v = max(0.0, v + q * dt * 3600); h = Hof(v) if v > 0 else levels[0]
        if h > hmax: hmax, tmax = h, t
        t += dt
    lowest = min(s["top"] for s in low)
    res.update(lowest_crest_m=lowest, hours_open_water_above_lowest_crest=round(sum(dt for _ in frange(bay, dt) if _ >= lowest), 2),
               peak_level_behind_m=round(hmax, 3), volume_behind_m3=round(V(hmax)), area_behind_m2=None,
               hours_first_overtopping_to_peak=round(tmax - first, 2) if first is not None and tmax is not None else None)
    finish(res, out)

def frange(bay, dt):
    t = bay[0][0]; k = 0
    while t < bay[-1][0]:
        while bay[k + 1][0] <= t: k += 1
        (ta, za), (tb, zb) = bay[k], bay[k + 1]; yield za + (zb - za) * (t - ta) / (tb - ta); t += dt

def finish(res, out):
    res.pop("area_behind_m2", None)
    if out: json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()
