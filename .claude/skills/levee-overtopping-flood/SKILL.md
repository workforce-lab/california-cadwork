---
name: levee-overtopping-flood
description: Work out where flood water stands at a levee or dike for a given tide, storm surge or river stage, treating the levee line as a barrier, so no water is placed behind a levee that is not overtopped. Routes a tide over the low crest segments (weir flow both ways, level pool behind) to get the peak level behind the levee, finds the highest water that tops no segment, and maps the wet area on each side for each case. Use it whenever someone asks how deep a site floods behind a levee, whether a king tide, 100-year tide, sea-level rise or storm surge overtops a levee, what the highest safe water is, how long overtopping lasts, or wants flood-water surfaces for a model, even if they only say "would the water reach the site".
---

# Levee overtopping flood

A flat plane at the open-water level, drawn across a levee, puts water where none can go: behind a levee whose crest is higher than the water, or at the full open-water depth behind one that is overtopped for only an hour of the tide. This skill keeps the levee as a barrier and routes the water that actually gets over.

## Inputs

- **Levee segments** from the skill levee-crests-from-dem (`p0`, `p1`, `top` in the model frame). The first segments file is the levee that faces the open water; add more files (a river bank, a cross levee) as barriers only.
- **Ground grid**: `scripts/dem_grid.py FRAME.json XMIN YMIN XMAX YMAX STEP grid.txt` samples USGS 3DEP 1 m on a regular grid in the same frame (20–25 m steps for a few km²). Any regular "x y z" grid in the levee datum works.
- **A point in the open water** (Bay, river, lake), frame metres.
- **The water**: a design still level, or a time series of the open-water level, written as `{"series": [[hours, level_m], ...]}` in the levee's datum (NAVD88 m), at steps of an hour or less. `scripts/noaa_tide.py STATION BEGIN END tide.json` takes a NOAA CO-OPS record and moves it to NAVD88 with the station's datums. A design peak (for example a 100-year tide plus sea-level rise, from the agency study that governs the site) is applied with `--peak`, keeping the observed tide's shape. For a river, write the series by hand from a stage hydrograph (a USGS or state gauge, or the design hydrograph), converted to the levee datum; noaa_tide.py serves only NOAA tide stations with a NAVD88 datum.
- Optional **exclude polygons** (a river channel modelled on its own) and a **check polygon** (the site).

## Run order

1. `python -I scripts/dem_grid.py frame.json XMIN YMIN XMAX YMAX 20 grid.txt`
2. `python -I scripts/noaa_tide.py STATION YYYYMMDD YYYYMMDD tide.json`: the NOAA CO-OPS station nearest the levee (tidesandcurrents.noaa.gov), over a few days that hold a high tide of the kind studied (a king tide).
3. The highest water that overtops nothing is the lowest crest of the facing levee (printed by levee-crests-from-dem).
4. For each design tide, the peak level behind the levee, at both ends of the weir range:
   `python -I scripts/route_overtopping.py grid.txt levee.json [banks.json] --open-water X Y --tide tide.json --peak P --C 1.45 [--exclude ch.json]` and again with `--C 1.7`.
   `--still LEVEL --hours H` holds the water flat instead: an upper bound, since no tide stays at its peak.
5. Write `cases.json`, one entry per case: `{"name", "open_water_level", "behind_level"}` (behind_level from step 4, or null when nothing is overtopped). Then:
   `python -I scripts/flood_extent.py grid.txt levee.json [banks.json] --open-water X Y --cases cases.json extent.json [--exclude ch.json] [--check site.json]`
6. For a model, hand `extent.json` to the skill lexocad-levee-flood-elements.

## Outputs

- route_overtopping: open-water peak, segments overtopped, hours the water is above the lowest crest, **peak level behind the levee**, its volume (m³), hours from first overtopping to the peak.
- flood_extent: per case the wet cells on the open-water side and behind the levee (as `[x0, y0, x1, y1]`), acres, volume behind, and how many site cells are wet.

## Method and limits (say these with the numbers)

- Weir flow over each segment below the higher water, both ways: Q = C·L·H^1.5, H = higher level − crest; Villemonte submergence (1 − (Hd/H)^1.5)^0.385 when the lower side is above the crest. C = 1.45–1.7 for a broad crest in SI; give both.
- Level pool behind the levee: the basin is what the overtopped segments reach from their land side without crossing a levee line, running downhill to a pool. One-minute steps, V(h) in 2 cm steps.
- Not included: waves and runup, rain, pumps, culverts and tide gates, breaches, seepage. A breach is a different case, not a higher tide.
- Cells are one grid step wide, so the wet edge can show half a step past a levee line.
- Dwell (how long the water stays above a level) for a quick check without the series: for a tide of amplitude a above mean, the time above a level d below the peak is D = (12.42 h / π)·arccos(1 − d/a).

## Worked example (Baylands, Palo Alto, California): an example only

Bayfront levee of 82 segments (lowest crest 2.82 m NAVD88), San Francisquito Creek banks as barriers, the creek channel excluded, USGS grid at 19.8 m. NOAA Redwood City 9414523, king tide of 25 November 2026 (NAVD88 = MLLW + 1.18 ft there).
- No overtopping: Bay at 2.82 m (9.25 ft), 233 acres on the Bay side, nothing behind.
- 100-year tide 10.35 ft (3.155 m, GEI 2012): 26 segments overtopped about 3 h, peak behind 1.30 m (C = 1.45) to 1.36 m (C = 1.7); with 1.317 m behind, 179 acres and 158 acre-ft, site dry.
- 100-year plus 26 in of sea-level rise, 12.5 ft (3.81 m), held flat: the upper bound; the routed peak is lower.
Replace every one of these values for another site.
