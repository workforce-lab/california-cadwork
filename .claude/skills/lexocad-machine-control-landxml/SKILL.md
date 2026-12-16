---
name: lexocad-machine-control-landxml
description: Writes the four machine-control LandXML 1.2 files for a road modeled in Lexocad (centerline with profile and superelevation, top of finished grade, finished subgrade, existing ground) and checks them. Use when asked for machine-control, grade-control or AMG files, or for LandXML that a dozer, grader or paver can load, from a Lexocad road or corridor model.
---

# Machine-control LandXML from a Lexocad road (example)

This is an example skill. It shows what a skill for this task would hold. It has not been built or tested.

## Input
A Lexocad road model with an alignment, a vertical profile, superelevation and an existing ground surface.

## Steps
1. In the headless Lexocad, sample the alignment every 0.25 m (Topo.EdgeTool).
2. Fit the centerline with lines and circular arcs, within 5 mm.
3. Write the four LandXML 1.2 files: _ALG (centerline, profile, superelevation), _TFG (top of finished grade), _FSG (finished subgrade) and _ETM (existing ground).
4. Check the files against the LandXML 1.2 schema and the load rules a grading machine applies.
5. Compare the design elevation at random points on the road with the Lexocad model.

## Targets
- Schema: no errors against LandXML-1.2.xsd.
- Design elevation: within 3 mm on the pavement and 10 mm on the slopes.
- Station and offset: within 5 mm.

## Lexocad issues and workarounds
- Headless Lexocad can't export OBJ: export from the open Lexocad.
- OBJ_Exporter.setHeader breaks the first line of the OBJ: leave the header empty.
- PolygonMesh.getPoints() and getPolygons() return empty lists: use PolygonMesh.getMesh().
- closeDocument() leaves Lexocad without a document: create and close documents only in the headless Lexocad.
