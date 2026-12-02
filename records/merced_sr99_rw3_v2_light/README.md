# Light copy of the main model

The main model, the one IFC file at the root, is a light copy of the author's export of design 6, made with the skill `ifc-lighter` on 2 December 2026. Only the light copy is in this repository; the export it was made from is not.

## Where the bytes were

The export is 32.2 MB with 486,091 entities. Its 200,183 IfcIndexedPolygonalFace lines were 10.9 MB. One element, the tree (#120222, building Hawk_Buffer, storey Tree), was 12.1 MB: 134,197 triangles in face set #120226.

## The cuts and the size

Coordinates rounded to 0.1 mm, triangle meshes written as IfcTriangulatedFaceSet, and the tree reduced to 10,000 triangles: 15.9 MB, 286,542 entities. The tree keeps its 16.82 m height, and its crown is about 0.15 m to 0.2 m narrower on each side. The other cuts lose nothing.

`check.py` found no references to missing entities, no GlobalId lost (5,682 in both files), no class lost, and only IFCTRIANGULATEDFACESET gained. The light copy has not been timed in a viewer.

## Rebuild

Copy the export to the root of the repository as `EXPORT.ifc`, and do not commit it. Then, from the root, with `LIGHT.ifc` the main model's file name:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py EXPORT.ifc a.ifc 120226 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc LIGHT.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py EXPORT.ifc LIGHT.ifc
```

#120226 is the tree's face set in this export. Entity numbers change after a new export, so check it with `measure.py` first. Delete `a.ifc`, `b.ifc` and `EXPORT.ifc` afterward.
