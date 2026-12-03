# The main model and its lightweight version

Two IFC files of design 6 are at the root: the main model and its lightweight version. Both are made with the skill `ifc-lighter` from the author's export of design 6 from Lexocad (v4, 2 December 2026), and the main model keeps the export's file name. The Lexocad model keeps the hawk and the tree.

## Where the bytes were

Sizes here are with LF line endings, as git stores a file. The export is 20.9 MB with 363,839 entities (21.2 MB as Lexocad writes it, with CRLF line endings). Its triangle meshes take 3.71 MB of IfcIndexedPolygonalFace lines. The building Hawk_Buffer, which holds the tree and the hawk, is 2.31 MB of its geometry: the hawk's part Tessellation_Hawk nest, 1.42 MB, is the heaviest element of the export, and the tree (#204313) is 0.79 MB. The tree has the 10,000-triangle mesh that design 6 was given after the v3 export, and its height of 16.82 m.

## The main model

The main model is the export with two changes that keep every element and shape: coordinates are rounded to 0.1 mm, and each IfcPolygonalFaceSet whose faces are all triangles is written as one IfcTriangulatedFaceSet with the same entity number. Of the export's 244 face sets, 229 were rewritten, and the 15 others stay IfcPolygonalFaceSet. The main model is 15.7 MB with 289,144 entities, and its elements have the export's entity numbers.

## The lightweight version

The tree is a pole named Tree, 0.15 m in radius, from the tree's base at elevation 51.51 m up to the ball at 67.13 m. The hawk is a ball named Hawk, 0.6 m in radius, centred at elevation 67.73 m. The hawk's two parts keep their GlobalIds without shapes. Coordinates are rounded to 0.1 mm and triangle meshes are written as IfcTriangulatedFaceSet. The lightweight version is 14.7 MB with 286,622 entities, and Hawk_Buffer is 0.01 MB of its geometry.

## Checks

`check.py` found, in each file against the export, no references to missing entities, no GlobalId lost (5,715 in each), no class lost, and only IFCTRIANGULATEDFACESET gained. Read with ifcopenshell, with no save, the elements Tree, Tessellation_Hawk nest, Existing ground and Excavation build the same number of triangles over the same elevations in the main model as in the export. In the lightweight version, the tree builds a pole of 64 triangles from 51.51 m to 67.13 m, and the hawk a ball of 224 triangles from 67.13 m to 68.33 m. Neither file has been opened in a viewer.

## Rebuild

From the root, with `EXPORT.ifc` the author's export from Lexocad, `MAIN.ifc` the main model and `LIGHTWEIGHT.ifc` its lightweight version:

```
python -I .claude/skills/ifc-lighter/scripts/round_coords.py EXPORT.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc MAIN.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py EXPORT.ifc MAIN.ifc
python -I .claude/skills/ifc-lighter/scripts/pole_ball.py EXPORT.ifc a.ifc 204313 214353
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc LIGHTWEIGHT.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py EXPORT.ifc LIGHTWEIGHT.ifc
```

#204313 is the tree and #214353 the hawk, the element named Hawk nest, in this export. Entity numbers change after a new export, so find the elements named Tree and Hawk nest first. `pole_ball.py` reads the export, not the main model, because it needs the tree's IfcPolygonalFaceSet, which the main model writes as an IfcTriangulatedFaceSet. Delete `a.ifc` and `b.ifc` afterward.
