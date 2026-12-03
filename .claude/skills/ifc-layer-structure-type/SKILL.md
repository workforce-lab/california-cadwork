---
name: ifc-layer-structure-type
description: "How to turn elements off in the cadwork BIM Viewer with its IFC Structure and IFC Type lights, why its IFC Layer lights do nothing in an IFC4 or IFC 4.3 file (the viewer, not a broken file), and what a round trip through Lexocad's IFC import and IFC 4.3 export keeps and loses: SuperBlocs, GlobalIds, lx_ property sets, the Layer 2d site. Use it whenever the user says the layer lights or lamps do not work, wants to hide or isolate elements in the viewer, makes or changes an IFC 4.3 file for the viewer, or opens, imports, edits and re-exports an IFC file in Lexocad, even without naming the panels."
---

# Turning elements off in the cadwork BIM Viewer, and the Lexocad round trip

v1.2, 2 December 2026

The cadwork BIM Viewer has three panels with a light beside each line: IFC Structure, IFC Layer and IFC Type. cadwork's manual calls the lights lamps. A light turns off the elements of its line.

In this repository, the root `README.md` names the files on which the facts below were measured, with their dates and counts. In an answer to a user, cite those tests, not this skill.

## The IFC Layer lights in an IFC 4.3 file

In the cadwork BIM Viewer, the IFC Layer lights do not turn elements off in an IFC4 or IFC 4.3 file: the light changes colour and the elements stay visible. This is how the viewer behaves with these schemas, in every tested IFC4 and IFC 4.3 file with layers (table below); it is not a sign of a fault in the file. Turn elements off with the IFC Structure lights and the IFC Type lights.

Do not change a file's layers, its spatial structure or its schema to make the IFC Layer lights work. Rewriting the layers in one form after another, each to be tested by hand in the viewer, does not make them work; the tests below already cover those forms, and a Lexocad IFC4.3 export, made in a minute, shows that Lexocad writes no IFC layer at all.

## How to turn off elements

In an IFC 4.3 file, turn elements off with the IFC Structure lights and the IFC Type lights. So an IFC 4.3 file made for the viewer needs two things:

- **A spatial structure that the IFC Structure panel lists.** The panel lists the project, the sites, the buildings and the storeys. It does not list IfcRoad, IfcRoadPart or IfcBridge, so the elements in them cannot be turned off there. Lexocad 31's IFC Structure pane lists the same and no more, so an element in an IfcRoad cannot be found or made active there either. Put the elements in buildings and storeys.
- **An IFC class for each element.** The IFC Type panel lists the classes, such as IFCWALL, IFCFOOTING and IFCEARTHWORKSFILL, with the count of visible elements over the count of all, such as 18/18.

## IFC Layer

- Leave a file's IFC layers where they are. They are the record of the layers of the tool that wrote them, such as the layers that Civil 3D writes, although the viewer cannot switch elements with them.
- The IFC Layer lights turned elements off in an IFC2X3 file and did not in IFC4 or IFC 4.3 files.
- Lexocad 31's own IFC4.3 export writes no IFC layer. An export made with the IFC4.3 option, and the other settings as the dialog shows them, has no IfcPresentationLayerAssignment, and its IFC Layer panel is empty.
- In IFC 4.3 these changes did not make the IFC Layer lights work: the elements in the site or in a building storey; IfcPresentationLayerWithStyle or a plain IfcPresentationLayerAssignment; the layer on the shape representation or on its geometric items.
- Do not convert an IFC 4.3 file to IFC2X3 or IFC4 for the IFC Layer lights: neither schema has IfcAlignment, IfcReferent, IfcRoad, IfcBridge or IfcEarthworksFill.

## Layer 2d

With the option Export Layer 2D on, Lexocad's IFC4.3 export writes a second site and a building, both named Layer 2d. They hold no elements, so their lights in the IFC Structure panel turn nothing off. To export without them, turn the option Export Layer 2D off, and check that the export holds no site or building named Layer 2d.

## The tests

Files opened in the viewer, with IFC Layer lights turned off. The test files hold the same four elements, three curbs and an approach slab, each on its own layer.

| File | Schema | Written by | IFC Layer lights |
|---|---|---|---|
| A Civil 3D export converted to IFC 4.3, and the files made from it | IFC4X3_ADD2 | IfcOpenShell | Elements stayed on |
| Test file, elements in the site, IfcPresentationLayerWithStyle | IFC4X3_ADD2 | IfcOpenShell | Elements stayed on |
| Test file, elements in a building storey | IFC4X3_ADD2 | IfcOpenShell | Elements stayed on |
| Test file, plain IfcPresentationLayerAssignment | IFC4X3_ADD2 | IfcOpenShell | Elements stayed on |
| Test file, layers on the geometric items | IFC4X3_ADD2 | IfcOpenShell | Elements stayed on |
| Test file exported by Lexocad's scripting interface | IFC4 | Lexocad | Elements stayed on |
| A Lexocad model exported to IFC 4, then converted to IFC 4.3 | IFC4X3_ADD2 | Lexocad's IFC 4 export, then IfcOpenShell | Elements stayed on |
| A Lexocad model exported with Lexocad 31's IFC4.3 export | IFC4X3_ADD2 | Lexocad 31's IFC4.3 export | No IFC layer in the file |
| Test file exported by Lexocad's scripting interface | IFC2X3 | Lexocad | Elements turned off |

## Lexocad's IFC import and the round trip

To add content in Lexocad to an IFC file, the file makes a round trip through Lexocad: it goes in, is edited, and is exported again. What Lexocad's import does decides what survives:

- Lexocad's API guide, Python/Scripts/08_File_IO/README.md, says that IFC import and export carry only the geometry and part of the data and are not a full round trip. Only the .lxz format carries the whole document.
- An import of an IFC 4.3 file into a new document in the Lexocad window makes one SuperBloc: the saved .lxz holds one element, an IfcBuildingElementProxy named "IFC:" and the file's name, and none of the file's GlobalIds. Its IFC4.3 export holds no element and no geometry: an empty project, the site "Site" with "Building 1" and "Storey 1", and an empty site and building "Layer 2d".
- Lexocad's API has a setting, openIFCWithSuperBloc, and a command that converts a SuperBloc into Lexocad elements, OpenLxCmd.CmdConvertSuperblocToLexocadElements. Run in a hidden Lexocad on such a saved .lxz, the command returned False, and the model kept its one SuperBloc.
- In a hidden Lexocad, an import of a large IFC file with IFC_Importer did not finish within the time limit of the MCP tool run_cad_script_headless.
- Lexocad writes only the spatial structure that its model holds. Lexocad 31's own IFC4.3 export of a model with no buildings or storeys puts every element into "Storey 1" of "Building 1", so buildings and storeys that an IFC file holds and the Lexocad model does not come from outside Lexocad.
- Buildings and storeys made by script, with lx.Building, lx.BuildingStorey and storey.addElement, come out of Lexocad's IFC export with their elements, and a GlobalId set with setGlobalId comes out on its element. This was tested with an IFC4 export.
- Lexocad's scripting exporter wrote IFC4 for setIfcVersion(4) and IFC2X3 for every other value tried: 5, 43, and 9, which is LxIfcModel.IFC4X3. An IFC 4.3 export goes through the export dialog in the Lexocad window.
- Work done on an exported IFC file outside Lexocad is not in the Lexocad model, so a file rebuilt from a new export loses it, and that work has to be done again.

## Opening an IFC file in Lexocad from the cadwork BIM Viewer

To open an IFC file in Lexocad with its IFC structure, open the file in the cadwork BIM Viewer, and choose File > Start Lexocad ... in the viewer. Opened this way, the file keeps its IFC structure: Lexocad's IFC Structure panel lists the site, the buildings and their storeys. An import into a new document in the Lexocad window makes one SuperBloc instead (section above).

## What Lexocad's IFC 4.3 export does in a round trip

A file opened from the viewer in Lexocad 31 and exported again as IFC 4.3, compared with the file before the round trip:

- Every element kept its GlobalId and its IFC class, except that an IfcGeographicElement became an IfcBuildingElementProxy. Lexocad wrote new type objects, with new GlobalIds.
- The export wrote the spatial structure that the Lexocad document held, and an empty site and building named Layer 2d.
- The export kept every property set of the elements and renamed it with the prefix lx_. Lexocad added its own sets: Pset_Stationing, Pset_WallCommon and the other common sets, Qto_ sets and Cadwork_Common.
- The values came through with three changes: the property Status became Status~1; Status~1 and some other properties became IfcPropertyEnumeratedValue, whose value is read from EnumerationValues, not NominalValue; and double quotes in values became spaces. Lexocad's own Pset_Stationing gives Station 0 for every referent, so read the stations from the renamed set, lx_Pset_Stationing.
- The elements with faceted geometry kept their place within 1 mm, and their shell-based surface models became IfcPolygonalFaceSet. The K-rail sections kept their place (skill k-rail). The other elements with extruded or mapped geometry were not compared.
- The export added an IfcMapConversion and an IfcProjectedCRS with no name (skill origin-point-ifc). The file before the round trip had none.
- The colours came through as the Lexocad document held them.
- The elements that the file before the round trip held and the Lexocad document did not were not in the export.

## Check before changing a file

Before changing an IFC 4.3 file so that a user can turn its elements off in the viewer, check that its elements sit in buildings and storeys and carry their IFC classes, and check that the change is not a rework of its layers or its schema. An answer on the IFC Layer lights says that the behaviour is the viewer's, not a fault in the file, and names the IFC Structure and IFC Type lights.
