"""Shared geometry helpers: frame of the placement on the wall, and mesh sampling."""
import os, sys, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project

def load(pkl):
    d = pickle.load(open(pkl, "rb"))
    return {p["id"]: p for p in d["products"]}, d["crs"]

def top_z(mesh, q):
    """Highest z of a triangle mesh above/below plan point q (None if no hit)."""
    v, f = mesh
    tri = np.array([fc[:3] for fc in f])
    A, B, C = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
    v0, v1, v2 = B[:, :2] - A[:, :2], C[:, :2] - A[:, :2], q - A[:, :2]
    den = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
    ok = np.abs(den) > 1e-12
    dd = np.where(ok, den, 1)
    a = np.where(ok, (v2[:, 0] * v1[:, 1] - v2[:, 1] * v1[:, 0]) / dd, -1)
    b = np.where(ok, (v0[:, 0] * v2[:, 1] - v0[:, 1] * v2[:, 0]) / dd, -1)
    hit = ok & (a >= -1e-9) & (b >= -1e-9) & (a + b <= 1 + 1e-9)
    if not hit.any():
        return None
    z = A[hit, 2] + a[hit] * (B[hit, 2] - A[hit, 2]) + b[hit] * (C[hit, 2] - A[hit, 2])
    return float(z.max())

# Unit frame: origin = front (exposed) face of the stem at the top of footing, at the start of the
# placement; the project file gives it ("site": "origin"), with the direction of the wall there
# ("site": "direction") and the length of straight wall to fit the frame to ("site": "frame_length").
PRJ = project.load()
SITE = PRJ["site"] if PRJ else None
O = np.array(SITE["origin"]) if SITE else None
def frame(prods):
    v, f = prods[PRJ["elements"]["stem"]]["meshes"][0]
    # front-bottom vertices of the straight run from the origin
    m = (np.abs(v[:, 2] - O[2]) < 1e-6)
    pts = v[m][:, :2]
    d0 = np.array(SITE["direction"])
    s = (pts - O[:2]) @ d0
    lat = (pts - O[:2]) @ np.array([-d0[1], d0[0]])
    sel = (s > -0.1) & (s < SITE["frame_length"]) & (np.abs(lat) < 0.05)
    P = pts[sel]
    c = P.mean(0)
    _, _, vt = np.linalg.svd(P - c)
    t = vt[0] if vt[0] @ d0 > 0 else -vt[0]
    n = np.array([-t[1], t[0]])           # toward the back (fill / highway) side
    resid = np.abs((P - c) @ n).max()
    return t, n, resid, len(P)
