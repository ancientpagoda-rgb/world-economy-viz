#!/usr/bin/env python3
"""Turn the raw Comtrade download into the compact trade.json used by the page.

Keeps the 30 largest partners of every reporting country and year, converts
values to millions of US$ and drops non-country partners. Taiwan is added to
the country metadata (the World Bank list does not include it).

Usage: python3 prepare_trade.py
"""

import json

from fetch_trade import REPORTERS


def main():
    raw = json.load(open("trade_raw.json"))
    reference = json.load(open("partnerAreas.json"))["results"]
    partner_iso = {e["PartnerCode"]: (e.get("PartnerCodeIsoAlpha3") or "").strip()
                   for e in reference}

    base = json.load(open("data.json"))
    taiwan = {"name": "Taiwan", "region": "East Asia & Pacific",
              "income": "High income", "lat": 23.7, "lon": 121.0}
    countries = dict(base["countries"])
    countries["TWN"] = taiwan

    by_year = {}
    reporters = set()
    for key, rows in raw.items():
        reporter, year = (int(x) for x in key.split(":"))
        if not rows:
            continue
        exporter = REPORTERS[reporter]
        reporters.add(exporter)
        per_partner = {}
        for partner, value in rows:
            iso = partner_iso.get(partner)
            if not iso or iso not in countries or iso == exporter:
                continue
            per_partner[iso] = per_partner.get(iso, 0) + value
        top = sorted(per_partner.items(), key=lambda kv: -kv[1])[:30]
        for importer, value in top:
            by_year.setdefault(year, []).append(
                [exporter, importer, round(value / 1e6, 1)])

    years = sorted(by_year)
    for year in years:
        by_year[year].sort(key=lambda f: -f[2])
    out = {
        "years": years,
        "byYear": {str(y): by_year[y] for y in years},
        "reporters": sorted(reporters),
        "extraCountries": {"TWN": taiwan},
        "unit": "million US$",
    }
    json.dump(out, open("trade.json", "w"), separators=(",", ":"))
    total = sum(len(v) for v in by_year.values())
    print(f"wrote trade.json: {len(reporters)} reporters, {len(years)} years, {total} flows")


if __name__ == "__main__":
    main()
