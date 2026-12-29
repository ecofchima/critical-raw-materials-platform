"""Step 0. Download every source in data/inputs/sources.csv and check its SHA-256.

Files already in data/raw are kept and only checked.
A changed checksum stops the run for sources marked "fixed" and gives a warning
for sources marked "may change" (live tariff schedule, code lists, web pages).
BACI is 1.7 GB.
"""
import csv
import hashlib
import subprocess
import sys

from config import DERIVED, INPUTS, RAW


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while block := f.read(1 << 22):
            h.update(block)
    return h.hexdigest()


report, stop = [], False
for r in csv.DictReader(open(INPUTS / 'sources.csv')):
    path = RAW / r['file']
    if not path.exists():
        part = path.with_suffix(path.suffix + '.part')
        subprocess.run(['curl', '-fsSL', '--retry', '3', '-o', str(part), r['url']], check=True)
        part.rename(path)
    found = sha256(path)
    same = found == r['sha256']
    state = 'same' if same else 'CHANGED'
    stop |= not same and r['stability'] == 'fixed'
    report.append([r['file'], state, found])
    print(f"{state:8}{r['file']}")
with open(DERIVED / 'download_check.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['file', 'state', 'sha256_found']] + report)
if stop:
    sys.exit('A fixed source changed. Check it before going on.')
