"""RW3 wall forms in the 4D: one form panel per face per placement unit, set the work day before the placement and stripped the
work day after. Adds the panels, their storeys, their set and strip tasks and their property sets to the main model as
new lines of text, and writes the panels into the 4D page data.

Run from the scratchpad: python -I forms/build_forms.py
"""
import datetime as dt
import json
import math
import re
import sys
import uuid

SRC_IFC = "forms/v4_branch.ifc"
OUT_IFC = "forms/out/merced_sr99_rw3_v4.ifc"
PAGE_IN = "rw3_4d/page/rw3_elements.json"
PAGE_HTML = "rw3_4d/page/rw3_4d.html"
PAGE_OUT = "forms/page/rw3_elements.json"
SUMMARY = "forms/forms_summary.json"

T = 0.63      # drawn depth of a form: 19 mm Plyform + 2x6 stud 140 mm + 2x8 waler 184 mm + 2x12 strongback 286 mm
TOP_UP = 0.20  # form top above the stem top (records/rw3_wall_forms: 8.53 m form on an 8.30 m stem)
GAP = 0.005    # keep the form face off the concrete face, so the two do not flicker in a viewer

# --- the RW3 layout line, from the piece builder of the 4D page
sys.argv = ["x", "rw3_4d/rw3_page_data.json", "haul_geom.json", "rw3_4d/referents.json", "forms"]
exec(open("pieces.py").read().split("\ndef sd(")[0])

html = open(PAGE_HTML, encoding="utf-8").read()
META = json.loads(re.search(r"const META = (.*?);\nconst \$ = ", html, re.S).group(1))
O = META["origin"]
TASK = {t["id"]: t for t in META["tasks"]}
E = json.load(open(PAGE_IN, encoding="utf-8"))
assert not any(e["grp"] == "forms" for e in E), "the page data already holds forms"
STEM = sorted([e for e in E if e["grp"] == "stem"], key=lambda e: e["r"][0])
assert len(STEM) == 29


def section(e, R):
    """The stem's section near station R, from the piece's own points: front face, back face, base and top."""
    fx, fy, tx, ty, _, _ = plane(R)
    V, P = e["v"], []
    for i in range(0, len(V), 3):
        x, y, z = V[i] + O[0], V[i + 1] + O[1], V[i + 2] + O[2]
        if abs((x - fx) * tx + (y - fy) * ty) < 0.6:
            P.append(((x - fx) * ty - (y - fy) * tx, z))
    zb, zt = min(p[1] for p in P), max(p[1] for p in P)
    return dict(f=(fx, fy, tx, ty), zb=zb, zt=zt,
                of=max(p[0] for p in P),                                  # exposed face: vertical, at the larger offset
                ob0=min(p[0] for p in P if p[1] < zb + 0.3),              # back face at the base (heel side)
                obt=min(p[0] for p in P if p[1] > zt - 0.4))              # back face at the top (corbel)


def world(s, o, z):
    fx, fy, tx, ty = s["f"]
    return (fx + o * ty, fy - o * tx, z)


def panel(sa, sb, face):
    P = []
    for s in (sa, sb):
        zb, zt = s["zb"], s["zt"] + TOP_UP
        if face == "Front":
            i0 = s["of"] + GAP
            q = [(i0, zb), (i0 + T, zb), (i0 + T, zt), (i0, zt)]
        else:
            k = (s["obt"] - s["ob0"]) / (s["zt"] - s["zb"])
            ob = lambda z: s["ob0"] + k * (z - s["zb"]) - GAP
            q = [(ob(zb), zb), (ob(zb) - T, zb), (ob(zt) - T, zt), (ob(zt), zt)]
        P += [world(s, o, z) for o, z in q]
    F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 7, 6), (3, 6, 2), (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5)]
    c0 = [sum(p[i] for p in P) / len(P) for i in range(3)]       # about the panel's centre, for precision
    Q = [[p[i] - c0[i] for i in range(3)] for p in P]
    det = lambda a, b, c: (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]))
    vol = sum(det(Q[a], Q[b], Q[c]) for a, b, c in F) / 6
    if vol < 0:
        F = [(a, c, b) for a, b, c in F]
    # contact face: the inner quad, corners 0, 3 at end A and 4, 7 at end B
    L = math.dist(P[0][:2], P[4][:2])
    area = L * (math.dist(P[0], P[3]) + math.dist(P[4], P[7])) / 2
    return P, F, abs(vol), area, L


def sta(x):
    a = int(x // 100)
    return f"{a}+{x - a * 100:05.2f}"


# --- the placement units of the work schedule
txt = open(SRC_IFC, encoding="latin-1").read()
assert "Wall form panel" not in txt, "the model already holds the forms"
nl = "\r\n" if "\r\n" in txt else "\n"
lines = txt.split(nl)
idx = {int(m.group(1)): i for i, l in enumerate(lines) for m in [re.match(r"#(\d+)=", l)] if m}
PLACEMENT = {}
for m in re.finditer(r"^#(\d+)= IFCTASK\('[^']+',#7,'(S2P1S12\d0) placement (\d+) of (\d+)',.*,#(\d+),\.CONSTRUCTION\.\);\r?$", txt, re.M):
    q = re.findall(r"'([^']*)'", lines[idx[int(m.group(5))]])
    PLACEMENT[(m.group(2), int(m.group(3)))] = dict(task=int(m.group(1)), n=int(m.group(4)), early=q[1][:10], late=q[5][:10], tf=q[7])
assert len(PLACEMENT) == 29, len(PLACEMENT)


def wdays(a, b):
    d, out = dt.date.fromisoformat(a[:10]), []
    while d <= dt.date.fromisoformat(b[:10]):
        if d.weekday() < 5:
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def step(d, k):
    d = dt.date.fromisoformat(d)
    while True:
        d += dt.timedelta(days=k)
        if d.weekday() < 5:
            return d.isoformat()


# the page's placement day of each piece must be the schedule's
for e in STEM:
    t = TASK[e["t"]]
    for m, (a, b) in {"early": (t["es"], t["ef"]), "late": (t["ls"], t["lf"])}.items():
        ds = wdays(a, b)
        d = ds[min(len(ds) - 1, (e["k"] - 1) * len(ds) // e["n"])].isoformat()
        assert d == PLACEMENT[(e["t"], e["u"])][m], (e["t"], e["u"], m, d, PLACEMENT[(e["t"], e["u"])][m])

# --- new lines
NS = uuid.uuid5(uuid.NAMESPACE_URL, "mer99/rw3-wall-forms-4d")
CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
GUIDS = set(re.findall(r"^#\d+= IFC\w+\('([0-9A-Za-z_$]{22})'", txt, re.M))


def gid(key):
    n, s = uuid.uuid5(NS, key).int, ""
    for _ in range(22):
        s, n = CH[n % 64] + s, n // 64
    assert s not in GUIDS, key
    GUIDS.add(s)
    return "'" + s + "'"


def q(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "''") + "'"


def r3(x):
    s = f"{x:.3f}".rstrip("0")
    return s + "0" if s.endswith(".") else s


nid, out = [max(idx)], []


def add(body):
    nid[0] += 1
    out.append(f"#{nid[0]}= {body};")
    return nid[0]


OHP, OHT, BODY, BUILDING_PL, BUILDING_AGG, ORIGIN_PT = "#25", "#7", "#18", 49450, 73624, 22
assert lines[idx[25]].startswith("#25= IFCOWNERHISTORY(") and lines[idx[7]].startswith("#7= IFCOWNERHISTORY(")
assert lines[idx[18]].startswith("#18= IFCGEOMETRICREPRESENTATIONSUBCONTEXT('Body'")
assert lines[idx[BUILDING_AGG]].startswith("#73624= IFCRELAGGREGATES(") and ",#49449,(" in lines[idx[BUILDING_AGG]]
assert lines[idx[22]] == "#22= IFCCARTESIANPOINT((0.,0.,0.));"

AX0 = add(f"IFCAXIS2PLACEMENT3D(#{ORIGIN_PT},$,$)")
col = add("IFCCOLOURRGB('Wall form timber',0.8,0.64,0.4)")
blk = add("IFCCOLOURRGB($,0.,0.,0.)")
ren = add(f"IFCSURFACESTYLERENDERING(#{col},0.,#{col},$,$,$,#{blk},IFCSPECULARROUGHNESS(0.5),.NOTDEFINED.)")
STYLE = add(f"IFCSURFACESTYLE('Wall form',.BOTH.,(#{ren}))")

# storeys: a storey for each face, a sub-storey for each placement (skills caltrans-wall-spec, ifc-element-naming rule 5)
FACE = {}
for face, desc in (("Front face", "Wall forms on the exposed face of the RW3 stem, the vertical face over the footing toe"),
                   ("Back face", "Wall forms on the back face of the RW3 stem, the battered face over the footing heel")):
    pl = add(f"IFCLOCALPLACEMENT(#{BUILDING_PL},#{AX0})")
    FACE[face] = (add(f"IFCBUILDINGSTOREY({gid('storey ' + face)},{OHP},{q(face)},{q(desc)},$,#{pl},$,'',.ELEMENT.,$)"), pl)

R_FORMS = "; ".join(x for x in META["groups"]["stem"]["R"].replace("HeavyBid ", "").split("; ") if x.startswith(("51108", "51110")))
assert R_FORMS.startswith("51108") and "51110" in R_FORMS
summary, page_els, subs = [], [], {f: [] for f in FACE}
for j, e in enumerate(STEM, 1):
    t, u = e["t"], e["u"]
    p = PLACEMENT[(t, u)]
    nn = p["n"]
    pid = "%s-P%02d" % (t, u)
    where = f"RW3 {sta(e['r'][0])} to {sta(e['r'][1])}"
    sa, sb = section(e, e["r"][0]), section(e, e["r"][1])
    d = {"early": (step(p["early"], -1), step(p["early"], 1)), "late": (step(p["late"], -1), step(p["late"], 1))}
    panels = []
    for face in ("Front", "Back"):
        F_id, F_pl = FACE[face + " face"]
        sub_pl = add(f"IFCLOCALPLACEMENT(#{F_pl},#{AX0})")
        sdesc = f"{t} placement {u} of {nn}, {where}"
        sub = add(f"IFCBUILDINGSTOREY({gid('placement %d %s' % (j, face))},{OHP},{q('Placement %d' % j)},{q(sdesc)},"
                  f"$,#{sub_pl},$,'',.ELEMENT.,$)")
        subs[face + " face"].append(sub)
        P, Fc, vol, area, L = panel(sa, sb, face)
        pts = add("IFCCARTESIANPOINTLIST3D((" + ",".join("(%s,%s,%s)" % tuple(r3(c) for c in xyz) for xyz in P) + "),$)")
        fs = add(f"IFCTRIANGULATEDFACESET(#{pts},$,.T.,(" + ",".join("(%d,%d,%d)" % (a + 1, b + 1, c + 1) for a, b, c in Fc) + "),$)")
        add(f"IFCSTYLEDITEM(#{fs},(#{STYLE}),$)")
        sr = add(f"IFCSHAPEREPRESENTATION({BODY},'Body','Tessellation',(#{fs}))")
        pds = add(f"IFCPRODUCTDEFINITIONSHAPE($,$,(#{sr}))")
        lp = add(f"IFCLOCALPLACEMENT(#{sub_pl},#{AX0})")
        g = gid("panel %d %s" % (j, face))
        desc = (f"Wall form on the {face.lower()} face of {t} placement {u} of {p['n']}, {where}: the forms of records/rw3_wall_forms "
                f"(Plyform on studs, walers and strongbacks) drawn as one panel {T:.2f} m deep; kickers, ties and pads not drawn")
        plate = add(f"IFCPLATE({g},{OHP},'Wall form panel',{q(desc)},$,#{lp},#{pds},$,.SHEET.)")
        add(f"IFCRELCONTAINEDINSPATIALSTRUCTURE({gid('contain %d %s' % (j, face))},{OHP},$,$,(#{plate}),#{sub})")
        h = (math.dist(P[0], P[3]) + math.dist(P[4], P[7])) / 2
        props = [("A", "IFCTEXT", f"Set forms, Strip forms (part of P6 {t} {TASK[t]['name']}, placement {u} of {p['n']})"),
                 ("R", "IFCTEXT", "Forms: HeavyBid " + R_FORMS),
                 ("P6 activities", "IFCTEXT", t),
                 ("Early start", "IFCLABEL", d["early"][0] + "T08:00:00"), ("Early finish", "IFCLABEL", d["early"][1] + "T17:00:00"),
                 ("Late start", "IFCLABEL", d["late"][0] + "T08:00:00"), ("Late finish", "IFCLABEL", d["late"][1] + "T17:00:00"),
                 ("Placement, early", "IFCLABEL", p["early"]), ("Placement, late", "IFCLABEL", p["late"]),
                 ("Total float (d)", "IFCINTEGER", int(p["tf"].strip("PD"))),
                 ("Cost basis", "IFCTEXT", "In the direct cost of the stem placement (HeavyBid 51108 Panel up Wall Forms, 51110 Retaining Wall Forms); not loaded again"),
                 ("Source", "IFCTEXT", "Placement dates of the work schedule (R99N-2.xml, south to north); form cycle assumed, not from P6: set the work day "
                                        "before the placement, stripped the work day after; 2026-12-03")]
        wf = [("Face", "IFCLABEL", face), ("Placement unit", "IFCLABEL", pid), ("Length (m)", "IFCLENGTHMEASURE", round(L, 2)),
              ("Height (m)", "IFCLENGTHMEASURE", round(h, 2)), ("Formed area (m2)", "IFCAREAMEASURE", round(area, 1)),
              ("Depth drawn (m)", "IFCLENGTHMEASURE", T),
              ("Design", "IFCTEXT", "records/rw3_wall_forms: 19 mm Plyform Class I on 2x6 studs at 203 mm, double 2x8 walers at 610 mm, "
                                    "double 2x12 strongbacks at 2.44 m, 13 mm ties at 610 by 610 mm; one 14.63 m placement unit, here repeated on every placement")]
        for pname, pdesc, pr in (("MER99_AROW", "Action and Resource of the AROW schema from the P6 schedule and HeavyBid estimate", props),
                                 ("MER99_WallForm", "The wall form drawn on this face of this placement unit", wf)):
            ids = []
            for name, typ, val in pr:
                v = q(val) if typ in ("IFCTEXT", "IFCLABEL") else (str(val) if typ == "IFCINTEGER" else r3(val))
                ids.append(add(f"IFCPROPERTYSINGLEVALUE({q(name)},$,{typ}({v}),$)"))
            ps = add(f"IFCPROPERTYSET({gid(pname + ' %d %s' % (j, face))},{OHT},{q(pname)},{q(pdesc)},(" + ",".join("#%d" % i for i in ids) + "))")
            add(f"IFCRELDEFINESBYPROPERTIES({gid(pname + ' rel %d %s' % (j, face))},{OHT},$,$,(#{plate}),#{ps})")
        panels.append(plate)
        V = [round(c - O[i % 3], 2) for xyz in P for i, c in enumerate(xyz)]
        page_els.append(dict(gid=g.strip("'"), name="Wall form panel", storey=f"{face} face", grp="forms", vol=None,
                             r=e["r"], t=t, k=e["k"], n=e["n"], pu=u, pun=p["n"], j=j, face=face, area=round(area, 1), h=round(h, 2),
                             v=V, f=[i for tri in Fc for i in tri]))
        summary.append(dict(j=j, placement=pid, face=face, L=round(L, 2), h=round(h, 2), area=round(area, 1), vol=round(vol, 2),
                            set_early=d["early"][0], placement_early=p["early"], strip_early=d["early"][1],
                            set_late=d["late"][0], placement_late=p["late"], strip_late=d["late"][1]))
    # set and strip tasks, nested under the placement unit
    kids = []
    for act, code, ptype, k_ in (("Set forms", "F1", ".INSTALLATION.", 0), ("Strip forms", "F2", ".DISMANTLE.", 1)):
        de, dl = d["early"][k_], d["late"][k_]
        tt = add(f"IFCTASKTIME($,.PREDICTED.,$,.WORKTIME.,'P1D','{de}T08:00:00','{de}T17:00:00','{de}T08:00:00','{de}T17:00:00',"
                 f"'{dl}T08:00:00','{dl}T17:00:00',$,'{p['tf']}',.F.,$,$,$,$,$,$)")
        when = "the work day before the placement" if k_ == 0 else "the work day after the placement"
        tdesc = (f"{act} on both faces of {t} placement {u} of {p['n']}, {where}, {when}; the form cycle is assumed, not from P6")
        tname = f"{act}, {t} placement {u} of {nn}"
        kid = add(f"IFCTASK({gid(act + ' ' + pid)},{OHT},{q(tname)},{q(tdesc)},$,{q(pid + '-' + code)},$,"
                  f"'Not Started',$,.F.,$,#{tt},{ptype})")
        add(f"IFCRELASSIGNSTOPROCESS({gid('forms of ' + act + ' ' + pid)},{OHT},$,$,(" + ",".join("#%d" % x for x in panels) + f"),$,#{kid},$)")
        kids.append(kid)
    add(f"IFCRELNESTS({gid('nest forms ' + pid)},{OHT},{q(pid + ' forms')},'Set forms, then strip forms',#{p['task']},(#{kids[0]},#{kids[1]}))")

for face, (sid, _) in FACE.items():
    add(f"IFCRELAGGREGATES({gid('aggregate ' + face)},{OHP},$,$,#{sid},(" + ",".join("#%d" % x for x in subs[face]) + "))")

# the building's aggregation gains the two face storeys: the one existing line changed
old = lines[idx[BUILDING_AGG]]
new = re.sub(r"\)\);\s*$", ",#%d,#%d));" % (FACE["Front face"][0], FACE["Back face"][0]), old)
assert new != old
lines[idx[BUILDING_AGG]] = new
end = len(lines) - 1 - lines[::-1].index("ENDSEC;")
lines[end:end] = out
res = nl.join(lines)
defined = set(int(x) for x in re.findall(r"^#(\d+)=", res, re.M))
used = set(int(x) for x in re.findall(r"#(\d+)", re.sub(r"'(?:[^']|'')*'", "''", nl.join(out + [new]))))
assert used <= defined, sorted(used - defined)[:10]
import os
os.makedirs("forms/out", exist_ok=True)
os.makedirs("forms/page", exist_ok=True)
open(OUT_IFC, "w", encoding="latin-1", newline="").write(res)

with open(PAGE_OUT, "w", encoding="utf-8") as f:
    f.write(json.dumps(E + page_els, separators=(",", ":")))

# form sets standing on the wall each work day: from the set day to the strip day
peak = {}
for m in ("early", "late"):
    cnt = {}
    for s in summary:
        if s["face"] != "Front":
            continue
        for day in wdays(s["set_" + m], s["strip_" + m]):
            cnt[day] = cnt.get(day, 0) + 1
    top = max(cnt.values())
    peak[m] = dict(sets=top, days=[d.isoformat() for d, c in sorted(cnt.items()) if c == top])
json.dump(dict(panels=summary, peak=peak), open(SUMMARY, "w"), indent=1)
print(f"added {len(out)} lines, #{max(idx) + 1} to #{nid[0]}; changed #{BUILDING_AGG}")
print(f"{len(page_els)} panels on {len(STEM)} placement units; formed area {sum(s['area'] for s in summary):,.0f} m2 "
      f"(front {sum(s['area'] for s in summary if s['face'] == 'Front'):,.0f}, back {sum(s['area'] for s in summary if s['face'] == 'Back'):,.0f})")
print("form sets on the wall at once, most:", peak)
print("heights %.2f to %.2f m, lengths %.2f to %.2f m" % (min(s["h"] for s in summary), max(s["h"] for s in summary),
                                                        min(s["L"] for s in summary), max(s["L"] for s in summary)))
