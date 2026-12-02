# Compare a lightened IFC file with its source: size, entity count, references to missing
# entities, and the set of GlobalIds. Text statements only, no IFC library. Changes nothing.
# Usage: python -I check.py SOURCE.ifc LIGHT.ifc
import re, sys
def read(path):
    data = open(path, 'r', encoding='latin-1', newline='').read()
    ents = {}; stmt = ''
    for ln in data.split('\n'):
        s = ln.rstrip('\r')
        if not stmt and not s.startswith('#'): continue
        stmt += s
        if stmt.endswith(';'):
            m = re.match(r'^#(\d+)\s*=\s*([A-Z0-9_]+)\s*\((.*)\);$', stmt, re.S)
            if m: ents[int(m.group(1))] = (m.group(2), m.group(3))
            stmt = ''
    return len(data.encode('latin-1')), ents
strre = re.compile(r"'(?:[^']|'')*'")
gid = re.compile(r"^'([0-9A-Za-z_$]{22})'")
for label, path in (('source', sys.argv[1]), ('light', sys.argv[2])):
    size, ents = read(path)
    missing = sorted({int(r) for c, a in ents.values() for r in re.findall(r'#(\d+)', strre.sub("''", a)) if int(r) not in ents})
    gids = {m.group(1) for c, a in ents.values() for m in [gid.match(a)] if m}
    classes = {c for c, a in ents.values()}
    print(f'{label}: {size:,} bytes, {len(ents):,} entities, {len(gids):,} GlobalIds, references to missing entities: {len(missing)} {missing[:5]}')
    if label == 'source': g0, c0 = gids, classes
print('GlobalIds the light file lost:', len(g0 - gids), sorted(g0 - gids)[:5])
print('classes the light file lost:', sorted(c0 - classes), ' gained:', sorted(classes - c0))
