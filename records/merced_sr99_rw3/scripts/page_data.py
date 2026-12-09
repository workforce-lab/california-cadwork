import json, sys
d = json.load(open(sys.argv[1])); out = sys.argv[2]
V = [p for e in d["elements"] for p in e["v"]]
c = [round((min(p[i] for p in V) + max(p[i] for p in V)) / 2, 1) for i in range(3)]
c[2] = round(min(p[2] for p in V), 1)
with open(out + "/rw3_elements.json", "w") as f:
    f.write("[\n")
    rows = []
    for e in d["elements"]:
        v = [round(x - c[i], 2) for p in e["v"] for i, x in enumerate(p)]
        fl = [i for t in e["f"] for i in t]
        rows.append(json.dumps(dict(gid=e["gid"], name=e["name"], storey=e["storey"], grp=e["grp"], vol=e["vol"], v=v, f=fl), separators=(",", ":")))
    f.write(",\n".join(rows) + "\n]\n")
meta = dict(tasks=[{k: t[k] for k in ("id", "name", "od", "es", "ef", "ls", "lf", "tf", "budget")} | dict(lines=[{k: l[k] for k in ("bid", "code", "desc", "qty", "unit", "total", "share", "cost", "basis")} for l in t["lines"]]) for t in d["tasks"]],
            groups=d["groups"], unscheduled=d["unscheduled"], shares={k: round(v, 4) for k, v in d["shares"].items()}, origin=c)
json.dump(meta, open(out + "/meta.json", "w"), separators=(",", ":"))
print("origin", c, "meta bytes", len(json.dumps(meta, separators=(",", ":"))))
