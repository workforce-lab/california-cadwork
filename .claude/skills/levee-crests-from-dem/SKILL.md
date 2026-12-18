---
name: levee-crests-from-dem
description: Trace a levee, dike, berm or embankment alignment and read its crest elevation segment by segment from USGS 3DEP ground (1 m lidar where it exists), with the land-side and water-side ground beside each segment and a flag where higher ground (a landfill, a pad, a hill) would be mistaken for the crest. Use it whenever someone needs levee or dike crest heights, the lowest point of a levee, where a levee would overtop first, levee segments for a flood model, or levee walls in a site model, anywhere USGS 3DEP covers (the United States), even if they only say "how high is the levee" or "where does the water get over".
---

# Levee crests from a DEM

A levee overtops first at its lowest crest, so a flood study needs the crest along the whole line, not one spot height. This skill cuts a traced levee line into equal segments and reads, for each, the highest ground across the line from USGS 3DEP (NAVD88 metres; the service returns its best resolution at each point, 1 m where 1 m lidar exists, coarser elsewhere, so say which). Its output is the segments file that the skills levee-overtopping-flood and lexocad-levee-flood-elements read.

## Inputs

1. **The alignment**: a GeoJSON LineString in lon/lat, traced along the crest, in order. Either draw it (any GIS, or the user's traced points), or chain OpenStreetMap ways (levees are often tagged `man_made=dyke` or `embankment=yes`, or carry a levee-top trail) with `scripts/osm_alignment.py`; its docstring gives the Overpass query that lists the candidate ways in a box, and the one that fetches chosen ways by id, both with curl. Check on an aerial which ways run on the crest, and in what order and direction.
2. **The frame**: a JSON file saying how lon/lat maps to the model's metres (`scripts/geo.py`):
   - `{"type": "enu", "origin": [lon, lat]}`: local east/north metres about a point, good for a few km;
   - `{"type": "web_mercator_scaled", "scale": S, "x0": X0, "y0": Y0}`: x = S·(Mercator x − X0), y = S·(Mercator y − Y0), the convention of a Cadwork Maps / Lexocad map base, with S = cos(latitude).
   Use the frame of the model the results go into, so every later file shares it. In a Lexocad or Cadwork model on a Cadwork Maps base, X0 and Y0 are the Web Mercator coordinates of the model's zero point and S its scale: read them from the zero point / map settings of the model, or fit them from two points whose lon/lat and model x, y are known. With no model yet, use `enu` about a point at the site.
3. **Which side is land**: `--land right|left` of the direction of travel along the line.

## Run

```
python -I scripts/osm_alignment.py OVERPASS.json "WAY1,WAY2:r,WAY3" levee.geojson     # only if chaining OSM ways; ":r" reverses a way
python -I scripts/levee_crests.py levee.geojson frame.json levee_segments.json --land right
```

Options of levee_crests.py: `--segment` length (default 30.48 m, 100 ft), `--search` half-width across the line (60 m), `--guard` narrow half-width (15 m), `--guard-rise` (1.0 m), `--start-dist`. The script calls the public USGS getSamples service (coordinates only, 900 points per request, retries); a 3 km levee takes about a minute.

## Output

`levee_segments.json`: `line_length_m` and `segments`, each with `seg`, `dist0`, `dist1`, `p0`, `p1` (frame m), `top` (the crest, m NAVD88), `top_search`, `top_guard`, `high_ground_beyond_guard`, `crest_off` (m from the traced line, + toward land), `crest_width_m`, `land` and `water` (median ground 10–30 m beyond the crest on each side, null where the DEM has none), `mid_xy`, `mid_lonlat`. It prints the lowest crest and how many segments were flagged.

## Check before using the crests

- Look at the flagged segments (`high_ground_beyond_guard`): the wide search found ground more than `guard-rise` above the narrow one, so the crest given is the narrow one. Confirm on an aerial.
- `crest_off` larger than about 10 m means the traced line is off the crest; retrace there.
- `land` above `water` everywhere on a tidal levee is a sign the sides are swapped; rerun with the other `--land`.
- 3DEP 1 m is lidar of one date: a levee raised later is not in it, and water surfaces read as their level that day. Say the source and its limits when giving a crest.

## Worked example (Baylands, Palo Alto, California) — an example only

The Palo Alto Baylands Bayfront levee from the San Francisquito Creek mouth to Byxbee Park: OSM ways `23918053, 30514721:r, 1286297452:r, 70806434:r, 700348802:r, 1286297453, 8928827`, frame `{"type": "web_mercator_scaled", "scale": 0.7931150247645753, "x0": -13594497, "y0": 4502130}`, land on the right travelling NW to SE. The model's final line was then retraced by hand along the crest and cut into 82 segments of 100 ft; on that line the lowest crest 2.82 m NAVD88 (9.25 ft) at segment 46. Replace every one of these values for another levee.
