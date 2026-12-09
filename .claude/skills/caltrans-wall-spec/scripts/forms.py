"""Build the wall-form components for one stem placement of a retaining wall and write them as IFC 4.3.

    python -I forms.py CACHE.pkl OUT.ifc [OUT_elements.pkl]

CACHE.pkl comes from extract.py (meshes of the stem, footing and excavated ground, read from the
source model of the project file). The forms are placed in that file's own frame.
Local axes of the unit: s along the wall, from the origin of the project file, y from the stem's
exposed face towards the fill, z up from the top of footing.
"""
import sys, math, uuid, pickle, datetime
import numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
import geo as g
import design as D
import project

IN = 0.0254
K = np.array([0.0, 0.0, 1.0])
P = D.P
PRJ = project.need()
SITE, LAB = PRJ["site"], PRJ["labels"]
SRC_FILE = PRJ["source_ifc"]
STEM_ID, FOOT_ID, TERRAIN_ID = PRJ["elements"]["stem"], PRJ["elements"]["footing"], PRJ["elements"]["ground"]
PLY = "%.0f mm" % (P["ply_t"] * 1000)           # sheathing thickness in names, e.g. "19 mm"
ROD = "%.0f mm" % (P["tie_rod"] * 1000)         # tie rod diameter in names, e.g. "13 mm"
FACE = {"front": "front (exposed) face", "back": "back (fill) face"}


# ------------------------------------------------------------------ site geometry from the model
class Site:
    def __init__(self, prods):
        self.prods = prods
        t, n, resid, npts = g.frame(prods)
        self.T = np.array([t[0], t[1], 0.0]); self.N = np.array([n[0], n[1], 0.0])
        v, f = prods[STEM_ID]["meshes"][0]
        # origin: front-bottom vertex of the stem nearest the origin of the project file, at its level
        s = (v[:, :2] - g.O[:2]) @ t; y = (v[:, :2] - g.O[:2]) @ n
        cand = np.where((np.abs(v[:, 2] - g.O[2]) < 1e-6) & (np.abs(s) < 0.02) & (np.abs(y) < 0.02))[0]
        self.O = v[cand[0]].copy()
        s = (v[:, :2] - self.O[:2]) @ t; y = (v[:, :2] - self.O[:2]) @ n; z = v[:, 2] - self.O[2]
        sel = (s > -0.01) & (s < SITE["section_s_max"]) & (y > -0.01) & (y < SITE["section_y_max"])
        st = {}
        for si, yi, zi in zip(s[sel], y[sel], z[sel]):
            st.setdefault(round(si / 0.05), []).append((si, yi, zi))
        rows = []
        for key in sorted(st):
            pts = np.array(st[key])
            if len(pts) < 6:
                continue
            tow = pts[:, 2].max()
            top = pts[np.abs(pts[:, 2] - tow) < 1e-3]
            base = pts[np.abs(pts[:, 2]) < 1e-3]
            mid = pts[(pts[:, 2] > 1) & (pts[:, 2] < tow - 1e-3)]
            corb = mid[np.argmax(mid[:, 2])]; neck = mid[np.argmin(mid[:, 2])]
            rows.append([pts[:, 0].mean(), tow, base[:, 1].max(), top[:, 1].max(), tow - corb[2], neck[1], tow - neck[2]])
        rows = np.array(rows)
        self.st_s, self.st_tow = rows[:, 0], rows[:, 1]
        self.B0, self.CORB_Y = rows[:, 2].mean(), rows[:, 3].mean()
        self.CORB_DROP, self.NECK_Y, self.NECK_DROP = rows[:, 4].mean(), rows[:, 5].mean(), rows[:, 6].mean()
        self.spread = rows[:, 2:].std(0).max()
        self.frame_resid = resid
        self.terrain = prods[TERRAIN_ID]["meshes"][0]
        # footing section under the unit, from the footing mesh
        fv, ff = prods[FOOT_ID]["meshes"][0]
        fs = (fv[:, :2] - self.O[:2]) @ t; fy = (fv[:, :2] - self.O[:2]) @ n; fz = fv[:, 2] - self.O[2]
        m = (fs > SITE["footing_s"][0]) & (fs < SITE["footing_s"][1])
        self.TOE, self.HEEL = fy[m].min(), fy[m].max()
        self.FT_BOT = np.sort(np.unique(np.round(fz[m], 3)))[1]
        self.KEY_BOT = fz[m].min()
        key = m & (np.abs(fz - self.KEY_BOT) < 1e-3)
        self.KEY_Y0, self.KEY_Y1 = fy[key].min(), fy[key].max()

    def tow(self, s):
        return float(np.interp(s, self.st_s, self.st_tow))

    def batter(self, s):
        return (self.B0 - self.NECK_Y) / (self.tow(s) - self.NECK_DROP)

    def W(self, s, y, z):
        return self.O + s * self.T + y * self.N + z * K

    def V(self, ds, dy, dz):
        return ds * self.T + dy * self.N + dz * K

    def ground(self, s, y):
        z = g.top_z(self.terrain, self.W(s, y, 0)[:2])
        return None if z is None else z - self.O[2]


# ------------------------------------------------------------------ element list
class Model:
    def __init__(self):
        self.el = []

    def box(self, group, name, cls, ptype, a, b, xdim, ydim, xdir, desc=None, shape="rect", tag=None):
        a, b, xdir = np.asarray(a, float), np.asarray(b, float), np.asarray(xdir, float)
        L = float(np.linalg.norm(b - a))
        ax = (b - a) / L
        xd = xdir - ax * (xdir @ ax)
        xd = xd / np.linalg.norm(xd)
        self.el.append(dict(group=group, name=name, cls=cls, ptype=ptype, a=a, ax=ax, xd=xd, yd=np.cross(ax, xd),
                            L=L, xdim=xdim, ydim=ydim, desc=desc, shape=shape, tag=tag))
        return self.el[-1]

    def prism(self, group, name, cls, ptype, pts, ext, desc=None, tag=None):
        """Planar polygon pts (world points, in order) extruded by the vector ext."""
        pts = [np.asarray(p, float) for p in pts]
        ext = np.asarray(ext, float)
        t = float(np.linalg.norm(ext)); ax = ext / t
        xd = pts[1] - pts[0]; xd = xd - ax * (xd @ ax); xd = xd / np.linalg.norm(xd)
        yd = np.cross(ax, xd)
        uv = np.array([[(p - pts[0]) @ xd, (p - pts[0]) @ yd] for p in pts])
        lo, hi = uv.min(0), uv.max(0)
        c = pts[0] + xd * (lo[0] + hi[0]) / 2 + yd * (lo[1] + hi[1]) / 2
        self.el.append(dict(group=group, name=name, cls=cls, ptype=ptype, a=c, ax=ax, xd=xd, yd=yd, L=t, xdim=hi[0] - lo[0],
                            ydim=hi[1] - lo[1], desc=desc, shape="poly", tag=tag, poly=uv - (lo + hi) / 2))
        return self.el[-1]


SZ = {k: (v["b"] / 1000.0, v["d"] / 1000.0) for k, v in D.SEC.items()}      # (thickness, depth) in m


def build(site):
    M = Model()
    W, V = site.W, site.V
    T, N = site.T, site.N
    ply = P["ply_t"]
    sb_, sd_ = SZ[P["stud"]]
    wb_, wd_ = SZ[P["waler"]]
    gb_, gd_ = SZ[P["sb"]]
    kk = SZ[P["kicker"]][0]
    c24, c26 = SZ["2x4"], SZ["2x6"]
    Lu = P["sheets_along"] * P["sheet_w"]      # length of the placement
    Hf = P["form_h"]
    tf = ply + sd_ + wd_                       # face of concrete to outer face of walers
    # counts follow from the unit, the form height and the spacings
    rows = [P["waler_first"] + P["waler_s"] * k for k in range(int((Hf - P["waler_first"]) / P["waler_s"]) + 1)]
    tie_cols = [P["tie_first"] + P["tie_s"] * j for j in range(int((Lu - P["tie_first"]) / P["tie_s"]) + 1)]
    stud_s = [min(max(i * P["stud_s"], sb_ / 2), Lu - sb_ / 2) for i in range(int(round(Lu / P["stud_s"])) + 1)]
    sb_s = [min(max(m * P["sb_s"], P["sb_gap"] / 2 + gb_), Lu - P["sb_gap"] / 2 - gb_) for m in range(int(round(Lu / P["sb_s"])) + 1)]
    assert len(sb_s) % 2 == 1, "the kicker lacing needs an odd number of strongbacks in the unit"
    n_tie = P["tie_rows"]                      # tie rows through both faces; the back face has this many waler rows
    plate_t = sb_                              # sole plate, stud size laid flat
    FT = 12 * IN
    stock = P["stock_len_ft"]                  # stock length of lumber, ft; the two members of a pair splice half a length apart
    def pieces(off_ft):
        cuts = [0] + [k * FT for k in range(off_ft, 10 ** 4, stock) if k * FT < Lu - 1e-6] + [Lu]
        return list(zip(cuts[:-1], cuts[1:]))
    pieces3, pieces4 = pieces(stock), pieces(stock // 2)

    # ---------------- front (exposed, vertical) face: outward is -y
    ff = FACE["front"]
    for r in range(P["sheet_rows"]):
        for c in range(P["sheets_along"]):
            s0 = c * P["sheet_w"]; zc = (r + 0.5) * P["sheet_h"]
            M.box("sheathing", "Wall form sheathing %s Plyform" % PLY, "IFCPLATE", "SHEET",
                  W(s0, -ply / 2, zc), W(s0 + P["sheet_w"], -ply / 2, zc), ply, P["sheet_h"], N, ff)
    for i, s in enumerate(stud_s):
        cut = 16 * FT if i % 2 == 0 else 12 * FT
        for z0, z1 in ((plate_t, cut), (cut, Hf)):
            M.box("studs", "Wall form stud %s" % P["stud"], "IFCMEMBER", "STUD", W(s, -(ply + sd_ / 2), z0), W(s, -(ply + sd_ / 2), z1),
                  sd_, sb_, N, ff)
    for a0, a1 in pieces3:
        M.box("studs", "Wall form sole plate %s" % P["stud"], "IFCMEMBER", "PLATE", W(a0, -(ply + sd_ / 2), plate_t / 2),
              W(a1, -(ply + sd_ / 2), plate_t / 2), sd_, plate_t, N, ff)
    yw = -(ply + sd_ + wd_ / 2)
    for k, z in enumerate(rows):
        for sign, pcs in ((+1, pieces3), (-1, pieces4)):
            zz = z + sign * (P["waler_gap"] / 2 + wb_ / 2)
            for a0, a1 in pcs:
                M.box("walers", "Wall form waler %s, one of a pair" % P["waler"], "IFCMEMBER", "MEMBER", W(a0, yw, zz), W(a1, yw, zz),
                      wd_, wb_, N, ff + ", row %d" % (k + 1))
    ysb = -(tf + gd_ / 2)
    for m, s in enumerate(sb_s):
        for sign, cut in ((+1, 16 * FT), (-1, 12 * FT)):
            ss = s + sign * (P["sb_gap"] / 2 + gb_ / 2)
            for z0, z1 in ((0.0, cut), (cut, Hf)):
                M.box("strongbacks", "Wall form strongback %s, one of a pair" % P["sb"], "IFCMEMBER", "MEMBER", W(ss, ysb, z0), W(ss, ysb, z1),
                      gd_, gb_, N, ff)

    # ---------------- back (fill side, battered) face: outward is +y
    fb = FACE["back"]
    def bk(s):
        b = site.batter(s)
        q = math.sqrt(1 + b * b)
        return b, q, V(0, -b, 1) / q, V(0, 1, b) / q            # batter, secant, up-slope unit, outward unit
    def lam_neck(s):
        b, q, u, o = bk(s)
        return (site.tow(s) - site.NECK_DROP) * q
    dn = site.NECK_DROP - site.CORB_DROP; dyc = site.CORB_Y - site.NECK_Y
    cl = math.hypot(dyc, dn)                                    # length of the 45 degree chamfer under the corbel
    dv = np.array([dyc, dn]) / cl; nv = np.array([dv[1], -dv[0]])   # along the chamfer; outward and down
    t0 = ply * math.sqrt(2.0)                                   # soffit strip starts at the outer face of the main sheathing
    h_side = site.CORB_DROP + 0.15                              # corbel side strip, to 150 mm above top of wall
    nb = P["back_sheet_rows"]                  # full sheets up the battered face, under the top strip
    for c in range(P["sheets_along"]):
        s0 = c * P["sheet_w"]; s1 = s0 + P["sheet_w"]; sm = (s0 + s1) / 2
        b, q, u, o = bk(sm)
        fp = lambda s, lam: W(s, site.B0, 0) + lam * u
        for r in range(nb):
            l0, l1 = r * P["sheet_h"], (r + 1) * P["sheet_h"]
            M.box("sheathing", "Wall form sheathing %s Plyform" % PLY, "IFCPLATE", "SHEET", fp(s0, (l0 + l1) / 2) + ply / 2 * o,
                  fp(s1, (l0 + l1) / 2) + ply / 2 * o, ply, l1 - l0, o, fb + ", battered")
        # top strip: ripped on a taper so that its top edge follows the underside of the corbel
        ln = lambda s: (site.tow(s) - site.NECK_DROP) * q
        M.prism("sheathing", "Wall form sheathing %s Plyform, top strip ripped to the corbel" % PLY, "IFCPLATE", "SHEET",
                [fp(s0, nb * P["sheet_h"]), fp(s1, nb * P["sheet_h"]), fp(s1, ln(s1)), fp(s0, ln(s0))], ply * o, fb + ", battered")
        # corbel: 45 degree soffit strip and vertical side strip, both parallel to the top-of-wall grade
        def soffit(s):
            cc = np.array([site.NECK_Y, site.tow(s) - site.NECK_DROP]) + dv * (t0 + cl) / 2 + nv * ply / 2
            return W(s, cc[0], cc[1])
        M.box("sheathing", "Wall form corbel soffit sheathing %s Plyform" % PLY, "IFCPLATE", "SHEET", soffit(s0), soffit(s1), ply, cl - t0,
              V(0, nv[0], nv[1]), fb + ", corbel")
        side = lambda s: W(s, site.CORB_Y + ply / 2, site.tow(s) - site.CORB_DROP + h_side / 2)
        M.box("sheathing", "Wall form corbel side sheathing %s Plyform" % PLY, "IFCPLATE", "SHEET", side(s0), side(s1), ply, h_side, N,
              fb + ", corbel")
    for i, s in enumerate(stud_s):
        b, q, u, o = bk(s)
        cut = 16 * FT if i % 2 == 0 else 10 * FT
        base = W(s, site.B0, 0) + (ply + sd_ / 2) * o
        for l0, l1 in ((plate_t * q, cut), (cut, lam_neck(s) - 0.010)):
            M.box("studs", "Wall form stud %s" % P["stud"], "IFCMEMBER", "STUD", base + l0 * u, base + l1 * u, sd_, sb_, o, fb + ", battered")
    b0, q0, u0, o0 = bk(Lu / 2)
    for a0, a1 in pieces3:
        M.box("studs", "Wall form sole plate %s" % P["stud"], "IFCMEMBER", "PLATE", W(a0, site.B0 + ply + sd_ / 2, plate_t / 2),
              W(a1, site.B0 + ply + sd_ / 2, plate_t / 2), sd_, plate_t, N, fb)
    cw = ply + sd_ + wd_ / 2
    for k, z in enumerate(rows[:n_tie]):
        for sign, pcs in ((+1, pieces3), (-1, pieces4)):
            for a0, a1 in pcs:
                def wp(s):
                    # pair centred on the horizontal tie at mid-depth of the waler
                    b, q, u, o = bk(s)
                    return W(s, site.B0, 0) + (z * q - cw * b + sign * (P["waler_gap"] / 2 + wb_ / 2)) * u + cw * o
                M.box("walers", "Wall form waler %s, one of a pair" % P["waler"], "IFCMEMBER", "MEMBER", wp(a0), wp(a1), wd_, wb_, o0,
                      fb + ", row %d" % (k + 1))
    for m, s in enumerate(sb_s):
        b, q, u, o = bk(s)
        for sign, cut in ((+1, 16 * FT), (-1, 12 * FT)):
            base = W(s + sign * (P["sb_gap"] / 2 + gb_ / 2), site.B0, 0) + (tf + gd_ / 2) * o
            for l0, l1 in ((0.0, cut), (cut, Hf * q)):
                M.box("strongbacks", "Wall form strongback %s, one of a pair" % P["sb"], "IFCMEMBER", "MEMBER", base + l0 * u, base + l1 * u,
                      gd_, gb_, o, fb + ", battered")
    # corbel side-form cleats (between studs, clear of the ties) and spreaders across the top of the form
    for j in range(int(round(Lu / P["tie_s"]))):         # cleats midway between studs, one per tie column
        s = P["stud_s"] / 2 + P["tie_s"] * j
        yc = site.CORB_Y + ply + c24[1] / 2
        M.box("studs", "Wall form corbel cleat 2x4", "IFCMEMBER", "STUD", W(s, yc, site.tow(s) - site.NECK_DROP), W(s, yc, Hf),
              c24[1], c24[0], N, fb + ", corbel")
    for j in range(int(round(Lu / (2 * P["tie_s"])))):   # spreaders at every second cleat
        s = P["stud_s"] / 2 + 2 * P["tie_s"] * j + c24[0] / 2 + c24[1] / 2 + 0.002
        z = Hf + c24[0] / 2
        M.box("studs", "Wall form top spreader 2x4", "IFCMEMBER", "MEMBER", W(s, -(ply + sd_), z),
              W(s, site.CORB_Y + ply + c24[1], z), c24[1], c24[0], T, "across the top of the form")

    # ---------------- ties and hold-downs
    rod = P["tie_rod"]
    for k, z in enumerate(rows[:n_tie]):
        for s in tie_cols:
            b, q, u, o = bk(s)
            yb_out = site.B0 - b * z + tf * q
            M.box("ties", "Wall form tie %s rod" % ROD, "IFCMEMBER", "TIEBAR", W(s, -(tf + 0.05), z), W(s, yb_out + 0.05, z), rod, rod, T,
                  "through both faces, row %d" % (k + 1), shape="circle")
    zt = rows[0] + P["waler_gap"] / 2 + wb_ + 0.04
    for j in range(int(round(Lu / P["hd_s"]))):
        s = P["tie_s"] + P["hd_s"] * j
        M.box("ties", "Wall form hold-down %s rod" % ROD, "IFCMEMBER", "TIEBAR", W(s, -(tf + 0.03), -0.10), W(s, -(tf + 0.03), zt), rod, rod, T,
              ff + ", bottom waler to footing", shape="circle")
        b, q, u, o = bk(s)
        yb = site.B0 - b * zt + tf * q + 0.03
        M.box("ties", "Wall form hold-down %s rod" % ROD, "IFCMEMBER", "TIEBAR", W(s, yb, -0.10), W(s, yb, zt), rod, rod, T,
              fb + ", bottom waler to footing", shape="circle")

    # ---------------- kickers, lacing, pads, stakes
    pad_t, pad_w = SZ[P["pad"]]
    info = []
    def kicker_set(face, s, head_u, foot_u, head_l, foot_l, away):
        """head/foot are (y, z). away = +1/-1: direction of y away from the wall."""
        res = {}
        for lvl, head, foot, Lp in (("upper", head_u, foot_u, P["pad_len_upper"]), ("lower", head_l, foot_l, P["pad_len_lower"])):
            a, b_ = W(s, head[0], head[1]), W(s, foot[0], foot[1])
            e = M.box("kickers", "Wall form kicker %s, %s" % (P["kicker"], lvl), "IFCMEMBER", "BRACE", a, b_, kk, kk, T, face)
            ax = e["ax"]
            c = b_ + ax * pad_t / 2
            M.box("kickers", "Wall form kicker pad %s" % P["pad"], "IFCMEMBER", "USERDEFINED", c - T * Lp / 2, c + T * Lp / 2, pad_t, pad_w, ax,
                  face + ", set square to the kicker", tag="SILL PAD")
            for ds in (-Lp / 4, Lp / 4):
                yb_ = foot[0] + away * (pad_t * abs(ax @ N) + pad_w / 2 * abs(ax[2]) + 0.02 + c24[1] / 2)
                zg = site.ground(s + ds, yb_)
                zg = foot[1] if zg is None else zg
                M.box("kickers", "Wall form stake 2x4", "IFCMEMBER", "USERDEFINED", W(s + ds, yb_, zg + 0.20), W(s + ds, yb_, zg - 0.70),
                      c24[1], c24[0], T, face + ", behind the pad", tag="STAKE")
            res[lvl] = (a, b_, ax, e["L"])
        (au, bu, axu, Lup), (al, bl, axl, Llo) = res["upper"], res["lower"]
        mid = (au + bu) / 2
        # vertical web: a 2x6 each side of the kickers, from the upper kicker's mid-length down to the lower kicker
        ym = (mid - site.O) @ N
        tpar = (ym - (al - site.O) @ N) / (axl @ N)
        zl = (al + tpar * axl)[2] - site.O[2]
        zm = mid[2] - site.O[2]
        sm_ = (mid - site.O) @ T
        for sign in (+1, -1):
            ss = sm_ + sign * (kk / 2 + c26[0] / 2)
            M.box("kickers", "Wall form kicker lacing 2x6, web", "IFCMEMBER", "BRACE", W(ss, ym, zl - 0.15), W(ss, ym, zm + 0.15),
                  c26[1], c26[0], N, face + ", upper kicker mid-length to lower kicker")
        info.append(dict(face=face, s=s, Lup=Lup, Llo=Llo, thu=math.degrees(math.asin(abs(axu[2]))), thl=math.degrees(math.asin(abs(axl[2]))),
                         web=zm - zl + 0.30))
        return au, bu, axu

    G = P["geom"]
    uppers = {"front": [], "back": []}
    def back_head(s, h):
        b, q, u, o = bk(s)
        p = W(s, site.B0, 0) + h * q * u + (tf + gd_ / 2) * o
        return np.array([(p - site.O) @ N, p[2] - site.O[2]])
    def back_foot_upper(s):
        hu = back_head(s, P["h2"])
        y0, y1 = SITE["slope_sample_y"]
        slope = (site.ground(s, y1) - site.ground(s, y0)) / (y1 - y0)
        phi = math.pi / 2 - math.atan(slope)                         # kicker square to the slope
        lo, hi = 2.0, 10.0
        for _ in range(60):
            L = (lo + hi) / 2
            if hu[1] - L * math.sin(phi) > site.ground(s, hu[0] + L * math.cos(phi)):
                lo = L
            else:
                hi = L
        return np.array([hu[0] + lo * math.cos(phi), hu[1] - lo * math.sin(phi)])
    ends = (sb_s[0], sb_s[-1])
    lin = lambda s, p0, p1: p0 + (p1 - p0) * (s - ends[0]) / (ends[1] - ends[0])
    fu_y, fl_y, bl_y = G["f_foot_u"][0], G["f_foot_l"][0], G["b_foot_l"][0]
    feet = {     # feet found at the two end strongbacks; those between lie on the straight line through them
        "fu": [np.array([fu_y, site.ground(e_, fu_y)]) for e_ in ends], "fl": [np.array([fl_y, site.ground(e_, fl_y)]) for e_ in ends],
        "bu": [back_foot_upper(e_) for e_ in ends], "bl": [np.array([bl_y, site.ground(e_, bl_y)]) for e_ in ends],
    }
    dev = 0.0
    for m, s in enumerate(sb_s):
        ft = {k: lin(s, v[0], v[1]) for k, v in feet.items()}
        dev = max([dev] + [abs(v[1] - site.ground(s, v[0])) for v in ft.values()])
        # front: feet on the excavated bench
        r = kicker_set(ff, s, (-(tf + gd_ / 2), P["h2"]), ft["fu"], (-(tf + gd_ / 2), P["h1"]), ft["fl"], -1)
        uppers["front"].append(r)
        # back: feet on the cut slope behind the heel
        r = kicker_set(fb, s, back_head(s, P["h2"]), ft["bu"], back_head(s, P["h1"]), ft["bl"], +1)
        uppers["back"].append(r)
    # lacing runner along each line of upper kickers, 0.30 m above mid-length, and sway braces in the end bays
    for face, lst in uppers.items():
        pts = []
        nk = len(lst)
        Lmid = np.linalg.norm(lst[nk // 2][1] - lst[nk // 2][0])
        frac = 0.5 - 0.30 / Lmid
        for (a, b_, ax) in lst:
            perp = np.cross(T, ax); perp = perp if perp[2] > 0 else -perp     # upward normal of the kicker
            L = np.linalg.norm(b_ - a)
            pts.append((a + ax * L * frac + perp * (kk / 2 + c26[0] / 2 + 0.002), ax, perp, a, b_))
        for i0, i1 in ((i, i + 2) for i in range(0, nk - 1, 2)):
            pa, pb = pts[i0][0], pts[i1][0]
            sa, sb2 = (pa - site.O) @ T, (pb - site.O) @ T
            a0 = 0.0 if i0 == 0 else sa
            a1 = Lu if i1 == nk - 1 else sb2
            M.box("kickers", "Wall form kicker lacing 2x6, runner", "IFCMEMBER", "BRACE", pa + (pb - pa) * (a0 - sa) / (sb2 - sa),
                  pa + (pb - pa) * (a1 - sa) / (sb2 - sa), c26[1], c26[0], pts[nk // 2][1], FACE[face] + ", along the upper kickers at mid-length")
        for i0, i1 in ((0, 1), (nk - 1, nk - 2)):
            (_, ax0, perp0, a_0, b_0), (_, ax1, perp1, a_1, b_1) = pts[i0], pts[i1]
            q0 = b_0 + (a_0 - b_0) * 0.22 - perp0 * (kk / 2 + c26[0] / 2 + 0.002)
            q1 = b_1 + (a_1 - b_1) * 0.72 - perp1 * (kk / 2 + c26[0] / 2 + 0.002)
            M.box("kickers", "Wall form kicker lacing 2x6, sway brace", "IFCMEMBER", "BRACE", q0, q1, c26[0], c26[1], perp0,
                  FACE[face] + ", under the upper kickers, end bay")
    return M, dict(Lu=Lu, Hf=Hf, rows=rows, tie_cols=tie_cols, stud_s=stud_s, sb_s=sb_s, tf=tf, kick=info, foot_dev=dev)


# ------------------------------------------------------------------ IFC text
_B64 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
_NS = uuid.UUID("6f2a3c1e-7b54-4d0a-9c1b-52a1f0e3d9a7")
def guid(key):
    n = uuid.uuid5(_NS, key).int
    return "".join(_B64[(n >> sh) & 63] for sh in range(126, -1, -6))

def f(x):
    x = float(x)
    if abs(x) < 5e-7:
        return "0."
    s = ("%.6f" % x).rstrip("0")
    return s if not s.endswith(".") else s

def pt(v):
    return "(" + ",".join(f(c) for c in v) + ")"

GROUPS = {   # style name, material, colour of each kind of component
    "sheathing":   ("Sheathing", "ply", (0.86, 0.74, 0.47)),
    "studs":       ("Studs and plates", "dfl", (0.76, 0.60, 0.38)),
    "walers":      ("Walers", "dfl", (0.63, 0.46, 0.27)),
    "ties":        ("Form ties and hold-downs", "steel", (0.35, 0.38, 0.42)),
    "strongbacks": ("Strongbacks", "dfl", (0.48, 0.34, 0.20)),
    "kickers":     ("Kickers", "dfl", (0.85, 0.42, 0.13)),
    "context":     ("Context copy", "conc", (0.72, 0.73, 0.74)),
}
# The spatial structure is the Work area (skill ifc-element-naming, rules 4 and 5): a storey for each face of the wall,
# a sub-storey for each placement, each named for its place. The kind of component is its class, not a storey.
FACE_STOREY = {"front": LAB.get("front_face_storey", "Front face"), "back": LAB.get("back_face_storey", "Back face")}
PLACEMENT_STOREY = LAB.get("placement_storey", "Placement 1")
WITH_FRONT = ("Wall form tie", "Wall form top spreader")   # set with the front face, which closes the wall

def face_of(site, el):
    """The face an element belongs to: behind the front face line (y > 0) is the back face; ties and top spreaders go with the front."""
    if el["name"].startswith(WITH_FRONT):
        return "front"
    mid = el["a"] + el["ax"] * el["L"] / 2
    return "back" if (mid - site.O) @ site.N > 0 else "front"
MATERIALS = LAB["materials"]


def write_ifc(path, site, M, meta, psets, crs):
    L = []
    n = [0]
    def e(txt):
        n[0] += 1
        L.append("#%d=%s;" % (n[0], txt))
        return "#%d" % n[0]
    now = datetime.datetime.strptime(PRJ["date"], "%Y-%m-%dT%H:%M:%S")
    ts = int(now.replace(tzinfo=datetime.timezone.utc).timestamp())
    person = e("IFCPERSON($,'unknown','user',$,$,$,$,$)")
    org = e("IFCORGANIZATION($,'unknown','organization',$,$)")
    po = e("IFCPERSONANDORGANIZATION(%s,%s,$)" % (person, org))
    app = e("IFCAPPLICATION(%s,'0.1','%s','%s')" % (org, LAB["application"], LAB["application_id"]))
    oh = e("IFCOWNERHISTORY(%s,%s,$,.ADDED.,%d,$,$,%d)" % (po, app, ts, ts))
    u1 = e("IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.)")
    u2 = e("IFCSIUNIT(*,.PLANEANGLEUNIT.,$,.RADIAN.)")
    ua = e("IFCUNITASSIGNMENT((%s,%s))" % (u1, u2))
    o3 = e("IFCCARTESIANPOINT((0.,0.,0.))")
    dz = e("IFCDIRECTION((0.,0.,1.))")
    dx = e("IFCDIRECTION((1.,0.,0.))")
    wcs = e("IFCAXIS2PLACEMENT3D(%s,%s,%s)" % (o3, dz, dx))
    north = e("IFCDIRECTION((0.,1.))")
    ctx = e("IFCGEOMETRICREPRESENTATIONCONTEXT($,'Model',3,1.E-06,%s,%s)" % (wcs, north))
    body = e("IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Body','Model',*,*,*,*,%s,$,.MODEL_VIEW.,$)" % ctx)
    proj = e("IFCPROJECT('%s',%s,'%s','%s',$,$,$,(%s),%s)"
             % (guid("project"), oh, LAB["ifc_project"], LAB["ifc_project_description"].format(src=SRC_FILE), ctx, ua))
    # same map conversion as the source model, so the two files share one frame in a viewer that reads it
    mc = [a for t_, a in crs.values() if t_ == "IFCMAPCONVERSION"][0].split(",", 2)[2]
    crs_e = e("IFCPROJECTEDCRS('WKT',$,$,$,$,$,$)")
    e("IFCMAPCONVERSION(%s,%s,%s)" % (ctx, crs_e, mc))
    def placement(rel):
        return e("IFCLOCALPLACEMENT(%s,%s)" % (rel, wcs))
    p_site = placement("$")
    site_e = e("IFCSITE('%s',%s,'Site','',$,%s,$,'',.ELEMENT.,$,$,$,$,$)" % (guid("site"), oh, p_site))
    p_bld = placement(p_site)
    bld = e("IFCBUILDING('%s',%s,'%s','%s',$,%s,$,'',.ELEMENT.,$,$,$)"
            % (guid("building"), oh, LAB["building"], LAB["building_description"].format(Lu=meta["Lu"]), p_bld))
    e("IFCRELAGGREGATES('%s',%s,$,$,%s,(%s))" % (guid("agg-proj"), oh, proj, site_e))
    e("IFCRELAGGREGATES('%s',%s,$,$,%s,(%s))" % (guid("agg-site"), oh, site_e, bld))
    faces, placements, st_pl = {}, {}, {}
    for key in ("back", "front"):
        p_face = placement(p_bld)
        faces[key] = e("IFCBUILDINGSTOREY('%s',%s,'%s','',$,%s,$,'',.ELEMENT.,0.)" % (guid("storey-" + key), oh, FACE_STOREY[key], p_face))
        st_pl[key] = placement(p_face)
        placements[key] = e("IFCBUILDINGSTOREY('%s',%s,'%s','',$,%s,$,'',.PARTIAL.,0.)" % (guid("storey-" + key + "-placement"), oh, PLACEMENT_STOREY, st_pl[key]))
        e("IFCRELAGGREGATES('%s',%s,$,$,%s,(%s))" % (guid("agg-" + key), oh, faces[key], placements[key]))
    e("IFCRELAGGREGATES('%s',%s,$,$,%s,(%s))" % (guid("agg-bld"), oh, bld, ",".join(faces.values())))
    styles = {}
    for key, (nm, mat, col) in GROUPS.items():
        c = e("IFCCOLOURRGB($,%s,%s,%s)" % (f(col[0]), f(col[1]), f(col[2])))
        sh = e("IFCSURFACESTYLESHADING(%s,0.)" % c)
        styles[key] = e("IFCSURFACESTYLE('%s',.BOTH.,(%s))" % (nm, sh))
    mats = {k: e("IFCMATERIAL('%s',$,$)" % v) for k, v in MATERIALS.items()}
    o2 = e("IFCCARTESIANPOINT((0.,0.))")
    pos2 = e("IFCAXIS2PLACEMENT2D(%s,$)" % o2)
    profiles = {}
    def profile(shape, xd, yd):
        key = (shape, round(xd, 6), round(yd, 6))
        if key not in profiles:
            if shape == "circle":
                profiles[key] = e("IFCCIRCLEPROFILEDEF(.AREA.,$,%s,%s)" % (pos2, f(xd / 2)))
            else:
                profiles[key] = e("IFCRECTANGLEPROFILEDEF(.AREA.,$,%s,%s,%s)" % (pos2, f(xd), f(yd)))
        return profiles[key]
    by_group, by_pset, by_face = {}, {}, {}
    for i, el in enumerate(M.el):
        if el["shape"] == "poly":
            pp = [e("IFCCARTESIANPOINT(%s)" % pt(q_)) for q_ in el["poly"]]
            pl_ = e("IFCPOLYLINE((%s))" % ",".join(pp + pp[:1]))
            prof = e("IFCARBITRARYCLOSEDPROFILEDEF(.AREA.,$,%s)" % pl_)
        else:
            prof = profile(el["shape"], el["xdim"], el["ydim"])
        p = e("IFCCARTESIANPOINT(%s)" % pt(el["a"]))
        a = e("IFCDIRECTION(%s)" % pt(el["ax"]))
        r = e("IFCDIRECTION(%s)" % pt(el["xd"]))
        ap = e("IFCAXIS2PLACEMENT3D(%s,%s,%s)" % (p, a, r))
        face = face_of(site, el)
        lp = e("IFCLOCALPLACEMENT(%s,%s)" % (st_pl[face], ap))
        sol = e("IFCEXTRUDEDAREASOLID(%s,%s,%s,%s)" % (prof, wcs, dz, f(el["L"])))
        e("IFCSTYLEDITEM(%s,(%s),$)" % (sol, styles[el["group"]]))
        rep = e("IFCSHAPEREPRESENTATION(%s,'Body','SweptSolid',(%s))" % (body, sol))
        pds = e("IFCPRODUCTDEFINITIONSHAPE($,$,(%s))" % rep)
        desc = "'%s'" % el["desc"] if el["desc"] else "$"
        ot = "'%s'" % el["tag"] if el["tag"] else "$"
        ptype = "." + el["ptype"] + "."
        ent = e("%s('%s',%s,'%s',%s,%s,%s,%s,$,%s)" % (el["cls"], guid("el-%d-%s" % (i, el["name"])), oh, el["name"], desc, ot, lp, pds, ptype))
        el["id"] = ent
        by_group.setdefault(el["group"], []).append(ent)
        by_face.setdefault(face, []).append(ent)
        by_pset.setdefault(pset_key(el), []).append(ent)
    # context: stem (lofted between the unit's end sections) and footing (slab + key)
    ctx_ids = []
    Lu = meta["Lu"]
    def stem_sec(s):
        tw = site.tow(s)
        return [(0, 0), (0, tw), (site.CORB_Y, tw), (site.CORB_Y, tw - site.CORB_DROP), (site.NECK_Y, tw - site.NECK_DROP), (site.B0, 0)]
    pts = [site.W(0, y, z) for y, z in stem_sec(0)] + [site.W(Lu, y, z) for y, z in stem_sec(Lu)]
    faces = [(5, 6, 1), (5, 1, 2), (5, 2, 3), (5, 3, 4), (11, 7, 12), (11, 8, 7), (11, 9, 8), (11, 10, 9)]
    for i in range(6):
        j = (i + 1) % 6
        faces += [(i + 1, j + 1, j + 7), (i + 1, j + 7, i + 7)]
    pl = e("IFCCARTESIANPOINTLIST3D((%s))" % ",".join(pt(p) for p in pts))
    fids = [e("IFCINDEXEDPOLYGONALFACE((%d,%d,%d))" % fc) for fc in faces]
    fs = e("IFCPOLYGONALFACESET(%s,.T.,(%s),$)" % (pl, ",".join(fids)))
    e("IFCSTYLEDITEM(%s,(%s),$)" % (fs, styles["context"]))
    rep = e("IFCSHAPEREPRESENTATION(%s,'Body','Tessellation',(%s))" % (body, fs))
    pds = e("IFCPRODUCTDEFINITIONSHAPE($,$,(%s))" % rep)
    lp = placement(p_bld)
    ctx_ids.append(e("IFCWALL('%s',%s,'%s','Copied from %s, element %s',$,%s,%s,$,.RETAININGWALL.)"
                     % (guid("ctx-stem"), oh, LAB["context_stem"], SRC_FILE, site.prods[STEM_ID]["guid"], lp, pds)))
    sols = []
    for (y0, y1, z0, z1) in ((site.TOE, site.HEEL, site.FT_BOT, 0.0), (site.KEY_Y0, site.KEY_Y1, site.KEY_BOT, site.FT_BOT)):
        prof = profile("rect", y1 - y0, z1 - z0)
        p = e("IFCCARTESIANPOINT(%s)" % pt(site.W(0, (y0 + y1) / 2, (z0 + z1) / 2)))
        a = e("IFCDIRECTION(%s)" % pt(site.T)); r = e("IFCDIRECTION(%s)" % pt(site.N))
        ap = e("IFCAXIS2PLACEMENT3D(%s,%s,%s)" % (p, a, r))
        sol = e("IFCEXTRUDEDAREASOLID(%s,%s,%s,%s)" % (prof, ap, dz, f(Lu)))
        e("IFCSTYLEDITEM(%s,(%s),$)" % (sol, styles["context"]))
        sols.append(sol)
    rep = e("IFCSHAPEREPRESENTATION(%s,'Body','SweptSolid',(%s))" % (body, ",".join(sols)))
    pds = e("IFCPRODUCTDEFINITIONSHAPE($,$,(%s))" % rep)
    lp = placement(p_bld)
    ctx_ids.append(e("IFCFOOTING('%s',%s,'%s','Copied from %s, element %s',$,%s,%s,$,.STRIP_FOOTING.)"
                     % (guid("ctx-footing"), oh, LAB["context_footing"], SRC_FILE, site.prods[FOOT_ID]["guid"], lp, pds)))
    by_group["context"] = ctx_ids
    for key, ids in by_face.items():
        e("IFCRELCONTAINEDINSPATIALSTRUCTURE('%s',%s,$,$,(%s),%s)" % (guid("cont-" + key), oh, ",".join(ids), placements[key]))
    # the context copy is the wall itself, so it sits in the wall's building, not in a face
    e("IFCRELCONTAINEDINSPATIALSTRUCTURE('%s',%s,$,$,(%s),%s)" % (guid("cont-context"), oh, ",".join(ctx_ids), bld))
    for key, ids in by_group.items():
        e("IFCRELASSOCIATESMATERIAL('%s',%s,$,$,(%s),%s)" % (guid("mat-" + key), oh, ",".join(ids), mats[GROUPS[key][1]]))
    for key, ids in by_pset.items():
        props = []
        for nm, val in psets[key]:
            if isinstance(val, float):
                props.append(e("IFCPROPERTYSINGLEVALUE('%s',$,IFCREAL(%s),$)" % (nm, f(val))))
            else:
                props.append(e("IFCPROPERTYSINGLEVALUE('%s',$,IFCLABEL('%s'),$)" % (nm, val)))
        ps = e("IFCPROPERTYSET('%s',%s,'%s',$,(%s))" % (guid("pset-" + key), oh, LAB["pset"], ",".join(props)))
        e("IFCRELDEFINESBYPROPERTIES('%s',%s,$,$,(%s),%s)" % (guid("rel-pset-" + key), oh, ",".join(ids), ps))
    head = ["ISO-10303-21;", "HEADER;", "FILE_DESCRIPTION(('ViewDefinition [DesignTransferView_V1.0]'),'2;1');",
            "FILE_NAME('%s','%s',(''),(''),'','%s','');" % (path.replace("\\", "/").split("/")[-1], now.strftime("%Y-%m-%dT%H:%M:%S"), LAB["file_name_system"]),
            "FILE_SCHEMA(('IFC4X3_ADD2'));", "ENDSEC;", "DATA;"]
    with open(path, "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(head + L + ["ENDSEC;", "END-ISO-10303-21;"]) + "\n")
    return n[0]


def _keys():
    return ("sheathing", "stud " + P["stud"], "sole plate", "waler", "tie %.0f" % (P["tie_rod"] * 1000), "hold-down", "strongback",
            "kicker %s, upper" % P["kicker"], "kicker %s, lower" % P["kicker"], "kicker pad", "stake", "lacing", "corbel cleat",
            "top spreader")


def pset_key(el):
    nm = el["name"]
    for key in _keys():
        if key in nm:
            return key
    raise KeyError(nm)


def psets_from_design(d):
    """Property set values per component, from the design check (governing demand/capacity ratio of each)."""
    def gov(group):
        best, second = (0.0, ""), 0.0
        for r in d["rows"]:
            if r["group"].startswith(group):
                if r["r_p"] > best[0]:
                    best = (r["r_p"], "%s (%s)" % (r["item"], r["basis"]))
                if r["r_l"] is not None:
                    second = max(second, r["r_l"])
        return best, second
    common = [("Status", "Preliminary design for teaching. Not checked or sealed by a registered engineer."),
              ("CalcNote", PRJ["output_dir"] + "/README.md"), ("DesignPressure", "%.0f kPa fresh concrete, ACI 347R-14" % d["p"]),
              ("DesignWind", "%.2f kPa on the form face, either direction (assumed)" % P["wind"])]
    def mk(component, size, material, spacing, group=None):
        out = [("Component", component), ("Size", size), ("Material", material), ("Spacing", spacing)]
        if group:
            (ratio, basis), second = gov(group)
            out += [("DemandCapacityRatio", float(round(ratio, 2))), ("GoverningCheck", basis)]
            if second:
                out += [("OlderCaltransStressRatio", float(round(second, 2)))]
        return out + common
    dfl = MATERIALS["dfl"]
    sz = lambda n: "%s (%.0f x %.0f mm)" % (n, D.SEC[n]["b"], D.SEC[n]["d"])
    mm = lambda x: "%.0f mm" % (x * 1000)
    m2 = lambda x: "%.2f m" % x
    k = _keys()
    return {
        k[0]: mk("Sheathing", "%s x %.2f x %.2f m, face grain across the studs" % (LAB["ply_size"], P["sheet_h"], P["sheet_w"]), MATERIALS["ply"],
                 "studs at " + mm(P["stud_s"]), "Sheathing"),
        k[1]: mk("Stud", sz(P["stud"]), dfl, mm(P["stud_s"]) + " on centre", "Stud"),
        k[2]: mk("Sole plate", sz(P["stud"]) + " laid flat", dfl, "continuous, anchored to the footing"),
        k[3]: mk("Waler, double", "2 - %s, %s apart" % (sz(P["waler"]), mm(P["waler_gap"])), dfl,
                 "%s on centre, first row %s above the footing" % (mm(P["waler_s"]), mm(P["waler_first"])), "Waler"),
        k[4]: mk("Form tie", "threaded rod system, safe working load at least %.0f kN" % P["tie_swl"], MATERIALS["steel"],
                 "%s x %s" % (mm(P["waler_s"]), mm(P["tie_s"])), "Form tie"),
        k[5]: mk("Hold-down", "threaded rod to an anchor in the footing, safe working load at least %.0f kN" % P["hd_swl"], MATERIALS["steel"],
                 m2(P["hd_s"]) + " on centre, each face", "Hold-down"),
        k[6]: mk("Strongback, double", "2 - %s, %s apart" % (sz(P["sb"]), mm(P["sb_gap"])), dfl, m2(P["sb_s"]) + " on centre", "Strongback"),
        k[7]: mk("Kicker, upper", sz(P["kicker"]), dfl, "%s on centre, head %s above the footing" % (m2(P["sb_s"]), m2(P["h2"])), "Kicker " + P["kicker"]),
        k[8]: mk("Kicker, lower", sz(P["kicker"]), dfl, "%s on centre, head %s above the footing" % (m2(P["sb_s"]), m2(P["h1"])), "Kicker " + P["kicker"]),
        k[9]: mk("Kicker pad", "%s, %s long (upper) or %s long (lower)" % (sz(P["pad"]), m2(P["pad_len_upper"]), m2(P["pad_len_lower"])), dfl,
                 "one under each kicker", "Kicker pad"),
        k[10]: mk("Stake", sz("2x4") + " x 0.9 m", dfl, "two behind each pad"),
        k[11]: mk("Kicker lacing", sz("2x6"), dfl, "web each side at mid-length, runner and end-bay sway braces"),
        k[12]: mk("Corbel side-form cleat", sz("2x4"), dfl, mm(P["tie_s"]) + " on centre"),
        k[13]: mk("Top spreader", sz("2x4"), dfl, m2(2 * P["tie_s"]) + " on centre"),
    }


def run(cache, out_ifc, out_pkl=None, quiet=False):
    prods, crs = g.load(cache)
    site = Site(prods)
    Lu = P["sheets_along"] * P["sheet_w"]
    # feed the real ground into the design geometry (mid unit)
    sm = Lu / 2
    bench = float(np.mean([site.ground(sm, y) for y in (SITE["foot_front_upper_y"], SITE["foot_front_lower_y"])]))
    y0, y1 = SITE["slope_sample_y"]
    m = float((site.ground(sm, y1) - site.ground(sm, y0)) / (y1 - y0))
    P["batter"] = round(site.batter(sm), 4)
    P["geom"] = D.geometry(P, SITE, bench=bench, slope=(y0, float(site.ground(sm, y0)), m))
    M, meta = build(site)
    d = D.design(P)
    n = write_ifc(out_ifc, site, M, meta, psets_from_design(d), crs)
    if not quiet:
        print("origin", site.O, "T", site.T[:2], "N", site.N[:2], "frame resid", site.frame_resid)
        print(f"B0={site.B0:.4f} corbel y={site.CORB_Y:.4f} drop={site.CORB_DROP:.4f} neck y={site.NECK_Y:.4f} drop={site.NECK_DROP:.4f} spread={site.spread:.5f}")
        print(f"footing toe={site.TOE:.3f} heel={site.HEEL:.3f} bottom={site.FT_BOT:.3f} key {site.KEY_Y0:.3f}..{site.KEY_Y1:.3f} bottom {site.KEY_BOT:.3f}")
        print(f"TOW at unit ends: {site.tow(0):.3f}, {site.tow(Lu):.3f}; batter {site.batter(0):.5f}, {site.batter(Lu):.5f}; bench {bench:.3f}; slope {m:.3f}")
        print("elements", len(M.el), "entities", n, "| kicker feet vs sampled ground, max %.0f mm" % (meta["foot_dev"] * 1000))
        from collections import Counter
        for (grp, nm), c in sorted(Counter((e["group"], e["name"]) for e in M.el).items()):
            print(f"  {grp:<12} {c:5d}  {nm}")
        for face in FACE.values():
            kf = [k for k in meta["kick"] if k["face"] == face]
            print(face, "upper L %.2f..%.2f m at %.1f..%.1f deg; lower L %.2f..%.2f m at %.1f..%.1f deg; web %.2f..%.2f m" % (
                min(k["Lup"] for k in kf), max(k["Lup"] for k in kf), min(k["thu"] for k in kf), max(k["thu"] for k in kf),
                min(k["Llo"] for k in kf), max(k["Llo"] for k in kf), min(k["thl"] for k in kf), max(k["thl"] for k in kf),
                min(k["web"] for k in kf), max(k["web"] for k in kf)))
    out = dict(el=M.el, meta=meta, design=d, P=P,
               site=dict(O=site.O, T=site.T, N=site.N, B0=site.B0, CORB_Y=site.CORB_Y, CORB_DROP=site.CORB_DROP, NECK_Y=site.NECK_Y,
                         NECK_DROP=site.NECK_DROP, TOE=site.TOE, HEEL=site.HEEL, FT_BOT=site.FT_BOT, KEY_Y0=site.KEY_Y0,
                         KEY_Y1=site.KEY_Y1, KEY_BOT=site.KEY_BOT, tow0=site.tow(0), tow1=site.tow(Lu), st_s=site.st_s, st_tow=site.st_tow,
                         bench=bench, slope=m, ground={(round(s_, 2), y_): site.ground(s_, y_) for s_ in (0.11, Lu / 2, Lu - 0.11)
                                                       for y_ in np.round(np.arange(-11, 11.01, 0.25), 2)}))
    if out_pkl:
        pickle.dump(out, open(out_pkl, "wb"))
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
