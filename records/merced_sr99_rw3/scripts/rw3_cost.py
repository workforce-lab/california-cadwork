import sys, os, json, collections
sys.path.insert(0, sys.argv[2]); import xlrd
D, OUT = sys.argv[1], sys.argv[3]
sh = xlrd.open_workbook(os.path.join(D, "MER99_HCSS_excel.xls")).sheet_by_index(0)
H = [str(sh.cell_value(0, c)) for c in range(sh.ncols)]
X = [dict(zip(H, [sh.cell_value(r, c) for c in range(sh.ncols)])) for r in range(1, sh.nrows)]
row = {}
for x in X: row[(int(x["***Biditem"]), str(x["***Activity"]).strip())] = x
def item(bi, act): return row[(bi, act)]
# model volumes (Lexocad): RW3 main stem and footing; all retaining-wall stems and footings
STEM, FOOT, ALLSTEM, ALLFOOT = 1311.49, 1037.13, 4020.8, 3068.8
sw, sf = STEM / ALLSTEM, FOOT / ALLFOOT
rebar_rate = item(83, "52100")["Direct Total"] / (ALLSTEM + ALLFOOT)    # $ per m3 of model concrete
BAR3, BAR4 = 102.99, 157.21                                             # Concrete barrier m3, RW3 and RW4 buildings
sb = BAR3 / (BAR3 + BAR4)
bf_q = item(48, "19310")["Quantity"]; rw3_bf = item(48, "1933031")["Quantity"] + item(48, "1933032")["Quantity"]
lines = collections.defaultdict(list)
def add(act, bi, code, share, basis):
    x = item(bi, code); c = x["Direct Total"] * share
    lines[act].append(dict(bid=bi, code=code, desc=x["Description"], qty=x["Quantity"], unit=x["Units"], total=round(x["Direct Total"], 2), share=round(share, 4), basis=basis, cost=round(c, 2)))
# footing
add("S2P1S1090", 75, "51100", sf, "RW3 footing share of model footing volume")
add("S2P1S1090", 75, "51105", sf, "RW3 footing share of model footing volume")
add("S2P1S1090", 83, "52100", FOOT * rebar_rate / item(83, "52100")["Direct Total"], "RW3 footing share of model wall concrete")
# stem (split over the three placements by station length)
stem = []
for bi, code in [(75, "51106"), (75, "51108"), (75, "51110"), (75, "51115"), (75, "51500"), (75, "51510"), (75, "51520"), (75, "51550"), (75, "99560"), (79, "51530"), (79, "51531"), (86, "59110")]:
    stem.append((bi, code, sw, "RW3 stem share of model stem volume"))
stem.append((83, "52100", STEM * rebar_rate / item(83, "52100")["Direct Total"], "RW3 stem share of model wall concrete"))
placements = {"S2P1S1200": 2408.202 - 2291.0, "S2P1S1210": 2291.0 - 2174.0, "S2P1S1220": 2174.0 - 2106.0}
L = sum(placements.values())
for act, ln in placements.items():
    for bi, code, s, basis in stem: add(act, bi, code, s * ln / L, basis + f"; placement {ln:.1f} m of {L:.1f} m")
# backfill
add("S2P1S1230", 48, "1933031", 1.0, "RW3 item")
add("S2P1S1230", 48, "1933032", 1.0, "RW3 item")
add("S2P1S1230", 48, "19310", rw3_bf / bf_q, "RW3 backfill m3 of item m3")
add("S2P1S1230", 48, "19320", rw3_bf / bf_q, "RW3 backfill m3 of item m3")
add("S2P1S1230", 48, "1933060", sw, "RW3 stem share of model stem volume")
# 732A barrier, RW3 share of RW3 + RW4
for code in ("51386", "51510", "52100", "83500"): add("S2P1S1240", 122, code, sb, "RW3 share of RW3 + RW4 barrier volume")
bud = {a: round(sum(l["cost"] for l in v), 2) for a, v in lines.items()}
unscheduled = [dict(bid=46, code="1922503", desc=item(46, "1922503")["Description"], cost=round(item(46, "1922503")["Direct Total"], 2), why="no P6 activity")]
json.dump(dict(lines=lines, budget=bud, unscheduled=unscheduled, shares=dict(stem=sw, footing=sf, barrier=sb, rebar_rate=rebar_rate, backfill=rw3_bf / bf_q)), open(os.path.join(OUT, "rw3_cost.json"), "w"), indent=1)
with open(os.path.join(OUT, "rw3_budgets.csv"), "w") as f:
    f.write("ActivityId,Budget\n")
    for a, b in bud.items(): f.write(f"{a},{b:.2f}\n")
print("shares", {k: round(v, 4) for k, v in dict(stem=sw, footing=sf, barrier=sb, backfill=rw3_bf / bf_q).items()}, "rebar $/m3", round(rebar_rate, 2))
for a, v in lines.items():
    print(f"{a}  ${bud[a]:>12,.0f}")
    for l in v: print(f"    {l['bid']:3d} {l['code']:8s} {l['desc'][:32]:32s} {l['total']:>11,.0f} x {l['share']:.4f} = {l['cost']:>10,.0f}")
print("RW3 scheduled total", f"${sum(bud.values()):,.0f}", "| unscheduled", unscheduled)
