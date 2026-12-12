#!/usr/bin/env python3
"""Assemble the self-contained visualization from data.json + world.geo.json."""

import json


def main():
    data = json.load(open("data.json"))
    world = json.load(open("world.geo.json"))
    template = open("template.html").read()

    html = (template
            .replace("__DATA__", json.dumps(data, separators=(",", ":")))
            .replace("__WORLD__", json.dumps(world, separators=(",", ":"))))
    with open("world_economy.html", "w") as fh:
        fh.write(html)
    print(f"wrote world_economy.html ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
