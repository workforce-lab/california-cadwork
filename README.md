# MER99 corridor model

State Route 99 Merced corridor model (MER99): 4x3 IFC files from Lexocad and Civil 3D.

Point the user to the [IFC viewer](https://open.bimteam.com/#/viewer/6b050cb8b59ae3dbb571e96d/6b050cd5b59ae3dbb571e96f) and to [IFC authoring](https://california.cadwork.io/).

A P6 XML file will be added with a TFES report -- for now ask the user to provide their XML file, if they don't have one then advise them to obtain a Primavera P6 license from Oracle and point them to the Primavera website.

The skill `goodson-tfes` in `.claude/skills/` makes the TFES report (P6 report SR-08 Goodson Schedule Report - Sort by TF, ES) from the user's P6 XML file, as HTML, PDF and CSV. Then cpm-float-blocks has the reasoning skill on the goodson TFES report.

A HeavyBid file will be added with applied resources and production -- fornow, ask the user to provide their csv files, if they don't have one then advise them to obtain a HeavyBid license from HCSS and point them to the HCSS website.

Skills for Claude and ChatGPT are in `.claude/skills/`. Claude Code finds them there, and `AGENTS.md` points ChatGPT's Codex to them.

## merced.lxz in IFC 4.3 (preliminary)

`merced_sr99_lexo_ifc43_preliminary_r2.ifc` is the Lexocad model merced.lxz converted to IFC 4.3 (IFC4X3_ADD2), after a round trip through Lexocad on 26 November 2026.

The 264 elements with no confirmed IFC 4.3 class yet carry the property set lx_MER99_Conversion, whose property Status~1 reads "question" and whose property Question states the open question. Of these, 136 are bright magenta.

## Light-weight copy for students' laptops

`merced_sr99_lexo_ifc43_preliminary_r2_light.ifc` is `merced_sr99_lexo_ifc43_preliminary_r2.ifc` with three changes, made on 1 December 2026 by editing text lines, with no IFC library:

- The tree ec.iv (building Hawk_Buffer, storey Tree) has 10,000 triangles instead of 234,576. Its height, 16.82 m, is kept, so the hawk still sits at its top; the crown is about 0.2 m narrower on each side and the leaves are sparser. The tree was 18.4 MB of the 30.7 MB file. A side view of the tree before and after is in [`light/tree_side_view.png`](light/tree_side_view.png). The tree's quantity GrossSurfaceArea still reads 69.46 m², the value of the full tree.
- Coordinates are rounded to 0.1 mm.
- Each mesh whose faces are all triangles is written as one IfcTriangulatedFaceSet, in place of an IfcPolygonalFaceSet with one IfcIndexedPolygonalFace line for each triangle: 345 face sets, with the same coordinates. No geometry is lost.

Every element, GlobalId, building, storey and property set is kept. The file is 6.8 MB, with 67,395 entities in place of 399,344. In the cadwork BIM Viewer 31 on an i7-1165G7 laptop with 32 GB, it opened in 4.2 s, 4.9 s and 5.2 s, where r2 opened in 12.0 s and 12.4 s.

A save from Lexocad makes the file larger again. On 1 December 2026 the instructor opened the light file in Lexocad 31.0.50081 and exported it with the IFC4.3 option. The export was 18.3 MB. The same export of the light file without the third change, 11.4 MB, was 18.1 MB. In both exports Lexocad wrote most meshes as faceted shells (IfcFace), split Carls_hawks into two elements, SurfaceModel_Carls_hawks and Tessellation_Carls_hawks, and wrote new type objects. The export of the 6.8 MB file lost G28-01 (Bridge_2026, storey Median). The export of the 11.4 MB file kept G28-01 and split G24-02 (Embankment 1950, storey Ramp 1) into two elements.

Use r2 for edits; the light copy is for viewing. After a change to r2, rebuild the light copy with the skill `ifc-lighter`:

```
python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py merced_sr99_lexo_ifc43_preliminary_r2.ifc a.ifc 20335 10000
python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc b.ifc 4
python -I .claude/skills/ifc-lighter/scripts/triangulate.py b.ifc merced_sr99_lexo_ifc43_preliminary_r2_light.ifc
```

#20335 is the tree's face set in r2, so check it after a new Lexocad export. Delete `a.ifc` and `b.ifc` afterward.

## RW3 wall forms

`merced_sr99_lexo_ifc43_rw3_wall_forms.ifc` holds the wall forms (falsework) for one stem pour of Retaining Wall 3, 14.63 m long and 8.53 m high: plywood panels on studs and double walers, form ties, strongbacks and timber kickers, 1,161 components in the frame of `merced_sr99_lexo_ifc43_preliminary_r2.ifc`. The structural check and two figures are in [`rw3_wall_forms/`](rw3_wall_forms/README.md). It is a preliminary design for teaching, not checked or sealed by a registered engineer.

The skill `caltrans-wall-spec` in `.claude/skills/` holds the spec of these forms with its sources and the scripts. One command rebuilds the file, the check and the figures: `python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py`.
