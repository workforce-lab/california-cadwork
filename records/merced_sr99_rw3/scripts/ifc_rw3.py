import sys, re, collections
sys.argv = sys.argv
exec(open(sys.argv[2]).read().split("types = collections.Counter")[0])  # reuse parser
agg = collections.defaultdict(list); cont = collections.defaultdict(list)
for i,(t,a) in ents.items():
    args = split_args(a)
    if t=="IFCRELAGGREGATES": agg[refs(args[4])[0]] += refs(args[5])
    elif t=="IFCRELCONTAINEDINSPATIALSTRUCTURE": cont[refs(args[5])[0]] += refs(args[4])
def nm(i):
    args = split_args(ents[i][1]); return s(args[2]) if len(args)>2 else ""
def otype(i):
    args = split_args(ents[i][1]); return (s(args[4]) if len(args)>4 else "", args[-1].strip() if ents[i][0] in ("IFCWALL","IFCFOOTING","IFCSLAB","IFCBEAM","IFCCOLUMN") else "")
bld = [i for i,(t,_) in ents.items() if t=="IFCBUILDING" and "RW 3" in nm(i)][0]
for st in agg[bld]:
    kids = cont.get(st, [])
    names = collections.Counter((ents[k][0], re.sub(r"\d+(\.\d+)?","#",nm(k))) for k in kids)
    print(f"[{nm(st)}] {len(kids)} elements")
    for (t,n),c in names.most_common(12): print(f"    {c:4d} {t} '{n}'")
    for k in kids[:3]: print("      e.g.", ents[k][0], repr(nm(k)), otype(k))
