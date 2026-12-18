"""Fetch a NOAA CO-OPS water-level record and write it as a tide series in NAVD88 metres.

Usage:
  python -I noaa_tide.py STATION BEGIN END OUT.json [--product water_level|predictions]
  BEGIN, END as yyyymmdd. Levels come in metres above MLLW and are moved to NAVD88 with the station's own datums
  (CO-OPS metadata API); a station with no NAVD88 datum stops the script.
Output: {"station", "navd88_above_mllw_m", "start", "series": [[hours from start, level m NAVD88], ...]}
"""
import json, sys, urllib.request

def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "site-model/1.0"}), timeout=60))

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 4: sys.exit(__doc__)
    st, b, e, out = a[:4]; prod = a[a.index("--product") + 1] if "--product" in a else "water_level"
    d = get("https://api.tidesandcurrents.noaa.gov/mdapi/prod/webapi/stations/%s/datums.json?units=metric" % st)
    dat = {x["name"]: x["value"] for x in d["datums"]}
    if "NAVD88" not in dat or "MLLW" not in dat: sys.exit("station %s has no NAVD88 datum" % st)
    off = dat["NAVD88"] - dat["MLLW"]                 # NAVD88 above MLLW, m
    w = get("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=%s&station=%s&begin_date=%s&end_date=%s"
            "&datum=MLLW&units=metric&time_zone=lst_ldt&format=json&interval=6" % (prod, st, b, e))
    rows = w.get("data") or w.get("predictions") or []
    if not rows: sys.exit("NOAA returned no %s for %s %s-%s: %s" % (prod, st, b, e, w.get("error", "")))
    from datetime import datetime
    t0 = datetime.strptime(rows[0]["t"], "%Y-%m-%d %H:%M")
    ser = [[round((datetime.strptime(r["t"], "%Y-%m-%d %H:%M") - t0).total_seconds() / 3600, 3), round(float(r["v"]) - off, 3)]
           for r in rows if r.get("v") not in (None, "")]
    json.dump(dict(station=st, navd88_above_mllw_m=round(off, 3), start=rows[0]["t"], product=prod, series=ser), open(out, "w"))
    pk = max(ser, key=lambda r: r[1]); print(len(ser), "values; peak %.3f m NAVD88 at hour %.1f" % (pk[1], pk[0]))
