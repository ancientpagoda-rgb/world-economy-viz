# The World Economy

Two interactive, self-contained visualizations of the real world economy,
built from World Bank open data (217 countries, 1990–2024), UN Comtrade
bilateral trade and Natural Earth boundaries. Open either HTML file in a
browser - no server, internet or dependencies needed.

**Live:** <https://world-economy-viz.ancientpagoda.workers.dev>
**Code:** <https://github.com/ancientpagoda-rgb/world-economy-viz>

- `world_economy.html` / `index.html` - the country overview: GDP, GDP per
  capita, population, growth, inflation, unemployment, trade openness and life
  expectancy on an animated world map.
- `globe.html` - money on an interactive globe: each country's broad money and
  this year's money creation, split into credit to firms and households,
  claims on government and net foreign assets; particles rise from countries
  in proportion to the money they created, and trade particles travel between
  countries coloured by the exporter's currency. Click a country or currency
  for its profile.
- `flows.html` - flows, firms and people:
  - **Trade flows**: animated bilateral goods-trade arcs between major
    economies, coloured by exporter region; click a country for its export and
    import profile and partners.
  - **Capital**: FDI inflows/outflows, remittances received, ODA received.
  - **Corporations**: stock-market capitalization, market cap/GDP, credit to
    the private sector, manufacturing share.
  - **Households**: Gini index, income share of the top 10% and bottom 10%,
    poverty headcount, real GDP per capita.
  - **Resources**: natural-resource rents, fuel exports, ores and metals
    exports.

Each indicator view has a choropleth, a top-12 ranking and a time series; the
year slider animates the data and clicking a country traces it.

## Files

| File | Purpose |
| --- | --- |
| `world_economy.html`, `flows.html` | The finished visualizations (data embedded) |
| `template.html` | HTML/CSS/JS of the country overview |
| `flows_template.html` | HTML/CSS/JS of the flows page |
| `globe_template.html` | HTML/CSS/JS of the globe page |
| `fetch_data.py` | Core World Bank indicators -> `data.json` |
| `fetch_extra.py` | Capital/firms/households/resources indicators -> `extra_data.json` |
| `fetch_trade.py` | Bilateral goods trade from UN Comtrade -> `trade_raw.json` |
| `prepare_map.py` | Download and simplify Natural Earth boundaries -> `world.geo.json` |
| `prepare_trade.py` | Clean the Comtrade download -> `trade.json` |
| `prepare_currency.py` | Country -> currency metadata -> `currencies.json` |
| `prepare_euro.py` | Euro-area M2 from the ECB -> `euro_data.json` |
| `build_viz.py` | Inject the data into the templates and write `dist/` |
| `data.json`, `extra_data.json`, `trade.json`, `world.geo.json` | Cached inputs |

## Rebuild

```bash
python3 fetch_data.py      # needs internet
python3 fetch_extra.py     # needs internet
python3 fetch_trade.py     # needs internet; Comtrade has a daily quota
python3 prepare_map.py     # needs internet
python3 prepare_trade.py
python3 prepare_currency.py  # needs internet
python3 prepare_euro.py      # needs internet
python3 build_viz.py
wrangler deploy            # Cloudflare Workers static assets (dist/)
```

## Data notes and caveats

- Sources: World Bank World Development Indicators (<https://data.worldbank.org>),
  UN Comtrade public API, ECB monetary data via DBnomics, mledoze/countries
  for currency metadata, Natural Earth (110m boundaries).
- GDP and GDP per capita are **nominal US$**; use *real GDP growth* for the
  real-economy view. Some indicators (FDI, market cap) are also nominal.
- Trade flows are the exports reported by 40 major trading countries (fewer if
  the Comtrade quota cuts a download short). Imports are mirror data, so trade
  with non-reporting countries is undercounted. Values are in current US$.
- Survey indicators (Gini, income shares, poverty) show the latest available
  survey within the 10 years before the selected year; the tooltip shows the
  survey year.
- Missing data is grey. World aggregates are sums (GDP, population,
  remittances, ...) or GDP/population-weighted averages (rates, shares).
- On the globe, broad money is converted to US$ with current GDP. The
  destination split is the monetary-survey identity
  M2 = net domestic credit + net foreign assets, with government claims as
  net domestic credit minus credit to the private sector; it is only available
  for countries that report the components, and year-to-year changes mix flows
  with valuation effects. Euro-area M2 comes from the ECB (the World Bank has
  no broad money for most euro members) and is shown as one entity.
- The map shows reported statistics, not a model or a forecast.
