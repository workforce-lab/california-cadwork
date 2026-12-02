---
name: origin-point-ifc
description: "How to read and report an IFC file's origin point and elevations: what the file's IfcMapConversion, IfcProjectedCRS, site placement and reference elevations say about where 0,0,0 is, how a file's z relates to sea level, and how to tie a set of plans' stations and offsets into a model's frame. Use this skill whenever an agent reads, reports, compares or edits z values, elevations, coordinates or georeferencing in an IFC file; whenever the user asks where a file's origin point or project base point is, whether the file is at sea level, how high a place is above sea level, or why a model's elevations differ from the plans or from a published elevation; whenever an agent places an element by a station and offset from contract plans or an alignment; and whenever a model comes from Civil 3D or another tool that may build at the origin. Use it even when the user does not say 'origin point', 'IfcMapConversion' or 'georeference'."
---

# Origin point of an IFC file

v1.0, 2 December 2026

An agent that mixes up a file's origin point with a site's elevation gives answers that sound exact and are wrong by tens of meters. This skill keeps the two apart: the file's coordinates, the map and height datum the file declares, and elevations published elsewhere.

The skill holds the method. A repository may state the origin points, elevations and station ties of its own files, for example in its root `README.md`; read that first and name it as the source when you use it.

## Definitions

- Sea level is elevation zero of a vertical datum, such as NAVD 88 in the United States.
- An IFC file stores x, y and z numbers for every point. These are the file's coordinates, measured from the file's origin point, 0,0,0, in the file's length unit.
- The origin point's place in the world is what the file's georeferencing says it is. A file with no georeferencing says nothing about where its origin is.

## Read the origin from the file

Answer a question about the file from the file. Read these in order and stop at the first that answers:

1. **Length unit.** Read the `IFCUNITASSIGNMENT` and its `LENGTHUNIT` (an `IFCSIUNIT`, or an `IFCCONVERSIONBASEDUNIT` such as feet or US survey inches). Every number below is in it unless the entity names another unit.
2. **IfcMapConversion** (IFC4 and later). Find `IFCMAPCONVERSION(SourceCRS, TargetCRS, Eastings, Northings, OrthogonalHeight, XAxisAbscissa, XAxisOrdinate, Scale)`. It maps the file's engineering frame (the source, the model's `IFCGEOMETRICREPRESENTATIONCONTEXT`) to a map frame (the target, an `IFCPROJECTEDCRS`).
   - OrthogonalHeight is the elevation of the file's origin above the target's vertical datum. Elevation of a point = its z × Scale + OrthogonalHeight. OrthogonalHeight 0 means the origin is at the datum, at sea level.
   - Eastings and Northings place the origin on the map; XAxisAbscissa and XAxisOrdinate give the rotation of the file's x axis against grid east.
   - Read the `IFCPROJECTEDCRS` for its Name (such as an EPSG code), its VerticalDatum and its MapUnit. Eastings, Northings and OrthogonalHeight are in the MapUnit; when it is blank, read them in the file's length unit, and if the named CRS uses another unit (EPSG:2227 is in US survey feet), say that the file leaves the unit open. A CRS with no name and no vertical datum leaves the datum unstated: report OrthogonalHeight with that caveat.
   - In IFC 4.3 an `IFCMAPCONVERSIONSCALED` adds scale factors for x, y and z; apply them the same way.
3. **Site and building.** With no map conversion, read the `IFCSITE`: its ObjectPlacement (the point many authoring tools call the project base point reaches the file as this placement, or as the WorldCoordinateSystem of the representation context), its RefElevation, and its RefLatitude and RefLongitude. Then the `IFCBUILDING`'s ElevationOfRefHeight and ElevationOfTerrain. A nonzero RefElevation or ElevationOfRefHeight gives the datum elevation of that level.
4. **Nothing.** If the file has none of these, or gives zero for all of them, the file does not say where its origin is. Say so. Do not fill the gap with a number from another document.

Then check the documentation that ships with the file, such as the repository's README, for a stated convention for its files, and name it as the source when it decides the answer.

## Keep the sources apart

- When the user asks where the file's origin point is, answer from the file, as above.
- Keep other documents out of an answer about the file. A number found by comparing the file with the contract plans, or with a published elevation, is a comparison and not a property of the file. Give it only when the user asks for the comparison, and name its source. Stating a comparison as the file's origin mixes two frames and turns a plain answer into a wrong one.
- When the user asks how high a place is above sea level, and the file's georeferencing does not give it, take the number from a published elevation, such as GeoNames or the USGS, and name the source. A model that sits on the origin point cannot give that number.

## Why a model can sit on the origin point

A modeler can build a model near the origin instead of at its true elevation, and the export then carries no reference elevation. The model's ground starts near z = 0 and does not reflect the site's actual elevation above sea level. This happens particularly with models from Civil 3D. Check for it by finding the file's lowest ground point: a lowest point at exactly z = 0, with no map conversion and zero reference elevations, means the model sits on the origin point.

## Tying the plans' stations into a file's frame

To place an element by a station and offset from the contract plans, tie the plans' stations into the file's frame:

- Take the rotation from a line that both the plans and the file hold, such as the midline of a row of piles, and the stations from a point that the plans give, such as the begin of a wall.
- If the file carries the alignment itself, as an `IFCALIGNMENT` with `IFCREFERENT` stations, read the stations from it, and check which property set holds them: an exporter's own set can give a placeholder such as station 0.
- Report the residual of the fit and the miss at a second point that the plans give, so that the reader knows how far a station can be trusted.
- Take z values from the model, not from the plans, unless the file's georeferencing ties the two.
- Derive the tie again when the file is rebuilt, because a rebuilt file can move.

## Examples

**Example 1:**
Input: Where is the file's origin in relation to sea level?
Output: Read from the file. With `IFCMAPCONVERSION(#14,#17,…,…,0.,1.,0.,1.)`: at sea level (OrthogonalHeight 0). With OrthogonalHeight 12.5 and a metre unit: 12.5 m above sea level, in the vertical datum the `IFCPROJECTEDCRS` names. With no map conversion and zero reference elevations: the file does not say.

**Example 2:**
Input: How many meters is the roadway above sea level? Not from the plans.
Output: The place's published elevation, with its unit and its source, such as GeoNames.

## Check before answering

Before answering a question about an IFC file's origin point or elevations, check that the answer comes from the source the question names, the file or a published elevation, that every number carries the file's unit, and that no comparison stands in the answer unless the user asked for one.
