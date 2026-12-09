# RW3 wall forms

v0.1, 30 November 2026

Wall forms for the stem of Retaining Wall 3 (RW3) of the MER99 corridor model: the falsework that holds the fresh concrete of one stem placement. The forms are built the standard job-built way. Plywood panels sit on studs and double walers, through ties hold the two faces together, and strongbacks with timber kickers hold the forms plumb. This folder holds the structural check and two figures. The components were in `merced_sr99_lexo_ifc43_rw3_wall_forms.ifc` at the root of the repository, which was deleted from the repository in commit e248893; the rebuild command of the root README writes it again. The scripts that build all of it are in the skill `caltrans-wall-spec`, in `.claude/skills/`.

Status: a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction.

![Typical section of the wall forms](rw3_wall_forms_typical_section.png)

![The placement unit on the wall and ground of the source model](rw3_wall_forms_3d.png)

## The wall, as the model has it

All numbers in this section are measured in `merced_sr99_lexo_ifc43_preliminary_r2.ifc`, in the file's own coordinates (metres). The contract plans, `Contract_Plans_Merced_Rte_99.pdf`, are named where they add a fact.

- RW3 is the building "Retaining Wall 3 NB east". Its stem is the element "NB retaining wall new", GlobalId `1VkYhYBzP5he5oBHdiNsSb` (#7390), and its footing is "NB retaining wall footing new", GlobalId `1$REUiTPb67xnr_k7MXT4k` (#8832).
- The plans call RW3 a Type 1 retaining wall, 304.202 m long, on the "RW3" layout line from station 21+06.000 to 24+08.202 (sheet R-11, PDF page 176). The exposed face takes an architectural surface, a cobblestone texture in stained concrete (retaining wall details, PDF page 205). The stem element of the model is 417 m long along its exposed face, longer than the plans' RW3. The forms follow the model.
- The exposed face of the stem is vertical. The back face is battered. The stem is 594 mm thick at the base and 324 mm under the corbel, and the corbel at the top is 452 mm wide and 319 mm high over a 45 degree chamfer.
- The footing under the placement unit is 4.63 m wide and 0.50 m thick, with a toe of 1.15 m in front of the exposed face, a heel of 2.89 m behind the stem, and a key.
- The footing steps down three times, so the stem height changes along the wall:

| Top of footing (z) | Length of wall | Stem height |
|---|---|---|
| 53.5 m | 54 m | 6.81 to 6.94 m |
| 52.0 m | 100 m | 7.55 to 8.30 m |
| 51.0 m | 105 m | 6.48 to 8.53 m |
| 50.0 m | 155 m | 4.29 to 7.46 m |

- The ground around the wall is the excavated ground of the model, the element "SR 99 NB terrain" (#384518). In front of the exposed face it is a flat bench, 0.47 m below the top of footing and more than 8 m wide. Behind the heel it is a cut slope of 1 : 1.15 in the 1950 embankment, about 4 m high.

## The placement unit

The file holds the forms of one placement, 14.63 m long: six plywood sheets along the wall and seven up, a form 8.53 m high. The unit starts at the first footing step, at the point (1000.226, 722.933, 52.000) on the exposed face at the top of footing, and runs north-west along the wall, which is straight there. The stem is 8.30 m tall at the start of the unit and 8.19 m at its end, the tallest stretch of clean, straight wall. The check below is made for a placement of 8.53 m, the tallest stem in the model, so the same forms serve every placement of RW3 with fewer rows.

| Component | Size | Spacing | Pieces in the unit |
|---|---|---|---|
| Sheathing | 19 mm (3/4 in) Plyform Class I, 1.22 by 2.44 m, face grain across the studs | | 96 sheets and strips, 248 m2 |
| Studs | 2x6 | 203 mm (8 in) | 292 |
| Walers | two 2x8, 25 mm apart | 610 mm (24 in), first row 305 mm above the footing; 14 rows on the exposed face, 13 on the back | 189 |
| Form ties | 13 mm threaded rod system, safe working load 30 kN or more | 610 by 610 mm, 13 rows | 312 |
| Strongbacks | two 2x12, 140 mm apart on spacer blocks | 2.44 m | 56 |
| Upper kickers | 6x6, 8.45 m long on the exposed side, 6.56 to 6.59 m on the fill side | 2.44 m, head 6.10 m above the footing | 14 |
| Lower kickers | 6x6, 4.82 m long on the exposed side, 4.23 to 4.27 m on the fill side | 2.44 m, head 3.05 m above the footing | 14 |
| Kicker lacing | 2x6: a web each side from the upper kicker's mid-length down to the lower kicker, a runner along each line of upper kickers, sway braces in the end bays | | 38 |
| Kicker pads and stakes | 6x12 pad, 1.22 m long under an upper kicker and 0.61 m under a lower one, set square to the kicker; two 2x4 stakes behind each | | 28 pads, 56 stakes |
| Sole plates and hold-downs | 2x6 plate under the studs; 13 mm rods from the bottom waler to anchors in the footing, 20 kN or more | hold-downs at 1.22 m on each face | 6 plates, 24 rods |
| Corbel form | 45 degree soffit strip and a side strip of Plyform, 2x4 cleats, 2x4 spreaders across the top | cleats at 610 mm, spreaders at 1.22 m | 24 cleats, 12 spreaders |

Quantities of the unit, derived from the 1161 components: 248 m2 of sheathing for 242 m2 of formed face, and 19.9 m3 of lumber:

| Lumber | Pieces | Total length | Board feet |
|---|---|---|---|
| 2x4 | 92 | 77 m | 168 |
| 2x6 | 336 | 1340 m | 4396 |
| 2x8 | 189 | 790 m | 3456 |
| 2x12 | 56 | 239 m | 1568 |
| 6x6 | 28 | 169 m | 1661 |
| 6x12 | 28 | 26 m | 504 |

The placement itself is 55 m3 of concrete. At the design rate of 1.2 m/h it takes about 7 hours.

## Design basis

Each value names its source. "Read" means the document was opened on 30 November 2026. "Recalled" means the value was not read from its source that day and has to be confirmed before anyone relies on it.

| Item | Value | Source |
|---|---|---|
| Lateral pressure of fresh concrete | 61.6 kPa from the equation, 62 kPa used. Wall more than 4.2 m tall, placed at less than 2.1 m/h: CCPmax = Cc Cw [7.2 + 1156/(T + 17.8) + 244 R/(T + 17.8)], at least 30 Cw kPa, at most the liquid head | ACI 347R-14, eq. 4.2.2.1b(c), read |
| Chemistry coefficient Cc | 1.2: a blend with less than 40 percent fly ash and no retarder, or Type I, II or III cement with a retarder | ACI 347R-14, Table 4.2.2.1a(b), read. The mix is an assumption |
| Unit weight coefficient Cw | 1.0, for concrete of 2,240 to 2,400 kg/m3; unit weight taken as 23.56 kN/m3 | ACI 347R-14, Table 4.2.2.1a(c), read |
| Concrete temperature T and placing rate R | 15 deg C and 1.2 m/h | assumptions; the table below gives the rate for other cases |
| Limits of the pressure equation | slump of 175 mm or less, internal vibration no deeper than 1.2 m. With self-consolidating concrete or pumping from the base the form takes the full liquid head, 201 kPa at the base of the tallest placement, plus 25 percent when pumped | ACI 347R-14, Table 4.2.2.1b and 4.2.2.4, read |
| Wind on the form | 0.96 kPa (20 psf), either direction | assumption; ACI 347R-14, 4.2.3.1, asks for not less than 0.72 kPa, read |
| Minimum bracing load | 1.5 kN/m of wall at the top of the form. Wind governs: 35 kN m/m against 13 kN m/m about the base | ACI 347R-14, 4.2.3.3, read |
| Wind taken together with placing | 0.24 kPa | assumption |
| Sheathing | Plyform Class I, 3/4 in, face grain across supports: I = 0.199 in4/ft, KS = 0.455 in3/ft, Ib/Q = 7.187 in2/ft; Fb = 1,930 psi, rolling shear 72 psi, E = 1,650,000 psi, Ee = 1,500,000 psi | APA Form V345, read |
| Lumber | Douglas Fir-Larch No. 2. Stresses of the NDS with a load duration factor of 1.25 for concrete pressure and 1.6 for wind | Caltrans Falsework Manual 5-2.03 (September 2023), read: timber stresses follow the NDS, as Standard Specifications 48-2.02B(3)(b) specifies, with 1.25 for a load of about 7 days. The NDS 2018 values themselves are recalled |
| Shear in beams | uniform load within the beam depth of the support is left out | Caltrans Falsework Manual 5-2.04C and NDS 3.4.3, read in the manual |
| Second check of the lumber | fixed stresses of earlier Caltrans falsework specifications: bending 1,500 psi for a nominal depth of 8 in or less and 1,800 psi above, shear 140 psi, compression perpendicular to grain 450 psi, compression parallel 480,000/(L/d)^2 psi | recalled. Not a requirement today; kept as a stricter cross-check |
| Form ties and anchors | safety factor 2.0 on the ultimate strength | ACI 347R-14, Table 4.4, read |
| Soil under the kicker pads | 72 kPa (1,500 psf) allowable | assumption, to be verified on site |

## The check

Demand over capacity, for the tallest placement (8.53 m). A ratio of 1.00 is the limit. The last column is the second check against the older Caltrans stresses.

| Component | Check | Demand | Capacity | Ratio | Capacity from | Older Caltrans ratio |
|---|---|---|---|---|---|---|
| Sheathing | bending | 10.47 MPa | 13.31 MPa | 0.79 | APA V345 |  |
| Sheathing | rolling shear | 0.40 MPa | 0.50 MPa | 0.81 | APA V345 |  |
| Sheathing | deflection | 0.37 mm | 0.56 mm | 0.65 | APA V345 |  |
| Stud 2x6 | bending | 3.78 MPa | 11.60 MPa | 0.33 | NDS 2018 | 0.37 |
| Stud 2x6 | shear | 0.80 MPa | 1.55 MPa | 0.52 | NDS 2018 | 0.83 |
| Stud 2x6 | deflection | 0.13 mm | 1.69 mm | 0.07 | L/360 |  |
| Stud 2x6 | bottom cantilever, bending | 4.72 MPa | 11.60 MPa | 0.41 | NDS 2018 | 0.46 |
| Stud 2x6 | bottom cantilever, shear | 0.59 MPa | 1.55 MPa | 0.38 | NDS 2018 | 0.61 |
| Stud 2x6 | top cantilever above the last tie row, bending | 4.85 MPa | 11.60 MPa | 0.42 | NDS 2018 | 0.47 |
| Stud 2x6 | top cantilever above the last tie row, shear | 0.56 MPa | 1.55 MPa | 0.36 | NDS 2018 | 0.58 |
| Stud 2x6 | bearing on walers | 2.65 MPa | 5.39 MPa | 0.49 | NDS 2018 | 0.85 |
| Waler 2-2x8 | bending | 3.26 MPa | 9.31 MPa | 0.35 | NDS 2018 | 0.32 |
| Waler 2-2x8 | shear | 0.73 MPa | 1.55 MPa | 0.47 | NDS 2018 | 0.76 |
| Waler 2-2x8 | deflection | 0.08 mm | 1.69 mm | 0.05 | L/360 |  |
| Form tie | tension | 23.04 kN | 30.00 kN | 0.77 | specified rating |  |
| Form tie | plate washer bearing on walers | 2.38 MPa | 4.63 MPa | 0.51 | NDS 2018 | 0.77 |
| Strongback 2-2x12 | bending at upper kicker | 6.71 MPa | 9.93 MPa | 0.68 | NDS 2018 | 0.54 |
| Strongback 2-2x12 | shear | 0.39 MPa | 1.99 MPa | 0.20 | NDS 2018 | 0.41 |
| Kicker 6x6 | front upper, compression | 22.22 kN | 51.54 kN | 0.43 | NDS 2018 | 0.31 |
| Kicker 6x6 | front lower, compression | 8.01 kN | 40.49 kN | 0.20 | NDS 2018 | 0.15 |
| Kicker 6x6 | back upper, compression | 21.34 kN | 77.68 kN | 0.27 | NDS 2018 | 0.18 |
| Kicker 6x6 | back lower, compression | 7.22 kN | 51.18 kN | 0.14 | NDS 2018 | 0.10 |
| Kicker 6x6 | head connection, 2 bolts 19 mm | 22.22 kN | 26.71 kN | 0.83 | NDS 2018 |  |
| Kicker 6x6 | foot bearing on pad (perp. to grain) | 1.14 MPa | 4.31 MPa | 0.26 | NDS 2018 | 0.37 |
| Kicker pad 6x12 | front upper, soil bearing | 63.79 kPa | 72.00 kPa | 0.89 | assumed soil bearing |  |
| Kicker pad 6x12 | front lower, soil bearing | 45.98 kPa | 72.00 kPa | 0.64 | assumed soil bearing |  |
| Kicker pad 6x12 | back upper, soil bearing | 61.25 kPa | 72.00 kPa | 0.85 | assumed soil bearing |  |
| Kicker pad 6x12 | back lower, soil bearing | 41.46 kPa | 72.00 kPa | 0.58 | assumed soil bearing |  |
| Hold-down to footing | back face, during placement | 16.29 kN | 20.00 kN | 0.81 | specified rating |  |
| Hold-down to footing | front face, empty form in design wind | 5.07 kN | 20.00 kN | 0.25 | specified rating |  |

How each demand is found:

- Pressure: liquid head for the top 2.63 m of the placement, then 62 kPa down to the footing. One face takes 447 kN per metre of wall.
- Sheathing, studs and walers are continuous over three or more spans: M = w L^2 / 10, V = 0.6 w L less the load within the member depth of the support, deflection w L^4 / (145 E I) against L/360. The sheathing also takes its shear deflection, by the APA equation.
- A tie carries the pressure on 610 by 610 mm: 23.0 kN.
- A strongback is a beam on the sole plate and the two kickers, with 2.44 m of form cantilevering above the upper kicker. Under wind it takes 2.34 kN/m.
- A kicker works in compression only, so each face has its own set. The upper kicker is sized as if it took the whole overturning alone: 14.0 kN horizontal. The upper kickers are laced at mid-length in both directions, which halves their buckling length. Without lacing the 8.45 m kicker has L/d = 61, more than the limit of 50.
- A kicker head is held by two 19 mm bolts in double shear between the two members of the strongback (NDS yield limit equations).
- A hold-down on the back face carries, over 1.22 m of wall, the lift of the fresh concrete on the battered form plus the lift of the kickers under the wind taken with placing, less the weight of the form.
- The two members of a strongback are blocked apart at 1.2 m or closer, so that the pair bends as one stable beam.

## Placing rate for other conditions

The forms are good for 62 kPa. The placing rate that keeps the pressure at or under that, in m/h, by ACI 347R-14 eq. 4.2.2.1b(c):

| Concrete temperature | Cc = 1.0 | Cc = 1.2 | Cc = 1.4 |
|---|---|---|---|
| 10 deg C | 1.5 | 0.3 | none |
| 15 deg C | 2.6 | 1.2 | 0.2 |
| 20 deg C | 3.8 | 2.2 | 1.0 |
| 25 deg C | 4.5 | 3.1 | 1.8 |
| 30 deg C | 4.5 | 4.0 | 2.5 |

Cc = 1.0: Type I, II or III cement, no retarder. Cc = 1.2: the same with a retarder, or a blend with less than 40 percent fly ash or 70 percent slag and no retarder. Cc = 1.4: such a blend with a retarder. A retarder here is any admixture that delays setting, a high-range water reducer included. The equation holds up to 4.5 m/h.

## What the check found

- The pressure stays at 62 kPa only while the placing rate is held. At full liquid head the base of the tallest placement would see 201 kPa, more than three times what the forms are built for. So: no self-consolidating concrete, no pumping from the base, and the rate of the table above.
- The battered back form floats. Fresh concrete pushes it up with 15.5 kN per metre of wall, and one face of form weighs 3.9 kN/m. The hold-downs to the footing take the difference: 16.3 kN each at 1.22 m while the concrete is placed.
- A kicker that pushes also lifts. In the design wind the kickers lift an empty form by 8.1 kN/m on the exposed face, so that face has hold-downs too.
- Wind sizes the bracing, not the minimum load of ACI. The strongbacks are two 2x12 because 2.44 m of form cantilevers above the upper kicker.
- The kickers on the exposed side are long, 8.45 m, longer than common stock lengths, so they are a special order or a splice at the laced mid-length. They work only with their lacing.
- The tightest check is the soil under the upper kicker pads, 0.89, and it rests on an assumed bearing value.
- The kickers on the fill side stand on the cut slope of the old embankment. That slope has not been checked for the kicker thrust of 21 kN per kicker.

## Not designed here

- The stop-ends (bulkheads) at the two ends of the placement. Each takes about 205 kN at full height.
- The work platform, its brackets and guardrail, and access.
- The form liner for the cobblestone texture, and the weep holes.
- The anchors in the footing, the plate washers and the nailing: the check gives the forces they have to carry.
- The stability of the cut slope and of the excavation.
- Stripping, reshoring and the reuse of the forms along the wall.

## The IFC file

`merced_sr99_lexo_ifc43_rw3_wall_forms.ifc` is IFC 4.3 (IFC4X3_ADD2), in metres, in the frame of `merced_sr99_lexo_ifc43_preliminary_r2.ifc`, with the same IfcMapConversion. It was written as text by `forms.py` of the skill `caltrans-wall-spec`; no CAD program was involved.

- The 1161 components are in the wall's building, "Retaining Wall 3 NB east", in a storey for each face of the wall, "Back face" and "Front face", each with the sub-storey "Placement 1". The IFC Structure panel of the cadwork BIM Viewer turns each face or placement off; the IFC Type panel turns each kind of component off by its class.
- The form ties and top spreaders are with the front face, the form set second, which closes the wall. This is a choice of the method, not a rule from a source.
- The building also holds a copy of the stem and footing of this placement, so that the file reads on its own. Turn them off with the IfcWall and IfcFooting lights of the IFC Type panel when the file is shown together with the source model.
- Classes: the sheathing is IfcPlate (SHEET). Everything else is IfcMember: STUD for studs and cleats, PLATE for sole plates, MEMBER for walers, strongbacks and spreaders, BRACE for kickers and lacing, TIEBAR for ties and hold-downs, and USERDEFINED for pads (SILL PAD) and stakes (STAKE).
- Each component carries the property set MER99_WallForm: component, size, material, spacing, the design pressure and wind, the governing demand/capacity ratio and its check, and the status.
- Each GlobalId is derived from the component's place in the build, so a rebuild keeps the GlobalIds as long as the layout stays the same.

Checks made on 30 November 2026:

- No two components overlap by more than 1 mm, ties through sheathing aside, and no component reaches into the concrete of the stem or footing (`check.py` of the skill).
- Every reference in the file points to an entity that exists, and the 1213 GlobalIds are unique.
- A hidden Lexocad opened an earlier version of the file, with a building of seven storeys, with its IFC importer without an error and registered 1,173 objects, the number of components and spatial elements in that version. The version with the face storeys has not been opened in Lexocad. The same test on `merced_sr99_lexo_ifc43_timber_falsework.ifc` gave the same behaviour. The file has not been looked at in the cadwork BIM Viewer or in an open Lexocad.

## How to rebuild

The skill `caltrans-wall-spec`, in `.claude/skills/`, holds the scripts and says how to change the design. The design values of this wall are in `project.json`. One command, run from the root of the repository with a Python that has numpy, scipy and matplotlib, rebuilds the IFC, runs the checks, draws the figures and writes this note:

```
python -I .claude/skills/caltrans-wall-spec/scripts/rebuild.py --project records/rw3_wall_forms/project.json
```

The method and the check are in `design.py` of the skill. `forms.py` places the components and writes the IFC, and `ifctext.py` reads the source model as text, so the source model is never rewritten. The entity numbers #7390, #8832 and #384518 in `project.json` name elements of `merced_sr99_lexo_ifc43_preliminary_r2.ifc`; check them if that file is rebuilt.

## Sources

1. ACI Committee 347, Guide to Formwork for Concrete, ACI 347R-14, excerpt of ACI University: https://www.concrete.org/Portals/0/Files/PDF/CEU-347R-14.pdf
2. APA, Concrete Forming Design/Construction Guide, Form V345: https://www.apawood.org/guides-tools-training/technical-document-library/technical-guides/concrete-forming-designconstruction-guide/
3. Caltrans, Falsework Manual, chapter 5, Analysis, September 2023: https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/falsework/fw-chpt05-a11y.pdf
4. American Wood Council, National Design Specification for Wood Construction, 2018, with its Supplement. Not opened for this note.
5. `Contract_Plans_Merced_Rte_99.pdf` in this repository, sheet R-11 and the retaining wall details.
6. `merced_sr99_lexo_ifc43_preliminary_r2.ifc` in this repository.
