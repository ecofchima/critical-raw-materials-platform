# Rebuild the version from importer reports

The files are not in this repository, because UN Comtrade does not allow republishing its records. Anyone can rebuild them with a free key.

1. Create an account at [UN Comtrade](https://comtradeplus.un.org/) and request a free key in the [API portal](https://comtrade.un.org/en/api-portal). The free plan allows 500 requests a day.
2. Install the requirements: `pip install -r requirements.txt`. You also need `curl`, `unzip` and `pdftotext`.
3. Build the BACI version first: `SKIP_COMTRADE=1 ./run_all.sh`. The BACI download is 1.7 GB.
4. Set your key for this terminal only: `export COMTRADE_KEY=your-key`. Never write it in a file or a commit.
5. Run the import steps:

```bash
python3 scripts/19_imports_download.py     # under 250 requests, about 40 minutes
python3 scripts/20_imports_version.py      # data/final/imports_flows.parquet
python3 scripts/21_compare_versions.py     # outputs/versions_*.csv
python3 scripts/23_discrepancies.py        # outputs/discrepancies*.csv
```

If the download stops, run it again. It continues where it stopped. After the daily limit, continue the next day.

**Your numbers may differ slightly.** Countries correct their reports, and UN Comtrade keeps only the latest. This version was downloaded on 28 December 2026. `outputs/imports_version_checks.csv` has its totals by year.

## The method in short

- Imports by partner, as each importer declared them. Nothing is filled in from exporters.
- Codes reported in later HS versions are converted to HS2007 only where the UN tables give an exact match.
- Partners that are not a country, and goods reported as coming from the same country, are left out.
- Tonnes are the reported net weight. `weight_estimated` marks the ones the UN estimated.
