# The World Economy, 1990–2024

An interactive, self-contained visualization of the real world economy built
from World Bank open data (217 countries, 1990–2024) and Natural Earth
boundaries. Open `world_economy.html` in any browser - no server, internet or
dependencies needed.

**Live:** <https://world-economy-viz.ancientpagoda.workers.dev>
**Code:** <https://github.com/ancientpagoda-rgb/world-economy-viz>

## What you can do

- **Eight indicators**: GDP, GDP per capita, population, real GDP growth,
  inflation, unemployment, trade openness, life expectancy.
- **Animated world map**: drag the year slider or press ▶ to watch 35 years of
  change; the choropleth uses a fixed colour scale per indicator so colours are
  comparable across years.
- **Hover** any country for its value, GDP and population.
- **Click** a country (on the map or in the ranking) to trace its time series;
  click again to clear.
- **World stat cards** show the current year's totals and averages.
- **Coverage note** tells you how many countries report the selected indicator.

## Files

| File | Purpose |
| --- | --- |
| `world_economy.html` | The finished visualization (~1 MB, data embedded) |
| `fetch_data.py` | Downloads the indicators from the World Bank API into `data.json` |
| `prepare_map.py` | Downloads and simplifies Natural Earth boundaries into `world.geo.json` |
| `build_viz.py` | Injects the data into `template.html` and writes `world_economy.html` |
| `template.html` | The HTML/CSS/JS of the visualization |
| `data.json`, `world.geo.json` | Cached inputs |

## Rebuild

```bash
python3 fetch_data.py      # needs internet
python3 prepare_map.py     # needs internet
python3 build_viz.py
mkdir -p dist && cp world_economy.html dist/index.html
wrangler deploy            # Cloudflare Workers static assets
```

## Data notes and caveats

- Source: World Bank World Development Indicators, via the open API
  (<https://data.worldbank.org>). Boundaries: Natural Earth (110m).
- GDP and GDP per capita are **nominal US$**, so they mix real growth, inflation
  and exchange-rate movements; use *real GDP growth* for the real-economy view.
- World aggregates are sums (GDP, population) or GDP/population-weighted
  averages (rates, life expectancy) over the countries that report data.
- Missing data is shown in grey - coverage varies by indicator (e.g. inflation
  is reported by 176 of 217 countries in 2024).
- Some small states are not in the 110m boundary file; they still appear in the
  ranking and can be selected there.
- The map shows reported national statistics, not a model or a forecast.
