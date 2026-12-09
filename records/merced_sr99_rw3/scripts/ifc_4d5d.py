"""Append RW3 tasks (IfcWorkSchedule/IfcTask/IfcTaskTime), costs (IfcCostSchedule/IfcCostItem) and an AROW
property set to the main model, as new text lines before the DATA section's ENDSEC; edit #11 to add USD.
argv: pristine.ifc out.ifc rw3_geom.json rw3_cost.json R99N-2.xml goodson_tfes.csv periods.csv page_data.json"""
import sys, re, json, csv, uuid, collections, xml.etree.ElementTree as ET
src, dst, geom_p, cost_p, xml_p, tf_p, per_p, page_p = sys.argv[1:9]
txt = open(src, encoding="latin-1", newline="").read()
assert "IFCWORKSCHEDULE" not in txt, "already has a work schedule"
lines = txt.split("\r\n")
maxid = max(int(m.group(1)) for m in re.finditer(r"^#(\d+)=", txt, re.M))
ent = {}
for m in re.finditer(r"^#(\d+)= (IFC[A-Z]+)\('([^']{22})'", txt, re.M):
    ent[m.group(3)] = (int(m.group(1)), m.group(2))
CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"


def g22(u):
    n = uuid.UUID(u).int
    s = ""
    for _ in range(22):
        s = CH[n % 64] + s
        n //= 64
    return s


NS = uuid.UUID("6d1f2c1e-7a4b-4c55-9a0e-3b1f2e5d9c01")


def newg(key):
    return g22(str(uuid.uuid5(NS, key)))


def q(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "''") + "'"


nid = [maxid]
out = []


def add(body):
    nid[0] += 1
    out.append(f"#{nid[0]}= {body};")
    return nid[0]


def refs(xs):
    return "(" + ",".join("#%d" % x for x in xs) + ")"


OH = "#7"
# --- elements and groups
G = json.load(open(geom_p))["elements"]
els = []
for e in G:
    gid = g22(e["g"].strip("{}"))
    assert gid in ent, (gid, e["name"])
    els.append(dict(e, gid=gid, eid=ent[gid][0]))
STEM, FOOT = "1VkYhYBzP5he5oBHdiNsSb", "1$REUiTPb67xnr_k7MXT4k"


def group(e):
    if e["gid"] == STEM:
        return "stem"
    if e["gid"] == FOOT:
        return "footing"
    n = e["name"]
    for pre, g in (("Retaining wall", "endpiece"), ("Shoring", "shoring"), ("Temporary railing", "krail"),
                   ("Crash cushion", "cushion"), ("Concrete barrier", "barrier")):
        if n.startswith(pre):
            return g
    return "other"


for e in els:
    e["grp"] = group(e)
print("groups", dict(collections.Counter(e["grp"] for e in els)))
# --- P6
P = {"p": "http://xmlns.oracle.com/Primavera/P6Professional/V25.12/API/BusinessObjects"}
root = ET.parse(xml_p).getroot()
proj = root.find("p:Project", P)


def t(x, k):
    y = x.find("p:" + k, P)
    return y.text if y is not None else None


rows = list(csv.reader(open(tf_p, encoding="utf-8-sig")))
tf = {r[0].strip(): dict(zip(rows[1], [c.strip() for c in r])) for r in rows[2:] if len(r) > 5}
RW3 = ["S2P1S1090", "S2P1S1200", "S2P1S1210", "S2P1S1220", "S2P1S1230", "S2P1S1240"]
acts, oid = {}, {}
for a in proj.findall("p:Activity", P):
    i = t(a, "Id")
    if i in RW3:
        oid[t(a, "ObjectId")] = i
        acts[i] = dict(id=i, name=t(a, "Name"), od=float(t(a, "PlannedDuration")) / 8,
                       es=t(a, "RemainingEarlyStartDate"), ef=t(a, "RemainingEarlyFinishDate"),
                       ls=t(a, "RemainingLateStartDate"), lf=t(a, "RemainingLateFinishDate"),
                       status=t(a, "Status"), tf=int(float(tf[i]["Total Float"])))
links = [(oid[t(r, "PredecessorActivityObjectId")], oid[t(r, "SuccessorActivityObjectId")], t(r, "Type"), float(t(r, "Lag") or 0) / 8)
         for r in proj.findall("p:Relationship", P)
         if t(r, "PredecessorActivityObjectId") in oid and t(r, "SuccessorActivityObjectId") in oid]
print("links", links)
C = json.load(open(cost_p))
# --- units
mon = add("IFCMONETARYUNIT('USD')")
# --- work schedule and tasks
first = min(a["es"] for a in acts.values())
last = max(a["ef"] for a in acts.values())
ws = add(f"IFCWORKSCHEDULE({q(newg('ws'))},{OH},'R99N-2 RW3','RW3 activities of the P6 schedule R99N-2.xml; float from the SR-08 Goodson TF-ES report',$,'R99N-2','2026-12-03T00:00:00',$,$,$,$,{q(first)},{q(last)},.PLANNED.)")
sumtt = add(f"IFCTASKTIME($,.PREDICTED.,$,.WORKTIME.,$,{q(first)},{q(last)},{q(first)},{q(last)},$,$,$,$,$,$,$,$,$,$,$)")
summ = add(f"IFCTASK({q(newg('task RW3'))},{OH},'RW 3 NB east','Retaining Wall 3 NB east, footing to 732A rail',$,'RW3',$,'Not Started',$,.F.,$,#{sumtt},.CONSTRUCTION.)")
task = {}
for i in RW3:
    a = acts[i]
    crit = ".T." if a["tf"] <= 0 else ".F."
    tt = add(f"IFCTASKTIME($,.PREDICTED.,$,.WORKTIME.,'P{a['od']:g}D',{q(a['es'])},{q(a['ef'])},{q(a['es'])},{q(a['ef'])},{q(a['ls'])},{q(a['lf'])},$,'P{a['tf']}D',{crit},$,$,$,$,$,$)")
    task[i] = add(f"IFCTASK({q(newg('task ' + i))},{OH},{q(a['name'])},{q('P6 activity %s, original duration %g d, total float %d d' % (i, a['od'], a['tf']))},$,{q(i)},$,{q(a['status'])},$,.F.,$,#{tt},.CONSTRUCTION.)")
add(f"IFCRELNESTS({q(newg('nest tasks'))},{OH},'RW3 tasks',$,#{summ},{refs(task[i] for i in RW3)})")
add(f"IFCRELASSIGNSTOCONTROL({q(newg('ws controls'))},{OH},$,$,(#{summ}),$,#{ws})")
TYPE = {"Finish to Start": ".FINISH_START.", "Start to Start": ".START_START.", "Finish to Finish": ".FINISH_FINISH.",
        "Start to Finish": ".START_FINISH."}
for p, s, ty, lag in links:
    lt = add(f"IFCLAGTIME($,.PREDICTED.,$,IFCDURATION('P{lag:g}D'),.WORKTIME.)")
    add(f"IFCRELSEQUENCE({q(newg('seq ' + p + s))},{OH},$,$,#{task[p]},#{task[s]},#{lt},{TYPE.get(ty, '.NOTDEFINED.')},$)")
byg = collections.defaultdict(list)
for e in els:
    byg[e["grp"]].append(e)
elem_tasks = {"footing": ["S2P1S1090"], "stem": ["S2P1S1200", "S2P1S1210", "S2P1S1220"], "barrier": ["S2P1S1240"]}
for g, ids in elem_tasks.items():
    for i in ids:
        add(f"IFCRELASSIGNSTOPROCESS({q(newg('proc ' + g + i))},{OH},$,$,{refs(e['eid'] for e in byg[g])},$,#{task[i]},$)")
# --- cost schedule and items
cs = add(f"IFCCOSTSCHEDULE({q(newg('cs'))},{OH},'MER99 HeavyBid RW3','HeavyBid direct cost (MER99_HCSS_excel.xls) allocated to RW3 and to the R99N-2 activities',$,'MER99 RW3',.ESTIMATE.,'Allocated','2026-12-03T00:00:00',$)")
add(f"IFCRELDECLARES({q(newg('declares'))},{OH},'RW3 4D and 5D',$,#1,(#{ws},#{cs}))")
top = []
for i in RW3:
    cv = add(f"IFCCOSTVALUE('Direct cost',$,IFCMONETARYMEASURE({C['budget'][i]:.2f}),$,$,$,'HeavyBid direct cost',$,$,$)")
    ci = add(f"IFCCOSTITEM({q(newg('ci ' + i))},{OH},{q(acts[i]['name'])},{q('Cost of P6 activity ' + i)},$,{q(i)},.NOTDEFINED.,(#{cv}),$)")
    top.append(ci)
    subs = []
    for n, l in enumerate(C["lines"][i]):
        scv = add(f"IFCCOSTVALUE('Direct cost',{q('%.4f of $%s' % (l['share'], format(l['total'], ',.0f')))},IFCMONETARYMEASURE({l['cost']:.2f}),$,$,$,'HeavyBid direct cost',{q(l['basis'])},$,$)")
        desc = "HeavyBid bid item %d, activity %s, %s %s" % (l["bid"], l["code"], format(l["qty"], ",.1f"), l["unit"])
        subs.append(add(f"IFCCOSTITEM({q(newg('ci %s %d' % (i, n)))},{OH},{q(l['desc'])},{q(desc)},$,{q(l['code'])},.NOTDEFINED.,(#{scv}),$)"))
    add(f"IFCRELNESTS({q(newg('nest ci ' + i))},{OH},$,$,#{ci},{refs(subs)})")
    add(f"IFCRELASSIGNSTOCONTROL({q(newg('ci task ' + i))},{OH},$,$,(#{task[i]}),$,#{ci})")
for g, ids in elem_tasks.items():
    for i in ids:
        add(f"IFCRELASSIGNSTOCONTROL({q(newg('ci elem ' + g + i))},{OH},$,$,{refs(e['eid'] for e in byg[g])},$,#{top[RW3.index(i)]})")
u = C["unscheduled"][0]
ucv = add(f"IFCCOSTVALUE('Direct cost',$,IFCMONETARYMEASURE({u['cost']:.2f}),$,$,$,'HeavyBid direct cost','RW3 item; no P6 activity',$,$)")
uci = add(f"IFCCOSTITEM({q(newg('ci exc'))},{OH},{q(u['desc'])},'HeavyBid bid item 46, activity 1922503, 1 LS; no P6 activity, so no date',$,'1922503',.NOTDEFINED.,(#{ucv}),$)")
add(f"IFCRELASSIGNSTOCONTROL({q(newg('cs top'))},{OH},$,$,{refs(top + [uci])},$,#{cs})")
# --- AROW property sets, one per group, shared by the group's elements
R_STEM = ("HeavyBid 51108 Panel up Wall Forms (251155, 8TRKPU, C01, C02, E13, L03); 51110 Retaining Wall Forms (8TRKPU, C01, C02, E13, L03); "
          "51115 Retaining Wall Concrete (290206, 8COPMP85FT, 8TRKPU, C02, L01, L02); 52100 Bar Reinforcing Steel (4REBAR); "
          "51530 Cobblestone Texture (251542, 8TRKPU, C01, C02, E13, L03); 51531 Heavy Sandblast (8COMP185, 8SANDBLAST, 8TRKPU, 9SAND, L02); "
          "59110 Prepare and Stain Concrete (4PAINT); 51106, 51500, 51510, 51520, 51550, 99560")
AROW = {
    "footing": ("Form, Place (P6 S2P1S1090 RW #3 FOOTING FORM/PLACE)",
                "HeavyBid 51100 Retaining Wall Footing Forms (251291, 8TRKPU, C01, C02, L03); 51105 Retaining Wall Footing Concrete (290206, 8COPMP85FT, 8TRKPU, C02, L01, L02); 52100 Bar Reinforcing Steel (4REBAR)",
                ["S2P1S1090"]),
    "stem": ("Form, Place (P6 S2P1S1200, S2P1S1210, S2P1S1220 RW #3 FORM/PLACE 24+08 to 21+06)", R_STEM,
             ["S2P1S1200", "S2P1S1210", "S2P1S1220"]),
    "barrier": ("Form, Place (P6 S2P1S1240 RW #3 & #4 732A RAIL)",
                "HeavyBid bid item 122 Concrete Barrier (Type 732A): 83500 Form/Pour (4FPBARR); 52100 Reinforcing Steel (4REBAR); 51510 cure/sandblast (251506, 294006, 8COMP185, 8SANDBLAST, 8TRKPU, 9SAND, L02); 51386 Safety handrail (9SH, C01)",
                ["S2P1S1240"]),
    "krail": ("none set (P6 S1P1R1020 STAGE 1 K-RAIL fits only one of the two K-rail groups)",
              "HeavyBid bid item 25 Temporary Railing (Type K): 12502 rental (212500); 12510 install, 12512 shift, 12513 remove, 1251401 moves (E01, E02, L03, 8EX321, 8PT4M, 8TRKPU); RW3 share not set",
              []),
    "cushion": ("none set", "HeavyBid 12700 Temporary Crash Cushions (212580, 8EX321, 8FORK10K, 8LITETOWER, 8PT4M, 8TRKPU, E01, E02, L03); RW3 share not set", []),
    "shoring": ("none set", "none set", []),
    "endpiece": ("none set", "same HeavyBid items as the RW3 stem and footing; cost not loaded", []),
}
for g, (A, Rr, ids) in AROW.items():
    if not byg[g]:
        continue
    pr = [add(f"IFCPROPERTYSINGLEVALUE('A',$,IFCTEXT({q(A)}),$)"), add(f"IFCPROPERTYSINGLEVALUE('R',$,IFCTEXT({q(Rr)}),$)")]
    if ids:
        a0, a1 = acts[ids[0]], acts[ids[-1]]
        cost = sum(C["budget"][i] for i in ids)
        pr += [add(f"IFCPROPERTYSINGLEVALUE('P6 activities',$,IFCTEXT({q(', '.join(ids))}),$)"),
               add(f"IFCPROPERTYSINGLEVALUE('Early start',$,IFCLABEL({q(a0['es'])}),$)"),
               add(f"IFCPROPERTYSINGLEVALUE('Early finish',$,IFCLABEL({q(a1['ef'])}),$)"),
               add(f"IFCPROPERTYSINGLEVALUE('Late start',$,IFCLABEL({q(a0['ls'])}),$)"),
               add(f"IFCPROPERTYSINGLEVALUE('Late finish',$,IFCLABEL({q(a1['lf'])}),$)"),
               add(f"IFCPROPERTYSINGLEVALUE('Total float (d)',$,IFCINTEGER({min(acts[i]['tf'] for i in ids)}),$)"),
               add(f"IFCPROPERTYSINGLEVALUE('Direct cost (USD)',$,IFCMONETARYMEASURE({cost:.2f}),#{mon})"),
               add("IFCPROPERTYSINGLEVALUE('Cost basis',$,IFCTEXT('HeavyBid direct cost allocated by RW3 share of model volume; stem split over the placements by station length'),$)")]
    else:
        pr.append(add("IFCPROPERTYSINGLEVALUE('P6 activities',$,IFCTEXT('none set'),$)"))
    pr.append(add("IFCPROPERTYSINGLEVALUE('Source',$,IFCTEXT('R99N-2.xml; MER99_HCSS_excel.xls; MER99_HCSS_SureTrak.CSV; 2026-12-03'),$)"))
    ps = add(f"IFCPROPERTYSET({q(newg('pset ' + g))},{OH},'MER99_AROW','Action and Resource of the AROW schema from the P6 schedule and HeavyBid estimate',{refs(pr)})")
    add(f"IFCRELDEFINESBYPROPERTIES({q(newg('rdp ' + g))},{OH},$,$,{refs(e['eid'] for e in byg[g])},#{ps})")
# --- write
i11 = lines.index("#11= IFCUNITASSIGNMENT((#9,#10));")
lines[i11] = f"#11= IFCUNITASSIGNMENT((#9,#10,#{mon}));"
end = len(lines) - 1 - lines[::-1].index("ENDSEC;")
lines[end:end] = out
open(dst, "w", encoding="latin-1", newline="").write("\r\n".join(lines))
print(f"added {len(out)} lines, #{maxid + 1}..#{nid[0]}")
# --- page data
per = list(csv.DictReader(open(per_p, encoding="utf-8-sig")))
page = dict(tasks=[dict(acts[i], budget=C["budget"][i], lines=C["lines"][i]) for i in RW3], links=links,
            groups={g: dict(A=AROW[g][0], R=AROW[g][1], tasks=AROW[g][2]) for g in AROW},
            curve=[dict(week=r["PeriodKey"], early=float(r["EarlyCum"]), late=float(r["LateCum"])) for r in per],
            unscheduled=C["unscheduled"], shares=C["shares"],
            elements=[dict(gid=e["gid"], name=e["name"], cls=e["cls"], storey=e["storey"], grp=e["grp"], vol=round(e["vol"] or 0, 2),
                           v=e["v"], f=e["f"]) for e in els])
json.dump(page, open(page_p, "w"), separators=(",", ":"))
print("page data written")
