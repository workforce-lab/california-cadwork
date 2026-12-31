"""The project file of a haul road: every value that belongs to one road beside one wall of one model.

The scripts of this skill hold the method. A project file, a JSON file kept at the root of the
repository in the road's folder, holds the specifics. Run the scripts from the root of the
repository with the project file as the first argument; every path in it is relative to the root.

Keys:
    name             short name of the road, used in messages
    source_ifc       the model, read and never written
    lane             entity number of the lane the road merges into
    ground_elements  entity numbers of the surfaces that stand in for ground the terrain does not cover
    datum_z          z of the ground where no surface is modelled
    s_end            station along the wall face where the road ends on the lane side
    face             wall face line, rows [x, y, z, top, s] (.npy)
    feet             kicker feet of the wall forms (.npz: fk_xyz, the front feet; bk_xyz, the back feet)
    krail_near       K-rail sections beside the road (.json, "gore": a, b, s of each section)
    krail_lane       K-rail sections on the lane edge (.json, the same form)
    terrain          the ground before the road (.npz: vertices, faces)
    lane_edge        the lane's edge on the wall side, written by lane_edge.py (.npy)
    profile_out      the road's profile, written by haul_road.py (.json)
    meshes_out       file name, in the temp folder, of the solids for the authoring tool (.pkl)
    design           values of this road that differ from TYPICAL below
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# the text reader of IFC files and the mesh helpers are those of the skill caltrans-wall-spec
WALL = os.path.normpath(os.path.join(HERE, "..", "..", "caltrans-wall-spec", "scripts"))

# Typical values, each the agent's choice or recalled (SKILL.md says which); a project file overrides them
TYPICAL = dict(
    width=4.3,          # m
    pavement=0.30,      # m of surfacing
    cross_fall=0.02,    # toward the K-rail
    cut_slope=1.0,      # horizontal per vertical
    fill_slope=1.5,     # horizontal per vertical
    clear_feet=1.2,     # m from the wall-side edge to any front kicker foot
    clear_krail=2.44,   # m (8 ft) from the K-rail's wall-side base edge: the largest clear area width of K-rail; skill k-rail gives the smaller ones
    cut_clip=0.5,       # m beyond the wall-side edge where the cut slope is clipped
    grade_max=0.07,
)


def load(path):
    with open(path, encoding="utf-8") as fh:
        prj = json.load(fh)
    d = dict(TYPICAL)
    d.update(prj.get("design", {}))
    prj["design"] = d
    return prj


def geo():
    sys.path.insert(0, WALL)
    import geo as g
    return g


def ifctext():
    sys.path.insert(0, WALL)
    import ifctext as it
    return it


def lane_mesh(prj):
    """World vertices and triangles of the lane, read from the model with ifcopenshell (read only)."""
    import ifcopenshell, ifcopenshell.geom
    f = ifcopenshell.open(prj["source_ifc"])
    st = ifcopenshell.geom.settings()
    st.set(st.USE_WORLD_COORDS, True)
    sh = ifcopenshell.geom.create_shape(st, f.by_id(prj["lane"]))
    return np.array(sh.geometry.verts).reshape(-1, 3), np.array(sh.geometry.faces).reshape(-1, 3)


def front_feet(prj):
    return np.load(prj["feet"], allow_pickle=False)["fk_xyz"]


def terrain(prj):
    z = np.load(prj["terrain"], allow_pickle=False)
    return z["vertices"], z["faces"]
