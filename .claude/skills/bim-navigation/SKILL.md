---
name: bim-navigation
description: "How to navigate a BIM, such as the MER99 corridor model in Lexocad, cadwork or an IFC file, the way the author does: find, name and report an element by its Object (IFC type and Name) and its Work area (the IFC structure: site, building, storey), the O and W of skill arow. Use this skill whenever an agent looks for an element, reports what an element is or where it is, compares an element with its counterpart, reads a screenshot of the Lexocad or cadwork BIM Viewer panels, or says an element is missing, misnamed or misplaced. Use it before giving an element id, a coordinate, an offset or a component as the answer."
---

# Navigating a BIM

v0.3, 2 December 2026

The author navigates a BIM through the IFC Structure panel and the IFC Type panel, as skill ifc-layer-structure-type says, and names a thing by AROW (skill arow). An agent that answers with element ids, coordinates, offsets and components gives the author nothing to navigate by. This skill gives the way to find and report an element so that the author can find it in the panels.

## What to report for an element

Report the element in AROW, with only the parts that apply (skill arow):

| Part | What it is in a BIM | Where the author sees it |
|---|---|---|
| A, Action | none for an element of the product model | not shown |
| R, Resource | not needed to find an element | not shown |
| O, Object | the IFC type and the Name, such as IfcPavement "Roadway" | the IFC Type panel and the Name field of the Modify panel |
| W, Work area | the IFC structure: site / building / storey, such as Site (1) / Mainline SR 99 / Mainline SR 99 1950 | the IFC Structure panel and the Site, Building and Storey fields of the Modify panel |

Do not report whether an element is visible. Visibility is irrelevant, unless for some reason it is: the author turns elements on and off with the lights while working, so the light of an element says nothing about the element (the author, 1 December 2026: "visibility is irrelevsant unless for some reason it is"). Report it only when the question is about visibility, such as why an element does not show.

Write each element as one row: IFC type, Name, site / building / storey. An element id, a GlobalId, a coordinate, an offset or a component is evidence for the row, given after it and only when it bears on the decision; it is never the answer.

## How to find an element

1. **Read the author's screenshot first.** The Modify panel of Lexocad shows the selected element's Site, Building, Storey, Name and IFC Type. That is its O and W. Start from it.
2. **Find the counterpart by O and W.** A missing element is looked for as the same Object in the matching Work area: the same IFC type and Name, in the storey where its twin sits. For example, the northbound twin of a southbound IfcPavement "Roadway" in Mainline SR 99 / Mainline SR 99 1950 is an IfcPavement "Roadway" on the northbound side, and it belongs in the same storey.
3. **List the Work area.** List the elements of the storey by IFC type and Name, then of the neighbouring storeys and buildings. An element in the wrong storey, or with a wrong Name, is the usual reason it looks missing.
4. **Use geometry only to confirm.** Coordinates and offsets confirm that a candidate is the twin; they do not choose the place to look, and they are not reported as the finding.
5. **Report in AROW.** State the finding as rows of IFC type, Name and site / building / storey: the element as it is, and where it belongs.

## In Lexocad

- `Base.StringTool.toStlString` turns a Base.String, such as a name, into text.
- Work area of an element: `e.getSpatialStructure()` gives the storey; `doc.getBuildings()` and `b.getBuildingStoreys()` give the building of that storey; `doc.getSites()` and `site.getBuildings()` give the site.
- Object: `e.getIfcType()` and `e.getUserName()`.
- `e.getBoundingBox()` is in the geometry's own frame; `Topo.ShapeTool.getBoundingBox(e.getShape())` is in world coordinates.

## How an agent got lost, 1 December 2026

The author asked for "the northbound 1950 earthwork lane", and sent a screenshot with an IfcPavement "Sidewalk" selected, in Site (1) / Mainline SR 99 / Mainline SR 99 1950. The agent did not start from that screenshot. It searched the storeys whose names said "embank", took IfcCivilElement "G30-01" in Embankment 1950 / Northbound embank <unused> for the missing element, and moved it to a new storey before the author saw that it was the wrong element. When the author said "it is not embankment", the agent found the twin, IfcPavement "Sidewalk" with IfcEarthworksFill "Side slope", hidden in Site (1) / Mainline SR 99 / Mainline SR 99 2026, but reported it by element ids, offsets, components and colours. The author asked "what are these?", and then for the Object (IFC type and Name) and the Work area (the IFC structure). Read as in this skill, the answer was in the screenshot's Modify panel and in one storey list. The Names were wrong as well: an earlier agent had taken the source names literally. On the 1950 mainline and its bridges, the "Sidewalk" elements were the roadways and the "Side slope" elements beside them the shoulders; on 2 December 2026 they became IfcPavement "Roadway" and IfcPavement "Shoulder".

## Check before answering

Before reporting an element, check that the reply names it by IFC type and Name, gives its site / building / storey, leaves out whether it is visible unless the question is about visibility, starts from what the author's screenshot shows, and gives ids, coordinates and components only after that, as evidence.
