import re, json
h = open("rw3_4d/page/rw3_4d.html", encoding="utf-8").read()
m = re.search(r"const META = (.*?);\nconst \$ = ", h, re.S)
M = json.loads(m.group(1))
print(list(M.keys()))
print([(t["id"], t.get("reseq"), (t.get("p6") or {}).get("es")) for t in M["tasks"]])
s = open("rw3_4d/page/rw3_4d.src.html", encoding="utf-8").read()
print("src matches deployed page:", h.replace(m.group(1), "__META__", 1) == s)
