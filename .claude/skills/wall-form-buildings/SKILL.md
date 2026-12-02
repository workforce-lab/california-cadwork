---
name: wall-form-buildings
description: "How to arrange retaining-wall forms in the IFC spatial structure so that each form that goes up at its own time is its own IFC building, and how to put the kickers that stand within 12 ft of a traffic lane on their own storey. Use this skill whenever the user says inner form, outer form, back form, front form, form side, IFC building, IFC floor or storey for wall forms, or kickers near a lane; whenever wall forms are imported, rebuilt or reorganised in an IFC model; and whenever a schedule or a 4D model needs the two faces of a wall form apart."
---

# Wall-form buildings

v0.2, 2 December 2026

The inner and outer forms of a wall go up at different times, so the model keeps them apart: one IFC building for each form, both under the wall's IFC site, each with the same storeys. Kickers that stand within 12 ft of a traffic lane go on a storey of their own. The author asked for both on 1 December 2026. The design of the forms themselves is in skill caltrans-wall-spec.

The skill holds the method. The root `README.md` records the buildings, storeys and counts of the walls of this repository's model.

Every result that uses this skill carries the status of skill caltrans-wall-spec: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction."

## The structure

Under the site that holds the wall's building:

- A building for the inner form, named for the wall and the form, such as "Wall forms, inner form (back face, heel side)", with the storeys Sheathing, Studs and plates, Walers, Strongbacks, Form ties and hold-downs, and Kickers.
- A building for the outer form, named the same way, "... outer form (front face, exposed)", with the same six storeys and a seventh, "Kickers within 12 ft of lane", followed by the lane's name.

Inner and outer are the author's words; here inner is the back face, on the heel side, and outer is the front, exposed face. Say both terms in the building's name, so that a reader who reads them the other way sees the meaning.

## Which form an element belongs to

1. Take each element's world centre: its global placement applied to the centre of its local bounding box. A centre taken from the local box alone puts every element at the same place.
2. Take its offset y from the wall's front face line, y > 0 behind the face.
3. Take the stem mid-line as the mean offset of the form ties, in 2 m bins along the wall.
4. An element behind the mid-line is in the inner form; in front of it, the outer form.
5. Form ties and top spreaders go with the outer form. This is the agent's choice, not yet confirmed by the author: the outer form is taken as the form set second, which closes the wall and takes the ties.

## Kickers within 12 ft of a lane

Caltrans's Standard Specifications require K-rail wherever falsework stands within 12 ft of the edge of a traffic lane (skill k-rail, source 3). Take the kicker-storey parts whose box comes within 12 ft (3.658 m) of the lane's edge, or onto the lane, by the 8 world corners of each part's box, and move them to the storey "Kickers within 12 ft of lane", with the lane's name. Find the lane by the name the author gives it (skill haul-road, "Ask the author first"). The selection is part by part, so a kicker's foot can be on the new storey while some of its lacing stays on "Kickers".

## Scripts and steps

The scripts are in `scripts/`. Run them from the root of the repository.

1. Export from the model, read only, an index of the form elements: for each element its GlobalId, name, storey, site, world centre and building.
2. `python -I .claude/skills/wall-form-buildings/scripts/split_inner_outer.py INDEX.json FACE.npy SITE OUT.json` writes each element's side and storey. FACE.npy is the wall's front face line, rows [x, y, z, top, s], and SITE is the name of the site whose form building is split.
3. In one change that one undo takes back, create the two buildings under the wall's site, give each its storeys, and move the elements to them, looking each up by its GlobalId. Adding an element to a storey moves it out of its old one. Stop if a building of that name already exists.
4. For the kickers, export the 8 world corners of each kicker-storey part in the same way, save the lane's surface as an `.npz` of `verts` and `faces`, and run `python -I .claude/skills/wall-form-buildings/scripts/kickers_near_lane.py CORNERS.json LANE.npz 12 OUT.json`. Then, in one change, create the storey in the outer-form building and add those parts to it.
5. Read back the element count of every storey of both buildings, and check that the old form building holds none.

The old, empty form buildings are left in place; deleting them is the author's decision. Save only when the author asks.

## Check before answering

Before reporting, check that both buildings sit under the wall's site, that the counts of the two buildings add up to the elements of the old building, that the old building is empty, that the kicker storey holds the parts the script selected, and that the answer names the choice on ties and top spreaders and the side each of inner and outer means.
