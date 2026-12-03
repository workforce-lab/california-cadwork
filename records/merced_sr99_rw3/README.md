# The main model and its lightweight version

Two IFC files of design 6 are at the root: the main model, the author's export of design 6 from Lexocad (v3, 2 December 2026), and its lightweight version, made from the main model with the skill `ifc-lighter`. The Lexocad model keeps the hawk and the tree.

## Where the bytes were

The main model is 32.5 MB with 488,117 entities. The building Hawk_Buffer, which holds the tree and the hawk, is 13.6 MB of its geometry.

## The tree in design 6

In the main model, the tree (#204297) has its full mesh: 134,197 triangles, 12.06 MB. After this export, on 2 December 2026, the tree in design 6 was given a 10,000-triangle mesh, and design 6 was saved with it. The tree is the same element, with the same GlobalId, name and storey, in the same place, and with the same 16.82 m height; its crown is 0.13 m to 0.21 m narrower on each side. The next export of design 6 holds the 10,000-triangle tree.

## The lightweight version

The tree is a pole named Tree, 0.15 m in radius, from the tree's base at elevation 51.51 m up to the ball at 67.13 m. The hawk is a ball named Hawk, 0.6 m in radius, centred at elevation 67.73 m. The hawk's two parts keep their GlobalIds without shapes. Coordinates are rounded to 0.1 mm and triangle meshes are written as IfcTriangulatedFaceSet. The lightweight version is 14.7 MB with 286,614 entities, and Hawk_Buffer is 0.01 MB of its geometry.

`check.py` found no references to missing entities, no GlobalId lost (5,721 in both files), no class lost, and only IFCTRIANGULATEDFACESET gained. The lightweight version has not been opened in a viewer.

## Rebuild

From the root, with `MAIN.ifc` the main model and `LIGHTWEIGHT.ifc` its lightweight version:

```
python -I .claude/skills/ifc-lighter/scripts/pole_ball.py MAIN.ifc a.ifc 204297 338534
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc LIGHTWEIGHT.ifc
python -I .claude/skills/ifc-lighter/scripts/check.py MAIN.ifc LIGHTWEIGHT.ifc
```

#204297 is the tree and #338534 the hawk in this export. Entity numbers change after a new export, so find the elements named Tree and Hawk nest first. Delete `a.ifc` and `b.ifc` afterward.
