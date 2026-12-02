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

### Names of ramp 1 by AROW, 1 December 2026

The skill `arow` gave these names to the elements of ramp 1. The Name holds the Object, the old name stays in Tag, and the storey holds the Work area. In r2 on main the elements still carry their old Names (checked on 1 December 2026).

| Element | Old Name | Name | Tag | Building / storey |
|---|---|---|---|---|
| #388978 | G38-01 | Traffic lane | G38-01 | Embankment 1950 / Ramp 1 |
| #389860 | G46-01 | Shoulder | G46-01 | Embankment 1950 / Ramp 1 |
| #390279 | G44-01 | Side slope | G44-01 | Embankment 1950 / Ramp 1 |
| #389510 | 2009 NB to ramp 1 lower | Drainage ditch | 2009 NB to ramp 1 lower | Embankment 1950 / Ramp 1 |
| #393069 | 2009 NB to ramp 1 | Gore slope | 2009 NB to ramp 1 | Embankment 1950 / Northbound embank <unused> |

Before this, an agent took the drainage ditch for the lane, because the lane was named only G38-01, the ditch's name said "ramp 1", and all four shared one IFC class and one component. Lexocad exports the component as the IFC ObjectType: r2 shows ObjectType "New component 5350" on these elements. Their component and their ObjectType are left as they were. The storey of the gore slope, "Northbound embank <unused>", names a use and not a place, so it is not a Work area (rule 4 of the skill `arow`); that is open.

### Names of the RW3 gore haul road by AROW, 1 December 2026

In merced.lxz the haul road's elements are "Haul road pavement" (IfcPavement), "Haul road cut" (IfcEarthworksCut) and "Haul road fill" (IfcEarthworksFill), in IfcRoad "Haul road RW3 gore" / IfcRoadPart "Haul road RW3 gore, construction access". The terrain they cut is "Existing ground", an IfcGeographicElement of predefined type TERRAIN, in Embankment 1950 / Northbound embank w/ excavation; it was "SR 99 NB terrain", an IfcEarthworksFill, until the class change gave it a new GlobalId. "Existing ground, context" is the separate 1,504 x 1,504 m context mesh.

### Names in Lexocad

The model is the Lexocad file merced.lxz. In Lexocad:

- Name: `e.setUserName(Base.String(name))`. Tag: `e.setTag(text)`.
- Class: `elem.convertToIfcType(name)` returns a new element (skill `ifc-element-naming`), so check that the GlobalId and the containment survive, or set Name and ObjectType only.
- Do not change the component to name an element. If a component must change for another reason: `lx.setNewComponentByColorAndName(colour, Base.String(name), e)` finds the component by its cadwork colour, so a colour already in use puts the element on that component; and `e.getComponentType().setName(name)` renames a shared component for every element on it.
- Each run is one transaction and can be undone in one step. Save only when the author asks.
- To replace an element's geometry and keep its GlobalId, as for the haul road's pavement, cut, fill and terrain (skill `haul-road`, record in [`rw3_haul_road/`](rw3_haul_road/README.md)): `e.setGeometry` of a new `lx.FacetedBrep`. In merced.lxz the road is the IfcRoad "Haul road RW3 gore".
- While a design is still being fixed, overwrite its file: the author said "why not overwrite design 6 since your previous version was not usable and we are fixing 6 still". The Lexocad save can time out on the connector while the file is still written, so check the file on disk.

`merced_sr99_lexo_ifc43_preliminary_r2_light.ifc` is a light-weight copy of r2, for viewing. After it is opened in Lexocad and saved to IFC again, the file can be larger. That is OK.
## Light-weight copy for students' laptops

`merced_sr99_lexo_ifc43_preliminary_r2_light.ifc` is `merced_sr99_lexo_ifc43_preliminary_r2.ifc` with two changes, made on 1 December 2026 by editing text lines, with no IFC library:

- The tree ec.iv (building Hawk_Buffer, storey Tree) has 10,000 triangles instead of 234,576. Its height, 16.82 m, is kept, so the hawk still sits at its top; the crown is about 0.2 m narrower on each side and the leaves are sparser. The tree was 18.4 MB of the 30.7 MB file. A side view of the tree before and after is in [`light/tree_side_view.png`](light/tree_side_view.png). The tree's quantity GrossSurfaceArea still reads 69.46 m², the value of the full tree.
- Coordinates are rounded to 0.1 mm.

Every element, GlobalId, building, storey and property set is kept. The file is 11.4 MB, with 174,768 entities in place of 399,344. In the cadwork BIM Viewer 31 on an i7-1165G7 laptop with 32 GB, it opened in 5.9 s and 6.3 s, where r2 opened in 12.0 s and 12.4 s. It has not been opened in Lexocad.

Use r2 for edits; the light copy is for viewing. After a change to r2, rebuild the light copy with the skill `ifc-lighter`: `python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py merced_sr99_lexo_ifc43_preliminary_r2.ifc a.ifc 20335 10000`, then `python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc merced_sr99_lexo_ifc43_preliminary_r2_light.ifc 4`. #20335 is the tree's face set in r2, so check it after a new Lexocad export. Delete `a.ifc` afterward.

## RW3 wall forms

`merced_sr99_lexo_ifc43_rw3_wall_forms.ifc` holds the wall forms (falsework) for one stem pour of Retaining Wall 3, 14.63 m long and 8.53 m high: plywood panels on studs and double walers, form ties, strongbacks and timber kickers, 1,161 components in the frame of `merced_sr99_lexo_ifc43_preliminary_r2.ifc`. The structural check and two figures are in [`rw3_wall_forms/`](rw3_wall_forms/README.md). It is a preliminary design for teaching, not checked or sealed by a registered engineer.

The skill `caltrans-wall-spec` in `.claude/skills/` holds the spec of these forms with its sources and the scripts. The design values of these forms are in [`rw3_wall_forms/project.json`](rw3_wall_forms/project.json). One command rebuilds the file, the check and the figures: `python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py --project rw3_wall_forms/project.json`.
