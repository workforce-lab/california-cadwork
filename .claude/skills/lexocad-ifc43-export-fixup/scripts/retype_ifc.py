"""Set IFC 4.3 classes and predefined types that Lexocad cannot write, by editing element lines of an IFC file.

Usage:
  python -I retype_ifc.py IN.ifc RULES.json OUT.ifc
RULES.json: [{"name": "Levee", "to_class": "IFCEARTHWORKSFILL", "predefined": ".EMBANKMENT.",
              "skip_classes": ["IFCWALL"]}, {"name": "Flood wall", "to_class": "IFCWALL", "predefined": ".RETAININGWALL."}]
  name          the element Name to match exactly
  to_class      the new class keyword; it must have the same 9 attributes as the old one (GlobalId, OwnerHistory,
                Name, Description, ObjectType, ObjectPlacement, Representation, Tag, PredefinedType), as IfcWall,
                IfcBuildingElementProxy, IfcEarthworksFill, IfcFooting, IfcSlab, IfcPavement and IfcCourse do
  predefined    the new PredefinedType, an enumeration value with dots, checked against the IFC4X3_ADD2 schema
  skip_classes  elements of these classes keep their class (optional)
  from_classes  only elements of these classes change (optional)
Only the class keyword and the last attribute change; the GlobalId and every reference stay. Check a predefined type:
  python -c "import ifcopenshell; print(ifcopenshell.ifcopenshell_wrapper.schema_by_name('IFC4X3_ADD2').declaration_by_name('IfcWallTypeEnum').enumeration_items())"
"""
import json, re, sys

def main():
    if len(sys.argv) != 4: sys.exit(__doc__)
    src, rf, dst = sys.argv[1:4]; rules = {r["name"]: r for r in json.load(open(rf, encoding="utf-8"))}
    lines = open(src, encoding="utf-8").read().split("\n"); n = {k: 0 for k in rules}
    for i, l in enumerate(lines):
        m = re.match(r"#(\d+)= (IFC\w+)\('([^']*)',(#\d+|\$),'((?:[^']|'')*)',(.*),([^,]*)\);\s*$", l)
        if not m or m.group(5).replace("''", "'") not in rules: continue
        eid, kind, gid, own, name, mid, last = m.groups(); r = rules[name.replace("''", "'")]
        if kind in r.get("skip_classes", []) or ("from_classes" in r and kind not in r["from_classes"]): continue
        if mid.count(",") < 4: continue                    # not an element line with 9 attributes
        lines[i] = "#%s= %s('%s',%s,'%s',%s,%s);" % (eid, r["to_class"], gid, own, name, mid, r["predefined"]); n[r["name"]] += 1
    open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print(json.dumps(n))

if __name__ == "__main__":
    main()
