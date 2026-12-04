#!/usr/bin/env python3
"""Build the 4D page: the model built day by day on early or late dates, beside the early and late cost curves.

  python build_page.py plan.json pieces.json outdir [--inline]

Writes outdir/index.html and outdir/elements.json, or one self-contained index.html with --inline. A browser will not
let a page opened from disk read its data file, so open the two-file page through a web server, for example
"python -m http.server" run in outdir.

The cost of each task is spread evenly over its work days, once on its early dates and once on its late dates; the two
running totals are the curves, and the band between them is how far spending can move within the float.
"""
import argparse
import html
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "page.html")


def script_json(x):
    return json.dumps(x, separators=(",", ":")).replace("</", "<\\/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("pieces")
    ap.add_argument("outdir")
    ap.add_argument("--inline", action="store_true", help="put the model data inside index.html")
    a = ap.parse_args()

    plan = json.load(open(a.plan, encoding="utf-8"))
    pieces = json.load(open(a.pieces, encoding="utf-8"))
    els = pieces["elements"]
    if not els:
        sys.exit("pieces.json holds no elements")

    # shift the model to a local origin, so that the page's 32-bit coordinates keep their precision
    xs = [e["v"][i] for e in els for i in range(0, len(e["v"]), 3)]
    ys = [e["v"][i] for e in els for i in range(1, len(e["v"]), 3)]
    zs = [e["v"][i] for e in els for i in range(2, len(e["v"]), 3)]
    o = [round(min(xs)), round(min(ys)), round(min(zs))]
    for e in els:
        e["v"] = [round(c - o[i % 3], 3) for i, c in enumerate(e["v"])]

    page = plan.get("page", {})
    sch = plan.get("schedule", {})
    tasks = []
    for t in plan["tasks"]:
        lines = [{"code": l.get("code"), "description": l.get("description"), "cost": float(l["cost"]), "basis": l.get("basis")}
                 for l in t.get("cost_lines", [])]
        tasks.append({k: t.get(k) for k in ("id", "name", "es", "ef", "ls", "lf", "tf", "calendar", "note", "original")}
                     | {"cost": sum(l["cost"] for l in lines), "lines": lines})
    loose = plan.get("unscheduled_costs", [])
    title = page.get("title") or sch.get("name") or "4D simulation"
    meta = {"title": title, "subtitle": page.get("subtitle", ""), "currency": plan.get("currency", "USD"),
            "z_scale": page.get("z_scale", 1), "station_format": plan.get("station_format", "plus"),
            "start": page.get("start"), "origin": o, "calendars": plan.get("calendars", {}), "tasks": tasks,
            "unscheduled": [{"description": l.get("description") or l.get("code"), "cost": float(l["cost"])} for l in loose]}

    tpl = open(TEMPLATE, encoding="utf-8").read()
    for k in ("/*__META__*/null", "/*__ELEMENTS__*/null", "__TITLE__"):
        if k not in tpl:
            sys.exit(f"the page template has lost its {k} marker")
    out = (tpl.replace("__TITLE__", html.escape(title))
              .replace("/*__META__*/null", script_json(meta))
              .replace("/*__ELEMENTS__*/null", script_json(els) if a.inline else "null"))
    os.makedirs(a.outdir, exist_ok=True)
    with open(os.path.join(a.outdir, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)
    if not a.inline:
        with open(os.path.join(a.outdir, "elements.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(els, separators=(",", ":")))
    n = sum(1 for e in els if e.get("task"))
    print(f"{len(tasks)} tasks, {len(els)} pieces ({n} with a task), total {sum(t['cost'] for t in tasks):,.2f} "
          f"{meta['currency']} -> {os.path.join(a.outdir, 'index.html')}")


if __name__ == "__main__":
    main()
