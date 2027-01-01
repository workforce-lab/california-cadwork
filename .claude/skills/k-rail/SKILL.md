---
name: k-rail
description: "Temporary K-rail, Caltrans Temporary Railing (Type K): barred on projects advertised after 31 December 2026; when a crew beside traffic needs a barrier; how far it must stand from a deck edge, a drop-off or a fixed object; its facts with sources, its IFC type, laying a line of whole 20 ft sections, its ends (taper to 15 ft, crash cushion, 60 ft departure zone, MASH status), and the lane width between two lines with each section colored by tier. Use it whenever the user says K-rail, Type K, temporary barrier, portable concrete barrier or Jersey barrier; a crew working beside traffic, behind cones or a barrier; clear area, or how near a barrier may stand to an edge, an excavation or falsework; barrier end, taper, flare, crash cushion, attenuator or sand barrels; lane width or clear width between barriers; whenever stage construction, falsework, an excavation or a bridge deck needs a temporary barrier; and whenever an agent adds, moves, colors or checks a barrier in an IFC file."
---

# K-rail

v1.2, 31 December 2026

**How do young laborers become old laborers? K-rail.**

There are always people behind K-rail, and protecting them is its purpose. For a crew, K-rail is better than traffic cones, because cones stop nothing.

K-rail is the common name for Temporary Railing (Type K) of Caltrans, the California Department of Transportation: precast concrete sections of the New Jersey safety shape, joined end to end by a pin through steel loops. A temporary barrier drawn as a plain box, a run that stops with a bare end, or a K-rail number given without its source leaves the user a model that cannot be checked or is unsafe. This skill gives each fact with its source and the method for deciding when a crew needs a barrier, modeling K-rail, checking its distance from an edge, building its ends and checking the lanes beside it. The record of the K-rail in a project's model stays in its own folder in `records/`.

Give every end design, every check of the clear area and every lane-width result its status: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction."

## Check these two things first

A mistake in either one can put people in danger.

**May the project use K-rail?** State the date on which the project is advertised, because that date decides. K-rail may not be installed on a project advertised after 31 December 2026 (source 10, section 12-3.20C(2)(c), page 178). Such a project needs a temporary barrier that meets at least Test Level 3 of MASH, the Manual for Assessing Safety Hardware: Cross Bolt, CAL F-23, or a system on the Caltrans Authorized Materials List. K-rail is the only system that is exempt from MASH (source 10, section 12-3.20B(1), page 170), and it does not pass the MASH crash tests (source 11, B.5, page 87). A project advertised on or before 31 December 2026 may use K-rail until its construction contract is complete (source 3, page 3; source 12, memo of 7 May 2026, page 1). By the same memo, pages 1 and 2, work under an encroachment permit needs a MASH barrier when its plans are submitted on or after 1 January 2027, and any other work on a State highway needs one when the barrier is placed on or after that day.

**How far must K-rail stand from an edge or an object?** The clear area width is the least width behind the barrier, measured at a right angle from the toe, the bottom edge of the barrier, on the side away from traffic. Keep objects, stored material and machines out of it when no one is working (source 10, section 12-3.20A(2), page 169). It ends at a drop-off, or at the top of a slope steeper than 4:1 (source 3, page 1, Figure 13.1.2-2). The height difference is the depth of that drop-off or slope, measured down from the top of the pavement or the deck (source 10, page 169; source 3, page 2).

Each number of this table stands in both documents: source 10, section 12-3.20C(1), page 175, and source 3, Table 13.1.4-1, page 4. Only source 10 says that the 2 stakes or bolts stand on the traffic side.

| How each 20 ft section is held | Height difference of 3 ft or less | More than 3 ft, up to 8 ft | Edge of a bridge deck, or more than 8 ft | Fixed object, falsework or temporary support |
|---|---|---|---|---|
| Free-standing | 2 ft | 3 ft | 8 ft | 7 ft |
| 2 stakes or 2 anchor bolts, on the traffic side | 1 ft | 1 ft | 3 ft | 4 ft |
| 4 stakes or 4 anchor bolts | N/A | N/A | 3 ft | 3 ft |

- Stakes and bolts do not allow a distance shorter than the one in their row. Held in any way, K-rail needs at least 3 ft to the edge of a deck or to a drop of more than 8 ft.
- N/A means that the table gives no width, and neither document explains it. Do not read it as zero. Treat 4 stakes or bolts beside a height difference of 8 ft or less as not allowed until the engineer of record says otherwise, and do the same with a way of holding K-rail that has no row, such as stakes in every other section.
- The width to a footing of falsework or of a temporary support can be 2 ft less (source 10, page 175, note a). Caltrans expects to remove this allowance (source 3, page 5, note a).
- The ground of the clear area should be 10:1 or flatter, on pavement or a firm, stable, compacted surface that matches the surface under the barrier, so that the barrier can slide when it is hit (source 11, B.6(2), page 89).
- Every other barrier has its own row in source 10, pages 174 and 175. At the edge of a deck, Cross Bolt needs 5 ft free-standing and 2 ft with its stakes or bolts, and CAL F-23 needs 8 ft and 2 ft; both are 2 ft wide (source 3, page 4). Take the row from source 10, because source 3 gives other numbers for REBLOC and HighwayGuard.
- Do not use the shorter distances of older documents: "approximately two feet" to a drop-off, from a Caltrans memo of April 1990 that is now Appendix A of source 3, and 75 mm (3 in) to an excavation, from crash tests beside an excavation about 2 ft deep (source 1, pages 7 and 67). Source 3, page 1, sends all bridge and earth retaining projects to source 10.

**The table does not say that the crew is safe.** Its widths are for the safety of the traveling public at times when no construction is under way (source 3, page 3). Caltrans permits work in the clear area during working hours, in one area at a time if possible (source 11, B.7(1), page 91), and the clear area is the space that K-rail slides into when it is hit. So when a line meets the table, report that it meets the table and which crew works in that space, and do not report that the crew is safe.

**When a section is nearer than the table allows,** do not report the line as right, and do not settle it by adding stakes or bolts to the model, because the table checks a line and does not design one. List each such section with its distance, what is behind it, how it is held and the width that the table asks for. Name what could meet the table: move the line and check the lane width again, hold it in another way, use another barrier, or make the drop smaller. Write "clear area not met" and "not designed" in the properties of the line and in the report. The engineer of record chooses. If the width cannot be met, a shorter distance needs an Exception to Traffic Safety Systems Standards, approved by the District Traffic Safety Engineer (source 11, B.7(1), page 91). The special provisions of the project rank first, then its plans, then the Standard Specifications (source 10, section 5-1.02, page 39).

## Facts and their sources

Each fact names its source from the list at the end. A number that this skill works out is marked derived. Caltrans's details of K-rail are on Standard Plan T3A (source 9). Its numbers were not checked for this table, and its 2026 edition was not read. When it is at hand, take the numbers of this table from it and update this skill. Take no distance to an edge from it, because the Standard Specifications rank above the Standard Plans (source 10, section 5-1.02, page 39).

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

Derived top width: 24 in, less twice the runs of the two slopes, 10 in / tan 55 degrees = 7.00 in and 19 in / tan 84 degrees = 2.00 in, leaves 6 in.

Keep at least 31.5 in from the working grade to the top of the barrier, and do not pave within 2 ft of its face. K-rail is 32 in high, so a lift of more than 0.5 in against it leaves it too low (derived). To pave under it, remove it and set it again. A lower barrier needs the same exception as a clear area that is too narrow (source 11, B.7(4), page 92).

## Where K-rail is used

- K-rail stands between traffic and the work, beside an excavation, or in a narrow median: sources 1, 2 and 3. A temporary barrier is for uses of less than five years: source 3, page 3.
- At falsework, a temporary barrier stands on both sides of a vehicle opening and starts 150 ft in advance of the falsework. At other falsework less than 12 ft from the edge of a traffic lane, it is installed if the Engineer, Caltrans's resident engineer for the contract, orders it: source 10, section 12-4.03C(2), page 207.
- An excavation, stored material, or a height difference of more than 0.15 ft that the work makes needs a temporary barrier or another authorized protection when it is within 15 ft of an open traffic lane: source 10, section 7-1.04, pages 92 and 93, with its exceptions.

### When a crew needs a barrier

Where a plan puts a crew beside traffic, check whether the crew needs a barrier, because a plan can show cones where Caltrans requires one. Source 20 gives the check for State highways, and source 11, B.6, page 88, sends the designer to it. Source 20 calls the barrier positive protection: a device that contains or redirects a vehicle, which is a temporary barrier or, for short work, a mobile barrier or a stationary impact attenuator vehicle (pages 3 and 18). Cones are not positive protection.

1. Positive protection is required where the posted speed is over 45 mph and the crew has no escape route, at falsework and temporary supports, for bridge widening and bridge rail replacement, and at the excavations, the stored material and the height differences in the list above (source 20, pages 3 and 13, with more cases).
2. Score any other work, one activity at one location at a time. Take one value from each row and add the five (source 20, Form CEM-1302, page A-3, with the durations of page 18).

   | Factor | 10 points | 8 points | 6 points | 3 points | 0 points |
   |---|---|---|---|---|---|
   | Duration of the work | over 6 months | 3 to 6 months | over 3 days, under 3 months | over one day and up to 3 days, or over 1 hour at night | within one day, or moving |
   | Distance from the crew to the open lane | 0 to 6 ft | | over 6 ft, up to 15 ft | over 15 ft, up to 30 ft | over 30 ft |
   | Posted speed before the work | 55 mph or more | | 40 to 50 mph, or a pilot car at any speed | 30 or 35 mph | 25 mph or less |
   | Traffic volume, as level of service | E | | D or F | C | A or B |
   | Location | a bridge or tunnel, a drop-off of 2 ft or more, a fill or cut steeper than 2H:1V, or no escape route | | barriers or other things in the way, with a reasonable escape route | a viable escape route | open, with several escape routes |

3. At 36 points or more, positive protection is required. At 20 to 35, it is used where possible, or other measures must reduce the crew's exposure. Under 20, the bulletin asks only for standard temporary traffic control, which can be cones, and the project engineer may still choose a barrier (source 20, pages 16 and 21). Cones stop nothing at any score.
4. Take the distance, the drop-offs and the slopes from the model, and the duration, the posted speed and the level of service from the schedule and the plans. When the record lacks one, name it, and give the score at its lowest and at its highest value.
5. Report the score as a check. The project engineer makes the determination and seals it on Form CEM-1302 (source 20, page 22). To leave out a barrier that is required, an exception must be approved by the Deputy District Directors of Traffic Operations and of Construction (page 21). Which barrier the project may use follows from its advertise date, in the first section.

Where two or more lanes run beside the work and no barrier protects the crew, the lane next to the work is closed when the work is on the traveled way within 6 ft of that lane, off the traveled way within 6 ft of its edge at a posted speed of 45 mph or more, or within 3 ft of its edge at a lower speed (source 10, section 12-4.02C(4), pages 199 and 200, with its exceptions).

## How K-rail behaves when hit

- The crash tests below used a pickup truck of about 2,000 kg (4,400 lb), and one used an 820 kg sedan, at about 100 km/h (62 mph): source 1, pages 9 and 66; source 4, page 23. They do not show how far a heavier vehicle, such as a semi truck, moves K-rail.
- With four stakes in every section, on asphalt pavement, the top of the K-rail moved 260 mm and the rail kept a permanent set of 70 mm in a Caltrans crash test under NCHRP Report 350, the crash-test procedure of the National Cooperative Highway Research Program: source 4, page 9.
- Stakes without caps gave no uplift resistance: the sections rotated about the stakes on the side away from the impact, and the vehicle climbed the face. Stakes with caps stopped this: source 1.
- Stakes do not stop K-rail from moving toward an excavation. In two crash tests beside an excavation about 2 ft deep, K-rail with two capped stakes in each section, on the traffic side, moved 350 mm (14 in) and ended 280 mm (11 in) over the edge, and K-rail with four capped stakes in every other section moved 670 mm (26 in) and broke a stake near the edge out of the pavement. The report accepts the first result and rejects the second: source 1, pages 7, 37, 45, 57 and 66.
- No source read for this skill gives the deflection of K-rail without stakes. Give no number for it, and take the room behind K-rail from the clear area table, not from a deflection.

## The K-rail type in an IFC file

Model K-rail as one type with one representative section, and make every section an instance of it. The type then holds the facts once, every section shares its geometry, a change to the type changes every section, and the file stays small.

1. Make an IfcWallType named K-rail, with the predefined type PARAPET and the element type Temporary Railing (Type K). IfcWall with PARAPET is a barrier wall. Use the class the model gives its other barriers, so that K-rail stays with them in the viewer's IFC Type panel (skill ifc-layer-structure-type).
2. Give the type one representation map: the New Jersey profile in its x-y plane, with x across, y up and the center of the base at the origin, extruded 6,045 mm along z. In meters, the profile's eight corners are (±0.305, 0), (±0.305, 0.0762), (±0.1272, 0.3302) and (±0.0764, 0.8128). The profile's area is 0.2545 m², and one section's volume is 1.538 m³, both derived.
3. Give the type a property set named K-rail, with the facts of the table and a pointer to this skill.
4. Declare the type in the project, through IfcRelDeclares, so that the type belongs to the project.
5. Type each element that holds K-rail by the K-rail type, through IfcRelDefinesByType, in one of the two forms of the next section.
6. Leave out the pins, the loops, the stake holes, the lifting holes and the scuppers. The model shows where the barrier stands and what space it takes, and these parts change neither.

## How a line is held

A model may hold a line of K-rail in either of two forms. Both are correct when every section is an instance of the one K-rail type, and a section's frame is the same in both: its origin at the start of its base center line, its z axis along its chord, its x axis across the chord and horizontal, and y = z × x.

- **Mapped line.** One element holds the whole line. Its body is a mapped representation with one IfcMappedItem per section; each mapped item's transformation operator gives the section's frame in the element's own coordinates (Axis3 = z, Axis1 = x, Axis2 = y, the local origin at the section's start less the element's placement). This is the form this skill lays, with `scripts/lay_k_rail.py`.
- **Section elements.** One element per section, each typed by K-rail, with the section's frame as its placement. A model whose sections were placed one by one in an authoring tool holds this form.

The same task differs by form:

| Task | Mapped line | Section elements |
|---|---|---|
| Count sections | count the mapped items | count the elements |
| Move a section | change its mapped item's operator; the line element keeps its GlobalId | change the element's placement; keep its GlobalId |
| Add a section | add a mapped item to the line's body | copy a neighboring section, so that it keeps its stakes and property sets |
| Color by section | not by element color, which applies to the whole line; the schema lets an IfcStyledItem style one mapped item, but a viewer may draw the shared map's style instead | color each element |

Find which form a model holds before any edit, and do not convert one form to the other unless the task needs it, because a conversion makes new elements or deletes old ones. A mapped line that must be colored by section is converted first, or used only as the other side of a measure; style its mapped items only after checking that the viewer shows the colors.

## Laying sections along a line

1. Take the line: the center line of the barrier's base, with its grade, from the element's own geometry. Take its z values from the model, not from the plans (skill origin-point-ifc). Join pieces of a line that meet end to end into one line, so that no two sections overlap where the pieces meet. A barrier exported as a triangulated surface model, a box swept along the line, has its vertices in cross-section stations along the element's long axis, and each station gives a point of the line: the mean of its x and y, and its least z.
2. Count whole sections: n = 1 + round((L - 6.045 m) / 6.096 m), where L is the length of the line. Center the run of n sections, (n - 1) * 6.096 m + 6.045 m long, on the line, so that each end of the line moves by 5 ft or less.
3. Start a section every 6.096 m (20 ft) along the line. Each section is a straight chord, 6,045 mm long, from its start on the line, so the sections follow a curve as chords. A line of K-rail bends no tighter than a radius of 165 ft (50.3 m): source 11, B.5, page 87.
4. Keep each section's cross direction horizontal and its long direction on its chord, so that the section sits on the grade of the line.
5. Give each section to the piece of the line that holds the section's midpoint.

Example: a line 100 m long takes 1 + round((100 - 6.045) / 6.096) = 16 sections. Their run is 15 * 6.096 + 6.045 = 97.49 m long, so each end of the line moves 1.26 m inward.

The script `scripts/lay_k_rail.py` makes the type (steps 1 to 5 of the type) and lays each line as a mapped line. Run it from the root of the repository with `python -I .claude/skills/k-rail/scripts/lay_k_rail.py FILE.ifc --line ID,ID --line ID,ID`, with one `--line` for each line of barrier and the IDs of the elements that hold it. It reads the file with ifcopenshell, edits it as lines, and prints each line's length, its number of sections and how far each end moves. Install ifcopenshell for reading with `pip install ifcopenshell`.

## Ends

A run of K-rail protects the work only between its ends. The approach end faces oncoming traffic and is a blunt concrete end that a car can hit head on, so Caltrans requires it to be tapered away from traffic or shielded by a crash cushion.

Terms:

- A **taper** moves the run away from the lane toward its end. Other Caltrans documents call it a flare or a skew (source 11, B.6(3); source 13, section 6F.85).
- The **approach end** faces oncoming traffic; the **departure end**, or trailing end, faces departing traffic (source 11, B.2; Revised Standard Plan RSP T3G2, source 9).
- The **approach zone**, the **work area** (source 10 says protected area) and the **departure zone** make up the length of the run (source 10, section 12-3.20A(2), page 169). A run of K-rail is at least 160 ft long at a posted speed over 45 mph, and at least 120 ft at 45 mph or less (page 176).

### The approach end

Source 10, section 12-3.20C(1), pages 176 and 177, unless another source is named.

1. Offset the approach end at least 15 ft from the edge of the open lane, and stake or anchor it as the plans show. Taper the run toward the lane at the rate for the posted speed through the work zone:

   | Posted speed | Taper rate | Taper to 15 ft |
   |---|---|---|
   | 0 to 45 mph | 10:1 | 150 ft (45.7 m) |
   | 46 to 60 mph | 15:1 | 225 ft (68.6 m) |
   | 61 to 65 mph | 20:1 | 300 ft (91.4 m), 15 sections |

   Source 11, B.6(3), Table A, page 89, gives the same rates, with 20:1 over 60 mph. 20:1 serves any posted speed up to 65 mph.
2. Make the approach zone at least 60 ft long at a posted speed of 45 mph or less, and at least 100 ft long over 45 mph (page 176).
3. Where the 15 ft offset cannot be met, offset the barrier as far as the room allows. The room ends where the clear area width begins. Put at least 20 ft of barrier at the approach end, parallel to the road, and install an authorized temporary crash cushion at that end. Where the barrier stands within 1 ft of the traveled way, set the crash cushion and those 20 ft of barrier 2 ft away from the traveled way. Stake or anchor the barrier as the plans show. On asphalt, source 11, B.6(4), page 90, asks for 4 stakes in each K-rail section of those 20 ft; where a height difference of 8 ft or less lies behind them, the clear area table gives no width for 4 stakes, so report it.
4. Put the barrier on concrete or asphalt concrete pavement, on a firm, stable surface that bears it evenly (pages 176 and 178). Under staked K-rail the asphalt concrete is at least 4 in deep (source 1, page 67). Where the ground beside the lane falls away, the taper needs a paved pad at the lane grade. Mark the pad "not designed": no source read for this skill gives the cross slope on which K-rail may stand.
5. A sloping terminal panel is not an end treatment: source 3, Appendix A, page 9, says it is no longer acceptable.

### The departure end

- Place a departure zone at least 60 ft long beyond the end of the work area (source 10, section 12-3.20C(1), page 176). For K-rail that is 3 sections; laid to whole sections from the last section's end, it is often 4.
- On a two-way road the trailing end also faces traffic and is treated as an approach end: a taper with a crash cushion (source 3, Appendix A, page 10). At a falsework opening with two-way traffic, source 10, section 12-4.03C(2), page 207, puts crash cushions at the departing end when the barrier is less than 6 ft from the edge of a lane.
- No source read for this skill gives a rule for the departure end on a one-way road beyond the 60 ft departure zone.

### Type K, MASH and crash cushions

- Crash cushions, temporary barriers and end treatments on projects advertised on or after 1 January 2027 must be MASH 2016 (Caltrans memo of 7 May 2026, source 12).
- Standard Plan T2, "Temporary Crash Cushion, Sand Filled (Shoulder Installations)", defines array TS14: 14 sand modules, 13,200 lb in all, for 45 mph or more, on shoulders 8 to 15 ft wide, with traffic on one side only; it is tested under NCHRP 350, not MASH (source 9). On a shoulder narrower than 8 ft, T2 Note 6 calls for another approved cushion.
- The Caltrans list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX dated 20261009, source 12) holds ABSORB-M, ABSORB-RZ, ArmorBuffa, Big Sandy, Energite III Modified sand barrels, QUASH, REACT M, SLED, SmartPod and Tau-XR. TAU-II, QuadGuard, Smart Cushion and ABSORB 350 are not on it.
- ABSORB-M, TL-3: Caltrans approval letter of 7 December 2023, for temporary installations (source 14). Vendor sheets give about 21 ft (6.40 m) effective length, 7.22 m from nose plate to transition strap, 24 in (0.61 m) wide and 42 in (1.07 m) high (source 15). Its width equals the K-rail base, so it sits in line with the run on a narrow shoulder. Check these numbers against the Lindsay installation manual, which was not read for this skill, before relying on them.

### K-rail on a bridge deck

A run of K-rail stands on a bridge deck when its work area begins at or near the bridge end, because its approach end needs its taper, its parallel length and its crash cushion upstream of the work area. Keep the clear area width to the exposed edge of the deck: 8 ft for free-standing K-rail, 3 ft for K-rail held by anchor bolts. Where a permanent barrier stands on that edge, measure to its near side too and report both distances, because no source read for this skill says which column of the table applies there. Hold K-rail on a deck by anchor bolts and not by stakes, because stakes are for asphalt concrete pavement (source 10, page 169). The anchor comes from the plans: the table of anchor depths in source 10, page 177, has no row for K-rail, and Standard Plan T3A of 2026 was not read. An anchor ends at least 1-1/2 in above the bottom of the deck, and no hole goes into the top of a beam or girder, an expansion joint or a drain (source 10, pages 176 and 177). To explain why a temporary barrier stands on a bridge, name the work area it protects and the rule that puts its approach end there. A bridge barrier is not K-rail but the permanent barrier of the bridge; what it is, which deck edges take one and how to model it are in the section "Bridge barrier" of the root `README.md`.

### Building the ends

1. Find every run of temporary barrier and its two ends. For each end, say what it faces: approaching traffic, departing traffic, or construction traffic only, such as a haul road. Take the direction of travel from the plans.
2. Measure, from the model, the end's offset from the lane edge and the room beyond it: the lane, the shoulder, a drop-off or deck edge, walls, forms, kickers and haul roads. Take the clear area width off that room. Measure the ground across the taper, not only under the line, because a taper moves the K-rail off the lane's grade.
3. Take the posted speed and the advertise date from the plans or the project record. If the record lacks them, ask for them before choosing a barrier or a taper rate.
4. Lay out the approach end and the departure end by the steps above.
5. Build each end as one change that one undo takes back. Move and add sections as the table in "How a line is held" says for the form the model holds.
6. Model the crash cushion as an IfcImpactProtectionDevice with the predefined type CRASHCUSHION and a box of its envelope, where the authoring tool's library has no crash cushion; name it "Crash cushion" and give the product, its MASH status and its envelope in its properties. Model a pad as an IfcEarthworksFill named "K-rail pad" with an IfcPavement on it, and record "not designed" in the properties of both. A Name says the Object only (skill ifc-element-naming, rule 2); a status or a size in a Name is not found by a search on the Object.
7. Read back every changed section and check: the joints between sections (about 51 mm), the distance from the toe on the traffic side to the lane edge, the clear area width from the other toe to a deck edge, a drop-off, a slope, an edge barrier, the kicker feet and the haul road, and any element whose top lies above the K-rail base. `scripts/clear_area.py` measures the distance to drops and slopes for every section of a line and compares it with the table; its header says how to run it and what it does not see.
8. Report what each end faces, the rule applied with its source and page, the changes made, what was read back, and what is not designed.

## Clear width and lane width

### The tiers

Lane width = clear width between the two K-rail lines ÷ number of lanes. Each section takes the tier of the lane width at that section.

| Tier | Lane width | What it means | Color (RGB) | Source |
|---|---|---|---|---|
| 1 | 12 ft or more | the standard minimum lane width on multilane highways | green (0, 170, 0) | 16 |
| 2 | 11 to 12 ft | temporary reduction to 11 ft in staged construction, with no committee concurrence | orange (255, 140, 0) | 17, 18 |
| 3 | 10 to 11 ft | under 11 ft, down to the 10 ft minimum: the two district committees must concur | yellow (255, 220, 0) | 17, 19 |
| 4 | under 10 ft | below the 10 ft minimum: the lane is closed, a no go | red (220, 0, 0) | 19 |

- Source 16, Index 301.1, says the minimum lane width on two-lane and multilane highways "shall be 12 feet", with 11 ft allowed only in urban areas and rural main streets.
- Source 17 says that lane width reductions during construction to less than 11 ft require concurrence from the District Safety Review Committee and the District Constructability Review Committee; a reduction to 11 ft is not under that rule. Source 18 is an SR 99 job that narrowed lanes from 12 to 11 ft during staged construction.
- Source 19, Section 6N.07, gives the 10 ft minimum: a lane beside the work should be closed unless 10 ft of it remains, and on a State highway the 9 ft option does not apply.
- So a section in tier 1 or 2 needs no committee; a section in tier 3 needs the two committees to concur; a section in tier 4 cannot carry that number of lanes, so a K-rail line moves or a lane is dropped there.

### Measuring

1. Take the two K-rail lines that bound the lanes, from the model, not the plans. Color a line of section elements section by section; use a mapped line as the other side, or convert it first ("How a line is held").
2. For each section of the line to color, take points along its center line, from the section's frame: its start and the point 6.045 m along its z axis.
3. The clear width is the least plan distance from those points to the other line's vertices, less half the base, 0.305 m. That is the distance from this section's traffic-side base edge to the other K-rail's facing base. It leaves no shy distance and no shoulder.
4. Where a line of K-rail has traffic on both sides, first take its setback off the clear width: 2 ft from each toe to the edge of the traveled way (source 10, pages 176 and 177). For lanes under 11 ft, the District Traffic Safety Systems Coordinator is asked whether more is needed (source 3, page 8). Then divide by the number of lanes and take the tier.

The script `scripts/lane_width_tiers.py` does steps 2 to 4, but it does not take off the setback. Run it from the root of the repository:

```
python -I .claude/skills/k-rail/scripts/lane_width_tiers.py SECTIONS.json BARRIER.npy LANES OUT.json
```

SECTIONS.json is a list of `[name, start, end]` per section, exported from the model; BARRIER.npy is the other line's world vertices (ifcopenshell.geom with `use-world-coords`). The script prints the count in each tier and the narrowest clear width, and writes each section's clear width, lane width, tier and color. Color each section from OUT.json in one change that one undo takes back, and read one colored section back before reporting.

## Changing an IFC file

- Edit the file as lines, and never save it through ifcopenshell (AGENTS.md, section "How to edit one line of an `*.ifc` file"). Reading it with ifcopenshell changes nothing.
- To give an element its K-rail body, replace its IfcProductDefinitionShape line so that the line points to the new mapped representation. Leave the old geometry lines in the file, unreferenced: their points can be shared with other elements, so deleting them can break another element.
- Before adding a line of K-rail, check that no K-rail line already stands on the same edge. Two lines on one edge overlap.
- Keep each changed element's GlobalId, name, class, floor and property sets.
- Before handing over the file, check that ifcopenshell.validate finds no errors, that no reference points to a deleted line, that each element's volume equals its number of sections times the volume of one section, and that an end view shows the New Jersey shape and a side view shows the joints.

## Check before answering

- The advertise date is stated, and it allows the barrier that the line uses.
- The answer names the crew behind each line of K-rail, and it does not call the crew safe because the line meets the clear area table.
- A crew beside traffic with no barrier has a score from source 20, or the answer names what the score still needs.
- Each section meets the clear area table, or the report lists it as "clear area not met, not designed" and says that the engineer of record decides.
- A K-rail number names its source or is marked derived.
- Every section is an instance of the one K-rail type, the form of each line is named, and each line holds whole sections laid every 20 ft.
- Each end names what it faces and its rule with source and page; an approach end short of 15 ft has a crash cushion; the departure zone is at least 60 ft; the MASH status is stated; every new or moved section was read back.
- A clear width is measured base edge to base edge from the model, with the lane count of the request and less the setback of a line with traffic on both sides; each tier names its source; colored sections read back with their color; the report says what each tier needs: no committee, the two committees, or a change to the K-rail or the lanes.
- The file was edited as lines, and a design result carries the status line.

Re-read a page of a source before relying on its page number in a deliverable.

## Sources

1. Caltrans, Roadside Safety Research Group. Development of Staking Configurations for K-Rail. Report FHWA/CA/MI-2006/21, December 2008. Read in part on 31 December 2026. Take no distance to an excavation from it: its 75 mm (3 in) is older than the table. https://dot.ca.gov/-/media/dot-media/programs/research-innovation-system-information/documents/f0017259-staking-k-rail-report-v2.pdf
2. Caltrans. Development of Staking Configurations for K-Rail. Research page. https://dot.ca.gov/programs/research-innovation-system-information/roadside-safety-research-group/staking
3. Caltrans. Bridge Design Memo 13.1, Temporary Barrier Systems, December 2025, with Appendix A, Memo to Designers 14-19, April 1990. Read again on 31 December 2026. Take no distance to a drop-off from Appendix A: its two feet are older than the table. https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/bridgedesignmemos/13/202512bdm1301-a11y.pdf
4. Caltrans. Compliance Crash Testing of K-Rail Used in Semi-permanent Installations. Report FHWA/CA/OR-99/07, October 1999. Read in part on 31 December 2026. https://dot.ca.gov/-/media/dot-media/programs/research-innovation-system-information/documents/final-reports/50k-semi-permanent-a11y.pdf
5. Compliance Crash Testing of the Type 60K Concrete Barrier. Report. https://wsdot.wa.gov/publications/fulltext/design/roadsidesafety/calfinalreport.pdf
6. The Jersey Barrier. Invention & Technology. https://www.inventionandtech.com/content/jersey-barrier-0
7. Task Force 13. Cast-In-Place Concrete Barriers, 14 May 2021. https://tf13.org/wp-content/uploads/2021/12/MASH-Concrete_May-14-2021.pdf
8. Eiffel Trading, a vendor. What are California Temporary K-Rail Specifications? https://www.eiffeltrading.com/blog/post/what-are-the-california-temporary-k-rail-specifications
9. Caltrans. Standard Plans, 2024 edition, sheets T1A, T1A1, T1B, T2, T3A, T3B, T5 and Revised Standard Plan RSP T3G2. Read on 1 December 2026. The 2026 edition, in force since 19 October 2026, was not read for this skill: read its sheets T2, T3A and T3B before relying on what this skill takes from them. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2024-standard-plans-locked-a11y.pdf
10. Caltrans. Standard Specifications, 2026 edition, sections 5-1.02, 7-1.04, 12-3.20, 12-4.02C(4) and 12-4.03C(2). Read on 31 December 2026. It is for projects submitted on or after 19 October 2026, and an older contract keeps the edition that it names. Caltrans updates it in April 2027, so read the table and the date rule again after that. https://dot.ca.gov/-/media/dot-media/programs/design/documents/2026_stdspecs---dor.pdf
11. Caltrans. Traffic Safety Systems Manual, April 2025, Appendix B. Read on 1 December 2026, and B.3, B.6, B.7 and the K-rail part of B.5 again on 31 December 2026. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/safety-devices/20250404-tssm-a11y.pdf
12. Caltrans. MASH implementation memos of 23 December 2016 and 7 May 2026, and the list "Caltrans Approved MASH Temporary Crash Cushions" (XLSX, 20261009), on the Caltrans MASH page. Read on 1 December 2026. The list "Temporary Barrier Systems, MASH" on the same page names barriers that can take the place of K-rail; it was not read.
13. Caltrans. California Manual on Uniform Traffic Control Devices, 2014 edition, Revision 8, sections 6F.85 and 6F.86; 2026 edition, sections 6M.02 and 6M.05. Read on 1 December 2026.
14. Caltrans. ABSORB-M approval letter, 7 December 2023. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/mash/ABSORB-M-Approval-Letter-12-07-2023-a11y.pdf
15. Lindsay, ABSORB-M product information sheet (https://getbarricades.com/wp-content/uploads/2018/07/absorb-m-product-information-august-2019.pdf), and CSP Pacific, ABSORB-M crash cushion (https://www.csp.co.nz/products/absorbm-crash-cushion), vendor pages. Read on 1 December 2026 through a web search, not in full.
16. Caltrans. Highway Design Manual, Chapter 300, Geometric Cross Section, 29 September 2023, Index 301.1, Lane Width. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-092923-a11y.pdf
17. Caltrans. Transportation Management Plan Guidelines, November 2015, section D5, Lane Modifications, page 16 of the PDF. Read on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/tmp/tmp-guidelines-a11y-v2.pdf
18. Caltrans District 3. News release 21-112, Restrictions Continue on Oversize Loads on Highway 99 in Live Oak. Read on 1 December 2026 through a web search, not in full. https://dot.ca.gov/caltrans-near-me/district-3/d3-news/d3-news-release-21-112
19. Caltrans. California Manual on Uniform Traffic Control Devices, 2026 Edition, Chapter 6N, Section 6N.07, Work on the Shoulder with Minor Encroachment, page 1331. Read on 2 December 2026. https://dot.ca.gov/-/media/dot-media/programs/safety-programs/documents/ca-mutcd/2026/2026-camutcd-2026-6n-a11y.pdf
20. Caltrans. Design Information Bulletin 91-02, Guidelines on the Use of Positive Work Zone Protection (PWP) and Mitigation Measures, 20 February 2026, with Form CEM-1302. Read in part on 31 December 2026. It is for projects whose plans, specifications and estimate are delivered on or after 20 February 2026 (its memo, page 3). An older project may fall under an earlier version, which was not read. https://dot.ca.gov/-/media/dot-media/programs/design/documents/dib-91-02--a11y.pdf
