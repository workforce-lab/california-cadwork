# Light copy of merced_sr99_rw3.ifc

`merced_sr99_rw3_light.ifc` is a light copy of `merced_sr99_rw3.ifc` for viewing, made with the skill `ifc-lighter` on 2 December 2026. Use `merced_sr99_rw3.ifc` for edits.

## Where the bytes were

`merced_sr99_rw3.ifc` is 31.5 MB with 477,472 entities. Its 191,976 IfcIndexedPolygonalFace lines were 10.5 MB. One element, the tree (#176895, building Hawk_Buffer, storey Tree), was 12.1 MB: 134,197 triangles in face set #176899.

## The cuts and the sizes

| Cuts | Size | What the student loses |
|---|---|---|
| Coordinates rounded to 0.1 mm, triangle meshes written as IfcTriangulatedFaceSet | 20.9 MB | Nothing |
| Also the tree reduced to 10,000 triangles | 15.5 MB, 286,076 entities | Detail of the tree: it keeps its 16.82 m height, and its crown is about 0.15 m to 0.2 m narrower on each side |

The light copy on main is the 15.5 MB copy. `check.py` found no references to missing entities, no GlobalId lost (5,569 in both files), no class lost, and only IFCTRIANGULATEDFACESET gained. It has not yet been timed in a viewer.

## Rebuild

From the root of the repository:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py merced_sr99_rw3.ifc a.ifc 176899 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc merced_sr99_rw3_light.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py merced_sr99_rw3.ifc merced_sr99_rw3_light.ifc
```

#176899 is the tree's face set in this export. Entity numbers change after a new export, so check it with `measure.py` first. Delete `a.ifc` and `b.ifc` afterward.
