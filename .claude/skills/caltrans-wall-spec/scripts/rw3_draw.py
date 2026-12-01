"""Figures from the generated form components.

    python -I rw3_draw.py elements.pkl CACHE.pkl OUT_section.png OUT_3d.png

1. Typical section at a strongback, with a detail of the form build-up, the design pressure and
   the demand/capacity ratios. Drawn from the same element list that is written to the IFC.
2. Two rendered views of the whole pour unit on the wall (own z-buffer renderer; matplotlib's 3D
   axes cannot hide surfaces correctly).
"""
import sys, math, pickle, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from scipy.spatial import ConvexHull

d = pickle.load(open(sys.argv[1], "rb"))
el, site, meta, des, P = d["el"], d["site"], d["meta"], d["design"], d["P"]
O, T, N = site["O"], site["T"], site["N"]
Lu, Hf = meta["Lu"], meta["Hf"]

INK, INK2, MUTED, GRID, BASE, SURF = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
BLUE = "#2a78d6"
COL = {"sheathing": "#e2c27a", "studs": "#c79a62", "walers": "#9e7446", "strongbacks": "#74522f", "kickers": "#d96b22",
       "ties": "#3a4047", "context": "#c9cacb"}
LEG = [("sheathing", "Sheathing"), ("studs", "Studs, plates, cleats"), ("walers", "Walers"), ("strongbacks", "Strongbacks"),
       ("kickers", "Kickers, lacing, pads, stakes"), ("ties", "Ties and hold-downs"), ("context", "Concrete of RW3")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": BASE, "axes.labelcolor": INK2,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})


def corners(e):
    """World corner points of an element (box: 8; prism: 2 x polygon)."""
    if e["shape"] == "poly":
        base = [e["a"] + e["xd"] * u + e["yd"] * v for u, v in e["poly"]]
        return np.array(base + [p + e["ax"] * e["L"] for p in base])
    pts = []
    for t in (0, e["L"]):
        for i in (-1, 1):
            for j in (-1, 1):
                pts.append(e["a"] + e["ax"] * t + e["xd"] * i * e["xdim"] / 2 + e["yd"] * j * e["ydim"] / 2)
    return np.array(pts)

def local(p):
    q = np.asarray(p) - O
    return np.stack([q @ T, q @ N, q[..., 2]], axis=-1)

LOC = [local(corners(e)) for e in el]

def governing():
    gov = {}
    names = {"Sheathing": "Sheathing", "Stud": "Studs", "Waler": "Walers", "Form": "Form ties", "Strongback": "Strongbacks",
             "Kicker pad": "Kicker pads", "Kicker": "Kickers", "Hold-down": "Hold-downs"}
    for r in des["rows"]:
        key = next(v for k_, v in names.items() if r["group"].startswith(k_))
        gov[key] = max(gov.get(key, 0.0), float(r["r_p"]))
    return gov

def second_check():
    return max((float(r["r_l"]), r["group"] + ", " + r["item"]) for r in des["rows"] if r["r_l"] is not None)


# =============================================================== typical section
def section(out):
    sc = meta["sb_s"][3]                       # the middle strongback
    half = 1.2192
    FX = -1.0                                  # looking up-station: fill on the left, exposed face on the right
    x0, x1, z0, z1 = -9.7, 7.7, -2.40, 9.75
    scale = 0.735                              # inches per metre
    aw, ah = (x1 - x0) * scale, (z1 - z0) * scale
    lm, bm, gap, pw, rm, tm, strip = 0.45, 0.35, 0.70, 2.60, 0.30, 0.85, 3.45
    fw, fh = lm + aw + gap + pw + rm, bm + strip + ah + tm
    by = bm + strip                            # bottom of the section panel, inches
    fig = plt.figure(figsize=(fw, fh), facecolor=SURF)
    ax = fig.add_axes([lm / fw, by / fh, aw / fw, ah / fh], facecolor=SURF)
    ax.set_xlim(x0, x1); ax.set_ylim(z0, z1); ax.set_aspect("equal")

    # ground at mid unit
    gs = sorted((y, z) for (s_, y), z in site["ground"].items() if abs(s_ - round(Lu / 2, 2)) < 0.01 and z is not None)
    gx = [FX * y for y, z in gs]; gz = [z for y, z in gs]
    ax.fill_between(gx, gz, z0, color="#efe9dc", zorder=1, lw=0)
    ax.plot(gx, gz, color="#8a7a5c", lw=1.1, zorder=2)
    # concrete
    tw = float(np.interp(sc, site["st_s"], site["st_tow"]))
    stem = [(0, 0), (0, tw), (site["CORB_Y"], tw), (site["CORB_Y"], tw - site["CORB_DROP"]), (site["NECK_Y"], tw - site["NECK_DROP"]), (site["B0"], 0)]
    foot = [(site["TOE"], 0), (site["HEEL"], 0), (site["HEEL"], site["FT_BOT"]), (site["KEY_Y1"], site["FT_BOT"]), (site["KEY_Y1"], site["KEY_BOT"]),
            (site["KEY_Y0"], site["KEY_BOT"]), (site["KEY_Y0"], site["FT_BOT"]), (site["TOE"], site["FT_BOT"])]
    for poly in (foot, stem):
        ax.add_patch(Polygon([(FX * y, z) for y, z in poly], closed=True, fc=COL["context"], ec="#6d6f72", lw=0.9, zorder=3))
    # form components in one strongback bay, projected on the section plane
    order = {"sheathing": 5, "studs": 6, "walers": 7, "strongbacks": 8, "ties": 9, "kickers": 10}
    seen = set()
    for e, L in zip(el, LOC):
        if L[:, 0].max() < sc - half or L[:, 0].min() > sc + half or "sway" in e["name"]:
            continue
        pts = np.column_stack([FX * L[:, 1], L[:, 2]])
        if e["group"] == "ties":
            a, b = L[:4].mean(0), L[4:].mean(0)
            key = ("t",) + tuple(np.round(np.r_[a[1:], b[1:]], 2))
            if key in seen:
                continue
            seen.add(key)
            ax.plot([FX * a[1], FX * b[1]], [a[2], b[2]], color=COL["ties"], lw=0.9 if "tie" in e["name"] else 1.4, zorder=order["ties"],
                    solid_capstyle="butt")
            continue
        h = pts[ConvexHull(pts).vertices]
        key = (e["group"],) + tuple(np.round(h.mean(0), 2)) + (len(h),)
        if key in seen:
            continue
        seen.add(key)
        ax.add_patch(Polygon(h, closed=True, fc=COL[e["group"]], ec="#3b2a17" if e["group"] != "sheathing" else "#7a6431",
                             lw=0.45, zorder=order[e["group"]]))

    # ---- labels with leaders (points given as y, z in the unit frame; y is positive towards the fill)
    def lab(txt, target, textpos, ha="left", va="center"):
        ax.annotate(txt, xy=(FX * target[0], target[1]), xytext=(FX * textpos[0], textpos[1]), ha=ha, va=va, fontsize=8.3, color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=2, shrinkB=0), zorder=30, linespacing=1.25)
    k = {name: dict(v) for name, v in des["kick"].items()}
    for km in meta["kick"]:                    # lengths and angles as modelled at this strongback
        if abs(km["s"] - sc) < 1e-6:
            side = "front" if km["face"].startswith("front") else "back"
            k[side + " upper"].update(L=km["Lup"], th=km["thu"]); k[side + " lower"].update(L=km["Llo"], th=km["thl"])
    # exposed (right) side: left-aligned stack
    lab("Sheathing 19 mm (3/4 in) Plyform Class I,\nface grain across the studs", (-0.012, 8.02), (-1.70, 9.05))
    lab("Studs 2x6 at 203 mm (8 in)", (-0.09, 7.36), (-1.70, 8.36))
    lab("Double walers 2-2x8 at 610 mm (24 in),\nfirst row 305 mm above the footing", (-0.25, 6.705), (-1.70, 7.72))
    lab("Strongbacks 2-2x12 at 2.44 m,\nfull height", (-0.50, 5.60), (-2.30, 6.95))
    lab("Upper kicker 6x6 at 2.44 m,\n%.2f m long, %.0f deg,\nhead 6.10 m above the footing" % (k["front upper"]["L"], k["front upper"]["th"]), (-2.20, 3.99), (-3.35, 5.75))
    lab("Lacing 2x6 at mid-length:\nrunner along the wall, web each\nside down to the lower kicker,\nsway braces in the end bays", (-3.22, 2.05), (-4.45, 4.05))
    ax.text(FX * -0.80, 0.72, "Lower kicker 6x6,\n%.2f m, %.0f deg,\nhead at 3.05 m" % (k["front lower"]["L"], k["front lower"]["th"]), fontsize=8.3, ha="left", va="center", zorder=30, linespacing=1.25)
    ax.annotate("Pads 6x12 set square to the kickers (1.22 m upper, 0.61 m lower),\ntwo 2x4 stakes behind each", xy=(FX * -5.93, -0.52), xytext=(FX * -4.75, -1.50),
                ha="center", va="center", fontsize=8.3, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=2, shrinkB=0), zorder=30, linespacing=1.25)
    ax.annotate("", xy=(FX * -3.93, -0.52), xytext=(FX * -4.05, -1.33), arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=0, shrinkB=0), zorder=30)
    ax.text(FX * -7.62, -0.82, "Excavated bench", ha="right", fontsize=7.8, color=INK2)
    # fill (left) side: right-aligned stack
    lab("Corbel form: 45 deg soffit strip, side strip,\n2x4 cleats at 610 mm; 2x4 spreaders\nacross the top at 1.22 m", (0.47, 8.22), (1.85, 9.05), ha="right")
    lab("Battered back face, 1 : %.0f; top strip of\nsheathing ripped to the corbel" % (1 / P["batter"]), (0.36, 7.55), (1.85, 8.22), ha="right")
    lab("Form ties 13 mm rod at 610 x 610 mm,\n13 rows, safe working load 30 kN or more", (0.72, 6.705), (1.85, 7.50), ha="right")
    lab("Upper kicker 6x6 at 2.44 m,\n%.2f m long, %.0f deg,\nsquare to the cut slope" % (k["back upper"]["L"], k["back upper"]["th"]), (2.62, 4.07), (3.70, 5.85), ha="right")
    ax.text(FX * 1.42, 0.92, "Lower kicker 6x6,\n%.2f m, %.0f deg" % (k["back lower"]["L"], k["back lower"]["th"]), fontsize=8.3, ha="right", va="center", zorder=30, linespacing=1.25)
    lab("Cut slope 1 : %.2f in the 1950 embankment\n(ground as modelled)" % (1 / site["slope"]), (7.1, 2.80), (9.55, 5.05), ha="left")
    lab("Pads 6x12 benched into the cut slope,\ntwo 2x4 stakes behind each", (5.30, 1.10), (9.55, 4.40), ha="left")
    lab("Sole plate 2x6 and hold-down rods at 1.22 m\nto anchors in the footing, 20 kN or more each", (0.99, 0.22), (5.6, -1.25), ha="center")
    ax.text(FX * 1.2, -0.25, "Footing %.2f x %.2f m, cast first" % (site["HEEL"] - site["TOE"], -site["FT_BOT"]), ha="center", va="center", fontsize=7.6, color=INK2, zorder=31)
    ax.text(FX * 0.2, 9.42, "Top of form 8.53 m\nTop of pour %.2f m" % tw, ha="center", va="center", fontsize=8.3, color=INK, zorder=31, linespacing=1.25)

    # ---- dimensions
    xd = FX * -7.05
    for a, b, txt in ((0, P["h1"], "3.05 m"), (P["h1"], P["h2"], "3.05 m"), (P["h2"], Hf, "2.44 m")):
        ax.annotate("", xy=(xd, a), xytext=(xd, b), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.7, shrinkA=0, shrinkB=0))
        ax.text(xd + 0.10, (a + b) / 2, txt, va="center", ha="left", fontsize=8, color=INK2)
    for zz in (P["h1"], P["h2"], Hf):
        ax.plot([FX * -0.70, xd + 0.08], [zz, zz], color=GRID, lw=0.6, zorder=0)
    ax.plot([FX * -1.25, xd + 0.08], [0, 0], color=GRID, lw=0.6, zorder=0)
    for yy, txt, zz in ((k["front lower"]["foot"][0], "3.80 m", -1.93), (k["front upper"]["foot"][0], "5.80 m", -2.25)):
        ax.annotate("", xy=(0, zz), xytext=(FX * yy, zz), arrowprops=dict(arrowstyle="<->", color=INK2, lw=0.7, shrinkA=0, shrinkB=0))
        ax.text(FX * yy / 2, zz + 0.05, txt, ha="center", va="bottom", fontsize=8, color=INK2)
    ax.plot([0, 0], [-0.55, -2.32], color=GRID, lw=0.6, zorder=0)
    ax.text(FX * -6.2, 9.40, "Exposed face (ramp side)", ha="center", va="center", fontsize=9.5, color=INK2, style="italic")
    ax.text(FX * 7.9, 9.40, "Fill side (SR 99 mainline)", ha="center", va="center", fontsize=9.5, color=INK2, style="italic")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)

    # ---- pressure envelope, aligned in height with the section
    px = fig.add_axes([(lm + aw + gap) / fw, by / fh, pw / fw, ah / fh], facecolor=SURF)
    p, gam = des["p"], P["gamma_c"]
    zz = np.linspace(0, tw, 200)
    pp = np.minimum(gam * (tw - zz), p)
    px.fill_betweenx(zz, 0, pp, color=BLUE, alpha=0.16, lw=0)
    px.plot(pp, zz, color=BLUE, lw=2)
    px.plot([0, 0], [0, tw], color=BASE, lw=1)
    zk = tw - des["head_full"]
    px.plot([p, p + 17], [zk, zk - 17 / gam], color=BLUE, lw=1, ls=(0, (3, 3)))
    px.set_xlim(0, 92); px.set_ylim(z0, z1)
    px.set_xticks([0, 20, 40, 62]); px.set_xticklabels(["0", "20", "40", "62"])
    px.set_yticks([0, 2, 4, 6, 8]); px.tick_params(length=0, labelsize=8)
    px.xaxis.set_ticks_position("top")
    px.grid(axis="x", color=GRID, lw=0.7); px.set_axisbelow(True)
    for sp in px.spines.values():
        sp.set_visible(False)
    px.set_title("Design pressure of fresh concrete, kPa", fontsize=9.3, color=INK, loc="left", pad=20)
    px.text(-9, 8.75, "m above\nfooting", fontsize=7.4, color=MUTED, ha="center", va="bottom")
    px.text(65, 2.4, "62 kPa\n(1,295 psf)\nbelow %.2f m\nof head" % des["head_full"], fontsize=8.3, va="center", ha="left", color=INK, linespacing=1.25)
    px.text(3, zk + 1.05, "liquid head,\n23.56 kN/m3\nx depth", fontsize=7.8, va="center", ha="left", color=INK2, linespacing=1.25)
    px.text(66, zk - 0.95, "full head would\nreach %.0f kPa\nat the base:\nnot designed for" % (gam * tw), fontsize=7.4, va="top", ha="left", color=MUTED, linespacing=1.25)
    px.text(1, tw + 0.10, "top of pour", fontsize=7.6, color=INK2, va="bottom")
    px.text(0, -0.45, "ACI 347R-14, walls placed\nmore than 4.2 m high:\nCc 1.2, Cw 1.0, concrete at\n15 deg C, 1.2 m/h, slump\n175 mm or less, internal\nvibration only", fontsize=7.6, color=INK2, va="top", linespacing=1.3)

    # ---- bottom strip: detail, design basis, demand/capacity
    ix = fig.add_axes([lm / fw, (bm + 0.05) / fh, 4.55 / fw, 2.95 / fh], facecolor="white")
    ix.set_xlim(-170, 1190); ix.set_ylim(-420, 462); ix.set_aspect("equal")
    ix.add_patch(Rectangle((-170, -420), 170, 900, fc=COL["context"], ec="none"))
    ix.add_patch(Rectangle((0, -420), 19.05, 900, fc=COL["sheathing"], ec="#7a6431", lw=0.6))
    ix.add_patch(Rectangle((19.05, -420), 139.7, 900, fc=COL["studs"], ec="#3b2a17", lw=0.6))
    for y0 in (12.7, -12.7 - 38.1):
        ix.add_patch(Rectangle((158.75, y0), 184.15, 38.1, fc=COL["walers"], ec="#3b2a17", lw=0.6))
    ix.add_patch(Rectangle((342.9, -420), 285.75, 900, fc=COL["strongbacks"], ec="#3b2a17", lw=0.6, alpha=0.30, ls=(0, (4, 3))))
    ix.plot([-170, 412], [0, 0], color=COL["ties"], lw=2.2, solid_capstyle="butt", zorder=5)
    ix.add_patch(Rectangle((342.9, -63.5), 10, 127, fc="#6b7178", ec=COL["ties"], lw=0.6, zorder=6))
    ix.add_patch(Rectangle((352.9, -16), 22, 32, fc="#6b7178", ec=COL["ties"], lw=0.6, zorder=6))
    def il(txt, xy, xt, ha="left", va="center"):
        ix.annotate(txt, xy=xy, xytext=xt, fontsize=7.6, ha=ha, va=va, color=INK, linespacing=1.25,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.55, shrinkA=1.5, shrinkB=0), zorder=9)
    il("concrete", (-85, 150), (-85, 395), ha="center")
    il("Plyform 19", (9.5, 250), (75, 330), ha="center")
    il("stud 2x6 at 203 mm", (100, 190), (660, 395))
    il("waler pair 2-2x8 at 610 mm,\n25 mm apart for the tie", (300, 32), (660, 250))
    il("tie rod 13 mm, 127 mm square\nplate washer and nut", (366, 0), (660, 60))
    il("strongback 2-2x12 at 2.44 m\n(beyond the section), with a\n140 mm gap for the kickers", (560, -160), (660, -150))
    yb = -385
    for a, b, txt in ((0, 19.05, "19"), (19.05, 158.75, "140"), (158.75, 342.9, "184"), (342.9, 628.65, "286")):
        for xx in (a, b):
            ix.plot([xx, xx], [yb - 12, yb + 12], color=INK2, lw=0.6)
        ix.plot([a, b], [yb, yb], color=INK2, lw=0.6)
        ix.text((a + b) / 2, yb + 14, txt, ha="center", va="bottom", fontsize=7.4, color=INK2)
    ix.set_xticks([]); ix.set_yticks([])
    for sp in ix.spines.values():
        sp.set_edgecolor(BASE); sp.set_linewidth(0.8)
    fig.text(lm / fw, (bm + 3.10) / fh, "Detail: form build-up at a tie, exposed face (mm)", fontsize=9.5, color=INK, va="bottom", weight="bold")

    nx = (lm + 4.95) / fw
    fig.text(nx, (bm + 3.10) / fh, "Design basis", fontsize=9.5, color=INK, va="bottom", weight="bold")
    U = des["uplift_back"]
    notes = [
        "Fresh concrete: 62 kPa on each face (ACI 347R-14, walls placed more than 4.2 m high).",
        "    Not for self-consolidating concrete or pumping from the base.",
        "Wind: 0.96 kPa on the form, either direction. Kickers work in compression only,",
        "    so each face has its own set.",
        "Lumber: Douglas Fir-Larch No. 2, checked to NDS 2018 (load duration 1.25, wind 1.6), the basis",
        "    Caltrans uses for falsework timber. The fixed stresses of older Caltrans specifications",
        "    also pass: largest ratio %.2f (%s)." % (second_check()[0], second_check()[1].lower()),
        "Uplift: fresh concrete lifts the battered back form by %.0f kN/m; the hold-downs take it." % U,
        "Assumed, to verify: 72 kPa soil bearing under the pads, the cut slope under the back",
        "    kickers, tie and anchor ratings from the supplier.",
        "Not designed here: stop-ends at the ends of the pour (about %.0f kN each), work platform," % (des["F_lat"] * 0.46),
        "    guardrail, form liner for the cobblestone texture.",
        "Stem here: %.0f mm at the base, %.0f mm under the corbel, %.2f to %.2f m tall." % (site["B0"] * 1000, site["NECK_Y"] * 1000, site["tow1"], site["tow0"]),
    ]
    fig.text(nx, (bm + 2.95) / fh, "\n".join(notes), fontsize=8.1, color=INK2, va="top", linespacing=1.42)

    gov = governing()
    bx = fig.add_axes([(lm + aw + gap + pw - 3.05) / fw, (bm + 0.30) / fh, 3.05 / fw, 2.55 / fh], facecolor=SURF)
    names = list(gov)[::-1]; vals = [gov[n_] for n_ in names]
    bx.barh(range(len(names)), vals, height=0.56, color=BLUE, lw=0)
    bx.axvline(1.0, color=INK2, lw=1)
    bx.set_xlim(0, 1.12); bx.set_ylim(-0.6, len(names) - 0.4)
    bx.set_yticks(range(len(names))); bx.set_yticklabels(names, fontsize=8.1, color=INK)
    bx.set_xticks([0, 0.5, 1.0]); bx.set_xticklabels(["0", "0.5", "1.0 = allowable"], fontsize=7.6)
    bx.tick_params(length=0)
    bx.grid(axis="x", color=GRID, lw=0.7); bx.set_axisbelow(True)
    for sp in bx.spines.values():
        sp.set_visible(False)
    for i, v in enumerate(vals):
        bx.text(v - 0.02, i, "%.2f" % v, va="center", ha="right", fontsize=7.8, color="white")
    fig.text((lm + aw + gap + pw - 4.10) / fw, (bm + 3.10) / fh, "Demand / capacity, governing check of each", fontsize=9.5, color=INK, va="bottom", weight="bold")

    # ---- title
    fig.text(lm / fw, 1 - 0.32 / fh, "Retaining Wall 3 (NB east): wall forms for the tallest stem pour, typical section", fontsize=14, color=INK, weight="bold", va="center")
    fig.text(lm / fw, 1 - 0.62 / fh, "MER99 corridor model. One 14.63 m pour unit after the first footing step; section at a strongback, looking up-station (north-west). "
             "Preliminary design for teaching, not checked or sealed by a registered engineer.", fontsize=8.8, color=INK2, va="center")
    fig.savefig(out, dpi=170, facecolor=SURF)
    plt.close(fig)
    return gov


# =============================================================== rendered views (z-buffer)
def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0

def clip_poly(poly, axis, lim, keep_less):
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ia = (a[axis] <= lim) if keep_less else (a[axis] >= lim)
        ib = (b[axis] <= lim) if keep_less else (b[axis] >= lim)
        if ia:
            out.append(a)
        if ia != ib:
            t = (lim - a[axis]) / (b[axis] - a[axis])
            out.append(a + t * (b - a))
    return out

def ear_clip(poly):
    """Triangulate a simple polygon given as an n x 2 array; returns index triples."""
    P2 = np.asarray(poly, float)
    idx = list(range(len(P2)))
    area = sum(P2[i][0] * P2[(i + 1) % len(P2)][1] - P2[(i + 1) % len(P2)][0] * P2[i][1] for i in range(len(P2)))
    if area < 0:
        idx.reverse()
    out, guard = [], 0
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(idx) > 3 and guard < 5000:
        guard += 1
        n = len(idx)
        for k in range(n):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n]
            a, b, c = P2[i0], P2[i1], P2[i2]
            if cr(a, b, c) <= 1e-12:
                continue
            if any(cr(a, b, P2[j]) > 1e-12 and cr(b, c, P2[j]) > 1e-12 and cr(c, a, P2[j]) > 1e-12 for j in idx if j not in (i0, i1, i2)):
                continue
            out.append((i0, i1, i2)); idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        out.append(tuple(idx))
    return out

def cut_loop(L, faces, s_cut):
    """Outline (y, z) of a closed mesh on the plane s = s_cut (single loop)."""
    segs = []
    for fc in faces:
        tri = L[list(fc[:3])]
        dd = tri[:, 0] - s_cut
        if dd.min() > 0 or dd.max() < 0:
            continue
        pts = []
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            if (a[0] - s_cut > 0) != (b[0] - s_cut > 0):
                t = (s_cut - a[0]) / (b[0] - a[0])
                pts.append(a[1:] + t * (b[1:] - a[1:]))
        if len(pts) == 2:
            segs.append(pts)
    if not segs:
        return None
    segs = np.array(segs)
    pts = segs.reshape(-1, 2)
    key = np.round(pts / 0.004).astype(int)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    Pm = np.array([pts[inv == i].mean(0) for i in range(len(uniq))])
    adj = {i: set() for i in range(len(uniq))}
    for k_ in range(len(segs)):
        a, b = inv[2 * k_], inv[2 * k_ + 1]
        if a != b:
            adj[a].add(b); adj[b].add(a)
    start = int(np.lexsort((Pm[:, 0], Pm[:, 1]))[0])
    path, prev, cur = [start], None, start
    for _ in range(len(uniq) + 2):
        nxt = [x for x in adj[cur] if x != prev]
        if not nxt or nxt[0] == start:
            break
        path.append(nxt[0]); prev, cur = cur, nxt[0]
    return Pm[path]

def scene(prods, s0, s1, ylim):
    """Triangles (local coords) and colours of the unit, its neighbours and the ground."""
    import rw3_geo as g
    tris, cols, edges, ecol = [], [], [], []
    def add_poly(pts, c):
        for i in range(1, len(pts) - 1):
            tris.append([pts[0], pts[i], pts[i + 1]]); cols.append(c)
    def add_mesh(pid, c):
        """Closed mesh clipped to s0..s1, with the two cut faces capped."""
        v, f = prods[pid]["meshes"][0]
        L = local(v)
        for fc in f:
            poly = [L[i] for i in fc[:3]]
            for axis, lim, less in ((0, s0, False), (0, s1, True)):
                poly = clip_poly(poly, axis, lim, less)
                if len(poly) < 3:
                    break
            if len(poly) >= 3:
                add_poly(poly, c)
        for sc_ in (s0, s1):
            loop = cut_loop(L, f, sc_)
            if loop is None or len(loop) < 3:
                continue
            for (i, j, k_) in ear_clip(loop):
                tris.append([np.r_[sc_, loop[i]], np.r_[sc_, loop[j]], np.r_[sc_, loop[k_]]]); cols.append(c)
    # ground: height field of the excavated terrain over the window, with a skirt down to the bottom of the block
    ter = prods[384518]["meshes"][0]
    gs_ = np.arange(s0, s1 + 1e-6, 0.75); gy_ = np.arange(ylim[0], ylim[1] + 1e-6, 0.25)
    Z = np.zeros((len(gs_), len(gy_)))
    for i, s_ in enumerate(gs_):
        for j, y_ in enumerate(gy_):
            z_ = g.top_z(ter, (O + s_ * T + y_ * N)[:2])
            Z[i, j] = np.nan if z_ is None else z_ - O[2]
    Z = np.where(np.isnan(Z), np.nanmin(Z), Z)
    cg, zb_ = hexrgb("#e6dfcf"), -3.2
    for i in range(len(gs_) - 1):
        for j in range(len(gy_) - 1):
            add_poly([np.array([gs_[i], gy_[j], Z[i, j]]), np.array([gs_[i + 1], gy_[j], Z[i + 1, j]]),
                      np.array([gs_[i + 1], gy_[j + 1], Z[i + 1, j + 1]]), np.array([gs_[i], gy_[j + 1], Z[i, j + 1]])], cg)
    cs = hexrgb("#d3cab6")
    for i in range(len(gs_) - 1):
        for j in (0, len(gy_) - 1):
            add_poly([np.array([gs_[i], gy_[j], Z[i, j]]), np.array([gs_[i + 1], gy_[j], Z[i + 1, j]]),
                      np.array([gs_[i + 1], gy_[j], zb_]), np.array([gs_[i], gy_[j], zb_])], cs)
    for j in range(len(gy_) - 1):
        for i in (0, len(gs_) - 1):
            add_poly([np.array([gs_[i], gy_[j], Z[i, j]]), np.array([gs_[i], gy_[j + 1], Z[i, j + 1]]),
                      np.array([gs_[i], gy_[j + 1], zb_]), np.array([gs_[i], gy_[j], zb_])], cs)
    add_mesh(8832, hexrgb("#d9dadb"))                        # footing of RW3
    add_mesh(7390, hexrgb("#d9dadb"))                        # stem of RW3 (all pours)
    quads = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    bedges = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
    for e, L in zip(el, LOC):
        c = hexrgb(COL[e["group"]])
        if e["group"] == "ties":
            edges.append((L[:4].mean(0), L[4:].mean(0))); ecol.append(hexrgb(COL["ties"]))
            continue
        if e["shape"] == "poly":
            n = len(L) // 2
            add_poly(list(L[:n]), c); add_poly(list(L[n:]), c)
            for i in range(n):
                j = (i + 1) % n
                add_poly([L[i], L[j], L[n + j], L[n + i]], c)
                edges.append((L[i], L[j])); ecol.append(c * 0.45); edges.append((L[n + i], L[n + j])); ecol.append(c * 0.45)
            continue
        for q in quads:
            add_poly([L[i] for i in q], c)
        for a, b in bedges:
            edges.append((L[a], L[b])); ecol.append(c * 0.45)
    return np.array(tris), np.array(cols), edges, ecol

def render(tris, cols, edges, ecol, az, elv, Wpx, Hpx, centre, span, light=(0.35, -0.5, 0.8), ss=2):
    az, elv = math.radians(az), math.radians(elv)
    fwd = np.array([math.sin(az) * math.cos(elv), math.cos(az) * math.cos(elv), -math.sin(elv)])
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    Wp, Hp = Wpx * ss, Hpx * ss
    sc = Wp / span
    def proj(p):
        q = np.asarray(p) - centre
        return np.stack([Wp / 2 + (q @ right) * sc, Hp / 2 - (q @ up) * sc, q @ fwd], axis=-1)
    Pj = proj(tris)                                           # n x 3 x 3
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(nrm, axis=1); ok = ln > 1e-12
    nrm[ok] /= ln[ok, None]
    lv = np.array(light) / np.linalg.norm(light)
    shade = 0.62 + 0.38 * np.abs(nrm @ lv)
    img = np.ones((Hp, Wp, 3)) * hexrgb(SURF)
    zb = np.full((Hp, Wp), np.inf)
    for i in np.where(ok)[0]:
        (xa, ya, za), (xb, yb, zb_), (xc, yc, zc) = Pj[i]
        xmin, xmax = int(max(math.floor(min(xa, xb, xc)), 0)), int(min(math.ceil(max(xa, xb, xc)), Wp - 1))
        ymin, ymax = int(max(math.floor(min(ya, yb, yc)), 0)), int(min(math.ceil(max(ya, yb, yc)), Hp - 1))
        if xmin > xmax or ymin > ymax:
            continue
        den = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
        if abs(den) < 1e-9:
            continue
        xs = np.arange(xmin, xmax + 1) + 0.5; ys = np.arange(ymin, ymax + 1) + 0.5
        X, Y = np.meshgrid(xs, ys)
        w0 = ((yb - yc) * (X - xc) + (xc - xb) * (Y - yc)) / den
        w1 = ((yc - ya) * (X - xc) + (xa - xc) * (Y - yc)) / den
        w2 = 1 - w0 - w1
        dep = w0 * za + w1 * zb_ + w2 * zc
        sub = zb[ymin:ymax + 1, xmin:xmax + 1]
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (dep < sub)
        if m.any():
            sub[m] = dep[m]
            img[ymin:ymax + 1, xmin:xmax + 1][m] = cols[i] * shade[i]
    # edges with a depth test
    for (a, b), c in zip(edges, ecol):
        pa, pb = proj(a), proj(b)
        n = int(max(abs(pb[0] - pa[0]), abs(pb[1] - pa[1])) * 1.3) + 2
        t = np.linspace(0, 1, n)[:, None]
        q = pa + t * (pb - pa)
        xi, yi = q[:, 0].astype(int), q[:, 1].astype(int)
        m = (xi >= 0) & (xi < Wp) & (yi >= 0) & (yi < Hp)
        xi, yi, dz = xi[m], yi[m], q[m, 2]
        vis = dz <= zb[yi, xi] + 0.02
        img[yi[vis], xi[vis]] = c
    img = img.reshape(Hpx, ss, Wpx, ss, 3).mean(axis=(1, 3))
    return img, proj, ss

def views(out, cache):
    prods = {p["id"]: p for p in pickle.load(open(cache, "rb"))["products"]}
    tris, cols, edges, ecol = scene(prods, -6.0, Lu + 6.0, (-10.0, 10.0))
    centre = np.array([Lu / 2, 0.0, 3.4])
    Wpx, Hpx = 1500, 1060
    fig = plt.figure(figsize=(2 * Wpx / 150 + 0.3, Hpx / 150 + 1.25), facecolor=SURF)
    fw, fh = fig.get_size_inches()
    specs = [(-38, 24, "Exposed face (ramp side): kickers to pads on the excavated bench"),
             (150, 44, "Fill side (SR 99 mainline), seen from above: battered face, kickers to pads benched into the cut slope")]
    for j, (az, elv, title) in enumerate(specs):
        img, proj, ss = render(tris, cols, edges, ecol, az, elv, Wpx, Hpx, centre, 33.0)
        ax = fig.add_axes([(0.1 + j * (Wpx / 150 + 0.1)) / fw, 0.30 / fh, (Wpx / 150) / fw, (Hpx / 150) / fh])
        ax.imshow(img, interpolation="lanczos"); ax.set_axis_off()
        ax.set_title(title, fontsize=10.5, color=INK, pad=5)
        def at(p):
            q = proj(np.array(p, float)); return q[0] / ss, q[1] / ss
        def note(txt, p, off, ha="center"):
            x, y = at(p)
            ax.annotate(txt, xy=(x, y), xytext=(x + off[0], y + off[1]), fontsize=8.3, color=INK, ha=ha, va="center", linespacing=1.25,
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=2, shrinkB=0),
                        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.85))
        if j == 0:
            note("14.63 m pour unit,\nforms 8.53 m high", (Lu * 0.62, -0.3, Hf), (40, -110))
            note("footing step:\nthe unit starts here", (0.0, -0.2, Hf), (-150, -70))
            note("RW3 stem continues", (Lu + 4.5, 0.2, 8.1), (40, -80))
            note("excavated bench", (Lu * 0.55, -8.6, -0.45), (-60, 60))
            note("upper and lower kickers,\nlaced at mid-length", (Lu, -3.3, 2.6), (170, 40))
        else:
            note("cut slope in the\n1950 embankment", (Lu + 3.5, 6.6, 2.4), (150, 60))
            note("footing heel", (Lu + 4.5, 2.6, 0.0), (190, -30))
            note("corbel form along\nthe top of the back face", (Lu * 0.45, 0.6, Hf), (-60, -105))
            note("pads benched\ninto the slope", (0.11, 5.2, 1.1), (-170, 30))
            note("existing embankment,\ntop of the cut", (Lu / 2, 9.4, 3.9), (-40, 95))
    hx = 0.1 / fw
    for key, name in LEG:
        fig.patches.append(Rectangle((hx, 0.10 / fh), 0.16 / fw, 0.12 / fh, transform=fig.transFigure, fc=COL[key], ec="#3b2a17", lw=0.4))
        fig.text(hx + 0.22 / fw, 0.16 / fh, name, fontsize=8.6, va="center", color=INK)
        hx += (0.42 + 0.075 * len(name)) / fw
    fig.text(0.1 / fw, 1 - 0.30 / fh, "RW3 wall forms: the pour unit as written to the IFC (%d components), on the wall and ground of the corridor model" % len(el),
             fontsize=13, weight="bold", color=INK, va="center")
    fig.savefig(out, dpi=150, facecolor=SURF)
    plt.close(fig)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print({k_: round(v, 2) for k_, v in section(sys.argv[3]).items()})
    if len(sys.argv) > 4:
        views(sys.argv[4], sys.argv[2])
    print("saved")
