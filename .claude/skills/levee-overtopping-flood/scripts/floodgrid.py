"""Ground grid, levee lines as barriers, and fills, shared by flood_extent.py and route_overtopping.py.

Grid: a text file of nodes "x y z" (frame metres, NAVD88 m) on a regular grid, any order; lines starting with # are
skipped. A cell is the square between four nodes. Levees: segment files from levee-crests-from-dem (records with
p0, p1, top). Water moves between neighbouring cells unless the step between their centres crosses a levee segment.
"""
import collections, json, math

class Grid:
    def __init__(self, path, segment_files, exclude=None):
        Z = {}
        for l in open(path, encoding="utf-8"):
            if not l.strip() or l.startswith("#"): continue
            x, y, z = l.split()[:3]
            if z.lower() in ("none", "nan"): continue
            Z[(round(float(x), 3), round(float(y), 3))] = float(z)
        self.xs = sorted(set(k[0] for k in Z)); self.ys = sorted(set(k[1] for k in Z))
        self.cells = {}
        for i in range(len(self.xs) - 1):
            for j in range(len(self.ys) - 1):
                c = [Z.get((self.xs[a], self.ys[b])) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                if None in c: continue
                self.cells[(i, j)] = dict(z=c, zmin=min(c), zmean=sum(c) / 4,
                                          xy=((self.xs[i] + self.xs[i + 1]) / 2, (self.ys[j] + self.ys[j + 1]) / 2),
                                          area=(self.xs[i + 1] - self.xs[i]) * (self.ys[j + 1] - self.ys[j]))
        self.segs = []
        for f in segment_files:
            d = json.load(open(f, encoding="utf-8"))
            for s in d["segments"]:
                self.segs.append(dict(s, file=f))
        self.excluded = set()
        if exclude:
            polys = json.load(open(exclude, encoding="utf-8"))
            for k, c in self.cells.items():
                if any(inside(c["xy"], P) for P in polys): self.excluded.add(k)
        self.blocked = set()
        lines = [(tuple(s["p0"]), tuple(s["p1"])) for s in self.segs]
        for (i, j), c in self.cells.items():
            for k in ((i + 1, j), (i, j + 1)):
                if k not in self.cells: continue
                p, q = c["xy"], self.cells[k]["xy"]
                x0, x1, y0, y1 = min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1])
                for a, b in lines:
                    if max(a[0], b[0]) < x0 or min(a[0], b[0]) > x1 or max(a[1], b[1]) < y0 or min(a[1], b[1]) > y1: continue
                    if cross(p, q, a, b): self.blocked.add(((i, j), k)); self.blocked.add((k, (i, j))); break

    def nbrs(self, c):
        i, j = c
        for k in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if k in self.cells and (c, k) not in self.blocked: yield k

    def cell_at(self, p):
        return min(self.cells, key=lambda k: (self.cells[k]["xy"][0] - p[0]) ** 2 + (self.cells[k]["xy"][1] - p[1]) ** 2)

    def fill(self, seeds, level, avoid=()):
        """Cells with a corner below level, connected to the seeds without crossing a levee."""
        avoid = set(avoid) | self.excluded
        wet = {s for s in seeds if self.cells[s]["zmin"] < level and s not in avoid}
        dq = collections.deque(wet)
        while dq:
            c = dq.popleft()
            for k in self.nbrs(c):
                if k not in wet and k not in avoid and self.cells[k]["zmin"] < level: wet.add(k); dq.append(k)
        return wet

    def land_seeds(self, segs, open_wet, reach=25.0):
        """For each segment, the cell `reach` m off its middle on the side the open water did not reach."""
        out = []
        for s in segs:
            (ax, ay), (bx, by) = s["p0"], s["p1"]; mx, my = (ax + bx) / 2, (ay + by) / 2
            nx, ny = -(by - ay), bx - ax; n = math.hypot(nx, ny) or 1.0
            for sg in (1, -1):
                c = self.cell_at((mx + sg * reach * nx / n, my + sg * reach * ny / n))
                if c not in open_wet and c not in self.excluded: out.append(c); break
        return out

    def downhill_pool(self, c, level, avoid):
        """Follow the lowest neighbour from c until a cell with a corner below level, or a pit."""
        seen = {c}
        while self.cells[c]["zmin"] >= level:
            nxt = min((k for k in self.nbrs(c) if k not in avoid), key=lambda k: self.cells[k]["zmean"], default=None)
            if nxt is None or self.cells[nxt]["zmean"] >= self.cells[c]["zmean"] or nxt in seen: return None
            c = nxt; seen.add(c)
        return c

    def area(self, cells): return sum(self.cells[k]["area"] for k in cells)
    def volume(self, cells, level): return sum(self.cells[k]["area"] * max(0.0, level - self.cells[k]["zmean"]) for k in cells)

def cross(p, q, a, b):
    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (o(p, q, a) > 0) != (o(p, q, b) > 0) and (o(a, b, p) > 0) != (o(a, b, q) > 0)

def inside(p, P):
    x, y = p; n = len(P); c = False
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c
