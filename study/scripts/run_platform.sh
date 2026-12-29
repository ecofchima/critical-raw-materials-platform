#!/usr/bin/env bash
# Builds every platform file again. Needs python3 with pandas, pyarrow, numpy, scipy, pdfplumber, openpyxl, and pdftotext (Poppler).
# Usage: run_platform.sh DATASET_FOLDER SOURCES_FOLDER OUTPUT_FOLDER
# DATASET_FOLDER: the crm-trade-dataset folder.
# SOURCES_FOLDER holds these four downloads (links in README.md): mcs2026.pdf, ofr1047.pdf, OR24059.pdf, pink.xlsx
set -euo pipefail
S=$(cd "$(dirname "$0")" && pwd); I="$S/../inputs"; R=$1; D=$2; O=$3; mkdir -p "$O"; T=$(mktemp -d)
pdftotext -layout "$D/mcs2026.pdf" "$T/mcs.txt"; pdftotext -layout "$D/OR24059.pdf" "$T/uk.txt"
python3 "$S/p01_codes.py" "$R" "$O"
python3 "$S/p02_reserves.py" "$D/mcs2026.pdf" "$R/data/final/countries.csv" "$O"
python3 "$S/p03_past_events.py" "$I" "$R" "$O"
python3 "$S/p04_scenarios.py" "$I" "$R" "$O"
python3 "$S/p05_uses.py" "$T/uk.txt" "$D/ofr1047.pdf" "$R" "$O"
python3 "$S/p06_laws.py" "$R" "$O"
python3 "$S/p07_economies.py" "$R" "$O"
python3 "$S/p08_trade_network.py" "$R" "$O"
python3 "$S/p09_prices.py" "$I" "$T/mcs.txt" "$D/pink.xlsx" "$O" "$R/data/inputs/official_lists.csv"
python3 "$S/p10_chains.py" "$I" "$R" "$O"
python3 "$S/p11_home_resources.py" "$O"
