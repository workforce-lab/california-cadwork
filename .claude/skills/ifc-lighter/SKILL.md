---
name: ifc-lighter
description: "How to make an IFC file smaller so that it opens fast on a student's laptop, by editing its text lines with no IFC library: measure where the bytes are, write all-triangle meshes as IfcTriangulatedFaceSet (no loss), round coordinates, and reduce one heavy mesh, then check the result and test it in a viewer. Use this skill whenever the user says an IFC file is too large, too heavy or too slow to open, asks for a light, lighter, light-weight, smaller or reduced copy of an IFC file, asks what makes an IFC file large, or asks to rebuild merced_sr99_lexo_ifc43_preliminary_r2_light.ifc after a change to r2, even when the user does not say 'lighter'."
---

# Making an IFC file lighter

v0.1, 1 December 2026

A student opens the corridor model on a laptop. A file that takes 12 s to open and fills 825 MB of memory stops the lesson; a file that opens in 5 s does not. This skill makes a light copy for viewing. The source file stays the file for edits.

## The rules that hold for every step

- Edit the file as text statements. Do not open and save it through ifcopenshell or another IFC library: such a save rewrites every line, and git then sends the whole file (`AGENTS.md`, section "Changing a file in this repository"). The scripts below write every statement they do not change byte for byte.
- Keep every element, GlobalId, building, storey and property set. A light copy that drops an element misleads a student who looks for it. Removing elements is the author's decision, not the agent's.
- Measure before proposing a cut, and give the author each option with what it saves and what the student loses. Build only after the author decides.
- Push a light copy as a new branch and a pull request, with the dry run first, as `AGENTS.md` says.

## Step 1. Measure where the bytes are

```
python -I .claude/skills/ifc-lighter/scripts/measure.py FILE.ifc 20
```

It prints the bytes by entity class, by building and by element, and lists the large face sets of the heaviest elements with their entity numbers. In a Lexocad export the bytes are mostly in triangle meshes, because Lexocad writes each triangle as its own IfcIndexedPolygonalFace line. In `merced_sr99_lexo_ifc43_preliminary_r2.ifc` (30.7 MB), those lines were 18.2 MB, and one element, the tree ec.iv (#20331, building Hawk_Buffer, storey Tree), was 18.4 MB: 234,576 triangles. Removing whole buildings saves little there: the building Site is 0.2 MB and Bridge Bear Creek 0.1 MB.

## Step 2. Choose the cuts, in this order

| Cut | Script | Saved on r2 | What the student loses |
|---|---|---|---|
| Write each all-triangle IfcPolygonalFaceSet as one IfcTriangulatedFaceSet | `triangulate.py` | 14.4 MB | Nothing: same coordinates, same triangles, same entity number for the face set |
| Round coordinates to 0.1 mm | `round_coords.py` | 2.1 MB | Nothing visible. Rounding to 1 mm saved only 0.2 MB more on the light copy and collapsed 76 triangles of the hawk, so keep 0.1 mm |
| Reduce one heavy mesh, such as a tree, by vertex clustering | `decimate_mesh.py` | 17.6 MB for the tree at 10,000 triangles | Detail: the tree kept its 16.82 m height, its crown is about 0.2 m narrower on each side, and its leaves are sparser. Its quantities, such as GrossSurfaceArea, still read the full tree's values |

The lossless cut comes first because it costs nothing. Reduce a mesh only when one element holds a large share of the file and its detail does not matter for the lesson; show the author a side view of the mesh before and after.

## Step 3. Build the light copy

Run the cuts the author chose, each from the output of the last. For the MER99 light copy:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py merced_sr99_lexo_ifc43_preliminary_r2.ifc a.ifc 20335 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc merced_sr99_lexo_ifc43_preliminary_r2_light.ifc
```

`decimate_mesh.py` takes the entity number of the IfcPolygonalFaceSet, from step 1 (#20335 is the tree's face set in r2), and refuses a face set whose faces are not all triangles or whose points or faces another entity uses. Entity numbers change after a new Lexocad export, so take them from step 1 each time. On 1 December 2026 these three commands rebuilt, byte for byte, the 6.8 MB light copy that was tested in Lexocad. Delete `a.ifc` and `b.ifc` afterward.

## Step 4. Check the light copy

```
python -I .claude/skills/ifc-lighter/scripts/check.py SOURCE.ifc LIGHT.ifc
```

The light copy passes when it has no references to missing entities, has lost no GlobalId and no class, and has gained only IFCTRIANGULATEDFACESET. Then open it in a viewer and time it against the source. The MER99 light copy measured 6.8 MB and 67,395 entities, from 30.7 MB and 399,344; in the cadwork BIM Viewer 31 on an i7-1165G7 laptop it opened in 4.2 s to 5.2 s, where r2 opened in 12.0 s and 12.4 s.

## What a save from Lexocad does

Tell the author that a light copy stays light only until it is saved again from Lexocad. On 1 December 2026 the 6.8 MB copy, opened in Lexocad 31.0.50081 and exported with the IFC4.3 option, came out at 18.3 MB. Lexocad wrote most meshes as faceted shells (IfcFace), split Carls_hawks into two elements, wrote new type objects, and lost G28-01 (Bridge_2026, storey Median). So a student's own export is not a light copy, and an export is not a way to make one.

## Scripts

All in `scripts/`, all text statements, none changes its input file:

- `measure.py FILE.ifc [N]`: where the bytes are.
- `triangulate.py IN.ifc OUT.ifc`: the lossless rewrite to IfcTriangulatedFaceSet.
- `round_coords.py IN.ifc OUT.ifc [DECIMALS]`: rounds IfcCartesianPoint and point-list coordinates; 4 decimals is 0.1 mm in a file in metres.
- `decimate_mesh.py IN.ifc OUT.ifc FACESET TARGET`: reduces one triangle face set to about TARGET triangles. It needs numpy.
- `check.py SOURCE.ifc LIGHT.ifc`: missing references, GlobalIds and classes.
