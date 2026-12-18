"""Map where the water stands for one or more flood cases, with the levee lines as barriers.

Usage:
  python -I flood_extent.py GRID.txt SEGMENTS.json [SEGMENTS2.json ...] --open-water X Y --cases CASES.json OUT.json
         [--exclude POLYGONS.json] [--check POLYGON.json]

  CASES.json     [{"name": "...", "open_water_level": 3.0, "behind_level": null}, ...]
                 open_water_level: the still level of the open water (m, the grid's datum).
                 behind_level: the level behind the levee (route_overtopping.py), or null for none.
  --exclude      polygons [[[x, y], ...], ...] left dry, such as a channel modelled on its own
  --check        a polygon (the site): the output says how many of its cells are wet in each case

Each case: the open-water side is every cell with a corner below the level that the open-water point reaches without
crossing a levee line. Behind the levee, water is placed only from the segments of the FIRST segments file whose crest
is below the open-water level: from each one's land side it runs downhill to a pool, filled at behind_level. So a
levee that is not overtopped has no water behind it. Cells are as large as the grid step, so the wet edge can reach
half a step past a levee line.
Output: {"cases": {name: {open_water_level, behind_level, segments_overtopped, open_side_cells, behind_cells,
         open_side_acres, behind_acres, behind_volume_m3, check_cells_wet}}}, a cell being [x0, y0, x1, y1].
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floodgrid import Grid, inside
from route_overtopping import opt

def main():
    a = sys.argv[1:]
    ow = opt(a, "--open-water", 2); cases = opt(a, "--cases"); ex = opt(a, "--exclude"); chk = opt(a, "--check")
    if not ow or not cases or len(a) < 3: sys.exit(__doc__)
    out = a.pop(); g = Grid(a[0], a[1:], exclude=ex); front = [s for s in g.segs if s["file"] == a[1]]
    seed = g.cell_at(tuple(map(float, ow))); poly = json.load(open(chk)) if chk else None
    box = lambda k: [g.xs[k[0]], g.ys[k[1]], g.xs[k[0] + 1], g.ys[k[1] + 1]]
    res = {}
    for c in json.load(open(cases)):
        L, B = c["open_water_level"], c.get("behind_level")
        openw = g.fill([seed], L); over = [s for s in front if s["top"] < L]; behind = set()
        if B is not None and over:
            pools = [p for p in (g.downhill_pool(x, B, openw) for x in g.land_seeds(over, openw)) if p is not None]
            behind = g.fill(pools, B, avoid=openw)
        r = dict(open_water_level=L, behind_level=B, segments_overtopped=[s.get("seg") for s in over],
                 open_side_acres=round(g.area(openw) / 4046.86, 1), behind_acres=round(g.area(behind) / 4046.86, 1),
                 behind_volume_m3=round(g.volume(behind, B)) if behind else 0,
                 check_cells_wet=sum(1 for k in openw | behind if inside(g.cells[k]["xy"], poly)) if poly else None)
        print(c["name"], r)
        r.update(open_side_cells=[box(k) for k in sorted(openw)], behind_cells=[box(k) for k in sorted(behind)]); res[c["name"]] = r
    json.dump(dict(cases=res), open(out, "w"))

if __name__ == "__main__":
    main()
