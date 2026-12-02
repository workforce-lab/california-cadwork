---
name: working-with-a-bimster
description: "How to work with a BIMster, the person who builds and reviews a BIM with the agent, on that model: inventory before changing, propose in skimmable bullet lists, show each element in question as a figure post (the image, the line \"Fig. N\" and the element's AROW, A, R, O and W, one element to a post and with no question), take the BIMster's word on a figure as the decision, apply it in one undoable step, and report which file and which transaction changed. Use this skill whenever an agent works with a person on a BIM, an IFC file or a Lexocad or cadwork model: naming, classifying, finding, checking or changing elements, sites, buildings or storeys; whenever the person says model, BIM, IFC, element, storey, \"show me\", \"I cannot find\" or \"fig\"; and whenever an element's identity is unclear from its name or class."
---

# Working with a BIMster

v0.5, 2 December 2026

A BIMster, the author's word, is the person who builds and reviews the BIM with the agent. The BIMster knows what the model's elements are; the agent knows what the files hold. The work goes well when the agent shows the BIMster exactly the element in question, the BIMster says what it is, and the agent writes that into the model at once. This skill gives that way of working, from the author's corrections while a corridor model was renamed by the AROW schema (skill arow).

## The order of the work

1. **Inventory first.** Before changing anything, list what the model holds: elements by site, building, storey, IFC class and name, with counts. Report the groups that need work, such as names that are codes, elements with no IFC class, and names that break AROW. Change nothing in this step.
2. **Propose a change list in bullets, and only what changes.** For changes to elements the BIMster has already identified, such as a class fix for a name already decided, give one bullet per change: old name → new Name, and old → new IFC class and predefined type where they change. Leave out every field that stays as it is, such as a storey that does not move; the author asked "if workzone does not change, why show me what is not chnaging". Group the bullets under short headings. Never run a list inline in a sentence: the author said "put them in a bullet list so i can skim: that is in a rule somewhere to never make inline lists".
3. **Show each element to name as a figure post, one at a time** (section The figure post). The author said "just show it to me so I know what you are talking about": a description in words is not enough, because the BIMster has to see the element among its neighbours. Propose the AROW that the record supports. Compare the element with the elements the BIMster has already named, by size, shape, storey and place, and propose the same Name and class where it matches. Do not ask the BIMster what the record already answers; the author objected "fig 1 asks about Ramp 1 which we already discussed". Where nothing in the record settles the element, propose the closest reading anyway, and let the BIMster's word correct it.
4. **The BIMster's word is the decision.** "fig one is a sideslope" decides Fig. 1. Apply it at once, with the same IFC class and predefined type as the elements already given that name, and report in a few lines. Do not ask again.
5. **Apply in one undoable step and read it back.** One Lexocad run per step, so that one undo reverses it. Read back the names, classes and storeys after the run.
6. **Say which file changed.** Name the file and the transaction, for example "the open Lexocad model, DESIGN.lxz, transaction 184, not saved". The author asked "what model file did you revise" when this was not said. Save only when the BIMster asks, and while a design is still being fixed, save over its file (skill haul-road).

## The figure post

Show the BIMster one element to a post. The post holds three things and nothing else: the image, the figure line, and the element's AROW. On 2 December 2026 the author asked for this five times, "SHOW ME fig, the AROW, the IMAGE of fig 2", and added "AND ASK NOTHING ELSE"; on the post that finally did it, the author said "do that every time now". An agent's habit is to wrap a figure in a description, the evidence, a plan and a question, and that buries the one thing the BIMster has to judge.

1. Send the image in its own message, captioned "Fig. N: Name (#id)". The author said: "label your graphics so I can ref back what it is: label as in text here in the chat, just fig 1, fig 2, fig 3".
2. Then write the figure line and the four AROW parts as a bullet list, in this form (the post the author approved):

```
**Fig. 2:** G03-18 (#310235), and the other 11 boxes of G03
- A: none set; it belongs in the P6 schedule, which is not open
- R: none set; it belongs in the estimate, which is not open
- O: Falsework, envelope; IfcCivilElement
- W: Bridge_2026 / Falsework / Northbound, Southbound and Median
```

- The figure line names the element shown and the other elements the BIMster's word will cover.
- O is the proposed Name, then the IFC class and its predefined type (skill arow).
- W is the site, building and storey the element sits in, or the ones it moves to.
- A and R come from the schedule and the estimate, such as a P6 schedule, its TFES report or a HeavyBid estimate. When they are not open, write "none set" and where each part belongs; never make A or R up. The author called made-up ones "halluicnated A/R".
- Write nothing else in the post: no opening line about an ask, no description, no evidence, no plan and no question, not even in an app's next-step box, even where another skill or the app asks for one. The BIMster answers by figure number, and that answer is the decision (step 4 of The order of the work).
- Show the next figure after the BIMster's word on this one.

## Making the figure

- Run `scripts/element_figures.py` on the IFC file of the model with the element IDs, in the order the figures are to be numbered. Each figure has a plan of the whole model with the element in red, a zoom with the neighbours that overlap it in colours and a legend of their names, and a 3D view with the height exaggerated.
- Number the figures of one batch from 1. Refer to them only by those numbers afterwards.
- Label the neighbours with the names the BIMster sees now: pass `--names` with a JSON of GlobalId to current name, exported from the live model. Where a class change gave an element a new GlobalId, add its old GlobalId with the new name too, since the IFC file still holds the old one; otherwise the legend shows the old name. Pass `--ref` with a line the BIMster knows, such as the face of the wall in work, so that the plan shows where the element is.
- Look at each figure before sending it. If the context hides the element or the labels pile up, fix the figure first.

```
python -I scripts/element_figures.py MODEL.ifc OUT_DIR "#1234" 5678 "{GLOBALID}" \
    --names names_now.json --ref wall_face.npy --ref-label "Wall face" --cache geom.pkl
```

The first run reads the whole model's geometry with ifcopenshell, which can take minutes for a large file; `--cache` keeps it for the next runs.

## Writing to a BIMster

- Answer a yes-or-no question with Yes or No alone. "did you rename any IFC stories?" took "No."
- Leave out model state the BIMster did not ask about. The author said "it does not matter if it is hidden" when the agent reported an element as hidden instead of showing it.
- In a change list, give the Object and, where it moves, the Work area of AROW (skill arow), and nothing of the Action and the Resource. In a figure post, give all four parts, with A and R as "none set" unless the schedule or the estimate is open (section The figure post). The Action and the Resource live in the schedule and the estimate, such as a P6 schedule, its TFES report or a HeavyBid estimate, and an agent that does not have those open can only make them up. The author called them "halluicnated A/R".
- Use the term of the governing source, not the software's: for a road, the Caltrans Highway Design Manual's "side slope", not Civil 3D's "daylight" (skill arow, rule 6, "One word for one thing").
- When an earlier statement turns out wrong, withdraw it by quoting it.

## Changing the model

- Name by AROW (skill arow): the Name holds the Object only; the Work area is the site, building and storey.
- Choose the IFC 4x3 class and predefined type from the schema, not from memory: `ifcopenshell.ifcopenshell_wrapper.schema_by_name('IFC4X3_ADD2').declaration_by_name('IfcBeamTypeEnum').enumeration_items()`. For example, IfcBeam has no GIRDER in IFC 4x3; its value is GIRDER_SEGMENT.
- In Lexocad, `convertToIfcType` makes a new element with a new GlobalId, and the removed element keeps the old one, so `setGlobalId` on the new element fails. Give the removed element a new GlobalId first, with `old.setGlobalId(Base.GlobalId_createGlobalId())`, then set the old GlobalId on the new element. On 2 December 2026 this kept the GlobalIds of 17 converted elements.
- Other agent sessions may edit the same open model. Before an undo, make sure the change it reverses is your own. After a save, tell those sessions the file and the time, so that they know their changes went into it.

## Check before answering

Before sending, check that every list is a bullet list, that every element in question has its figure with a number, that a figure post holds only the image, the figure line and the four AROW parts, with no question, and shows one element, that the answer to a yes-or-no question is Yes or No, that the reply names the file and transaction changed and whether it is saved, and that nothing in the reply is model state the BIMster did not ask about.
