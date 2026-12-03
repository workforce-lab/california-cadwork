# Round the coordinates in IfcCartesianPoint, IfcCartesianPointList2D and IfcCartesianPointList3D
# statements to DECIMALS places (4 = 0.1 mm in a file in metres). Text statements only, no IFC library.
# Untouched statements are written byte for byte.
# Usage: python -I round_coords.py IN.ifc OUT.ifc [DECIMALS]   (default 4)
import re, sys
src, dst = sys.argv[1], sys.argv[2]; dec = int(sys.argv[3]) if len(sys.argv) > 3 else 4
lines = open(src, 'r', encoding='latin-1', newline='').read().split('\n')
stmts = []; cur = []
for ln in lines:
    cur.append(ln)
    s = ''.join(l.rstrip('\r') for l in cur)
    if not s.startswith('#') or s.endswith(';'): stmts.append(cur); cur = []
if cur: stmts.append(cur)
pointre = re.compile(r'^#\d+\s*=\s*IFCCARTESIANPOINT(LIST3D|LIST2D)?\(')
fl = re.compile(r'-?\d+\.\d*(?:E[-+]?\d+)?')
def fmt(v):
    s = f'{v:.{dec}f}'
    return s.rstrip('0') if '.' in s else s + '.'
out = []; n = 0
for st in stmts:
    if pointre.match(st[0]):
        b0 = ''.join(l.rstrip('\r') for l in st); head, args = b0.split('(', 1)
        nb = head + '(' + fl.sub(lambda m: fmt(float(m.group())), args)
        if nb != b0:
            n += 1; out.append(nb + ('\r' if st[-1].endswith('\r') else '')); continue
    out.extend(st)
open(dst, 'w', encoding='latin-1', newline='').write('\n'.join(out))
print('point statements rounded', n)
