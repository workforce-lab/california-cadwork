# Light copy of r2

`merced_sr99_lexo_ifc43_preliminary_r2_light.ifc` is a light copy of `merced_sr99_lexo_ifc43_preliminary_r2.ifc` for viewing, made with the skill `ifc-lighter`. Use r2 for edits. This folder holds the record of the light copy and a side view of the tree before and after, [`tree_side_view.png`](tree_side_view.png).

## Where the bytes were

r2 is 30.7 MB. Lexocad writes each triangle as its own IfcIndexedPolygonalFace line, and those lines were 18.2 MB. One element, the tree ec.iv (#20331, building Hawk_Buffer, storey Tree), was 18.4 MB: 234,576 triangles. Removing whole buildings saves little: the building Site is 0.2 MB and Bridge Bear Creek 0.1 MB.

## The cuts and what they saved on r2

| Cut | Saved on r2 | What the student loses |
|---|---|---|
| Each all-triangle IfcPolygonalFaceSet written as one IfcTriangulatedFaceSet (pull request #32) | 14.4 MB | Nothing |
| Coordinates rounded to 0.1 mm | 2.1 MB | Nothing visible. Rounding to 1 mm saved only 0.2 MB more on the light copy and collapsed 76 triangles of the hawk |
| The tree reduced to 10,000 triangles | 17.6 MB | Detail: the tree kept its 16.82 m height, its crown is about 0.2 m narrower on each side, and its leaves are sparser. Its quantity GrossSurfaceArea still reads the full tree's value |

## Rebuild

After a change to r2, from the root of the repository:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py merced_sr99_lexo_ifc43_preliminary_r2.ifc a.ifc 20335 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc merced_sr99_lexo_ifc43_preliminary_r2_light.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py merced_sr99_lexo_ifc43_preliminary_r2.ifc merced_sr99_lexo_ifc43_preliminary_r2_light.ifc
```

#20335 is the tree's face set in r2. Entity numbers change after a new Lexocad export, so check it with `measure.py` first. Delete `a.ifc` and `b.ifc` afterward.

On 2 December 2026, run from the root, the first two commands gave the light copy on main, the 11.4 MB copy, byte for byte. The third command, `triangulate.py`, gave the 6.8 MB copy of pull request #32, which was open that day, byte for byte apart from line endings. On 1 December 2026 the same three commands had rebuilt the 6.8 MB copy that was tested in Lexocad.

## Size and times

In the cadwork BIM Viewer 31 on an i7-1165G7 laptop, r2, 30.7 MB with 399,344 entities, opened in 12.0 s and 12.4 s. The 11.4 MB copy, with 174,768 entities, opened in 5.9 s and 6.3 s (root `README.md`). The 6.8 MB copy, with 67,395 entities, opened in 4.2 s to 5.2 s. The viewer's peak working set was 825 MB with r2, and 621 MB and 501 MB with the 11.4 MB copy (measured on 1 December 2026).

## A save from Lexocad

On 1 December 2026 the 6.8 MB copy, opened in Lexocad 31.0.50081 and exported with the IFC4.3 option, came out at 18.3 MB. Lexocad wrote most meshes as faceted shells (IfcFace), split Carls_hawks into two elements, wrote new type objects, and lost G28-01 (Bridge_2026, storey Median). So a student's own export from Lexocad is not a light copy.
