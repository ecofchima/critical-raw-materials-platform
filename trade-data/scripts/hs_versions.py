"""Links between HS2007 dataset codes and the codes used in later HS versions."""
import csv
from functools import lru_cache

import openpyxl
import xlrd

from config import OUT, RAW

MAP = OUT / 'proposed_code_map_hs2007.csv'


def dataset_codes():
    return sorted({r['hs2007'] for r in csv.DictReader(open(MAP)) if not r['status'].startswith('Residual')})


@lru_cache
def links():
    """{version: {new code: {HS2007 codes}}} from the UN correlation tables."""
    out = {}
    sheet = xlrd.open_workbook(RAW / 'hs2012_hs2007.xls').sheet_by_index(0)
    pairs = [(sheet.cell_value(i, 0), sheet.cell_value(i, 2)) for i in range(2, sheet.nrows)]
    tables = {'H4': pairs}
    for v, name, n in (('H5', 'hs2017_hs2007.xlsx', 'Correlation'), ('H6', 'hs2022_hs2007.xlsx', 'Correlation')):
        ws = next(s for s in openpyxl.load_workbook(RAW / name, read_only=True) if n in s.title)
        tables[v] = [(r[0], r[1]) for r in ws.iter_rows(min_row=3, values_only=True) if r[0]]
    for v, rows in tables.items():
        d = out[v] = {}
        for new, old in rows:
            d.setdefault(str(new).strip().zfill(6), set()).add(str(old).strip().zfill(6))
    return out


def comtrade_codes():
    want = set(dataset_codes())
    return sorted(want | {new for d in links().values() for new, old in d.items() if old & want})


def groups(version):
    """{HS2007 code: reported codes} for codes that can be compared exactly in a version.

    A HS2007 code is comparable when its successor codes contain nothing else.
    """
    want = dataset_codes()
    if version in ('H0', 'H1', 'H2', 'H3'):
        return {c: {c} for c in want}
    d = links()[version]
    out = {}
    for c in want:
        new = {n for n, old in d.items() if c in old} or ({c} if c not in d else set())
        if new and all(d.get(n, {c}) == {c} for n in new):
            out[c] = new
    return out
