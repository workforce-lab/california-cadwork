"""Write the wall's south-to-north order and its placement units into the RW3 work schedule of the main model, as text edits:
resequence S2P1S1220 -> S2P1S1210 -> S2P1S1200 in P6's 27 work days, and nest the placement units of each placement activity.
argv: in.ifc out.ifc meta.json rw3_elements.json"""
import sys, re, json, uuid, datetime as dt
src, dst, meta_p, els_p = sys.argv[1:5]
txt = open(src, encoding="latin-1", newline="").read()
assert "placement 1 of" not in txt, "already has the placement units"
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
OH = "#7"
ix = {int(m.group(1)): i for i, l in enumerate(lines) for m in [re.match(r"#(\d+)= ", l)] if m}
def line(n): return lines[ix[n]]
def put(n, new):
    assert new != lines[ix[n]], n
    lines[ix[n]] = new
def fmt(R):
    a = int(R // 100); b = R - a * 100
    return f"{a}+{b:05.2f}"
def wdays(start, n):
    d = dt.date.fromisoformat(start[:10]); out = []
    while len(out) < n:
        if d.weekday() < 5: out.append(d)
        d += dt.timedelta(days=1)
    return out

M = {t["id"]: t for t in json.load(open(meta_p))["tasks"]}
U = [e for e in json.load(open(els_p)) if e.get("u")]
assert len(U) == 29 and len({e["gid"] for e in U}) == 1
TASK = {"S2P1S1090": 363961, "S2P1S1200": 363963, "S2P1S1210": 363965, "S2P1S1220": 363967, "S2P1S1230": 363969}
TT = {"S2P1S1200": 363962, "S2P1S1210": 363964, "S2P1S1220": 363966}
ORDER = ["S2P1S1220", "S2P1S1210", "S2P1S1200"]      # south to north
P6ORDER = sorted(ORDER, key=lambda t: M[t]["p6"]["es"])
WS, STEM_A, STEM_P6 = 363957, 364138, 364140
POS = ["first", "second", "third"]
# --- work schedule
put(WS, line(WS).replace("'RW3 activities of the P6 schedule R99N-2.xml; float from the SR-08 Goodson TF-ES report'",
    q("RW3 activities of the P6 schedule R99N-2.xml; float from the SR-08 Goodson TF-ES report. The three wall placements run south to north "
      "(S2P1S1220, S2P1S1210, S2P1S1200) in the 27 work days P6 gives them, and each is split into placement units, 29 in all")))
# --- dates and descriptions of the three placements
units = {}
for t in ORDER:
    m = M[t]; uu = sorted([e for e in U if e["t"] == t], key=lambda e: e["u"])
    units[t] = uu
    od = int(m["od"])
    assert len(wdays(m["es"], od)) == od and wdays(m["es"], od)[-1].isoformat() == m["ef"][:10]
    old = line(TT[t]); ds = re.findall(r"'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)'", old)
    assert len(ds) == 6 and ds[2] == m["p6"]["es"] and ds[5] == m["p6"]["lf"], (t, ds)
    new = old
    for a, b in zip(ds, [m["es"], m["ef"], m["es"], m["ef"], m["ls"], m["lf"]]):
        new = new.replace(q(a), q(b), 1)
    put(TT[t], new)
    i, j = ORDER.index(t), P6ORDER.index(t)
    p6 = f"early {m['p6']['es'][:10]} to {m['p6']['ef'][:10]}"
    where = f"P6 {'also has' if i == j else 'has'} it {POS[j]} ({p6})"
    lo, hi = uu[0]["r"][0], uu[-1]["r"][1]
    extra = ", which takes in the stem north of 24+08 to the end of the model" if hi > 2408.3 else ""
    add_d = (f"; built {POS[i]} of the three wall placements, so the wall goes south to north; {where}; "
             f"{len(uu)} placement units, {fmt(lo)} to {fmt(hi)}{extra}")
    n = TASK[t]; old = line(n)
    mt = re.search(r"'(P6 activity %s, original duration \d+ d, total float \d+ d)'" % t, old)
    put(n, old.replace(q(mt.group(1)), q(mt.group(1) + add_d)))
# --- finish-to-start chain S1090 -> S1220 -> S1210 -> S1200 -> S1230 (was S1090 -> S1200 -> S1210 -> S1220 -> S1230)
SEQ = {363975: ("S2P1S1090", "S2P1S1200"), 363977: ("S2P1S1200", "S2P1S1210"), 363979: ("S2P1S1210", "S2P1S1220"), 363981: ("S2P1S1220", "S2P1S1230")}
chain = ["S2P1S1090"] + ORDER + ["S2P1S1230"]
for (n, (p, s)), (np_, ns) in zip(SEQ.items(), zip(chain, chain[1:])):
    old = line(n)
    assert old.startswith(f"#{n}= IFCRELSEQUENCE({q(newg('seq ' + p + s))},{OH},$,$,#{TASK[p]},#{TASK[s]},#"), n
    new = old.replace(q(newg("seq " + p + s)), q(newg("seq " + np_ + ns))).replace(f",#{TASK[p]},#{TASK[s]},", f",#{TASK[np_]},#{TASK[ns]},")
    put(n, new)
# --- stem AROW: action and activity order
put(STEM_A, line(STEM_A).replace("'Form, Place (P6 S2P1S1200, S2P1S1210, S2P1S1220 RW #3 FORM/PLACE 24+08 to 21+06)'",
    q(f"Form, Place (P6 S2P1S1220, S2P1S1210, S2P1S1200 RW #3 FORM/PLACE, south to north, {fmt(units[ORDER[0]][0]['r'][0])} to {fmt(units[ORDER[-1]][-1]['r'][1])} in 29 placement units)")))
put(STEM_P6, line(STEM_P6).replace("'S2P1S1200, S2P1S1210, S2P1S1220'", q("S2P1S1220, S2P1S1210, S2P1S1200, built in this order, south to north")))
# --- placement units nested in each placement activity
maxid = max(ix); nid = [maxid]; out = []
def add(body):
    nid[0] += 1; out.append(f"#{nid[0]}= {body};"); return nid[0]
for t in ORDER:
    m = M[t]; od = int(m["od"]); E, L = wdays(m["es"], od), wdays(m["ls"], od)
    kids = []
    for e in units[t]:
        de, dl = E[e["k"] - 1].isoformat(), L[e["k"] - 1].isoformat()
        tt = add(f"IFCTASKTIME($,.PREDICTED.,$,.WORKTIME.,'P1D',{q(de + 'T08:00:00')},{q(de + 'T17:00:00')},{q(de + 'T08:00:00')},{q(de + 'T17:00:00')},"
                 f"{q(dl + 'T08:00:00')},{q(dl + 'T17:00:00')},$,'P{m['tf']}D',.F.,$,$,$,$,$,$)")
        name = f"{t} placement {e['u']} of {e['un']}"
        desc = (f"Placement unit {e['u']} of {e['un']} of {t}: RW3 {fmt(e['r'][0])} to {fmt(e['r'][1])}, {e['m3']:.1f} m3 of the stem, "
                f"placed on work day {e['k']} of {od}")
        kids.append(add(f"IFCTASK({q(newg('task ' + name))},{OH},{q(name)},{q(desc)},$,{q('%s-P%02d' % (t, e['u']))},$,'Not Started',$,.F.,$,#{tt},.CONSTRUCTION.)"))
    add(f"IFCRELNESTS({q(newg('nest placements ' + t))},{OH},{q(t + ' placement units')},'South to north',#{TASK[t]},{refs(kids)})")
# --- write
end = len(lines) - 1 - lines[::-1].index("ENDSEC;")
lines[end:end] = out
open(dst, "w", encoding="latin-1", newline="").write("\r\n".join(lines))
print(f"added #{maxid + 1}..#{nid[0]} ({len(out)} lines)")
for t in ORDER:
    print(t, M[t]["es"][:10], M[t]["ef"][:10], M[t]["ls"][:10], M[t]["lf"][:10], len(units[t]), "units")
