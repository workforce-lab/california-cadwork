"""Structural design check of job-built wall forms for one stem placement of a retaining wall.

Plywood sheathing -> vertical studs -> horizontal double walers -> through ties,
with strongbacks and timber kickers for wind and alignment.

Units: m, mm, kN, kPa, MPa (lumber in US nominal sizes, dressed dimensions).
Every design value names its source in SOURCES; assumptions are marked.

TYPICAL holds typical placing values. The design values of one wall come from its project file
(project.py), whose "design" values override TYPICAL.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project

IN = 0.0254
PSI = 0.00689476  # MPa

SOURCES = {
    # read in this session (30 November 2026) from the documents named
    "ACI347": "ACI 347R-14, Guide to Formwork for Concrete (ACI University excerpt): eq. 4.2.2.1b(c) for walls more "
              "than 4.2 m tall placed at less than 2.1 m/h, with slump of 175 mm or less and internal vibration to "
              "1.2 m depth; Tables 4.2.2.1a(b) Cc and 4.2.2.1a(c) Cw; minimum 30 Cw kPa; 4.2.2.4 pumping from the "
              "base; 4.2.3.1 wind not less than 0.72 kPa; 4.2.3.3 wall form bracing not less than 1.5 kN/m at the "
              "top; Table 4.4 safety factor 2.0 for form ties and for anchors carrying form weight, concrete "
              "pressure and wind",
    "APA":    "APA Concrete Forming Design/Construction Guide, Form V345: Plyform Class I 3/4 in, face grain "
              "across supports: I = 0.199 in4/ft, KS = 0.455 in3/ft, Ib/Q = 7.187 in2/ft; Fb = 1,930 psi, "
              "rolling shear Fs = 72 psi, E = 1,650,000 psi, Ee = 1,500,000 psi; deflection constants 1743 and 1270",
    "CTFM":   "Caltrans Falsework Manual, chapter 5 (September 2023), sections 5-2.03 to 5-2.05: timber stresses "
              "follow the NDS as Standard Specifications 48-2.02B(3)(b) specifies, with CD = 1.25 for a load of "
              "about 7 days; shear per NDS 3.4.3, neglecting uniform load within the beam depth of the support "
              "face; posts per NDS 3.6 and 3.7 with the column stability factor CP; fasteners per NDS",
    # not opened in this session: values as the author recalls them
    "NDS":    "AWC NDS 2018 with Supplement (recalled, not opened in this session): Douglas Fir-Larch No. 2, "
              "Table 4A: Fb 900, Fv 180, Fc-perp 625, Fc 1,350 psi, E 1.6e6, Emin 0.58e6 psi; Table 4D posts and "
              "timbers: Fc 700 psi, Emin 0.47e6 psi; size factors CF; repetitive member factor 1.15; CD = 1.25 for "
              "concrete pressure and 1.6 for wind; bearing area factor Cb; CP; bolt yield limit equations of 12.3",
    "CTOLD":  "Fixed falsework timber stresses of earlier Caltrans Standard Specifications (recalled, not opened in "
              "this session; superseded by the NDS basis above): bending 1,800 psi, 1,500 psi for a nominal depth "
              "of 8 in or less; horizontal shear 140 psi; compression perpendicular to grain 450 psi; compression "
              "parallel 480,000/(L/d)^2 psi, at most 1,600 psi; E = 1.6e6 psi. Used here only as a second, "
              "stricter check",
    "MODEL":  "the model named in the project file (its model_source)",
}

# ---------------------------------------------------------------- sections
def rect(b_in, d_in):
    b, d = b_in * IN * 1000, d_in * IN * 1000          # mm
    return dict(b=b, d=d, A=b * d, S=b * d ** 2 / 6, I=b * d ** 3 / 12)

SEC = {
    "2x4": rect(1.5, 3.5), "2x6": rect(1.5, 5.5), "2x8": rect(1.5, 7.25), "2x10": rect(1.5, 9.25),
    "2x12": rect(1.5, 11.25), "4x4": rect(3.5, 3.5), "4x6": rect(3.5, 5.5), "6x6": rect(5.5, 5.5),
    "6x12": rect(5.5, 11.25),
}

# ---------------------------------------------------------------- inputs
# Typical placing values. For a project, look them up and recalculate the pressure with
# placing_rate.py; if the script does not cover the case, elaborate this skill and the script.
TYPICAL = dict(
    gamma_c=23.56,        # kN/m3 = 150 pcf, normal-weight concrete -> Cw = 1.0            [ACI347]
    Cw=1.0,
    Cc=1.2,               # blend with under 40 % fly ash, no retarder (or Type II + retarder) [ACI347]
    T_c=15.0,             # deg C concrete temperature at placement (assumed lower bound)
    R=1.2,                # m/h rate of placement (assumed limit)
    p_design=62.0,        # kPa, design lateral pressure (rounded up from the equation)
)
# Design values a project file must give, in "design" (lengths in m, sizes as nominal lumber names):
#   H_placement_max  tallest placement [MODEL]; sheet_w, sheet_h, ply_t; sheets_along, sheet_rows, back_sheet_rows;
#   stud, stud_s; waler, waler_s, waler_first, waler_gap; tie_s, tie_first, tie_swl (kN), tie_plate, tie_rod;
#   tie_rows (tie rows through both faces); sb, sb_s, sb_gap; kicker, h1, h2; wind, wind_placement (kPa);
#   q_soil (kPa); pad, pad_len_upper, pad_len_lower (m); hd_s, hd_swl (kN); stock_len_ft (feet).
# With "design_units": "in" in the project file, the lengths in IN_KEYS are given in inches.
# form_h is sheet_rows x sheet_h; batter and the kicker geometry are measured from the model by forms.py.
IN_KEYS = ("sheet_w", "sheet_h", "ply_t", "stud_s", "waler_s", "waler_first", "waler_gap", "tie_s", "tie_first",
           "tie_plate", "tie_rod", "sb_s", "sb_gap", "h1", "h2", "hd_s")
PRJ = project.load()
P = dict(TYPICAL)
if PRJ:
    for k_, v_ in PRJ["design"].items():
        P[k_] = v_ * IN if (k_ in IN_KEYS and isinstance(v_, (int, float)) and PRJ.get("design_units") == "in") else v_
    P["form_h"] = P["sheet_rows"] * PRJ["design"]["sheet_h"] * (IN if PRJ.get("design_units") == "in" else 1.0)

# ---------------------------------------------------------------- allowables
def caltrans(sec_name):
    """Caltrans falsework timber stresses, MPa [CT48]."""
    nominal_depth = float(sec_name.split("x")[1])
    return dict(Fb=(1500 if nominal_depth <= 8 else 1800) * PSI, Fv=140 * PSI, Fcp=450 * PSI, E=1.6e6 * PSI)

def caltrans_col(L_mm, d_mm):
    r = L_mm / d_mm
    return min(480000.0 / r ** 2, 1600.0) * PSI, r

NDS4A = dict(Fb=900, Ft=575, Fv=180, Fcp=625, Fc=1350, E=1.6e6, Emin=0.58e6)
NDS4D = dict(Fb=750, Ft=475, Fv=170, Fcp=625, Fc=700, E=1.3e6, Emin=0.47e6)
CF_B = {"2x4": 1.5, "2x6": 1.3, "2x8": 1.2, "2x10": 1.1, "2x12": 1.0, "4x4": 1.5, "4x6": 1.3}

def nds_beam(sec_name, CD, Cr=1.0):
    return dict(Fb=NDS4A["Fb"] * CD * CF_B[sec_name] * Cr * PSI, Fv=NDS4A["Fv"] * CD * PSI,
                Fcp=NDS4A["Fcp"] * PSI, E=NDS4A["E"] * PSI)

def nds_col(L_mm, d_mm, ref, CD, CF=1.0, c=0.8):
    le_d = L_mm / d_mm
    Fc_star = ref["Fc"] * CD * CF
    FcE = 0.822 * ref["Emin"] / le_d ** 2
    a = FcE / Fc_star
    CP = (1 + a) / (2 * c) - math.sqrt(((1 + a) / (2 * c)) ** 2 - a / c)
    return Fc_star * CP * PSI, le_d, CP

def bolt_double_shear(D_in, lm_in, ls_in, theta_m, theta_s, G=0.50, Fyb=45000.0):
    """NDS 12.3 yield limit, double shear, wood side members. Returns Z in lb (before CD) and mode."""
    def Fe(theta):
        Fpar, Fperp = 11200 * G, 6100 * G ** 1.45 / math.sqrt(D_in)
        t = math.radians(theta)
        return Fpar * Fperp / (Fpar * math.sin(t) ** 2 + Fperp * math.cos(t) ** 2)
    Fem, Fes = Fe(theta_m), Fe(theta_s)
    Re = Fem / Fes
    Kt = 1 + 0.25 * max(theta_m, theta_s) / 90.0
    k3 = -1 + math.sqrt(2 * (1 + Re) / Re + 2 * Fyb * (2 + Re) * D_in ** 2 / (3 * Fem * ls_in ** 2))
    Z = {
        "Im": D_in * lm_in * Fem / (4 * Kt),
        "Is": 2 * D_in * ls_in * Fes / (4 * Kt),
        "IIIs": 2 * k3 * D_in * ls_in * Fem / ((2 + Re) * 3.2 * Kt),
        "IV": 2 * D_in ** 2 / (3.2 * Kt) * math.sqrt(2 * Fem * Fyb / (3 * (1 + Re))),
    }
    mode = min(Z, key=Z.get)
    return Z[mode], mode

# ---------------------------------------------------------------- pressure of fresh concrete
def ccp_wall(T, R, Cc=1.2, Cw=1.0, height=None, gamma=23.56):
    """Maximum lateral pressure on a wall form, kPa: ACI 347R-14, Table 4.2.2.1b (SI version).

    T concrete temperature (deg C), R rate of placing (m/h), height of the placement (m).
    Walls up to 4.2 m tall placed at less than 2.1 m/h take eq. (b); taller walls, and any wall placed
    at 2.1 to 4.5 m/h, take eq. (c); above 4.5 m/h the form takes the liquid head. The result is at
    least 30 Cw kPa and at most the liquid head. Valid for slump of 175 mm or less and internal
    vibration no deeper than 1.2 m."""
    head = gamma * height if height else float("inf")
    if R > 4.5:
        return head
    if R < 2.1 and height is not None and height <= 4.2:
        p = Cc * Cw * (7.2 + 785.0 * R / (T + 17.8))
    else:
        p = Cc * Cw * (7.2 + 1156.0 / (T + 17.8) + 244.0 * R / (T + 17.8))
    return min(max(p, 30.0 * Cw), head)


# ---------------------------------------------------------------- checks
def design(P=P):
    out = dict(P=P, rows=[], notes=[])
    def row(group, item, demand, unit, cap_ct, cap_nds, note="", basis=None):
        """cap_nds is the NDS capacity of a timber check; cap_ct is the older Caltrans limit for timber, or the
        only capacity of a check that is not timber (plywood, tie, anchor, soil)."""
        timber = cap_nds is not None
        cap_p = cap_nds if timber else cap_ct                 # primary (governing) capacity
        cap_l = cap_ct if timber else None                    # second, stricter check for timber
        out["rows"].append(dict(group=group, item=item, demand=demand, unit=unit, cap_ct=cap_ct, cap_nds=cap_nds,
                                r_ct=(demand / cap_ct if cap_ct else None), r_nds=(demand / cap_nds if cap_nds else None),
                                cap_p=cap_p, r_p=demand / cap_p, cap_l=cap_l, r_l=(demand / cap_l if cap_l else None),
                                basis=basis or ("NDS 2018" if timber else ""), note=note))

    # ---- 1 lateral pressure of fresh concrete [ACI347]
    ccp = ccp_wall(P["T_c"], P["R"], P["Cc"], P["Cw"], P["H_placement_max"], P["gamma_c"])
    p = P["p_design"]
    if p < ccp - 1e-9:
        raise SystemExit("The design pressure p_design = %.1f kPa is below the %.1f kPa that ACI 347R-14 gives for this mix, "
                         "temperature and rate of placing. Slow the placing, or raise p_design and re-check every member." % (p, ccp))
    out["ccp_eq"] = ccp
    out["p"] = p
    out["head_full"] = p / P["gamma_c"]                      # depth below top of concrete where p is reached
    H = P["H_placement_max"]
    out["hydrostatic_at_base"] = P["gamma_c"] * H
    hf = out["head_full"]
    out["F_lat"] = 0.5 * p * hf + p * (H - hf)               # kN per m of wall, one face
    # allowed rate of placement for other temperatures / mixes at the same design pressure
    tbl = []
    for Cc in (1.0, 1.2, 1.4):
        for Tc in (10, 15, 20, 25, 30):
            Rmax = ((p / (Cc * P["Cw"]) - 7.2) * (Tc + 17.8) - 1156.0) / 244.0
            tbl.append((Cc, Tc, max(0.0, min(Rmax, 4.5))))
    out["rate_table"] = tbl

    # ---- 2 sheathing: 19 mm Plyform Class I, face grain across studs [APA]
    I = 0.199 * 25.4 ** 4 / 0.3048           # mm4 per m width
    KS = 0.455 * 25.4 ** 3 / 0.3048          # mm3 per m
    IbQ = 7.187 * 25.4 ** 2 / 0.3048         # mm2 per m
    Fb, Fs, E, Ee = 1930 * PSI, 72 * PSI, 1.65e6 * PSI, 1.5e6 * PSI
    s = P["stud_s"] * 1000
    stud = SEC[P["stud"]]
    clear = s - stud["b"]
    w = p                                     # N/mm per m width (1 kPa x 1 m = 1 N/mm)
    M = w * s ** 2 / 10.0
    V = 0.6 * w * clear
    l3 = clear + 6.35
    d_b = w * l3 ** 4 / (145.25 * E * I)
    # APA shear deflection (inch-pound form): C w t^2 l2^2 / (1270 Ee I), C = 120 across supports
    w_psf = p / 0.04788
    d_s = 120 * w_psf * 0.75 ** 2 * (clear / 25.4) ** 2 / (1270 * 1.5e6 * 0.199) * 25.4
    row("Sheathing", "bending", M / KS, "MPa", Fb, None, f"M = p s^2/10, s = {s:.0f} mm", basis="APA V345")
    row("Sheathing", "rolling shear", V / IbQ, "MPa", Fs, None, f"V = 0.6 p x clear span {clear:.0f} mm", basis="APA V345")
    row("Sheathing", "deflection", d_b + d_s, "mm", s / 360.0, None,
        f"bending {d_b:.2f} + shear {d_s:.2f} mm, limit s/360", basis="APA V345")
    out["ply_p_allow"] = min(Fb * KS * 10 / s ** 2, Fs * IbQ / (0.6 * clear))

    # ---- 3 studs: continuous over walers
    a = P["waler_s"] * 1000
    w_st = p * P["stud_s"]                    # kN/m = N/mm
    ct, nd = caltrans(P["stud"]), nds_beam(P["stud"], 1.25, Cr=1.15)
    M = w_st * a ** 2 / 10.0
    V = w_st * (0.6 * a - stud["d"])
    dfl = w_st * a ** 4 / (145.0 * ct["E"] * stud["I"])
    row("Stud " + P["stud"], "bending", M / stud["S"], "MPa", ct["Fb"], nd["Fb"], f"w = {w_st:.2f} kN/m, span {a:.0f} mm, M = wL^2/10")
    row("Stud " + P["stud"], "shear", 1.5 * V / stud["A"], "MPa", ct["Fv"], nd["Fv"], "V = w(0.6L - d), at d from support")
    row("Stud " + P["stud"], "deflection", dfl, "mm", a / 360.0, None, "wL^4/(145EI), limit L/360", basis="L/360")
    c = P["waler_first"] * 1000
    Mc, Vc = w_st * c ** 2 / 2.0, w_st * (c - stud["d"])
    row("Stud " + P["stud"], "bottom cantilever, bending", Mc / stud["S"], "MPa", ct["Fb"], nd["Fb"],
        f"cantilever {c:.0f} mm below first waler; also covers a butt splice at mid-span")
    row("Stud " + P["stud"], "bottom cantilever, shear", 1.5 * Vc / stud["A"], "MPa", ct["Fv"], nd["Fv"], "")
    # top of the form: the stud cantilevers above the last tie row under the liquid head of the tallest placement
    z_last = P["waler_first"] + (P["tie_rows"] - 1) * P["waler_s"]
    c_top = max(P["H_placement_max"] - z_last, 0.0)
    p_top = min(P["gamma_c"] * c_top, p)
    Mt = p_top * P["stud_s"] * (c_top * 1000) ** 2 / 6.0
    Vt = p_top * P["stud_s"] * (c_top * 1000) / 2.0
    row("Stud " + P["stud"], "top cantilever above the last tie row, bending", Mt / stud["S"], "MPa", ct["Fb"], nd["Fb"],
        f"{c_top*1000:.0f} mm of stud above the tie row at {z_last:.2f} m, liquid head {p_top:.1f} kPa at that row")
    row("Stud " + P["stud"], "top cantilever above the last tie row, shear", 1.5 * Vt / stud["A"], "MPa", ct["Fv"], nd["Fv"], "")
    wal = SEC[P["waler"]]
    R_st = w_st * a / 1000.0                  # kN stud reaction on a waler pair
    A_brg = stud["b"] * 2 * wal["b"]
    Cb = (1.5 + 0.375) / 1.5
    row("Stud " + P["stud"], "bearing on walers", R_st * 1000 / A_brg, "MPa", ct["Fcp"], nd["Fcp"] * Cb,
        f"R = {R_st:.2f} kN on {stud['b']:.0f} x {2*wal['b']:.0f} mm")
    out["R_stud"] = R_st

    # ---- 4 walers: double, continuous over ties
    b = P["tie_s"] * 1000
    w_w = p * P["waler_s"]
    S2, A2, I2 = 2 * wal["S"], 2 * wal["A"], 2 * wal["I"]
    ct, nd = caltrans(P["waler"]), nds_beam(P["waler"], 1.25)
    M = w_w * b ** 2 / 10.0
    V = w_w * (0.6 * b - wal["d"])
    dfl = w_w * b ** 4 / (145.0 * ct["E"] * I2)
    row("Waler 2-" + P["waler"], "bending", M / S2, "MPa", ct["Fb"], nd["Fb"], f"w = {w_w:.2f} kN/m, span {b:.0f} mm")
    row("Waler 2-" + P["waler"], "shear", 1.5 * V / A2, "MPa", ct["Fv"], nd["Fv"], "V = w(0.6L - d)")
    row("Waler 2-" + P["waler"], "deflection", dfl, "mm", b / 360.0, None, "limit L/360", basis="L/360")

    # ---- 5 ties
    T_tie = p * P["waler_s"] * P["tie_s"]
    row("Form tie", "tension", T_tie, "kN", P["tie_swl"], None,
        f"p x {P['waler_s']*1000:.0f} x {P['tie_s']*1000:.0f} mm; capacity = specified minimum safe working load at a safety factor of 2", basis="specified rating")
    pl = P["tie_plate"] * 1000
    A_pl = pl * 2 * wal["b"]
    Cb = (5.0 + 0.375) / 5.0
    row("Form tie", "plate washer bearing on walers", T_tie * 1000 / A_pl, "MPa", ct["Fcp"], nd["Fcp"] * Cb,
        f"{pl:.0f} mm square plate on 2 x {wal['b']:.0f} mm")
    out["T_tie"] = T_tie

    # ---- 6 uplift on the battered back form, hold-downs
    U = out["F_lat"] * P["batter"]
    out["uplift_back"] = U
    out["notes"].append(f"Battered back form: fresh concrete lifts it by F x batter = {out['F_lat']:.0f} x {P['batter']} = {U:.1f} kN/m.")

    # ---- 7 wind: strongbacks as beams on base + two kicker levels, cantilever above
    sb = SEC[P["sb"]]
    Hf, h1, h2 = P["form_h"], P["h1"], P["h2"]
    def strongback(wl):
        L1, L2, cant = h1, h2 - h1, Hf - h2
        Mc = -wl * cant ** 2 / 2.0
        Mb = (-wl * (L1 ** 3 + L2 ** 3) / 4.0 - Mc * L2) / (2 * (L1 + L2))
        Ra = wl * L1 / 2 + Mb / L1
        Rb = (wl * L1 / 2 - Mb / L1) + (wl * L2 / 2 + (Mc - Mb) / L2)
        Rc = (wl * L2 / 2 - (Mc - Mb) / L2) + wl * cant
        return dict(Mc=Mc, Mb=Mb, Ra=Ra, Rb=Rb, Rc=Rc, Vmax=max(wl * cant, wl * L2 / 2 - (Mc - Mb) / L2))
    wl = P["wind"] * P["sb_s"]
    sbr = strongback(wl)
    out["sb"] = sbr
    out["wl"] = wl
    assert abs(sbr["Ra"] + sbr["Rb"] + sbr["Rc"] - wl * Hf) < 1e-6
    ct, nd = caltrans(P["sb"]), nds_beam(P["sb"], 1.6)
    row("Strongback 2-" + P["sb"], "bending at upper kicker", abs(sbr["Mc"]) * 1e6 / (2 * sb["S"]), "MPa", ct["Fb"], nd["Fb"],
        f"wind {P['wind']} kPa x {P['sb_s']:.2f} m = {wl:.2f} kN/m; cantilever {Hf-h2:.2f} m above the upper kicker")
    row("Strongback 2-" + P["sb"], "shear", 1.5 * sbr["Vmax"] * 1000 / (2 * sb["A"]), "MPa", ct["Fv"], nd["Fv"], "")
    # ACI minimum 1.5 kN/m at top of form
    M_min = 1.5 * Hf
    M_wind = P["wind"] * Hf ** 2 / 2
    out["M_base_wind"], out["M_base_min"] = M_wind, M_min

    # ---- 8 kickers (compression only; a set on each face)
    k = SEC[P["kicker"]]
    R_up_env = wl * Hf ** 2 / 2 / h2          # upper kicker alone resists the overturning (envelope)
    out["R_up_env"] = R_up_env
    kick = {}
    def kicker(name, head, foot, R_h, L_brace):
        dy, dz = abs(foot[0] - head[0]), head[1] - foot[1]
        L = math.hypot(dy, dz)
        th = math.degrees(math.atan2(dz, dy))
        C = R_h / math.cos(math.radians(th))
        Fc_ct, r = caltrans_col(L_brace * 1000, k["d"])
        Fc_nd, _, CP = nds_col(L_brace * 1000, k["d"], NDS4D, 1.6)
        row("Kicker " + P["kicker"], name + ", compression", C, "kN", Fc_ct * k["A"] / 1000, Fc_nd * k["A"] / 1000,
            f"L = {L:.2f} m at {th:.0f} deg; braced length {L_brace:.2f} m, L/d = {r:.0f}; horizontal {R_h:.1f} kN")
        kick[name] = dict(L=L, th=th, C=C, V=C * math.sin(math.radians(th)), Hh=R_h, head=head, foot=foot, Ld=r)
        return kick[name]
    G = P["geom"]
    kf_u = kicker("front upper", G["f_head_u"], G["f_foot_u"], R_up_env, None or math.hypot(G["f_head_u"][0]-G["f_foot_u"][0], G["f_head_u"][1]-G["f_foot_u"][1]) / 2)
    kf_l = kicker("front lower", G["f_head_l"], G["f_foot_l"], sbr["Rb"], math.hypot(G["f_head_l"][0]-G["f_foot_l"][0], G["f_head_l"][1]-G["f_foot_l"][1]))
    kb_u = kicker("back upper", G["b_head_u"], G["b_foot_u"], R_up_env, math.hypot(G["b_head_u"][0]-G["b_foot_u"][0], G["b_head_u"][1]-G["b_foot_u"][1]) / 2)
    kb_l = kicker("back lower", G["b_head_l"], G["b_foot_l"], sbr["Rb"], math.hypot(G["b_head_l"][0]-G["b_foot_l"][0], G["b_head_l"][1]-G["b_foot_l"][1]))
    out["kick"] = kick
    # head connection: 2 bolts 19 mm in double shear through the two strongback members
    worst = max(kick.values(), key=lambda q: q["C"])
    Z, mode = bolt_double_shear(0.75, 5.5, 1.5, 0.0, 90.0 - worst["th"])
    Zk = 2 * Z * 1.6 * 4.44822 / 1000.0
    row("Kicker " + P["kicker"], "head connection, 2 bolts 19 mm", worst["C"], "kN", None, Zk,
        f"double shear, yield mode {mode}, Z = {Z:.0f} lb per bolt x CD 1.6")
    row("Kicker " + P["kicker"], "foot bearing on pad (perp. to grain)", worst["C"] * 1000 / k["A"], "MPa",
        caltrans("6x6")["Fcp"], NDS4D["Fcp"] * PSI, "")
    # pads
    pad = SEC[P["pad"]]
    Lpu, Lpl = P["pad_len_upper"], P["pad_len_lower"]
    for nm, kk, Lp in (("front upper", kf_u, Lpu), ("front lower", kf_l, Lpl), ("back upper", kb_u, Lpu), ("back lower", kb_l, Lpl)):
        A = pad["d"] / 1000 * Lp
        row("Kicker pad " + P["pad"], f"{nm}, soil bearing", kk["C"] / A, "kPa", P["q_soil"], None,
            f"pad {pad['d']:.0f} x {Lp*1000:.0f} mm set square to the kicker; allowable is an assumption", basis="assumed soil bearing")
    out["pad_len"] = {"front upper": Lpu, "front lower": Lpl, "back upper": Lpu, "back lower": Lpl}

    # ---- 9 hold-downs
    fw = P["form_weight"] * Hf                               # kN/m, one face
    out["fw"] = fw
    up_k_front = (kf_u["Hh"] * 0 + sbr["Rc"] * math.tan(math.radians(kf_u["th"])) + sbr["Rb"] * math.tan(math.radians(kf_l["th"]))) / P["sb_s"]
    up_k_back = (sbr["Rc"] * math.tan(math.radians(kb_u["th"])) + sbr["Rb"] * math.tan(math.radians(kb_l["th"]))) / P["sb_s"]
    f_placement = P["wind_placement"] / P["wind"]
    hd_s = P["hd_s"]
    T_back_placement = (U + f_placement * up_k_back - fw) * hd_s
    T_back_wind = (up_k_back - fw) * hd_s
    T_front_wind = (up_k_front - fw) * hd_s
    out["hd"] = dict(up_k_front=up_k_front, up_k_back=up_k_back, T_back_placement=T_back_placement, T_back_wind=T_back_wind,
                     T_front_wind=T_front_wind, s=hd_s)
    row("Hold-down to footing", "back face, during placement", T_back_placement, "kN", P["hd_swl"], None,
        f"(uplift {U:.1f} + kicker lift at {P['wind_placement']} kPa wind {f_placement*up_k_back:.1f} - form weight {fw:.1f}) kN/m x {hd_s:.2f} m; capacity = specified minimum safe working load", basis="specified rating")
    row("Hold-down to footing", "front face, empty form in design wind", max(T_front_wind, 0.0), "kN", P["hd_swl"], None,
        f"(kicker lift {up_k_front:.1f} - form weight {fw:.1f}) kN/m x {hd_s:.2f} m", basis="specified rating")
    return out


def self_weight(P=P):
    """Self-weight of one form face per m2 (kPa), from member sizes; timber 5.3 kN/m3, plywood 0.105 kPa."""
    g = 5.3e-6  # kN/m per mm2
    st, wa, sb = SEC[P["stud"]], SEC[P["waler"]], SEC[P["sb"]]
    return 0.105 + st["A"] * g / P["stud_s"] + 2 * wa["A"] * g / P["waler_s"] + 2 * sb["A"] * g / P["sb_s"] + 0.05


def geometry(P, site, bench, slope):
    """Kicker heads and feet in the section plane: (y, z), y from the stem's front face (+ to the back),
    z from the top of footing. bench and slope come from the excavated ground of the model [MODEL];
    site is the "site" of the project file: B0 (back face at the base) and the kicker feet."""
    t_form = P["ply_t"] + SEC[P["stud"]]["d"] / 1000 + SEC[P["waler"]]["d"] / 1000    # to outer face of walers
    y_sb = t_form + SEC[P["sb"]]["d"] / 2000                                           # strongback mid-depth
    B0 = site["B0"]
    yb = lambda z: B0 - P["batter"] * z
    g = dict(t_form=t_form, y_sb=y_sb, B0=B0, bench=bench, slope=slope)
    g["f_head_u"], g["f_head_l"] = (-y_sb, P["h2"]), (-y_sb, P["h1"])
    g["f_foot_u"], g["f_foot_l"] = (site["foot_front_upper_y"], bench), (site["foot_front_lower_y"], bench)
    g["b_head_u"], g["b_head_l"] = (yb(P["h2"]) + y_sb, P["h2"]), (yb(P["h1"]) + y_sb, P["h1"])
    y0, z0, m = slope
    # upper back kicker square to the slope: foot of the perpendicular from the head
    hy, hz = g["b_head_u"]
    ty, tz = 1 / math.hypot(1, m), m / math.hypot(1, m)          # along the slope, upward
    d = (hy - y0) * ty + (hz - z0) * tz
    g["b_foot_u"] = (y0 + d * ty, z0 + d * tz)
    yl = site["foot_back_lower_y"]
    g["b_foot_l"] = (yl, z0 + m * (yl - y0))
    return g


if PRJ:
    P["form_weight"] = round(self_weight(P), 2)

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit("design.py has no command line of its own: run rebuild.py, which measures the site first.")
    d = design()
    print(f"ACI 347R-14 equation: {d['ccp_eq']:.1f} kPa -> design {d['p']:.0f} kPa; full pressure below {d['head_full']:.2f} m of head; "
          f"hydrostatic at base would be {d['hydrostatic_at_base']:.0f} kPa; F = {d['F_lat']:.0f} kN/m per face")
    print(f"plywood allowable pressure at this stud spacing: {d['ply_p_allow']:.1f} kPa; form self-weight {P['form_weight']} kPa per face")
    print(f"strongback: {d['sb']}")
    print(f"overturning at base: wind {d['M_base_wind']:.1f} kN.m/m vs ACI minimum {d['M_base_min']:.1f} kN.m/m; upper kicker envelope {d['R_up_env']:.1f} kN")
    for k, v in d["kick"].items():
        print(f"  kicker {k}: L={v['L']:.2f} th={v['th']:.1f} C={v['C']:.1f} V={v['V']:.1f} head={tuple(round(x,3) for x in v['head'])} foot={tuple(round(x,3) for x in v['foot'])}")
    print("hold-downs:", {k: round(v, 2) for k, v in d["hd"].items()})
    print(f"{'group':<24}{'check':<44}{'demand':>9} {'unit':<5}{'capacity':>9}{'D/C':>6}  {'basis':<22}{'older CT':>9}{'D/C':>6}")
    for r in d["rows"]:
        f = lambda x: "   -  " if x is None else f"{x:6.2f}"
        g = lambda x: "     -   " if x is None else f"{x:9.2f}"
        print(f"{r['group']:<24}{r['item']:<44}{r['demand']:9.2f} {r['unit']:<5}{g(r['cap_p'])}{f(r['r_p'])}  {r['basis']:<22}{g(r['cap_l'])}{f(r['r_l'])}")
    for n in d["notes"]:
        print("note:", n)
    print("rate table (Cc, T, Rmax):", [(a, b, round(c, 2)) for a, b, c in d["rate_table"]])
