#!/usr/bin/env python3
"""Cut model elements into pieces by station along a line, one piece or work unit at a time, and give each piece
its task and its work day.

  python cut_pieces.py meshes.json plan.json --extents            # station range of each element: read this first
  python cut_pieces.py meshes.json plan.json pieces.json

meshes.json comes from lexocad_meshes.py: {"elements": [{"g", "name", "cls", "storey", "vol", "v", "f"}]}, points in
model coordinates. plan.json holds the line ("alignment") and the cut rules ("cuts"); see SKILL.md. Each cut is a
vertical plane square to the line at a station. Closed solids are capped at each cut, so every piece is closed and
the pieces' volumes add up to the element's. An element with no cut rule stays whole, with the task whose
"elements" name it, or with no task.
"""
import argparse
import json
import math
import sys
import uuid

CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"


def as_guid(ref):
    r = str(ref).strip().strip("{}")
    if len(r) == 36:
        n, s = uuid.UUID(r).int, ""
        for _ in range(22):
            s, n = CH[n % 64] + s, n // 64
        return s
    return r


class Line:
    """A polyline in plan, [x, y, station] at each vertex; between vertices the station runs evenly."""

    def __init__(self, pts):
        if len(pts) < 2:
            sys.exit("the alignment needs at least two points")
        self.P = [(float(p[0]), float(p[1])) for p in pts]
        self.S = [float(p[2]) for p in pts]
        if any(b <= a for a, b in zip(self.S, self.S[1:])):
            sys.exit("the alignment's stations must increase from point to point")
        self.T = []
        for (x0, y0), (x1, y1) in zip(self.P, self.P[1:]):
            l = math.hypot(x1 - x0, y1 - y0)
            self.T.append(((x1 - x0) / l, (y1 - y0) / l))

    def station(self, x, y):
        """(station, offset to the right) of the nearest point of the line."""
        best = None
        for i in range(len(self.T)):
            (x0, y0), (x1, y1) = self.P[i], self.P[i + 1]
            dx, dy = x1 - x0, y1 - y0
            t = ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)
            if i > 0:
                t = max(t, 0.0)
            if i < len(self.T) - 1:
                t = min(t, 1.0)
            fx, fy = x0 + t * dx, y0 + t * dy
            d2 = (x - fx) ** 2 + (y - fy) ** 2
            if best is None or d2 < best[0]:
                tx, ty = self.T[i]
                best = (d2, self.S[i] + t * (self.S[i + 1] - self.S[i]), (x - fx) * ty - (y - fy) * tx)
        return best[1], best[2]

    def plane(self, s):
        """The vertical plane square to the line at station s: (x, y, tx, ty); +side is up-station."""
        i = 0
        while i < len(self.T) - 1 and s > self.S[i + 1]:
            i += 1
        f = (s - self.S[i]) / (self.S[i + 1] - self.S[i])
        (x0, y0), (x1, y1) = self.P[i], self.P[i + 1]
        return (x0 + f * (x1 - x0), y0 + f * (y1 - y0)) + self.T[i]


def sd(p, pl):
    return (p[0] - pl[0]) * pl[2] + (p[1] - pl[1]) * pl[3]


def clip(poly, pl, sign):
    res = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        da, db = sign * sd(a, pl), sign * sd(b, pl)
        if da >= 0:
            res.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            res.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(3)))
    return res


def section(V, F, pl):
    """The closed loops where a vertical plane cuts a closed triangle mesh."""
    segs = []
    for f in F:
        p = [V[i] for i in f]
        ds = [sd(q, pl) for q in p]
        pts = []
        for i in range(3):
            a, b, da, db = p[i], p[(i + 1) % 3], ds[i], ds[(i + 1) % 3]
            if (da >= 0) != (db >= 0):
                t = da / (da - db)
                pts.append(tuple(a[k] + t * (b[k] - a[k]) for k in range(3)))
        if len(pts) == 2:
            segs.append(pts)
    key = lambda q: (round(q[0], 4), round(q[1], 4), round(q[2], 4))
    nbr = {}
    for a, b in segs:
        ka, kb = key(a), key(b)
        if ka != kb:
            nbr.setdefault(ka, []).append(kb)
            nbr.setdefault(kb, []).append(ka)
    loops, used = [], set()
    for s0 in list(nbr):
        if s0 in used or len(nbr[s0]) != 2:
            continue
        loop, prev, cur = [s0], None, s0
        used.add(s0)
        while True:
            nx = [q for q in nbr[cur] if q != prev and len(nbr.get(q, [])) == 2]
            if not nx:
                loop = None
                break
            nxt = nx[0] if nx[0] not in used or nx[0] == s0 else (nx[1] if len(nx) > 1 else nx[0])
            if nxt == s0:
                break
            if nxt in used:
                loop = None
                break
            used.add(nxt)
            loop.append(nxt)
            prev, cur = cur, nxt
        if loop and len(loop) >= 3:
            loops.append(loop)
    return loops


def earclip(loop, pl):
    ux, uy = -pl[3], pl[2]
    P2 = [((q[0] - pl[0]) * ux + (q[1] - pl[1]) * uy, q[2]) for q in loop]
    n = len(P2)
    area = sum(P2[i][0] * P2[(i + 1) % n][1] - P2[(i + 1) % n][0] * P2[i][1] for i in range(n))
    idx = list(range(n))
    if area < 0:
        idx.reverse()
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    tris, guard = [], 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        found = False
        for j in range(len(idx)):
            i0, i1, i2 = idx[j - 1], idx[j], idx[(j + 1) % len(idx)]
            a, b, c = P2[i0], P2[i1], P2[i2]
            if cr(a, b, c) <= 1e-12:
                continue
            if any(cr(a, b, P2[k]) > 0 and cr(b, c, P2[k]) > 0 and cr(c, a, P2[k]) > 0 for k in idx if k not in (i0, i1, i2)):
                continue
            tris.append((loop[i0], loop[i1], loop[i2]))
            idx.pop(j)
            found = True
            break
        if not found:
            break
    if len(idx) == 3:
        tris.append(tuple(loop[i] for i in idx))
    return tris


def cut(V, F, planes, cap):
    """Triangles of each region between the planes (len(planes) + 1 regions), capped at each plane if cap."""
    m = len(planes)
    regs = [[] for _ in range(m + 1)]
    rid = lambda p: sum(1 for pl in planes if sd(p, pl) >= 0)
    for f in F:
        tri = [tuple(V[i]) for i in f]
        rs = [rid(p) for p in tri]
        lo, hi = min(rs), max(rs)
        if lo == hi:
            regs[lo].append(tri)
            continue
        for j in range(lo, hi + 1):
            poly = tri
            if j > 0:
                poly = clip(poly, planes[j - 1], 1)
            if len(poly) >= 3 and j < m:
                poly = clip(poly, planes[j], -1)
            for k in range(1, len(poly) - 1):
                regs[j].append([poly[0], poly[k], poly[k + 1]])
    if cap:
        for j, pl in enumerate(planes):
            for loop in section(V, F, pl):
                for a, b, c in earclip(loop, pl):
                    nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
                    ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
                    up = (a, b, c) if nx * pl[2] + ny * pl[3] > 0 else (a, c, b)   # faces up-station
                    regs[j].append(list(up))
                    regs[j + 1].append([up[0], up[2], up[1]])
    return regs


def volume(tris):
    return sum(a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
               for a, b, c in tris) / 6


def flat(tris):
    idx, V, F = {}, [], []
    for t in tris:
        ff = []
        for p in t:
            k = (round(p[0], 3), round(p[1], 3), round(p[2], 3))
            if k not in idx:
                idx[k] = len(V)
                V.append(k)
            ff.append(idx[k])
        if len(set(ff)) == 3:
            F.extend(ff)
    return [c for p in V for c in p], F


def work_day_count(t, cal):
    """Work days from the task's early start to its early finish on its calendar."""
    import datetime as dt
    off, on = set(cal.get("nonwork", [])), set(cal.get("work", []))
    d, e, n = dt.date.fromisoformat(t["es"][:10]), dt.date.fromisoformat(t["ef"][:10]), 0
    while d <= e:
        s = d.isoformat()
        n += s not in off and (d.weekday() in cal.get("work_week", [0, 1, 2, 3, 4]) or s in on)
        d += dt.timedelta(days=1)
    return max(1, n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("meshes")
    ap.add_argument("plan")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--extents", action="store_true", help="print each element's station and offset range, and stop")
    a = ap.parse_args()

    M = json.load(open(a.meshes, encoding="utf-8"))["elements"]
    plan = json.load(open(a.plan, encoding="utf-8"))
    for e in M:
        e["g"] = as_guid(e["g"])
    rules = plan.get("cuts", [])
    line = Line(plan["alignment"]["points"]) if (rules or a.extents) else None

    def matches(r, e):
        return e["g"] in {as_guid(x) for x in r.get("elements", [])} or (r.get("name_prefix") and e["name"].startswith(r["name_prefix"]))

    if a.extents:
        for e in M:
            so = [line.station(p[0], p[1]) for p in e["v"]]
            ss, oo = [s for s, o in so], [o for s, o in so]
            print(f"{e['name'][:40]:40s} {e['g']}  stations {min(ss):10.3f} to {max(ss):10.3f}  offset {min(oo):8.3f} to {max(oo):8.3f}")
        return
    if not a.out:
        sys.exit("name the output file, or use --extents")

    T = {t["id"]: t for t in plan["tasks"]}
    cals = plan.get("calendars", {})
    whole = {}
    for t in plan["tasks"]:
        for g in t.get("elements", []):
            whole.setdefault(as_guid(g), t["id"])
    for r in rules:
        if r["task"] not in T:
            sys.exit(f"cut rule for {r['task']}: not a task of the plan")
        r["days"] = work_day_count(T[r["task"]], cals.get(T[r["task"]].get("calendar"), {}))
        L = r["to"] - r["from"]
        if r.get("unit_length"):
            r["n"] = max(1, math.ceil(L / r["unit_length"] - 0.05))   # equal units, at most 5 % longer than unit_length
        else:
            r["n"] = int(r.get("pieces", r["days"]))
        r["w"] = L / r["n"]

    out, units, warn = [], {}, []
    for e in M:
        base = {"g": e["g"], "name": e["name"], "cls": e.get("cls"), "storey": e.get("storey")}
        mine = [r for r in rules if matches(r, e)]
        if not mine:
            V, F = flat([[e["v"][i] for i in f] for f in e["f"]])
            out.append(dict(base, task=whole.get(e["g"]), piece=1, pieces=1, day=None, days=None, r=None, m3=None, v=V, f=F))
            continue
        es = [line.station(p[0], p[1])[0] for p in e["v"]]
        smin, smax = min(es), max(es)
        # cut only inside the element: a plane at or past its end would leave a piece with no thickness
        bnd = sorted({round(r["from"] + k * r["w"], 4) for r in mine for k in range(r["n"] + 1)})
        bnd = [b for b in bnd if smin + 1e-4 < b < smax - 1e-4]
        cap = all(r.get("cap", True) for r in mine)
        regs = cut(e["v"], e["f"], [line.plane(s) for s in bnd], cap)
        v_all = volume([[e["v"][i] for i in f] for f in e["f"]])
        v_sum = 0.0
        for j, tris in enumerate(regs):
            if not tris:
                continue
            lo = bnd[j - 1] if j > 0 else round(smin, 4)
            hi = bnd[j] if j < len(bnd) else round(smax, 4)
            mid = (lo + hi) / 2
            hit = next((r for r in mine if r["from"] - 1e-6 <= mid <= r["to"] + 1e-6), None)
            if hit is None:
                ss = [line.station(p[0], p[1])[0] for t3 in tris for p in t3]
                c = (min(ss) + max(ss)) / 2
                near = min(mine, key=lambda r: max(r["from"] - c, c - r["to"], 0))
                if near.get("clamp"):
                    hit, mid = near, min(max(c, near["from"] + near["w"] / 2), near["to"] - near["w"] / 2)
                else:
                    warn.append(f"{e['name']} ({e['g']}): a part from station {min(ss):.2f} to {max(ss):.2f} is outside every cut rule, "
                                "so it has no task; widen the rule's from and to to the element's extents (--extents), or set clamp")
            vol = volume(tris)
            v_sum += vol
            V, F = flat(tris)
            rec = dict(base, task=None, piece=None, pieces=None, day=None, days=None, r=[lo, hi], m3=round(vol, 2) if cap else None, v=V, f=F)
            if hit:
                k = max(1, min(hit["n"], int((mid - hit["from"]) / hit["w"]) + 1))
                jj = hit["n"] - k + 1 if hit.get("direction", "up") == "down" else k
                day = math.ceil(jj * hit["days"] / hit["n"] - 1e-9)
                rec.update(task=hit["task"], piece=jj, pieces=hit["n"], day=day, days=hit["days"], remove=bool(hit.get("remove")))
                if hit.get("unit_length") or hit.get("units"):
                    u = units.setdefault(hit["task"], {}).setdefault(jj, {"from": None, "to": None, "day": day, "m3": 0.0})
                    lo_, hi_ = hit["from"] + (k - 1) * hit["w"], hit["from"] + k * hit["w"]
                    u["from"], u["to"] = round(lo_, 3), round(hi_, 3)
                    if cap:
                        u["m3"] += vol
            out.append(rec)
        if cap and v_all > 0 and abs(v_sum - v_all) > 0.005 * v_all:
            warn.append(f"{e['name']} ({e['g']}): pieces hold {v_sum:.2f} m3 but the element holds {v_all:.2f} m3; "
                        "check that its mesh is closed, or set cap false for an open surface")

    U = {k: [dict(v, m3=round(v["m3"], 2), unit=j) for j, v in sorted(d.items())] for k, d in units.items()}
    json.dump({"station_format": plan.get("station_format", "plus"), "elements": out, "units": U}, open(a.out, "w"), separators=(",", ":"))
    print(f"{len(out)} pieces from {len(M)} elements -> {a.out}")
    for r in rules:
        ps = [p for p in out if p["task"] == r["task"] and matches(r, p | {"name": p["name"]})]
        per = {}
        for p in ps:
            per.setdefault(p["day"], []).append(p)
        busiest = max(per.values(), key=lambda x: sum(p["m3"] or 0 for p in x)) if per else []
        print(f"  {r['task']}: {r['n']} {'units' if r.get('unit_length') else 'pieces'} of {r['w']:.2f} from {r['from']} to {r['to']}, "
              f"{r.get('direction', 'up')}, over {r['days']} work days"
              + (f"; busiest day {busiest[0]['day']}: {sum(p['m3'] or 0 for p in busiest):.1f} m3" if busiest and busiest[0]["m3"] else ""))
    for w in warn:
        print("warning: " + w, file=sys.stderr)


if __name__ == "__main__":
    main()
