"""Chain OpenStreetMap ways into one levee alignment (GeoJSON LineString, lon/lat).

Usage:
  python -I osm_alignment.py OVERPASS.json "WAY[,WAY...]" OUT.geojson [--max-gap 10]
  WAY is an OSM way id; add ":r" to reverse it (e.g. 123456:r). Ways are joined in the order given; each must
  start within --max-gap metres of where the last one ended, or the script stops and names it.
OVERPASS.json is an Overpass API answer with "out geom", e.g. made with:
  curl -A "site-model/1.0" --data-urlencode data@query.txt https://overpass-api.de/api/interpreter -o OVERPASS.json
  where query.txt holds, to see the candidate ways in a box (south,west,north,east) and pick their ids:
    [out:json];(way["man_made"="dyke"](S,W,N,E);way["embankment"="yes"](S,W,N,E);way["levee"](S,W,N,E););out geom;
  or, once the ids are known:  [out:json];way(id:ID1,ID2,ID3);out geom;
  Many levee tops are mapped only as a path or track; add way["highway"~"path|track|cycleway"](S,W,N,E) and
  check on an aerial which ways run on the crest.
"""
import json, math, sys

def main(a):
    src, ways, dst = a[0], a[1], a[2]
    gap_max = float(a[a.index("--max-gap") + 1]) if "--max-gap" in a else 10.0
    W = {e["id"]: e for e in json.load(open(src, encoding="utf-8"))["elements"] if e.get("type") == "way"}
    def dist(p, q):                                   # metres, small distances
        k = math.cos(math.radians((p[1] + q[1]) / 2))
        return math.hypot((p[0] - q[0]) * k, p[1] - q[1]) * 111320.0
    line = []
    for tok in ways.split(","):
        wid, rev = (tok[:-2], True) if tok.endswith(":r") else (tok, False)
        if int(wid) not in W: sys.exit("way %s is not in %s" % (wid, src))
        pts = [(p["lon"], p["lat"]) for p in W[int(wid)]["geometry"]]
        if rev: pts = pts[::-1]
        if line:
            g = dist(line[-1], pts[0])
            if g > gap_max:
                sys.exit("way %s starts %.1f m from the end of the line; reverse it (:r) or check the order" % (tok, g))
            pts = pts[1:] if g < 0.5 else pts
        line += pts
    json.dump({"type": "Feature", "properties": {"ways": ways},
               "geometry": {"type": "LineString", "coordinates": line}}, open(dst, "w"), indent=0)
    print(len(line), "points", "->", dst)

if __name__ == "__main__":
    if len(sys.argv) < 4: sys.exit(__doc__)
    main(sys.argv[1:])
