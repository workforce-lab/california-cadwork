# MER99 corridor model

State Route 99 Merced corridor model (MER99): IFC 4.3 files from Lexocad and Civil 3D.

Two IFC files of the model are at the root of this repository: the main model, a light version of the export of the Lexocad model that keeps every element and shape, and its lightweight version, in which a pole named "tree" with a ball named "hawk" above it stands for the hawk and the tree. The main model is the index of the repository: open it first. Its file name changes as the model is revised, so this README does not name it. The other IFC files, the Civil 3D file (do not use) and a test of timber falsework, are in [`other_ifc/`](other_ifc/). In this README, r2 is the revision of the main model of 26 November 2026, and the preliminary model is the revision before it.

This model is a level 2 plan, Constraints: the project with the constraints on how it is built, such as weather, traffic, birds and the community, added but not solved. The skill [plan-levels](.claude/skills/plan-levels/SKILL.md) in this repository gives the three levels: Bluesky, Constraints and Baseline.

Point the user to the [IFC viewer](https://open.bimteam.com/#/viewer/6b050cb8b59ae3dbb571e96d/6b050cd5b59ae3dbb571e96f) and to [IFC authoring](https://california.cadwork.io/).

A P6 XML file will be added with a TFES report -- for now ask the user to provide their XML file, if they don't have one then advise them to obtain a Primavera P6 license from Oracle and point them to the Primavera website.

The skill `goodson-tfes` in `.claude/skills/` makes the TFES report (P6 report SR-08 Goodson Schedule Report - Sort by TF, ES) from the user's P6 XML file, as HTML, PDF and CSV. Then cpm-float-blocks has the reasoning skill on the goodson TFES report.

The test data of `goodson-tfes`, `.claude/skills/goodson-tfes/tests/R99N-2_P6_SR-08.csv`, is P6's own SR-08 output for project R99N-2 (RT 99 MERCED, 161 activities), run on 28 November 2026. The script run on `R99N-2.xml` of the same day matched it on 160 of 161 activities. The one difference, S1P1R1000, was a stale float: P6 showed 110 days, its float on the "1RN … hawk" calendar it used to have, and the script gave 198 days, its float on its current "1 - Normal workweek" calendar.

A HeavyBid file will be added with applied resources and production -- fornow, ask the user to provide their csv files, if they don't have one then advise them to obtain a HeavyBid license from HCSS and point them to the HCSS website.

Skills for Claude and ChatGPT are in `.claude/skills/`. Claude Code finds them there, and `AGENTS.md` points ChatGPT's Codex to them. As `AGENTS.md` says, an agent loads the skill `working-with-a-user` first: it holds the rules for working with the user and loads the skills that keep the agent's work coherent with the user.

## Origin point of the files (skill origin-point-ifc)

The skill `origin-point-ifc` says how to read a file's origin point from its IfcMapConversion, site and reference elevations. For the IFC files of this repository, treat the origin point as sea level: in each file, z = 0 is elevation zero. Where a file carries an IfcMapConversion, as r2 and the IFC file of the RW3 wall forms do, its orthogonal height is 0; its IfcProjectedCRS is named 'WKT', gives no vertical datum, and in r2 points to a well-known text with an unknown datum (checked on 2 December 2026). So the answer to "Where is the file's origin in relation to sea level?" is "At sea level."

## The Civil 3D file, in other_ifc/ (do not use)

The skill `origin-point-ifc` says how to read a file's origin point and elevations; these are the facts of this file.

- The file is a Civil 3D 2017 export converted to IFC 4.3; the Civil 3D export is no longer in the repository. x and y are California state plane coordinates, zone 3. x, y and z are in US survey inches, and the file declares US survey inches.
- Civil 3D built the model on the origin point: in the Civil 3D export the lowest ground point was at z = 0, the file had no IfcSite, and its IfcBuilding gave zero for both reference elevations.
- On 24 November 2026 the site was raised by the file's vertical offset from the contract plans, 47.96 m (157.35 ft), so a z value read in the model is a plans elevation. The terrain now runs from about 159 to 177 ft (48 to 54 m). The geometry's own coordinates are still the Civil 3D values; only the site moved.
- Merced stands about 52 m (171 ft) above sea level (GeoNames; TopoZone, from the USGS Merced topographic map). The offset of 47.96 m is close to that 52 m because Civil 3D built the model on the origin point.
- On 24 November 2026 an agent, asked where the origin point of the Civil 3D export is in relation to sea level, answered "47.96 m above sea level", the offset from the plans; the answer is "At sea level". Asked next for the roadway's elevation above sea level, it answered from the plans, until the instructor sent it to the published elevation of about 52 m (skill `origin-point-ifc`).

## The main model

The main model is the Lexocad model of the corridor converted to IFC 4.3 (IFC4X3_ADD2). Its revision r2 was made by a round trip through Lexocad on 26 November 2026.

The 264 elements with no confirmed IFC 4.3 class yet carry the property set lx_MER99_Conversion, whose property Status~1 reads "question" and whose property Question states the open question. Of these, 136 are bright magenta.

### Origin point and the plans' ROUTE99 line

The skill `origin-point-ifc` says how to tie the plans' stations into a file's frame; these are the facts of r2.

The facts below were found on 25 November 2026 in the preliminary model, and they hold for r2: r2 keeps the same frame, with its 355 elements of faceted geometry within 1 mm of the earlier file, and it holds the same three IfcAlignment and 119 IfcReferent in the same building and storeys. In r2 the stations are in the property set lx_Pset_Stationing; Lexocad's own Pset_Stationing gives Station 0. r2 also carries an IfcMapConversion, with eastings -1,998,633.203, northings -589,448.288 and orthogonal height 0, and an IfcProjectedCRS with no name; the earlier file had none.

- The Lexocad model has no SR 99 stations and no spline: its road variants' links to a horizontal axis are empty (the instructor, 25 November 2026). The file carries the plans' ROUTE99 line as the IfcAlignment "New SR 99", in building "SR 99 alignment", storey "New SR 99", with 81 IfcReferent stations. Two more IfcAlignment, "Original SR 99 13+95.000 to 18+15.000" and "Original SR 99 27+45.000 to 30+95.000", in storey "Original SR 99", follow the ROUTE99 line where the 1950 mainline of the 1950 Lexocad model lies on it.
- In the contract plans, `Contract_Plans_Merced_Rte_99.pdf` (metric), note 6 on sheet L-1 makes the "ROUTE99" line the "99CL1" line. The line runs on a tangent N 65°19'15" W to BC 13+36.036; on curve 1, R 609.596 m, Δ 28°58'21" right, to EC 16+44.287; on a tangent N 36°20'55" W for 562.176 m; on curve 2, R 579.000 m, Δ 48°16'21" left, from 22+06.463 to 26+94.277; then N 84°37'16" W. Bridge 39-0230 runs from BB 19+62.56 to EB 21+33.06 (sheet L-3).
- RW5 stands on the southbound side, from ROUTE99 14+99.861 to 15+28.520, 16.98 to 16.99 m left, 31.798 m along its own line (sheet R-25, table R-41). RW6 and RW7 are median walls at 4.82 m right and left. RW2 begins at 21+66.75, 17.64 m left, and RW3 at 21+06.00, 17.64 m right (sheet L-3).
- The tie of the plans' stations into the file's frame takes the rotation from the RW6 and RW7 median piles (the pile midline) and the stations from the begin of RW2: a rotation of -0.69°, with station 13+00 at (1552.8, 83.4) in the file. The piles' residual is 0.59 m, and the begin of RW3 misses by 2.1 m. The file's frame is not the Civil 3D frame shifted: a fit on the columns misses by 3 to 5 m. Derive the tie again if the file is rebuilt. The scripts that made it are not in the repository.
- In the Civil 3D file, the corridor stations are in feet, such as "70+25.00'", on baseline 99CL1, and the median corridor gives centre-line points only from 21+41 to 29+40 m.
- The 1950 model, the 1950 Lexocad model (building "0 1950"), has no mainline between about 18+25 and 27+45.

### Names of ramp 1 by AROW, 1 December 2026

The skill `arow`, now part of `ifc-element-naming`, gave these names to the elements of ramp 1. The Name holds the Object, the old name stays in Tag, and the storey holds the Work area. In r2 on main the elements still carry their old Names (checked on 1 December 2026).

| Element | Old Name | Name | Tag | Building / storey |
|---|---|---|---|---|
| #388978 | G38-01 | Traffic lane | G38-01 | Embankment 1950 / Ramp 1 |
| #389860 | G46-01 | Shoulder | G46-01 | Embankment 1950 / Ramp 1 |
| #390279 | G44-01 | Side slope | G44-01 | Embankment 1950 / Ramp 1 |
| #389510 | 2009 NB to ramp 1 lower | Drainage ditch | 2009 NB to ramp 1 lower | Embankment 1950 / Ramp 1 |
| #393069 | 2009 NB to ramp 1 | Gore slope | 2009 NB to ramp 1 | Embankment 1950 / Northbound embank <unused> |

Before this, an agent took the drainage ditch for the lane, because the lane was named only G38-01, the ditch's name said "ramp 1", and all four shared one IFC class and one component. Lexocad exports the component as the IFC ObjectType: r2 shows ObjectType "New component 5350" on these elements. Their component and their ObjectType are left as they were. The storey of the gore slope, "Northbound embank <unused>", names a use and not a place, so it is not a Work area (rule 4 of the skill `ifc-element-naming`); that is open.

### Names of the RW3 gore haul road by AROW, 1 and 2 December 2026

In the Lexocad model, the haul road is the IfcBuilding "Haul road RW3 gore" under Site (1), with three storeys: "embank" holds "Haul road fill" (IfcEarthworksFill), "surface" holds "Haul road pavement" (IfcPavement), and "aggregate base" holds the 41 IfcCourse "Aggregate base course 4.3 m x 0.30 m, segment". "Haul road cut" (IfcEarthworksCut) is in Embankment 1950 / Northbound embank cut 2. The author set these storeys on 2 December 2026. Until that day the road was in IfcRoad "Haul road RW3 gore" / IfcRoadPart "Haul road RW3 gore, construction access", which the IFC Structure pane of Lexocad 31 did not show. The terrain they cut is "Existing ground", an IfcGeographicElement of predefined type TERRAIN, in Embankment 1950 / Northbound embank w/ excavation; it was "SR 99 NB terrain", an IfcEarthworksFill, until the class change gave it a new GlobalId. "Existing ground, context" is the separate 1,504 x 1,504 m context mesh.

### Names of the 1950 mainline by AROW, 2 December 2026

On the 1950 mainline and its bridges, the elements named "Sidewalk" were the roadways, and the elements named "Side slope" beside them were the shoulders; an earlier agent had taken the source names literally. On 2 December 2026 they became IfcPavement "Roadway" and IfcPavement "Shoulder" (pull request 55). r2 on main has no element named "Roadway" or "Shoulder".

A case of finding an element (skill `working-with-a-bimster`) was in the Lexocad model on 1 December 2026 (pull request 41). The author's screenshot showed IfcPavement "Sidewalk" in Site (1) / Mainline SR 99 / Mainline SR 99 1950. The agent took IfcCivilElement "G30-01" in Embankment 1950 / Northbound embank \<unused\> for the missing lane. The lane was IfcPavement "Sidewalk" with IfcEarthworksFill "Side slope" in Site (1) / Mainline SR 99 / Mainline SR 99 2026.

### working-with-a-bimster

The skill `working-with-a-bimster` gives the form of a figure post; this is the post of this model that set that form, on 2 December 2026:

```
**Fig. 2:** G03-18 (#310235), and the other 11 boxes of G03
- A: none set; it belongs in the P6 schedule, which is not open
- R: none set; it belongs in the estimate, which is not open
- O: Falsework, envelope; IfcCivilElement
- W: Bridge_2026 / Falsework / Northbound, Southbound and Median
```

### Wall-form buildings of RW3, 1 December 2026

The skill `caltrans-wall-spec`, section on the IFC spatial structure of the forms, gives the method; these are the buildings and counts of RW3, made in the Lexocad model.

- The author asked: "those go up at different times and need to be on different IFC builings under the RW3 IFC site", and "the kickers that are within 12 feet of the lane, as we already designed".
- Under Site (1), which holds "Retaining Wall 3 NB east": the building "Wall forms RW3 NB east, inner form (back face, heel side)", with the six storeys, and the building "Wall forms RW3 NB east, outer form (front face, exposed)", with the same six storeys and a seventh, "Kickers within 12 ft of lane G38-01". The skill's split command named the site "Site (5)", where its structure named "Site (1)"; both names are given here as the skill gave them.
- The front face line was `rw3_full_builder/face.npy` in the Lexocad lab folder; a copy is `records/rw3_haul_road/face.npy` in this repository. The stem mid-line is 0.19 to 0.24 m behind the front face.
- The split gave 13,701 elements in the inner form and 21,113 in the outer form (Lexocad transaction 69). The corbel parts, the heel blocks and the K-rail thrust rails all fall in the inner form; the stakes all fall in the outer form.
- For lane G38-01 (#388978) the kicker selection gave 142 of 3,832 kicker parts, all in the outer form, s 373.3 to 417.3 m, the nearest 1.33 m from the lane: 66 stakes, 32 kicker pads, 29 kickers 6x6 and 15 lacing pieces (Lexocad transaction 72). No kicker reached the lane or the K-rail, and the haul road clears every kicker foot by 1.2 m.
- Both scripts were checked on 1 December 2026: each gave exactly the sets that transactions 69 and 72 used.

### Viewer tests and the round trip through Lexocad, 24 to 26 November 2026

The skill `ifc-layer-structure-type` gives what the tests found; these are the files and the counts of this model. The tests and measurements in that skill were made on the files of this model, from 24 to 26 November 2026.

- On 24 November 2026 the instructor opened the files of the skill's table "The tests" in the viewer and turned off IFC Layer lights.
- On 25 November 2026 the facts of the skill's section "Lexocad's IFC import and the round trip" were found: the SuperBloc import, the test of OpenLxCmd.CmdConvertSuperblocToLexocadElements on the saved .lxz, the buildings, storeys and GlobalIds set by script and exported as IFC4, and the values of setIfcVersion tried. That day, in a hidden Lexocad, an import of the preliminary model, then a 13.6 MB file, with IFC_Importer did not finish within the time limit of the MCP tool run_cad_script_headless.
- The facts of the skill's section "What Lexocad's IFC 4.3 export does in a round trip" were measured on 26 November 2026, on the preliminary model opened from the viewer in Lexocad 31.0.50081 and exported again as IFC 4.3 (r2, below), against the file before the round trip.

- The IFC Structure panel of the cadwork BIM Viewer did not list the IfcRoad and the two IfcBridge of the mapped IFC 4.3 test file made from the Civil 3D export.
- The layers of the C3D file are the 56 layers that Civil 3D wrote into its export. The conversion to IFC 4.3 carried them over, and they stay as the record of the Civil 3D layers.
- The files of the IFC Layer tests of 24 November 2026: the mapped IFC 4.3 test file and the C3D files made from it; the preliminary model; and Lexocad 31's IFC4.3 export of a copy of the Lexocad model, which has no IFC layer.
- That Lexocad export put every element into "Storey 1" of "Building 1", so the 13 buildings and 18 storeys of the preliminary model came from the conversion, not from Lexocad.
- On 24 November 2026 the instructor had a copy of the export made without Layer 2d.
- On 25 November 2026 the instructor imported main's preliminary model into a new document in the Lexocad window. The import made one SuperBloc and kept none of the file's 2,203 GlobalIds, and its export was 6,620 bytes.
- A file rebuilt from a Lexocad export of this model loses: the IFC 4.3 classes with the MER99_Conversion property sets, the spatial structure, the SR 99 alignment (skill origin-point-ifc), the K-rail (skill k-rail), the tree ec.iv with the hawk Carls_hawks, and the deletion of the 99 square trees of the layer "2009 tree" in the Lexocad model (pull request #16).
- On 26 November 2026 the instructor opened the preliminary model from the viewer with File > Start Lexocad ..., and Lexocad's IFC Structure panel listed the buildings and storeys, such as the building Hawk_Buffer with the storeys Bird, Hawk_zone and Tree. The export of that document from Lexocad 31.0.50081 is r2, which replaced the preliminary file that day (pull requests #19, #20 and #21). Against the file it replaced:
  - The element merced.ivx went from IfcGeographicElement to IfcBuildingElementProxy.
  - The export wrote 17 buildings with 57 storeys, and the empty site and building Layer 2d.
  - The property sets became lx_MER99_Conversion, lx_Pset_Stationing, lx_K-rail and the like. LexocadBuilding, LexocadStorey, LexocadType, ReviewGroup and Status~1 became IfcPropertyEnumeratedValue, and the double quotes in 61 values of Question became spaces. Lexocad's own Pset_Stationing gives Station 0 for all 119 referents.
  - The 355 elements with faceted geometry kept their place within 1 mm, and the 204 K-rail sections kept their place.
  - The IfcMapConversion has eastings -1,998,633.203 and northings -589,448.288.
  - 138 elements are bright magenta, where the file it replaced had 288.
  - The 25 elements of the file it replaced that are not in r2 were not in the Lexocad document either.

### K-rail in r2

The skill `k-rail` gives the facts of K-rail and the way it is modelled; these are the K-rail elements of this model.

Facts measured on 26 November 2026 in r2:

- The round trip through Lexocad kept all 204 sections, each at its place, and the four elements kept their GlobalIds, so r2 needs no new K-rail. The elements are #300068 (103 sections), #303081 (98), #305944 (2) and #306023 (1), which were #92822, #288181, #287948 and #125987 in the preliminary model.
- Three bodies are still mapped representations. The body of #306023, a single section, became one IfcExtrudedAreaSolid.
- The IfcWallType K-rail still types the four elements, but it holds neither its property set nor its representation map. Each element carries the facts in the property set lx_K-rail instead.
- The four elements are in building "Mainline SR 99", storey "Traffic control".
- The elements that lie over the K-rail's top, named below, are now in other storeys: G16-02, G03-04, G11-03 and G13-01 in storey "Mainline SR 99 2026"; G39-01 and G40-01 in building "Embankment 2026", storeys "Southbound" and "Northbound"; and G03-16 in building "Bridge_2026", storey "Median" under storey "Falsework".

Facts measured on 25 November 2026 in the preliminary model:

- The file held four elements named "barrier type K", in two lines. In each line a box 10.56 m long meets a curved run end to end, with a gap of 0.09 m between them. One line is 636.98 m long and takes 104 sections, one in the box #125987 and 103 in the run #92822; each of its ends moves 1.524 m, the most that step 2 of the skill's laying allows. The other is 610.42 m long and takes 100 sections, 2 in #287948 and 98 in #288181.
- The K-rail was laid with `python -I .claude/skills/k-rail/scripts/lay_k_rail.py PRELIMINARY.ifc --line 125987,92822 --line 287948,288181`, in pull request #15. The edit replaced 4 lines and added 1,262. A file rebuilt from a new Lexocad export needs the K-rail again: check that the four numbers still name the four elements "barrier type K", then run the same command. On 2 December 2026 the command, run from the root on a copy of the preliminary model as it stood after pull request #11, as PRELIMINARY.ifc, gave the same sections and the same counts of lines.
- The 204 sections have no colour. The name "barrier type K test edit", which pull request #11 gave one element as a test, is gone.
- The K-rail runs 4 to 7 m either side of the plans' ROUTE99 line, from station 21+31 to 27+55, in building "Retaining Wall 6 and 7 M", storey "Retaining wall".
- At 109 of the 204 sections, other elements lie over the K-rail's top: elements of building "Mainline SR 99" (G16-02, G03-04, G11-03, G13-01, G39-01, G40-01) and of building "Bridge" (two deck slabs, G03-16), from 21+31 to 22+39 and from 24+48 to 26+75. So when the K-rail does not show in a viewer, look first at those two stretches.
- No cadwork page found says whether the cadwork BIM Viewer draws mapped representations.

### Names in Lexocad

The main model is exported from the Lexocad model. In Lexocad:

- Name: `e.setUserName(Base.String(name))`. Tag: `e.setTag(text)`.
- Class: `elem.convertToIfcType(name)` returns a new element (skill `ifc-element-naming`), so check that the GlobalId and the containment survive, or set Name and ObjectType only. The removed element keeps the old GlobalId, so `setGlobalId` on the new element fails: give the removed element a new GlobalId first, with `old.setGlobalId(Base.GlobalId_createGlobalId())`, then set the old GlobalId on the new element (skill `working-with-a-bimster`). On 2 December 2026 this kept the GlobalIds of 17 converted elements of the MER99 design.
- Do not change the component to name an element. If a component must change for another reason: `lx.setNewComponentByColorAndName(colour, Base.String(name), e)` finds the component by its cadwork colour, so a colour already in use puts the element on that component; and `e.getComponentType().setName(name)` renames a shared component for every element on it.
- To split wall forms into buildings (skill `caltrans-wall-spec`): `e.getBoundingBox()` is in the element's own coordinates, so take the world centre from `e.getGlobalPlacement()` applied to the box's centre. Create a building with `lx.Building.createIn(doc)`, `setUserName(Base.String(name))` and `site.addBuilding(b)`, its storeys with `lx.BuildingStorey.createIn(doc)` and `b.addBuildingStorey(st)`, and move elements with `st.addElements(lx.vector_Element(els))`, looking each up by `e.getGlobalId().toString().c_str()`. The export of the form elements of RW3, read only:

  ```python
  import OpenLxApp as lx, json, os, tempfile
  doc = lx.Application.getInstance().getActiveDocument()
  nm = lambda o: o.getUserName().c_str()
  out = []
  for e in doc.getElements():
      st = e.getSpatialStructure()
      if st is None: continue
      b = st.getAggregatedObject()
      if b is None or not nm(b).startswith('Wall forms Retaining Wall 3'): continue
      bb = e.getBoundingBox(); a = e.getGlobalPlacement(); o = a.location(); X = a.xDirection(); Z = a.direction()
      Y = (Z.y()*X.z()-Z.z()*X.y(), Z.z()*X.x()-Z.x()*X.z(), Z.x()*X.y()-Z.y()*X.x())
      c = [(bb.GetXmin()+bb.GetXmax())/2, (bb.GetYmin()+bb.GetYmax())/2, (bb.GetZmin()+bb.GetZmax())/2]
      w = [o.x()+c[0]*X.x()+c[1]*Y[0]+c[2]*Z.x(), o.y()+c[0]*X.y()+c[1]*Y[1]+c[2]*Z.y(), o.z()+c[0]*X.z()+c[1]*Y[2]+c[2]*Z.z()]
      out.append([e.getGlobalId().toString().c_str(), nm(e), nm(st), nm(b.getAggregatedObject()), w, nm(b)])
  json.dump(out, open(os.path.join(tempfile.gettempdir(), 'forms_index.json'), 'w'))
  ```
- Each run is one transaction and can be undone in one step. Save the model file when a change is done and read back, and tell the other chats that have it open (skill `working-with-a-bimster`).
- To replace an element's geometry and keep its GlobalId, as for the haul road's pavement, cut, fill and terrain (skill `haul-road`, record in [`records/rw3_haul_road/`](records/rw3_haul_road/README.md)): `e.setGeometry` of a new `lx.FacetedBrep`. In the Lexocad model the road is the IfcBuilding "Haul road RW3 gore".
- Save into the current design file of the Lexocad model; do not save a new design file (the author, 2 December 2026). The Lexocad save can time out on the connector while the file is still written, so check the file on disk.
- To build a K-rail end (skill `k-rail`, record in [`records/rw3_krail/`](records/rw3_krail/README.md)): build each end in one run, so that one undo takes it back (skill lexocad-mcp). Move existing sections with `setLocalPlacement` to keep their GlobalIds; add sections with `copy()` of a neighbouring section. Model the crash cushion as an `lx.ImpactProtectionDevice` with a box `lx.FacetedBrep` of its envelope, and a pad as an `lx.EarthworksFill`. Lexocad 31's road library, `BuildingBlocks/12` in the Lexocad install folder, has no crash cushion (checked 1 December 2026).
- To colour K-rail sections by lane width (skill `k-rail`): export the sections, run `lane_width_tiers.py`, then colour them from its output in one run, so that one undo removes the colours. Read one coloured section back with `e.getDiffuseColor()`.

  ```python
  import OpenLxApp as lx, Base, json, os, tempfile
  doc = lx.Application.getInstance().getActiveDocument()
  # export: name, start, end of each section whose name starts with PREFIX
  PREFIX = 'K-rail NB shoulder RW3'
  out = []
  for e in doc.getElements():
      n = e.getUserName().c_str()
      if n.startswith(PREFIX):
          a = e.getGlobalPlacement(); o = a.location(); z = a.direction()
          out.append([n, [o.x(), o.y(), o.z()], [o.x() + 6.045 * z.x(), o.y() + 6.045 * z.y(), o.z() + 6.045 * z.z()]])
  json.dump(out, open(os.path.join(tempfile.gettempdir(), 'krail_sections.json'), 'w'))
  ```

  ```python
  import OpenLxApp as lx, Base, json, os, tempfile
  doc = lx.Application.getInstance().getActiveDocument()
  T = {o['name']: o['rgb'] for o in json.load(open(os.path.join(tempfile.gettempdir(), 'krail_tiers.json')))}
  for e in doc.getElements():
      rgb = T.get(e.getUserName().c_str())
      if rgb: e.setDiffuseColor(Base.Color(*rgb))
  doc.recompute()
  ```
- To read an element's Object and Work area (skill `working-with-a-bimster`):
  - `Base.StringTool.toStlString` turns a Base.String, such as a name, into text.
  - Work area of an element: `e.getSpatialStructure()` gives the storey; `doc.getBuildings()` and `b.getBuildingStoreys()` give the building of that storey; `doc.getSites()` and `site.getBuildings()` give the site.
  - Object: `e.getIfcType()` and `e.getUserName()`.
  - `e.getBoundingBox()` is in the geometry's own frame; `Topo.ShapeTool.getBoundingBox(e.getShape())` is in world coordinates.

The light copy of the main model is for viewing. A file saved from Lexocad again can be larger and is no longer a light copy; rebuild the light copy with the skill `ifc-lighter`, as [`records/light/README.md`](records/light/README.md) says.

## Bridge barrier

The skill `k-rail` covers temporary barrier, including K-rail that stands on a bridge deck. A bridge barrier is not K-rail: it is the permanent barrier of a bridge, a vehicular barrier railing, whose primary function is "to retain and redirect errant vehicles" (Highway Design Manual, Chapter 200, Index 208.10(1)(a), page 200-42). For general use next to traffic, Chapter 200 lists concrete barriers such as Type 836 and Type 842, TL-4 systems that satisfy MASH 2016 (Index 208.10(3)(a), page 200-43).

- Put a bridge barrier on every deck edge that a vehicle can drive off. Where the two directions of a divided highway cross on two decks that stand apart over an open median, each deck takes a bridge barrier on both edges, the median edge included.
- Chapter 200 says that a bridge median 36 ft wide or less on a multilane divided highway should be decked (Index 208.3, page 200-41). An open median narrower than that, on an existing bridge, is a condition to model, not a design to copy.
- Where the bridge's own barrier is not in the model, add a generic, permanent barrier along the deck edge as a simplified envelope with as few points as will show it. Name it as simplified and not a detail of the bridge, and put it in the spatial structure of its bridge, such as a storey of the bridge's building.
- A temporary barrier on a bridge deck is not the bridge barrier, and no temporary barrier is reported as one. Before reporting the barriers on a bridge, check that each deck edge a vehicle can drive off has a permanent bridge barrier.
- The ends of a bridge barrier need a treatment of their own. No source read so far gives the rule. The Traffic Safety Systems Manual treats the ends of bridge railings under structure approaches; read that part before designing the end of a bridge barrier, and add the rule here with its page.

Sources:

- Caltrans. Highway Design Manual, Chapter 200, edition of July 2, 2018 with the changes of March 20, 2020, Index 208.3 and Index 208.10. Read in its text on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0200-032020.pdf. The current Chapter 200, of September 29, 2023 (chp0200-092923-a11y.pdf), was not read; its manual change transmittal shows that it added MASH 2016 bridge rails and deleted Concrete Barrier Type 80 and Type 80SW.
- Caltrans. Traffic Safety Systems Manual, April 2025. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/safety-devices/20250404-tssm-a11y.pdf

## Light-weight copy for students' laptops

The light copy of r2 was r2 with two changes, made on 1 December 2026 by editing text lines, with no IFC library:

- The tree ec.iv (building Hawk_Buffer, storey Tree) has 10,000 triangles instead of 234,576. Its height, 16.82 m, is kept, so the hawk still sits at its top; the crown is about 0.2 m narrower on each side and the leaves are sparser. The tree was 18.4 MB of the 30.7 MB file. A side view of the tree before and after is in [`records/light/tree_side_view.png`](records/light/tree_side_view.png). The tree's quantity GrossSurfaceArea still reads 69.46 m², the value of the full tree.
- Coordinates are rounded to 0.1 mm.

Every element, GlobalId, building, storey and property set is kept. The file is 11.4 MB, with 174,768 entities in place of 399,344. In the cadwork BIM Viewer 31 on an i7-1165G7 laptop with 32 GB, it opened in 5.9 s and 6.3 s, where r2 opened in 12.0 s and 12.4 s. It has not been opened in Lexocad.

Use r2 for edits; the light copy is for viewing. After a change to r2, rebuild the light copy with the skill `ifc-lighter`: `python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py MAIN.ifc a.ifc 20335 10000`, then `python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc LIGHT.ifc 4`, where MAIN.ifc is the main model and LIGHT.ifc its light copy. #20335 is the tree's face set in r2, so check it after a new Lexocad export. Delete `a.ifc` afterward.

## RW3 wall forms

The IFC file of the RW3 wall forms holds the wall forms (falsework) for one stem pour of Retaining Wall 3, 14.63 m long and 8.53 m high: plywood panels on studs and double walers, form ties, strongbacks and timber kickers, 1,161 components in the frame of r2. The structural check and two figures are in [`records/rw3_wall_forms/`](records/rw3_wall_forms/README.md). It is a preliminary design for teaching, not checked or sealed by a registered engineer.

The skill `caltrans-wall-spec` in `.claude/skills/` holds the spec of these forms with its sources and the scripts. The design values of these forms are in [`records/rw3_wall_forms/project.json`](records/rw3_wall_forms/project.json). One command rebuilds the file, the check and the figures: `python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py --project records/rw3_wall_forms/project.json`.

The project file of RW3 does not set the placing values `p_design`, `Cc`, `T_c` and `R`, so the design takes them from `TYPICAL` in the skill's `scripts/design.py`: a design pressure of 62 kPa, Cc 1.2, concrete at 15 deg C, placed at 1.2 m/h. These defaults are the values of the RW3 design, as its design note gives them.
