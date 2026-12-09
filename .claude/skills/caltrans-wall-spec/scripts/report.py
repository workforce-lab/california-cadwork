"""Write the design note (README.md) of a wall-form design from the element list and the design check.

    python -I report.py ELEMENTS.pkl ZONES.pkl OUT_README.md

The method's text is here. The passages about one wall, its model and its plans come from "note" in
the project file, as format strings that take the values in V below.
"""
import sys, re, pickle, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import design as D
import forms as F
import project

PRJ = project.need()
NOTE = PRJ["note"]
d = pickle.load(open(sys.argv[1], "rb"))
zones = pickle.load(open(sys.argv[2], "rb"))
el, site, meta, des, P = d["el"], d["site"], d["meta"], d["design"], d["P"]
Lu, Hf = meta["Lu"], meta["Hf"]
IFC = PRJ["output_ifc"]
SRC = PRJ["source_ifc"]
NOM = {"2x4": (2, 4), "2x6": (2, 6), "2x8": (2, 8), "2x12": (2, 12), "6x6": (6, 6), "6x12": (6, 12)}
WORDS = {1: "once", 2: "twice"}
NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]
times = lambda n: WORDS.get(n, "%s times" % NUM[n])
mm = lambda x: "%.0f mm" % (x * 1000)

# ---------------------------------------------------------------- quantities
rows = collections.OrderedDict()
for e in el:
    r = rows.setdefault((e["group"], e["name"]), dict(n=0, L=0.0, area=0.0, vol=0.0))
    r["n"] += 1
    if e["cls"] == "IFCPLATE":
        if e["shape"] == "poly":
            p = e["poly"]; a = 0.5 * abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))))
        else:
            a = e["L"] * e["ydim"]
        r["area"] += a
    else:
        r["L"] += e["L"]
        r["vol"] += e["L"] * e["xdim"] * e["ydim"] * (0.785398 if e["shape"] == "circle" else 1.0)
lumber = collections.OrderedDict()
for (grp, name), r in rows.items():
    m = re.search(r"\b(\d+x\d+)\b", name)
    if m and "rod" not in name:
        q = lumber.setdefault(m.group(1), dict(n=0, L=0.0, vol=0.0))
        q["n"] += r["n"]; q["L"] += r["L"]; q["vol"] += r["vol"]
ply_area = sum(r["area"] for (g_, n_), r in rows.items() if g_ == "sheathing")
tw0, tw1 = site["tow0"], site["tow1"]
twm = (tw0 + tw1) / 2
sec_area = (site["B0"] + site["NECK_Y"]) / 2 * (twm - site["NECK_DROP"]) + (site["NECK_Y"] + site["CORB_Y"]) / 2 * (site["NECK_DROP"] - site["CORB_DROP"]) + site["CORB_Y"] * site["CORB_DROP"]
vol_conc = sec_area * Lu
q_ = (1 + P["batter"] ** 2) ** 0.5
contact = Lu * (twm + (twm - site["NECK_DROP"]) * q_ + ((site["CORB_Y"] - site["NECK_Y"]) ** 2 + (site["NECK_DROP"] - site["CORB_DROP"]) ** 2) ** 0.5 + site["CORB_DROP"])
kick = des["kick"]
kk = meta["kick"]
def rng(face, key):
    v = [k[key] for k in kk if k["face"].startswith(face)]
    return (min(v), max(v))
n_groups = len(F.GROUPS)
n_psets = len({F.pset_key(e) for e in el})
n_guids = len(el) + 6 + 4 * 2 + 1 + n_groups + 2 + 2 * n_psets   # project, site, building, 3 aggregations; per face its storey, its placement, their aggregation and the containment; the context containment; a material per kind; context 2; per property set 2

# values for the format strings of the project file
V = dict(ifc=IFC, src=SRC, length=zones["length"], Lu=Lu, Hf=Hf, O0=site["O"][0], O1=site["O"][1], O2=site["O"][2], tow0=tw0, tow1=tw1,
         H=P["H_placement_max"], bench=-site["bench"], slope_inv=1 / site["slope"], n_el=len(el),
         kick_back_upper_C=kick["back upper"]["C"], stopend=des["F_lat"] * sec_area / twm)

W = []
w = W.append
w("# " + NOTE["title"])
w("")
w(NOTE["version"])
w("")
w(NOTE["intro"].format(**V) + " "
  "The forms are built the standard job-built way. Plywood panels sit on studs and double walers, through ties hold the two faces together, "
  "and strongbacks with timber kickers hold the forms plumb. This folder holds the structural check and two figures. "
  "The components are in `%s`. The scripts that build all of it are in the skill `caltrans-wall-spec`, in `.claude/skills/`." % os.path.relpath(IFC, PRJ["output_dir"]).replace(os.sep, "/"))
w("")
w("Status: a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction.")
w("")
w("![Typical section of the wall forms](%s)" % PRJ["figures"]["section"])
w("")
w("![The placement on the wall and ground of the source model](%s)" % PRJ["figures"]["view3d"])
w("")
w("## The wall, as the model has it")
w("")
w(("All numbers in this section are measured in `%s`, in the file's own coordinates (metres)." % SRC) + NOTE["model_lead_extra"].format(**V))
w("")
for b in NOTE["wall"]:
    w(b.format(**V))
w("- The exposed face of the stem is vertical. The back face is battered. The stem is %.0f mm thick at the base and %.0f mm under the corbel, "
  "and the corbel at the top is %.0f mm wide and %.0f mm high over a 45 degree chamfer." % (site["B0"] * 1000, site["NECK_Y"] * 1000, site["CORB_Y"] * 1000, site["CORB_DROP"] * 1000))
w("- The footing under the placement is %.2f m wide and %.2f m thick, with a toe of %.2f m in front of the exposed face, a heel of %.2f m behind the stem, and a key." % (
    site["HEEL"] - site["TOE"], -site["FT_BOT"], -site["TOE"], site["HEEL"] - site["B0"]))
w("- The footing steps down %s, so the stem height changes along the wall:" % times(len(zones["zones"]) - 1))
w("")
w("| Top of footing (z) | Length of wall | Stem height |")
w("|---|---|---|")
for z in zones["zones"]:
    w("| %.1f m | %.0f m | %.2f to %.2f m |" % (z["base"], z["s1"] - z["s0"], z["hmin"], z["hmax"]))
w("")
w(NOTE["ground"].format(**V))
w("")
w("## The placement")
w("")
w(("The file holds the forms of one placement, %.2f m long: %s plywood sheets along the wall and %s up, a form %.2f m high. " % (
    Lu, NUM[P["sheets_along"]], NUM[P["sheet_rows"]], Hf)) + NOTE["unit"].format(**V))
w("")
w("| Component | Size | Spacing | Pieces in the unit |")
w("|---|---|---|---|")
def cnt(sub):
    return sum(r["n"] for (g_, n_), r in rows.items() if sub in n_)
L_ = F.LAB
w("| Sheathing | %s Plyform Class I, %.2f by %.2f m, face grain across the studs | | %d sheets and strips, %.0f m2 |" % (
    L_["ply_size"], P["sheet_h"], P["sheet_w"], cnt("sheathing"), ply_area))
w("| Studs | %s | %s (%.0f in) | %d |" % (P["stud"], mm(P["stud_s"]), P["stud_s"] / D.IN, cnt("stud " + P["stud"])))
w("| Walers | two %s, %s apart | %s (%.0f in), first row %s above the footing; %d rows on the exposed face, %d on the back | %d |" % (
    P["waler"], mm(P["waler_gap"]), mm(P["waler_s"]), P["waler_s"] / D.IN, mm(P["waler_first"]), len(meta["rows"]), P["tie_rows"], cnt("waler")))
w("| Form ties | %s threaded rod system, safe working load %.0f kN or more | %.0f by %.0f mm, %d rows | %d |" % (
    F.ROD, P["tie_swl"], P["waler_s"] * 1000, P["tie_s"] * 1000, P["tie_rows"], cnt("tie " + F.ROD)))
w("| Strongbacks | two %s, %s apart on spacer blocks | %.2f m | %d |" % (P["sb"], mm(P["sb_gap"]), P["sb_s"], cnt("strongback")))
w("| Upper kickers | %s, %.2f m long on the exposed side, %.2f to %.2f m on the fill side | %.2f m, head %.2f m above the footing | %d |" % (
    P["kicker"], rng("front", "Lup")[0], rng("back", "Lup")[0], rng("back", "Lup")[1], P["sb_s"], P["h2"], cnt("kicker %s, upper" % P["kicker"])))
w("| Lower kickers | %s, %.2f m long on the exposed side, %.2f to %.2f m on the fill side | %.2f m, head %.2f m above the footing | %d |" % (
    P["kicker"], rng("front", "Llo")[0], rng("back", "Llo")[0], rng("back", "Llo")[1], P["sb_s"], P["h1"], cnt("kicker %s, lower" % P["kicker"])))
w("| Kicker lacing | 2x6: a web each side from the upper kicker's mid-length down to the lower kicker, a runner along each line of upper kickers, sway braces in the end bays | | %d |" % cnt("lacing"))
w("| Kicker pads and stakes | %s pad, %.2f m long under an upper kicker and %.2f m under a lower one, set square to the kicker; two 2x4 stakes behind each | | %d pads, %d stakes |" % (
    P["pad"], P["pad_len_upper"], P["pad_len_lower"], cnt("kicker pad"), cnt("stake")))
w("| Sole plates and hold-downs | %s plate under the studs; %s rods from the bottom waler to anchors in the footing, %.0f kN or more | hold-downs at %.2f m on each face | %d plates, %d rods |" % (
    P["stud"], F.ROD, P["hd_swl"], P["hd_s"], cnt("sole plate"), cnt("hold-down")))
w("| Corbel form | 45 degree soffit strip and a side strip of Plyform, 2x4 cleats, 2x4 spreaders across the top | cleats at %s, spreaders at %.2f m | %d cleats, %d spreaders |" % (
    mm(P["tie_s"]), 2 * P["tie_s"], cnt("corbel cleat"), cnt("top spreader")))
w("")
w("Quantities of the unit, derived from the %d components: %.0f m2 of sheathing for %.0f m2 of formed face, and %.1f m3 of lumber:" % (len(el), ply_area, contact, sum(q["vol"] for q in lumber.values())))
w("")
w("| Lumber | Pieces | Total length | Board feet |")
w("|---|---|---|---|")
for size, q in sorted(lumber.items(), key=lambda kv: (NOM[kv[0]][0], NOM[kv[0]][1])):
    bf = NOM[size][0] * NOM[size][1] / 12.0 * q["L"] / 0.3048
    w("| %s | %d | %.0f m | %.0f |" % (size, q["n"], q["L"], bf))
w("")
w("The placement itself is %.0f m3 of concrete. At the design rate of %.1f m/h it takes about %.0f hours." % (vol_conc, P["R"], twm / P["R"]))
w("")
w("## Design basis")
w("")
w("Each value names its source. \"Read\" means the document was opened on 30 November 2026. \"Recalled\" means the value was not read from its source that day and has to be confirmed before anyone relies on it.")
w("")
w("| Item | Value | Source |")
w("|---|---|---|")
w("| Lateral pressure of fresh concrete | %.1f kPa from the equation, %.0f kPa used. Wall more than 4.2 m tall, placed at less than 2.1 m/h: CCPmax = Cc Cw [7.2 + 1156/(T + 17.8) + 244 R/(T + 17.8)], at least 30 Cw kPa, at most the liquid head | ACI 347R-14, eq. 4.2.2.1b(c), read |" % (des["ccp_eq"], des["p"]))
w("| Chemistry coefficient Cc | %.1f: a blend with less than 40 percent fly ash and no retarder, or Type I, II or III cement with a retarder | ACI 347R-14, Table 4.2.2.1a(b), read. The mix is an assumption |" % P["Cc"])
w("| Unit weight coefficient Cw | %.1f, for concrete of 2,240 to 2,400 kg/m3; unit weight taken as %.2f kN/m3 | ACI 347R-14, Table 4.2.2.1a(c), read |" % (P["Cw"], P["gamma_c"]))
w("| Concrete temperature T and placing rate R | %.0f deg C and %.1f m/h | assumptions; the table below gives the rate for other cases |" % (P["T_c"], P["R"]))
w("| Limits of the pressure equation | slump of 175 mm or less, internal vibration no deeper than 1.2 m. With self-consolidating concrete or pumping from the base the form takes the full liquid head, %.0f kPa at the base of the tallest placement, plus 25 percent when pumped | ACI 347R-14, Table 4.2.2.1b and 4.2.2.4, read |" % des["hydrostatic_at_base"])
w("| Wind on the form | %.2f kPa (20 psf), either direction | assumption; ACI 347R-14, 4.2.3.1, asks for not less than 0.72 kPa, read |" % P["wind"])
w("| Minimum bracing load | 1.5 kN/m of wall at the top of the form. Wind governs: %.0f kN m/m against %.0f kN m/m about the base | ACI 347R-14, 4.2.3.3, read |" % (des["M_base_wind"], des["M_base_min"]))
w("| Wind taken together with placing | %.2f kPa | assumption |" % P["wind_placement"])
w("| Sheathing | Plyform Class I, 3/4 in, face grain across supports: I = 0.199 in4/ft, KS = 0.455 in3/ft, Ib/Q = 7.187 in2/ft; Fb = 1,930 psi, rolling shear 72 psi, E = 1,650,000 psi, Ee = 1,500,000 psi | APA Form V345, read |")
w("| Lumber | Douglas Fir-Larch No. 2. Stresses of the NDS with a load duration factor of 1.25 for concrete pressure and 1.6 for wind | Caltrans Falsework Manual 5-2.03 (September 2023), read: timber stresses follow the NDS, as Standard Specifications 48-2.02B(3)(b) specifies, with 1.25 for a load of about 7 days. The NDS 2018 values themselves are recalled |")
w("| Shear in beams | uniform load within the beam depth of the support is left out | Caltrans Falsework Manual 5-2.04C and NDS 3.4.3, read in the manual |")
w("| Second check of the lumber | fixed stresses of earlier Caltrans falsework specifications: bending 1,500 psi for a nominal depth of 8 in or less and 1,800 psi above, shear 140 psi, compression perpendicular to grain 450 psi, compression parallel 480,000/(L/d)^2 psi | recalled. Not a requirement today; kept as a stricter cross-check |")
w("| Form ties and anchors | safety factor 2.0 on the ultimate strength | ACI 347R-14, Table 4.4, read |")
w("| Soil under the kicker pads | %.0f kPa (1,500 psf) allowable | assumption, to be verified on site |" % P["q_soil"])
w("")
w("## The check")
w("")
w("Demand over capacity, for the tallest placement (%.2f m). A ratio of 1.00 is the limit. The last column is the second check against the older Caltrans stresses." % P["H_placement_max"])
w("")
w("| Component | Check | Demand | Capacity | Ratio | Capacity from | Older Caltrans ratio |")
w("|---|---|---|---|---|---|---|")
for r in des["rows"]:
    w("| %s | %s | %.2f %s | %.2f %s | %.2f | %s | %s |" % (r["group"], r["item"], r["demand"], r["unit"], r["cap_p"], r["unit"], r["r_p"], r["basis"],
                                                     "" if r["r_l"] is None else "%.2f" % r["r_l"]))
w("")
w("How each demand is found:")
w("")
w("- Pressure: liquid head for the top %.2f m of the placement, then %.0f kPa down to the footing. One face takes %.0f kN per metre of wall." % (des["head_full"], des["p"], des["F_lat"]))
w("- Sheathing, studs and walers are continuous over three or more spans: M = w L^2 / 10, V = 0.6 w L less the load within the member depth of the support, deflection w L^4 / (145 E I) against L/360. "
  "The sheathing also takes its shear deflection, by the APA equation.")
w("- A tie carries the pressure on %.0f by %.0f mm: %.1f kN." % (P["waler_s"] * 1000, P["tie_s"] * 1000, des["T_tie"]))
w("- A strongback is a beam on the sole plate and the two kickers, with %.2f m of form cantilevering above the upper kicker. Under wind it takes %.2f kN/m." % (Hf - P["h2"], des["wl"]))
w("- A kicker works in compression only, so each face has its own set. The upper kicker is sized as if it took the whole overturning alone: %.1f kN horizontal. "
  "The upper kickers are laced at mid-length in both directions, which halves their buckling length. Without lacing the %.2f m kicker has L/d = %.0f, more than the limit of 50." % (
      des["R_up_env"], rng("front", "Lup")[1], rng("front", "Lup")[1] * 1000 / D.SEC[P["kicker"]]["d"]))
w("- A kicker head is held by two 19 mm bolts in double shear between the two members of the strongback (NDS yield limit equations).")
w("- A hold-down on the back face carries, over %.2f m of wall, the lift of the fresh concrete on the battered form plus the lift of the kickers under the wind taken with placing, less the weight of the form." % P["hd_s"])
w("- The two members of a strongback are blocked apart at 1.2 m or closer, so that the pair bends as one stable beam.")
w("")
w("## Placing rate for other conditions")
w("")
w("The forms are good for %.0f kPa. The placing rate that keeps the pressure at or under that, in m/h, by ACI 347R-14 eq. 4.2.2.1b(c):" % des["p"])
w("")
w("| Concrete temperature | Cc = 1.0 | Cc = 1.2 | Cc = 1.4 |")
w("|---|---|---|---|")
tbl = {(a, b): c for a, b, c in des["rate_table"]}
for T in (10, 15, 20, 25, 30):
    w("| %d deg C | %s | %s | %s |" % (T, *[("%.1f" % tbl[(cc, T)]) if tbl[(cc, T)] >= 0.05 else "none" for cc in (1.0, 1.2, 1.4)]))
w("")
w("Cc = 1.0: Type I, II or III cement, no retarder. Cc = 1.2: the same with a retarder, or a blend with less than 40 percent fly ash or 70 percent slag and no retarder. "
  "Cc = 1.4: such a blend with a retarder. A retarder here is any admixture that delays setting, a high-range water reducer included. The equation holds up to 4.5 m/h.")
w("")
w("## What the check found")
w("")
hd = des["hd"]
w("- The pressure stays at %.0f kPa only while the placing rate is held. At full liquid head the base of the tallest placement would see %.0f kPa, more than %s what the forms are built for. "
  "So: no self-consolidating concrete, no pumping from the base, and the rate of the table above." % (
      des["p"], des["hydrostatic_at_base"], times(int(des["hydrostatic_at_base"] / des["p"]))))
w("- The battered back form floats. Fresh concrete pushes it up with %.1f kN per metre of wall, and one face of form weighs %.1f kN/m. "
  "The hold-downs to the footing take the difference: %.1f kN each at %.2f m while the concrete is placed." % (des["uplift_back"], des["fw"], hd["T_back_placement"], P["hd_s"]))
w("- A kicker that pushes also lifts. In the design wind the kickers lift an empty form by %.1f kN/m on the exposed face, so that face has hold-downs too." % hd["up_k_front"])
w("- Wind sizes the bracing, not the minimum load of ACI. The strongbacks are two %s because %.2f m of form cantilevers above the upper kicker." % (P["sb"], Hf - P["h2"]))
if rng("front", "Lup")[1] > P["stock_len_ft"] * 12 * D.IN:
    w("- The kickers on the exposed side are long, %.2f m, longer than common stock lengths, so they are a special order or a splice at the laced mid-length. They work only with their lacing." % rng("front", "Lup")[1])
worst = max(des["rows"], key=lambda r: r["r_p"])
if worst["group"].startswith("Kicker pad"):
    w("- The tightest check is the soil under the upper kicker pads, %.2f, and it rests on an assumed bearing value." % worst["r_p"])
else:
    w("- The tightest check is %s, %s: %.2f." % (worst["group"], worst["item"], worst["r_p"]))
for b in NOTE["findings"]:
    w(b.format(**V))
w("")
w("## Not designed here")
w("")
for b in NOTE["not_designed"]:
    w(b.format(**V))
w("")
w("## The IFC file")
w("")
w("`%s` is IFC 4.3 (IFC4X3_ADD2), in metres, in the frame of `%s`, with the same IfcMapConversion. It was written as text by `forms.py` of the skill `caltrans-wall-spec`; no CAD program was involved." % (IFC, SRC))
w("")
w("- The %d components are in the wall's building, \"%s\", in a storey for each face of the wall, \"%s\" and \"%s\", each with the sub-storey \"%s\". The IFC Structure panel of the cadwork BIM Viewer turns each face or placement off; the IFC Type panel turns each kind of component off by its class." % (
    len(el), L_["building"], F.FACE_STOREY["back"], F.FACE_STOREY["front"], F.PLACEMENT_STOREY))
w("- The form ties and top spreaders are with the front face, the form set second, which closes the wall. This is a choice of the method, not a rule from a source.")
w("- The building also holds a copy of the stem and footing of this placement, so that the file reads on its own. Turn them off with the IfcWall and IfcFooting lights of the IFC Type panel when the file is shown together with the source model.")
w("- Classes: the sheathing is IfcPlate (SHEET). Everything else is IfcMember: STUD for studs and cleats, PLATE for sole plates, MEMBER for walers, strongbacks and spreaders, BRACE for kickers and lacing, TIEBAR for ties and hold-downs, and USERDEFINED for pads (SILL PAD) and stakes (STAKE).")
w("- Each component carries the property set %s: component, size, material, spacing, the design pressure and wind, the governing demand/capacity ratio and its check, and the status." % L_["pset"])
w("- Each GlobalId is derived from the component's place in the build, so a rebuild keeps the GlobalIds as long as the layout stays the same.")
w("")
w(NOTE["checks_heading"])
w("")
w("- No two components overlap by more than 1 mm, ties through sheathing aside, and no component reaches into the concrete of the stem or footing (`check.py` of the skill).")
w("- Every reference in the file points to an entity that exists, and the %d GlobalIds are unique." % n_guids)
for b in NOTE["checks"]:
    w(b.format(**V))
w("")
w("## How to rebuild")
w("")
prj_rel = PRJ["output_dir"] + "/" + os.path.basename(PRJ["_path"])
w("The skill `caltrans-wall-spec`, in `.claude/skills/`, holds the scripts and says how to change the design. The design values of this wall are in "
  "`%s`. One command, run from the root of the repository with a Python that has numpy, scipy and matplotlib, rebuilds the IFC, runs the checks, "
  "draws the figures and writes this note:" % os.path.basename(PRJ["_path"]))
w("")
w("```")
w("python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py --project %s" % prj_rel)
w("```")
w("")
w("The method and the check are in `design.py` of the skill. `forms.py` places the components and writes the IFC, and `ifctext.py` reads the source model as text, "
  "so the source model is never rewritten. The entity numbers #%d, #%d and #%d in `%s` name elements of `%s`; check them if that file is rebuilt." % (
      PRJ["elements"]["stem"], PRJ["elements"]["footing"], PRJ["elements"]["ground"], os.path.basename(PRJ["_path"]), SRC))
w("")
w("## Sources")
w("")
src_list = [
    "ACI Committee 347, Guide to Formwork for Concrete, ACI 347R-14, excerpt of ACI University: https://www.concrete.org/Portals/0/Files/PDF/CEU-347R-14.pdf",
    "APA, Concrete Forming Design/Construction Guide, Form V345: https://www.apawood.org/guides-tools-training/technical-document-library/technical-guides/concrete-forming-designconstruction-guide/",
    "Caltrans, Falsework Manual, chapter 5, Analysis, September 2023: https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/falsework/fw-chpt05-a11y.pdf",
    "American Wood Council, National Design Specification for Wood Construction, 2018, with its Supplement. Not opened for this note.",
] + [b.format(**V) for b in NOTE["sources"]] + ["`%s` in this repository." % SRC]
for i, b in enumerate(src_list, 1):
    w("%d. %s" % (i, b))
w("")
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write("\n".join(W))
print("wrote", sys.argv[3], len(W), "lines")
print("GlobalIds claimed:", n_guids)
