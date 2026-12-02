# RW3 gore haul road

The haul road in the gore beside Retaining Wall 3 (RW3) of the MER99 corridor model, from the south-east end of the wall to ramp 1. It was laid out with the author on 1 December 2026 by the method of the skill `haul-road`. This folder holds its project file, the inputs of the scripts and this record.

Status: a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction.

## Rebuild

From the root of the repository:

```
python -I .claude/skills/haul-road/scripts/lane_edge.py records/rw3_haul_road/project.json
python -I .claude/skills/haul-road/scripts/room_to_krail.py records/rw3_haul_road/project.json
python -I .claude/skills/haul-road/scripts/haul_road.py records/rw3_haul_road/project.json
```

On 2 December 2026 these commands, run from the root, gave a lane edge, a room table, a profile and solids identical to the run of 1 December 2026 (the results below).

## The files

| File | What it is |
|---|---|
| `project.json` | the values of this road for the scripts: the model, the lane #388978, the ground elements, the datum, the end station and the files below |
| `face.npy` | the front (exposed) face line of RW3, rows [x, y, z, top, s], s the station along the face from its south-east end |
| `feet.npz` | the kicker feet of the wall forms along the whole wall: `fk_xyz` on the front face, `bk_xyz` on the back face, 388 each |
| `krail_gore2009.json` | the K-rail sections beside the road, in the gore |
| `krail_g38.json` | the K-rail sections on the gore-side edge of lane G38-01 |
| `terrain_before_road.npz` | the ground before the road: the terrain "SR 99 NB terrain" (GlobalId `3aAf5K3bv2iho1j4VNd9re`, #384518 in r2) after the heel cut of design 3 |
| `lane_edge.npy` | the gore-side edge of lane G38-01, written by `lane_edge.py` |
| `haul_profile.json` | the road's profile, written by `haul_road.py` |

The inputs were copied on 2 December 2026 from the working files of the sessions that made them; `feet.pkl` and the terrain pickle were written as `.npz` with the same values. `haul_road.py` writes the solids to `rw3_haul_meshes.pkl` in the temp folder.

## The author's words

- Access: "access road enters at the north-west end past the K-rail ... flaggers stopping traffick on the ramp to back trucks up the haul road: there is no turnaround". So the trucks back in from the ramp, and the road has no turnaround and no apron.
- Length: "continue the haul road through the end of the wall and continue to the ramp 1".
- The end: the road "runs under the lane which it should just merge into the lane", and then it "still goes under the lane G38-01 and ends at the shoulder G44-01, it needs to end at the lane".

## The lane

On 1 December 2026 the agent took #389510, "2009 NB to ramp 1 lower", for the ramp 1 lane; the author said "it isnt on the lane at all: its in a dranage ditch" and "this is the lane G38-01". G38-01 is #388978 in `merced_sr99_lexo_ifc43_preliminary_r2.ifc`. G44-01 is the shoulder beyond it.

## IFC structure, 2 December 2026

The author asked why the haul road's IFC structure did not show in Lexocad's IFC Structure pane, and said: "please fix these IFC structures that are not reprresented in Lexocad and make the Site/Building/Floor etc".

- Before: Site (1) / IfcRoad "Haul road RW3 gore" / IfcRoadPart "Haul road RW3 gore, construction access", made by the skill `haul-road` up to v0.5. The pane lists sites, buildings and storeys, and the IfcRoad was the only spatial element of the model that was none of these. cadwork's knowledge base names only storeys as the pane's content (Lexocad manual 3.1, IFC Struktur, https://kb.cadwork.ch/de/lexocad/manual/1389/ifc-struktur, read on 2 December 2026); no cadwork page read says outright that the pane leaves out IfcRoad.
- After: Site (1) / IfcBuilding "Haul road RW3 gore" / IfcBuildingStorey "Haul road RW3 gore, construction access", with the same 44 elements: "Haul road pavement", "Haul road cut", "Haul road fill" and 41 IfcCourse "Aggregate base course 4.3 m x 0.30 m, segment". No element moved in space. The IfcRoad and IfcRoadPart were removed. Lexocad refused their GlobalIds for the new building and storey, so these have new GlobalIds.
- Lexocad transaction 10 in the open document, saved as `C:\Users\peter\Documents\merced_sr99_rw3_design7.lxz`, 127,344,324 bytes, at 02:19:13 on 2 December 2026; design6 was not changed. Read back after the save: no IfcRoad, IfcRoadPart or other facility left, and 36,799 elements, as before.
- design7 is not the model. The author said "STOP MAKING NEW DESIGNS" and "design 6", and then, of the work saved in design7 and design8, "Redo them in 6". On the author's "Yes, redo in 6", the move was made again in `merced_sr99_rw3_design6.lxz` (Lexocad transaction 1, with the same 44 elements and none moved in space) and saved over design6 at 03:37:52 on 2 December 2026.
- The author then corrected the storeys in design6, before that save. The building "Haul road RW3 gore" holds three storeys: "embank" with "Haul road fill", "surface" with "Haul road pavement", and "aggregate base" with the 41 IfcCourse segments. "Haul road cut" is in Embankment 1950 / Northbound embank cut 2. The storey "Haul road RW3 gore, construction access" is gone.
- Not changed: the empty storey "Haul road" under the building "Retaining Wall 3 NB east".

## Room to the K-rail

With the K-rail on the gore-side edge of G38-01 (`krail_g38.json`), the room from the road's wall-side edge to the K-rail clearance line is 16 to 19 m to s 150, about 5 m at s 299, 4.47 m at s 309 and less than nothing at s 413. So a 4.3 m road fits behind that K-rail only up to about s 313. Past it, the road meets the lane, and the K-rail sections along that stretch (sections 100 to 117 of `krail_g38.json`) stand across the road. Opening the K-rail there is not yet decided.

## Ground and end

- Where no surface is modelled, the ground is flat at z 50.05 (`datum_z`), an assumption: the top edge of #390043 at the ramp 1 tie-in.
- Past the wall's north-west end, the road runs straight on along the last face segment to the 2009 ramp 1, to s 463 (`s_end`), the top edge of #390043.
- The surfaces #393069, #389510 and #390043 stand in for ground that the terrain does not cover (`ground_elements`).

## Results of 1 December 2026

- 235 stations, s 5.7 to 461.3; road top z 49.41 to 52.74.
- Pavement 492 m³, cut 387 m³, fill 437 m³; every solid watertight.
- No point of the road more than 2 cm inside the lane, and the road top equal to the lane surface at the lane's edge.
- The clipping leaves vertical faces that hold back ground: up to 1.02 m high at s 168 to 176 (the jog), 0.30 m at s 57 and 0.22 m at s 6.

## Productivity and cost

492 m³ of pavement at 0.30 m by 4.3 m is 381 m of road, so 12 ft (3.66 m) holds 4.7 m³ (6.2 CY) of gravel, 3.7 m³ (4.9 CY) of cut and 4.2 m³ (5.5 CY) of fill. With the hours per 12 ft of the skill, the whole road, 104 pieces of 12 ft, takes about 36 h (4.5 shifts of 8 h) with crew A and about 73 h (9 shifts of 8 h) with crew B.

| Resource | Machine $/h (source 1) | Operator $/h, total rate (source 2 or 3) plus 10 percent labor surcharge (source 1) | Crew-hour $/h |
|---|---|---|---|
| Excavator, CAT 320, code 0310 | 103.77 | 98.64, Group 3 → 108.50 | 212.27 |
| Dozer, CAT D-6R XL, code 3815 | 138.68 | 97.26, Group 4 → 106.99 | 245.67 |
| Motor grader, CAT 140M, code 3266 | 185.67 | 100.12, Group 2 (finish blade) → 110.13 | 295.80 |
| Wheel loader, CAT 950, code 2270 | 104.71 | 97.26, Group 4 → 106.99 | 211.70 |
| Padfoot roller, CAT CP 563, code 8082 | 125.79 | 93.53, Group 7 → 102.88 | 228.67 |
| Smooth-drum roller, CAT CS 563, code 8083 | 121.77 | 93.53, Group 7 → 102.88 | 224.65 |
| Laborer, Group 1 | none | 69.31 → 76.24 | 76.24 each |

| Cost | Crew A | Crew B |
|---|---|---|
| Crew rate | 1,418.76 $/h, six machines | 665.64 $/h, two machines and three laborers |
| 12 ft of road | 0.35 h → about $497 | 0.7 h → about $466 |
| Whole road | 36 h → about $51,100 | 73 h → about $48,600 |
| Moving machines in and out | 6 × $926 → about $5,560 | 2 × $926 → about $1,850 |
| Whole road with moves | about $56,600 | about $50,400 |

A move is a truck tractor of 48,000 to 60,000 lb ($99.04/h) with a low bed B trailer, 8 tires per axle ($32.54/h) (source 1), and a driver at an assumed $100/h, for 2 h in and 2 h out: 4 h × $231.58 = $926 per machine. The driver's rate, the 2 h each way and the hours of production are assumptions; the rest is from the sources.

So crew B costs about $6,200 less, about 11 percent, over the whole road, and about $3,700 of that is the moves. For a short piece of road the moves decide it: 12 ft alone costs about $6,060 with crew A and about $2,320 with crew B.

The wage determination for operating engineers, NC-23-63-1-2026-1, expired on 28 June 2026, and the rate after that date was not read; take the current rates from DIR before using these numbers.

## Sources

Sources 1, 2 and 3 were read on 1 December 2026.

1. Caltrans. Labor Surcharge and Equipment Rental Rates, effective 1 September 2026 through 31 March 2027, and its workbook equip2026_intv2.xlsx. https://dot.ca.gov/programs/construction/equipment-rental-rates-and-labor-surcharge
2. California Department of Industrial Relations. General Prevailing Wage Determination NC-23-63-1-2026-1, Operating Engineer (Heavy and Highway Work), Area 1, which includes Merced County. Issued 22 February 2026. https://www.dir.ca.gov/OPRL/2026-1/PWD/Determinations/Northern/NC-023-63-1.pdf
3. California Department of Industrial Relations. General Prevailing Wage Determination NC-23-102-1-2026-1, Laborer and Related Classifications, Area 2, which includes Merced County. https://www.dir.ca.gov/OPRL/2026-1/PWD/Determinations/Northern/NC-023-102-1.pdf
