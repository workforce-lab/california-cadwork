#!/usr/bin/env python3
"""Read activities from a Primavera P6 XML export into a plan file for write_schedule.py, cut_pieces.py and build_page.py.

  python p6_tasks.py schedule.xml --list
  python p6_tasks.py schedule.xml --ids A1010,A1020,A1030 --out plan.json
  python p6_tasks.py schedule.xml --match "WALL 3" --out plan.json

The dates are P6's own: the remaining early and late dates, or the actual dates of work that has started or finished.
P6 has already run the calendar-correct CPM, so this script does not run it again. Total float is counted in work
days of each activity's calendar, from early finish to late finish, which is P6's default (finish float). For P6's
exact float figures, use the TFES report (skill goodson-tfes).
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

XNIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LINK = {"Finish to Start": "FS", "Start to Start": "SS", "Finish to Finish": "FF", "Start to Finish": "SF"}
DEFAULT_CAL = {"name": "Default five-day week", "hours_per_day": 8.0, "work_week": [0, 1, 2, 3, 4], "nonwork": [], "work": []}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child(e, name):
    for c in e:
        if local(c.tag) == name:
            return c
    return None


def children(e, name):
    return [c for c in e if local(c.tag) == name] if e is not None else []


def text(e, name):
    c = child(e, name)
    return c.text.strip() if c is not None and c.text and c.text.strip() else None


def works(entry):
    """A StandardWorkHours or HolidayOrException entry holds work when one of its WorkTime pairs is not nil."""
    return any(w.get(XNIL) != "true" and child(w, "Start") is not None for w in children(entry, "WorkTime"))


def read_calendars(root):
    cals = {}
    for c in root.iter():
        if local(c.tag) != "Calendar" or text(c, "ObjectId") is None:
            continue
        sww = child(c, "StandardWorkWeek")
        week = [DAYS.index(text(h, "DayOfWeek")) for h in children(sww, "StandardWorkHours")
                if text(h, "DayOfWeek") in DAYS and works(h)]
        if sww is None or not week:
            if sww is not None:
                print(f"warning: calendar {text(c, 'Name')!r} has no work day in its standard week; Monday to Friday is used",
                      file=sys.stderr)
            week = [0, 1, 2, 3, 4]
        off, on = [], []
        for x in children(child(c, "HolidayOrExceptions"), "HolidayOrException"):
            d = (text(x, "Date") or "")[:10]
            if d:
                (on if works(x) else off).append(d)
        cals[text(c, "ObjectId")] = {"name": text(c, "Name") or text(c, "ObjectId"),
                                     "hours_per_day": float(text(c, "HoursPerDay") or 8),
                                     "work_week": sorted(set(week)), "nonwork": sorted(off), "work": sorted(on)}
    return cals


def is_work(d, cal):
    s = d.isoformat()
    if s in cal["_off"]:
        return False
    return d.weekday() in cal["work_week"] or s in cal["_on"]


def float_days(ef, lf, cal):
    """Work days from the early finish to the late finish, negative when the late finish is earlier."""
    a, b = dt.date.fromisoformat(ef[:10]), dt.date.fromisoformat(lf[:10])
    lo, hi, sign = (a, b, 1) if b >= a else (b, a, -1)
    n, d = 0, lo
    while d < hi:
        d += dt.timedelta(days=1)
        n += is_work(d, cal)
    return sign * n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xml", help="P6 XML export")
    ap.add_argument("--ids", help="activity IDs to take, separated by commas")
    ap.add_argument("--match", help="regular expression matched against the activity ID and name")
    ap.add_argument("--list", action="store_true", help="list every activity and stop")
    ap.add_argument("--out", help="plan file to write (JSON)")
    a = ap.parse_args()

    root = ET.parse(a.xml).getroot()
    cals = read_calendars(root)
    for c in list(cals.values()) + [DEFAULT_CAL]:
        c["_off"], c["_on"] = set(c["nonwork"]), set(c["work"])
    projects = [p for p in root if local(p.tag) == "Project"]
    if not projects:
        sys.exit("no Project element in the file; is it a P6 XML export?")

    acts, by_oid, rels = [], {}, []
    for p in projects:
        for e in children(p, "Activity"):
            if text(e, "Id") is None:
                continue
            cal = cals.get(text(e, "CalendarObjectId"), DEFAULT_CAL)
            es = text(e, "RemainingEarlyStartDate") or text(e, "ActualStartDate") or text(e, "StartDate")
            ef = text(e, "RemainingEarlyFinishDate") or text(e, "ActualFinishDate") or text(e, "FinishDate")
            ls = text(e, "RemainingLateStartDate") or es
            lf = text(e, "RemainingLateFinishDate") or ef
            rec = {"id": text(e, "Id"), "name": text(e, "Name") or "",
                   "od": round(float(text(e, "PlannedDuration") or 0) / cal["hours_per_day"], 3),
                   "es": es, "ef": ef, "ls": ls, "lf": lf,
                   "tf": float_days(ef, lf, cal) if ef and lf else None,
                   "status": text(e, "Status") or "Not Started", "type": text(e, "Type"),
                   "calendar": cal["name"], "elements": [], "cost_lines": []}
            acts.append(rec)
            by_oid[text(e, "ObjectId")] = (rec, cal)
        rels += children(p, "Relationship")
    rels += children(root, "Relationship")

    if a.list or not (a.ids or a.match):
        for r in sorted(acts, key=lambda r: (r["es"] or "", r["id"])):
            print(f"{r['id']:12s} {r['name'][:44]:44s} OD {r['od']:6g} d  ES {(r['es'] or '')[:10]}  EF {(r['ef'] or '')[:10]}"
                  f"  TF {r['tf']}  {r['calendar']}")
        if not a.list:
            print("\nname the activities to take with --ids or --match", file=sys.stderr)
        return

    if a.ids:
        want = [x.strip() for x in a.ids.split(",") if x.strip()]
        have = {r["id"] for r in acts}
        missing = [x for x in want if x not in have]
        if missing:
            sys.exit("not in the file: " + ", ".join(missing))
        sel = [r for r in acts if r["id"] in want]
    else:
        pat = re.compile(a.match, re.I)
        sel = [r for r in acts if pat.search(r["id"]) or pat.search(r["name"])]
        if not sel:
            sys.exit(f"no activity matches {a.match!r}")
    sel.sort(key=lambda r: (r["es"] or "", r["id"]))
    ids = {r["id"] for r in sel}

    links, outside = [], []
    for r in rels:
        p, s = by_oid.get(text(r, "PredecessorActivityObjectId")), by_oid.get(text(r, "SuccessorActivityObjectId"))
        if not p or not s:
            continue
        lag = round(float(text(r, "Lag") or 0) / s[1]["hours_per_day"], 3)
        rec = {"pred": p[0]["id"], "succ": s[0]["id"], "type": LINK.get(text(r, "Type"), text(r, "Type")), "lag": lag}
        if p[0]["id"] in ids and s[0]["id"] in ids:
            links.append(rec)
        elif p[0]["id"] in ids or s[0]["id"] in ids:
            outside.append(rec)

    used = {r["calendar"] for r in sel}
    calendars = {c["name"]: {k: c[k] for k in ("hours_per_day", "work_week", "nonwork", "work")}
                 for c in list(cals.values()) + [DEFAULT_CAL] if c["name"] in used}
    proj = projects[0]
    plan = {"source": os.path.basename(a.xml), "project": text(proj, "Id"), "data_date": text(proj, "DataDate"),
            "calendars": calendars, "tasks": sel, "links": links, "outside_links": outside}
    txt = json.dumps(plan, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(txt)
        print(f"{len(sel)} activities, {len(links)} links among them, {len(outside)} links to other activities -> {a.out}")
    else:
        print(txt)
    for r in sel:
        print(f"  {r['id']:12s} {r['name'][:44]:44s} OD {r['od']:g} d  {(r['es'] or '')[:10]} to {(r['ef'] or '')[:10]}"
              f"  late {(r['ls'] or '')[:10]} to {(r['lf'] or '')[:10]}  TF {r['tf']}", file=sys.stderr)


if __name__ == "__main__":
    main()
