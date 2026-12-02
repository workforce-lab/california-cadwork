# Light copy of merced_sr99_rw3_v2.ifc

`merced_sr99_rw3_v2_light.ifc` is a light copy of `merced_sr99_rw3_v2.ifc` for viewing, made with the skill `ifc-lighter` on 2 December 2026. Only the light copy is in this repository; the source file, `merced_sr99_rw3_v2.ifc`, is not.

## Where the bytes were

`merced_sr99_rw3_v2.ifc` is 32.2 MB with 486,091 entities. Its 200,183 IfcIndexedPolygonalFace lines were 10.9 MB. One element, the tree (#120222, building Hawk_Buffer, storey Tree), was 12.1 MB: 134,197 triangles in face set #120226.

## The cuts and the size

Coordinates rounded to 0.1 mm, triangle meshes written as IfcTriangulatedFaceSet, and the tree reduced to 10,000 triangles: 15.9 MB, 286,542 entities. The tree keeps its 16.82 m height, and its crown is about 0.15 m to 0.2 m narrower on each side. The other cuts lose nothing.

`check.py` found no references to missing entities, no GlobalId lost (5,682 in both files), no class lost, and only IFCTRIANGULATEDFACESET gained. The light copy has not been timed in a viewer.

## Rebuild

With the source file `merced_sr99_rw3_v2.ifc` copied to the root of the repository, and not committed:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py merced_sr99_rw3_v2.ifc a.ifc 120226 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc merced_sr99_rw3_v2_light.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py merced_sr99_rw3_v2.ifc merced_sr99_rw3_v2_light.ifc
```

#120226 is the tree's face set in this export. Entity numbers change after a new export, so check it with `measure.py` first. Delete `a.ifc` and `b.ifc` afterward.
