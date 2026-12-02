---
name: arow
description: "The AROW schema (Action, Resource, Object, Work area) of Mourgues, Fischer and Kunz (2008), and how this repository uses it to name and place IFC elements so that an agent can reason on them: the Object in the element's Name; the Work area in the IFC spatial structure; the Resource in the skills; the Action as a specification verb. Use this skill whenever an agent names, renames or classifies an IFC element, a site, a building or a storey, in any IFC model or in the tool that writes it, and whenever an agent describes an activity, a crew or a work scope for a schedule, a cost or a field instruction."
---

# AROW

v0.4, 2 December 2026

AROW describes a construction activity as "an Action that happens on a Resource of an Object in a specific Work area" (source 1, p. 18). Mourgues, Fischer and Kunz built it to find, from the product and process models, what a crew needs for an activity. A model whose names follow AROW can be searched by those four parts; a model whose names mix them, or hide them in codes, cannot. This skill gives the schema from source 1, the way this repository uses it, and the rules for naming IFC elements by it. Skill ifc-element-naming gives the IFC classes and attributes.

## The schema in source 1

| Part | Source 1's definition | Source 1's examples (Table 1, p. 19) |
|---|---|---|
| Action | what happens | Pour, Place, Set |
| Resource | the material that becomes part of the object or gives it shape (p. 18) | Concrete, Rebar, Forms, Wire mesh |
| Object, Element | the building component | Walls, Wall footings, Columns, Slab on grade |
| Object, Subgroup | a subset of the component, as one level down in a work breakdown structure | All, Type A |
| Work area, Building | the project area | Garage, Building 3, Terminal B1 |
| Work area, Level | a level of that area | 4th floor, Foundations |
| Work area, Zone | a region of the level: column lines, a construction zone such as a pour, an arbitrary area, or the whole level (pp. 19-20) | CL 6 to 12 and A to D; Pour 2 |

Source 1 maps the parts to IFC (pp. 21-22): the Element to IfcBuildingElement and its subtypes, the Resource to IfcMaterial, the Building, Level and Zone to IfcBuilding, IfcBuildingStorey and IfcZone, and the Subgroup to a group the element belongs to. It adds three rules: one value for one thing throughout the company (p. 43), elements as small as the work areas the crews work in (p. 22), and a warning that civil and industrial work may need more than building, level and zone (p. 43).

Source 1 extends OAR (Object, Action, Resource), the activity ontology of Darwiche et al. (1988, as source 1 gives it, p. 9). OAR's Resource is any resource, labor, equipment, material or information; source 1 narrows it to material because a field instruction serves one crew (p. 18).

## AROW in this repository

The author set this use on 1 December 2026:

| Part | Here | Where it is written |
|---|---|---|
| A, Action | a verb in the style of a CSI specification: Place, Excavate, Build, Set, Pour | the activity's name, in the schedule and in the skills |
| R, Resource | labor, equipment and material (L/E/M), OAR's broader Resource | the skills, for example the crews of skill haul-road |
| O, Object | the IFC type, with the detail that tells one part from another | the element's class and its Name. The author said: "we have IFC component or attribute: name as fields to seperate between IFC Type", and "we only need one or the other"; this repository uses Name |
| W, Work area | the IFC spatial structure: site, building (or facility), storey, sub-storey | the tree of sites, buildings and storeys, never an element's Name. The Name of a site, building or storey is the Work area: it names the place, as source 1's "Building 3" and "Foundations" do |

## Naming an IFC element by AROW

1. **An element's Name holds the Object only.** Write the element, and the subgroup where one is needed: "Traffic lane", "Shoulder", "Drainage ditch", "Gore slope", "Wall form stud 2x6". Do not put the Work area in the Name: "Shoulder, ramp 1" is wrong, because "ramp 1" is W and the storey "Ramp 1" already holds it. The author called the first names of 1 December 2026 "in violation of AROW" for that reason.
2. **One field, not two.** Write the Object once, in Name (IfcRoot.Name), and not again in ObjectType (IfcObject.ObjectType), which some authoring tools fill from a field of their own. Writing the Object in both says it twice. Name is the field chosen because it is the IFC attribute that every tool and agent reads. Leave ObjectType as the tool wrote it.
3. **The class says as much as IFC can.** Use the IFC class and predefined type that fit (skill ifc-element-naming). Where IFC has no type that separates the parts, as for roadway, shoulder and gore, the Name carries the difference.
4. **The Work area is the spatial structure.** Put the element in the site, building and storey of the place where it is built; split a storey into sub-storeys (composition type PARTIAL) for zones, pours or station ranges. A storey whose name says an era or a use, not a place, is not a Work area: move the element, or rename the storey for the place. Name each site, building and storey for the place it is, because it is the Work area: a building named for a wall, such as "Wall forms, Wall A", is right, and its storeys are named for the parts of the place. Rule 1, no Work area in the Name, is for elements, not for the spatial structure.
5. **The Resource and the Action stay out of the product model's names,** except where the element is itself a resource, such as a form or a K-rail section: then its Name says the resource and the object it serves ("Wall form stud 2x6").
6. **One word for one thing,** across the model and the skills (source 1, p. 43). Take the word from the governing source, not from a software tool: for a road, the design manual of the agency that owns the road, such as the Caltrans Highway Design Manual. The slope from the edge of the shoulder down or up to the ground is a "side slope" (Highway Design Manual, Chapter 300, Topic 304, Side Slopes); Civil 3D calls it daylight, and its foot or top on the ground is the catch point (Index 304.1).

## Writing the names

- Name is IfcRoot.Name.
- Edit them as text on the element's line of the IFC file, as AGENTS.md says under "How to edit one line of an `*.ifc` file", or in the tool that wrote the model.
- Read the element back after the edit.

The root `README.md` of this repository records the names set in its model.

## Check before answering

Before naming or renaming, check each part: an element's Name holds the Object and nothing of the Work area; a site, building or storey is named for its place, the Work area; the Object is not written a second time in ObjectType; the element sits in the storey of its place; and the words match the words already used for the same thing. Read the element back after the change.

## Sources

1. Claudio Mourgues, Martin Fischer and John Kunz. Method to Produce Field Instructions from Product & Process Models for Cast-In-Place Concrete Operations. CIFE Working Paper #110, Center for Integrated Facility Engineering, Stanford University, December 2008. Read on 1 December 2026: sections 3, 4.1, 4.2 and 6.2. https://purl.stanford.edu/rf458fw0337 (PDF: https://stacks.stanford.edu/file/rf458fw0337/WP110.pdf). A journal version is in Automation in Construction (2011), https://www.sciencedirect.com/science/article/abs/pii/S0926580511001476, not read for this skill.
2. Claudio Mourgues and Martin Fischer. A Work Instruction Template for Cast-In-Place Concrete Construction Laborers. CIFE Working Paper #109, Stanford University, December 2008. https://purl.stanford.edu/md598sr4290. The field-instruction template that the method of source 1 fills.
3. CIFE. Automated Generation of Context Information for Construction Crews at the Workface, research project page, progress report of April 2020, which cites AROW. Read on 1 December 2026. https://cife.stanford.edu/automated-generation-context-information-construction-crews-workface
4. Caltrans. Highway Design Manual, Chapter 300, Geometric Cross Section, 29 September 2023, Topic 304, Side Slopes. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-092923-a11y.pdf
