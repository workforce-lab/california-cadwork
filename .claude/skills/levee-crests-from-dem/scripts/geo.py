"""Model frame and USGS 3DEP ground sampling, shared by the scripts of this skill.

A frame JSON file says how lon/lat maps to the model's metres:
  {"type": "enu", "origin": [lon, lat]}                      local east/north metres about an origin (small sites)
  {"type": "web_mercator_scaled", "scale": S, "x0": X0, "y0": Y0}
      x = S * (Mercator_x - X0), y = S * (Mercator_y - Y0); the convention of a Cadwork Maps / Lexocad map base,
      where S = cos(latitude of the map) makes the frame ground metres.
"""
import json, math, time, urllib.parse, urllib.request

R = 6378137.0
URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"


class Frame:
    def __init__(self, path):
        f = json.load(open(path, encoding="utf-8"))
        self.f = f
        if f["type"] == "enu":
            self.lon0, self.lat0 = f["origin"]
            self.kx = R * math.cos(math.radians(self.lat0)) * math.pi / 180
            self.ky = R * math.pi / 180
        elif f["type"] != "web_mercator_scaled":
            raise ValueError("frame type must be 'enu' or 'web_mercator_scaled'")

    def to_xy(self, lon, lat):
        f = self.f
        if f["type"] == "enu":
            return (lon - self.lon0) * self.kx, (lat - self.lat0) * self.ky
        mx = R * math.radians(lon); my = R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
        return f["scale"] * (mx - f["x0"]), f["scale"] * (my - f["y0"])

    def to_lonlat(self, x, y):
        f = self.f
        if f["type"] == "enu":
            return self.lon0 + x / self.kx, self.lat0 + y / self.ky
        mx = x / f["scale"] + f["x0"]; my = y / f["scale"] + f["y0"]
        return math.degrees(mx / R), math.degrees(2 * math.atan(math.exp(my / R)) - math.pi / 2)


def usgs_sample(lonlat, agent="site-model/1.0"):
    """Ground heights (m, NAVD88) from USGS 3DEP for a list of (lon, lat); None where there is no data.
    The service covers the United States. Points go 900 to a request."""
    out = []
    for k in range(0, len(lonlat), 900):
        ll = [[round(a, 7), round(b, 7)] for a, b in lonlat[k:k + 900]]
        body = urllib.parse.urlencode({"geometry": json.dumps({"points": ll, "spatialReference": {"wkid": 4326}}),
                                       "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true",
                                       "f": "json"}).encode()
        for attempt in range(5):
            try:
                req = urllib.request.Request(URL, data=body, headers={"User-Agent": agent})
                d = json.load(urllib.request.urlopen(req, timeout=120)); break
            except Exception as ex:                     # the service drops requests now and then
                if attempt == 4: raise
                print("retry", attempt + 1, ex); time.sleep(5 * (attempt + 1))
        vals = {s["locationId"]: (float(s["value"]) if s.get("value") not in (None, "NoData") else None) for s in d["samples"]}
        out += [vals.get(i) for i in range(len(ll))]
        print("sampled", k + len(ll), "of", len(lonlat))
    return out
