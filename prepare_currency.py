#!/usr/bin/env python3
"""Build currencies.json: ISO3 country -> {code, name, symbol}.

Uses the open mledoze/countries dataset. Countries with several currencies
keep the first one.

Usage: python3 prepare_currency.py
"""

import json
import urllib.request

URL = "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"


def main():
    with urllib.request.urlopen(URL, timeout=120) as response:
        countries = json.loads(response.read().decode("utf-8"))

    out = {}
    for c in countries:
        currencies = c.get("currencies") or {}
        if not currencies:
            continue
        code, info = next(iter(currencies.items()))
        out[c["cca3"]] = {
            "code": code,
            "name": info.get("name", code),
            "symbol": info.get("symbol", ""),
        }
    json.dump(out, open("currencies.json", "w"), separators=(",", ":"), ensure_ascii=False)
    print(f"wrote currencies.json for {len(out)} countries")


if __name__ == "__main__":
    main()
