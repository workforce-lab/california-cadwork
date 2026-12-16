---
name: ifc-entry-point
description: "The entry point for any work whose files include an IFC file (.ifc, IFC 2x3, IFC4 or IFC 4.3, from any authoring tool): reading, naming, classing, placing, checking, viewing, lightening or editing the file or its elements. Load it first whenever a task hands over, names or produces an IFC file, even when the user names only the file or only one IFC skill; it says which IFC skill fits the work and how an IFC file of this repository is edited."
---

# IFC entry point

v0.2, 16 December 2026

Load this skill when the work's files include an IFC file. It holds no method of its own. It says which skill fits the work, so that an agent loads the IFC skills the work needs and no others.

## Skills for an IFC file

- **ifc-element-naming.** To name, class or place an element, a site, a building or a storey, by the AROW schema (Action, Resource, Object, Work area).
- **ifc-element-from-triangles.** To infer what a coded or unnamed element is from its triangles, before naming it, and to say when an element with no area should be deleted.
- **origin-point-ifc.** To read or report a file's origin point, elevations or coordinates, or to place an element by a station and offset.
- **ifc-layer-structure-type.** To make a file show and hide as wanted in the cadwork BIM Viewer, or to take a file through Lexocad and back out.
- **ifc-lighter.** To make a light copy of a file that is too heavy to open or view.
- **working-with-a-bimster.** To work with the person who builds and reviews the model: finding an element, an inventory, a change list or a figure post.

## Editing an IFC file

Edit and push an IFC file of this repository as AGENTS.md says: as text, line by line. A save through an IFC library rewrites every line, and git can then no longer show or merge the change.

## Optional dependency

- The ifc skill in the public repository nbharathik/ifc-skills (https://github.com/nbharathik/ifc-skills, skills/ifc, MIT license) queries, checks and edits IFC building models. It is optional: load it only when the task is to query or edit an IFC model directly.

## Check before acting

Before work on an IFC file, check that each skill the work needs, from the list above, is loaded.
