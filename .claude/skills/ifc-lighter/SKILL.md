---
name: ifc-lighter
description: "How to make an IFC file smaller so that it opens fast on a student's laptop, by editing its text lines with no IFC library: measure where the bytes are, write all-triangle meshes as IfcTriangulatedFaceSet (no loss), round coordinates, and reduce one heavy mesh, then check the result and test it in a viewer. Use this skill whenever the user says an IFC file is too large, too heavy or too slow to open, asks for a light, lighter, light-weight, smaller or reduced copy of an IFC file, asks what makes an IFC file large, or asks to rebuild a light copy after a change to its source file, even when the user does not say 'lighter'."
---

# Making an IFC file lighter

v0.2, 2 December 2026

A student opens a model on a laptop. A file that is slow to open and fills the laptop's memory stops the lesson; a light copy that opens in a few seconds does not. This skill makes a light copy for viewing. The source file stays the file for edits.

The skill holds the method. The record of a light copy, with its source, its cuts, its commands and its times, goes in the light copy's folder at the root of the repository.

## The rules that hold for every step

- Edit the file as text statements. Do not open and save it through ifcopenshell or another IFC library: such a save rewrites every line, and git then sends the whole file (`AGENTS.md`, section "Changing a file in this repository"). The scripts below write every statement they do not change byte for byte.
- Keep every element, GlobalId, building, storey and property set. A light copy that drops an element misleads a student who looks for it. Removing elements is the author's decision, not the agent's.
- Measure before proposing a cut, and give the author each option with what it saves and what the student loses. Build only after the author decides.
- Push a light copy as a new branch and a pull request, with the dry run first, as `AGENTS.md` says.

## Step 1. Measure where the bytes are

```
python -I .claude/skills/ifc-lighter/scripts/measure.py FILE.ifc 20
```

It prints the bytes by entity class, by building and by element, and lists the large face sets of the heaviest elements with their entity numbers. In a file whose exporter writes each triangle as its own IfcIndexedPolygonalFace line, the bytes are mostly in triangle meshes, and one element can hold most of them. Removing whole buildings then saves little.

## Step 2. Choose the cuts, in this order

| Cut | Script | What the student loses |
|---|---|---|
| Write each all-triangle IfcPolygonalFaceSet as one IfcTriangulatedFaceSet | `triangulate.py` | Nothing: same coordinates, same triangles, same entity number for the face set |
| Round coordinates to 0.1 mm | `round_coords.py` | Nothing visible. Rounding to 1 mm can collapse small triangles, so keep 0.1 mm |
| Reduce one heavy mesh, such as a tree, by vertex clustering | `decimate_mesh.py` | Detail: the mesh is coarser, and its outline can change a little, so check its height and outline in a side view. Its quantities, such as GrossSurfaceArea, still read the full mesh's values |

The lossless cut comes first because it costs nothing. Reduce a mesh only when one element holds a large share of the file and its detail does not matter for the lesson; show the author a side view of the mesh before and after.

## Step 3. Build the light copy

Run the cuts the author chose, each from the output of the last:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py SOURCE.ifc a.ifc FACESET TARGET
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc LIGHT.ifc
```

`decimate_mesh.py` takes the entity number of the IfcPolygonalFaceSet, from step 1, and refuses a face set whose faces are not all triangles or whose points or faces another entity uses. Entity numbers change after a new export of the source, so take them from step 1 each time. Delete `a.ifc` and `b.ifc` afterward. Write the commands, with their entity numbers, in the record of the light copy, so that the next rebuild can repeat them.

## Step 4. Check the light copy

```
python -I .claude/skills/ifc-lighter/scripts/check.py SOURCE.ifc LIGHT.ifc
```

The light copy passes when it has no references to missing entities, has lost no GlobalId and no class, and has gained only IFCTRIANGULATEDFACESET. Then open it in a viewer and time it against the source, and write the sizes and the times in the record of the light copy.

## A save from an authoring tool

Tell the author that a light copy stays light only until it is saved again from an authoring tool. A save from an authoring tool can make a light copy large again and change its elements, as one tool's save did on 1 December 2026; the record of that light copy gives the details. So a student's own export is not a light copy, and an export is not a way to make one.

## Scripts

All in `scripts/`, all text statements, none changes its input file:

- `measure.py FILE.ifc [N]`: where the bytes are.
- `triangulate.py IN.ifc OUT.ifc`: the lossless rewrite to IfcTriangulatedFaceSet.
- `round_coords.py IN.ifc OUT.ifc [DECIMALS]`: rounds IfcCartesianPoint and point-list coordinates; 4 decimals is 0.1 mm in a file in metres.
- `decimate_mesh.py IN.ifc OUT.ifc FACESET TARGET`: reduces one triangle face set to about TARGET triangles. It needs numpy.
- `check.py SOURCE.ifc LIGHT.ifc`: missing references, GlobalIds and classes.
