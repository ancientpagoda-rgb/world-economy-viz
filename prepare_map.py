#!/usr/bin/env python3
"""Download Natural Earth country boundaries and simplify them for the map.

Keeps only the ISO code, name, continent and polygon rings, rounds coordinates
to 2 decimals and drops Antarctica. Writes world.geo.json (~150 KB).

Usage: python3 prepare_map.py
"""

import json
import urllib.request

URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
       "master/geojson/ne_110m_admin_0_countries.geojson")


def main():
    with urllib.request.urlopen(URL, timeout=120) as response:
        geo = json.loads(response.read().decode("utf-8"))

    features = []
    for f in geo["features"]:
        props = f["properties"]
        iso = props.get("ISO_A3")
        if not iso or iso == "-99":
            iso = props.get("ADM0_A3")
        if iso == "ATA":  # Antarctica: no economy, no need
            continue
        geom = f["geometry"]
        polygons = (geom["coordinates"] if geom["type"] == "MultiPolygon"
                    else [geom["coordinates"]])
        rings = []
        for poly in polygons:
            for ring in poly:
                pts = [[round(x, 2), round(y, 2)] for x, y in ring]
                if len(pts) >= 4:
                    rings.append(pts)
        if rings:
            features.append({"iso": iso, "name": props["NAME"],
                             "region": props["CONTINENT"], "rings": rings})

    with open("world.geo.json", "w") as fh:
        json.dump({"features": features}, fh, separators=(",", ":"))
    print(f"wrote world.geo.json with {len(features)} shapes")


if __name__ == "__main__":
    main()
