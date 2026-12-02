---
name: k-rail
description: "Temporary K-rail, Caltrans Temporary Railing (Type K): its facts with sources, its IFC type, laying a line of whole sections, its ends (taper to 15 ft, crash cushion, 60 ft departure zone, MASH status), and the clear width and lane width between two lines with each section coloured by tier (green 12 ft, orange 11 ft, yellow 10 to 11 ft, red under 10 ft). It replaces the skills k-rail-ends and k-rail-lane-width. Use it whenever the user says K-rail, Krail, Type K, temporary barrier, portable concrete barrier or Jersey barrier; barrier end, end treatment, approach or departure end, taper, flare, crash cushion, attenuator, sand barrels, TS14, ABSORB-M or SLED; lane width, clear width or room for lanes between barriers; whenever stage construction, falsework, an excavation or a bridge deck needs a temporary barrier; and whenever an agent adds, moves, colours or checks a barrier in an IFC file. Use it even when the user does not say K-rail, or says only that the model should be safe."
---

# K-rail

v1.1, 2 December 2026

K-rail is the common name for Temporary Railing (Type K) of Caltrans, the California Department of Transportation: precast concrete sections of the New Jersey safety shape, joined end to end by a pin through steel loops. A temporary barrier drawn as a plain box, a run that stops with a bare end, or a K-rail number given without its source leaves the user a model that cannot be checked or is unsafe. This skill gives each fact with its source and the method for modelling K-rail, building its ends and checking the lanes beside it. The record of the K-rail in a project's model stays at the root of the repository, with the model.

Give every end design and every lane-width result the status line of skill caltrans-wall-spec: a preliminary design for teaching, not checked or sealed by a registered engineer, not for construction.

## Facts and their sources

Each fact names its source from the list at the end. A number that this skill works out is marked derived. Caltrans's details of K-rail are on Standard Plan T3A (source 9), whose numbers were not checked for this table. When T3A is at hand, take the numbers from it and update this skill.

| Fact | Value | Source |
|---|---|---|
| Shape | New Jersey safety shape | 1, 4 |
| Section length | 6,045 mm (19 ft 10 in) | 1 |
| Laying length | 20 ft (6,096 mm); the joint of 51 mm (2 in) is derived | 2, 8 |
| Base width | 610 mm (24 in) | 5 |
| Height | 32 in (813 mm) | 6 |
| Vertical reveal at the base | 3 in (76 mm) | 6, 7 |
| Slope break | 13 in (330 mm) above the pavement | 6, 7 |
| Lower slope | 55 degrees from horizontal, rising 10 in | 6 |
| Upper slope | 84 degrees from horizontal, rising 19 in | 6 |
| Top width | 6 in (152 mm), derived | below |
| Mass | about 3,630 kg (8,000 lb) per section | 2 |
| Connection | pin and loop, with pins 31.8 mm by 660 mm (1.25 in by 26 in) | 1 |
| Stake holes | four per section | 2 |

Derived top width: half the base, 12 in, less the run of the lower slope, 10 in / tan 55 degrees = 7.00 in, less the run of the upper slope, 19 in / tan 84 degrees = 2.00 in, leaves 3.00 in. The top is therefore 6 in wide.

## Where K-rail is used

- K-rail stands between traffic and the work, as a temporary barrier in a work zone: sources 2 and 3.
- K-rail serves as a semi-permanent barrier for two to five years, pinned and staked through its four stake holes: source 2.
- K-rail serves as a median barrier in a narrow median, and beside an excavation, with stakes that limit its movement: source 1.
- At falsework, the Standard Specifications require K-rail on both sides of a vehicle opening through the falsework, and wherever falsework stands within 12 ft of the edge of a traffic lane: source 3.
- At a drop-off, such as the edge of a bridge deck, keep about 2 ft clear from the K-rail to the drop-off. With less than 2 ft, attach the K-rail to the deck: source 3. This is the drop-off rule that the rest of this skill refers to.
- Bridge Design Memo 13.1 lets projects advertised before 1 January 2027 keep using Temporary Railing (Type K): source 3.

## How K-rail behaves when hit

- K-rail deflects and moves when a vehicle hits it, so keep the space behind it clear: source 3.
- With four stakes in every section, K-rail held its dynamic deflection to 254 mm and its permanent set to 70 mm in a Caltrans crash test under NCHRP Report 350, the crash-test procedure of the National Cooperative Highway Research Program: source 4.
- Stakes without caps gave no uplift resistance: the sections rotated about the stakes on the side away from the impact, and the vehicle climbed the face. Stakes with caps stopped this: source 1.
- The lower slope of the New Jersey shape lifts a vehicle's tires, which takes up energy and redirects a vehicle that hits at a shallow angle. At a high speed and a large angle, the lift can make the vehicle unstable: source 7.
- No source read for this skill gives the deflection of K-rail without stakes. Give no number for it.

## The K-rail type in an IFC file

Model K-rail as one type with one representative section, and make every section an instance of it. The type then holds the facts once, every section shares its geometry, a change to the type changes every section, and the file stays small.

1. Make an IfcWallType named K-rail, with the predefined type PARAPET and the element type Temporary Railing (Type K). IfcWall with PARAPET is a barrier wall. Use the class the model gives its other barriers, so that K-rail stays with them in the viewer's IFC Type panel (skill ifc-layer-structure-type).
2. Give the type one representation map: the New Jersey profile in its x-y plane, with x across, y up and the centre of the base at the origin, extruded 6,045 mm along z. In metres, the profile's eight corners are (±0.305, 0), (±0.305, 0.0762), (±0.1272, 0.3302) and (±0.0764, 0.8128). The profile's area is 0.2545 m², and one section's volume is 1.538 m³, both derived.
3. Give the type a property set named K-rail, with the facts of the table and a pointer to this skill.
4. Declare the type in the project, through IfcRelDeclares, so that the type belongs to the project.
5. Type each element that holds K-rail by the K-rail type, through IfcRelDefinesByType, in one of the two forms of the next section.
6. Leave out the pins, the loops, the stake holes, the lifting holes and the scuppers. The model shows where the barrier stands and what space it takes, and these parts change neither.

## How a line is held

A model may hold a line of K-rail in either of two forms. Both are correct when every section is an instance of the one K-rail type, and a section's frame is the same in both: its origin at the start of its base centre line, its z axis along its chord, its x axis across the chord and horizontal, and y = z × x.

- **Mapped line.** One element holds the whole line. Its body is a mapped representation with one IfcMappedItem per section; each mapped item's transformation operator gives the section's frame in the element's own coordinates (Axis3 = z, Axis1 = x, Axis2 = y, the local origin at the section's start less the element's placement). This is the form this skill lays, with `scripts/lay_k_rail.py`.
- **Section elements.** One element per section, each typed by K-rail, with the section's frame as its placement. A model whose sections were placed one by one in an authoring tool holds this form.

The same task differs by form:

| Task | Mapped line | Section elements |
|---|---|---|
| Count sections | count the mapped items | count the elements |
| Move a section | change its mapped item's operator; the line element keeps its GlobalId | change the element's placement; keep its GlobalId |
| Add a section | add a mapped item to the line's body | copy a neighbouring section, so that it keeps its stakes and property sets |
| Colour by section | not by element colour, which applies to the whole line; the schema lets an IfcStyledItem style one mapped item, but a viewer may draw the shared map's style instead | colour each element |

Find which form a model holds before any edit, and do not convert one form to the other unless the task needs it, because a conversion makes new elements or deletes old ones. A mapped line that must be coloured by section is converted first, or used only as the other side of a measure; style its mapped items only after checking that the viewer shows the colours.

## Laying sections along a line

1. Take the line: the centre line of the barrier's base, with its grade, from the element's own geometry. Take its z values from the model, not from the plans (skill origin-point-ifc). Join pieces of a line that meet end to end into one line, so that no two sections overlap where the pieces meet. A barrier exported as a triangulated surface model, a box swept along the line, has its vertices in cross-section stations along the element's long axis, and each station gives a point of the line: the mean of its x and y, and its least z.
2. Count whole sections: n = 1 + round((L - 6.045 m) / 6.096 m), where L is the length of the line. Centre the run of n sections, (n - 1) * 6.096 m + 6.045 m long, on the line, so that each end of the line moves by 5 ft or less.
3. Start a section every 6.096 m (20 ft) along the line. Each section is a straight chord, 6,045 mm long, from its start on the line, so the sections follow a curve as chords.
4. Keep each section's cross direction horizontal and its long direction on its chord, so that the section sits on the grade of the line.
5. Give each section to the piece of the line that holds the section's midpoint.

Example: a line 100 m long takes 1 + round((100 - 6.045) / 6.096) = 16 sections. Their run is 15 * 6.096 + 6.045 = 97.49 m long, so each end of the line moves 1.26 m inward.

The script `scripts/lay_k_rail.py` makes the type (steps 1 to 5 of the type) and lays each line as a mapped line. Run it from the root of the repository with `python -I .claude/skills/k-rail/scripts/lay_k_rail.py FILE.ifc --line ID,ID --line ID,ID`, with one `--line` for each line of barrier and the IDs of the elements that hold it. It reads the file with ifcopenshell, edits it as lines, and prints each line's length, its number of sections and how far each end moves. Install ifcopenshell for reading with `pip install ifcopenshell`.

The root `README.md` gives the K-rail laid in this repository's model, with the command and the element numbers.

## Ends

A run of K-rail protects the work only between its ends. The approach end faces oncoming traffic and is a blunt concrete end that a car can hit head on, so Caltrans requires it to be tapered away from traffic or shielded by a crash cushion.

Terms:

- A **taper** moves the run away from the lane toward its end. The Standard Specifications say "taper" and "tapered offset" (source 10, section 12-3.20C(1)); the Traffic Safety Systems Manual says "flare/taper/skew" and "flare rate" (source 11, B.6(3)); the 2014 California MUTCD says "flaring" (source 13, section 6F.85).
- The **approach end** faces oncoming traffic; the **departure end**, or trailing end, faces departing traffic (source 11, B.2; Revised Standard Plan RSP T3G2, source 9).
- The **approach zone**, the **work area** and the **departure zone** make up the length of the run (source 10, 12-3.20C(1), page 169).
- "Buried end" is a guardrail term (source 11, page 30); it is not a K-rail end.

### The approach end

Source 10, section 12-3.20C(1), page 172, unless another source is named.

1. Offset the approach end at least 15 ft from the edge of the open lane, by a taper toward the lane at the rate for the posted speed through the work zone:

   | Posted speed | Taper rate | Taper to 15 ft |
   |---|---|---|
   | 0 to 45 mph | 10:1 | 150 ft (45.7 m) |
   | 46 to 60 mph | 15:1 | 225 ft (68.6 m) |
   | 61 to 65 mph | 20:1 | 300 ft (91.4 m), 15 sections |

   Source 11, B.6(3), Table A, page 89, gives the same rates, with 20:1 over 60 mph. 20:1 serves any posted speed up to 65 mph.
2. Where the 15 ft offset cannot be met, place the first section at the approach end parallel to the road and install an authorized temporary crash cushion at the approach end. The approach zone is then at least 60 ft (45 mph or less) or 100 ft (over 45 mph).
3. A taper that stops short of 15 ft, for want of room, still needs the crash cushion of step 2. Put at least 20 ft of barrier in a straight line with the crash cushion, parallel to the edge of the traveled way, staked with 4 stakes per K-rail section (source 11, B.6(4), page 90).
4. Keep the space behind the K-rail clear, and keep the drop-off rule.
5. Put the K-rail on a level, firm base. Where the ground beside the lane falls away, build a pad to the lane grade under the taper, and mark it "not designed": no source read for this skill gives the cross slope K-rail may stand on.
6. A sloping terminal panel is not an end treatment: source 3, Appendix A, page 9, says it is no longer acceptable.

### The departure end

- Place a departure zone at least 60 ft long beyond the end of the work area (source 10, 12-3.20C(1), page 172). For K-rail that is 3 sections; laid to whole sections from the last section's end, it is often 4.
- On a two-way road the trailing end also faces traffic and is treated as an approach end: a taper with a crash cushion (source 3, Appendix A, page 10). At a falsework opening, source 10, 12-4.03C, page 204, puts crash cushions at the departing end when the barrier is less than 6 ft from a lane.
- No source read for this skill gives a rule for the departure end on a one-way road beyond the 60 ft departure zone.

### Type K, MASH and crash cushions

- Source 10, 12-3.20C(2)(c)(iii), page 174, bars Type K temporary railings on projects advertised after 31 December 2026; Bridge Design Memo 13.1 lets projects advertised before 1 January 2027 keep Type K (source 3, page 3). Type K is the only system exempted from MASH TL-3 (source 10, 12-3.20A(4)(a), page 166). So state the advertise date the model assumes; after 31 December 2026 the run needs a MASH temporary barrier.
- Crash cushions, temporary barriers and end treatments on projects advertised on or after 1 January 2027 must be MASH 2016 (Caltrans memo of 7 May 2026, source 12).
- Standard Plan T2, "Temporary Crash Cushion, Sand Filled (Shoulder Installations)", defines array TS14: 14 sand modules, 13,200 lb in all, for 45 mph or more, on shoulders 8 to 15 ft wide, with traffic on one side only; it is tested under NCHRP 350, not MASH (source 9). On a shoulder narrower than 8 ft, T2 Note 6 calls for another approved cushion.
- The Caltrans list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX dated 20261009, source 12) holds ABSORB-M, ABSORB-RZ, ArmorBuffa, Big Sandy, Energite III Modified sand barrels, QUASH, REACT M, SLED, SmartPod and Tau-XR. TAU-II, QuadGuard, Smart Cushion and ABSORB 350 are not on it.
- ABSORB-M, TL-3: Caltrans approval letter of 7 December 2023, for temporary installations (source 14). Vendor sheets give about 21 ft (6.40 m) effective length, 7.22 m from nose plate to transition strap, 24 in (0.61 m) wide and 42 in (1.07 m) high (source 15). Its width equals the K-rail base, so it sits in line with the run on a narrow shoulder. Check these numbers against the Lindsay installation manual, which was not read for this skill, before relying on them.

### K-rail on a bridge deck

A run of K-rail stands on a bridge deck when its work area begins at or near the bridge end, because its approach end needs its taper, its parallel length and its crash cushion upstream of the work area. It stands inboard of the deck edge or the edge barrier, by the drop-off rule. To explain why a temporary barrier stands on a bridge, name the work area it protects and the rule that puts its approach end there. A bridge barrier is not K-rail but the permanent barrier of the bridge; what it is, which deck edges take one and how to model it are in the section "Bridge barrier" of the root `README.md`.

### Building the ends

1. Find every run of temporary barrier and its two ends. For each end, say what it faces: approaching traffic, departing traffic, or construction traffic only, such as a haul road. Take the direction of travel from the plans.
2. Measure, from the model, the end's offset from the lane edge and the room beyond it: the lane, the shoulder, a drop-off or deck edge, walls, forms, kickers and haul roads. Measure the ground across the taper, not only under the line, because a taper moves the K-rail off the lane's grade.
3. Take the posted speed and the advertise date from the plans or the project record. If the record lacks them, ask for them before choosing a taper rate.
4. Approach end: taper to 15 ft at the rate for the speed. Where the room ends first, taper as far as the room allows, then run at least 20 ft straight and parallel, and put the crash cushion at the end. Departure end: 60 ft departure zone.
5. Build each end as one change that one undo takes back. Move and add sections as the table in "How a line is held" says for the form the model holds.
6. Model the crash cushion as an IfcImpactProtectionDevice with the predefined type CRASHCUSHION and a box of its envelope, where the authoring tool's library has no crash cushion; name it "Crash cushion" and give the product, its MASH status and its envelope in its properties. Model a pad as an IfcEarthworksFill named "K-rail pad", and record "not designed" in its properties. A Name says the Object only (skill ifc-element-naming, rule 2); a status or a size in a Name is not found by a search on the Object.
7. Read back every changed section and check: the joints between sections (about 51 mm), the clearance from the base to the lane edge, to a drop-off or edge barrier (the drop-off rule), to kicker feet and to the haul road, and any element whose top lies above the K-rail base.
8. Report what each end faces, the rule applied with its source and page, the changes made, what was read back, and what is not designed.

## Clear width and lane width

Measure the clear width between two lines of K-rail, divide it by the number of lanes, and give each section the tier its lane width falls in.

### The tiers

Lane width = clear width between the two K-rail lines ÷ number of lanes. Each section takes the tier of the lane width at that section.

| Tier | Lane width | What it means | Colour (RGB) | Source |
|---|---|---|---|---|
| 1 | 12 ft or more | the standard minimum lane width on multilane highways | green (0, 170, 0) | 16 |
| 2 | 11 to 12 ft | temporary reduction to 11 ft in staged construction, with no committee concurrence | orange (255, 140, 0) | 17, 18 |
| 3 | 10 to 11 ft | under 11 ft, down to the 10 ft minimum: the two district committees must concur | yellow (255, 220, 0) | 17, 19 |
| 4 | under 10 ft | below the 10 ft minimum: the lane is closed, a no go | red (220, 0, 0) | 19 |

- Source 16, Index 301.1, says the minimum lane width on two-lane and multilane highways "shall be 12 feet", with 11 ft allowed only in urban areas and rural main streets.
- Source 17 says that lane width reductions during construction to less than 11 ft require concurrence from the District Safety Review Committee and the District Constructability Review Committee; a reduction to 11 ft is not under that rule. Source 18 is an SR 99 job that narrowed lanes from 12 to 11 ft during staged construction.
- Source 19, Section 6N.07, gives the 10 ft minimum: a lane beside the work should be closed unless 10 ft of it remains, and on a State highway the 9 ft option does not apply.
- So a section in tier 1 or 2 needs nothing more; a section in tier 3 needs the two committees to concur; a section in tier 4 cannot carry that number of lanes, so a K-rail line moves or a lane is dropped there.

### Measuring

1. Take the two K-rail lines that bound the lanes, from the model, not the plans. Colour a line of section elements section by section; use a mapped line as the other side, or convert it first ("How a line is held").
2. For each section of the line to colour, take points along its centre line, from the section's frame: its start and the point 6.045 m along its z axis.
3. The clear width is the least plan distance from those points to the other line's vertices, less half the base, 0.305 m. That is the distance from this section's traffic-side base edge to the other K-rail's facing base. It leaves no shy distance and no shoulder.
4. Divide by the number of lanes and take the tier.

The script `scripts/lane_width_tiers.py` does steps 2 to 4. Run it from the root of the repository:

```
python -I .claude/skills/k-rail/scripts/lane_width_tiers.py SECTIONS.json BARRIER.npy LANES OUT.json
```

SECTIONS.json is a list of `[name, start, end]` per section, exported from the model; BARRIER.npy is the other line's world vertices (ifcopenshell.geom with `use-world-coords`). The script prints the count in each tier and the narrowest clear width, and writes each section's clear width, lane width, tier and colour. Colour each section from OUT.json in one change that one undo takes back, and read one coloured section back before reporting.

## Changing an IFC file

- Edit the file as lines: delete, replace and append whole lines. Do not save it through ifcopenshell, which changes every line (AGENTS.md). Reading the file with ifcopenshell, to find the line and to check the result, changes nothing.
- To give an element its K-rail body, replace its IfcProductDefinitionShape line so that the line points to the new mapped representation. Leave the old geometry lines in the file, unreferenced: their points can be shared with other elements, so deleting them can break another element.
- Before adding a line of K-rail, check that no K-rail line already stands on the same edge. Two lines on one edge overlap.
- Keep each changed element's GlobalId, name, class, floor and property sets.
- Before handing over the file, check that ifcopenshell.validate finds no errors, that no reference points to a deleted line, that each element's volume equals its number of sections times the volume of one section, and that an end view shows the New Jersey shape and a side view shows the joints.
- Do the edit in Claude Code, which has a clone of the repository and git (AGENTS.md, section "Where to do the work").

## Check before answering

- A K-rail number names its source or is marked derived.
- Every section is an instance of the one K-rail type, the form of each line is named, and each line holds whole sections laid every 20 ft.
- Each end names what it faces and its rule with source and page; an approach end short of 15 ft has a crash cushion; the departure zone is at least 60 ft; the MASH status and the advertise date are stated; every new or moved section was read back.
- A clear width is measured base edge to base edge from the model, with the lane count of the request; each tier names its source; coloured sections read back with their colour; the report says what each tier needs: nothing, committee concurrence, or a change to the K-rail or the lanes.
- The file was edited as lines, and a design result carries the status line.

Re-read a page of a source before relying on its page number in a deliverable.

## Sources

1. Caltrans, Roadside Safety Research Group. Development of Staking Configurations for K-Rail. Report. https://dot.ca.gov/-/media/dot-media/programs/research-innovation-system-information/documents/f0017259-staking-k-rail-report-v2.pdf
2. Caltrans. Development of Staking Configurations for K-Rail. Research page. https://dot.ca.gov/programs/research-innovation-system-information/roadside-safety-research-group/staking
3. Caltrans. Bridge Design Memo 13.1, Temporary Barrier Systems, December 2025, with Appendix A, Memo to Designers 14-19, April 1990. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridgedesignmemos/13/202512bdm1301-a11y.pdf
4. Tie-Downs and Transitions for Temporary Concrete Barriers. Paper. https://www.researchgate.net/publication/325302556_Tie-Downs_and_Transitions_for_Temporary_Concrete_Barriers
5. Compliance Crash Testing of the Type 60K Concrete Barrier. Report. https://wsdot.wa.gov/publications/fulltext/design/roadsidesafety/calfinalreport.pdf
6. The Jersey Barrier. Invention & Technology. https://www.inventionandtech.com/content/jersey-barrier-0
7. Task Force 13. Cast-In-Place Concrete Barriers, 14 May 2021. https://tf13.org/wp-content/uploads/2021/12/MASH-Concrete_May-14-2021.pdf
8. Eiffel Trading, a vendor. What are California Temporary K-Rail Specifications? https://www.eiffeltrading.com/blog/post/what-are-the-california-temporary-k-rail-specifications
9. Caltrans. Standard Plans, 2024 edition, sheets T1A, T1A1, T1B, T2, T3A, T3B, T5 and Revised Standard Plan RSP T3G2. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2024-standard-plans-locked-a11y.pdf
10. Caltrans. Standard Specifications, 2025 edition, sections 12-3.20 and 12-4.03C. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2025_stdspecs.pdf
11. Caltrans. Traffic Safety Systems Manual, April 2025, Appendix B. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/safety-devices/20250404-tssm-a11y.pdf
12. Caltrans. MASH implementation memos of 23 December 2016 and 7 May 2026, and the list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX, 20261009), on the Caltrans MASH page. Read on 1 December 2026.
13. Caltrans. California Manual on Uniform Traffic Control Devices, 2014 edition, Revision 8, sections 6F.85 and 6F.86; 2026 edition, sections 6M.02 and 6M.05. Read on 1 December 2026.
14. Caltrans. ABSORB-M approval letter, 7 December 2023. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/mash/ABSORB-M-Approval-Letter-12-07-2023-a11y.pdf
15. Lindsay, ABSORB-M product information sheet (https://getbarricades.com/wp-content/uploads/2018/07/absorb-m-product-information-august-2019.pdf), and CSP Pacific, ABSORB-M crash cushion (https://www.csp.co.nz/products/absorbm-crash-cushion), vendor pages. Read on 1 December 2026 through a web search, not in full.
16. Caltrans. Highway Design Manual, Chapter 300, Geometric Cross Section, 29 September 2023, Index 301.1, Lane Width. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-092923-a11y.pdf
17. Caltrans. Transportation Management Plan Guidelines, November 2015, section D5, Lane Modifications, page 16 of the PDF. Read on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/tmp/tmp-guidelines-a11y-v2.pdf
18. Caltrans District 3. News release 21-112, Restrictions Continue on Oversize Loads on Highway 99 in Live Oak. Read on 1 December 2026 through a web search, not in full. https://dot.ca.gov/caltrans-near-me/district-3/d3-news/d3-news-release-21-112
19. Caltrans. California Manual on Uniform Traffic Control Devices, 2026 Edition, Chapter 6N, Section 6N.07, Work on the Shoulder with Minor Encroachment, page 1331. Read on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/ca-mutcd/2026/2026-camutcd-2026-6n-a11y.pdf
