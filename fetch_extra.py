#!/usr/bin/env python3
"""Fetch the capital / firms / households / resources indicators.

Adds to the World Bank data already in data.json and writes extra_data.json
(only the new series, so the original dataset stays reproducible).

Usage: python3 fetch_extra.py
"""

import json
import urllib.request

API = "https://api.worldbank.org/v2"
YEARS = "1990:2024"

INDICATORS = {
    # capital flows
    "fdi_in": "BX.KLT.DINV.CD.WD",        # FDI net inflows, US$
    "fdi_out": "BM.KLT.DINV.CD.WD",       # FDI net outflows, US$
    "remit_in": "BX.TRF.PWKR.CD.DT",      # remittances received, US$
    "oda": "DT.ODA.ODAT.CD",              # net ODA received, US$
    # corporations
    "mktcap": "CM.MKT.LCAP.CD",           # listed domestic market cap, US$
    "mktcap_gdp": "CM.MKT.LCAP.GD.ZS",     # market cap, % of GDP
    "private_credit": "FS.AST.PRVT.GD.ZS", # credit to private sector, % GDP
    "manufacturing": "NV.IND.MANF.ZS",    # manufacturing, % GDP
    # households / individuals
    "gini": "SI.POV.GINI",                # Gini index
    "top10": "SI.DST.10TH.10",            # income share of the richest 10%
    "bottom10": "SI.DST.FRST.10",         # income share of the poorest 10%
    "poverty": "SI.POV.DDAY",             # poverty headcount, $2.15/day
    "gdp_pc_real": "NY.GDP.PCAP.KD",      # GDP per capita, constant 2015 US$
    # money creation (monetary survey identity: M2 = domestic credit + foreign assets)
    "broad_money": "FM.LBL.BMNY.GD.ZS",       # broad money, % of GDP
    "net_domestic_credit": "FS.AST.DOMS.GD.ZS", # net domestic credit, % of GDP
    "reserves": "FI.RES.TOTL.CD",             # total reserves, US$
    # resources
    "resource_rents": "NY.GDP.TOTL.RT.ZS", # natural resource rents, % GDP
    "fuel_exports": "TX.VAL.FUEL.ZS.UN",   # fuel exports, % merchandise
    "mineral_exports": "TX.VAL.MMTL.ZS.UN", # ores & metals exports, %
}


def get(url):
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    base = json.load(open("data.json"))
    countries = base["countries"]
    series = {}
    for key, code in INDICATORS.items():
        print(f"  fetching {key} ({code}) ...", flush=True)
        url = f"{API}/country/all/indicator/{code}?format=json&per_page=20000&date={YEARS}"
        payload = get(url)
        if not isinstance(payload, list) or len(payload) < 2:
            print(f"    no data for {code}, skipping")
            continue
        records = payload[1] or []
        by_country = {}
        for r in records:
            iso = r.get("countryiso3code")
            if iso not in countries or r["value"] is None:
                continue
            by_country.setdefault(iso, {})[r["date"]] = round(float(r["value"]), 4)
        series[key] = by_country
    json.dump({"series": series}, open("extra_data.json", "w"), separators=(",", ":"))
    print("wrote extra_data.json")


if __name__ == "__main__":
    main()
