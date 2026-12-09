"""Text-level IFC (STEP) review: spatial tree, element counts, psets, properties, quantities."""
import sys, re, collections

path = sys.argv[1]
ents = {}
rx = re.compile(r"^#(\d+)\s*=\s*([A-Z0-9_]+)\((.*)\);\s*$")
buf = ""
with open(path, encoding="latin-1") as f:
    in_data = False
    for line in f:
        if line.startswith("DATA;"): in_data = True; continue
        if not in_data: continue
        buf += line.strip()
        if buf.endswith(";"):
            m = rx.match(buf)
            if m: ents[int(m.group(1))] = (m.group(2), m.group(3))
            buf = ""

def split_args(s):
    out, depth, cur, q = [], 0, "", False
    for ch in s:
        if ch == "'" : q = not q
        if not q:
            if ch == "(": depth += 1
            elif ch == ")": depth -= 1
            elif ch == "," and depth == 0: out.append(cur); cur = ""; continue
        cur += ch
    out.append(cur)
    return out

def s(v):  # decode a STEP string
    v = v.strip()
    if v.startswith("'"): return v[1:-1]
    return v
def refs(v): return [int(x) for x in re.findall(r"#(\d+)", v)]

types = collections.Counter(t for t, _ in ents.values())
PRODUCTS = ["IFCWALL","IFCCOLUMN","IFCFOOTING","IFCSLAB","IFCBEAM","IFCPAVEMENT","IFCCOURSE","IFCEARTHWORKSFILL",
            "IFCBUILDINGELEMENTPROXY","IFCREFERENT","IFCMEMBER","IFCPLATE","IFCPILE","IFCBRIDGE","IFCBRIDGEPART","IFCROAD",
            "IFCROADPART","IFCALIGNMENT","IFCFACILITYPART","IFCBUILDING","IFCBUILDINGSTOREY","IFCSITE","IFCEARTHWORKSCUT",
            "IFCRAILING","IFCCOVERING","IFCELEMENTASSEMBLY","IFCFURNISHINGELEMENT","IFCGEOGRAPHICELEMENT","IFCANNOTATION",
            "IFCTASK","IFCWORKSCHEDULE","IFCCONSTRUCTIONRESOURCE","IFCLABORRESOURCE","IFCCONSTRUCTIONEQUIPMENTRESOURCE",
            "IFCCONSTRUCTIONMATERIALRESOURCE","IFCCOSTITEM","IFCCOSTSCHEDULE","IFCGROUP","IFCZONE","IFCDISCRETEACCESSORY",
            "IFCMECHANICALFASTENER","IFCREINFORCINGBAR","IFCTENDON","IFCWALLSTANDARDCASE","IFCBEARING","IFCDEEPFOUNDATION",
            "IFCSIGN","IFCKERB","IFCIMPACTPROTECTIONDEVICE"]
print("File:", path)
print("Entities:", len(ents))
print("\nProduct / process entity counts:")
for t in PRODUCTS:
    if types[t]: print(f"  {t:34s} {types[t]}")
others = [t for t in types if t.startswith("IFCREL")]
print("Relationships:", {t: types[t] for t in sorted(others)})

# names
def name_of(i):
    t, a = ents[i]; args = split_args(a)
    return s(args[2]) if len(args) > 2 else ""

# spatial tree via IfcRelAggregates + IfcRelContainedInSpatialStructure
agg = collections.defaultdict(list); cont = collections.defaultdict(list)
for i, (t, a) in ents.items():
    args = split_args(a)
    if t == "IFCRELAGGREGATES":
        agg[refs(args[4])[0]] += refs(args[5])
    elif t == "IFCRELCONTAINEDINSPATIALSTRUCTURE":
        cont[refs(args[5])[0]] += refs(args[4])
def show(i, d=0):
    t = ents[i][0]
    kids = cont.get(i, [])
    kc = collections.Counter(ents[k][0] for k in kids)
    print("  " * d + f"- {t} '{name_of(i)}'" + (f"  contains {dict(kc)}" if kids else ""))
    for c in agg.get(i, []): show(c, d + 1)
proj = [i for i, (t, _) in ents.items() if t == "IFCPROJECT"][0]
print("\nSpatial tree:")
show(proj)

# property sets: pset name -> property names (+ sample values)
props = {}
for i, (t, a) in ents.items():
    if t in ("IFCPROPERTYSINGLEVALUE", "IFCPROPERTYENUMERATEDVALUE"):
        args = split_args(a); props[i] = (s(args[0]), args[2] if len(args) > 2 else "")
psets = {}
for i, (t, a) in ents.items():
    if t == "IFCPROPERTYSET":
        args = split_args(a); psets[i] = (s(args[2]), refs(args[4]))
qsets = {}
for i, (t, a) in ents.items():
    if t == "IFCELEMENTQUANTITY":
        args = split_args(a); qsets[i] = (s(args[2]), refs(args[5]))
pdef = collections.defaultdict(list)
for i, (t, a) in ents.items():
    if t == "IFCRELDEFINESBYPROPERTIES":
        args = split_args(a)
        for o in refs(args[4]): pdef[o] += refs(args[5])
pset_summary = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for o, defs in pdef.items():
    for d in defs:
        if d in psets:
            pn, pr = psets[d]
            for p in pr:
                if p in props:
                    pset_summary[pn][props[p][0]][props[p][1][:60]] += 1
print("\nProperty sets (name -> properties: distinct values):")
for pn in sorted(pset_summary):
    print(f"  [{pn}]")
    for prop, vals in sorted(pset_summary[pn].items()):
        top = ", ".join(f"{v}x{n}" for v, n in vals.most_common(4))
        print(f"      {prop:32s} ({len(vals)} distinct) {top}")
print("\nQuantity sets:", collections.Counter(q[0] for q in qsets.values()))
qvals = collections.defaultdict(float)
for q in qsets.values():
    for r in q[1]:
        t, a = ents[r]; args = split_args(a)
        try: qvals[(q[0], s(args[0]), t)] += float(args[3])
        except Exception: pass
for k, v in sorted(qvals.items()): print(f"   {k}: {v:,.3f}")

# per element listing for physical elements
print("\nElements by type and name:")
by = collections.defaultdict(collections.Counter)
for i, (t, a) in ents.items():
    if t in PRODUCTS and t not in ("IFCBUILDING","IFCBUILDINGSTOREY","IFCSITE"):
        by[t][name_of(i)] += 1
for t, c in by.items():
    print(f"  {t} ({sum(c.values())}):")
    for n, k in c.most_common(25): print(f"      {k:4d} x {n}")
    if len(c) > 25: print(f"      ... {len(c)-25} more names")
