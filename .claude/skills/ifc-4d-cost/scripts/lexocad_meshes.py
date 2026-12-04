"""Export element meshes from Lexocad for cut_pieces.py: run this text with the Lexocad connector.

With run_cad_script_headless, set IFC_PATH: the script makes a new document and imports the file. With run_cad_script,
leave IFC_PATH empty: the script reads the open document. Lexocad reads and writes files only in its allowed folders,
such as the temp folder, so copy the IFC there first or allow its folder in Lexocad's Python permissions.

Set SELECT to the elements wanted: GlobalIds, or name prefixes, or both. Empty takes every element with a shape.
The mesh points Lexocad gives are already in model coordinates: do not apply the element's placement to them.
"""
import json
import os
import tempfile
import uuid

import Base
import OpenLxApp as lx
import Topo
import Geom

IFC_PATH = r""                      # an .ifc to import (headless), or "" for the open document
OUT_NAME = "meshes.json"            # written in the temp folder
SELECT_GUIDS = []                   # IFC GlobalIds (22 characters) of the elements wanted
SELECT_PREFIXES = []                # or element names that start with one of these

CH = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_$"


def ifc_guid(g):
    r = g.strip().strip("{}")
    if len(r) != 36:
        return r
    n, s = uuid.UUID(r).int, ""
    for _ in range(22):
        s, n = CH[n % 64] + s, n // 64
    return s


def text(x):
    if x is None:
        return ""
    if hasattr(x, "c_str"):
        return x.c_str()
    s = x.toString() if hasattr(x, "toString") else x
    return s.c_str() if hasattr(s, "c_str") else str(s)


app = lx.Application.getInstance()
if IFC_PATH:
    doc = app.newDocument()
    imp = lx.IFC_Importer.createIn(doc)
    imp.setAsSuperBloc(False)
    res = imp.importFile(Base.String(IFC_PATH))
    if res != 0:
        raise RuntimeError(f"IFC import failed with code {res}")
else:
    doc = app.getActiveDocument()

ST = Topo.ShapeTool
want = set(SELECT_GUIDS)
out, fails = [], []
for e in doc.getElements():
    name = text(e.getUserName())
    g = ifc_guid(text(e.getGlobalId()))
    if (want or SELECT_PREFIXES) and g not in want and not any(name.startswith(p) for p in SELECT_PREFIXES):
        continue
    s = e.getShape()
    if s is None:
        continue
    try:
        m = ST.cast2Mesh(s) if ST.isMesh(s) else ST.triangulationToMesh(s)
        P, I = Geom.vector_Pnt(), Base.vector_int()
        m.getPoints(P)
        m.getModel(I)
    except Exception:
        fails.append(name)
        continue
    if len(P) == 0:
        fails.append(name)
        continue
    F, cur = [], []
    for i in I:                     # faces are index runs closed by -1; fan them into triangles
        if i < 0:
            F += [[cur[0], cur[k], cur[k + 1]] for k in range(1, len(cur) - 1)]
            cur = []
        else:
            cur.append(i)
    try:
        vol = ST.getVolume(s)
    except Exception:
        vol = None
    st = e.getSpatialStructure()
    out.append({"g": g, "name": name, "cls": e.getEntityTypeAsString(), "storey": text(st.getUserName()) if st else "",
                "vol": vol, "v": [[round(p.x(), 3), round(p.y(), 3), round(p.z(), 3)] for p in P], "f": F})

path = os.path.join(tempfile.gettempdir(), OUT_NAME)
with open(path, "w") as f:
    json.dump({"elements": out}, f)
print(path, len(out), "elements", ("; no mesh for: " + ", ".join(fails[:20])) if fails else "")
