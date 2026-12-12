#!/usr/bin/env python3
"""Fetch real-world economic data from the World Bank open API.

Downloads country metadata plus a set of indicators for every country and
writes a compact data.json used by the visualization.

Usage: python3 fetch_data.py
"""

import json
import urllib.request

API = "https://api.worldbank.org/v2"
YEARS = "1990:2024"

INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD",           # GDP, current US$
    "gdp_pc": "NY.GDP.PCAP.CD",        # GDP per capita, current US$
    "pop": "SP.POP.TOTL",              # population
    "inflation": "FP.CPI.TOTL.ZG",     # consumer price inflation, %
    "unemployment": "SL.UEM.TOTL.ZS",  # unemployment, % of labour force
    "trade": "NE.TRD.GNFS.ZS",         # trade (exports + imports), % GDP
    "life": "SP.DYN.LE00.IN",          # life expectancy at birth
    "growth": "NY.GDP.MKTP.KD.ZG",     # real GDP growth, %
}


def get(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    countries = {}
    raw = get(f"{API}/country?format=json&per_page=400")
    for c in raw[1]:
        if c["region"]["value"] == "Aggregates":
            continue
        countries[c["id"]] = {
            "name": c["name"],
            "region": c["region"]["value"],
            "income": c["incomeLevel"]["value"],
            "lat": float(c["latitude"]) if c["latitude"] else None,
            "lon": float(c["longitude"]) if c["longitude"] else None,
        }
    print(f"{len(countries)} countries")

    series = {}
    for key, code in INDICATORS.items():
        print(f"  fetching {key} ({code}) ...", flush=True)
        url = f"{API}/country/all/indicator/{code}?format=json&per_page=20000&date={YEARS}"
        payload = get(url)
        records = payload[1] or []
        by_country = {}
        for r in records:
            iso = r.get("countryiso3code")
            if iso not in countries or r["value"] is None:
                continue
            by_country.setdefault(iso, {})[r["date"]] = round(float(r["value"]), 4)
        series[key] = by_country

    years = list(range(1990, 2025))
    data = {"years": years, "countries": countries, "series": series,
            "source": "World Bank open data (2025), https://data.worldbank.org"}
    with open("data.json", "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("wrote data.json")


if __name__ == "__main__":
    main()
