---
name: haul-road
description: "How to lay out, model, build and cost a temporary haul road for construction access in an IFC model: the inputs a layout needs (where trucks enter, how they turn, where the road ends, its width), the line it follows, its clearances, profile and cross-section, how it ends at a traffic lane, its surfacing and compaction, the solids of its pavement, cut and fill, and the crews that build it with their estimated hours and cost, each value with its source or marked as a choice or a recalled rate. Use this skill whenever the user says haul road, access road, construction access, work road, temporary road, pioneer road, gore access or site access; whenever concrete trucks, dump trucks, material handlers or flatbed trucks need a way to reach the work, beside a retaining wall or anywhere else on a site; whenever an agent adds, changes or checks a haul road, its cut or its fill in an IFC model; and whenever the user asks what crew, equipment, hours or cost a temporary road takes. Use it even when the user does not say haul road."
---

# Haul road

v1.1, 2 December 2026

A haul road is a temporary road that the contractor builds so that trucks and machines can reach the work: concrete mixer trucks, dump trucks, material handlers, flatbed trucks with panels, possibly a semi. It is formed by cut, by fill or by both, and taken out when the work is done. This skill gives the method to lay it out, model it and estimate its crew and cost, and the facts on surfacing, compaction and equipment with their sources. A number with no source is marked as a choice of the agent or as recalled.

The skill holds the method. The specifics of one road stay in the road's folder in `records/` at the root of the repository: its project file, `project.json`, the inputs of the scripts, and its record, `README.md`. `scripts/haul_project.py` lists the keys of a project file.

Give the status of the design with the result: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction." The sentence is the same as in skill caltrans-wall-spec; it stands here too because a test run that could not read that skill left the status out.

## Inputs of a layout

A layout needs four inputs, and each comes from the user, the plans or the model, not from a guess. Get them before laying the road, because each one changes the geometry.

1. **Where the trucks enter.** The lane, shoulder, ramp or gate the road leaves from, found in the model by its name (skill ifc-element-naming says how names carry this). Read its geometry from the model. Do not take the nearest flat surface for the lane: a drainage ditch beside a lane can be as flat as the lane and of the same IFC class.
2. **How the trucks turn.** Either they drive in and turn on the site, which needs a turnaround or a loop sized for the largest truck, or they back in from the lane while flaggers stop the traffic, which needs no turnaround. A road the trucks back up has no turnaround and no apron.
3. **Where the road ends.** Both ends: at the work (the far end of a wall, a stockpile, a crane pad) and at the lane. An end at a lane stops at the lane's edge and meets the lane's surface (Layout, step 4).
4. **The width.** One width for the whole road, set by the largest vehicle and whether two pass. A haul road keeps its width; it does not widen into an apron at its end unless the turning input calls for one.

Then find the line the road follows and what it must clear: a wall face and its form feet, K-rail, drop-offs, utilities, trees. Each clearance is a number with its source or marked as a choice.

## Layout

The steps below are for a road beside a wall, the case the scripts serve. For a road elsewhere, take the guide line from what the road follows (a fence, a toe of slope, a property line) in place of the form feet, and keep steps 2 to 5.

1. **Guide edge.** Beside a wall, take the front kicker feet of the wall forms, the outermost foot in each 2.44 m bin along the wall, and offset that line by 1.2 m away from the wall. Push out any point that is closer than 1.2 m to a foot, so that the road clears every foot by 1.2 m and follows any jog of the wall. The 1.2 m is the agent's choice; the 2.44 m (8 ft) bin is fixed in the scripts.
2. **Width.** Set by input 4; 4.3 m is the agent's typical choice for one-way truck traffic. Keep it the same to the end.
3. **Length.** Run the road from the work to the lane where the trucks enter. Past the wall's end, carry the guide edge straight on along the last segment of the wall face.
4. **The end at the lane.** End the road at the lane's edge. Do not run it under the lane or across it. Where the road reaches the lane, its top is the lane's surface, so that it merges into the lane. `haul_road.py` does this by cutting the pavement, the cut and the fill with a tall prism over the lane's footprint and a 40 m band on the lane side of the lane's edge.
5. **Room to the K-rail.** Measure the room from the road's wall-side edge to the K-rail clearance line, 0.6 m from the K-rail's wall-side base edge (the 0.6 m is the agent's choice). `room_to_krail.py` prints it at stations along the wall. Where the room is less than the road's width, the K-rail stands across the road; opening the K-rail there is a decision for the user and the traffic plan, not for the layout.

## Profile and cross-section

| Item | Value | Source |
|---|---|---|
| Road top along the wall | ground less 0.2 m | the agent's choice |
| Road top past the wall's end | ground | the agent's choice |
| Road top on the lane | the lane surface, fitted across the width | follows from step 4: the road merges into the lane |
| Grade | 7 percent or less, by raising low points only | the agent's choice |
| Cross fall | 2 percent toward the K-rail | recalled |
| Surfacing thickness | 0.30 m | the agent's choice |
| Cut slope | 1:1, clipped 0.5 m beyond the wall-side edge | recalled; clip is the agent's choice |
| Fill slope | 1.5:1, clipped 0.6 m short of the K-rail | recalled; clip is the agent's choice |
| Ground with no modelled surface | flat at `datum_z` of the project file | an assumption of the project |

Width, surfacing, cross fall, slopes, clearances, cut clip and grade are `TYPICAL` in `scripts/haul_project.py`, and `design` of a project file overrides them. Some values are fixed in the scripts and a project file cannot change them: the 2.44 m bin of the feet, the 40 m band of the lane cutter, and the 0.2 m below ground. Say so when a road needs another value.

The clipping leaves vertical faces that hold back ground; `haul_road.py` prints their heights. These retained edges, crash cushions at the K-rail ends and a swept-path check of a truck backing in or turning are not designed; say so in the answer.

## Surfacing and compaction

No Caltrans source read for this skill specifies a temporary haul road. The Caltrans Construction Manual says that the contractor "must choose the method for achieving the required compaction", and that the engineer must not direct it (source 1, section 4-1903E). So the surfacing and the compaction below are the agent's choice for the model, borrowed from the Standard Specifications for a permanent base.

- **Surfacing.** Class 2 aggregate base (AB), crushed rock or gravel, 0.30 m thick. The Construction Manual names Class 2 and Class 3 AB (source 2).
- **Layers.** Two layers of 0.15 m. Section 26 of the Standard Specifications limits a compacted layer of AB to 0.50 foot (0.152 m) (source 3).
- **Compaction of the AB.** At least 95 percent relative compaction, tested under California Test 231 (source 3, section 26-1.03E).
- **Fill below the AB.** Compacted in layers. Section 19-5.03B of the 2010 Standard Specifications asks for 95 percent relative compaction for embankment within 150 feet of a retaining wall footing not supported on piles, as Caltrans's foundation manual cites it (source 4). A haul road fill beside a retaining wall takes 95 percent. The current text of Section 19-5 was not read for this skill.
- **Water.** The Construction Manual says "Watering and compacting go hand in hand" (source 2). A water truck also keeps the dust down.
- **Model.** Give the pavement element the material "Class 2 aggregate base", and record the thickness, the layers and the compaction in its properties.

## Crews

Two crews can build the road. Compare both, and say which the estimate takes and why.

- **Crew A, a machine for each step.** Faster per foot of road, but six machines to bring in and take away.
- **Crew B, one machine for the earthwork.** The excavator does all the cut and places the fill on the embankment; dump trucks with the tailgate chained spread the gravel as they move; laborers with shovels bring it to grade; a smooth-drum roller compacts the fill and the gravel. Slower, but two machines to move.

The agent's estimate takes crew B unless the work needs the dozer and the grader, for example a long road, a deep fill or a tight schedule: on a short road the cost of moving machines in and out decides between the crews, and crew B moves four fewer. Say why when crew A is taken.

| Resource | Crew A | Crew B |
|---|---|---|
| Excavator | cut near the wall; load trucks | all the excavation: the cut, and the fill on the embankment |
| Dozer | rough grade; spread the fill and the gravel (source 5) | none |
| Motor grader | fine grade and cross fall; upkeep of the road (source 5) | none |
| Wheel loader | load gravel from a stockpile | none |
| Padfoot roller | compact the fill (sources 5, 6) | none |
| Smooth-drum roller | compact the gravel (sources 5, 6) | compact the fill and the gravel |
| 12 yd dump trucks | bring the gravel | bring the gravel; tailgate chained to spread it |
| Laborers with shovels | none | spread the gravel to grade, three laborers (the agent's count) |
| Water truck | moisture and dust (source 2) | moisture and dust (source 2) |
| Nuclear gauge | California Test 231 (source 3) | California Test 231 (source 3) |
| Flaggers | stop lane traffic while trucks back in | the same |

Check vibration near a fresh wall and its forms before running a vibratory roller beside them (source 6).

### Estimated productivity for 12 ft of road

This is the agent's estimate. The hours are recalled rates, not taken from a source, so check them against the contractor's records or a cost guide before using them. For a project, take the quantities in 12 ft of road from its run of `haul_road.py`: the pavement, cut and fill volumes over the length of the road. Truck haul and backing in with flaggers are the same for both crews and are left out.

| Step for 12 ft | Crew A, hours (recalled rates) | Crew B, hours (recalled rates) |
|---|---|---|
| Cut | 0.10, excavator | 0.25, excavator cuts and places the fill in lifts |
| Spread fill and gravel | 0.10, dozer | 0.35, chained gate and three laborers |
| Fine grade | 0.05, grader | in the laborers' time |
| Compact | 0.10, padfoot then smooth drum | 0.10, smooth drum |
| Total crew time | about 0.35 | about 0.7 |
| Machine-hours | about 2.1 (six machines) | about 1.4 (two machines) |
| Laborer-hours | none | about 2.1 |

So crew B takes about twice as long as crew A, and uses about a third fewer machine-hours and four fewer machines to bring to the site and take away.

### Estimated cost difference, without material

This is the agent's method of estimate; its rates come from source 7 and the DIR wage determination. Material, the gravel trucks, the water truck and the flaggers are the same for both crews and are left out. Each machine is paid for the whole of the crew's time, idle or not.

- A crew hour of a machine costs its rate in the Caltrans Labor Surcharge and Equipment Rental Rates (source 7), plus the operator's total rate in the DIR prevailing wage determination for the project's county and craft, plus the labor surcharge of source 7. A laborer costs the laborers' total rate of the same determination, plus the surcharge.
- A move in or out of a machine costs a truck tractor with a low bed trailer from source 7, and a driver, for the hours each way.
- The crew rate times the crew time per 12 ft, times the pieces of 12 ft in the road, plus the moves, gives the cost of each crew. For a short road, the moves decide between the crews.

A wage determination has an expiration date, so take the current rates from DIR before using a number. Crew B's longer time can add supervision and site costs that this estimate does not count.

## In the model

- Make an IfcBuilding for the haul road, under the site, and put the road's elements in its storeys: one storey for a road of one part, or one for each part, such as a stretch beside a wall and a stretch to the lane. Name the building and each storey for its place, as rule 4 of skill ifc-element-naming says: the building for where the road runs, such as "Haul road to Retaining Wall 3", and a storey for the stretch it holds, such as "Wall to gore", never for its use, such as "construction access". Do not use an IfcRoad with an IfcRoadPart: Lexocad 31's IFC Structure pane lists sites, buildings and storeys, so a road in an IfcRoad does not show there, and the user cannot find it or make its storey active. Make one IfcPavement, one IfcEarthworksCut and one IfcEarthworksFill, and replace the terrain's geometry with the terrain less the cut. Keep each element's GlobalId: replace only its geometry.
- Name the elements and find the terrain as skill ifc-element-naming says: the Object only, "Pavement", "Cut" and "Fill", since the building and its storey hold the Work area. A Name such as "Haul road pavement" repeats the building's place. A model can hold more than one element of the same name, so find the terrain by GlobalId, or by Name and class together, before replacing its geometry.
- Do the solids outside the authoring tool, with trimesh and manifold3d: the cut is terrain ∩ cut prism, the terrain is terrain − cut prism, and the fill is fill prism − terrain − pavement. `haul_road.py` writes them to `meshes_out` of the project file, in the temp folder, for the tool to read.

## Scripts

The scripts are in `scripts/` and serve a road beside a wall: they need the wall face line and the kicker feet of its forms. Install the libraries with `pip install numpy trimesh manifold3d matplotlib ifcopenshell`. Run them from the root of the repository, with the road's project file:

```
python -I .claude/skills/haul-road/scripts/lane_edge.py FOLDER/project.json
python -I .claude/skills/haul-road/scripts/room_to_krail.py FOLDER/project.json
python -I .claude/skills/haul-road/scripts/haul_road.py FOLDER/project.json
```

- `lane_edge.py` reads the lane from the model with ifcopenshell, read only, and writes the lane's edge on the wall side to `lane_edge` of the project file, ordered from the start of the wall face to its end.
- `room_to_krail.py` prints the room from the road's wall-side edge to the K-rail clearance line at stations along the wall. Run it before laying the road.
- `haul_road.py` builds the pavement, the cut, the fill and the new terrain and writes them to `meshes_out`, with the profile in `profile_out`. It prints the clearance to the kicker feet, the grades, the retained heights, the volumes and whether each solid is watertight.

The scripts read the other meshes of the model as text, with `ifctext.py` and `geo.py` of the skill caltrans-wall-spec, and never write the model. The record of a road gives the result of its run.

## Check before answering

Before handing over a haul road, check that it starts and ends where the inputs say, keeps its width, ends at the lane's edge with its top on the lane's surface and nothing under or past the lane, clears every foot and obstacle by its clearance, holds its grade to its limit, and that each solid is watertight. Check that the answer names each choice and each recalled value as such, says what is not designed, and gives the status as skill caltrans-wall-spec states it.

## Sources

Sources 1, 2 and 7 were read on 1 December 2026. Sources 3 to 6 were read through the passages that a web search returned that day, not in full. When the current Caltrans Standard Specifications are at hand, take Sections 19, 26 and 17 from them and update this skill.

1. Caltrans. Construction Manual, Chapter 4, Section 19, Earthwork, July 2019. Section 4-1903E, Compaction. https://dot.ca.gov/-/media/dot-media/programs/construction/documents/policies-procedures-publications/construction-manual/sec-4-19.pdf
2. Caltrans. Construction Manual, Chapter 4, Section 26, Aggregate Bases. https://dot.ca.gov/programs/construction/construction-manual/section-4-26-aggregate-bases
3. Caltrans. Standard Specifications, Section 26, Aggregate Bases, as hosted by the Minnesota Department of Transportation. https://www.dot.state.mn.us/mnroad/nrra/structure-teams/geotechnical/files/recycled-aggregate/aggregate-base-specification-california.pdf
4. Caltrans. Foundation Manual, Chapter 4, Footing Foundations. https://dot.ca.gov/-/media/dot-media/programs/engineering/documents/structureconstruction/foundation/sc-foundation-chapt4-a11y.pdf
5. Chadwick-Baross, a dealer. Road Building Equipment: Guide to Construction Stages. https://www.chadwick-baross.com/blog/road-construction-equipment-guide/
6. Equipment Radar. 7 Most Common Types of Compaction Rollers Used in Construction. https://www.equipmentradar.com/blog/most-common-types-of-compaction-rollers-used-in-construction-R952161
7. Caltrans. Labor Surcharge and Equipment Rental Rates, effective 1 September 2026 through 31 March 2027, and its workbook equip2026_intv2.xlsx. https://dot.ca.gov/programs/construction/equipment-rental-rates-and-labor-surcharge
