"""Add the access-road task (HeavyBid 51106) to the RW3 work schedule of the main model, as text edits:
move 51106 off the three stem placements, assign the haul road elements, add an AROW set for them.
argv: in.ifc out.ifc haul_geom.json"""
import sys, re, json, uuid
src, dst, haul_p = sys.argv[1:4]
txt = open(src, encoding="latin-1", newline="").read()
assert "'HB 51106'" not in txt, "already has the access task"
lines = txt.split("\r\n")
CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
def g22(u):
    n = uuid.UUID(u).int; s = ""
    for _ in range(22): s = CH[n % 64] + s; n //= 64
    return s
NS = uuid.UUID("6d1f2c1e-7a4b-4c55-9a0e-3b1f2e5d9c01")
newg = lambda k: g22(str(uuid.uuid5(NS, k)))
q = lambda s: "'" + str(s).replace("\\", "\\\\").replace("'", "''") + "'"
refs = lambda xs: "(" + ",".join("#%d" % x for x in xs) + ")"
OH, USD = "#7", 363956
ix = {int(m.group(1)): i for i, l in enumerate(lines) for m in [re.match(r"#(\d+)= ", l)] if m}
ent = {m.group(2): int(m.group(1)) for l in lines for m in [re.match(r"#(\d+)= IFC[A-Z]+\('([^']{22})'", l)] if m}
def line(n): return lines[ix[n]]
def put(n, new):
    assert new != lines[ix[n]], n
    lines[ix[n]] = new
def money(n):
    return float(re.search(r"IFCMONETARYMEASURE\(([\d.]+)\)", line(n)).group(1))
def set_money(n, v):
    put(n, re.sub(r"IFCMONETARYMEASURE\([\d.]+\)", "IFCMONETARYMEASURE(%.2f)" % v, line(n), count=1))

ES, EF, LS, LF = "2028-08-01T08:00:00", "2028-08-08T17:00:00", "2028-12-29T08:00:00", "2029-01-05T17:00:00"
WS, SUMTT, SUMT, NEST, FOOT_T, CS_TOP = 363957, 363958, 363959, 363972, 363961, 364124
# --- schedule start and summary
assert line(WS).startswith("#363957= IFCWORKSCHEDULE(")
put(WS, line(WS).replace("'2028-08-09T08:00:00'", q(ES)))
assert line(SUMTT).count("'2028-08-09T08:00:00'") == 2
put(SUMTT, line(SUMTT).replace("'2028-08-09T08:00:00'", q(ES)))
put(SUMT, line(SUMT).replace("'Retaining Wall 3 NB east, footing to 732A rail'", "'Retaining Wall 3 NB east, access road to 732A rail'"))
# --- 51106 off the three stem placements
placements = {364002: (364001, 364003, 364004, 364029), 364032: (364031, 364033, 364034, 364059), 364062: (364061, 364063, 364064, 364089)}
moved, share = 0.0, 0.0
for ci, (cv, scv, sci, nest) in placements.items():
    assert "'51106'" in line(sci) and "of $16,303" in line(scv)
    c = money(scv); moved += c; share += float(re.search(r"'([\d.]+) of \$16,303'", line(scv)).group(1))
    set_money(cv, money(cv) - c)
    put(nest, line(nest).replace("(#%d," % sci, "("))
    lines[ix[scv]] = None; lines[ix[sci]] = None
moved = round(moved, 2)
# stem AROW: R text and direct cost
stem_ps = [n for n in range(364138, 364150) if "IFCPROPERTYSINGLEVALUE('R'" in line(n)][0]
put(stem_ps, line(stem_ps).replace("; 51106, 51500,", "; 51500,"))
stem_cost = [n for n in range(364138, 364150) if "'Direct cost (USD)'" in line(n)][0]
set_money(stem_cost, money(stem_cost) - moved)
# --- haul road elements
H = json.load(open(haul_p))["elements"]
heid = []
for e in H:
    g = g22(e["g"].strip("{}")); assert g in ent, e["name"]; heid.append(ent[g])
heid.sort()
assert len(heid) == 44
# --- new entities
maxid = max(ix); nid = [maxid]; out = []
def add(body):
    nid[0] += 1; out.append(f"#{nid[0]}= {body};"); return nid[0]
tt = add(f"IFCTASKTIME($,.PREDICTED.,$,.WORKTIME.,'P6D',{q(ES)},{q(EF)},{q(ES)},{q(EF)},{q(LS)},{q(LF)},$,'P108D',.F.,$,$,$,$,$,$)")
acc = add(f"IFCTASK({q(newg('task HB 51106'))},{OH},'ACCESS IN FRONT OF WALL','HeavyBid activity 51106, crew ACCESS, 6 d; not a P6 activity. Placed in the 6 work days before S2P1S1090, finish to start, so its total float is that of S2P1S1090',$,'HB 51106',$,'Not Started',$,.F.,$,#{tt},.CONSTRUCTION.)")
lt = add("IFCLAGTIME($,.PREDICTED.,$,IFCDURATION('P0D'),.WORKTIME.)")
add(f"IFCRELSEQUENCE({q(newg('seq HB 51106S2P1S1090'))},{OH},$,$,#{acc},#{FOOT_T},#{lt},.FINISH_START.,$)")
add(f"IFCRELASSIGNSTOPROCESS({q(newg('proc haul HB 51106'))},{OH},$,$,{refs(heid)},$,#{acc},$)")
cv = add(f"IFCCOSTVALUE('Direct cost',$,IFCMONETARYMEASURE({moved:.2f}),$,$,$,'HeavyBid direct cost',$,$,$)")
ci = add(f"IFCCOSTITEM({q(newg('ci HB 51106'))},{OH},'ACCESS IN FRONT OF WALL','Cost of activity HB 51106 (HeavyBid; not a P6 activity)',$,'HB 51106',.NOTDEFINED.,(#{cv}),$)")
scv = add(f"IFCCOSTVALUE('Direct cost',{q('%.4f of $16,303' % share)},IFCMONETARYMEASURE({moved:.2f}),$,$,$,'HeavyBid direct cost','RW3 stem share of model stem volume',$,$)")
sci = add(f"IFCCOSTITEM({q(newg('ci HB 51106 0'))},{OH},'Access in front of Wall','HeavyBid bid item 75, activity 51106, 1.0 LS, crew ACCESS, 144 MH, 6 d',$,'51106',.NOTDEFINED.,(#{scv}),$)")
add(f"IFCRELNESTS({q(newg('nest ci HB 51106'))},{OH},$,$,#{ci},(#{sci}))")
add(f"IFCRELASSIGNSTOCONTROL({q(newg('ci task HB 51106'))},{OH},$,$,(#{acc}),$,#{ci})")
add(f"IFCRELASSIGNSTOCONTROL({q(newg('ci elem haul HB 51106'))},{OH},$,$,{refs(heid)},$,#{ci})")
pr = [add("IFCPROPERTYSINGLEVALUE('A',$,IFCTEXT('Cut, Fill, Place (HeavyBid 51106 Access in front of Wall; not a P6 activity, scheduled before S2P1S1090)'),$)"),
      add("IFCPROPERTYSINGLEVALUE('R',$,IFCTEXT('HeavyBid 51106 Access in front of Wall: crew ACCESS (8CP66PAD, 8DZD4, 8WATER, E04, E07, L03), 1 LS, 144 MH, 6 d'),$)"),
      add("IFCPROPERTYSINGLEVALUE('P6 activities',$,IFCTEXT('none set; task HB 51106 added before S2P1S1090'),$)"),
      add(f"IFCPROPERTYSINGLEVALUE('Early start',$,IFCLABEL({q(ES)}),$)"),
      add(f"IFCPROPERTYSINGLEVALUE('Early finish',$,IFCLABEL({q(EF)}),$)"),
      add(f"IFCPROPERTYSINGLEVALUE('Late start',$,IFCLABEL({q(LS)}),$)"),
      add(f"IFCPROPERTYSINGLEVALUE('Late finish',$,IFCLABEL({q(LF)}),$)"),
      add("IFCPROPERTYSINGLEVALUE('Total float (d)',$,IFCINTEGER(108),$)"),
      add(f"IFCPROPERTYSINGLEVALUE('Direct cost (USD)',$,IFCMONETARYMEASURE({moved:.2f}),#{USD})"),
      add("IFCPROPERTYSINGLEVALUE('Cost basis',$,IFCTEXT('HeavyBid 51106 allocated by RW3 share of model stem volume; moved from the three stem placements'),$)"),
      add("IFCPROPERTYSINGLEVALUE('Source',$,IFCTEXT('MER99_HCSS_excel.xls; MER99_HCSS_SureTrak.CSV; R99N-2.xml; 2026-12-03'),$)")]
ps = add(f"IFCPROPERTYSET({q(newg('pset haul'))},{OH},'MER99_AROW','Action and Resource of the AROW schema from the P6 schedule and HeavyBid estimate',{refs(pr)})")
add(f"IFCRELDEFINESBYPROPERTIES({q(newg('rdp haul'))},{OH},$,$,{refs(heid)},#{ps})")
# --- link into the existing nests
put(NEST, line(NEST).replace(",#363959,(#363961,", ",#363959,(#%d,#363961," % acc))
put(CS_TOP, line(CS_TOP).replace(",$,$,(#363992,", ",$,$,(#%d,#363992," % ci))
# --- write
lines = [l for l in lines if l is not None]
end = len(lines) - 1 - lines[::-1].index("ENDSEC;")
lines[end:end] = out
open(dst, "w", encoding="latin-1", newline="").write("\r\n".join(lines))
print("moved", moved, "share", round(share, 4), "haul elements", len(heid), f"added #{maxid + 1}..#{nid[0]}")
