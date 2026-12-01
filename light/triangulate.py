# Rewrite each IfcPolygonalFaceSet whose faces are all triangles as an IfcTriangulatedFaceSet
# with the same entity number, coordinates and Closed flag, and delete its IfcIndexedPolygonalFace lines.
# Text statements only, no IFC library. Untouched statements are written byte for byte.
# Usage: python -I light/triangulate.py IN.ifc OUT.ifc
import re, sys
src, dst = sys.argv[1], sys.argv[2]
lines = open(src, 'r', encoding='latin-1', newline='').read().split('\n')
stmts = []; cur = []
for ln in lines:
    cur.append(ln)
    s = ''.join(l.rstrip('\r') for l in cur)
    if not s.startswith('#') or s.endswith(';'):
        stmts.append(cur); cur = []
if cur: stmts.append(cur)
idre = re.compile(r'^#(\d+)\s*=\s*([A-Z0-9_]+)\(')
body = lambda st: ''.join(l.rstrip('\r') for l in st)
info = {}
for i, st in enumerate(stmts):
    m = idre.match(st[0])
    if m: info[int(m.group(1))] = (i, m.group(2))
def args(eid):
    return body(stmts[info[eid][0]]).split('(', 1)[1].rsplit(');', 1)[0]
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
# every reference to a face must come from its own face set
refcount = {}
for eid, (i, c) in info.items():
    if c != 'IFCINDEXEDPOLYGONALFACE':
        for r in re.findall(r'#(\d+)', re.sub(r"'(?:[^']|'')*'", "''", args(eid))):
            refcount[int(r)] = refcount.get(int(r), 0) + 1
replace = {}; drop = set(); nsets = 0
for eid, (i, c) in info.items():
    if c != 'IFCPOLYGONALFACESET': continue
    coords, closed, faces, pn = split_top(args(eid))
    fids = [int(x) for x in re.findall(r'#(\d+)', faces)]
    tris = [args(f) for f in fids]
    if not all(info[f][1] == 'IFCINDEXEDPOLYGONALFACE' and refcount.get(f, 0) == 1 for f in fids): continue
    if not all(re.fullmatch(r'\(\d+,\d+,\d+\)', t) for t in tris): continue
    eol = '\r' if stmts[i][-1].endswith('\r') else ''
    replace[i] = '#%d= IFCTRIANGULATEDFACESET(%s,$,%s,(%s),%s);%s' % (eid, coords, closed, ','.join(tris), pn, eol)
    drop.update(info[f][0] for f in fids); nsets += 1
out = []
for i, st in enumerate(stmts):
    if i in drop: continue
    if i in replace: out.append(replace[i]); continue
    out.extend(st)
open(dst, 'w', encoding='latin-1', newline='').write('\n'.join(out))
print('face sets rewritten', nsets, 'face lines deleted', len(drop))
