---
name: k-rail-lane-width
description: "How to check the lane width that traffic has between two lines of K-rail during stage construction, and colour each K-rail section by its tier: green for 12 ft lanes, orange for 11 ft lanes, yellow for 10 to 11 ft lanes that need committee concurrence, and red for under 10 ft, a no go. Use this skill whenever the user asks whether there is room for one, two or more lanes between K-rail, between a K-rail and a wall, or past a work zone; whenever traffic is shifted or narrowed for stage construction; and whenever an agent highlights or colours K-rail by lane width in Lexocad or in an IFC file. Use it even when the user says only clearance, lane width or traffic room."
---

# K-rail lane width

v0.3, 1 December 2026

This skill measures the clear width between two lines of K-rail, divides it by the number of lanes, and colours each K-rail section by the tier its lane width falls in. It was worked out with the author on 1 December 2026 for northbound SR 99 between the RW3 northbound shoulder K-rail and the RW6/7 K-rail. For K-rail itself, its dimensions and how it is modelled, see skill k-rail.

Every result that uses this skill carries the status of skill caltrans-wall-spec: "This is a preliminary design for teaching. No registered engineer has checked or sealed it, and it is not for construction."

## The tiers

Four tiers, in the usual awareness colours: green, orange, yellow and red. The author said: "four tier: green orange, yellow, red", and "red is no go".

Lane width = clear width between the two K-rail lines ÷ number of lanes. Each section of the K-rail line takes the tier of the lane width at that section.

| Tier | Lane width | What it means | Colour (RGB) | Source |
|---|---|---|---|---|
| 1 | 12 ft or more | the standard minimum lane width on multilane highways | green (0, 170, 0) | source 1 |
| 2 | 11 to 12 ft | temporary reduction to 11 ft, standard practice in staged construction | orange (255, 140, 0) | the author; source 3 |
| 3 | 10 to 11 ft | "Standard Minimums & Committee Concurrence": under 11 ft, down to the 10 ft minimum | yellow (255, 220, 0) | source 2; the author |
| 4 | under 10 ft | below the 10 ft minimum: no go | red (220, 0, 0) | the author |

- Source 1, Index 301.1, says the minimum lane width on two-lane and multilane highways "shall be 12 feet", with 11 ft allowed only in urban areas and rural main streets.
- The author said: "temporary lane width reductions to 11 feet are standard practice during staged bridge construction and do not trigger the formal committee concurrence required for widths under 11 feet." Source 3 is an example of an SR 99 job that narrowed lanes from 12 to 11 ft during staged construction.
- Source 2 says that lane width reductions during construction to less than 11 ft require concurrence from the District Safety Review Committee and the District Constructability Review Committee. The author said a waiver can be had for under 11 ft; the route in source 2 is that concurrence.
- The 10 ft minimum is the author's ("down to the 10-foot minimum"). No source read for this skill states it.
- So a section in tier 1 or 2 needs nothing more; a section in tier 3 needs the two committees to concur; a section in tier 4 is a no go: it cannot carry that number of lanes, so a K-rail line moves or a lane is dropped there.

## Measuring the clear width

1. Take the two K-rail lines that bound the lanes, from the model, not the plans. A line laid as one element per section (Lexocad, skill k-rail) is coloured section by section. A line held as one element with many mapped sections, such as "barrier type K" in `merced_sr99_lexo_ifc43_preliminary_r2.ifc`, cannot be coloured by section; use it as the other side.
2. For each section of the line to colour, take points along its centre line, from its placement and its 6.045 m length along local z.
3. The clear width is the least plan distance from those points to the other line's vertices, less half the base, 0.305 m. That is the distance from this section's traffic-side base edge to the other K-rail's facing base. It leaves no shy distance and no shoulder.
4. Divide by the number of lanes and take the tier.

The script `scripts/lane_width_tiers.py` does steps 2 to 4: `python -I scripts/lane_width_tiers.py SECTIONS.json BARRIER.npy LANES OUT.json`. SECTIONS.json is a list of `[name, start, end]` per section; BARRIER.npy is the other line's world vertices (ifcopenshell.geom with `use-world-coords`). It prints the count in each tier and the narrowest clear width, and writes each section's clear width, lane width, tier and colour.

## In Lexocad

Export the sections, then colour them from OUT.json in one run, so that one undo removes the colours:

```python
import OpenLxApp as lx, Base, json, os, tempfile
doc = lx.Application.getInstance().getActiveDocument()
# export: name, start, end of each section whose name starts with PREFIX
PREFIX = 'K-rail NB shoulder RW3'
out = []
for e in doc.getElements():
    n = e.getUserName().c_str()
    if n.startswith(PREFIX):
        a = e.getGlobalPlacement(); o = a.location(); z = a.direction()
        out.append([n, [o.x(), o.y(), o.z()], [o.x() + 6.045 * z.x(), o.y() + 6.045 * z.y(), o.z() + 6.045 * z.z()]])
json.dump(out, open(os.path.join(tempfile.gettempdir(), 'krail_sections.json'), 'w'))
```

```python
import OpenLxApp as lx, Base, json, os, tempfile
doc = lx.Application.getInstance().getActiveDocument()
T = {o['name']: o['rgb'] for o in json.load(open(os.path.join(tempfile.gettempdir(), 'krail_tiers.json')))}
for e in doc.getElements():
    rgb = T.get(e.getUserName().c_str())
    if rgb: e.setDiffuseColor(Base.Color(*rgb))
doc.recompute()
```

Read one coloured section back with `e.getDiffuseColor()` before reporting. Colouring does not save the model; save only when the author asks.

## Example: northbound SR 99 at RW3, 1 December 2026

Two lanes between the 67 sections "K-rail NB shoulder RW3, Temporary Railing (Type K)" and the RW6/7 K-rail "barrier type K" #300068, with s the station along the RW3 face from its south-east end:

| Sections | s (m) | Clear width | Lane width | Tier |
|---|---|---|---|---|
| 1 to 41 | 5 to 253 | 24.6 ft or more | 12.3 ft or more | 1, green |
| 42 to 58 | 259 to 357 | 22.0 to 23.6 ft | 11.0 to 11.8 ft | 2, orange |
| 59 to 67 | 363 to 412 | 21.0 to 21.7 ft | 10.5 to 10.85 ft | 3, yellow |

No section is in tier 4, red. The author's conclusion: "i see we never are in the red: then we are fine". Sections 59 to 67 still need the committee concurrence of tier 3. Lexocad transactions 77 to 80 coloured them; the model was not saved.

## Check before answering

Before reporting, check that the clear width is measured base edge to base edge from the model, that the lane count is the one the author gave, that each tier's number names its source or the author, and that the coloured sections read back with their colour. Say which tier needs what: nothing, committee concurrence, or a change to the K-rail or the lanes.

## Sources

1. Caltrans. Highway Design Manual, Chapter 300, Geometric Cross Section, 29 September 2023, Index 301.1, Lane Width. Read on 1 December 2026. https://dot.ca.gov/-/media/dot-media/programs/design/documents/chp0300-092923-a11y.pdf
2. Caltrans. Transportation Management Plan Guidelines. Read through the passage a web search returned on 1 December 2026, not in full. https://dot.ca.gov/-/media/dot-media/programs/traffic-operations/documents/tmp/tmp-guidelines-a11y-v2.pdf
3. Caltrans District 3. News release 21-112, Restrictions Continue on Oversize Loads on Highway 99 in Live Oak. Read through the passage a web search returned on 1 December 2026, not in full. https://dot.ca.gov/caltrans-near-me/district-3/d3-news/d3-news-release-21-112
