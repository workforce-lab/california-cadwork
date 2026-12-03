# The main model and its lightweight version

Two IFC files of design 6 are at the root: the main model and its lightweight version. Both are made with the skill `ifc-lighter` from the author's export of design 6 from Lexocad (v4, 2 December 2026), and the main model keeps the export's file name. The Lexocad model keeps the hawk and the tree.

## Where the bytes were

Sizes here are with LF line endings, as git stores a file. The export is 20.9 MB with 363,839 entities (21.2 MB as Lexocad writes it, with CRLF line endings). Its triangle meshes take 3.71 MB of IfcIndexedPolygonalFace lines, in 244 IfcPolygonalFaceSet, and 8.54 MB of IfcFace, IfcFaceOuterBound and IfcPolyLoop lines (2.08, 2.96 and 3.50 MB), in faceted shells: Lexocad writes 175 meshes as IfcShellBasedSurfaceModel, with 196 IfcOpenShell (0.57 MB), and each of their 73,549 triangles takes one line of each of those three classes. The building Hawk_Buffer, which holds the tree and the hawk, is 2.31 MB of its geometry: the hawk's part Tessellation_Hawk nest, 1.42 MB, is the heaviest element of the export, and the tree (#204313) is 0.79 MB. The tree has the 10,000-triangle mesh that design 6 was given after the v3 export, and its height of 16.82 m.

## The main model

The main model is the export with three changes that keep every element and shape: coordinates are rounded to 0.1 mm; each IfcPolygonalFaceSet whose faces are all triangles is written as one IfcTriangulatedFaceSet with the same entity number; and each IfcShellBasedSurfaceModel whose faces are all triangles is written as one IfcTriangulatedFaceSet with the same entity number and style, in a shape representation whose type changes from 'SurfaceModel' to 'Tessellation'. Of the export's 244 face sets, 229 were rewritten, and the 15 others stay IfcPolygonalFaceSet. Of its 175 shell-based surface models, 174 were rewritten; the other, in the element Buildings, context (#303264), stays as it is, because 28 of its faces carry their own styles. The main model is 7.0 MB with 42,029 entities, and its elements have the export's entity numbers. The rewrite of the faceted shells saved 8.6 MB: without it, the main model of 2 December 2026 was 15.7 MB with 289,144 entities.

## The lightweight version

The tree is a pole named Tree, 0.15 m in radius, from the tree's base at elevation 51.51 m up to the ball at 67.13 m. The hawk is a ball named Hawk, 0.6 m in radius, centred at elevation 67.73 m. The hawk's two parts keep their GlobalIds without shapes. Coordinates are rounded to 0.1 mm, and triangle meshes, the faceted shells among them, are written as IfcTriangulatedFaceSet, as in the main model. The lightweight version is 6.2 MB with 41,513 entities, and Hawk_Buffer is 0.01 MB of its geometry. The rewrite of the faceted shells saved 8.6 MB: without it, the lightweight version of 2 December 2026 was 14.7 MB with 286,622 entities.

## Checks

`check.py` found, in each file against the export, no references to missing entities, no GlobalId lost (5,715 in each), no class lost, and only IFCTRIANGULATEDFACESET gained. Read with ifcopenshell, with no save, the elements Tree, Tessellation_Hawk nest, Existing ground and Excavation build the same number of triangles over the same elevations in the main model as in the export. In the lightweight version, the tree builds a pole of 64 triangles from 51.51 m to 67.13 m, and the hawk a ball of 224 triangles from 67.13 m to 68.33 m. Each face set written from a faceted shell lists the same triangles as the shell, corner by corner, with the same coordinate digits. The 171 elements that hold those face sets build the same 73,105 triangles, with the same extents, in the main model as in the main model of 2 December 2026. Against the export, two of the 171 build a different number of triangles, Embankment (#254839), 8 for 14, and SurfaceModel_Embankment (#310758), 570 for 568. Both differences come from the rounding to 0.1 mm, and the main model of 2 December 2026 has them too: after the rounding, 12 of the 20 triangles of the mesh of Embankment (#254839) have zero area, against 4 in the export. Neither file has been opened in a viewer.

## Rebuild

From the root, with `EXPORT.ifc` the author's export from Lexocad, `MAIN.ifc` the main model and `LIGHTWEIGHT.ifc` its lightweight version:

```
python -I .claude/skills/ifc-lighter/scripts/round_coords.py EXPORT.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc c.ifc
python -I .claude/skills/ifc-lighter/scripts/triangulate_shells.py c.ifc MAIN.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py EXPORT.ifc MAIN.ifc
python -I .claude/skills/ifc-lighter/scripts/pole_ball.py EXPORT.ifc a.ifc 204313 214353
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc c.ifc
python -I .claude/skills/ifc-lighter/scripts/triangulate_shells.py c.ifc LIGHTWEIGHT.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py EXPORT.ifc LIGHTWEIGHT.ifc
```

#204313 is the tree and #214353 the hawk, the element named Hawk nest, in this export. Entity numbers change after a new export, so find the elements named Tree and Hawk nest first. `pole_ball.py` reads the export, not the main model, because it needs the tree's IfcPolygonalFaceSet, which the main model writes as an IfcTriangulatedFaceSet. Delete `a.ifc`, `b.ifc` and `c.ifc` afterward.
