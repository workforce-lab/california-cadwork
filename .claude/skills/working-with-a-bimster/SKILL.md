---
name: working-with-a-bimster
description: "How to work with a BIMster, the person who builds and reviews a BIM with the agent: find an element and report it by its Object (IFC type and Name) and its Work area (site / building / storey), take an inventory before changing anything, propose a change list, show each element in question as a figure post (the image, the line \"Fig. N\" and the element's AROW, one element to a post), take the BIMster's word on a figure as the decision, and change the model in one undoable step, naming the file and transaction changed. It holds what was the skill bim-navigation: navigating a BIM by Object and Work area. Use this skill whenever an agent works with a person on a BIM, an IFC file or a Lexocad or cadwork model: looking for an element, saying what or where an element is, comparing an element with its counterpart or twin, reading a screenshot of the Lexocad or cadwork BIM Viewer panels, saying an element is missing, misnamed or misplaced, or naming, classifying, checking or changing elements, sites, buildings or storeys; whenever the person says model, BIM, IFC, element, storey, \"show me\", \"I cannot find\" or \"fig\"; whenever an element's identity is unclear from its name or class; and before giving an element id, a coordinate, an offset or a component as an answer."
---

# Working with a BIMster

v1.0, 2 December 2026

A BIMster is the person who builds and reviews the BIM with the agent. The BIMster knows what the model's elements are; the agent knows what the files hold. The work goes well when the agent shows the BIMster exactly the element in question, in the terms the BIMster navigates by, the BIMster says what it is, and the agent writes that into the model at once.

Name elements by AROW (Action, Resource, Object, Work area). Skill ifc-element-naming holds the schema, its source and the naming rules; this skill does not repeat them.

## Reporting an element: Object and Work area

A BIMster navigates a BIM through the IFC Structure panel and the IFC Type panel (skill ifc-layer-structure-type). An element id, a coordinate, an offset or a component gives the BIMster nothing to navigate by. Report an element by the parts of AROW that apply to it:

| Part | What it is in a BIM | Where the BIMster sees it |
|---|---|---|
| A, Action | none for an element of the product model | not shown |
| R, Resource | not needed to find an element | not shown |
| O, Object | the IFC type and the Name, such as IfcPavement "Roadway" | the IFC Type panel, and the Name field of the Modify panel |
| W, Work area | the IFC spatial structure: site / building / storey | the IFC Structure panel, and the Site, Building and Storey fields of the Modify panel |

- Write each element as one row: IFC type, Name, site / building / storey.
- Give an element id, a GlobalId, a coordinate, an offset or a component only after the row, as evidence, and only where it bears on the decision. It is never the answer.
- Leave out model state the BIMster did not ask about, such as whether an element is visible or hidden. The BIMster turns elements on and off while working, so an element's visibility says nothing about the element. Report it only when the question is about it, such as why an element does not show.

## Finding an element

1. **Start from the BIMster's screenshot.** The Modify panel of Lexocad shows the selected element's Site, Building, Storey, Name and IFC type: its Object and Work area. Start the search there, not from storey names that look related.
2. **Look for a counterpart by Object and Work area.** Look for a missing element as the same Object in the matching Work area: the same IFC type and Name, in the storey where its twin sits. The northbound twin of a southbound IfcPavement "Roadway" is an IfcPavement "Roadway" on the northbound side, in the matching storey.
3. **List the Work area.** List the elements of that storey by IFC type and Name, then those of the neighbouring storeys and buildings. An element in the wrong storey, or with a wrong Name, is the usual reason it looks missing. A Name taken literally from a source model can be wrong, so check it against the geometry (skill ifc-element-naming).
4. **Use geometry only to confirm.** Coordinates and offsets confirm that a candidate is the twin. They do not choose where to look, and they are not the finding.
5. **Change nothing until the BIMster has seen the candidate.** Show it as a figure post (section The figure post). A candidate moved or renamed before the BIMster sees it can be the wrong element.
6. **Report by Object and Work area.** State the finding as rows: the element as it is, and where it belongs.

In Lexocad, the calls that read an element's Object and Work area are in the root `README.md` of the repository, section "Names in Lexocad", where a repository keeps one.

## The order of the work

1. **Inventory first.** Before changing anything, list what the model holds: elements by site, building, storey, IFC class and Name, with counts. Report the groups that need work, such as Names that are codes, elements with no fitting IFC class, and Names that break AROW. Change nothing in this step.
2. **Propose a change list, with only what changes.** For elements the BIMster has already identified, such as a class fix for a Name already decided, write one bullet per element: old Name → new Name, and old → new IFC class and predefined type where they change. Leave out every field that stays as it is, such as a storey that does not move. Group the bullets under short headings, so that the list can be skimmed. Give the Object and, where it moves, the Work area; leave out the Action and the Resource.
3. **Show each element to name as a figure post, one at a time** (section The figure post). A description in words is not enough: the BIMster has to see the element among its neighbours. Propose the AROW that the record supports. Compare the element with the elements the BIMster has already named, by size, shape, storey and place, and propose the same Name and class where it matches. Do not show an element the record has already settled. Where nothing in the record settles the element, propose the closest reading, and let the BIMster's word correct it.
4. **The BIMster's word on a figure is the decision.** A reply such as "fig 1 is a side slope" decides Fig. 1. Apply it at once, with the same IFC class and predefined type as the elements already given that Name.
5. **Apply in one undoable step and read it back.** Make one Lexocad run per step, so that one undo reverses it. After the run, read back the Names, classes and storeys.
6. **Say which file changed.** Name the file, the transaction and whether it is saved, for example "the open Lexocad model, DESIGN.lxz, transaction 184, not saved".

## The figure post

Show the BIMster one element to a post. The post holds three things: the image, the figure line, and the element's AROW. Anything more, such as a description, the evidence, a plan or a question, buries the one thing the BIMster has to judge.

1. Send the image in its own message, captioned "Fig. N: Name (#id)", so that the BIMster can refer back to it by number.
2. Then write the figure line and the four AROW parts as a bullet list, in this form:

```
**Fig. 3:** C12-04 (#5120), and the 3 other strips coded C12
- A: none set; it belongs in the schedule, which is not open
- R: none set; it belongs in the estimate, which is not open
- O: Shoulder; IfcPavement, FLEXIBLE
- W: Highway site / Ramp 2 / Northbound
```

- The figure line names the element shown and the other elements the BIMster's word on it will cover.
- O is the proposed Name, then the IFC class and its predefined type.
- W is the site, building and storey the element sits in, or the ones it moves to.
- A and R come from the schedule and the estimate, such as a P6 schedule, its TFES report or a HeavyBid estimate. When they are not open, write "none set" and where each part belongs. Never make up A or R: an agent without the schedule and the estimate open has nothing to take them from.
- The BIMster answers by figure number, and that answer is the decision (step 4 of The order of the work).
- Show the next figure after the BIMster's word on this one.

## Making the figure

- Run `scripts/element_figures.py` on the IFC file of the model with the element ids, in the order the figures are to be numbered. Each figure has a plan of the whole model with the element in red, a zoom with the neighbours that overlap it in colours and a legend of their Names, and a 3D view with the height exaggerated.
- Number the figures of one batch from 1. Refer to them only by those numbers afterwards.
- Label the neighbours with the Names the BIMster sees now: pass `--names` with a JSON of GlobalId to current Name, exported from the live model. Where a class change gave an element a new GlobalId, add its old GlobalId with the new Name too, since the IFC file still holds the old one; otherwise the legend shows the old Name.
- Pass `--ref` with a line the BIMster knows, such as the face of a wall in work, so that the plan shows where the element is.
- Look at each figure before sending it. If the context hides the element or the labels pile up, fix the figure first.

```
python -I scripts/element_figures.py MODEL.ifc OUT_DIR "#1234" 5678 "{GLOBALID}" \
    --names names_now.json --ref wall_face.npy --ref-label "Wall face" --cache geom.pkl
```

The first run reads the whole model's geometry with ifcopenshell, which can take minutes for a large file; `--cache` keeps it for the next runs.

## Changing the model

- Name and place elements as skill ifc-element-naming says, in the words it uses.
- Choose the IFC 4x3 class and predefined type from the schema, not from memory: `ifcopenshell.ifcopenshell_wrapper.schema_by_name('IFC4X3_ADD2').declaration_by_name('IfcBeamTypeEnum').enumeration_items()`. For example, IfcBeam has no GIRDER in IFC 4x3; its value is GIRDER_SEGMENT.
- A change of class can give the element a new GlobalId. Keep the old GlobalId on the new element. In Lexocad, the root `README.md`, section "Names in Lexocad", gives the calls.
- Other agent sessions may edit the same open model. Before an undo, make sure the change it reverses is your own. After a save, tell those sessions the file and the time, so that they know their changes went into it.

## Check before sending

- Each element is reported as IFC type, Name and site / building / storey, with ids, coordinates and components only after it, as evidence.
- A search started from what the BIMster's screenshot shows.
- No model state the BIMster did not ask about is reported.
- Each element in question has its figure with a number, and a figure post holds only the image, the figure line and the four AROW parts, for one element, with A and R "none set" unless the schedule or the estimate is open.
- A change list holds only what changes.
- A change names the file and the transaction, and whether the file is saved.
