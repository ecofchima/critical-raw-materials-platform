"""The comparison of BACI with the reports of importers to UN Comtrade.
Usage: python3 build/b05_comparison.py DATASET_DIR
Reads  DATASET/outputs/{versions_by_year, versions_by_code_year, versions_top_supplier}.csv, made by its steps 19 to 21 (they need a free UN key)
Writes site/data/comparison_years.csv and site/data/comparison_codes.csv
Only shares, names and flags are written. The values reported to the UN are not, because the UN terms restrict republishing."""
import sys
from pathlib import Path
import pandas as pd

outputs, site = Path(sys.argv[1]) / "outputs", Path(__file__).resolve().parents[1] / "site/data"
# newer versions of the HS do not match these HS2007 codes, so the importer reports are partly empty
PARTIAL = {"252810", "252890", "283539", "284210", "711230", "711292", "711299", "810890"}
FAR = 0.25                                    # a difference above 25% is flagged

years = pd.read_csv(outputs / "versions_by_year.csv")
years = years[["year", "imports_over_baci", "tonnes_imports_over_baci", "pct_of_baci_only_in_baci"]]
years.columns = ["year", "value_ratio", "tonnes_ratio", "pct_of_baci_not_reported_by_importer"]
years.to_csv(site / "comparison_years.csv", index=False)

key = ["hs2007", "year"]
codes = pd.read_csv(outputs / "versions_by_code_year.csv", dtype={"hs2007": str})
top = pd.read_csv(outputs / "versions_top_supplier.csv", dtype={"hs2007": str}, keep_default_na=False)
t = codes.merge(top[key + ["largest_supplier_baci", "largest_supplier_imports"]], on=key, how="left", validate="1:1")
t["value_ratio"], t["tonnes_ratio"] = t.imports_over_baci.round(2), t.tonnes_imports_over_baci.round(2)
other = t.largest_supplier_baci.fillna("").ne(t.largest_supplier_imports.fillna(""))
far = (t.value_ratio - 1).abs() > FAR
t["differ"] = ["supplier and value" if a and b else "supplier" if a else "value" if b else "" for a, b in zip(other, far)]
t["codes_do_not_match"] = t.hs2007.isin(PARTIAL).astype(int)
t[key + ["value_ratio", "tonnes_ratio", "largest_supplier_baci", "largest_supplier_imports", "differ", "codes_do_not_match"]].to_csv(site / "comparison_codes.csv", index=False)
print(len(t), "rows;", t.differ.value_counts().to_dict(), "; same largest supplier:", round(1 - other.mean(), 3))
