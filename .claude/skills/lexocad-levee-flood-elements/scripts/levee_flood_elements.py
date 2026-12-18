"""Place levee segments and flood-water surfaces in a Lexocad model, each in a named building and storey.

Run inside Lexocad (the open model through the Lexocad MCP tool run_cad_script, or a hidden one through
run_cad_script_headless), with CONFIG set to the path of a config JSON before this file is executed:

    CONFIG = r"C:\\path\\to\\flood_elements.json"
    exec(open(r"C:\\path\\to\\levee_flood_elements.py", encoding="utf-8").read())

Config (all coordinates in the model's frame, metres; the same frame as the segment and extent files):
{
  "site": "name of an existing site, or omit to use the document's active site",
  "levees": [                                   # optional, one entry per levee line
    {"segments": "levee_bayfront.json",         # levee-crests-from-dem output (p0, p1, top, land)
     "building": "<levee name>", "storey": "<reach of the levee>",
     "name": "Levee", "ifc": "IfcWall", "thickness": 0.3, "below_land": 0.3, "color": [165, 160, 150]}
  ],
  "flood": {                                    # optional
    "extent": "flood_extent.json",              # levee-overtopping-flood flood_extent.py output
    "cases": {"<case name in the extent file>": {
        "building": "<the case, e.g. 100-year tide, 10.4 ft NAVD88>", "storey": "<open water and land behind the levee>",
        "open_side_name": "Flood water, open-water side of the levee",
        "behind_name": "Flood water behind the levees, from the overtopped segments",
        "color": [40, 140, 220], "transparency": 30}}
  },
  "z_offset": 0.0,                              # model z = datum elevation (m) + z_offset; for a model whose zero is
                                                # not datum 0, z_offset = -(datum elevation of the model zero)
  "replace": false                              # true: first remove elements of the same name in the same building and storey
}
The model must be in metres, in the same plan frame as the files.
Each levee segment becomes one vertical panel from (land ground - below_land, but at least 0.5 m under the crest)
up to the crest, centred on p0-p1. Each case becomes up to two IfcGeographicElement meshes, flat at the case's
open-water level and behind level, one quad per wet cell. Relative file paths are read from the config's folder.
Buildings and storeys are found by name under the site, or made. Prints what it added.
"""
import json, math, os
import OpenLxApp as lx, Base, Geom

def _run(cfg_path):
    cfg = json.load(open(cfg_path, encoding="utf-8")); here = os.path.dirname(os.path.abspath(cfg_path))
    path = lambda p: p if os.path.isabs(p) else os.path.join(here, p)
    doc = lx.Application.getInstance().getActiveDocument()
    def nm(o):
        s = o.getUserName()
        for f in ("c_str", "toStdString"):
            if hasattr(s, f):
                v = getattr(s, f)()
                if isinstance(v, str): return v
        return str(s)
    active = doc.getActiveSite()
    sites = list(doc.getSites()) or ([active] if active is not None else [])
    if cfg.get("site"):
        hit = [s for s in sites if nm(s) == cfg["site"]]
        assert hit, "no site named %r; sites: %s" % (cfg["site"], [nm(s) for s in sites])
        site = hit[0]
    elif active is not None: site = active
    elif sites: site = sites[0]
    else: site = lx.Site.createIn(doc)
    def storey_of(bname, sname):
        # getBuildings / getBuildingStoreys can return nothing in Lexocad 2025; the aggregation lists are reliable
        b = next((lx.castToBuilding(x) for x in site.getAggregationObjects() if x.getEntityTypeAsString() == "IFCBUILDING" and nm(x) == bname), None)
        if b is None:
            b = lx.Building.createIn(doc); b.setUserName(Base.String(bname)); site.addBuilding(b)
        s = next((lx.castToBuildingStorey(x) for x in b.getAggregationObjects() if x.getEntityTypeAsString() == "IFCBUILDINGSTOREY" and nm(x) == sname), None)
        if s is None:
            s = lx.BuildingStorey.createIn(doc); s.setUserName(Base.String(sname)); b.addBuildingStorey(s)
        return s
    def where(e):
        st = e.getSpatialStructure()
        if st is None: return None, None
        try: b = nm(st.getDecomposedObject())
        except Exception: b = None
        return b, nm(st)
    if cfg.get("replace"):
        targets = set()
        for L in cfg.get("levees", []): targets.add((L.get("name", "Levee"), L["building"], L["storey"]))
        for c in cfg.get("flood", {}).get("cases", {}).values():
            targets |= {(c.get("open_side_name"), c["building"], c["storey"]), (c.get("behind_name"), c["building"], c["storey"])}
        for e in list(doc.getElements()):
            if (nm(e),) + where(e) in targets: doc.removeObject(e)
    def mesh(name, ifc, storey, pts, tris, color, transp=0):
        pm = lx.PolygonMesh.createIn(doc); v = Geom.vector_Pnt()
        for p in pts: v.append(Geom.Pnt(*p))
        ix = Base.vector_int()
        for t in tris:
            for k in t: ix.append(k)
            ix.append(-1)
        pm.setPoints(v); pm.setPolygons(ix)
        for k, val in (("forceHideOutlines", True), ("creaseAngle", 1.0)):
            try: pm.setPropertyValue(k, val)
            except Exception: pass
        e = doc.createElementByIfcType(ifc); e.setGeometry(pm); e.setUserName(Base.String(name))
        e.setDiffuseColor(Base.Color(*color))
        if transp: e.setTransparency(transp)
        e.setSpatialStructure(storey); e.setVisible(True); return e
    added = {}; dz = cfg.get("z_offset", 0.0)
    for L in cfg.get("levees", []):
        st = storey_of(L["building"], L["storey"]); T = L.get("thickness", 0.3); n = 0
        for s in json.load(open(path(L["segments"]), encoding="utf-8"))["segments"]:
            p0, p1 = s["p0"], s["p1"]; Ln = math.dist(p0, p1)
            if Ln < 0.01: continue
            ux, uy = (p1[0] - p0[0]) / Ln, (p1[1] - p0[1]) / Ln; nx, ny = uy * T / 2, -ux * T / 2
            land = s.get("land") if s.get("land") is not None else s["top"]
            zb = min(land - L.get("below_land", 0.3), s["top"] - 0.5) + dz
            q = [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)]
            P = [(x, y, zb) for x, y in q] + [(x, y, s["top"] + dz) for x, y in q]
            Tr = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)] + [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]
            mesh(L.get("name", "Levee"), L.get("ifc", "IfcWall"), st, P, Tr, tuple(L.get("color", (165, 160, 150)))); n += 1
        added["%s / %s" % (L["building"], L["storey"])] = n
    fl = cfg.get("flood")
    if fl:
        X = json.load(open(path(fl["extent"]), encoding="utf-8"))["cases"]
        for cname, c in fl["cases"].items():
            r = X[cname]; st = storey_of(c["building"], c["storey"]); col = tuple(c.get("color", (40, 140, 220)))
            for cells, z, name in ((r["open_side_cells"], r["open_water_level"], c.get("open_side_name")),
                                   (r["behind_cells"], r["behind_level"], c.get("behind_name"))):
                if not cells or z is None or not name: continue
                z = z + dz
                P, idx, Tr = [], {}, []
                def vid(x, y):
                    k = (round(x, 3), round(y, 3))
                    if k not in idx: idx[k] = len(P); P.append((x, y, z))
                    return idx[k]
                for x0, y0, x1, y1 in cells:
                    a, b, cc, d = vid(x0, y0), vid(x1, y0), vid(x1, y1), vid(x0, y1); Tr += [(a, b, cc), (a, cc, d)]
                mesh(name, "IfcGeographicElement", st, P, Tr, col, c.get("transparency", 30))
                added[name] = len(cells)
    doc.recompute()
    print(json.dumps(added, indent=1))
    return added

_run(CONFIG)
