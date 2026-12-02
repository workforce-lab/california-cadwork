---
name: wall-form-buildings
description: "How to arrange retaining-wall forms in the IFC spatial structure so that each form that goes up at its own time is its own IFC building, and how to put the kickers that stand within 12 ft of a traffic lane on their own storey. Use this skill whenever the user says inner form, outer form, back form, front form, form side, IFC building, IFC floor or storey for wall forms, or kickers near a lane; whenever wall forms of RW3 or another wall are imported, rebuilt or reorganised in Lexocad or in an IFC file; and whenever a schedule or a 4D model needs the two faces of a wall form apart."
---

# Wall-form buildings

v0.1, 1 December 2026

The inner and outer forms of a wall go up at different times, so the model keeps them apart: one IFC building for each form, both under the wall's IFC site, each with the same storeys. Kickers that stand within 12 ft of a traffic lane go on a storey of their own. The author asked for both on 1 December 2026: "those go up at different times and need to be on different IFC builings under the RW3 IFC site", and "the kickers that are within 12 feet of the lane, as we already designed". The design of the forms themselves is in skill caltrans-wall-spec.

Every result that uses this skill carries the status of skill caltrans-wall-spec: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction."

## The structure

Under the site that holds the wall's building (for RW3, Site (1), which holds "Retaining Wall 3 NB east"):

- Building "Wall forms RW3 NB east, inner form (back face, heel side)", with the storeys Sheathing, Studs and plates, Walers, Strongbacks, Form ties and hold-downs, and Kickers.
- Building "Wall forms RW3 NB east, outer form (front face, exposed)", with the same six storeys and a seventh, "Kickers within 12 ft of lane G38-01".

Inner and outer are the author's words; here inner is the back face, on the heel side, and outer is the front, exposed face. Say both terms in the building's name, so that a reader who reads them the other way sees the meaning.

## Which form an element belongs to

1. Take each element's world centre: its global placement applied to the centre of its local bounding box. In Lexocad `e.getBoundingBox()` is in the element's own coordinates, so a centre taken from it alone puts every element at the same place.
2. Take its offset y from the wall's front face line, y > 0 behind the face (rw3_full_builder/face.npy for RW3).
3. Take the stem mid-line as the mean offset of the form ties, in 2 m bins along the wall. For RW3 it is 0.19 to 0.24 m behind the front face.
4. An element behind the mid-line is in the inner form; in front of it, the outer form.
5. Form ties and top spreaders go with the outer form. This is the agent's choice, not yet confirmed by the author: the outer form is taken as the form set second, which closes the wall and takes the ties.

For RW3 on 1 December 2026 this gave 13,701 elements in the inner form and 21,113 in the outer form (Lexocad transaction 69). The corbel parts, the heel blocks and the K-rail thrust rails all fall in the inner form; the stakes all fall in the outer form.

## Kickers within 12 ft of a lane

Caltrans's Standard Specifications require K-rail wherever falsework stands within 12 ft of the edge of a traffic lane (skill k-rail, source 3). Take the kicker-storey parts whose box comes within 12 ft (3.658 m) of the lane's edge, or onto the lane, by the 8 world corners of each part's box, and move them to the storey "Kickers within 12 ft of lane NAME". Find the lane by the name the author gives it (skill haul-road, "Ask the author first").

For RW3 and lane G38-01 (#388978) this gave 142 of 3,832 kicker parts, all in the outer form, s 373.3 to 417.3 m, the nearest 1.33 m from the lane: 66 stakes, 32 kicker pads, 29 kickers 6x6 and 15 lacing pieces (Lexocad transaction 72). The selection is part by part, so a kicker's foot can be on the new storey while some of its lacing stays on "Kickers". No kicker reached the lane or the K-rail, and the haul road clears every kicker foot by 1.2 m.

## Scripts and Lexocad steps

The scripts are in `scripts/`. Both were checked on 1 December 2026: each gave exactly the sets that transactions 69 and 72 used.

1. Export the index of the form elements from Lexocad (one run, read only):

```python
import OpenLxApp as lx, json, os, tempfile
doc = lx.Application.getInstance().getActiveDocument()
nm = lambda o: o.getUserName().c_str()
out = []
for e in doc.getElements():
    st = e.getSpatialStructure()
    if st is None: continue
    b = st.getAggregatedObject()
    if b is None or not nm(b).startswith('Wall forms Retaining Wall 3'): continue
    bb = e.getBoundingBox(); a = e.getGlobalPlacement(); o = a.location(); X = a.xDirection(); Z = a.direction()
    Y = (Z.y()*X.z()-Z.z()*X.y(), Z.z()*X.x()-Z.x()*X.z(), Z.x()*X.y()-Z.y()*X.x())
    c = [(bb.GetXmin()+bb.GetXmax())/2, (bb.GetYmin()+bb.GetYmax())/2, (bb.GetZmin()+bb.GetZmax())/2]
    w = [o.x()+c[0]*X.x()+c[1]*Y[0]+c[2]*Z.x(), o.y()+c[0]*X.y()+c[1]*Y[1]+c[2]*Z.y(), o.z()+c[0]*X.z()+c[1]*Y[2]+c[2]*Z.z()]
    out.append([e.getGlobalId().toString().c_str(), nm(e), nm(st), nm(b.getAggregatedObject()), w, nm(b)])
json.dump(out, open(os.path.join(tempfile.gettempdir(), 'forms_index.json'), 'w'))
```

2. `python -I scripts/split_inner_outer.py forms_index.json face.npy "Site (5)" forms_split.json` writes each element's side and storey.
3. In one Lexocad run, create the two buildings under the wall's site, with `lx.Building.createIn(doc)`, `setUserName(Base.String(name))` and `site.addBuilding(b)`, give each the storeys with `lx.BuildingStorey.createIn(doc)` and `b.addBuildingStorey(st)`, and move the elements with `st.addElements(lx.vector_Element(els))`, looking each up by `e.getGlobalId().toString().c_str()`. Adding an element to a storey moves it out of its old one. Stop the run if a building of that name already exists.
4. For the kickers, export the 8 world corners of each kicker-storey part in the same way, save the lane's surface as an `.npz` of `verts` and `faces`, and run `python -I scripts/kickers_near_lane.py kickers_corners.json lane.npz 12 kickers_12ft.json`. Then, in one Lexocad run, create the storey in the outer-form building and add those parts to it.
5. Read back the element count of every storey of both buildings, and check that the old form building holds none.

Each Lexocad run is one transaction and can be undone in one step. The old, empty form buildings are left in place; deleting them is the author's decision. Save only when the author asks: while a design is still being fixed, overwrite its file, as skill haul-road says.

## Check before answering

Before reporting, check that both buildings sit under the wall's site, that the counts of the two buildings add up to the elements of the old building, that the old building is empty, that the kicker storey holds the parts the script selected, and that the answer names the choice on ties and top spreaders and the side each of inner and outer means.
