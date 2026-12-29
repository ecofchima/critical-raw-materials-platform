# Data and methods of the Critical Raw Materials Platform

Author: María Fernanda Chima Hernández, MS in Applied Economics | MS in Economics of Globalization and European Integration | MS in Quantitative Economics.
Version of 28 December 2026.

## Folders
- `../inputs/from_study/`: the tables that the scripts make.
- `scripts/`: the programs that make them.
- `inputs/`: values typed by hand, each with its source. Prices are compared with the report text by the program.

## How to build everything again
1. Take the folder `trade-data` of this repository. It holds the trade data (CEPII BACI, HS2007, version 202601) and its own scripts.
2. Download four files into one folder with these names:
   - `mcs2026.pdf`: https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf
   - `ofr1047.pdf`: https://doi.org/10.3133/ofr20251047
   - `OR24059.pdf`: https://nora.nerc.ac.uk/id/eprint/539735/1/OR24059.pdf
   - `pink.xlsx`: annual prices of the World Bank Pink Sheet, https://www.worldbank.org/en/research/commodity-markets
3. Run `scripts/run_platform.sh ../trade-data SOURCES OUTPUT`. It takes about one minute.

This was tested on 28 December 2026: all 24 tables came out identical. The World Bank updates its file, so a later download can add or revise prices.

Two programs are not part of the run: `check_debenedictis.py` compares the network measures with the published tables, and `refs_check.py` opens the reference links.

## Rules
- The EU is one economy, and trade inside it is left out. There is no T-MEC block.
- ISO3 codes; `S19` is Taiwan*, as in BACI; `EU` is the bloc. Material names are those of the official lists.
- A code that holds several materials is one network, named "Shared code" and its number. See `codes.csv` for the materials.
- 850511 (magnets) and 853400 (printed circuits) stop in 2023. All other codes stop in 2024.
- Nothing is estimated here. "Estimated" in a qualifier column means that the source estimated it. An empty value means not published or withheld.
- There is no trade risk score.
- Any economy can be selected in the trade, network, scenario and chain tables, with the limits below.

## Tables
| File | What it holds | Source | Script |
|---|---|---|---|
| codes.csv | 295 codes with material, stage and description | OECD list, UN code list, own additions with reason | p01 |
| production_reserves.csv, _check.csv | output, capacity and reserves by country, with PDF page; comparison with printed totals | USGS MCS 2026 | p02 |
| past_events_test.csv | price method against 16 past events | USGS yearly reports, BACI | p03, price_method |
| scenario_steps, _supply, _flows, _results | inputs and test results for the loss of a supplier | USGS OFR 2025-1047, USGS MCS 2026, BACI | p04 |
| technologies.csv, technology_codes.csv | 12 technologies, their components, materials and codes | BGS OR/24/059, table 13 | p05 |
| industries.csv, uses_summary.csv | US industries that use each material; summary by material | USGS OFR 2025-1047, table 4.2 | p05 |
| laws.csv, list_counts.csv, list_materials.csv | 50 texts by kind, and lists counted with one rule | official texts, link in each row | p06 |
| economies_ranked.csv | traders ranked; the economies shown first | BACI | p07 |
| trade_by_economy, world_concentration | trade, largest supplier, concentration | BACI | p08 |
| centralities, networks_summary | strength, closeness, eigenvector; links | BACI; De Benedictis et al., 2014 | p08, network |
| prices.csv, where_traded.csv | yearly prices, and exchanges | USGS MCS 2026, World Bank, exchanges | p09 |
| chain_spread.csv.gz | imports lost at later steps in 14 chains | BACI | p10 |
| home_resources.csv | is mine output or a reserve published? | USGS MCS 2026 | p11 |

## Limits to show on the pages
- **Prices after a cut:** the method was right in 3 of 11 past events. Show the share of supply lost first.
- **Scenarios:** 21 steps of 17 materials. Elsewhere, output by country is not published at the same step.
- **Chain effect:** an upper reading, without stocks, new suppliers or home mines.
- **Closeness:** in a network with few links, one large sale can put a small country first. It is empty where an economy reaches fewer than half of the others. Network measures cover the 150 largest traders.
- **Industries:** US only. Aluminium and copper are too low, because the table links them mainly to their first processing industry.
- **Prices:** some are average values of US imports, not market prices. See the column `kind`. 2025 values of the USGS are estimates by the USGS.
- **Codes:** a trade code shows the product, not its final use. Helium, rubidium and caesium have no code of their own.
- **Reserves:** seven materials have no world table. "No published resource" is not proof of absence.
- **Economies shown first:** the author chose four, and two come from the data. A first rule based on trade with China and the US gave Canada and Russia and was dropped.
