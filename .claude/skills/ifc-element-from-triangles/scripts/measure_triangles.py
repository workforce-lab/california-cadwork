"""Measure triangulated elements and find the named elements above and below them.

Input: a pickle of {id: {"name", "cls", "v": (n, 3) vertices, "f": (m, 3) faces}},
in world coordinates, such as the --cache file of
working-with-a-bimster/scripts/element_figures.py or one exported from Lexocad.

    python -I measure_triangles.py GEOM.pkl ID [ID ...] [--ref LINE.npy] [--json OUT.json]

For each ID it prints: triangle count, zero-area triangles, total area, plan area,
share of vertical faces (|n_z| < 0.2), mean slope, z range, distance to the
reference line (--ref, an (n, 2) or (n, 3) polyline), and, for the element's
triangle centroids, the named elements that lie directly above and below in plan,
with the median gap in z. It reports no volume or thickness: an open triangulated
surface has neither.
"""
import argparse, json, pickle
import numpy as np

VERTICAL = 0.2      # |n_z| below this: a vertical face
ZERO = 1e-9         # m2: a triangle with less area has coincident corners


def tri_parts(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    cr = np.cross(b - a, c - a)
    area = 0.5 * np.linalg.norm(cr, axis=1)
    n = np.zeros_like(cr)
    ok = area > ZERO
    n[ok] = cr[ok] / (2 * area[ok, None])
    return a, b, c, area, n, (a + b + c) / 3


def z_at(pts, a, b, c):
    """z of each triangle (a, b, c) at each plan point, NaN where the point is outside."""
    out = np.full((len(pts), len(a)), np.nan)
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    good = np.abs(d) > 1e-12
    a, b, c, d = a[good], b[good], c[good], d[good]
    idx = np.where(good)[0]
    for i, p in enumerate(pts):
        l1 = ((b[:, 1] - c[:, 1]) * (p[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[1] - c[:, 1])) / d
        l2 = ((c[:, 1] - a[:, 1]) * (p[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[1] - c[:, 1])) / d
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9)
        out[i, idx[inside]] = (l1 * a[:, 2] + l2 * b[:, 2] + l3 * c[:, 2])[inside]
    return out


def dist_to_line(pts, line):
    line = np.asarray(line)[:, :2]
    best = np.full(len(pts), np.inf)
    for p0, p1 in zip(line[:-1], line[1:]):
        s = p1 - p0
        t = np.clip(((pts - p0) @ s) / max(s @ s, 1e-12), 0, 1)
        best = np.minimum(best, np.linalg.norm(pts - (p0 + t[:, None] * s), axis=1))
    return best


def measure(geo, eid, ref=None, max_pts=400):
    g = geo[eid]
    v, f = np.asarray(g["v"], float), np.asarray(g["f"], int)
    a, b, c, area, n, cen = tri_parts(v, f)
    tot = float(area.sum())
    r = {"id": eid, "name": g.get("name"), "cls": g.get("cls"),
         "triangles": int(len(f)), "zero_area_triangles": int((area <= ZERO).sum()),
         "area_m2": round(tot, 3),
         "plan_area_m2": round(float((area * np.abs(n[:, 2])).sum()), 3),
         "vertical_share": round(float(area[np.abs(n[:, 2]) < VERTICAL].sum() / tot), 3) if tot > 0 else None,
         "mean_slope_deg": round(float(np.degrees(np.arccos(np.clip(np.abs(n[:, 2]), 0, 1))) @ area / tot), 1) if tot > 0 else None,
         "z_min": round(float(v[:, 2].min()), 3), "z_max": round(float(v[:, 2].max()), 3),
         "plan_center": [round(float(x), 3) for x in v[:, :2].mean(0)]}
    if ref is not None:
        d = dist_to_line(v[:, :2], ref)
        r["dist_to_ref_m"] = [round(float(d.min()), 2), round(float(d.max()), 2)]
    if tot <= 0:
        r["verdict"] = "zero area: a line, no IFC class fits"
        return r
    pts = cen[area > ZERO]
    if len(pts) > max_pts:
        pts = pts[np.linspace(0, len(pts) - 1, max_pts).astype(int)]
    lo, hi = cen[:, :2].min(0) - 1, cen[:, :2].max(0) + 1
    above, below = {}, {}
    for oid, o in geo.items():
        if oid == eid or not o.get("name"):
            continue
        ov = np.asarray(o["v"], float)
        if len(ov) == 0 or (ov[:, :2].max(0) < lo).any() or (ov[:, :2].min(0) > hi).any():
            continue
        oa, ob, oc, oar, _, _ = tri_parts(ov, np.asarray(o["f"], int))
        keep = oar > ZERO
        zz = z_at(pts[:, :2], oa[keep], ob[keep], oc[keep])
        key = f'{o["name"]} ({o.get("cls")})'
        for i, p in enumerate(pts):
            dz = zz[i][~np.isnan(zz[i])] - p[2]
            if len(dz) == 0:
                continue
            # one value per point and element: the nearest face above, the nearest below
            up, dn = dz[dz >= 0], dz[dz < 0]
            if len(up):
                above.setdefault(key, []).append(up.min())
            if len(dn):
                below.setdefault(key, []).append(dn.max())
    share = lambda lst: round(len(lst) / len(pts), 2)
    r["above"] = {k: {"share_of_points": share(x), "median_dz_m": round(float(np.median(x)), 2)} for k, x in above.items()}
    r["below"] = {k: {"share_of_points": share(x), "median_dz_m": round(float(np.median(x)), 2)} for k, x in below.items()}
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("geom")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--ref", help="reference polyline, .npy of (n, 2) or (n, 3)")
    ap.add_argument("--json", help="write the results here as well")
    s = ap.parse_args()
    geo = pickle.load(open(s.geom, "rb"))
    keys = {str(k): k for k in geo}
    ref = np.load(s.ref) if s.ref else None
    res = [measure(geo, keys[i], ref) for i in s.ids]
    for r in res:
        print(json.dumps(r, indent=1))
    if s.json:
        json.dump(res, open(s.json, "w"), indent=1)
