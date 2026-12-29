# Important missing data points

A running file. Add to it when a new gap turns up. Every country and year over 0.1 billion USD is in `outputs/missing_data_points.csv`.

**Rule:** a country that did not report is flagged and never estimated. Where BACI shows its trade, the figure is what the partner declared. Trade between two countries that both did not report is absent.

Trade is in current USD, from BACI V202601. "Evidence" says how well the reason is known. Sources are in `data/inputs/reporting_reasons.csv`.

| Country | Years without a report | Trade in this dataset, latest year (as partners declared it) | Codes to watch | Why it is missing | Evidence |
|---|---|---|---|---|---|
| Viet Nam | 2024, 2025 | 19.6 bn (2024) | Rare earth metals 280530: Viet Nam's sales are 38% of world trade in the code. Also phosphorus 280470. | No published reason found. National totals for 2024 exist. UN Comtrade got 2023 only in April 2025. | Unknown |
| Russia | 2022 to 2025 | 59.3 bn (2024) | Potash 310420 (24% of world trade in the code), palladium 711021 (23%), aluminium 760110 (14%), coking coal 270112 (12%) | Customs stopped publishing in 2022 to avoid "incorrect estimates, speculation". National publication resumed in March 2023, but UN Comtrade has nothing after 2021. | Documented to 2023, then unknown |
| DR Congo | 2007 to 2014, 2024 | 28.0 bn (2024) | Cobalt 810520 (64%), tin ore 260900 (34%), copper 740311 (22%) | 2024 was released on 24 September 2026, after this BACI release. | Documented for 2024 |
| United Arab Emirates | 2024, 2025 | 23.6 bn (2024) | Aluminium 760120 (13%), silver 710691 (9%) | The 2024 data appeared in UN Comtrade in November 2025 and disappeared within days, according to SWISSAID. No reason was given. | Partly documented |
| Mongolia | 2024, 2025 | 12.3 bn (2024) | Fluorspar 252921 (38%), coking coal 270112 (7%) | Probably late. 2023 was released in October 2025, and national data for 2025 exist. | Probable |
| Guinea | 2009 to 2012, 2017 to 2025 | 8.4 bn (2024) | Bauxite 260600 (70%) | The statistics office publishes monthly trade notes, so data exist. Why the UN does not have them is not documented. | Unknown |
| Jordan | 2024, 2025 | 3.5 bn (2024) | Phosphate rock 251010 (24%) | 2024 was released on 13 February 2026, after this BACI release. | Documented for 2024 |
| New Caledonia | 2016 to 2025 | 1.4 bn (2024) | Nickel ore 260400 and ferronickel 720260 | No published reason found. | Unknown |
| Bangladesh | 2014, 2019 to 2025 | 3.1 bn (2024) | Phosphate fertilizers 310530 and 310310, as a buyer | No published reason found. | Unknown |
| Belarus | 2022 to 2025 | 1.3 bn (2024) | Potash 310420 | Customs suspended its trade statistics service in 2022. The statistics office already withheld fertilizers. | Partly documented |
| Taiwan | 2025 | Reported to 2024 as "Other Asia, nes" (code 490) | Printed circuits 853400 | Not named as a reporter in UN statistics. The 2025 data are later than usual, for unknown reasons. | Documented, except the 2025 delay |
| Morocco | 2025 | Reported to 2024 | Phosphates | Probably late. 2024 was released in December 2025. | Probable |

## Why these gaps may matter later

These are questions for the analysis, not findings.

- **They sit at bottlenecks.** Several silent countries hold a large share of one step: Guinea in bauxite, DR Congo in cobalt, Viet Nam in rare earth metals. The trade that is hardest to verify is also the trade the study cares about.
- **Trade among silent countries disappears.** A sale from Russia to Belarus or to Viet Nam in 2024 appears in neither source. Networks will show fewer links around them than exist.
- **Two very different kinds of silence.** Russia chose to stop publishing during sanctions. DR Congo and Jordan were only late. Treat them separately.
- **2024 looks weaker than it is.** 16.5% of the 2024 value rests on one country's report, against 8% in 2022 and 2023 and under 3% before. Part of any drop in 2024 may be missing reports.

## Next check

The next yearly BACI release, usually in January, should pick up the 2024 reports that came late and add 2025. Run steps 9 to 18 again and compare.
