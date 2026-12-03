---
name: ifc-lighter
description: "How to make an IFC file smaller so that it opens fast on a student's laptop, by editing its text lines with no IFC library: measure where the bytes are, write all-triangle meshes as IfcTriangulatedFaceSet (no loss), round coordinates, and reduce one heavy mesh, then check the result and test it in a viewer. Use this skill whenever the user says an IFC file is too large, too heavy or too slow to open, asks for a light, lighter, light-weight, smaller or reduced copy of an IFC file, asks what makes an IFC file large, or asks to rebuild a light copy after a change to its source file, even when the user does not say 'lighter'."
---

# Making an IFC file lighter

v1.4, 3 December 2026

A student opens a model on a laptop. A file that is slow to open and fills the laptop's memory stops the lesson; a light copy that opens in a few seconds does not. This skill makes a light copy for viewing. The source file stays the file for edits.

The skill holds the method. The record of a light copy, with its source, its cuts, its commands and its times, goes in the light copy's folder in `records/` at the root of the repository.

## The rules that hold for every step

- Edit the file as text statements, and save and push it as `AGENTS.md` says for every `*.ifc` file. The scripts below write every statement they do not change byte for byte.
- Keep every element, GlobalId, building, storey and property set. A light copy that drops an element misleads a student who looks for it.
- Measure first (step 1). Then list each cut with what it saves and what the student loses (step 2), and build the cuts chosen (step 3).

## Step 1. Measure where the bytes are

```
python -I .claude/skills/ifc-lighter/scripts/measure.py FILE.ifc 20
```

It prints the bytes by entity class, by building and by element, and lists the large face sets of the heaviest elements with their entity numbers. In a file whose exporter writes each triangle as its own IfcIndexedPolygonalFace line, or as its own IfcFace, IfcFaceOuterBound and IfcPolyLoop lines in a faceted shell (an IfcShellBasedSurfaceModel), the bytes are mostly in triangle meshes, and one element can hold most of them. Removing whole buildings then saves little.

The scripts are written for a file in metres. Check that the file's length unit is IFCSIUNIT(*,.LENGTHUNIT.,$,.METRE.). In a file in another unit, make only the cuts of `triangulate.py`, `triangulate_shells.py` and `round_coords.py`, and give `round_coords.py` the decimals that keep 0.1 mm, such as 1 in millimetres: the pole's 0.15 m and the ball's 0.6 m in `pole_ball.py`, and the cell sizes of 1 mm to 2 m in `decimate_mesh.py`, are numbers for a file in metres.

## Step 2. Choose the cuts, in this order

| Cut | Script | What it saves | What the student loses |
|---|---|---|---|
| Write each all-triangle IfcPolygonalFaceSet as one IfcTriangulatedFaceSet | `triangulate.py` | Most of the IfcIndexedPolygonalFace bytes that step 1 prints on its last line | Nothing: same coordinates, same triangles, same entity number for the face set |
| Write each IfcShellBasedSurfaceModel whose faces are all triangles as one IfcTriangulatedFaceSet | `triangulate_shells.py` | About the IfcFace, IfcFaceOuterBound and IfcPolyLoop bytes that step 1 prints by entity class | Nothing: same coordinates, same triangles, same entity number and style for the item; its shape representation's type becomes 'Tessellation' |
| Round coordinates to 0.1 mm | `round_coords.py` | Part of the IfcCartesianPoint and point-list bytes that step 1 prints: the digits after the fourth decimal, and trailing zeros | Nothing visible. Rounding to 1 mm can collapse small triangles, so keep 0.1 mm |
| Reduce one heavy mesh, such as a tree, by vertex clustering | `decimate_mesh.py` | That element's bytes that step 1 prints, in proportion to the triangles removed | Detail: the mesh is coarser, and its outline can change a little, so check its height and outline in a side view. Its quantities, such as GrossSurfaceArea, still read the full mesh's values |
| Replace the hawk and the tree with a pole named Tree and a ball named Hawk above it, for the lightweight version | `pole_ball.py` | The bytes of the two elements that step 1 prints under the building Hawk_Buffer, less about 10 KB | The shapes of the hawk and the tree; their places, classes, GlobalIds and properties stay |

Choose the lossless cuts first, because they cost nothing. Run `triangulate.py` and `triangulate_shells.py` last, as step 3 shows, because `decimate_mesh.py` refuses a face set that `triangulate.py` has rewritten. Reduce a mesh only when one element holds a large share of the file and its detail does not matter for the lesson; compare a side view of the mesh before and after.

## Step 3. Build the light copy

Run the cuts chosen, each from the output of the last:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py SOURCE.ifc a.ifc FACESET TARGET
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc c.ifc
python -I .claude/skills/ifc-lighter/scripts/triangulate_shells.py c.ifc LIGHT.ifc
```

`decimate_mesh.py` takes the entity number of the IfcPolygonalFaceSet, from step 1, and refuses a face set whose faces are not all triangles or whose points or faces another entity uses. Entity numbers change after a new export of the source, so take them from step 1 each time. When step 1 shows a heavy element other than the one the record names, list the cuts again, as step 2 says. Delete `a.ifc`, `b.ifc` and `c.ifc` afterward. Write the commands, with their entity numbers, in the record of the light copy, so that the next rebuild can repeat them.

## Step 4. Check the light copy

```
python -I .claude/skills/ifc-lighter/scripts/check.py SOURCE.ifc LIGHT.ifc
```

The light copy passes when it has no references to missing entities, has lost no GlobalId, has lost no class other than the classes that the two lossless rewrites remove, and has gained no class other than IFCTRIANGULATEDFACESET and IFCCARTESIANPOINTLIST3D. `triangulate.py` removes IFCPOLYGONALFACESET and IFCINDEXEDPOLYGONALFACE from a file whose face sets are all triangles. `triangulate_shells.py` removes IFCSHELLBASEDSURFACEMODEL, IFCOPENSHELL, IFCCLOSEDSHELL, IFCFACE, IFCFACEOUTERBOUND, IFCFACEBOUND and IFCPOLYLOOP from a file whose faceted shells are all triangles. Then open it in a viewer and time it against the source, and write the sizes and the times in the record of the light copy.

## A save from an authoring tool

A light copy stays light only until it is saved again from an authoring tool. A save from an authoring tool can make a light copy large again and change its elements. So a student's own export is not a light copy, and an export is not a way to make one.

## Scripts

All in `scripts/`, all text statements, none changes its input file:

- `measure.py FILE.ifc [N]`: where the bytes are.
- `triangulate.py IN.ifc OUT.ifc`: the lossless rewrite to IfcTriangulatedFaceSet.
- `triangulate_shells.py IN.ifc OUT.ifc`: the lossless rewrite of each IfcShellBasedSurfaceModel whose faces are all triangles to one IfcTriangulatedFaceSet; the shells of one model become one face set. It leaves a model as it is when a face is not one triangle, or when another entity, such as a style on one face, uses a line of its shells, and it prints why.
- `round_coords.py IN.ifc OUT.ifc [DECIMALS]`: rounds IfcCartesianPoint and point-list coordinates; 4 decimals is 0.1 mm in a file in metres.
- `decimate_mesh.py IN.ifc OUT.ifc FACESET TARGET`: reduces one triangle face set to about TARGET triangles. It needs numpy.
- `pole_ball.py IN.ifc OUT.ifc TREE HAWK`: replaces the tree and the hawk, given by their element entity numbers, with a pole of radius 0.15 m from the tree's base up to the ball, and a ball of radius 0.6 m at the hawk's centre. When the hawk is an aggregate of parts, the ball goes on the hawk and the parts keep their GlobalIds without shapes. It removes the geometry the edit leaves unused. Run it first, before `round_coords.py` and `triangulate.py`.
- `check.py SOURCE.ifc LIGHT.ifc`: missing references, GlobalIds and classes.
