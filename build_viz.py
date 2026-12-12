#!/usr/bin/env python3
"""Assemble the self-contained visualizations from the cached datasets.

Produces:
  world_economy.html  - country overview (GDP and friends)
  flows.html          - trade flows, capital, corporations, households, resources
  dist/               - deployable copies (index.html, world_economy.html, flows.html)
"""

import json
import os


def main():
    data = json.load(open("data.json"))
    extra = json.load(open("extra_data.json"))["series"]
    data["series"].update(extra)
    world = json.load(open("world.geo.json"))
    trade = json.load(open("trade.json"))

    data_json = json.dumps(data, separators=(",", ":"))
    world_json = json.dumps(world, separators=(",", ":"))
    trade_json = json.dumps(trade, separators=(",", ":"))

    overview = (open("template.html").read()
                .replace("__DATA__", data_json)
                .replace("__WORLD__", world_json))
    flows = (open("flows_template.html").read()
             .replace("__DATA__", data_json)
             .replace("__WORLD__", world_json)
             .replace("__TRADE__", trade_json))

    open("world_economy.html", "w").write(overview)
    open("flows.html", "w").write(flows)

    os.makedirs("dist", exist_ok=True)
    open("dist/index.html", "w").write(overview)
    open("dist/world_economy.html", "w").write(overview)
    open("dist/flows.html", "w").write(flows)
    print(f"wrote world_economy.html ({len(overview)//1024} KB), "
          f"flows.html ({len(flows)//1024} KB) and dist/")


if __name__ == "__main__":
    main()
