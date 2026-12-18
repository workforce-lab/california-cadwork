"""Give a Lexocad IFC 4.3 export the site, building and storeys its elements belong in, by editing the file's text.

Lexocad's IFC4.3 export (File > Export > IFC, option IFC4.3) puts every element that is not in a building the model
holds into "Site" > "Building 1" > "Storey 1". This renames the site and that building, splits that storey into the
ordered storeys of the config, and moves each element into the storey its Name maps to. GlobalIds, geometry, property
sets and every other line are kept; only the named lines change and the new storeys and relations are appended.

Usage:
  python -I add_storeys.py EXPORT.ifc CONFIG.json OUT.ifc
CONFIG.json:
{
  "site_name": "Name for the site",                       # optional
  "building_name": "Name for Lexocad's 'Building 1'",     # optional
  "export_building": "Building 1", "export_storey": "Storey 1",   # as Lexocad writes them (defaults)
  "storeys": ["First storey", "Second storey", ...],      # in order; the first keeps the exported storey's line and
                                                          # must receive at least one element
  "element_storeys": {"Element Name": "Second storey", ...} or "element_storeys.json",
  "default_storey": null,                                 # storey for a Name not in the map; null = stop with a list
  "rotation_deg": null,                                   # Lexocad zero point Rotation XY, deg CCW from grid east
  "crs_rename": null                                      # {"from": "<text Lexocad wrote>", "to": "<text to write>"} swap inside IfcProjectedCRS
}
rotation_deg: Lexocad 2025 writes IfcMapConversion XAxisAbscissa 1, XAxisOrdinate 0 whatever the rotation; given
rotation_deg this writes cos and sin of it. Read the rotation from the model, not from the file.
"""
import json, math, os, random, re, sys

B64 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"
def guid():
    n = random.getrandbits(128); s = B64[(n >> 126) & 3]
    for i in range(21): s += B64[(n >> (120 - 6 * i)) & 63]
    return s

def main():
    if len(sys.argv) != 4: sys.exit(__doc__)
    src, cfgf, dst = sys.argv[1:4]
    cfg = json.load(open(cfgf, encoding="utf-8"))
    es = cfg["element_storeys"]
    if isinstance(es, str): es = json.load(open(es if os.path.isabs(es) else os.path.join(os.path.dirname(os.path.abspath(cfgf)), es), encoding="utf-8"))
    ORDER = cfg["storeys"]; dflt = cfg.get("default_storey")
    lines = open(src, encoding="utf-8").read().split("\n"); ent = {}
    for i, l in enumerate(lines):
        m = re.match(r"#(\d+)= (IFC\w+)\((.*)\);\s*$", l)
        if m: ent[int(m.group(1))] = (i, m.group(2), m.group(3))
    def one(kind):
        h = [k for k, v in ent.items() if v[1] == kind]; assert len(h) == 1, (kind, h); return h[0]
    def named(kind, name):
        h = [k for k, v in ent.items() if v[1] == kind and re.match(r"'[^']*',(?:#\d+|\$),'%s'" % re.escape(name), v[2])]
        assert len(h) == 1, (kind, name, h); return h[0]
    site = one("IFCSITE") if sum(v[1] == "IFCSITE" for v in ent.values()) == 1 else \
        [k for k, v in ent.items() if v[1] == "IFCSITE" and "'Layer 2d'" not in v[2]][0]
    bldg = named("IFCBUILDING", cfg.get("export_building", "Building 1"))
    storey = named("IFCBUILDINGSTOREY", cfg.get("export_storey", "Storey 1"))
    contain = [k for k, v in ent.items() if v[1] == "IFCRELCONTAINEDINSPATIALSTRUCTURE" and v[2].endswith(",#%d" % storey)]
    assert len(contain) == 1, contain; contain = contain[0]
    agg = [k for k, v in ent.items() if v[1] == "IFCRELAGGREGATES" and re.search(r",#%d,\((?:#\d+,)*#%d(?:,#\d+)*\)$" % (bldg, storey), v[2])]
    assert len(agg) == 1, agg
    owner = re.match(r"'[^']*',(#\d+),", ent[storey][2]).group(1)
    members = [int(x) for x in re.search(r"\(([#\d,]+)\),#%d$" % storey, ent[contain][2]).group(1).replace("#", "").split(",")]
    groups = {s: [] for s in ORDER}; missing = []
    for k in members:
        name = re.match(r"'[^']*',(?:#\d+|\$),'((?:[^']|'')*)'", ent[k][2]).group(1).replace("''", "'")
        s = es.get(name, dflt)
        if s is None: missing.append(name)
        else:
            assert s in groups, "storey %r is not in 'storeys'" % s; groups[s].append(k)
    assert not missing, "names with no storey (add them to element_storeys or set default_storey): %s" % sorted(set(missing))[:20]
    def rename(k, new):
        i, kind, args = ent[k]; new = new.replace("'", "''")
        lines[i] = "#%d= %s(%s);" % (k, kind, re.sub(r"^('[^']*',(?:#\d+|\$),)'(?:[^']|'')*'", lambda m: m.group(1) + "'" + new + "'", args))
    if cfg.get("rotation_deg") is not None:
        mc = one("IFCMAPCONVERSION"); i, kind, args = ent[mc]; a = args.split(",")
        a[5] = repr(round(math.cos(math.radians(cfg["rotation_deg"])), 12)); a[6] = repr(round(math.sin(math.radians(cfg["rotation_deg"])), 12))
        lines[i] = "#%d= %s(%s);" % (mc, kind, ",".join(a))
    if cfg.get("crs_rename"):
        crs = one("IFCPROJECTEDCRS"); i, kind, args = ent[crs]
        lines[i] = "#%d= %s(%s);" % (crs, kind, args.replace(cfg["crs_rename"]["from"], cfg["crs_rename"]["to"]))
    if cfg.get("site_name"): rename(site, cfg["site_name"])
    if cfg.get("building_name"): rename(bldg, cfg["building_name"])
    rename(storey, ORDER[0])
    nxt = max(ent) + 1; ids = {ORDER[0]: storey}; new = []; sargs = ent[storey][2]
    for s in ORDER[1:]:
        a = re.sub(r"^'[^']*'", "'" + guid() + "'", sargs)
        a = re.sub(r"^('[^']*',(?:#\d+|\$),)'(?:[^']|'')*'", lambda m: m.group(1) + "'" + s.replace("'", "''") + "'", a)
        new.append("#%d= IFCBUILDINGSTOREY(%s);" % (nxt, a)); ids[s] = nxt; nxt += 1
    i, kind, args = ent[agg[0]]
    lines[i] = "#%d= %s(%s);" % (agg[0], kind, re.sub(r"(?<=[(,])#%d(?=[,)])" % storey, ",".join("#%d" % ids[s] for s in ORDER), args))
    i, kind, args = ent[contain]
    first = groups[ORDER[0]] or members[:0]
    assert first, "the first storey must hold at least one element (IFC needs a non-empty containment)"
    lines[i] = "#%d= %s(%s);" % (contain, kind, re.sub(r"\([#\d,]+\),#%d$" % storey, "(" + ",".join("#%d" % k for k in first) + "),#%d" % storey, args))
    for s in ORDER[1:]:
        if groups[s]:
            new.append("#%d= IFCRELCONTAINEDINSPATIALSTRUCTURE('%s',%s,$,$,(%s),#%d);" % (nxt, guid(), owner, ",".join("#%d" % k for k in groups[s]), ids[s])); nxt += 1
    end = max(i for i, l in enumerate(lines) if l.strip() == "ENDSEC;"); lines[end:end] = new
    open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print(json.dumps({s: len(groups[s]) for s in ORDER}), "elements", sum(map(len, groups.values())), "new lines", len(new))

if __name__ == "__main__":
    main()
