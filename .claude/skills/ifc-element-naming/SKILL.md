---
name: ifc-element-naming
description: "How to name and place IFC elements so that a person or an AI agent can reason on them: what an element is, what it is made of or shaped by, and where it is, following the AROW schema (Action, Resource, Object, Work area) of Mourgues, Fischer and Kunz. Use this skill whenever an agent creates, imports, renames or reorganises IFC elements, sites, facilities or storeys, in Lexocad, cadwork or an IFC file; whenever an element carries only a code name such as G38-01, or a name that misleads; and before an agent reasons from element names, for example where a K-rail goes at the edge of a road."
---

# IFC element naming

v0.4, 1 December 2026

A model's names are what an agent reasons on. When an element carries only a code, or a name that says the wrong thing, the agent guesses, and a guess built on that is wrong. On 1 December 2026 an agent took #389510, named "2009 NB to ramp 1 lower", for the ramp 1 lane: it was a drainage ditch strip in the gore, and the lane was #388978, named only "G38-01", of the same IFC class. The K-rail it laid stood in the ditch. This skill gives the rule that prevents that, from the AROW schema.

## The source: AROW

Mourgues, Fischer and Kunz (2008, source 1) built a method, FIPAPM, that produces field instructions for crews from the product and process models. Its activity schema, AROW, says that "an Action happens on a Resource of an Object in a specific Work area" (source 1, p. 18):

| AROW part | What it holds | Example (source 1, Table 1, p. 19) | Where it lives in IFC (source 1, pp. 21-22) |
|---|---|---|---|
| Action | what is done | Place | the process model, not the product model |
| Resource | the material that is part of the object or gives it shape | Rebar, Forms, Concrete | IfcMaterial |
| Object: Element | the building component | Wall footings | IfcBuildingElement and its subtypes |
| Object: Subgroup | a subset of that component, as in a work breakdown structure | All, Type A, Balcony | a group the element is assigned to |
| Work area: Building | the project area | Building 3 | IfcBuilding |
| Work area: Level | a level of that area | Foundations | IfcBuildingStorey |
| Work area: Zone | a region of the level: column lines, a construction zone such as a pour, an arbitrary area, or the whole level | CL 6 to 12, A to D | IfcZone |

### AROW in this repository

The author set how AROW is used here, on 1 December 2026:

| AROW part | In this repository |
|---|---|
| A, Action | a verb in the style of a CSI specification: Place, Excavate, Build, Set, Pour |
| R, Resource | labor, equipment and material (L/E/M), as the skills define them, for example the crews of skill haul-road |
| O, Object | the IFC type, with the detail that tells one part from another, such as a traffic lane from a shoulder |
| W, Work area | the IFC spatial structure: site, building (or facility), storey, and a sub-storey below it |

Two notes on this use:

- Source 1 takes Resource narrower: only the material that is part of the object or gives it shape, because a field instruction serves one crew (p. 18). The original activity ontology it extends, OAR (Darwiche et al., 1988, as source 1 gives it), takes Resource as any resource: labor, equipment, material or information. The L/E/M Resource here is OAR's, which suits scheduling and costing crews.
- For a road, no IFC element type tells the roadway, the shoulder and the gore apart (source 2): IfcPavement has only FLEXIBLE and RIGID, IfcCourse only layer types (PAVEMENT, CORE, FILTER and others), IfcKerb none. So within one IFC type the Name separates them. The author said: "we have IFC component or attribute: name as fields to seperate between IFC Type" and "we only need one or the other"; this repository uses Name (skill arow). The spatial structure can carry the same split: IfcRoadPart has TRAFFICLANE, SHOULDER, HARDSHOULDER, SOFTSHOULDER, ROADSIDE and others, but no gore, so a gore is USERDEFINED with ObjectType "Gore". A sub-storey is a storey split into parts, in Lexocad a storey with composition type PARTIAL.

The method finds an element by matching these values, so it can only find what is named by them. Three rules of source 1 carry over to every model:

- **One value for one thing.** The schema "does not specify the values" (p. 43): whether a resource is "rebar" or "reinforcement steel" is the company's choice, but everyone who models and reads the model must use the same value throughout.
- **Granularity follows the work area.** The size of the elements must allow the work areas the crew works in: if walls are poured in lengths of no more than 75 ft, the wall elements must allow a work area of that length (p. 22).
- **Civil work needs more than building, level and zone.** Source 1 says its work area may not suit civil and industrial projects (p. 43). IFC 4.3 adds the facilities that fill that gap (below).

## The rules

1. **The class says what the element is.** Give each element the IFC class and predefined type that match it, not IfcBuildingElementProxy. In IFC 4.3 (source 2): IfcPavement (FLEXIBLE, RIGID) for a pavement, IfcEarthworksCut, IfcEarthworksFill (EMBANKMENT, SLOPEFILL, BACKFILL, SUBGRADE and others), IfcWall, IfcFooting, and so on. When no class fits, use the proxy with ObjectType set to what it is.
2. **The Name says Object and Subgroup, in words, and nothing of the Work area.** Write the element, then the subgroup where one is needed: "Traffic lane", "Shoulder", "Drainage ditch", "Gore slope", "Wall footing, type A". The place (ramp 1, RW3, pour P12) is the Work area and belongs in the spatial structure (rule 4; skill arow). A resource element names its resource and its object: "Wall form stud 2x6", "Rebar, wall footing". Use the same word for the same thing everywhere (rule of source 1, p. 43).
3. **Codes go in Tag, not in Name.** IfcElement's attribute Tag holds an identifier of the occurrence (source 2). Put a code such as G38-01 there, or after the words of the Name in parentheses, so that a reader and earlier notes can still find it. A code alone is not a name.
4. **The spatial structure is the work area.** Site, then facility, then part or storey, as source 1's Building, Level and Zone. For a building: IfcBuilding and IfcBuildingStorey. For a road (source 2): IfcRoad and IfcRoadPart, with the predefined types TRAFFICLANE, SHOULDER, HARDSHOULDER, SOFTSHOULDER, CARRIAGEWAY, ROADSIDE, ROADSEGMENT, CENTRALRESERVE and others; a station range or a pour is an IfcZone or a construction zone. A storey named for an era or a use ("Northbound embank <unused>") does not tell where the element is.
5. **Elements built at different times stay apart.** Put elements that go up at different times in different facilities or storeys, as the inner and outer wall forms are (skill wall-form-buildings).
6. **Before reasoning from a name, check it against the geometry.** If the name and the shape disagree (a "lane" that lies below the ground beside it), say so and ask the author; do not reason from the name.

## Renaming

- Ask the author for each new Name, one element at a time, as a yes-or-no question that quotes the old and the new Name. The author knows what the element is; the agent's reading of the geometry is a proposal.
- Keep the GlobalId. Change Name, Tag, ObjectType or the class; in Lexocad, `elem.convertToIfcType(name)` returns a new element, so check that the GlobalId and the containment survive, or set Name and ObjectType only.
- In an IFC file of this repository, edit the element's line as text, never through ifcopenshell (AGENTS.md), and push it on a branch as a pull request.
- Read back each changed element after the edit.

## Check before answering

Before relying on a name, check that the class, the Name and the geometry agree. Before renaming, check that the new Name says the object and its subgroup in words, that any code is kept in Tag or in parentheses, that the same word is used for the same thing as elsewhere in the model, and that the author chose it.

## Sources

1. Claudio Mourgues, Martin Fischer and John Kunz. Method to Produce Field Instructions from Product & Process Models for Cast-In-Place Concrete Operations. CIFE Working Paper #110, Stanford University, December 2008. Read on 1 December 2026, sections 4.1, 4.2 and 6.2. https://purl.stanford.edu/rf458fw0337 (PDF: https://stacks.stanford.edu/file/rf458fw0337/WP110.pdf). The CIFE project page that cites AROW: https://cife.stanford.edu/automated-generation-context-information-construction-crews-workface
2. buildingSMART. IFC 4.3 (IFC4X3_ADD2) schema, as shipped with ifcopenshell 0.9.0: the attributes of IfcRoot (Name, Description), IfcObject (ObjectType) and IfcElement (Tag), and the enumerations IfcRoadPartTypeEnum, IfcPavementTypeEnum and IfcEarthworksFillTypeEnum, read from the schema on 1 December 2026. The definitions of the attributes were not read; the documentation site refused the automated fetch.
3. Claudio Mourgues and Martin Fischer. A Work Instruction Template for Cast-In-Place Concrete Construction Laborers. CIFE Working Paper #109, Stanford University, December 2008. https://purl.stanford.edu/md598sr4290. The template that FIPAPM fills; not needed for the rules above.
