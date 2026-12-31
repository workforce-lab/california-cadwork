"""Check an IFC file written one entity per line: ids, references, spatial structure, map conversion, classes.

Usage:
  python -I check_ifc.py FILE.ifc [--names "Name1,Name2"]
Prints: entity count, duplicate ids, references to ids that do not exist, sites and buildings by name (and any
"Layer 2d"), storeys with their element counts, the IfcMapConversion line, and, for each Name given, the classes
of the elements that carry it.
"""
import collections, re, sys

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    names = a[a.index("--names") + 1].split(",") if "--names" in a else []
    ent = {}; dup = 0
    for l in open(a[0], encoding="utf-8"):
        m = re.match(r"#(\d+)= (IFC\w+)\((.*)\);\s*$", l)
        if m:
            k = int(m.group(1)); dup += k in ent; ent[k] = (m.group(2), m.group(3))
    dangling = sorted({int(r) for _, args in ent.values() for r in re.findall(r"#(\d+)", args)} - set(ent))
    nm = lambda args: (re.match(r"'[^']*',(?:#\d+|\$),'((?:[^']|'')*)'", args) or [None, None])[1]
    print("entities", len(ent), "duplicate ids", dup, "dangling references", len(dangling), dangling[:5])
    for kind in ("IFCSITE", "IFCBUILDING"):
        print(kind, [nm(v[1]) for v in ent.values() if v[0] == kind])
    cnt = collections.Counter()
    for kind, args in ent.values():
        if kind == "IFCRELCONTAINEDINSPATIALSTRUCTURE":
            m = re.search(r"\(([#\d,]*)\),#(\d+)$", args); cnt[int(m.group(2))] += len(m.group(1).split(","))
    for k, n in cnt.items(): print("  %s %r: %d elements" % (ent[k][0], nm(ent[k][1]), n))
    print("contained total", sum(cnt.values()))
    print("map conversion", [v[1] for v in ent.values() if v[0].startswith("IFCMAPCONVERSION")])
    for n in names:
        print(n, dict(collections.Counter(k for k, args in ent.values() if nm(args) == n.replace("'", "''"))))

if __name__ == "__main__":
    main()
