---
name: ifc-element-naming
description: "How to name, class and place IFC elements by the AROW schema (Action, Resource, Object, Work area) of Mourgues, Fischer and Kunz (2008), so that a person or an AI agent can reason on them: the Object in the IFC class and the element's Name, the Work area in the spatial structure (site, building or facility, storey), and the Resource and Action outside the product model. This skill holds what was the skill arow. Use it whenever an agent creates, imports, renames, reclasses or reorganises IFC elements, sites, buildings, facilities or storeys, in any IFC model or in the tool that writes it (Lexocad, cadwork, Civil 3D); whenever an element carries only a code name, or a name that misleads; whenever an agent describes an activity, a crew or a work scope for a schedule, a cost or a field instruction; whenever the user says AROW, Object, Work area, Name, ObjectType or IFC class; and before an agent reasons from element names, for example where a K-rail goes at the edge of a road."
---

# IFC element naming

v1.2, 2 December 2026

A model's names are what an agent reasons on. When an element carries only a code, or a name that says the wrong thing, an agent guesses, and can lay a K-rail in a drainage ditch it took for a lane. Naming by the AROW schema prevents that: a model whose names follow AROW can be searched by its four parts; a model whose names mix them, or hide them in codes, cannot.

## The schema (source 1)

AROW describes a construction activity as "an Action that happens on a Resource of an Object in a specific Work area" (source 1, p. 18). Mourgues, Fischer and Kunz built it for FIPAPM, a method that finds, from the product and process models, what a crew needs for an activity and fills a field-instruction template (source 2).

| Part | Definition (source 1) | Examples (source 1, Table 1, p. 19) | In IFC (source 1, pp. 21-22) |
|---|---|---|---|
| Action | what happens | Pour, Place, Set | the process model, not the product model |
| Resource | the material that becomes part of the object or gives it shape (p. 18) | Concrete, Rebar, Forms, Wire mesh | IfcMaterial |
| Object, Element | the building component | Walls, Wall footings, Columns, Slab on grade | IfcBuildingElement and its subtypes |
| Object, Subgroup | a subset of the component, one level down in a work breakdown structure | All, Type A, Balcony | a group the element is assigned to |
| Work area, Building | the project area | Garage, Building 3, Terminal B1 | IfcBuilding |
| Work area, Level | a level of that area | 4th floor, Foundations | IfcBuildingStorey |
| Work area, Zone | a region of the level: column lines, a construction zone such as a pour, an arbitrary area, or the whole level (pp. 19-20) | CL 6 to 12 and A to D; Pour 2 | IfcZone |

AROW extends OAR (Object, Action, Resource), the activity ontology of Darwiche et al. (1988, as source 1 gives it, p. 9). OAR's Resource is any resource: labor, equipment, material or information. Source 1 narrows it to material, because a field instruction serves one crew (p. 18).

The method finds an element by matching these values, so it finds only what is named by them. Three rules of source 1 carry over to every model:

- **One value for one thing.** The schema "does not specify the values" (p. 43): whether a resource is "rebar" or "reinforcement steel" is the company's choice, but everyone who models and reads the model uses the same value throughout.
- **Granularity follows the work area.** The elements must be as small as the work areas the crews work in: if walls are poured in lengths of no more than 75 ft, the wall elements must allow a work area of that length (p. 22).
- **Civil work needs more than building, level and zone.** Source 1 says its work area may not suit civil and industrial projects (p. 43). IFC 4.3 adds the facilities that fill that gap (rule 3).

## How the four parts are written

| Part | What it holds | Where it is written |
|---|---|---|
| A, Action | a verb in the style of a CSI specification: Place, Excavate, Build, Set, Pour | the activity's name, in the schedule and in the skills |
| R, Resource | labor, equipment and material (L/E/M), OAR's broader Resource, which suits scheduling and costing crews | the schedule, the estimate and the skills, for example the crews of skill haul-road |
| O, Object | the element and the detail that tells one part from another, such as a traffic lane from a shoulder | the IFC class and predefined type, then the element's Name |
| W, Work area | site, building or facility, storey, and a sub-storey below it | the IFC spatial structure, never an element's Name. A site, building or storey is the Work area, so its own Name names the place, as source 1's "Building 3" and "Foundations" do |

A sub-storey is a storey split into parts: a storey with composition type PARTIAL. Use it for zones, pours or station ranges.

For a road, no IFC element type tells the roadway, the shoulder and the gore apart (source 4): IfcPavement has only FLEXIBLE and RIGID, IfcCourse only layer types (PAVEMENT, CORE, FILTER and others), IfcKerb none. So within one IFC type the Name separates them. The storeys of the road's building can carry the same split, one storey to a part, each named for its place (rule 3).

## The rules

1. **The class says what the element is.** Give each element the IFC class and predefined type that match it, not IfcBuildingElementProxy. In IFC 4.3 (source 4): IfcPavement (FLEXIBLE, RIGID) for a pavement, IfcEarthworksCut, IfcEarthworksFill (EMBANKMENT, SLOPEFILL, BACKFILL, SUBGRADE and others), IfcWall, IfcFooting, and so on. When no class fits, use the proxy with ObjectType set to what it is.
2. **An element's Name says Object and Subgroup, in words, and nothing of the Work area.** Write the element, then the subgroup where one is needed: "Traffic lane", "Shoulder", "Drainage ditch", "Gore slope", "Wall footing, type A". The place (a ramp, a wall, a pour) is the Work area and belongs in the spatial structure (rule 3); a Name such as "Shoulder, north ramp" repeats the Work area that the storey already holds.
3. **The spatial structure is the work area.** Site, then building, then storey, as source 1's Building, Level and Zone, for a road as for a building. Put a road, a ramp or a haul road in an IfcBuilding under the site, with an IfcBuildingStorey for each part, such as a lane, a shoulder or a gore. Lexocad 31's IFC Structure pane and the cadwork BIM Viewer's IFC Structure panel list sites, buildings and storeys, not IfcRoad or IfcRoadPart (skill ifc-layer-structure-type), so a road held in an IfcRoad cannot be found, made active or turned off there. IFC 4.3 also has IfcRoad and IfcRoadPart for a road (source 4); use them only in a model whose tools list them. A station range or a pour is a sub-storey, an IfcZone or a construction zone.
4. **A site, building or storey is named for its place, and for nothing else.** Its Name says where, in words, as source 1's "Building 3", "4th floor" and "Pour 2" do: "Retaining Wall 3", "Back face", "Pour 1", "Ramp 2", "Northbound". The Name holds no Resource ("Wall forms"), no kind of element ("Studs", "Kickers"), no use or era ("construction access", "unused"), no code ("G38-01"), and no gloss in parentheses. When a name needs a gloss to be understood, choose a plainer name. A storey named for a kind of element duplicates the IFC Type panel, which already turns elements off by class (skill ifc-layer-structure-type).
5. **Temporary works sit in the Work area they serve.** Wall forms, kickers, K-rail and their pads are elements of the work they serve, not places of their own. Put the forms of a wall in the wall's building, with a storey for each face, named "Back face" and "Front face", and a sub-storey of the face for each pour. Elements that stand within a distance of something, such as the kickers within 12 ft of a traffic lane, are a zone of their storey, named for the place in words: "Within 12 ft of the northbound lane". A haul road is a place of its own, a road, so it has its own building, named for where it runs.
6. **Write the Object in one field: Name.** Within one class, IFC offers two fields that can carry the Object: Name (IfcRoot.Name) and ObjectType (IfcObject.ObjectType), which some authoring tools fill from a field of their own. One of them is enough; use Name, because every tool and agent reads it. Leave ObjectType as the tool wrote it, except where rule 1 or a USERDEFINED predefined type (the gore above) needs it.
7. **The Resource and the Action stay out of the product model's names,** except where the element is itself a resource, such as a form or a K-rail section: then its Name says the resource and the object it serves: "Wall form stud 2x6", "Rebar, wall footing".
8. **One word for one thing,** across the model and the skills (source 1, p. 43). Take the word from the governing source, not from a software tool: for a road, the design manual of the agency that owns the road, such as the Caltrans Highway Design Manual. The slope from the edge of the shoulder down or up to the ground is a "side slope" (source 5, Topic 304, Side Slopes); Civil 3D calls it daylight, and its foot or top on the ground is the catch point (source 5, Index 304.1).
9. **Elements built at different times stay apart.** Put elements that go up at different times in different facilities or storeys, as the forms on the back face and the front face of a retaining wall are (rule 5).
10. **Before reasoning from a name, check it against the geometry.** If the name and the shape disagree (a "lane" that lies below the ground beside it), report the disagreement and do not reason from the name.

## Renaming

1. Propose each new Name and class to the person who knows the element, with the figure post of skill working-with-a-bimster. That skill holds how the post is made and how the person's word is taken.
2. Keep the GlobalId. Change Name, ObjectType or the class. A change of class can give the element a new GlobalId; check that the GlobalId and the containment survive, or set Name and ObjectType only.
3. Where an element sits in a storey named for an era or a use, move it to the storey of its place, or rename the storey for the place.
4. Edit the names in the tool that wrote the model, or as text on the element's line of the IFC file, as AGENTS.md says under "How to edit one line of an `*.ifc` file".
5. Read back each changed element after the edit.

The root `README.md` records the names set in this repository's model.

## Check before answering

- Before relying on a name: the class, the Name and the geometry agree.
- Before naming or renaming: the class and predefined type are the closest IFC has; an element's Name says the object and its subgroup in words and nothing of the Work area; a site, building or storey is named for its place, in words, with no Resource, kind of element, use, code or gloss in parentheses; temporary works sit in the storey of the work they serve; the Object is not written a second time in ObjectType; the element sits in the storey of its place; the word is the one already used for the same thing in the model and the governing source.
- When describing an activity: the Action is a specification verb, the Resource is labor, equipment and material, the Object and the Work area are named as in the model.

## Sources

1. Claudio Mourgues, Martin Fischer and John Kunz. Method to Produce Field Instructions from Product & Process Models for Cast-In-Place Concrete Operations. CIFE Working Paper #110, Center for Integrated Facility Engineering, Stanford University, December 2008. Read on 1 December 2026: sections 3, 4.1, 4.2 and 6.2. https://purl.stanford.edu/rf458fw0337 (PDF: https://stacks.stanford.edu/file/rf458fw0337/WP110.pdf). A journal version is in Automation in Construction (2011), https://www.sciencedirect.com/science/article/abs/pii/S0926580511001476, not read for this skill.
2. Claudio Mourgues and Martin Fischer. A Work Instruction Template for Cast-In-Place Concrete Construction Laborers. CIFE Working Paper #109, Stanford University, December 2008. https://purl.stanford.edu/md598sr4290. The field-instruction template that the method of source 1 fills; not needed for the rules above.
3. CIFE. Automated Generation of Context Information for Construction Crews at the Workface, research project page, progress report of April 2020, which cites AROW. Read on 1 December 2026. https://cife.stanford.edu/automated-generation-context-information-construction-crews-workface
4. buildingSMART. IFC 4.3 (IFC4X3_ADD2) schema, as shipped with ifcopenshell 0.9.0: the attributes of IfcRoot (Name, Description) and IfcObject (ObjectType), and the enumerations IfcRoadPartTypeEnum, IfcPavementTypeEnum and IfcEarthworksFillTypeEnum, read from the schema on 1 December 2026. The definitions of the attributes were not read; the documentation site refused the automated fetch.
5. Caltrans. Highway Design Manual, Chapter 300, Geometric Cross Section, 29 September 2023, Topic 304, Side Slopes. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-092923-a11y.pdf
