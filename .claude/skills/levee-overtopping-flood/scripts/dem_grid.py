"""Write a regular ground grid from USGS 3DEP 1 m for a box in the model frame.

Usage:
  python -I dem_grid.py FRAME.json XMIN YMIN XMAX YMAX STEP OUT.txt
Writes nodes "x y z" (frame metres, NAVD88 m), with a # header. A step of 20-25 m suits a few square km;
a levee crest is narrower than that, which is why the levee lines, not the grid, hold the water back.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import Frame, usgs_sample

if __name__ == "__main__":
    if len(sys.argv) < 8: sys.exit(__doc__)
    fr = Frame(sys.argv[1]); x0, y0, x1, y1, st = map(float, sys.argv[2:7]); out = sys.argv[7]
    nx, ny = int(round((x1 - x0) / st)) + 1, int(round((y1 - y0) / st)) + 1
    pts = [(x0 + i * st, y0 + j * st) for j in range(ny) for i in range(nx)]
    z = usgs_sample([fr.to_lonlat(*p) for p in pts])
    with open(out, "w") as f:
        f.write("# USGS 3DEP 1 m (NAVD88 m), step %g m, frame %s\n" % (st, fr.f))
        for (x, y), zz in zip(pts, z): f.write("%.2f %.2f %s\n" % (x, y, "none" if zz is None else "%.3f" % zz))
    print(nx, "x", ny, "nodes ->", out)
