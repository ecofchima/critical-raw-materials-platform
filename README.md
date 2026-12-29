# Critical Raw Materials Platform (CRMP)

An open platform on critical raw materials: where they are found, who processes and trades them, what they are used for, and which laws apply. It covers the 47 materials on the official lists of the United States, the European Union, Japan and Korea.

**Site:** <https://crm.data204.com>

**Take part:** ask or comment in *Discussions*, report a mistake in *Issues*, or change a file and open a *Pull request*. [How to contribute](CONTRIBUTING.md)

## See the site on your computer

There is nothing to install or compile. A browser does not load tables from a folder, so start a small web server:

```
cd site
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## What is in each folder

| Folder | Content |
|---|---|
| `site/` | The whole site: `index.html`, `js/`, `css/`, `assets/` and `data/` |
| `server/` | The log in: accounts, comments and newsletter consent, in PHP and MySQL. Optional |
| `trade-data/` | The trade dataset: how the HS codes were chosen, the programs, the checks and the results |
| `build/` | Five scripts that write every table in `site/data`, and one that packs the site for a server |
| `inputs/` | Written by hand: material descriptions with a source page, technology parts, glossary. `inputs/from_study/` holds the tables of the study |
| `study/` | Scripts and inputs that made the tables in `inputs/from_study/`. Run `study/scripts/run_platform.sh` |
| `checks/` | Checks of the numbers, the files and the log in |
| `docs/` | How to put it online, and how to change the trade data |

## Make the tables again

You need Python 3 with `pandas`, `pyarrow` and `scipy`, the program `pdftotext`, and the USGS file <https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf>.

The file with every trade flow, `flows.parquet` (74 MB), is attached to the [releases](../../releases). Put it in `trade-data/data/final/`. You can also make it again with `trade-data/run_all.sh`.

```
python3 build/b01_trade.py  trade-data
python3 build/b02_tables.py trade-data PATH/mcs2026.pdf
python3 build/b03_map.py    trade-data
python3 build/b04_networks.py trade-data
python3 build/b05_comparison.py trade-data
node checks/check_numbers.js            # needs playwright
```

`b02_tables.py` stops if the PDF is not the same edition (it checks the SHA-256).

## Rules

1. Each number has a named source, or a calculation that can be repeated.
2. Missing data are shown as missing. Nothing is estimated for a country that did not report.
3. A scenario is called a scenario. The test against real events is shown beside it, with its misses.
4. No country name in a chart title written by hand, and no judgement of a country.
5. HS codes are always listed, with raw or processed.

## Change something

- **Text about a material:** `inputs/material_profiles.txt`, with the source page. Then run `b02_tables.py`.
- **Weights in a product:** `inputs/technology_parts.csv`. How a product is made: `inputs/technology_steps.csv`. The name of the part must match the drawing in `site/js/pictures.js`.
- **Colours:** the first lines of `site/css/site.css`, and `LIGHT` in `site/js/charts.js` for the images.
- **Log in, comments, newsletter, repository address:** `site/js/config.js`. See `docs/HOSTING.md`.

## Sources and terms

The trade data are BACI (CEPII). UN Comtrade is used only as a comparison, and its records are not in this repository. `trade-data/docs/REBUILD_IMPORTS.md` says how to get them with your own free key. The terms of each source are in `LICENSE-DATA.md` and `trade-data/LICENSE-DATA.md`.

`study/README.md` and `trade-data/docs/DATASET_LOG.md` record each step of the work.
