"""Write the design note (README.md) of the RW3 wall forms from the element list and the design check.

    python -I rw3_report.py ELEMENTS.pkl ZONES.pkl OUT_README.md
"""
import sys, re, pickle, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import rw3_design as D

d = pickle.load(open(sys.argv[1], "rb"))
zones = pickle.load(open(sys.argv[2], "rb"))
el, site, meta, des, P = d["el"], d["site"], d["meta"], d["design"], d["P"]
Lu, Hf = meta["Lu"], meta["Hf"]
IFC = "merced_sr99_lexo_ifc43_rw3_wall_forms.ifc"
SRC = "merced_sr99_lexo_ifc43_preliminary_r2.ifc"
NOM = {"2x4": (2, 4), "2x6": (2, 6), "2x8": (2, 8), "2x12": (2, 12), "6x6": (6, 6), "6x12": (6, 12)}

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

W = []
w = W.append
w("# RW3 wall forms")
w("")
w("v0.1, 30 November 2026")
w("")
w("Wall forms for the stem of Retaining Wall 3 (RW3) of the MER99 corridor model: the falsework that holds the fresh concrete of one stem pour. "
  "The forms are built the standard job-built way. Plywood panels sit on studs and double walers, through ties hold the two faces together, "
  "and strongbacks with timber kickers hold the forms plumb. This folder holds the structural check and two figures. "
  "The components are in `../%s`. The scripts that build all of it are in the skill `caltrans-wall-spec`, in `.claude/skills/`." % IFC)
w("")
w("Status: a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction.")
w("")
w("![Typical section of the wall forms](rw3_wall_forms_typical_section.png)")
w("")
w("![The pour unit on the wall and ground of the corridor model](rw3_wall_forms_3d.png)")
w("")
w("## The wall, as the model has it")
w("")
w("All numbers in this section are measured in `%s`, in the file's own coordinates (metres). The contract plans, `Contract_Plans_Merced_Rte_99.pdf`, "
  "are named where they add a fact." % SRC)
w("")
w("- RW3 is the building \"Retaining Wall 3 NB east\". Its stem is the element \"NB retaining wall new\", GlobalId `1VkYhYBzP5he5oBHdiNsSb` (#7390), "
  "and its footing is \"NB retaining wall footing new\", GlobalId `1$REUiTPb67xnr_k7MXT4k` (#8832).")
w("- The plans call RW3 a Type 1 retaining wall, 304.202 m long, on the \"RW3\" layout line from station 21+06.000 to 24+08.202 (sheet R-11, PDF page 176). "
  "The exposed face takes an architectural surface, a cobblestone texture in stained concrete (retaining wall details, PDF page 205). "
  "The stem element of the model is %.0f m long along its exposed face, longer than the plans' RW3. The forms follow the model." % zones["length"])
w("- The exposed face of the stem is vertical. The back face is battered. The stem is %.0f mm thick at the base and %.0f mm under the corbel, "
  "and the corbel at the top is %.0f mm wide and %.0f mm high over a 45 degree chamfer." % (site["B0"] * 1000, site["NECK_Y"] * 1000, site["CORB_Y"] * 1000, site["CORB_DROP"] * 1000))
w("- The footing under the pour unit is %.2f m wide and %.2f m thick, with a toe of %.2f m in front of the exposed face, a heel of %.2f m behind the stem, and a key." % (
    site["HEEL"] - site["TOE"], -site["FT_BOT"], -site["TOE"], site["HEEL"] - site["B0"]))
w("- The footing steps down three times, so the stem height changes along the wall:")
w("")
w("| Top of footing (z) | Length of wall | Stem height |")
w("|---|---|---|")
for z in zones["zones"]:
    w("| %.1f m | %.0f m | %.2f to %.2f m |" % (z["base"], z["s1"] - z["s0"], z["hmin"], z["hmax"]))
w("")
w("- The ground around the wall is the excavated ground of the model, the element \"SR 99 NB terrain\" (#384518). In front of the exposed face it is a flat bench, "
  "%.2f m below the top of footing and more than 8 m wide. Behind the heel it is a cut slope of 1 : %.2f in the 1950 embankment, about 4 m high." % (-site["bench"], 1 / site["slope"]))
w("")
w("## The pour unit")
w("")
w("The file holds the forms of one pour, %.2f m long: six plywood sheets along the wall and seven up, a form %.2f m high. "
  "The unit starts at the first footing step, at the point (%.3f, %.3f, %.3f) on the exposed face at the top of footing, and runs north-west along the wall, "
  "which is straight there. The stem is %.2f m tall at the start of the unit and %.2f m at its end, the tallest stretch of clean, straight wall. "
  "The check below is made for a pour of %.2f m, the tallest stem in the model, so the same forms serve every pour of RW3 with fewer rows." % (
      Lu, Hf, site["O"][0], site["O"][1], site["O"][2], tw0, tw1, P["H_pour_max"]))
w("")
w("| Component | Size | Spacing | Pieces in the unit |")
w("|---|---|---|---|")
def cnt(sub):
    return sum(r["n"] for (g_, n_), r in rows.items() if sub in n_)
w("| Sheathing | 19 mm (3/4 in) Plyform Class I, 1.22 by 2.44 m, face grain across the studs | | %d sheets and strips, %.0f m2 |" % (cnt("sheathing"), ply_area))
w("| Studs | 2x6 | 203 mm (8 in) | %d |" % cnt("stud 2x6"))
w("| Walers | two 2x8, 25 mm apart | 610 mm (24 in), first row 305 mm above the footing; 14 rows on the exposed face, 13 on the back | %d |" % cnt("waler"))
w("| Form ties | 13 mm threaded rod system, safe working load 30 kN or more | 610 by 610 mm, 13 rows | %d |" % cnt("tie 13"))
w("| Strongbacks | two 2x12, 140 mm apart on spacer blocks | 2.44 m | %d |" % cnt("strongback"))
w("| Upper kickers | 6x6, %.2f m long on the exposed side, %.2f to %.2f m on the fill side | 2.44 m, head 6.10 m above the footing | %d |" % (
    rng("front", "Lup")[0], rng("back", "Lup")[0], rng("back", "Lup")[1], cnt("kicker 6x6, upper")))
w("| Lower kickers | 6x6, %.2f m long on the exposed side, %.2f to %.2f m on the fill side | 2.44 m, head 3.05 m above the footing | %d |" % (
    rng("front", "Llo")[0], rng("back", "Llo")[0], rng("back", "Llo")[1], cnt("kicker 6x6, lower")))
w("| Kicker lacing | 2x6: a web each side from the upper kicker's mid-length down to the lower kicker, a runner along each line of upper kickers, sway braces in the end bays | | %d |" % cnt("lacing"))
w("| Kicker pads and stakes | 6x12 pad, 1.22 m long under an upper kicker and 0.61 m under a lower one, set square to the kicker; two 2x4 stakes behind each | | %d pads, %d stakes |" % (cnt("kicker pad"), cnt("stake")))
w("| Sole plates and hold-downs | 2x6 plate under the studs; 13 mm rods from the bottom waler to anchors in the footing, 20 kN or more | hold-downs at 1.22 m on each face | %d plates, %d rods |" % (cnt("sole plate"), cnt("hold-down")))
w("| Corbel form | 45 degree soffit strip and a side strip of Plyform, 2x4 cleats, 2x4 spreaders across the top | cleats at 610 mm, spreaders at 1.22 m | %d cleats, %d spreaders |" % (cnt("corbel cleat"), cnt("top spreader")))
w("")
w("Quantities of the unit, derived from the %d components: %.0f m2 of sheathing for %.0f m2 of formed face, and %.1f m3 of lumber:" % (len(el), ply_area, contact, sum(q["vol"] for q in lumber.values())))
w("")
w("| Lumber | Pieces | Total length | Board feet |")
w("|---|---|---|---|")
for size, q in sorted(lumber.items(), key=lambda kv: (NOM[kv[0]][0], NOM[kv[0]][1])):
    bf = NOM[size][0] * NOM[size][1] / 12.0 * q["L"] / 0.3048
    w("| %s | %d | %.0f m | %.0f |" % (size, q["n"], q["L"], bf))
w("")
w("The pour itself is %.0f m3 of concrete. At the design rate of %.1f m/h it takes about %.0f hours." % (vol_conc, P["R"], twm / P["R"]))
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
w("| Limits of the pressure equation | slump of 175 mm or less, internal vibration no deeper than 1.2 m. With self-consolidating concrete or pumping from the base the form takes the full liquid head, %.0f kPa at the base of the tallest pour, plus 25 percent when pumped | ACI 347R-14, Table 4.2.2.1b and 4.2.2.4, read |" % des["hydrostatic_at_base"])
w("| Wind on the form | %.2f kPa (20 psf), either direction | assumption; ACI 347R-14, 4.2.3.1, asks for not less than 0.72 kPa, read |" % P["wind"])
w("| Minimum bracing load | 1.5 kN/m of wall at the top of the form. Wind governs: %.0f kN m/m against %.0f kN m/m about the base | ACI 347R-14, 4.2.3.3, read |" % (des["M_base_wind"], des["M_base_min"]))
w("| Wind taken together with placing | %.2f kPa | assumption |" % P["wind_pour"])
w("| Sheathing | Plyform Class I, 3/4 in, face grain across supports: I = 0.199 in4/ft, KS = 0.455 in3/ft, Ib/Q = 7.187 in2/ft; Fb = 1,930 psi, rolling shear 72 psi, E = 1,650,000 psi, Ee = 1,500,000 psi | APA Form V345, read |")
w("| Lumber | Douglas Fir-Larch No. 2. Stresses of the NDS with a load duration factor of 1.25 for concrete pressure and 1.6 for wind | Caltrans Falsework Manual 5-2.03 (September 2023), read: timber stresses follow the NDS, as Standard Specifications 48-2.02B(3)(b) specifies, with 1.25 for a load of about 7 days. The NDS 2018 values themselves are recalled |")
w("| Shear in beams | uniform load within the beam depth of the support is left out | Caltrans Falsework Manual 5-2.04C and NDS 3.4.3, read in the manual |")
w("| Second check of the lumber | fixed stresses of earlier Caltrans falsework specifications: bending 1,500 psi for a nominal depth of 8 in or less and 1,800 psi above, shear 140 psi, compression perpendicular to grain 450 psi, compression parallel 480,000/(L/d)^2 psi | recalled. Not a requirement today; kept as a stricter cross-check |")
w("| Form ties and anchors | safety factor 2.0 on the ultimate strength | ACI 347R-14, Table 4.4, read |")
w("| Soil under the kicker pads | %.0f kPa (1,500 psf) allowable | assumption, to be verified on site |" % P["q_soil"])
w("")
w("## The check")
w("")
w("Demand over capacity, for the tallest pour (%.2f m). A ratio of 1.00 is the limit. The last column is the second check against the older Caltrans stresses." % P["H_pour_max"])
w("")
w("| Component | Check | Demand | Capacity | Ratio | Capacity from | Older Caltrans ratio |")
w("|---|---|---|---|---|---|---|")
for r in des["rows"]:
    w("| %s | %s | %.2f %s | %.2f %s | %.2f | %s | %s |" % (r["group"], r["item"], r["demand"], r["unit"], r["cap_p"], r["unit"], r["r_p"], r["basis"],
                                                     "" if r["r_l"] is None else "%.2f" % r["r_l"]))
w("")
w("How each demand is found:")
w("")
w("- Pressure: liquid head for the top %.2f m of the pour, then %.0f kPa down to the footing. One face takes %.0f kN per metre of wall." % (des["head_full"], des["p"], des["F_lat"]))
w("- Sheathing, studs and walers are continuous over three or more spans: M = w L^2 / 10, V = 0.6 w L less the load within the member depth of the support, deflection w L^4 / (145 E I) against L/360. "
  "The sheathing also takes its shear deflection, by the APA equation.")
w("- A tie carries the pressure on 610 by 610 mm: %.1f kN." % des["T_tie"])
w("- A strongback is a beam on the sole plate and the two kickers, with %.2f m of form cantilevering above the upper kicker. Under wind it takes %.2f kN/m." % (Hf - P["h2"], des["wl"]))
w("- A kicker works in compression only, so each face has its own set. The upper kicker is sized as if it took the whole overturning alone: %.1f kN horizontal. "
  "The upper kickers are laced at mid-length in both directions, which halves their buckling length. Without lacing the %.2f m kicker has L/d = %.0f, more than the limit of 50." % (
      des["R_up_env"], rng("front", "Lup")[1], rng("front", "Lup")[1] * 1000 / D.SEC["6x6"]["d"]))
w("- A kicker head is held by two 19 mm bolts in double shear between the two members of the strongback (NDS yield limit equations).")
w("- A hold-down on the back face carries, over 1.22 m of wall, the lift of the fresh concrete on the battered form plus the lift of the kickers under the wind taken with placing, less the weight of the form.")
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
w("- The pressure stays at %.0f kPa only while the placing rate is held. At full liquid head the base of the tallest pour would see %.0f kPa, more than three times what the forms are built for. "
  "So: no self-consolidating concrete, no pumping from the base, and the rate of the table above." % (des["p"], des["hydrostatic_at_base"]))
w("- The battered back form floats. Fresh concrete pushes it up with %.1f kN per metre of wall, and one face of form weighs %.1f kN/m. "
  "The hold-downs to the footing take the difference: %.1f kN each at 1.22 m while the concrete is placed." % (des["uplift_back"], des["fw"], hd["T_back_pour"]))
w("- A kicker that pushes also lifts. In the design wind the kickers lift an empty form by %.1f kN/m on the exposed face, so that face has hold-downs too." % hd["up_k_front"])
w("- Wind sizes the bracing, not the minimum load of ACI. The strongbacks are two 2x12 because %.2f m of form cantilevers above the upper kicker." % (Hf - P["h2"]))
w("- The kickers on the exposed side are long, %.2f m, longer than common stock lengths, so they are a special order or a splice at the laced mid-length. They work only with their lacing." % rng("front", "Lup")[1])
w("- The tightest check is the soil under the upper kicker pads, %.2f, and it rests on an assumed bearing value." % max(r["r_p"] for r in des["rows"] if r["group"].startswith("Kicker pad")))
w("- The kickers on the fill side stand on the cut slope of the old embankment. That slope has not been checked for the kicker thrust of %.0f kN per kicker." % kick["back upper"]["C"])
w("")
w("## Not designed here")
w("")
w("- The stop-ends (bulkheads) at the two ends of the pour. Each takes about %.0f kN at full height." % (des["F_lat"] * sec_area / twm))
w("- The work platform, its brackets and guardrail, and access.")
w("- The form liner for the cobblestone texture, and the weep holes.")
w("- The anchors in the footing, the plate washers and the nailing: the check gives the forces they have to carry.")
w("- The stability of the cut slope and of the excavation.")
w("- Stripping, reshoring and the reuse of the forms along the wall.")
w("")
w("## The IFC file")
w("")
w("`%s` is IFC 4.3 (IFC4X3_ADD2), in metres, in the frame of `%s`, with the same IfcMapConversion. It was written as text by `rw3_forms.py` of the skill `caltrans-wall-spec`; no CAD program was involved." % (IFC, SRC))
w("")
w("- The %d components are in one building, \"Wall forms Retaining Wall 3 NB east (falsework)\", in seven storeys that the IFC Structure panel of the cadwork BIM Viewer can turn off one by one: "
  "Sheathing, Studs and plates, Walers, Form ties and hold-downs, Strongbacks, Kickers, and Context RW3 pour unit." % len(el))
w("- The storey \"Context RW3 pour unit\" holds a copy of the stem and footing of this pour, so that the file reads on its own. Turn it off when the file is shown together with the corridor model.")
w("- Classes: the sheathing is IfcPlate (SHEET). Everything else is IfcMember: STUD for studs and cleats, PLATE for sole plates, MEMBER for walers, strongbacks and spreaders, BRACE for kickers and lacing, TIEBAR for ties and hold-downs, and USERDEFINED for pads (SILL PAD) and stakes (STAKE).")
w("- Each component carries the property set MER99_WallForm: component, size, material, spacing, the design pressure and wind, the governing demand/capacity ratio and its check, and the status.")
w("- Each GlobalId is derived from the component's place in the build, so a rebuild keeps the GlobalIds as long as the layout stays the same.")
w("")
w("Checks made on 30 November 2026:")
w("")
w("- No two components overlap by more than 1 mm, ties through sheathing aside, and no component reaches into the concrete of the stem or footing (`rw3_check.py` of the skill).")
w("- Every reference in the file points to an entity that exists, and the %d GlobalIds are unique." % (len(el) + 2 + 10 + 45))
w("- A hidden Lexocad opened the file with its IFC importer without an error and registered 1,173 objects, the number of components and spatial elements in the file. "
  "The same test on `merced_sr99_lexo_ifc43_timber_falsework.ifc` gave the same behaviour. The file has not been looked at in the cadwork BIM Viewer or in an open Lexocad.")
w("")
w("## How to rebuild")
w("")
w("The skill `caltrans-wall-spec`, in `.claude/skills/`, holds the scripts and says how to change the design. One command, run from the root of the repository "
  "with a Python that has numpy, scipy and matplotlib, rebuilds the IFC, runs the checks, draws the figures and writes this note:")
w("")
w("```")
w("python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py")
w("```")
w("")
w("The inputs and the check are in `rw3_design.py` of that folder. `rw3_forms.py` places the components and writes the IFC, and `ifctext.py` reads the corridor file as text, "
  "so the corridor file is never rewritten. The entity numbers #7390, #8832 and #384518 name elements of `%s`; check them if that file is rebuilt." % SRC)
w("")
w("## Sources")
w("")
w("1. ACI Committee 347, Guide to Formwork for Concrete, ACI 347R-14, excerpt of ACI University: https://www.concrete.org/Portals/0/Files/PDF/CEU-347R-14.pdf")
w("2. APA, Concrete Forming Design/Construction Guide, Form V345: https://www.apawood.org/guides-tools-training/technical-document-library/technical-guides/concrete-forming-designconstruction-guide/")
w("3. Caltrans, Falsework Manual, chapter 5, Analysis, September 2023: https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/falsework/fw-chpt05-a11y.pdf")
w("4. American Wood Council, National Design Specification for Wood Construction, 2018, with its Supplement. Not opened for this note.")
w("5. `Contract_Plans_Merced_Rte_99.pdf` in this repository, sheet R-11 and the retaining wall details.")
w("6. `%s` in this repository." % SRC)
w("")
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write("\n".join(W))
print("wrote", sys.argv[3], len(W), "lines")
print("GlobalIds claimed:", len(el) + 2 + 10 + 45)
