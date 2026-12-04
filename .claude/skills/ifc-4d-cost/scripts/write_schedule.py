#!/usr/bin/env python3
"""Write a plan's schedule and costs into an IFC4 or IFC4X3 file, as new lines of text.

  python write_schedule.py model.ifc plan.json out.ifc [--units pieces.json]

It adds an IfcWorkSchedule with one IfcTask and IfcTaskTime per task, an IfcRelSequence per link, an
IfcRelAssignsToProcess from each task's elements, the work units of a task nested under it, an IfcCostSchedule with
one IfcCostItem per task and one per cost line, and the property sets the plan lists. Every new entity is a new line
before the DATA section's ENDSEC. The only existing line it changes is the IfcUnitAssignment, when the model has no
monetary unit yet. The file is never opened through an IFC library, which would rewrite every line.

GlobalIds are made from the plan's guid_seed and each entity's role, so the same plan gives the same ids every time,
and a file that already holds the plan's tasks is refused rather than written twice.
"""
import argparse
import datetime as dt
import json
import math
import re
import sys
import uuid

CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
SEQ = {"FS": ".FINISH_START.", "SS": ".START_START.", "FF": ".FINISH_FINISH.", "SF": ".START_FINISH."}
DEFAULT_CAL = {"work_week": [0, 1, 2, 3, 4], "nonwork": [], "work": []}


def compress(u):
    n, s = u.int, ""
    for _ in range(22):
        s, n = CH[n % 64] + s, n // 64
    return s


def as_guid(ref):
    """An IFC GlobalId from a 22-character GlobalId or a 36-character UUID, with or without braces."""
    r = ref.strip().strip("{}")
    if len(r) == 36:
        return compress(uuid.UUID(r))
    return r


def s21(s):
    """A string literal of ISO 10303-21: quotes and backslashes doubled, other characters outside ASCII as \\X2\\."""
    out = []
    for ch in str(s):
        o = ord(ch)
        if ch == "'":
            out.append("''")
        elif ch == "\\":
            out.append("\\\\")
        elif 32 <= o < 127:
            out.append(ch)
        elif o <= 0xFFFF:
            out.append("\\X2\\%04X\\X0\\" % o)
        else:
            out.append("\\X4\\%08X\\X0\\" % o)
    return "'" + "".join(out) + "'"


def opt(s):
    return "$" if s is None or s == "" else s21(s)


def dur(days):
    if days is None:
        return "$"
    days = float(days)
    return "'%sP%gD'" % ("-" if days < 0 else "", abs(days))


def refs(ids):
    return "(" + ",".join("#%d" % i for i in ids) + ")"


def work_days(start, n, cal):
    """The first n work days from the date of start on, as dates."""
    off, on = set(cal.get("nonwork", [])), set(cal.get("work", []))
    d, out = dt.date.fromisoformat(start[:10]), []
    while len(out) < n:
        s = d.isoformat()
        if s not in off and (d.weekday() in cal.get("work_week", [0, 1, 2, 3, 4]) or s in on):
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def station(x, form):
    if form == "plain":
        return f"{x:.2f}"
    neg, x = x < 0, abs(x)
    a = int(x // 100)
    return ("-" if neg else "") + f"{a}+{x - a * 100:05.2f}"


def value(v, mon):
    """A property value: a bare string is IfcText, an int IfcInteger, a float IfcReal; or {"value", "type"}."""
    if isinstance(v, dict):
        t, x = v.get("type", "IfcText").upper(), v["value"]
    elif isinstance(v, bool):
        t, x = "IFCBOOLEAN", v
    elif isinstance(v, int):
        t, x = "IFCINTEGER", v
    elif isinstance(v, float):
        t, x = "IFCREAL", v
    else:
        t, x = "IFCTEXT", v
    if t in ("IFCTEXT", "IFCLABEL", "IFCIDENTIFIER", "IFCDATETIME", "IFCDATE", "IFCDURATION"):
        return f"{t}({s21(x)})", "$"
    if t == "IFCBOOLEAN":
        return f"IFCBOOLEAN({'.T.' if x else '.F.'})", "$"
    if t == "IFCINTEGER":
        return f"IFCINTEGER({int(x)})", "$"
    if t == "IFCMONETARYMEASURE":
        return f"IFCMONETARYMEASURE({float(x):.2f})", f"#{mon}"
    return f"{t}({real(x)})", "$"


def real(x):
    """A real number of ISO 10303-21, which always has a decimal point: 2. and 1.5E-05, not 2 and 1.5e-05."""
    s = repr(float(x)).upper()
    mant, _, exp = s.partition("E")
    if "." not in mant:
        mant += "."
    return mant + ("E" + exp if exp else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ifc")
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--units", help="pieces.json from cut_pieces.py: nest its work units under their tasks")
    a = ap.parse_args()

    raw = open(a.ifc, "rb").read().decode("latin-1")
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    m = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", raw)
    schema = m.group(1).upper() if m else "?"
    if not schema.startswith("IFC4"):
        sys.exit(f"the file's schema is {schema}; this script writes IFC4 and IFC4X3 only")

    ent, typ, guid = {}, {}, {}
    for i, l in enumerate(lines):
        m = re.match(r"#(\d+)\s*=\s*(IFC\w+)\s*\(", l)
        if not m:
            continue
        if not l.rstrip().endswith(";"):
            sys.exit(f"entity #{m.group(1)} runs over more than one line; write the file one entity to a line first")
        n = int(m.group(1))
        ent[n], typ[n] = i, m.group(2)
        g = re.match(r"#\d+\s*=\s*IFC\w+\(\s*'([0-9A-Za-z_$]{22})'", l)
        if g:
            guid.setdefault(g.group(1), []).append(n)
    if not ent:
        sys.exit("no entities found in the file")

    plan = json.load(open(a.plan, encoding="utf-8"))
    tasks = plan["tasks"]
    tid = {t["id"]: t for t in tasks}
    sch = plan.get("schedule", {})
    seed = plan.get("guid_seed") or sch.get("identification") or plan.get("source") or "plan"
    NS = uuid.uuid5(uuid.NAMESPACE_URL, "ifc-4d-cost/" + seed)
    newg = lambda key: compress(uuid.uuid5(NS, key))
    sfmt = plan.get("station_format", "plus")
    cals = plan.get("calendars", {})

    if newg("task " + tasks[0]["id"]) in guid or newg("work schedule") in guid:
        sys.exit("the file already holds this plan's schedule; to revise it, edit its lines as text")

    # --- elements named in the plan, by GlobalId or by entity number
    errors = []

    def resolve(refs_):
        out = []
        for r in refs_:
            r = str(r)
            if r.startswith("#"):
                n = int(r[1:])
                if n not in ent:
                    errors.append(f"{r}: no such entity")
                else:
                    out.append(n)
                continue
            hits = guid.get(as_guid(r), [])
            if not hits:
                errors.append(f"{r}: no entity has this GlobalId")
            elif len(hits) > 1:
                errors.append(f"{r}: {len(hits)} entities share this GlobalId ({', '.join('#%d' % h for h in hits)}); "
                              "name the one meant by its entity number")
            else:
                out.append(hits[0])
        return sorted(set(out))

    el = {t["id"]: resolve(t.get("elements", [])) for t in tasks}
    for t in tasks:
        for u in t.get("units", []):
            u["_el"] = resolve(u.get("elements", []))
    for p in plan.get("psets", []):
        p["_el"] = resolve(p.get("elements", []))
    for l in plan.get("links", []):
        for k in ("pred", "succ"):
            if l[k] not in tid:
                errors.append(f"link {l['pred']} -> {l['succ']}: {l[k]} is not a task of the plan")
    if errors:
        sys.exit("\n".join(["the plan does not match the file:"] + errors))

    if a.units:
        U = json.load(open(a.units, encoding="utf-8")).get("units", {})
        for k, us in U.items():
            if k not in tid:
                sys.exit(f"pieces.json has units for {k}, which is not a task of the plan")
            if tid[k].get("units"):
                sys.exit(f"task {k} has units in the plan and in {a.units}; keep one")
            tid[k]["units"] = [dict(u, _el=[]) for u in us]

    # --- the model's project, owner history and units
    OH = next(("#%d" % n for n, t in typ.items() if t == "IFCOWNERHISTORY"), "$")
    proj = next((n for n, t in typ.items() if t == "IFCPROJECT"), None)
    ua = [n for n, t in typ.items() if t == "IFCUNITASSIGNMENT"]
    if proj is not None and len(ua) > 1:
        ua = [n for n in ua if re.search(r"#%d\b" % n, lines[ent[proj]])] or ua
    cur = plan.get("currency", "USD")
    mons = {n: re.search(r"IFCMONETARYUNIT\(\s*'([^']*)'", lines[ent[n]]).group(1) for n, t in typ.items() if t == "IFCMONETARYUNIT"}

    nid, out = [max(ent)], []

    def add(body):
        nid[0] += 1
        out.append(f"#{nid[0]}= {body};")
        return nid[0]

    # a currency is needed only for a cost or a monetary property; without one, the model's lines stay as they are
    money = (any(t.get("cost_lines") for t in tasks) or plan.get("unscheduled_costs")
             or any(isinstance(v, dict) and str(v.get("type", "")).upper() == "IFCMONETARYMEASURE"
                    for p in plan.get("psets", []) for v in p["properties"].values()))
    mon, ua_new = None, None
    if not money:
        pass
    elif ua:
        line = lines[ent[ua[0]]]
        inside = [int(x) for x in re.findall(r"#(\d+)", line.split("(", 1)[1])]
        have = [n for n in inside if n in mons]
        if have and mons[have[0]] != cur:
            sys.exit(f"the model's monetary unit is {mons[have[0]]}; the plan's currency is {cur}")
        if have:
            mon = have[0]
        else:
            mon = add(f"IFCMONETARYUNIT({s21(cur)})")
            ua_new = re.sub(r"\)\s*\)\s*;\s*$", f",#{mon}));", line)
    else:
        mon = add(f"IFCMONETARYUNIT({s21(cur)})")
        print("warning: the file has no IfcUnitAssignment; the monetary unit is written but not assigned", file=sys.stderr)

    # --- work schedule, summary task, tasks and links
    es0 = min(t["es"] for t in tasks)
    ef1 = max(t["ef"] for t in tasks)
    ls0 = min(t["ls"] for t in tasks)
    lf1 = max(t["lf"] for t in tasks)
    made = sch.get("creation_date") or dt.date.today().isoformat() + "T00:00:00"
    ws = add(f"IFCWORKSCHEDULE({s21(newg('work schedule'))},{OH},{opt(sch.get('name') or plan.get('source') or 'Work schedule')},"
             f"{opt(sch.get('description'))},$,{opt(sch.get('identification'))},{s21(made)},$,$,$,$,{s21(es0)},{s21(ef1)},.PLANNED.)")

    def tasktime(es, ef, ls, lf, od, tf):
        crit = "$" if tf is None else (".T." if tf <= 0 else ".F.")
        return add(f"IFCTASKTIME($,.PREDICTED.,$,.WORKTIME.,{dur(od)},{opt(es)},{opt(ef)},{opt(es)},{opt(ef)},{opt(ls)},{opt(lf)},"
                   f"$,{dur(tf)},{crit},$,$,$,$,$,$)")

    task = {}
    for t in tasks:
        tt = tasktime(t["es"], t["ef"], t["ls"], t["lf"], t.get("od"), t.get("tf"))
        desc = t.get("description") or (f"Activity {t['id']} of {plan.get('source', 'the schedule')}, original duration "
                                        f"{t.get('od', 0):g} d, total float {t.get('tf')} d")
        mile = ".T." if t.get("od") == 0 else ".F."
        task[t["id"]] = add(f"IFCTASK({s21(newg('task ' + t['id']))},{OH},{s21(t.get('name') or t['id'])},{s21(desc)},$,"
                            f"{s21(t['id'])},{opt(t.get('note'))},{s21(t.get('status') or 'Not Started')},$,{mile},$,#{tt},.CONSTRUCTION.)")
    top = [task[t["id"]] for t in tasks]
    summ = sch.get("summary")
    if summ:
        stt = tasktime(es0, ef1, ls0, lf1, None, None)
        sid = add(f"IFCTASK({s21(newg('summary task'))},{OH},{s21(summ.get('name') or summ['id'])},{opt(summ.get('description'))},$,"
                  f"{s21(summ['id'])},$,'Not Started',$,.F.,$,#{stt},.CONSTRUCTION.)")
        add(f"IFCRELNESTS({s21(newg('nest tasks'))},{OH},{opt(summ.get('name'))},$,#{sid},{refs(top)})")
        top = [sid]
    add(f"IFCRELASSIGNSTOCONTROL({s21(newg('work schedule controls'))},{OH},$,$,{refs(top)},$,#{ws})")
    for l in plan.get("links", []):
        lt = add(f"IFCLAGTIME($,.PREDICTED.,$,IFCDURATION({dur(l.get('lag', 0))}),.WORKTIME.)")
        add(f"IFCRELSEQUENCE({s21(newg('link %s %s %s' % (l['pred'], l['succ'], l.get('type', 'FS'))))},{OH},$,$,"
            f"#{task[l['pred']]},#{task[l['succ']]},#{lt},{SEQ.get(l.get('type', 'FS'), '.NOTDEFINED.')},$)")
    for t in tasks:
        if el[t["id"]]:
            add(f"IFCRELASSIGNSTOPROCESS({s21(newg('elements ' + t['id']))},{OH},$,$,{refs(el[t['id']])},$,#{task[t['id']]},$)")

    # --- work units nested under their task, in work order
    nunits = 0
    for t in tasks:
        us = t.get("units") or []
        if not us:
            continue
        cal = cals.get(t.get("calendar"), DEFAULT_CAL)
        D = max(u["day"] for u in us)
        D = max(D, round(t.get("od") or 0))
        E, L = work_days(t["es"], D, cal), work_days(t["ls"], D, cal)
        t0, t1 = (t["es"][10:] or "T08:00:00"), (t["ef"][10:] or "T17:00:00")
        kids = []
        for j, u in enumerate(us, 1):
            n = len(us)
            de, dl = E[u["day"] - 1].isoformat(), L[u["day"] - 1].isoformat()
            tt = tasktime(de + t0, de + t1, dl + t0, dl + t1, 1, t.get("tf"))
            name = u.get("name") or f"{t['id']} unit {j} of {n}"
            desc = u.get("description")
            if not desc:
                desc = f"Unit {j} of {n} of {t['id']}"
                if u.get("from") is not None:
                    desc += f": {station(u['from'], sfmt)} to {station(u['to'], sfmt)}"
                if u.get("m3"):
                    desc += f", {u['m3']:.1f} m3"
                desc += f", work day {u['day']} of {D}"
            uid = u.get("id") or "%s-U%02d" % (t["id"], j)
            kids.append(add(f"IFCTASK({s21(newg('unit ' + uid))},{OH},{s21(name)},{s21(desc)},$,{s21(uid)},$,"
                            f"{s21(t.get('status') or 'Not Started')},$,.F.,$,#{tt},.CONSTRUCTION.)"))
            if u.get("_el"):
                add(f"IFCRELASSIGNSTOPROCESS({s21(newg('elements ' + uid))},{OH},$,$,{refs(u['_el'])},$,#{kids[-1]},$)")
        add(f"IFCRELNESTS({s21(newg('units ' + t['id']))},{OH},{s21(t['id'] + ' units')},{opt(t.get('unit_order'))},"
            f"#{task[t['id']]},{refs(kids)})")
        nunits += len(kids)

    # --- cost schedule and items
    costed = [t for t in tasks if t.get("cost_lines")]
    loose = plan.get("unscheduled_costs", [])
    total = 0.0
    cs = None
    if costed or loose:
        c = plan.get("cost_schedule", {})
        cs = add(f"IFCCOSTSCHEDULE({s21(newg('cost schedule'))},{OH},{s21(c.get('name') or 'Cost schedule')},{opt(c.get('description'))},$,"
                 f"{opt(c.get('identification'))},.ESTIMATE.,{opt(c.get('status'))},{s21(made)},$)")

        def line_item(key, l):
            cv = add(f"IFCCOSTVALUE({opt(l.get('kind') or 'Direct cost')},$,IFCMONETARYMEASURE({float(l['cost']):.2f}),$,$,$,"
                     f"{opt(l.get('category'))},{opt(l.get('basis'))},$,$)")
            return add(f"IFCCOSTITEM({s21(newg(key))},{OH},{s21(l.get('description') or l.get('code') or 'Cost')},{opt(l.get('note'))},$,"
                       f"{opt(l.get('code'))},.NOTDEFINED.,(#{cv}),$)")

        items = []
        for t in costed:
            tc = sum(float(l["cost"]) for l in t["cost_lines"])
            total += tc
            cv = add(f"IFCCOSTVALUE('Total',$,IFCMONETARYMEASURE({tc:.2f}),$,$,$,$,$,$,$)")
            ci = add(f"IFCCOSTITEM({s21(newg('cost ' + t['id']))},{OH},{s21(t.get('name') or t['id'])},{s21('Cost of activity ' + t['id'])},$,"
                     f"{s21(t['id'])},.NOTDEFINED.,(#{cv}),$)")
            subs = [line_item(f"cost {t['id']} {n}", l) for n, l in enumerate(t["cost_lines"])]
            add(f"IFCRELNESTS({s21(newg('cost lines ' + t['id']))},{OH},$,$,#{ci},{refs(subs)})")
            add(f"IFCRELASSIGNSTOCONTROL({s21(newg('cost task ' + t['id']))},{OH},$,$,(#{task[t['id']]}),$,#{ci})")
            if el[t["id"]]:
                add(f"IFCRELASSIGNSTOCONTROL({s21(newg('cost elements ' + t['id']))},{OH},$,$,{refs(el[t['id']])},$,#{ci})")
            items.append(ci)
        for n, l in enumerate(loose):
            total += float(l["cost"])
            items.append(line_item(f"unscheduled cost {n}", l))
        add(f"IFCRELASSIGNSTOCONTROL({s21(newg('cost schedule controls'))},{OH},$,$,{refs(items)},$,#{cs})")
    if proj is not None:
        add(f"IFCRELDECLARES({s21(newg('declares'))},{OH},$,$,#{proj},{refs([ws] + ([cs] if cs else []))})")

    # --- property sets
    for k, p in enumerate(plan.get("psets", [])):
        if not p["_el"]:
            continue
        pr = []
        for name, v in p["properties"].items():
            val, unit = value(v, mon)
            pr.append(add(f"IFCPROPERTYSINGLEVALUE({s21(name)},$,{val},{unit})"))
        ps = add(f"IFCPROPERTYSET({s21(newg('pset %d %s' % (k, p['name'])))},{OH},{s21(p['name'])},{opt(p.get('description'))},{refs(pr)})")
        add(f"IFCRELDEFINESBYPROPERTIES({s21(newg('pset rel %d %s' % (k, p['name'])))},{OH},$,$,{refs(p['_el'])},#{ps})")

    # --- write and check
    if ua_new:
        lines[ent[ua[0]]] = ua_new
    end = len(lines) - 1 - lines[::-1].index("ENDSEC;")
    lines[end:end] = out
    txt = nl.join(lines)
    defined = set(int(x) for x in re.findall(r"^#(\d+)\s*=", txt, re.M))
    body = re.sub(r"'(?:[^']|'')*'", "''", "\n".join(out))
    missing = sorted(set(int(x) for x in re.findall(r"#(\d+)", body)) - defined)
    if missing:
        sys.exit("internal error: new lines refer to undefined entities " + ", ".join("#%d" % x for x in missing[:10]))
    with open(a.out, "w", encoding="latin-1", newline="") as f:
        f.write(txt)
    kinds = {}
    for l in out:
        k = re.match(r"#\d+= (IFC\w+)", l).group(1)
        kinds[k] = kinds.get(k, 0) + 1
    print(f"added {len(out)} lines, #{max(ent) + 1} to #{nid[0]}" + (f"; changed #{ua[0]} to assign {cur}" if ua_new else ""))
    print(f"{len(tasks)} tasks, {len(plan.get('links', []))} links, {nunits} work units, "
          f"{sum(len(v) for v in el.values())} element assignments, total cost {total:,.2f} {cur}")
    print("  " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))


if __name__ == "__main__":
    main()
