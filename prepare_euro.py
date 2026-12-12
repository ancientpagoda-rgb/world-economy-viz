#!/usr/bin/env python3
"""Add the euro area as one monetary entity.

The World Bank has no broad-money series for Germany, France, Italy, Spain or
the Netherlands (the euro is a single currency), so we take euro-area M2 from
the ECB via DBnomics, convert it to US$ with the EUR/USD rate and express it as
a share of euro-area GDP. Writes euro_data.json.

Usage: python3 prepare_euro.py
"""

import json
import urllib.request

M2_SERIES = ("https://api.db.nomics.world/v22/series/ECB/BSI/"
             "M.U2.N.V.M20.X.1.U2.2300.Z01.E?observations=1&limit=1")
WB = "https://api.worldbank.org/v2"


def get(url):
    with urllib.request.urlopen(url, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    # euro-area M2, monthly, millions of EUR (ECB/BSI)
    doc = get(M2_SERIES)["series"]["docs"][0]
    periods, values = doc["period"], doc["value"]
    year_end = {}
    for p, v in zip(periods, values):
        if v is None:
            continue
        year_end[p[:4]] = v  # later months overwrite earlier ones

    # EUR per US$ (the euro area's exchange rate, proxied by Germany's)
    fx = get(f"{WB}/country/DEU/indicator/PA.NUS.FCRF?format=json&per_page=100&date=1990:2024")[1]
    eur_per_usd = {r["date"]: r["value"] for r in fx if r["value"]}

    gdp = get(f"{WB}/country/EMU/indicator/NY.GDP.MKTP.CD?format=json&per_page=100&date=1990:2024")[1]
    gdp_usd = {r["date"]: r["value"] for r in gdp if r["value"]}

    broad = {}
    for year, m2_meur in sorted(year_end.items()):
        if year not in eur_per_usd or year not in gdp_usd:
            continue
        m2_usd = (m2_meur * 1e6) / eur_per_usd[year]
        broad[year] = round(100 * m2_usd / gdp_usd[year], 4)

    out = {
        "country": {"name": "Euro area", "region": "Europe & Central Asia",
                    "income": "High income", "lat": 50.11, "lon": 8.68},
        "broad_money": broad,
        "gdp": {y: gdp_usd[y] for y in broad},
    }
    json.dump(out, open("euro_data.json", "w"), separators=(",", ":"))
    print(f"wrote euro_data.json: {len(broad)} years, "
          f"2024 broad money = {broad.get('2024')}% of GDP")


if __name__ == "__main__":
    main()
