# Critical raw materials trade dataset

Trade in critical raw materials by exporter, importer, HS 6-digit product and year, 2007 to 2024. It covers the materials on the USGS, EU, Japanese and Korean official lists.

**Status:** first version built on 28 December 2026: 4,647,418 flows, 293 codes, 229 countries and territories. See `docs/DATASET_LOG.md` for each step and `docs/DECISIONS.md` for what is provisional.

## What a flow is, and why tonnes need care

**A flow** is one line: what one country sold to another in one year under one HS code. Example: Chile to China, 2024, copper ore, with its value and its tonnes. The dataset has 4.6 million of them.

**Tonnes need care** even though this dataset was built from scratch. Building it means choosing codes and checking them. The numbers themselves come from customs declarations, collected by the UN and harmonised by CEPII in BACI. Some declarations carry a wrong weight. In 2014, titanium ore from Mozambique to Finland is recorded as 45 million tonnes worth 13 million dollars, or 0.30 dollars a tonne. Values are checked more closely by customs and fit better. Nothing was replaced. The column `quantity_flag` tells you which lines to doubt.

**Missing reports:** when a country did not report, BACI uses what its partner declared. The column `countries_reporting` shows it: `both`, `importer only` or `exporter only`. Trade between two countries that both did not report is absent, and nothing here estimates it. See `docs/MISSING_DATA.md`.

## BACI is the main dataset

The study uses BACI. A second version from importer reports to UN Comtrade serves only as a comparison. Where they differ, `docs/DISCREPANCIES.md` shows by how much and the likely reason, with links to both sources. `docs/REBUILD_IMPORTS.md` explains how to repeat the check with your own free key.

| | Importer reports (comparison) | BACI (main) |
|---|---|---|
| Files | `imports_flows.parquet`, `crm_dataset_imports_hs07.csv.gz` | `flows.parquet`, `crm_dataset_hs07.csv.gz` |
| Source | What each importer declared to UN Comtrade | CEPII, which combines importer and exporter reports |
| Value | Usually with freight and insurance | Without freight and insurance |
| Importer did not report | No rows | The exporter's figure |
| Same cargo under two codes | Counted once | Sometimes counted twice, see `value_kusd_adjusted` |
| May be published | **No**, so the files are not in this repository. Rebuild them with your own key. | Yes, citing CEPII |

Do not add the two together. Step 21 shows where they differ, in `outputs/versions_by_code_year.csv`. Files with figures from UN Comtrade are not in this repository. The steps make them again.

## Use the dataset

The files are in `data/final`. Values are in thousand current USD, quantities in metric tons.

| File | One row per | Use it for |
|---|---|---|
| `flows.parquet` | year, exporter, importer, code | Totals and networks. Nothing repeats, so sums are safe. |
| `crm_dataset_hs07.csv.gz` | the same, and material | Drop-in for the earlier `crm_dataset.csv`, with the same first seven columns. A shared code repeats once per material, so do not sum across materials. |
| `codes.csv` | code | Materials of each code and its network, in the OECD-only version (`network_oecd`) and with the added codes (`network_all`) |
| `code_materials.csv` | code and material | Layer, use, and membership of the USGS, EU, Japanese and Korean lists |
| `networks.csv` | version and network | Codes, materials, and the uses of each material in a shared code |
| `countries.csv` | country | BACI code, name and ISO3 |
| `imports_flows.parquet` | year, exporter, importer, code | The import version. `weight_estimated` marks weights the UN estimated. |
| `crm_dataset_imports_hs07.csv.gz` | the same, and material | The import version in the layout of the earlier `crm_dataset.csv` |
| `imports_study_codes_flows.csv.gz` | year, exporter, importer, code | 850511 and 853400 from importer reports |
| `preliminary_2025.csv` | country, code, side | 2025 totals as countries reported them. Not reconciled, not joined to the rest, not committed. |
| `study_codes_flows.csv.gz` | year, exporter, importer, code | 380110 artificial graphite, 850511 metal permanent magnets and 853400 printed circuits. **Included by this study**, not taken from an official list, to follow materials into later production stages. `study_codes.csv` gives the reason for each. Read `docs/STUDY_CODES_COVERAGE.md` first. |

**OECD-only version:** keep `layer == "OECD"` in the long file, or the codes with a value in `network_oecd`. Added pairs have `layer == "Added"`. Leave out those whose `use` is "Keep apart from main results" unless you study them on their own.

**Corrected columns:** `value_kusd_adjusted` and `quantity_t_adjusted` equal the BACI figures except for the flows in `data/inputs/flow_adjustments.csv`, which count as zero because the same cargo is already under another code. In the long file the column is `value_adjusted`.

**Quantity flags:** `missing`, `likely error`, `unusual price, seen in other years` (may be real, such as low-grade ore), `unusual price, small shipment`, `unusual price, cannot be checked`. An empty flag means nothing unusual. For totals in tonnes, compare the result with and without `likely error`.

```r
d <- read.csv("data/final/crm_dataset_hs07.csv.gz", colClasses = c(product = "character"))
oecd <- subset(d, layer == "OECD")
```

## Run it

You need Python 3.10 or later, `curl`, `unzip` and `pdftotext` (from Poppler), plus about 4 GB of free disk.

```bash
pip install -r requirements.txt
./run_all.sh
```

A run takes a few minutes, plus the BACI download (1.7 GB) and 75 to 90 minutes for the UN Comtrade download. `SKIP_COMTRADE=1 ./run_all.sh` builds the dataset without that comparison. The import version needs a free UN Comtrade key: `COMTRADE_KEY=... ./run_all.sh`. Never write the key in a file. On Windows, use WSL or Git Bash.

| Step | Script | Result |
|---|---|---|
| 0 | `00_download.py` | Sources in `data/raw`, each checked against its SHA-256 |
| 1 | `01_extract_usgs_codes.py` | Trade codes printed in the two USGS reports |
| 2 | `02_check_previous_mapping.py` | Checks of the earlier thesis mapping |
| 3 | `03_baci_totals.py` | World trade by HS2007 code and year |
| 4 | `04_compare_codes.py` | `outputs/proposed_code_map_hs2007.csv` |
| 5 | `05_comtrade_cobalt_test.py` | First BACI against UN Comtrade test |
| 6 | `06_build_workbook.py` | `outputs/hs_code_comparison.xlsx` |
| 7 | `07_check_previous_dataset.py` | Earlier dataset against BACI HS07 V202601 (optional, needs `crm_dataset.csv`) |
| 8 | `08_build_review_list.py` | `outputs/hs_codes_to_confirm.xlsx`, every code with its source page |
| 9 | `09_extract_flows.py` | Every BACI flow of the 293 codes |
| 10 | `10_quality_checks.py` | Checks: `outputs/quality_*.csv` |
| 11 | `11_comtrade_download.py` | Reported trade of 26 countries (UN Comtrade, not republished here) |
| 12 | `12_compare_comtrade.py` | BACI against UN Comtrade: `outputs/comtrade_*.csv` |
| 13 | `13_same_cargo_two_codes.py` | Cargo that may be counted under two codes |
| 14 | `14_build_dataset.py` | The dataset, in `data/final` |
| 15 | `15_recent_years.py` | Which countries reported each year, and reported 2025 totals |
| 16 | `16_study_codes_coverage.py` | Coverage of three codes for later production stages |
| 17 | `17_preliminary_year.py` | Reported trade of 2025, by country and code |
| 18 | `18_missing_data.py` | `outputs/missing_data_points.csv` |
| 19 | `19_imports_download.py` | Imports by partner from UN Comtrade (needs a free key) |
| 20 | `20_imports_version.py` | The import version |
| 21 | `21_compare_versions.py` | `outputs/versions_*.csv` |
| 22 | `22_check_double_counts.py` | `outputs/double_count_checks.csv` (needs the key) |
| 23 | `23_discrepancies.py` | `outputs/discrepancies*.csv` |

## Folders

- `data/raw`: downloads. Not committed, because the files are large and belong to their publishers.
- `data/inputs`: small files written by hand. `sources.csv` (links, dates, checksums), `official_lists.csv` (which material is on which list), `code_decisions.csv` (each code added or kept with a note, with the reason), `added_code_rules.csv` (when an added code is kept apart from the main results), `oecd_annex2_pages.csv`, `material_uses.csv`, `hs_conversion_overrides.csv`, `flow_adjustments.csv` (flows counted as zero, with the reason), and the two code lists from the earlier R pipeline.
- `data/derived`: made by the scripts.
- `data/final`: the dataset. The two large files are not committed.
- `outputs`: results to read.
- `docs`: the step log, the decisions, and the evidence on three OECD pairs kept with a note.

## Good to know

- The US tariff schedule and UN Comtrade change over time. Step 0 warns when a file is no longer the one used here. It stops if a fixed source has changed.
- BACI values are in thousand USD and quantities in metric tons.
- To repeat the OECD check in step 2, download the OECD methodological note (edition of 20 April 2026) by hand and save it as `data/raw/oecd_note.pdf`. Without it, that one check is skipped.
- The flags in the workbook were written by hand after reading the results. The numbers quoted from the earlier dataset come from step 7.
- Some formula cells in a freshly built workbook show their values only after it is opened in Excel or LibreOffice.
- Cite the sources in `data/inputs/sources.csv`.

## Comment or contribute

See `CONTRIBUTING.md`. Open an issue to question a code, a number or a decision.

## Licence

MIT for the scripts and CC BY 4.0 for the documentation and the tables made here. Data from other publishers keeps its own terms. See `LICENSE` and `LICENSE-DATA.md`.
