# Dataset log

One entry per step, in order. Each new step is added here when it is done, with its input, script, output, checks and result.

## Done

### 1. Set the scope (27 December 2026)
- **Goal:** follow the earlier thesis procedure, but cover the USGS list as well as the EU list, and take in Japan and Korea.
- **USGS list:** Final 2025 List of Critical Minerals (90 FR 50494, 7 November 2025), 60 minerals. No separate 2026 list was found. Mineral Commodity Summaries 2026 reprints the 2025 list.
- **Grouping:** rare earths are one group and platinum metals are one group, so the 60 minerals become 41 groups. The EU list becomes 31 groups. All lists together give 47.
- **File:** `data/inputs/official_lists.csv`, entered by hand from the official texts listed in the workbook, sheet Sources.
- **Limit:** the EUR-Lex annex text was cut off when opened. The EU list was confirmed with the EIT RawMaterials copy and the EU Council page.

### 2. Download the sources (27 December 2026)
- **Script:** `00_download.py`. Links, dates and checksums are in `data/inputs/sources.csv`.
- **Note:** `hts_8500.json` was downloaded again on 28 December with a wider range. No result changed.

### 3. Read the USGS trade codes
- **Script:** `01_extract_usgs_codes.py`. **Result:** 465 tariff rows in Mineral Commodity Summaries 2026 and 718 rows in Open-File Report 2025-1047 v2.0, critical and non-critical commodities together.
- **Limit:** USGS gives no trade code for uranium or metallurgical coal.

### 4. Check the earlier mapping
- **Script:** `02_check_previous_mapping.py`. **Output:** `outputs/previous_mapping_checks.csv`.
- **Result:** 66 groups, 555 pairs, 489 distinct codes. All codes are valid in HS2007 and all pairs match OECD Annex 2 (methodological note updated 20 April 2026). 47 codes sit under more than one material. 15 codes no longer exist in HS2022.

### 5. Total BACI by code and year
- **Script:** `03_baci_totals.py`. **Source:** BACI HS07, release V202601, 2007 to 2024.

### 6. Convert the USGS codes and compare
- **Script:** `04_compare_codes.py`.
- **Method:** cut each US code to 6 digits (HS2022), convert it to HS2007 with the UN table, then compare it with the earlier mapping. One conversion is changed by hand (285390), with the reason in `hs_conversion_overrides.csv`.
- **Rule:** a USGS code is added only if the official text of the 6-digit code names the material. A code where the material is only part of a mixed heading is marked "Residual, do not use".
- **Result:** 405 pairs. 162 confirmed, 110 kept from OECD only, 43 to add, 87 residual, 3 kept with a note.
- **Judgement:** the 43 additions and 3 pairs with a note were set by reading each code's text. They are listed one by one in `data/inputs/code_decisions.csv`, so anyone can review them.

### 7. Test BACI against UN Comtrade
- **Script:** `05_comtrade_cobalt_test.py`. **Output:** `outputs/comtrade_cobalt_test.csv`.
- **Result:** for cobalt from DR Congo to China, DR Congo declares code 282200 and China declares 810520. BACI keeps both in 2020, 2021 and 2023, so the same cargo is very likely counted twice.
- **Limit:** one route and two codes only. The full comparison is planned below.

### 8. Check the earlier dataset
- **Script:** `07_check_previous_dataset.py`. **Output:** `outputs/previous_dataset_check.csv`.
- **Result:** 2023 and 2024 came from HS2022 files. In each of those years, 16 of 252 codes do not exist in HS2007. Even in 2007 to 2022, 15 to 25 codes a year differ by more than 10% between BACI releases V202401b and V202601.

### 9. Repeat everything from a clean copy (28 December 2026)
- `run_all.sh` ran in an empty copy of this folder with new downloads. The BACI file was reused after its checksum matched.
- The counts and every status matched the first run. The only changes were extra USGS references for chromium ore, and an empty "shared with" column for codes that are not used.

### 10. Prepare the codes for confirmation (28 December 2026)
- **Script:** `08_build_review_list.py`. **Output:** `outputs/hs_codes_to_confirm.xlsx`.
- **Result:** 318 pairs, each with a link to its source. 314 come from the OECD annex or a USGS report. The four uranium codes come from the Harmonized System itself, 2007 edition, published by the World Customs Organization. Its page for each code is linked.
- **Added pairs:** 20 of the 43 codes were already in the thesis under another group, mostly iron and steel. 23 are new. 30 go into the main results, 4 use a code shared with other materials, and 9 are kept apart. The rule for each is in `data/inputs/added_code_rules.csv`.
- **Correction:** the OECD note was first labelled 2025, after its file name. The document itself says 20 April 2026. The codes are the same.

### 11. Trace the three questioned pairs (28 December 2026)
- **Question:** where 280519 under beryllium and magnesium, and 252930 under fluorspar, came from.
- **Checked:** the OECD note of 2022 and of April 2026, OECD Trade Policy Paper 269 (2023), the OECD measures file (2024 and 2025 editions), the UN code lists for HS1992 to HS2022, and WCO pages.
- **Result:** the OECD lists the pairs in every edition checked. No HS version and no OECD measure supports them. Details in `docs/OECD_PAIRS_NOTE.md`. **Decision:** the author keeps the pairs as the OECD lists them, with a note.

### 12. Treat shared codes as one network (28 December 2026)
- **Rule:** see D4. **Input:** `data/inputs/material_uses.csv`, main uses summarised from Mineral Commodity Summaries 2026 with the page of each. **Output:** sheet 4 of the review workbook.

### 13. Extract the trade flows (28 December 2026)
- **Script:** `09_extract_flows.py`. **Source:** BACI HS07, release V202601. Nothing is changed.
- **Result:** 4,647,418 flows, 293 codes, 229 countries and territories, 15.40 trillion USD over 2007 to 2024. Running it a second time gave identical rows.

### 14. Check for data mistakes (28 December 2026)
- **Script:** `10_quality_checks.py`. **Output:** `outputs/quality_*.csv`.
- **Clean:** no repeated flows, no zero or missing values, no flows from a country to itself, no country code without a name. Code totals match step 5 exactly.
- **Country codes:** Sudan has two codes (736 to 2011, 729 from 2012) under one ISO3. Code 490, "Other Asia, nes", is mainly Taiwan and has the ISO3 value S19.
- **Quantities:** missing for 2.38% of flows (0.26% of value). Flows with an unusual value per tonne are flagged, none is removed. See step 18 for the rule, which replaced the first one.
- **Jumps:** 12 one-year jumps or drops in code totals are listed for reading. The one in 282200 comes from the cobalt problem of step 7. The others are not explained yet.
- **Code 252810** has trade in only 14 of the 18 years.

### 15. Build the dataset (28 December 2026)
- **Script:** `14_build_dataset.py`. **Output:** `data/final`, `outputs/dataset_by_year.csv`, `outputs/dataset_by_material.csv`.
- **Layers:** OECD (275 pairs) and Added (43 pairs). Networks are given for both versions: 45 with OECD pairs only, 54 with the added ones.
- **Adjustment:** six cobalt flows from DR Congo to China count as zero in the adjusted columns, 8.44 billion USD in total (2016 to 2018, 2020, 2021 and 2023). The first version had only the last three, 6.12 billion. Step 22 found the others. The BACI figures stay beside them.
- **Check:** flows and total value equal step 13. The script stops if they do not.

### 16. Check the most recent years (28 December 2026)
- **Script:** `15_recent_years.py`. **Output:** `outputs/reporting_by_country_year.csv`, `outputs/recent_missing_countries.csv`, `outputs/recent_months_reported.csv`.
- **BACI:** V202601, updated on 30 January 2026, is the release on the CEPII page. It ends in 2024.
- **UN Comtrade:** 132 countries have reported 2025. They took part in flows worth 90.3% of the 2024 trade in this dataset, counting each flow on both sides. Russia, Taiwan (Other Asia, nes), the United Arab Emirates, Viet Nam and Morocco are the largest that have not. For 2026 there are only monthly reports: 88 countries for January, 53 for September.
- **Rule (provisional):** 2025 stays a separate, preliminary series of reported country totals. It is not reconciled as BACI is, so it is not joined to it.
- **Limit:** what has been reported is as of the day of the run. BACI V202601 used what was available before its release.

### 17. Check three codes for later production stages (28 December 2026)
- **Codes:** 380110 artificial graphite, 850511 permanent magnets of metal, 853400 printed circuits. They are additions of this study. No critical materials list names them as such, although USGS links 380110 to graphite.
- **Script:** `16_study_codes_coverage.py`. **Output:** `data/final/study_codes_flows.csv.gz` and `outputs/study_codes_*.csv`. Result and notes: `docs/STUDY_CODES_COVERAGE.md`.
- **Correction (same day):** a first note said 850511 includes ceramic magnets, because the US schedule lists them there. The HS text limits the code to metal, and a US Customs ruling places ceramic magnets in 850519. The note now says so.

### 18. Redo the quantity check (28 December 2026)
- **Why:** the first check compared each flow with the plain median price. Many tiny, expensive shipments pulled that median up, so ordinary low-grade ore looked wrong. It reported 173 code-years.
- **New rule:** the usual price is the value-weighted median of the code and year. A flow over 20 times away from it is compared with the same exporter and the same importer in other years. The rule is written at the top of `10_quality_checks.py`.
- **Result:** in 108 code-years one flow marked "likely error" is over half of all tonnes, for example titanium ore from Mozambique to Finland in 2014 at 0.30 USD a tonne. In 35 more the low price repeats in other years and may be real. In 5 there is nothing to compare with. "Likely error" flows are 0.6% of value.
- **Limit:** a mistake repeated every year looks like a normal price. A few "likely errors" may be real.

### 19. Mark which countries reported (28 December 2026)
- **Script:** `15_recent_years.py` and `14_build_dataset.py`. **Output:** column `countries_reporting`, `outputs/dataset_reporting_by_year.csv`.
- **Method:** a country counts as reporting if its data for that year were in UN Comtrade by 22 January 2026, when BACI V202601 was last updated. A later release date is ignored if BACI holds trade between that country and countries that never reported, because only that country can be the source. **Check:** after this, no flow is left without a reporting country.
- **Result:** flows known from one side only are under 3% of value in every year to 2021, 8% in 2022 and 2023, and 16.5% in 2024.
- **Limit:** the mark is per country and year. A country that reported may still have left out a single flow.

### 20. Record important missing data (28 December 2026)
- **Script:** `18_missing_data.py`. **Input:** `data/inputs/reporting_reasons.csv`, with sources. **Output:** `outputs/missing_data_points.csv` and `docs/MISSING_DATA.md`.

### 21. Preliminary 2025 series (28 December 2026)
- **Script:** `17_preliminary_year.py`. **Output:** `data/final/preliminary_2025.csv` (not committed), `outputs/preliminary_2025_change.csv`.
- **Result:** reported imports and exports of 132 countries. For the 25 large countries that reported both years, reported imports of these codes rose from 852 to 935 billion USD.

### 22. Compare BACI with UN Comtrade (28 December 2026)
- **Scripts:** `11_comtrade_download.py`, `12_compare_comtrade.py`, `13_same_cargo_two_codes.py`. **Output:** `outputs/comtrade_*.csv`, `outputs/imports_baci_vs_reported.csv`, `outputs/same_cargo_candidates.csv`.
- **Scope:** totals of 26 countries (the 24 largest traders, DR Congo and Zambia), every code, 2007 to 2024. They are country totals, not flows between pairs of countries. 11 country-years have no reports.
- **Values:** BACI imports are between 0.98 and 1.07 times the reported imports in every year, and about 85% to 94% of reported value has a BACI figure within 25%. Exports fit less well: 1.03 to 1.12 times, with 64% to 82% within 25%.
- **Tonnes:** BACI is 1.05 to 1.17 times the reported import tonnes.
- **Where they differ:** the Netherlands and Switzerland, where BACI shows about 1.8 times the imports they report. This fits transit trade that partners record as sold to them, but it was not proven. Some countries do not publish certain codes: UN Comtrade then holds the value only at a broader level, which BACI cannot use.
- **Same cargo under two codes:** the search covered the 198 cases where BACI has over 0.3 billion USD of imports that the importer hardly reports. It found 22 candidates.
  - **DR Congo to China, cobalt:** 2018 is a new case. A direct check of each year with both countries' reports then showed 2016 and 2017 as well. The search itself misses 2020, because the tonnes differ too much. These years are now in the adjusted columns.
  - **19 others, 11.2 billion USD:** checked in step 23.

### 23. Check the double-count candidates with both reports (28 December 2026)
- **Script:** `22_check_double_counts.py`. **Output:** `outputs/double_count_checks.csv`.
- **Test:** the exporter reports the cargo under one code only, the importer under another code only, and BACI holds both.
- **Result:** 15 of the 19 cases pass, 9.0 billion USD: Canada to the United Kingdom nickel (2011, 2013 to 2016), Namibia and Niger uranium (2010, 2011, 2017, 2019, 2024), Malaysia to China copper (2018, 2022, 2023), Zambia to China copper (2014), Australia to Malaysia nickel (2013). They are now in the adjusted columns, which leave out 17.5 billion USD in 21 flows. In the other 4 cases the exporter reports both codes, so nothing was changed.
- **Limit:** the search looked only at large cases and one exporter per case. Smaller double counts will remain in BACI.

### 24. Build the version from importer reports (28 December 2026)
- **Scripts:** `19_imports_download.py`, `20_imports_version.py`. **Output:** `data/final/imports_flows.parquet`, `data/final/crm_dataset_imports_hs07.csv.gz`, `outputs/imports_version_checks.csv`.
- **Source:** UN Comtrade, annual imports by partner, downloaded on 28 December 2026 with a free key. The key is not in any file. The service allows 500 requests a day and 100,000 rows an answer. The whole download takes under 250 requests.
- **Result:** 3,610,876 flows, 293 codes, 198 importers, 228 exporters, 14.47 trillion USD, 2007 to 2024. No repeated rows.
- **Nothing filled in:** an importer that did not report has no rows. Exporter reports are never used.
- **HS versions:** codes reported in HS2012, HS2017 or HS2022 are added up to HS2007 only where the match is exact. 252810, 252890, 283539 and 284210 are empty for importers that report in HS2012 or later. 711230, 711292, 711299 and 810890 are also empty for those that report in HS2022. In BACI the eight codes are worth 29 to 47 billion USD a year from 2020.
- **Older HS versions:** a few importers still report in HS1996 or HS2002. Their codes are used under the same number, without a check.
- **Left out:** partners that are not a country (0.2% to 1.0% of value a year), goods a country reports as coming from itself (0.1% to 0.3%), and totals for the European Union and ASEAN.
- **Values:** as the importer reports them, usually with freight and insurance. Some countries report without.
- **Tonnes:** missing for 0.9% of value. The UN estimated the weight for 3% to 23% of value a year. The column `weight_estimated` marks them. The quantity flags follow the same rule as for BACI.

### 25. Compare the two versions (28 December 2026)
- **Script:** `21_compare_versions.py`. **Output:** `outputs/versions_*.csv`.
- **Value:** for the same importers, reported imports are 92% to 99% of BACI in each year. 85% to 94% of the imported value has a BACI figure within 25%. By code and year, 82% of totals are within 25%, and 4% differ by more than double or half.
- **Tonnes:** reported imports are 91% to 98% of BACI. 90% of code-year totals are within 25%.
- **Only in BACI:** 4% to 8% of BACI value each year is a flow that the importer did not report. The two reasons found are cargo under two codes and transit countries.
- **Transit:** importers report far less than BACI in the Netherlands (57%), Switzerland (56%), Belgium (81%), Mozambique (24%) and Singapore (79%). This fits goods sold to or shipped through them. China reports 5% more.
- **Largest supplier:** the same country in both versions in 83% of code-years, which hold 92% of trade value. The clearest change is cobalt oxides (282200): DR Congo with 88% of 2023 trade in unadjusted BACI, Finland with 31% in the import version.

### 26. Keep BACI as the main version and list the discrepancies (28 December 2026)
- **Decision:** D10. **Script:** `23_discrepancies.py`. **Output:** `outputs/discrepancies.csv` (14,481 rows), `outputs/discrepancies_by_material.csv`. Explained in `docs/DISCREPANCIES.md`.
- **Publishing:** only ratios, classes and aggregates of UN Comtrade data are kept. `comtrade_large_differences.csv` no longer shows the size of the difference, because the reported record could be worked out from it.
- **Limit:** the likely reasons are simple rules. 9,286 cases have no explanation yet.

## Related work

`study-design-figures/` holds the preliminary trade tables and figures of the study design, with its own README. It is a separate check that uses the same BACI file. `run_all.sh` does not run it.

## Planned, not done

- Add OECD export restrictions, with one row per exporter, code and year before joining.
- Add trade agreement status. Other gravity variables are left out for now, because the study design works with network analysis only.
- Compute network centrality.
- Possibly add a processing-stage label to each HS code, if the bottleneck study needs it.
