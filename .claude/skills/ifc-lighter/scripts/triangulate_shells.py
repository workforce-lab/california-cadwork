# Rewrite each IfcShellBasedSurfaceModel whose faces are all triangles as one IfcTriangulatedFaceSet
# with the same entity number, the same vertices and the same triangles. The coordinates are copied
# as text, digit for digit, into an IfcCartesianPointList3D that takes the entity number of the
# model's first shell. The model's shells, IfcFace, IfcFaceOuterBound and IfcPolyLoop lines are
# deleted, and so is each IfcCartesianPoint line that no other entity uses. A shape representation
# of type 'SurfaceModel' whose items are then all tessellated gets the type 'Tessellation'.
# A model is left as it is when a line of its shells is used by another entity, such as a style on
# one face, or when a face is not one triangle. Text statements only, no IFC library.
# Untouched statements are written byte for byte.
# Usage: python -I triangulate_shells.py IN.ifc OUT.ifc
import re, sys, collections
src, dst = sys.argv[1], sys.argv[2]
lines = open(src, 'r', encoding='latin-1', newline='').read().split('\n')
stmts = []; cur = []
for ln in lines:
    cur.append(ln)
    s = ''.join(l.rstrip('\r') for l in cur)
    if not s.startswith('#') or s.endswith(';'):
        stmts.append(cur); cur = []
if cur: stmts.append(cur)
idre = re.compile(r'^#(\d+)\s*=\s*([A-Z0-9_]+)\s*\(')
body = lambda st: ''.join(l.rstrip('\r') for l in st)
eol = lambda i: '\r' if stmts[i][-1].endswith('\r') else ''
info = {}; schema = ''
for i, st in enumerate(stmts):
    m = idre.match(st[0])
    if m: info[int(m.group(1))] = (i, m.group(2))
    elif st[0].startswith('FILE_SCHEMA'): schema = body(st).upper()
if 'IFC4X3' in schema: taglist = ',$'       # IFC 4.3: IfcCartesianPointList3D has CoordList and TagList
elif 'IFC4' in schema: taglist = ''         # IFC4: CoordList only
else: sys.exit('IfcTriangulatedFaceSet needs IFC4 or later; this file is ' + (schema or 'of no schema'))
cls = lambda e: info[e][1] if e in info else None
def args(e):
    return body(stmts[info[e][0]]).split('(', 1)[1].rsplit(');', 1)[0]
strre = re.compile(r"'(?:[^']|'')*'")
refs = lambda a: [int(r) for r in re.findall(r'#(\d+)', strre.sub("''", a))]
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
models = sorted(e for e in info if cls(e) == 'IFCSHELLBASEDSURFACEMODEL')
mset = set(models)
# how many references each entity has, and who uses each model
refcount = collections.Counter(); users = collections.defaultdict(set)
for eid in info:
    for r in refs(args(eid)):
        refcount[r] += 1
        if r in mset: users[r].add(eid)
MODEL_USERS = {'IFCSHAPEREPRESENTATION', 'IFCSTYLEDITEM', 'IFCPRESENTATIONLAYERASSIGNMENT', 'IFCPRESENTATIONLAYERWITHSTYLE'}
TESSELLATED = {'IFCTRIANGULATEDFACESET', 'IFCPOLYGONALFACESET', 'IFCTRIANGULATEDIRREGULARNETWORK'}
def read_model(s):
    """The model's point texts, triangles, Closed flag and shell lines, or the reason to leave it."""
    bad = [u for u in users[s] if cls(u) not in MODEL_USERS]
    if bad: return 'the model is used by ' + cls(bad[0])
    shells = refs(args(s)); index = {}; pts = []; tris = []; dead = []
    if not shells: return 'the model has no shell'
    for sh in shells:
        if cls(sh) not in ('IFCOPENSHELL', 'IFCCLOSEDSHELL'): return 'a shell is ' + str(cls(sh))
        if refcount[sh] != 1: return 'a shell is used by another entity'
        for f in refs(args(sh)):
            if cls(f) != 'IFCFACE': return 'a face is ' + str(cls(f))
            if refcount[f] != 1: return 'a face is used by another entity'
            bounds = refs(args(f))
            if len(bounds) != 1: return 'a face has %d bounds' % len(bounds)
            b = bounds[0]
            if cls(b) not in ('IFCFACEOUTERBOUND', 'IFCFACEBOUND'): return 'a bound is ' + str(cls(b))
            if refcount[b] != 1: return 'a bound is used by another entity'
            ba = [x.strip() for x in split_top(args(b))]
            if len(ba) != 2 or not re.fullmatch(r'#\d+', ba[0]): return 'a bound has no loop'
            lp, orient = int(ba[0][1:]), ba[1]
            if cls(lp) != 'IFCPOLYLOOP': return 'a bound is a ' + str(cls(lp))
            if refcount[lp] != 1: return 'a loop is used by another entity'
            if orient not in ('.T.', '.F.'): return 'a bound has orientation ' + orient
            corners = refs(args(lp))
            if len(corners) != 3: return 'a face has %d corners' % len(corners)
            tri = []
            for p in corners:
                if cls(p) != 'IFCCARTESIANPOINT': return 'a corner is ' + str(cls(p))
                if p not in index:
                    xyz = args(p).strip()
                    if len(split_top(xyz[1:-1])) != 3: return 'a corner is not a 3D point'
                    index[p] = len(pts) + 1; pts.append(xyz)
                tri.append(index[p])
            if orient == '.F.': tri.reverse()   # the face runs against its loop
            tris.append('(%d,%d,%d)' % tuple(tri))
            dead += [f, b, lp]
        dead.append(sh)
    if not tris: return 'the model has no face'
    closed = '.T.' if all(cls(sh) == 'IFCCLOSEDSHELL' for sh in shells) else '.F.'
    return pts, tris, closed, dead, shells[0]
replace = {}; drop = set(); deleted = collections.Counter(); kept = collections.Counter()
rewritten = set(); fromloops = collections.Counter(); ntri = npts = 0
for s in models:
    r = read_model(s)
    if isinstance(r, str):
        kept[r] += 1
        if sum(kept.values()) <= 10: print('left #%d as it is: %s' % (s, r))
        continue
    pts, tris, closed, dead, first = r
    i, j = info[s][0], info[first][0]
    replace[i] = '#%d= IFCTRIANGULATEDFACESET(#%d,$,%s,(%s),$);%s' % (s, first, closed, ','.join(tris), eol(i))
    replace[j] = '#%d= IFCCARTESIANPOINTLIST3D((%s)%s);%s' % (first, ','.join(pts), taglist, eol(j))
    for e in dead:
        deleted[cls(e)] += 1                  # the first shell's line now holds the point list
        if e != first: drop.add(info[e][0])
        if cls(e) == 'IFCPOLYLOOP':
            for p in refs(args(e)): fromloops[p] += 1
    rewritten.add(s); ntri += len(tris); npts += len(pts)
for p, n in fromloops.items():
    if n == refcount[p]: drop.add(info[p][0]); deleted['IFCCARTESIANPOINT'] += 1
# a shape representation of type 'SurfaceModel' whose items are now all tessellated
retyped = 0
for rep in sorted({u for s in rewritten for u in users[s] if cls(u) == 'IFCSHAPEREPRESENTATION'}):
    parts = split_top(args(rep))
    if len(parts) != 4 or parts[2].strip().upper() != "'SURFACEMODEL'": continue
    if all(it in rewritten or cls(it) in TESSELLATED for it in refs(parts[3])):
        parts[2] = parts[2].replace(parts[2].strip(), "'Tessellation'")
        i = info[rep][0]
        replace[i] = body(stmts[i]).split('(', 1)[0] + '(' + ','.join(parts) + ');' + eol(i); retyped += 1
out = []
for i, st in enumerate(stmts):
    if i in drop: continue
    if i in replace: out.append(replace[i]); continue
    out.extend(st)
open(dst, 'w', encoding='latin-1', newline='').write('\n'.join(out))
print('surface models rewritten', len(rewritten), 'of', len(models), '| triangles', ntri,
      '| points', npts, '| shape representations retyped', retyped)
print('entities removed:', ', '.join('%s %d' % kv for kv in sorted(deleted.items())))
if kept: print('models left as they are, by reason:', dict(kept))
