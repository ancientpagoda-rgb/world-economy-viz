#!/usr/bin/env python3
"""Assemble the self-contained visualizations from the cached datasets.

Produces:
  world_economy.html  - country overview (GDP and friends)
  flows.html          - trade flows, capital, corporations, households, resources
  globe.html          - money creation and flows on an interactive globe
  dist/               - deployable copies
"""

import json
import os


def main():
    data = json.load(open("data.json"))
    extra = json.load(open("extra_data.json"))["series"]
    data["series"].update(extra)
    world = json.load(open("world.geo.json"))
    trade = json.load(open("trade.json"))
    currencies = json.load(open("currencies.json"))
    euro = json.load(open("euro_data.json"))

    data_json = json.dumps(data, separators=(",", ":"))
    world_json = json.dumps(world, separators=(",", ":"))
    trade_json = json.dumps(trade, separators=(",", ":"))
    # the euro is one currency: add the euro area as a single monetary entity
    globe_data = json.loads(data_json)
    globe_data["countries"]["EMU"] = euro["country"]
    globe_data["series"]["gdp"]["EMU"] = euro["gdp"]
    globe_data["series"]["broad_money"]["EMU"] = euro["broad_money"]
    globe_currencies = dict(currencies)
    globe_currencies["EMU"] = {"code": "EUR", "name": "Euro", "symbol": "€"}
    globe_data_json = json.dumps(globe_data, separators=(",", ":"))
    globe_currency_json = json.dumps(globe_currencies, separators=(",", ":"), ensure_ascii=False)
    currency_json = json.dumps(currencies, separators=(",", ":"), ensure_ascii=False)

    overview = (open("template.html").read()
                .replace("__DATA__", data_json)
                .replace("__WORLD__", world_json))
    flows = (open("flows_template.html").read()
             .replace("__DATA__", data_json)
             .replace("__WORLD__", world_json)
             .replace("__TRADE__", trade_json))
    globe = (open("globe_template.html").read()
             .replace("__DATA__", globe_data_json)
             .replace("__WORLD__", world_json)
             .replace("__TRADE__", trade_json)
             .replace("__CURRENCIES__", globe_currency_json))

    pages = {"world_economy.html": overview, "flows.html": flows, "globe.html": globe}
    for name, html in pages.items():
        open(name, "w").write(html)

    os.makedirs("dist", exist_ok=True)
    open("dist/index.html", "w").write(overview)
    open("dist/world_economy.html", "w").write(overview)
    open("dist/flows.html", "w").write(flows)
    open("dist/globe.html", "w").write(globe)
    print("wrote " + ", ".join(f"{k} ({len(v)//1024} KB)" for k, v in pages.items()) + " and dist/")


if __name__ == "__main__":
    main()
