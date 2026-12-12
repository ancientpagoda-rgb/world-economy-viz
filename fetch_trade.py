#!/usr/bin/env python3
"""Fetch bilateral goods trade (exports) from the UN Comtrade public API.

The public preview endpoint is rate limited, so requests are spaced out and
retried on HTTP 429. Results are saved incrementally to trade_raw.json so the
download can be resumed.

Usage: python3 fetch_trade.py
"""

import json
import os
import time
import urllib.error
import urllib.request

URL = ("https://comtradeapi.un.org/public/v1/preview/C/A/HS"
       "?reporterCode={reporter}&period={year}&cmdCode=TOTAL&flowCode=X")

YEARS = [2000, 2005, 2010, 2015, 2020, 2022]

# UN M49 numeric codes -> ISO3
REPORTERS = {
    842: "USA", 156: "CHN", 276: "DEU", 392: "JPN", 699: "IND", 826: "GBR",
    250: "FRA", 380: "ITA", 76: "BRA", 124: "CAN", 484: "MEX", 643: "RUS",
    410: "KOR", 36: "AUS", 724: "ESP", 528: "NLD", 757: "CHE", 360: "IDN",
    792: "TUR", 682: "SAU", 784: "ARE", 702: "SGP", 710: "ZAF", 566: "NGA",
    32: "ARG", 616: "POL", 752: "SWE", 578: "NOR", 152: "CHL", 818: "EGY",
    704: "VNM", 764: "THA", 458: "MYS", 608: "PHL", 586: "PAK", 50: "BGD",
    170: "COL", 208: "DNK", 40: "AUT", 56: "BEL",
}

OUT = "trade_raw.json"


def fetch(url, tries=6):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "world-economy-viz/1.0"})
            with urllib.request.urlopen(req, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429:
                wait = 3 + 3 * attempt
                print(f"    429, waiting {wait}s", flush=True)
                time.sleep(wait)
                continue
            print(f"    HTTP {exc.code}", flush=True)
            return None
        except Exception as exc:  # network hiccup
            print(f"    {exc}", flush=True)
            time.sleep(2)
    return None


def main():
    data = {}
    if os.path.exists(OUT):
        data = json.load(open(OUT))

    calls = 0
    for reporter in REPORTERS:
        for year in YEARS:
            key = f"{reporter}:{year}"
            if key in data:
                continue
            payload = fetch(URL.format(reporter=reporter, year=year))
            rows = []
            if payload and payload.get("data"):
                for r in payload["data"]:
                    partner = r.get("partnerCode")
                    value = r.get("primaryValue")
                    if partner and value and partner != 0:
                        rows.append([partner, round(value)])
            data[key] = rows
            calls += 1
            print(f"  {REPORTERS[reporter]} {year}: {len(rows)} partners", flush=True)
            if calls % 10 == 0:
                json.dump(data, open(OUT, "w"), separators=(",", ":"))
            time.sleep(1.2)

    json.dump(data, open(OUT, "w"), separators=(",", ":"))
    print(f"done: {len(data)} reporter-years saved to {OUT}")


if __name__ == "__main__":
    main()
