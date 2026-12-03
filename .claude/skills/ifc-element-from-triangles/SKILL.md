---
name: ifc-element-from-triangles
description: "Infer what a coded or unnamed element of an IFC or Lexocad model is from its triangulated geometry, and say when to clean it out: measure its triangles (area, plan area, vertical share, slope, z range, distance to a reference line), find the named elements directly above and below it, match it to an Object already in the model, and recommend deleting an element with no area. Use it whenever an element carries only a code (G04-02, C12-04), a proxy class or no name, before proposing its Name and IFC class, and whenever an agent is tempted to report an open surface's volume or thickness."
---

# IFC element from triangles

v0.2, 2 December 2026

An element imported from a civil model, such as a Civil 3D corridor, often arrives as a triangulated surface with a code for a name and IfcBuildingElementProxy for a class. Its triangles are the only record of what it is. This skill reads them: it measures the element, compares it with the elements around it that already carry a name, and proposes the Name and class of the matching Object, which the person who knows the model then decides.

Name the element by the AROW schema of skill ifc-element-naming, and show it to the person as a figure post of skill working-with-a-bimster. This skill gives only the evidence for the proposal.

The rules were learned on one model, the MER99 corridor model, while its coded elements were named on 2 December 2026. The numbers in them, such as heights and widths, are the values of that model. Take them as the values that worked there, and check them against the model in hand.

## Measure before naming

Run `scripts/measure_triangles.py` on the element. It reads a pickle of `{id: {"name", "cls", "v", "f"}}` in world coordinates, such as the `--cache` file of `working-with-a-bimster/scripts/element_figures.py`.

```
python -I scripts/measure_triangles.py GEOM.pkl 383903 381147 --ref wall_face.npy --json out.json
```

For each element it gives:

- the triangle count, and the count of triangles with zero area;
- the total area, and the plan area, which is each triangle's area times |n_z|, the vertical part of its unit normal;
- the share of the area in vertical faces, |n_z| < 0.2;
- the mean slope in degrees, weighted by area;
- the z range and the plan center;
- the distance to a reference line the person knows, such as a wall face (`--ref`);
- the named elements directly above and below it (next section).

Report no volume and no thickness. A triangulated open surface encloses nothing, so a volume computed from it, or a thickness from its bounding box, is a number with no meaning. A bounding box's height is the z range of a sloping surface, not a thickness.

## Above and below

For each triangle centroid of the element, the script finds the triangles of every other named element that contain the centroid in plan (a point-in-triangle test) and the z of that triangle at the point. It reports, for each such element, the share of the centroids it covers and the median gap in z, above and below. A closed solid counts once per centroid: the nearest face above and the nearest face below.

This gives where the element sits in the stack of the model: on top of a wall, at deck level over a slab, or high above the roadway with nothing over it. Most of the rules below read it.

## The rules

1. **A line is not an element.** A triangle with two coincident corners has no area. An element whose total area is zero is a line, with no area and no volume, so no IFC class fits it. Recommend deleting it. Delete it only on the person's yes.
2. **Vertical faces across a bridge end are abutment wall faces.** An element whose faces are all vertical (|n_z| near 0), running across the end of a bridge at the height of its substructure, is the face of an abutment wall: "Abutment wall", IfcWall STANDARD. On the MER99 model this held for L-shaped faces at the two ends of a deck and for faces at the ends of an older bridge.
3. **A flat face on top of a named element is that element.** A flat face whose plan center is within about 1 m of a named element's and whose z is at that element's top takes that element's Name and class. On the MER99 model, flat faces on top of abutment walls took "Abutment wall".
4. **A flat face at deck level over an approach slab is the slab.** A flat face 0.2 to 0.9 m above the top of an approach slab, at deck level, takes "Approach slab", IfcSlab APPROACH_SLAB. Say that it may duplicate the slab, so that the person can decide whether to keep both.
5. **A wide, near-flat surface high above the roadway, with nothing above it, is the top of fill.** On the MER99 model, a surface of about 8,400 m², 5 to 7 m above the roadway, the ground and the lanes beneath it, with no named element above it, was "Embankment", IfcEarthworksFill EMBANKMENT.
6. **A slope that closes the gap between an abutment fill and a side slope is the abutment slope.** A sloping face of about 20 to 25 degrees at a bridge end, between "Embankment, abutment" and "Side slope", is "Abutment slope", IfcEarthworksFill SLOPEFILL.
7. **A flat strip whose z follows a ramp's profile is a pavement.** A flat strip 2 to 5 m wide whose z rises and falls with a ramp along its length is a pavement of that ramp. On the MER99 model the person named such a strip "Roadway pavement", IfcPavement NOTDEFINED. A flat pad under K-rail beside a roadway was "Shoulder".
8. **Propose what the model already has.** Rules 2 to 7 say what the Object is; the Names in them are the Names the MER99 model used for it. Propose the Name and class that the model in hand already gives the same Object, so that one word stays one thing (skill ifc-element-naming, rule 8). When the model has no Name for that Object, propose the rule's Name and say that it is new to the model. State in the proposal the rule and the measurements it rests on. The person decides; a rule is the reason for the proposal, not the decision.

## Reading coordinates in Lexocad

In Lexocad, `e.getBoundingBox()` is in the element's own coordinates. To place an element in the world, apply `e.getGlobalPlacement()` to the center of the box: the root `README.md` of this repository, section "Names in Lexocad", gives the calls. A box read without the placement puts every element near the origin, and the above-and-below test then compares elements that are not near each other.

## Check before proposing

- Each measurement came from the triangles, and no volume or thickness is reported.
- An element with zero area is proposed for deletion, and nothing is deleted without the person's yes.
- The above-and-below test ran in world coordinates.
- The proposed Name and class are the model's own for the same Object, or the proposal says the Name is new, and it names the rule and the measurements behind it.
