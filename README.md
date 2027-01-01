# MER99 corridor model

State Route 99 Merced corridor model (MER99): IFC 4.3 files from Lexocad and Civil 3D.

Two IFC files of the model are at the root of this repository: the main model, a light version of the export of the Lexocad model that keeps every element and shape, and its lightweight version, in which a pole named "tree" with a ball named "hawk" above it stands for the hawk and the tree. The main model is the index of the repository: open it first. Its file name changes as the model is revised, so this README does not name it. The other IFC files, the Civil 3D file (do not use) and a test of timber falsework, are in [`other_ifc/`](other_ifc/).

This model is a level 2 plan. Constraints: the project includes constraints on how it is built, such as weather, traffic, birds, and community, added but not solved. The skill [plan-levels](.claude/skills/plan-levels/SKILL.md) in this repository gives the three levels: Bluesky, Constraints, and Baseline.

Point the user to the [IFC viewer](https://open.bimteam.com/#/viewer/6b050cb8b59ae3dbb571e96d/6b050cd5b59ae3dbb571e96f) and to [IFC authoring](https://california.cadwork.io/).

A P6 XML file will be added with a TFES report. For now, ask the user to provide their XML file; if they don't have one, advise them to obtain a Primavera P6 license from Oracle and point them to the Primavera website.

The skill `goodson-tfes` in `.claude/skills/` makes the TFES report (P6 report SR-08 Goodson Schedule Report - Sort by TF, ES) from the user's P6 XML file, as HTML, PDF and CSV. Then cpm-float-blocks has the reasoning skill on the Goodson TFES report.

A HeavyBid file will be added with applied resources and production -- for now, ask the user to provide their csv files; if they don't have one, then advise them to obtain a HeavyBid license from HCSS and point them to the HCSS website.

The skill `ifc-4d-cost` in `.claude/skills/` puts the activities and costs of a P6 XML file into an IFC model as its schedule and cost schedule, cuts long elements into the pieces built each work day, and makes a 4D page that shows the model built day by day beside the early and late cost curves.

Skills for Claude and ChatGPT are in `.claude/skills/`. Claude Code finds them there, and `AGENTS.md` points ChatGPT's Codex to them. As `AGENTS.md` says, an agent loads the skill `working-with-a-user` first: it holds the rules for working with the user and loads the skills that keep the agent's work coherent with the user. Those skills, california-grammar, ooda-loop, long-chats, making-it-explicit and prompt-writing, come from the repository PA-DATA-GP/core-skills.

The skill `lexocad-connect-mcp` in `.claude/skills/` gives the first two steps each time Lexocad is opened with Claude. First Claude connects the MCP connector (the Ai icon near the right end of the top toolbar, then Start). Then the user updates Lexocad in person, at the computer (Help > Update cadwork...). Claude never updates the installed program.

Two Lexocad skills in `.claude/skills/` are untested drafts:

- `lexocad-bridge-falsework` (untested draft): models the timber falsework under a bridge in a Lexocad road model, from a layout an engineer designed.
- `lexocad-machine-control-landxml` (untested draft): writes and checks the four machine-control LandXML 1.2 files for a road modeled in Lexocad. Its full draft, `SKILL-full-draft-2026-10-25.md`, names scripts that are not in this repository.

## Origin point of the files (skill origin-point-ifc)

The skill `origin-point-ifc` says how to read a file's origin point from its IfcMapConversion, site and reference elevations. For the IFC files of this repository, treat the origin point as sea level: in each file, z = 0 is elevation zero. Where a file carries an IfcMapConversion, as r2 and the IFC file of the RW3 wall forms do, its orthogonal height is 0; its IfcProjectedCRS is named 'WKT', gives no vertical datum, and in r2 points to a well-known text with an unknown datum (checked on 2 December 2026). So the answer to "Where is the file's origin in relation to sea level?" is "At sea level."
- Merced stands about 52 m (171 ft) above sea level (GeoNames; TopoZone, from the USGS Merced topographic map). The offset of 47.96 m is close to that 52 m.
- 
## The Civil 3D file, in other_ifc/ (do not use)

The file is a test export from Civil 3D 2017 converted to IFC 4.3 -- the IFC quality of C3D is poor, and the effort with C3D was discontinued; the Civil 3D export is no longer in the repository. x and y are California state plane coordinates, zone 3. x, y and z are in US survey inches, and the file declares US survey inches.

## The main model

The main model is the Lexocad corridor model converted to IFC 4.3 (IFC4X3_ADD2). It has been tested as a round trip from Lexocad to IFC and back to Lexocad, then to IFC again.

### Origin point and the plans' ROUTE99 line

The skill `origin-point-ifc` says how to tie the plans' stations into a file's frame.

The facts below were found in 2026 in the preliminary model: with elements of faceted geometry within 1 mm of the earlier file, and it holds IfcAlignment and IfcReferent in the same building and stories. The stations are in property set lx_Pset_Stationing; Lexocad's own Pset_Stationing gives Station 0.

- The Lexocad model file carries the plans' ROUTE99 line as the IfcAlignment "New SR 99", in building "SR 99 alignment", story "New SR 99", with 81 IfcReferent stations. Two more IfcAlignment, "Original SR 99 13+95.000 to 18+15.000" and "Original SR 99 27+45.000 to 30+95.000", in story "Original SR 99", follow the ROUTE99 line where the 1950 mainline of the 1950 Lexocad model lies on it.
- In the contract plans, `Contract_Plans_Merced_Rte_99.pdf` (metric), note 6 on sheet L-1 makes the "ROUTE99" line the "99CL1" line. The line runs on a tangent N 65°19'15" W to BC 13+36.036; on curve 1, R 609.596 m, Δ 28°58'21" right, to EC 16+44.287; on a tangent N 36°20'55" W for 562.176 m; on curve 2, R 579.000 m, Δ 48°16'21" left, from 22+06.463 to 26+94.277; then N 84°37'16" W. Bridge 39-0230 runs from BB 19+62.56 to EB 21+33.06 (sheet L-3).
- RW5 stands on the southbound side, from ROUTE99 14+99.861 to 15+28.520, 16.98 to 16.99 m left, 31.798 m along its own line (sheet R-25, table R-41). RW6 and RW7 are median walls at 4.82 m right and left. RW2 begins at 21+66.75, 17.64 m left, and RW3 at 21+06.00, 17.64 m right (sheet L-3).
- The tie of the plans' stations into the file's frame takes the rotation from the RW6 and RW7 median piles (the pile midline) and the stations from the beginning of RW2: a rotation of -0.69°, with station 13+00 at (1552.8, 83.4) in the file. The piles' residual is 0.59 m, and the beginning of RW3 misses by 2.1 m. The scripts used to create it are not in the repository.
- In the Civil 3D file, the corridor stations are in feet, such as "70+25.00'", on baseline 99CL1, and the median corridor gives centerline points only from 21+41 to 29+40 m.
- The 1950 model, the 1950 Lexocad model (building "0 1950"), has no mainline between about 18+25 and 27+45.

### working-with-a-bimster

The skill `working-with-a-bimster` gives the form of a figure post; this is the post of this model that set that form:

Example of AROW Work Breakdown Structure format.
```
- A: none set; it belongs in the P6 schedule, which is not open
- R: none set; it belongs in the estimate, which is not open
- O: Falsework, envelope; IfcCivilElement
- W: Bridge_2026 / Falsework / Northbound, Southbound and Median
```

### Viewer tests and the round trip through Lexocad, 24 to 26 November 2026

The skill `ifc-layer-structure-type` shows what the tests found: the files and counts for this model. The tests and measurements in that skill were performed on this model's files
- The facts of the skill's section "What Lexocad's IFC 4.3 export does in a round trip" were measured on 26 November 2026, on the preliminary model opened from the viewer in Lexocad 31.0.50081 and exported again as IFC 4.3 (r2, below), against the file before the round trip.

- The IFC Structure panel of the cadwork BIM Viewer did not list the IfcRoad and the two IfcBridge of the mapped IFC 4.3 test file made from the Civil 3D export.
- On 25 November 2026 the instructor imported main's preliminary model into a new document in the Lexocad window. The import made one SuperBloc, which was not usable -- thus, do not use SuperBloc.

### K-rail in r2

The skill `k-rail` gives the facts of K-rail and the way it is modeled; these are the K-rail elements of this model.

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
- To replace an element's geometry and keep its GlobalId, as for the haul road's pavement, cut, fill and terrain (skill `haul-road`, record in [`records/rw3_haul_road/`](records/rw3_haul_road/README.md)): `e.setGeometry` of a new `lx.FacetedBrep`. In the Lexocad model, the road is the IfcBuilding "Haul road RW3 gore".
- Save into the current design file of the Lexocad model; do not save a new design file (the author, 2 December 2026). The Lexocad save can time out on the connector while the file is still being written, so check the file on disk.
- To build a K-rail end (skill `k-rail`, record in [`records/rw3_krail/`](records/rw3_krail/README.md)): build each end in one run, so that one undo takes it back (skill lexocad-mcp). Move existing sections with `setLocalPlacement` to keep their GlobalIds; add sections with `copy()` of a neighboring section. Model the crash cushion as an `lx.ImpactProtectionDevice` with a box `lx.FacetedBrep` of its envelope, and a pad as an `lx.EarthworksFill`. Lexocad 31's road library, `BuildingBlocks/12` in the Lexocad install folder, has no crash cushion (checked 1 December 2026).
- To color K-rail sections by lane width (skill `k-rail`): export the sections, run `lane_width_tiers.py`, then color them from its output in one run, so that one undo removes the colors. Read one coloured section back with `e.getDiffuseColor()`.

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

The skill `k-rail` covers temporary barriers, including K-rail that stands on a bridge deck. A bridge barrier is not K-rail: it is the permanent barrier of a bridge, a vehicular barrier railing, whose primary function is "to retain and redirect errant vehicles" (Highway Design Manual, Chapter 200, Index 208.10(1)(a), page 200-42). For general use next to traffic, Chapter 200 lists concrete barriers such as Type 836 and Type 842, TL-4 systems that satisfy MASH 2016 (Index 208.10(3)(a), page 200-43).

- Put a bridge barrier on every deck edge that a vehicle can drive off. Where the two directions of a divided highway cross on two decks that stand apart over an open median, each deck takes a bridge barrier on both edges, the median edge included.
- Chapter 200 says that a bridge median 36 ft wide or less on a multilane divided highway should be decked (Index 208.3, page 200-41). An open median narrower than that, on an existing bridge, is a condition to model, not a design to copy.
- Where the bridge's own barrier is not in the model, add a generic, permanent barrier along the deck edge as a simplified envelope with as few points as will show it. Name it as simplified and not a detail of the bridge, and put it in the spatial structure of its bridge, such as a storey of the bridge's building.
- A temporary barrier on a bridge deck is not the bridge barrier, and no temporary barrier is reported as one. Before reporting the barriers on a bridge, check that each deck edge a vehicle can drive off has a permanent bridge barrier.
- The ends of a bridge barrier need a treatment of their own. No source read so far gives the rule. The Traffic Safety Systems Manual treats the ends of bridge railings under structure approaches; read that part before designing the end of a bridge barrier, and add the rule here with its page.

Sources:

- Caltrans. Highway Design Manual, Chapter 200, edition of July 2, 2018 with the changes of March 20, 2020, Index 208.3 and Index 208.10. Read in its text on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0200-032020.pdf. The current Chapter 200, of September 29, 2023 (chp0200-092923-a11y.pdf), was not read; its manual change transmittal shows that it added MASH 2016 bridge rails and deleted Concrete Barrier Type 80 and Type 80SW.
- Caltrans. Traffic Safety Systems Manual, April 2025. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/safety-devices/20250404-tssm-a11y.pdf

## Light-weight copy for students' laptops

- The tree ec.iv (building Hawk_Buffer, storey Tree) has 10,000 triangles instead of 234,576. Its height, 16.82 m, is kept, so the hawk still sits at its top; the crown is about 0.2 m narrower on each side and the leaves are sparser. The tree was 18.4 MB of the 30.7 MB file. A side view of the tree before and after is in [`records/light/tree_side_view.png`](records/light/tree_side_view.png). The tree's quantity GrossSurfaceArea still reads 69.46 m², the value of the full tree.
- Coordinates are rounded to 0.1 mm.

Every element, GlobalId, building, story, and property set is kept. The file is 11.4 MB, with 174,768 entities in place of 399,344. In the cadwork BIM Viewer 31 on an i7-1165G7 laptop with 32 GB, it opened in 5.9 s and 6.3 s.

After a change, rebuild the light copy with the skill `ifc-lighter`: `python -I .claude/skills/ifc-lighter/scripts/decimate_mesh.py MAIN.ifc a.ifc 20335 10000`, then `python -I .claude/skills/ifc-lighter/scripts/round_coords.py a.ifc LIGHT.ifc 4`, where MAIN.ifc is the main model and LIGHT.ifc its light copy. Delete `a.ifc` afterward.

## RW3 wall forms

The IFC file of the RW3 wall forms holds the wall forms (falsework) for one stem pour of Retaining Wall 3: plywood panels on studs and double walers, form ties, strongbacks and timber kickers, 1,161 components in the frame of r2. The structural check and two figures are in [`records/rw3_wall_forms/`](records/rw3_wall_forms/README.md). It is a preliminary design for teaching, not checked or sealed by a registered engineer.

The `caltrans-wall-spec` skill in `.claude/skills/` contains the spec for these forms, along with its sources and scripts. The design values of these forms are in [`records/rw3_wall_forms/project.json`](records/rw3_wall_forms/project.json). One command rebuilds the file, the check and the figures: `python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py --project records/rw3_wall_forms/project.json`.

The project file of RW3 does not set the placing values `p_design`, `Cc`, `T_c` and `R`, so the design takes them from `TYPICAL` in the skill's `scripts/design.py`: a design pressure of 62 kPa, Cc 1.2, concrete at 15 deg C, placed at 1.2 m/h. These defaults match the RW3 design values, as stated in its design note.
