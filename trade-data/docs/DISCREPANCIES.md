# Where BACI and importer reports differ

**The study uses BACI.** UN Comtrade is only a comparison. Where the two differ, this page says so and the BACI figure stays unchanged. You can check any case yourself and decide.

## The two sources

| | BACI | UN Comtrade, importer reports |
|---|---|---|
| Link | [CEPII, BACI](https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html), HS2007, release V202601 | [UN Comtrade](https://comtradeplus.un.org/), annual imports by partner, read on 28 December 2026 |
| What it is | One figure per flow, made from both countries' reports. If only one reported, that report is used | What the importing country declared |
| Value | Without freight and insurance | Usually with freight and insurance |
| Method | [Gaulier and Zignago, 2010](https://www.cepii.fr/CEPII/en/bdd_modele/bdd_modele_item.asp?id=37) | [WTO and UNCTAD guide, page 33](https://www.wto.org/english/res_e/booksp_e/advancedwtounctad2016_e.pdf), on why many trade models use import reports |

## How they are compared

The programs compare both sources for the importers that reported: value, tonnes and the largest supplier, by code and year. The results are not stored in this repository, because the formal UN licence asks for written permission. You can make them with your own free key.

## Likely reasons for a larger difference

- **Possible transit or trading place.** Goods sold to or shipped through a place may not be declared there as imports. This is a guess from the country.
- **The importer's HS version does not match one HS2007 code.** Certain.
- **The importer did not report that year.** Certain. See `MISSING_DATA.md`.
- **The same cargo under two codes in BACI.** Checked against both countries' reports. The 21 cases are in `data/inputs/flow_adjustments.csv`.
- **Not explained.** The program marks these cases as open.

## Files that the programs make

- `outputs/discrepancies.csv`: importer, code and year, with the BACI value, the ratio and the likely reason
- `outputs/discrepancies_by_material.csv`: ratio by material and year
- `outputs/versions_by_code_year.csv`: totals of both sources by code and year
- `outputs/versions_top_supplier.csv`: largest supplier in each source

## What may be published

- **BACI:** yes, citing CEPII.
- **UN Comtrade:** not the records themselves. A [UN help page](https://comtradewiki.azurewebsites.net/?p=893) allows aggregates, ratios and other derived measures, and small amounts of data in tables. The formal [licence agreement](https://comtrade.un.org/licenseagreement.html) is stricter and asks for written permission. So this repository holds the programs, and not the results of the comparison. For more, write to comtrade@un.org.

## Rebuild it

See `REBUILD_IMPORTS.md`.
