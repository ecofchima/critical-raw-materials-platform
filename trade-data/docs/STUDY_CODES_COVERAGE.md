# Coverage of 380110, 850511 and 853400

Checked on 28 December 2026 with BACI HS07 V202601 and the UN Comtrade list of who has reported each year.

**Result:** all three codes can be traced from 2007 to 2024 in one classification. The definition limits matter more than the missing years.

## Why these codes are included

They are additions of this study. No critical materials list assigns them, except that USGS links 380110 to graphite. The author confirmed them on 28 December 2026.

| Code | Assigned to | Stage | Why |
|---|---|---|---|
| 380110 | Graphite | Processed | Artificial graphite replaces natural graphite in battery anodes, so natural graphite alone would miss part of the supply. |
| 850511 | Rare earths | Component | Rare earth magnets are inside this code. It is the closest 6-digit code to that stage. |
| 853400 | Copper | Component | Printed circuits are made with copper foil and are the step before electronics. |

## Coverage

| Code | World trade 2007 | World trade 2024 | Share of trade where both countries reported, lowest year from 2007 to 2023 | Same, 2024 |
|---|---|---|---|---|
| 380110 Artificial graphite | 0.81 bn USD | 2.35 bn USD | 99.4% (2022) | 97.1% |
| 850511 Permanent magnets of metal | 1.92 bn USD | 4.99 bn USD | 99.0% (2022) | 85.2% |
| 853400 Printed circuits | 34.20 bn USD | 52.98 bn USD | 99.7% (2022) | 87.0% |

- The gap in 2024 comes from countries that have not reported that year, almost entirely Viet Nam (6.7 bn USD of printed circuits, 0.7 bn of magnets). Russia has not reported since 2022. BACI still shows their trade, but only as their partners reported it. Trade between two countries that both did not report is invisible.
- Over all years, trade known only from partners is small: 0.1 of 56 bn USD for 380110, 0.9 of 136 bn for 850511 and 7.4 of 1,584 bn for 853400. These sums count each flow once for the exporter and once for the importer.
- "No trade" in a year when the country did not report is not proof of zero trade. `outputs/study_codes_by_country_year.csv` separates the two cases, and `outputs/study_codes_gaps.csv` lists the years for each country.

## Definitions

- **All three:** the code exists in every HS version from 1988/92 to 2022. The UN tables from HS2012 and HS2017 to HS2007 give a one-to-one match.
- **HS2022 change:** electrical and electronic waste moved to the new heading 8549, and the UN table links parts of it to 850511 and 853400. Waste is therefore missing from these two codes for countries reporting in HS2022.
- **380110:** covers every artificial graphite. It does not separate battery anode material from electrode or brush material. Finished electrodes are in 8545, not here.
- **850511:** the HS text says "of metal", so it covers neodymium-iron-boron, samarium-cobalt, alnico and other metal magnets together. It does not separate rare-earth magnets. The US schedule separates them, but only at national level. Ceramic (ferrite) magnets are not metal and belong in 850519.
  - **Reporting problem:** the current US schedule still prints a line "Ceramic" (8505.11.00.30) under "Of metal", and USGS Open-File Report 2025-1047 uses it for strontium ferrite magnets. US Customs ruling [H328977](https://www.customsmobile.com/rulings/docview?doc_id=H328977) says ferrite is not a metal, places these magnets in 8505.19, and revokes four earlier rulings that had put them in 8505.11. US figures for 850511 may therefore contain some ceramic magnets. The amount was not measured.
- **853400:** covers all printed circuits. It names no critical material.

## Suggested limits

1. Use 2007 to 2023 for main results on 850511 and 853400, and show 2024 as preliminary.
2. Leave out country-years marked "no trade, country did not report" instead of reading them as zero.
3. Call 850511 "metal permanent magnets", and use national codes if the question is about rare-earth magnets.
