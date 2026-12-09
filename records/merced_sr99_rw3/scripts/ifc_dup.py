import sys, re, collections
exec(open(sys.argv[2]).read().split("types = collections.Counter")[0])
cont = collections.defaultdict(list); where = collections.defaultdict(list)
for i,(t,a) in ents.items():
    args = split_args(a)
    if t=="IFCRELCONTAINEDINSPATIALSTRUCTURE":
        st = refs(args[5])[0]
        for e in refs(args[4]): where[e].append(st)
def nm(i):
    args = split_args(ents[i][1]); return s(args[2]) if len(args)>2 else ""
multi = {e: w for e, w in where.items() if len(w) > 1}
print("elements contained in >1 storey:", len(multi))
for e, w in list(multi.items())[:10]: print("  #%d %s %r in %s" % (e, ents[e][0], nm(e), [nm(x) for x in w]))
guids = collections.Counter(s(split_args(a)[0]) for i,(t,a) in ents.items() if t in ("IFCWALL","IFCFOOTING","IFCSLAB","IFCBEAM","IFCCOLUMN","IFCPAVEMENT","IFCCOURSE","IFCEARTHWORKSFILL"))
print("duplicate GUIDs:", [g for g,c in guids.items() if c>1][:10])
# RW3 footing / stem candidates
for i,(t,a) in ents.items():
    if t in ("IFCWALL","IFCFOOTING") and nm(i) in ("Retaining wall stem","Retaining wall footing"):
        print("  #%d %s %r guid=%s in %s" % (i, t, nm(i), s(split_args(a)[0]), [nm(x) for x in where.get(i, [])]))
