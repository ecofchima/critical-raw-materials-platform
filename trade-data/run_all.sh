#!/usr/bin/env bash
# Runs every step in order, except step 7, which needs the earlier dataset and is run by hand.
# Step 11 takes 75 to 90 minutes. Set SKIP_COMTRADE=1 to build the dataset without the comparison (steps 11 to 13 and 17).
# Step 15 downloads the 2025 reports as well, about 30 minutes.
set -euo pipefail
cd "$(dirname "$0")"
for s in 00_download 01_extract_usgs_codes 02_check_previous_mapping 03_baci_totals 04_compare_codes 05_comtrade_cobalt_test 06_build_workbook 08_build_review_list 09_extract_flows 10_quality_checks 15_recent_years 14_build_dataset 16_study_codes_coverage 18_missing_data; do
  echo "== $s"; python3 "scripts/$s.py"
done
if [ -z "${SKIP_COMTRADE:-}" ]; then
  for s in 11_comtrade_download 12_compare_comtrade 13_same_cargo_two_codes 17_preliminary_year; do
    echo "== $s"; python3 "scripts/$s.py"
  done
fi
if [ -n "${COMTRADE_KEY:-}" ]; then  # the version from importer reports needs a free UN Comtrade key
  for s in 19_imports_download 20_imports_version 21_compare_versions 22_check_double_counts 23_discrepancies; do
    echo "== $s"; python3 "scripts/$s.py"
  done
fi
