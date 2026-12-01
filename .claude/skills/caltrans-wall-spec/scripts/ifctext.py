"""Minimal read-only STEP/IFC text reader (no ifcopenshell on this machine).

Reads the file as text, never writes it. Only what is needed to pull
tessellated geometry and placements of named elements.
"""
import re
import numpy as np

_LINE = re.compile(r"^#(\d+)\s*=\s*([A-Z0-9_]+)\s*\((.*)\);\s*$", re.S)


def load(path):
    """Return dict id -> (TYPE, argstring)."""
    ents = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        buf = ""
        for line in fh:
            if not buf and not line.startswith("#"):
                continue
            buf += line.rstrip("\r\n")
            if not buf.endswith(";"):
                continue
            m = _LINE.match(buf)
            buf = ""
            if m:
                ents[int(m.group(1))] = (m.group(2), m.group(3))
    return ents


def split_args(s):
    """Split a STEP argument string at top-level commas."""
    out, depth, cur, instr = [], 0, [], False
    i = 0
    while i < len(s):
        c = s[i]
        if instr:
            cur.append(c)
            if c == "'":
                if i + 1 < len(s) and s[i + 1] == "'":
                    cur.append("'")
                    i += 1
                else:
                    instr = False
        elif c == "'":
            instr = True
            cur.append(c)
        elif c == "(":
            depth += 1
            cur.append(c)
        elif c == ")":
            depth -= 1
            cur.append(c)
        elif c == "," and depth == 0:
            out.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    out.append("".join(cur).strip())
    return out


def ref(s):
    s = s.strip()
    return int(s[1:]) if s.startswith("#") else None


def refs(s):
    return [int(x) for x in re.findall(r"#(\d+)", s)]


def floats(s):
    return [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", s)]


def axis2placement3d(ents, pid):
    """4x4 matrix of an IfcAxis2Placement3D."""
    t, a = ents[pid]
    assert t == "IFCAXIS2PLACEMENT3D", t
    loc, ax, rd = split_args(a)
    o = np.array(floats(ents[ref(loc)][1])[:3] + [0.0] * 3)[:3]
    z = np.array(floats(ents[ref(ax)][1])[:3]) if ref(ax) else np.array([0.0, 0, 1])
    x = np.array(floats(ents[ref(rd)][1])[:3]) if ref(rd) else np.array([1.0, 0, 0])
    z = z / np.linalg.norm(z)
    x = x - z * np.dot(x, z)
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, o
    return m


def local_placement(ents, pid):
    """World 4x4 matrix of an IfcLocalPlacement (walks PlacementRelTo)."""
    m = np.eye(4)
    while pid:
        t, a = ents[pid]
        assert t == "IFCLOCALPLACEMENT", t
        rel, pl = split_args(a)
        m = axis2placement3d(ents, ref(pl)) @ m
        pid = ref(rel)
    return m


def product(ents, eid):
    """Return dict(name, type, guid, matrix, meshes=[(verts Nx3 world, faces list)])."""
    t, a = ents[eid]
    args = split_args(a)
    guid, name = args[0].strip("'"), args[2].strip("'")
    m = local_placement(ents, ref(args[5]))
    meshes = []
    pds = ref(args[6])
    if pds:
        reps = refs(split_args(ents[pds][1])[2])
        for r in reps:
            rargs = split_args(ents[r][1])
            for item in refs(rargs[3]):
                it, ia = ents[item]
                if it == "IFCPOLYGONALFACESET":
                    ia = split_args(ia)
                    pts = np.array(floats(ents[ref(ia[0])][1])).reshape(-1, 3)
                    faces = []
                    for fid in refs(ia[2]):
                        ft, fa = ents[fid]
                        fa = split_args(fa)
                        faces.append([int(v) - 1 for v in re.findall(r"\d+", fa[0])])
                    w = (m[:3, :3] @ pts.T).T + m[:3, 3]
                    meshes.append((w, faces))
                else:
                    meshes.append((it, None))
    return dict(id=eid, type=t, guid=guid, name=name, matrix=m, meshes=meshes)
