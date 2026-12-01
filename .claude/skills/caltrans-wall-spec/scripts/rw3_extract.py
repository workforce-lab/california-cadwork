"""Pickle selected products (world-coordinate meshes) from the corridor IFC."""
import sys, pickle
sys.path.insert(0, __import__("os").path.dirname(__file__))
import ifctext as it
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
src, out = sys.argv[1], sys.argv[2]
ids = [int(x) for x in sys.argv[3:]]
ents = it.load(src)
res = []
for e in ids:
    p = it.product(ents, e)
    p["meshes"] = [m for m in p["meshes"] if m[1] is not None]
    print(e, p["type"], p["name"], p["guid"], [len(m[0]) for m in p["meshes"]])
    res.append(p)
# also keep the map conversion / CRS lines verbatim for reuse
keep = {}
for i, (t, a) in ents.items():
    if t in ("IFCMAPCONVERSION", "IFCPROJECTEDCRS", "IFCGEOMETRICREPRESENTATIONCONTEXT", "IFCGEOMETRICREPRESENTATIONSUBCONTEXT"):
        keep[i] = (t, a)
        print(f"#{i}= {t}({a});")
pickle.dump(dict(products=res, crs=keep), open(out, "wb"))
