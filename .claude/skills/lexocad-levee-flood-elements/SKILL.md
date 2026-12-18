---
name: lexocad-levee-flood-elements
description: Put levee segments and flood-water surfaces into a Lexocad model as IFC elements, levees as IfcWall panels at their measured crest and water as flat IfcGeographicElement meshes at each case's level, each case in its own building and storey so it can be switched on and off in the cadwork BIM Viewer. Use it whenever someone wants levees, dikes or flood water shown in a Lexocad or cadwork model, wants a flood case as a building, or has levee segments or a flood extent to model, even if they only say "show the water" or "add the levee".
---

# Levee and flood elements in Lexocad

The levee and flood skills give numbers and cells; a model needs elements a person can see and turn off. This skill turns a levee segments file (skill levee-crests-from-dem) and a flood extent file (skill levee-overtopping-flood) into Lexocad elements, named so a person can find them: the element's Name says what it is ("Levee", "Flood water, ..."), and the building and storey say where; for a flood case, the building is the case, so one light turns the whole case off.

## Inputs

- The segments and extent files, in the plan frame of the Lexocad model (the same frame used to make them). Elevations are in the levee datum (NAVD88 m); if the model's zero is not datum 0, set `z_offset` in the config. The model must be in metres.
- A config JSON naming, for each levee line, its building, storey and element Name, and, for each flood case in the extent file, its building, storey and the Names of the open-side and behind-levee water. The format is in the docstring of `scripts/levee_flood_elements.py`. Relative paths are read from the config's folder.

## Run

In the open model (Lexocad MCP tool `run_cad_script`, one undoable transaction), or in a hidden Lexocad (`run_cad_script_headless`, after `newDocument()`, then save):

```python
CONFIG = r"C:\path\to\flood_elements.json"
exec(open(r"C:\path\to\.claude\skills\lexocad-levee-flood-elements\scripts\levee_flood_elements.py", encoding="utf-8").read())
```

It prints the count added per storey and per water element. Set `"replace": true` to rebuild: it first removes elements of the same Names in the same storeys, in the same building and storey, so a rerun does not double them and other cases are untouched.

## What it makes

- One IfcWall per segment, 0.3 m thick (config), from the land ground less 0.3 m (and at least 0.5 m under the crest) up to the crest. A wall, not an embankment solid, because Lexocad 2025 writes no IfcEarthworksFill; the skill lexocad-ifc43-export-fixup can retype named elements after export.
- One IfcGeographicElement per case and side, flat at the level, one quad per wet cell, blue, 30 % transparent. Lexocad's IFC4.3 export writes it as IfcBuildingElementProxy.

## Check before saying it is done

- Read back the counts against the segments and the extent files.
- Look at a view: water stops at the levee lines, and no water stands behind a levee that the case does not overtop.
- If the levee file has `land` null for a segment, its wall starts 0.5 m under the crest.
- Lexocad's export leaves out hidden elements: before an IFC export, turn every light on in the IFC Structure panel ("All"), then count the water elements in the exported file.
- Name the file, the transaction and whether it is saved.

## Worked example (Baylands, Palo Alto, California): an example only

Buildings "No overtopping, Bay 9.25 ft NAVD88" and "100-year tide, Bay 10.35 ft NAVD88", each with storey "Bay and land behind the levees"; Bayfront walls in storey "Creek mouth to Byxbee Park". Replace every one of these names for another site.
