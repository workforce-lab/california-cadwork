"""Cut RW3 footing, stem, rail and the haul road into one piece per work day along the RW3 layout line,
and write the page data (rw3_elements.json, meta.json).
Usage: python pieces.py rw3_page_data.json haul_geom.json referents.json outdir"""
import json, sys, math, copy
pd_path, haul_path, ref_path, out = sys.argv[1:5]
d = json.load(open(pd_path))
hg = json.load(open(haul_path))
refs = json.load(open(ref_path))

# ---------- ROUTE99 ("New SR 99") polyline from the station referents ----------
st = {}
for r in refs:
    n = r["name"]
    if "+" not in n:
        continue
    a, b = n.split("+")
    s = int(a) * 100 + float(b)
    if s <= 2600:
        st.setdefault(round(s, 3), (r["x"], r["y"]))
SK = sorted(st)
PT = [st[k] for k in SK]
for i in range(len(SK) - 1):
    ch = math.dist(PT[i], PT[i + 1])
    assert abs(ch - (SK[i + 1] - SK[i])) < 0.5, (SK[i], ch)
DIR = []
for i in range(len(SK) - 1):
    dx, dy = PT[i + 1][0] - PT[i][0], PT[i + 1][1] - PT[i][1]
    l = math.hypot(dx, dy)
    DIR.append((dx / l, dy / l))

def project(x, y):
    best = None
    for i in range(len(SK) - 1):
        (x0, y0), (x1, y1) = PT[i], PT[i + 1]
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L2))
        fx, fy = x0 + t * dx, y0 + t * dy
        dd = (x - fx) ** 2 + (y - fy) ** 2
        if best is None or dd < best[0]:
            ux, uy = DIR[i]
            best = (dd, SK[i] + t * (SK[i + 1] - SK[i]), (x - fx) * uy - (y - fy) * ux)
    return best[1], best[2]  # ROUTE99 station, offset (+ right)

# RW3 layout line: 17.64 m right of ROUTE99, stationed 21+06.000 where it meets ROUTE99 21+06 (sheet L-3)
OFF = 17.64
NV = []
for i in range(len(SK)):
    a = DIR[max(0, i - 1)]; b = DIR[min(len(DIR) - 1, i)]
    tx, ty = a[0] + b[0], a[1] + b[1]; l = math.hypot(tx, ty); tx, ty = tx / l, ty / l
    NV.append((ty, -tx))
Q = [(PT[i][0] + OFF * NV[i][0], PT[i][1] + OFF * NV[i][1]) for i in range(len(SK))]
LQ = [0.0]
for i in range(len(SK) - 1):
    LQ.append(LQ[-1] + math.dist(Q[i], Q[i + 1]))

def seg(S):
    for i in range(len(SK) - 1):
        if S <= SK[i + 1] or i == len(SK) - 2:
            return i

def lq(S):
    i = seg(S); f = (S - SK[i]) / (SK[i + 1] - SK[i])
    return LQ[i] + f * (LQ[i + 1] - LQ[i])

L2106 = lq(2106.0)
def rw3(S):
    return 2106.0 + lq(S) - L2106

def route_of(R):
    lo, hi = SK[0], SK[-1]
    for _ in range(60):
        m = (lo + hi) / 2
        if rw3(m) < R: lo = m
        else: hi = m
    return (lo + hi) / 2

def plane(R):
    S = route_of(R); i = seg(S); f = (S - SK[i]) / (SK[i + 1] - SK[i])
    fx = PT[i][0] + f * (PT[i + 1][0] - PT[i][0]); fy = PT[i][1] + f * (PT[i + 1][1] - PT[i][1])
    tx, ty = DIR[i]
    return (fx, fy, tx, ty, R, S)

def sd(p, pl):
    return (p[0] - pl[0]) * pl[2] + (p[1] - pl[1]) * pl[3]

print("RW3 24+08.202 lies at ROUTE99", round(route_of(2408.202), 3), "; RW3 line length on ROUTE99 21+06..24+08.202:", round(route_of(2408.202) - 2106, 3))

# ---------- clipping ----------
def clip(poly, pl, sign):
    res = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        da, db = sign * sd(a, pl), sign * sd(b, pl)
        if da >= 0: res.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            res.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(3)))
    return res

def section(V, F, pl):
    """cross-section loops of a closed mesh with a vertical plane"""
    segs = []
    for f in F:
        p = [V[i] for i in f]; ds = [sd(q, pl) for q in p]
        pts = []
        for i in range(3):
            a, b, da, db = p[i], p[(i + 1) % 3], ds[i], ds[(i + 1) % 3]
            if (da >= 0) != (db >= 0):
                t = da / (da - db); pts.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(3)))
        if len(pts) == 2: segs.append(pts)
    key = lambda q: (round(q[0], 4), round(q[1], 4), round(q[2], 4))
    nbr = {}
    for a, b in segs:
        ka, kb = key(a), key(b)
        if ka == kb: continue
        nbr.setdefault(ka, []).append(kb); nbr.setdefault(kb, []).append(ka)
    loops, used = [], set()
    for s0 in list(nbr):
        if s0 in used or len(nbr[s0]) != 2: continue
        loop, prev, cur = [s0], None, s0; used.add(s0)
        while True:
            nx = [q for q in nbr[cur] if q != prev and len(nbr.get(q, [])) == 2]
            if not nx: loop = None; break
            nxt = nx[0] if nx[0] not in used or nx[0] == s0 else (nx[1] if len(nx) > 1 else nx[0])
            if nxt == s0: break
            if nxt in used: loop = None; break
            used.add(nxt); loop.append(nxt); prev, cur = cur, nxt
        if loop and len(loop) >= 3: loops.append(loop)
    return loops

def earclip(loop, pl):
    ux, uy = -pl[3], pl[2]
    P2 = [((q[0] - pl[0]) * ux + (q[1] - pl[1]) * uy, q[2]) for q in loop]
    area = sum(P2[i][0] * P2[(i + 1) % len(P2)][1] - P2[(i + 1) % len(P2)][0] * P2[i][1] for i in range(len(P2)))
    idx = list(range(len(loop)))
    if area < 0: idx.reverse()
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    tris, guard = [], 0
    while len(idx) > 3 and guard < 10000:
        guard += 1; found = False
        for j in range(len(idx)):
            i0, i1, i2 = idx[j - 1], idx[j], idx[(j + 1) % len(idx)]
            a, b, c = P2[i0], P2[i1], P2[i2]
            if cr(a, b, c) <= 1e-12: continue
            inside = False
            for k in idx:
                if k in (i0, i1, i2): continue
                p = P2[k]
                if cr(a, b, p) > 0 and cr(b, c, p) > 0 and cr(c, a, p) > 0: inside = True; break
            if inside: continue
            tris.append((loop[i0], loop[i1], loop[i2])); idx.pop(j); found = True; break
        if not found: break
    if len(idx) == 3: tris.append(tuple(loop[i] for i in idx))
    return tris

def cut_element(V, F, planes, cap):
    """returns list of triangle lists, one per region (len(planes)+1 regions)"""
    m = len(planes)
    regs = [[] for _ in range(m + 1)]
    rid = lambda p: sum(1 for pl in planes if sd(p, pl) >= 0)
    for f in F:
        tri = [tuple(V[i]) for i in f]
        rs = [rid(p) for p in tri]
        lo, hi = min(rs), max(rs)
        if lo == hi:
            regs[lo].append(tri); continue
        for j in range(lo, hi + 1):
            poly = tri
            if j > 0: poly = clip(poly, planes[j - 1], 1)
            if len(poly) >= 3 and j < m: poly = clip(poly, planes[j], -1)
            for k in range(1, len(poly) - 1):
                regs[j].append([poly[0], poly[k], poly[k + 1]])
    if cap:
        for j, pl in enumerate(planes):
            for loop in section(V, F, pl):
                for a, b, c in earclip(loop, pl):
                    nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
                    ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
                    up = (a, b, c) if nx * pl[2] + ny * pl[3] > 0 else (a, c, b)  # faces up-station
                    regs[j].append(list(up)); regs[j + 1].append([up[0], up[2], up[1]])
    return regs

def mesh(tris):
    idx, V, F = {}, [], []
    for t in tris:
        ff = []
        for p in t:
            k = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
            if k not in idx: idx[k] = len(V); V.append(k)
            ff.append(idx[k])
        if len(set(ff)) == 3: F.append(ff)
    return V, F

def fmt(R):
    a = int(R // 100); b = R - a * 100
    return f"{a}+{b:05.2f}"

# ---------- schedule: move 51106 to the access road ----------
tasks = copy.deepcopy(d["tasks"])
acc_lines, acc = [], 0.0
for t in tasks:
    keep = []
    for l in t["lines"]:
        if l["code"] == "51106":
            acc += l["cost"]; t["budget"] -= l["cost"]; acc_lines.append(l)
        else:
            keep.append(l)
    t["lines"] = keep
share = sum(l["share"] for l in acc_lines)
ACC = dict(id="HB 51106", name="ACCESS IN FRONT OF WALL (HeavyBid, not in P6)", od=6.0,
           es="2028-08-01T08:00:00", ef="2028-08-08T17:00:00", ls="2028-12-29T08:00:00", lf="2029-01-05T17:00:00",
           tf=108, budget=acc, added=True,
           lines=[dict(bid=75, code="51106", desc="Access in front of Wall", qty=1, unit="LS", total=acc_lines[0]["total"], share=round(share, 4), cost=acc,
                       basis="RW3 stem share of model stem volume; HeavyBid prices it once (1 LS, crew ACCESS, 144 MH, 6 days) for all walls of item 75")])
tasks.insert(0, ACC)
print("access budget", round(acc, 2), "share", round(share, 4), "total", round(sum(t["budget"] for t in tasks), 2))

# ---------- what each piece is ----------
TOP, BOT = 2408.202, 2106.0
# the whole model element is built: its station extent, a hair wider so no sliver is left
EXT = {}
for e in d["elements"]:
    if e["grp"] in ("footing", "stem", "barrier"):
        R = [rw3(project(p[0], p[1])[0]) for p in e["v"]]
        EXT[e["grp"]] = (min(R) - 0.01, max(R) + 0.01)
print("model extents", {g: (fmt(a), fmt(b)) for g, (a, b) in EXT.items()})
def run(lo, hi, task, n):
    """n equal pieces from lo (south) up to hi (north): day 1 at lo"""
    w = (hi - lo) / n
    return [(lo + k * w, lo + (k + 1) * w, task, k + 1, n) for k in range(n)]
UNIT = 14.63  # placement unit of records/rw3_wall_forms
def placements(lo, hi, task, D):
    """placement units no longer than UNIT (to 0.05 of a unit) from lo (south) up to hi, spread evenly over the D work days, the last on day D"""
    n = max(1, math.ceil((hi - lo) / UNIT - 0.05)); w = (hi - lo) / n
    return [(lo + j * w, lo + (j + 1) * w, task, math.ceil((j + 1) * D / n - 1e-9), D, dict(u=j + 1, un=n)) for j in range(n)]
PLAN = {
    "footing": run(*EXT["footing"], "S2P1S1090", 9),
    "stem": placements(EXT["stem"][0], 2174.0, "S2P1S1220", 7) + placements(2174.0, 2291.0, "S2P1S1210", 10) + placements(2291.0, EXT["stem"][1], "S2P1S1200", 10),
    "barrier": run(*EXT["barrier"], "S2P1S1240", 12),
}
# south to north: the three P6 placements run in the order S1220, S1210, S1200, each with its P6 duration, in the
# 27 work days P6 gives them (from the start of S1200 to the finish of S1220), so nothing else moves
import datetime as _dt
def wdays(start, n):
    d0 = _dt.date.fromisoformat(start[:10]); out = []
    while len(out) < n:
        if d0.weekday() < 5: out.append(d0)
        d0 += _dt.timedelta(days=1)
    return out
TT = {t["id"]: t for t in tasks}
ORDER = ["S2P1S1220", "S2P1S1210", "S2P1S1200"]
starts = {m: TT["S2P1S1200"][m] for m in ("es", "ls")}
for m, f in (("es", "ef"), ("ls", "lf")):
    cur = starts[m]
    for i in ORDER:
        t = TT[i]
        t.setdefault("p6", {k: t[k] for k in ("es", "ef", "ls", "lf")})
        ds = wdays(cur, int(t["od"]) + 1)
        t[m] = ds[0].isoformat() + "T08:00:00"; t[f] = ds[-2].isoformat() + "T17:00:00"; t["reseq"] = True
        cur = ds[-1].isoformat()
print("resequenced", [(i, TT[i]["es"][:10], TT[i]["ef"][:10], TT[i]["ls"][:10], TT[i]["lf"][:10]) for i in ORDER],
      "P6 S1220 finish", TT["S2P1S1220"]["p6"]["ef"][:10], TT["S2P1S1220"]["p6"]["lf"][:10])
assert TT["S2P1S1200"]["ef"] == TT["S2P1S1220"]["p6"]["ef"] and TT["S2P1S1200"]["lf"] == TT["S2P1S1220"]["p6"]["lf"]
tasks.sort(key=lambda t: (t["es"], t["id"]))

elements = []
def add_pieces(e, plan, cap, clamp=False, cut=False):
    bnd = sorted({round(x, 4) for a, b, *_ in plan for x in (a, b)})
    planes = [plane(R) for R in bnd]
    regs = cut_element(e["v"], e["f"], planes, cap)
    for j, tris in enumerate(regs):
        if not tris: continue
        lo = bnd[j - 1] if j > 0 else None; hi = bnd[j] if j < len(bnd) else None
        mid = (lo + hi) / 2 if lo is not None and hi is not None else None
        hit = None
        if mid is not None:
            hit = next((p for p in plan if p[0] <= mid <= p[1]), None)
        elif clamp:
            hit = min(plan, key=lambda p: p[0]) if hi is not None else max(plan, key=lambda p: p[1])
        V, F = mesh(tris)
        rec = dict(gid=e["gid"], name=e["name"], storey=e["storey"], grp=e["grp"], vol=e["vol"], v=V, f=F,
                   r=[round(lo, 2) if lo is not None else None, round(hi, 2) if hi is not None else None])
        if hit:
            rec.update(t=hit[2], k=hit[3], n=hit[4])
            if len(hit) > 5:
                rec.update(hit[5])
                vol = sum((a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6 for a, b, c in tris)
                zs = [p[2] for t3 in tris for p in t3]
                rec.update(m3=round(vol, 1), h=round(max(zs) - min(zs), 2))
        if cut: rec["cut"] = True
        elements.append(rec)

for e in d["elements"]:
    if e["grp"] in PLAN:
        add_pieces(e, PLAN[e["grp"]], cap=True)
    else:
        elements.append(dict(gid=e["gid"], name=e["name"], storey=e["storey"], grp=e["grp"], vol=e["vol"], v=[tuple(p) for p in e["v"]], f=e["f"], r=None))

# haul road: six pieces from its north-west end (ramp 1, where trucks enter) to its south-east end
hr = [project(p[0], p[1]) for e in hg["elements"] if e["name"] == "Haul road pavement" for p in e["v"]]
Rs = [rw3(s) for s, o in hr]
hlo, hhi = min(Rs), max(Rs)
print("haul road RW3 stations", fmt(hlo), "to", fmt(hhi), "offsets", round(min(o for s, o in hr), 1), round(max(o for s, o in hr), 1))
HPLAN = run(hlo, hhi, "HB 51106", 6)
for e in hg["elements"]:
    rec = dict(gid=e["g"], name=e["name"], storey=e["storey"], grp="haul", vol=round(e["vol"], 1) if e["vol"] else None, v=e["v"], f=e["f"])
    add_pieces(rec, HPLAN, cap=False, clamp=True, cut=e["cls"] == "IFCEARTHWORKSCUT")

# report RW3 extents
for g in ("footing", "stem", "barrier"):
    e = next(x for x in d["elements"] if x["grp"] == g)
    pr = [project(p[0], p[1]) for p in e["v"]]
    R = [rw3(s) for s, o in pr]
    print(g, "model runs", fmt(min(R)), "to", fmt(max(R)), "offset", round(min(o for s, o in pr), 2), round(max(o for s, o in pr), 2))
from collections import Counter
print(Counter((x["grp"], x.get("t")) for x in elements))

# ---------- write ----------
Vall = [p for e in elements for p in e["v"]]
c = [round((min(p[i] for p in Vall) + max(p[i] for p in Vall)) / 2, 1) for i in range(3)]
c[2] = round(min(p[2] for p in Vall), 1)
rows = []
for e in elements:
    v = [round(x - c[i], 2) for p in e["v"] for i, x in enumerate(p)]
    fl = [i for t in e["f"] for i in t]
    r = {k: e[k] for k in ("gid", "name", "storey", "grp", "vol", "r") }
    for k in ("t", "k", "n", "cut", "u", "un", "m3", "h"):
        if k in e: r[k] = e[k]
    r.update(v=v, f=fl)
    rows.append(json.dumps(r, separators=(",", ":")))
with open(out + "/rw3_elements.json", "w") as f:
    f.write("[\n" + ",\n".join(rows) + "\n]\n")
groups = copy.deepcopy(d["groups"])
assert "; 51106, 51500," in groups["stem"]["R"]
groups["stem"]["R"] = groups["stem"]["R"].replace("; 51106, 51500,", "; 51500,")
groups["haul"] = dict(A="Access in front of Wall, HeavyBid 51106, put in the six work days before the footing (not a P6 activity)",
                      R="HeavyBid 51106 Access in front of Wall: crew ACCESS (8CP66PAD, 8DZD4, 8WATER, E04, E07, L03), 1 LS, 144 MH, 6 days",
                      tasks=["HB 51106"])
meta = dict(tasks=[{k: t[k] for k in ("id", "name", "od", "es", "ef", "ls", "lf", "tf", "budget")} | dict(added=t.get("added", False), reseq=t.get("reseq", False), p6=t.get("p6"), lines=[{k: l[k] for k in ("bid", "code", "desc", "qty", "unit", "total", "share", "cost", "basis")} for l in t["lines"]]) for t in tasks],
            groups=groups, unscheduled=d["unscheduled"], shares={k: round(v, 4) for k, v in d["shares"].items()}, origin=c,
            haul=dict(lo=round(hlo, 2), hi=round(hhi, 2)))
json.dump(meta, open(out + "/meta.json", "w"), separators=(",", ":"))
import os
print("origin", c, "elements", len(elements), "bytes", os.path.getsize(out + "/rw3_elements.json"))
