"""Folders used by every step, relative to the repository."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'raw'          # downloads, not committed
INPUTS = ROOT / 'data' / 'inputs'    # small files written by hand, committed
DERIVED = ROOT / 'data' / 'derived'  # made by the scripts
OUT = ROOT / 'outputs'               # results
for folder in (RAW, DERIVED, OUT):
    folder.mkdir(parents=True, exist_ok=True)
