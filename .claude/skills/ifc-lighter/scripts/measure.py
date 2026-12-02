# Report where the bytes of an IFC file are: by entity class, by building, by element,
# and the face sets of the heaviest elements. Reads text statements, no IFC library. Changes nothing.
# Usage: python -I measure.py FILE.ifc [N]   (N = number of elements to list, default 20)
import re, sys, collections
path = sys.argv[1]; top = int(sys.argv[2]) if len(sys.argv) > 2 else 20
data = open(path, 'r', encoding='latin-1', newline='').read()
total = len(data.encode('latin-1'))
pat = re.compile(r'^#(\d+)\s*=\s*([A-Z0-9_]+)\s*\((.*)\);\s*$', re.S)
strre = re.compile(r"'(?:[^']|'')*'")
ents = {}; stmt = ''; size = 0
for ln in data.split('\n'):
    s = ln.rstrip('\r')
    if not stmt and not s.startswith('#'): continue
    stmt += s; size += len(ln) + 1
    if stmt.endswith(';'):
        m = pat.match(stmt)
        if m: ents[int(m.group(1))] = (m.group(2), m.group(3), size)
        stmt = ''; size = 0
refs = {i: [int(x) for x in re.findall(r'#(\d+)', strre.sub("''", a))] for i, (c, a, n) in ents.items()}
def split_top(a):
    out = []; d = 0; cur = ''; q = False
    for ch in a:
        if ch == "'": q = not q
        if not q:
            if ch == '(': d += 1
            elif ch == ')': d -= 1
            elif ch == ',' and d == 0: out.append(cur); cur = ''; continue
        cur += ch
    out.append(cur); return out
R = lambda s: [int(x) for x in re.findall(r'#(\d+)', s)]
def name(i):
    s = re.findall(r"'((?:[^']|'')*)'", ents[i][1]); return s[1] if len(s) > 1 else (s[0] if s else '')
mb = lambda b: f'{b / 1e6:7.2f} MB'
print(f'{path}: {total:,} bytes, {len(ents):,} entities\n')
cnt = collections.Counter(); by = collections.Counter()
for c, a, n in ents.values(): cnt[c] += 1; by[c] += n
print('Entity classes by bytes (top 15)')
for c, b in by.most_common(15): print(f'  {c:36s} {cnt[c]:9,d} {mb(b)}')
# spatial parents
parent = {}
for i, (c, a, n) in ents.items():
    if c in ('IFCRELAGGREGATES', 'IFCRELNESTS'):
        p = split_top(a)
        for ch in R(p[5]): parent.setdefault(ch, R(p[4])[0])
    elif c == 'IFCRELCONTAINEDINSPATIALSTRUCTURE':
        p = split_top(a)
        for e in R(p[4]): parent[e] = R(p[5])[0]
def building_storey(e):
    b = s = None; x = e
    for _ in range(20):
        if x not in parent: break
        x = parent[x]; c = ents[x][0]
        if c == 'IFCBUILDINGSTOREY' and s is None: s = name(x)
        if c in ('IFCBUILDING', 'IFCBRIDGE', 'IFCROAD', 'IFCFACILITY') and b is None: b = name(x)
    return b or '(none)', s or '(none)'
# elements with a representation, and the entities their representation reaches
products = []
for i, (c, a, n) in ents.items():
    if c.startswith('IFCREL'): continue
    p = split_top(a)
    if len(p) > 6 and re.fullmatch(r'#\d+', p[6].strip()) and ents.get(int(p[6].strip()[1:]), ('',))[0] == 'IFCPRODUCTDEFINITIONSHAPE':
        products.append(i)
owner = collections.defaultdict(set)
for pr in products:
    stack = [int(split_top(ents[pr][1])[6].strip()[1:])]; seen = set()
    while stack:
        x = stack.pop()
        if x in seen or x not in ents: continue
        seen.add(x); stack += refs[x]
    for x in seen: owner[x].add(pr)
pbytes = collections.Counter()
for x, (c, a, n) in ents.items():
    for pr in owner.get(x, ()): pbytes[pr] += n / len(owner[x])
for pr in products: pbytes[pr] += ents[pr][2]
B = collections.Counter(); BN = collections.Counter()
for pr in products:
    b, s = building_storey(pr); B[b] += pbytes[pr]; BN[b] += 1
print('\nBuildings by geometry bytes')
for b, v in B.most_common(): print(f'  {b[:40]:40s} {BN[b]:5d} elements {mb(v)}')
print(f'\nHeaviest {top} elements: entity, class, name, building | storey, bytes')
for pr, v in pbytes.most_common(top):
    b, s = building_storey(pr)
    print(f'  #{pr} {ents[pr][0][:22]:22s} {name(pr)[:30]:30s} {b[:20]}|{s[:20]:20s} {mb(v)}')
    for x in sorted(owner):
        if pr in owner[x] and ents[x][0] in ('IFCPOLYGONALFACESET', 'IFCTRIANGULATEDFACESET'):
            p = split_top(ents[x][1]); pl = R(p[0])[0]
            npts = ents[pl][1].count('(') - 1 if pl in ents else 0
            nf = len(R(p[2])) if ents[x][0] == 'IFCPOLYGONALFACESET' else p[3].count('(') - 1
            if nf > 1000: print(f'      face set #{x} {ents[x][0]}, point list #{pl}, {npts:,} points, {nf:,} faces')
tri = sum(1 for c, a, n in ents.values() if c == 'IFCINDEXEDPOLYGONALFACE')
if tri: print(f'\n{tri:,} IfcIndexedPolygonalFace lines, {mb(by["IFCINDEXEDPOLYGONALFACE"])}: triangulate.py rewrites the all-triangle face sets losslessly.')
