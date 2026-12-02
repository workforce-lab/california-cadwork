---
name: haul-road
description: "How to lay out, model and check a temporary haul road for construction access beside a retaining wall in the MER99 corridor model: where it runs, how wide, its profile, how it ends at a traffic lane, its surfacing and compaction, and the crews that build it and their estimated productivity and cost, each with its source or marked as a choice. Use this skill whenever the user says haul road, access road, construction access, work road, pioneer road or gore access; whenever concrete trucks, material handlers or flatbed trucks with wall panels need to reach a wall; and whenever an agent adds, changes or checks a haul road, its cut or its fill in Lexocad or in an IFC file. Use it even when the user does not say haul road."
---

# Haul road

v0.4, 1 December 2026

A haul road here is a temporary road that the contractor builds so that trucks and machines can reach the work: for the retaining wall RW3 of the MER99 corridor model, concrete mixer trucks, material handlers and flatbed trucks with wall panels, possibly a semi. It is formed by cut, by fill or by both. This skill gives the method that was worked out with the author on 1 December 2026, the author's corrections, and the facts on surfacing, compaction and equipment with their sources. A number with no source is marked as a choice of the agent or as recalled.

Every result that uses this skill carries the status of skill caltrans-wall-spec: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction."

## Ask the author first

Ask, before laying the road, where the trucks enter and how they turn. For RW3 the author said: "access road enters at the north-west end past the K-rail ... flaggers stopping traffick on the ramp to back trucks up the haul road: there is no turnaround". So the trucks back in from the ramp, and the road has no turnaround and no apron.

Find a lane, a shoulder or a ramp by the name the author gives it, such as G38-01, and read its geometry from the model. Do not take the nearest flat surface for the lane. On 1 December 2026 the agent took #389510, "2009 NB to ramp 1 lower", for the ramp 1 lane; the author said "it isnt on the lane at all: its in a dranage ditch" and "this is the lane G38-01". G38-01 is #388978 in `merced_sr99_lexo_ifc43_preliminary_r2.ifc`. G44-01 is the shoulder beyond it.

## Layout

1. **Wall-side edge.** Take the front kicker feet of the wall forms, the outermost foot in each 2.44 m bin along the wall, and offset that line by 1.2 m away from the wall. Push out any point that is closer than 1.2 m to a foot, so that the road clears every foot by 1.2 m and follows the jog of the wall. The 1.2 m is the agent's choice.
2. **Width.** 4.3 m throughout, the agent's choice. Do not widen the road at its end. The agent widened it into an apron at the end of an earlier lane, and the author asked "why do you wident the haul road?" and called it a mistake.
3. **Length.** Run the road the whole length of the wall and on to the ramp lane. The author said: "continue the haul road through the end of the wall and continue to the ramp 1". Past the wall's end, carry the wall-side edge straight on along the last segment of the wall face.
4. **The end at the lane.** End the road at the lane's edge. Do not run it under the lane or across it. Where the road reaches the lane, its top is the lane's surface, so that it merges into the lane. The author said the road "runs under the lane which it should just merge into the lane", and then that it "still goes under the lane G38-01 and ends at the shoulder G44-01, it needs to end at the lane". To do this, the script cuts the pavement, the cut and the fill with a tall prism over the lane's footprint and a 40 m band on the lane side of the lane's edge.
5. **Room to the K-rail.** Measure the room from the road's wall-side edge to the K-rail clearance line, 0.6 m from the K-rail's wall-side base edge (the 0.6 m is the agent's choice). For RW3, with the K-rail on the gore-side edge of G38-01 (krail_g38.json), the room is 16 to 19 m to s 150, about 5 m at s 299, 4.47 m at s 309 and less than nothing at s 413, where s is the station along the RW3 face from its south-east end. So a 4.3 m road fits behind that K-rail only up to about s 313. Past it, the road meets the lane, and the K-rail sections along that stretch (sections 100 to 117 of krail_g38.json) stand across the road. Opening the K-rail there is not yet decided.

## Profile and cross-section

| Item | Value | Source |
|---|---|---|
| Road top along the wall | ground less 0.2 m | the agent's choice |
| Road top past the wall's end | ground | the agent's choice |
| Road top on the lane | the lane surface, fitted across the width | the author, 1 December 2026 |
| Grade | 7 percent or less, by raising low points only | the agent's choice |
| Cross fall | 2 percent toward the K-rail | recalled |
| Surfacing thickness | 0.30 m | the agent's choice |
| Cut slope | 1:1, clipped 0.5 m beyond the wall-side edge | recalled; clip is the agent's choice |
| Fill slope | 1.5:1, clipped 0.6 m short of the K-rail | recalled; clip is the agent's choice |
| Ground with no modelled surface | flat at z 50.05 | assumption, the top edge of #390043 at the ramp 1 tie-in |

The clipping leaves vertical faces that hold back ground. On 1 December 2026 they were up to 1.02 m high at s 168 to 176 (the jog), 0.30 m at s 57 and 0.22 m at s 6. These retained edges, crash cushions at the K-rail ends and a swept-path check of a truck backing in are not designed.

## Surfacing and compaction

No Caltrans source read for this skill specifies a temporary haul road. The Caltrans Construction Manual says that the contractor "must choose the method for achieving the required compaction", and that the engineer must not direct it (source 1, section 4-1903E). So the surfacing and the compaction below are the agent's choice for the model, borrowed from the Standard Specifications for a permanent base.

- **Surfacing.** Class 2 aggregate base (AB), crushed rock or gravel, 0.30 m thick. The Construction Manual names Class 2 and Class 3 AB (source 2).
- **Layers.** Two layers of 0.15 m. Section 26 of the Standard Specifications limits a compacted layer of AB to 0.50 foot (0.152 m) (source 3).
- **Compaction of the AB.** At least 95 percent relative compaction, tested under California Test 231 (source 3, section 26-1.03E).
- **Fill below the AB.** Compacted in layers. Section 19-5.03B of the 2010 Standard Specifications asks for 95 percent relative compaction for embankment within 150 feet of a retaining wall footing not supported on piles, as Caltrans's foundation manual cites it (source 4). The haul road fill lies beside RW3, so take 95 percent. The current text of Section 19-5 was not read for this skill.
- **Water.** The Construction Manual says "Watering and compacting go hand in hand" (source 2). A water truck also keeps the dust down.
- **Model.** Give the pavement element the material "Class 2 aggregate base", and record the thickness, the layers and the compaction in its properties.

## Crews

Two crews of applied resources can build the road. Crew B is the author's crew and the default: the author said "we cant use all three unless absolutely required: excavator, dozer, motor grader", and gave the usual way: "the exacator would do all the excavation on embank -- then laborers would chain the gate on the 12yd dump trucks and sprad the rgavel with sovels before a smoothdrum smashes it all down". Crew A is the agent's first crew, with a machine for each step; use it only when the work absolutely requires the dozer and the grader, and say why.

| Resource | Crew A, machine for each step (the agent) | Crew B, one machine for the earthwork (the author) |
|---|---|---|
| Excavator | cut near the wall; load trucks | all the excavation: the cut, and the fill on the embankment |
| Dozer | rough grade; spread the fill and the gravel (source 5) | none |
| Motor grader | fine grade and cross fall; upkeep of the road (source 5) | none |
| Wheel loader | load gravel from a stockpile | none |
| Padfoot roller | compact the fill (sources 5, 6) | none |
| Smooth-drum roller | compact the gravel (sources 5, 6) | compact the fill and the gravel |
| 12 yd dump trucks | bring the gravel | bring the gravel; with the tailgate chained, the gravel spreads as the truck moves |
| Laborers with shovels | none | spread the gravel to grade, three laborers (the agent's count) |
| Water truck | moisture and dust (source 2) | moisture and dust (source 2) |
| Nuclear gauge | California Test 231 (source 3) | California Test 231 (source 3) |
| Flaggers | stop ramp traffic while trucks back in (the author) | the same |

Check vibration near the fresh wall and its forms before running a vibratory roller beside them (source 6).

### Estimated productivity for 12 ft of road

This is the agent's estimate. The hours are recalled rates, not taken from a source, so check them against the contractor's records or a cost guide before using them. The quantities come from the model of 1 December 2026: 492 m³ of pavement at 0.30 m by 4.3 m is 381 m of road, so 12 ft (3.66 m) holds 4.7 m³ (6.2 CY) of gravel, 3.7 m³ (4.9 CY) of cut and 4.2 m³ (5.5 CY) of fill. Truck haul and backing in with flaggers are the same for both crews and are left out.

| Step for 12 ft | Crew A, hours | Crew B, hours |
|---|---|---|
| Cut | 0.10, excavator | 0.25, excavator cuts and places the fill in lifts |
| Spread fill and gravel | 0.10, dozer | 0.35, chained gate and three laborers |
| Fine grade | 0.05, grader | in the laborers' time |
| Compact | 0.10, padfoot then smooth drum | 0.10, smooth drum |
| Total crew time | about 0.35 | about 0.7 |
| Machine-hours | about 2.1 (six machines) | about 1.4 (two machines) |
| Laborer-hours | none | about 2.1 |
| Whole road, 104 pieces of 12 ft | about 36 h, 4.5 shifts of 8 h | about 73 h, 9 shifts of 8 h |

So crew B takes about twice as long as crew A, and uses about a third fewer machine-hours and four fewer machines to bring to the site and take away.

### Estimated cost difference, without material

Material, the gravel trucks, the water truck and the flaggers are the same for both crews and are left out. Each machine is paid for the whole of the crew's time, idle or not.

| Resource | Machine $/h (source 7) | Operator $/h, total rate (source 8 or 9) plus 10 percent labor surcharge (source 7) | Crew-hour $/h |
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

A move is a truck tractor of 48,000 to 60,000 lb ($99.04/h) with a low bed B trailer, 8 tires per axle ($32.54/h) (source 7), and a driver at an assumed $100/h, for 2 h in and 2 h out: 4 h × $231.58 = $926 per machine. The driver's rate, the 2 h each way and the hours of production are assumptions; the rest is from the sources.

So crew B costs about $6,200 less, about 11 percent, over the whole road, and about $3,700 of that is the moves. For a short piece of road the moves decide it: 12 ft alone costs about $6,060 with crew A and about $2,320 with crew B.

The wage determination for operating engineers, NC-23-63-1-2026-1, expired on 28 June 2026, and the rate after that date was not read for this skill; take the current rates from DIR before using these numbers. Crew B's longer time can add supervision and site costs that this estimate does not count.

## In the model

- In Lexocad, make an IfcRoad "Haul road RW3 gore" with an IfcRoadPart for construction access, under the site. Make one IfcPavement, one IfcEarthworksCut and one IfcEarthworksFill, and replace the terrain's geometry with the terrain less the cut. Keep each element's GlobalId: replace only its geometry, with `e.setGeometry` of a new `lx.FacetedBrep`.
- Name them by AROW (skill arow): the Object only, since the IfcRoad and IfcRoadPart hold the Work area. In the MER99 model since 1 December 2026 they are "Haul road pavement", "Haul road cut" and "Haul road fill", and the terrain they cut is "Existing ground", an IfcGeographicElement of predefined type TERRAIN (formerly "SR 99 NB terrain", an IfcEarthworksFill). Find them by GlobalId or by Name and class together, since "Existing ground" names more than one element.
- Do the solids outside Lexocad, with trimesh and manifold3d: the cut is terrain ∩ cut prism, the terrain is terrain − cut prism, and the fill is fill prism − terrain − pavement. Pass the meshes to Lexocad as JSON in the temp folder.
- Each run of `run_cad_script` is one transaction and can be undone in one step.
- Save only when the author asks. While a design is still being fixed, overwrite its file: the author said "why not overwrite design 6 since your previous version was not usable and we are fixing 6 still". The Lexocad save can time out on the connector while the file is still written, so check the file on disk.

## Scripts

The scripts are in `scripts/`. Install the libraries with `pip install numpy trimesh manifold3d matplotlib ifcopenshell`.

- `lane_edge.py SP B` takes the lane's surface from `SP/geo.pkl` (a dict of entity id to a tuple whose items 2 and 3 are the world vertices and faces from ifcopenshell.geom) and saves the edge on the wall side as `SP/g38_gore_edge.npy`, ordered from south-east to north-west. The lane's ID, 388978, is in the script.
- `room_to_krail.py B` prints the room from the road's wall-side edge to the K-rail clearance line at stations along the wall. Run it before laying the road.
- `haul_road.py B` builds the pavement, the cut, the fill and the new terrain and saves them to `rw3_haul_meshes.pkl` in the temp folder, with the profile in `haul_profile.json`. B is the folder with `face.npy` and `rw3_geo.py`; run it from the folder with `feet.pkl`, `krail_gore2009.json` and `krail_g38.json`. Set `TERRAIN_PKL` (the terrain before the road), `LANE_GEO_PKL` and `LANE_EDGE_NPY`. It prints the clearance to the kicker feet, the grades, the retained heights, the volumes and whether each solid is watertight.

On 1 December 2026 the run gave: 235 stations, s 5.7 to 461.3; road top z 49.41 to 52.74; pavement 492 m³, cut 387 m³, fill 437 m³; every solid watertight; no point of the road more than 2 cm inside the lane, and the road top equal to the lane surface at the lane's edge.

## Check before answering

Before handing over a haul road, check that it starts and ends where the author said, keeps its width, ends at the lane's edge with its top on the lane's surface and nothing under or past the lane, clears every kicker foot by 1.2 m, holds its grade to 7 percent, and that each solid is watertight. Check that the answer names each choice and each recalled value as such, says what is not designed, and carries the status line.

## Sources

Sources 1, 2, 7, 8 and 9 were read on 1 December 2026. Sources 3 to 6 were read through the passages that a web search returned that day, not in full. When the current Caltrans Standard Specifications are at hand, take Sections 19, 26 and 17 from them and update this skill.

1. Caltrans. Construction Manual, Chapter 4, Section 19, Earthwork, July 2019. Section 4-1903E, Compaction. https://dot.ca.gov/-/media/dot-media/programs/construction/documents/policies-procedures-publications/construction-manual/sec-4-19.pdf
2. Caltrans. Construction Manual, Chapter 4, Section 26, Aggregate Bases. https://dot.ca.gov/programs/construction/construction-manual/section-4-26-aggregate-bases
3. Caltrans. Standard Specifications, Section 26, Aggregate Bases, as hosted by the Minnesota Department of Transportation. https://www.dot.state.mn.us/mnroad/nrra/structure-teams/geotechnical/files/recycled-aggregate/aggregate-base-specification-california.pdf
4. Caltrans. Foundation Manual, Chapter 4, Footing Foundations. https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/foundation/sc-foundation-chapt4-a11y.pdf
5. Chadwick-Baross, a dealer. Road Building Equipment: Guide to Construction Stages. https://www.chadwick-baross.com/blog/road-construction-equipment-guide/
6. Equipment Radar. 7 Most Common Types of Compaction Rollers Used in Construction. https://www.equipmentradar.com/blog/most-common-types-of-compaction-rollers-used-in-construction-R952161
7. Caltrans. Labor Surcharge and Equipment Rental Rates, effective 1 September 2026 through 31 March 2027, and its workbook equip2026_intv2.xlsx. https://dot.ca.gov/programs/construction/equipment-rental-rates-and-labor-surcharge
8. California Department of Industrial Relations. General Prevailing Wage Determination NC-23-63-1-2026-1, Operating Engineer (Heavy and Highway Work), Area 1, which includes Merced County. Issued 22 February 2026. https://www.dir.ca.gov/OPRL/2026-1/PWD/Determinations/Northern/NC-023-63-1.pdf
9. California Department of Industrial Relations. General Prevailing Wage Determination NC-23-102-1-2026-1, Laborer and Related Classifications, Area 2, which includes Merced County. https://www.dir.ca.gov/OPRL/2026-1/PWD/Determinations/Northern/NC-023-102-1.pdf
