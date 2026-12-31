---
name: lexocad-ifc43-export-fixup
description: Fix a Lexocad IFC 4.3 export by editing its text lines. It puts the elements back in the site, building and storeys they belong in (Lexocad writes them all into "Building 1" > "Storey 1"), writes the map rotation and CRS name that Lexocad 2025 leaves out, and sets the IFC 4.3 classes Lexocad cannot write, such as IfcEarthworksFill EMBANKMENT. GlobalIds and geometry are kept. Use it after every Lexocad IFC4.3 export of a model with storeys or special classes, whenever an exported file shows everything in "Storey 1", a wrong map rotation, or proxies where walls or earthworks should be.
---

# Lexocad IFC 4.3 export fix-up

Lexocad 2025's IFC4.3 export writes every element the model does not hold in a building of its own into "Site" > "Building 1" > "Storey 1", writes the IfcMapConversion with no rotation, and cannot write some IFC 4.3 classes. Both scripts here edit only the lines that need it, as text, so GlobalIds, geometry and property sets survive and a diff shows the change Both expect the file as Lexocad writes it: one entity per line, `#N= IFC...(...);`.

## Inputs

- The export, made in the Lexocad window: File > Export > IFC, option IFC4.3, with Export Layer 2D off. Turn on every IFC Structure light first, because hidden elements are left out.
- `storeys.json` (add_storeys.py docstring): the site and building names, the storeys in order (the first must receive at least one element), a map from element Name to storey, optional `default_storey`, `rotation_deg` (read the zero point's Rotation XY from the model) and `crs_rename`.
- `rules.json` (retype_ifc.py docstring): element Name to class and predefined type. Check each predefined type against the IFC4X3_ADD2 schema, as the docstring shows (that check needs `pip install ifcopenshell`; the scripts themselves need only Python 3).

## Run order

```
python -I scripts/add_storeys.py export.ifc storeys.json _tmp.ifc
python -I scripts/retype_ifc.py _tmp.ifc rules.json final.ifc
```

add_storeys stops and lists any element Name with no storey; add it to the map (or set `default_storey`) rather than guessing.

## Check the result

`python -I scripts/check_ifc.py final.ifc --names "Name1,Name2"` prints entities, duplicate `#` ids (want 0), references to ids that do not exist (want 0), sites and buildings by name (want no "Layer 2d"), elements per storey (compare with add_storeys' printed counts), the IfcMapConversion values, and the classes of each named element (compare with the rules). Open it in the cadwork BIM Viewer and turn a storey's light off.

## Worked example (Baylands, Palo Alto, California): an example only

Site "Palo Alto Municipal Golf Course, vacant 10 ac (assumed square)", building "Safe parking site, 86 spaces", seven storeys from "Parking rows" to "FEMA zone AE", rotation −0.991325°, CRS EPSG:26943 relabelled from 'UTM','10' to 'Lambert Conformal Conic (2SP)','CA zone 3 (FIPS 0403)'; rules: "Levee" to IFCEARTHWORKSFILL .EMBANKMENT. except IfcWall, "Flood wall" to IFCWALL .RETAININGWALL.. On the export of 18 December 2026 the output matched the delivered file line for line, apart from the new storeys' GlobalIds. Replace every one of these values for another model.
