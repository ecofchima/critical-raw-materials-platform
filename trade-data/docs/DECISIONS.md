# Decisions

| No. | Question | Status | Proposal and reason |
|---|---|---|---|
| D1 | Which BACI release and classification? | HS2007 for every year: decided on 28 December 2026. Release: provisional | Release V202601 for all years, 2007 to 2024. The earlier dataset mixes HS07 V202401b (to 2022) with HS22 V202601 (2023 and 2024), which creates false jumps. |
| D2 | Which HS codes, and which source wins? | Decided on 28 December 2026 | The OECD classification always comes first: its 275 pairs are the base (three with a note, see D9). The 43 pairs added from USGS are a separate layer, so the OECD-only version comes from the same files. In that layer 30 go into the main results, 4 use shared codes (see D4) and 9 are kept apart. |
| D3 | How to count cargo that BACI holds under two codes? | Provisional | The BACI flows stay as they are. A second column counts the exporter's code as zero in 21 flows where the exporter reports only that code and the importer only another: DR Congo to China cobalt (282200, six years) and 15 others. The list with reasons is in `data/inputs/flow_adjustments.csv`. |
| D4 | How to treat codes that cover several materials, such as gallium and hafnium? | Decided on 28 December 2026 | Each shared code is one network. It names every material it covers, with notes on their different uses, and leaves none out. Materials with their own codes keep their own networks. |
| D5 | Which edition of the USGS list? | Provisional | Final 2025 list, because no 2026 list was found. |
| D6 | Use the BACI HS2012 or HS2017 series as well? | Decided on 28 December 2026: no | One classification is kept for the whole study. Mixing series could double count or misstate earlier years. |
| D7 | Which gravity variables? | Decided in the study design review, 28 December 2026 | Trade agreement status only, because the study uses network analysis for now. |
| D8 | Which licence? | Decided on 28 December 2026 | MIT for scripts, CC BY 4.0 for documentation and derived tables. Other publishers keep their terms. |
| D9 | Keep 280519 under beryllium and magnesium, and 252930 under fluorspar? | Decided on 28 December 2026: yes | They stay as the OECD lists them, with a note that the HS text does not support them. Evidence is in `OECD_PAIRS_NOTE.md`. |
| D10 | Use BACI or importer reports as the main version? | Decided on 28 December 2026: BACI | BACI is the dataset of the study. UN Comtrade is only a comparison. Differences are shown as discrepancies, with links and the method to repeat the check, and the reader decides. Nothing in BACI is replaced. The WTO and UNCTAD guide (2016, page 33) and the USITC gravity database prefer import reports, so the comparison uses them. BACI itself combines importer and exporter reports (CEPII Working Paper 2010-23). |
| D11 | What to do when a country did not report? | Decided on 28 December 2026 | Flag it and never fill it in. `countries_reporting` marks flows that rest on one country. BACI itself uses the partner's report in that case, and those flows stay as BACI has them. |
| D12 | Which years for 850511 and 853400? | Decided on 28 December 2026, as read from the author's "ok, keep them" | 2007 to 2023 for the main results, 2024 as preliminary. |
| D13 | Add a price column? | Decided on 28 December 2026: no | Value and tonnes are enough. Value per tonne is used only inside the quality check. |

When a decision is taken, change its status and add the date and the reason.
