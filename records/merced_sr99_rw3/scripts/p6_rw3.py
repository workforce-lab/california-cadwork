import sys, csv, re, xml.etree.ElementTree as ET
NS = {"p": "http://xmlns.oracle.com/Primavera/P6Professional/V25.12/API/BusinessObjects"}
root = ET.parse(sys.argv[1]).getroot(); proj = root.find("p:Project", NS)
t = lambda e, k: (e.find("p:" + k, NS).text if e.find("p:" + k, NS) is not None else None)
cal = {t(c, "ObjectId"): t(c, "Name") for c in root.iter("{%s}Calendar" % NS["p"]) if t(c, "ObjectId")}
tf = {}
rows = list(csv.reader(open(sys.argv[2], encoding="utf-8-sig")))
for r in rows[2:]:
    if len(r) >= 8: tf[r[0].strip()] = r[3].strip()
A = {}
for a in proj.findall("p:Activity", NS):
    A[t(a, "ObjectId")] = dict(id=t(a, "Id"), name=t(a, "Name"), od=float(t(a, "PlannedDuration")) / 8, es=(t(a, "RemainingEarlyStartDate") or t(a, "StartDate"))[:10],
                               ef=(t(a, "RemainingEarlyFinishDate") or t(a, "FinishDate"))[:10], cal=cal.get(t(a, "CalendarObjectId")), type=t(a, "Type"))
P = {}; Sx = {}
for r in proj.findall("p:Relationship", NS):
    p, s = t(r, "PredecessorActivityObjectId"), t(r, "SuccessorActivityObjectId")
    ty = {"Finish to Start": "FS", "Start to Start": "SS", "Finish to Finish": "FF", "Start to Finish": "SF"}[t(r, "Type")]
    lag = float(t(r, "Lag") or 0) / 8
    P.setdefault(s, []).append((p, ty, lag)); Sx.setdefault(p, []).append((s, ty, lag))
pat = re.compile(sys.argv[3], re.I)
for k, v in sorted(A.items(), key=lambda kv: kv[1]["es"]):
    if pat.search(v["name"]):
        print(f"{v['id']:10s} {v['name']:42s} OD {v['od']:4.0f} d  {v['es']} -> {v['ef']}  TF {tf.get(v['id'],'')}  cal '{v['cal']}'")
        for p, ty, lag in P.get(k, []): print(f"      pred  {A[p]['id']:10s} {ty}{'+%gd' % lag if lag else ''}  {A[p]['name']}")
        for s, ty, lag in Sx.get(k, []): print(f"      succ  {A[s]['id']:10s} {ty}{'+%gd' % lag if lag else ''}  {A[s]['name']}")
