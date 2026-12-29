# Licence for data and documentation

- **Scripts:** MIT, see `LICENSE`.
- **Documentation and the tables made in this project:** [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0).
- **Material from other publishers:** keeps its own terms, listed here. The two licences above do not cover it.

| Source | Terms | What it means here |
|---|---|---|
| BACI (CEPII) | [Etalab Open Licence 2.0](https://www.data.gouv.fr/pages/legal/licences/etalab-2.0), as stated on the [BACI page](https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html) | Reuse is allowed if the source is named. The licence says it is compatible with CC BY. Cite Gaulier and Zignago (2010) and the release. |
| USGS reports | [US public domain](https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted), except items marked as copyrighted | Free to reuse. Credit the U.S. Geological Survey. |
| OECD Inventory | The 2026 report states CC BY 4.0. No licence statement was found on the methodological note that holds the code list. | Cite the OECD. The PDF is not stored here. |
| UN Comtrade | [Own terms](https://comtrade.un.org/licenseagreement.html). Copying and redistribution need permission. A [UN help page](https://comtradewiki.azurewebsites.net/?p=893) allows limited data in a few tables. | Only ratios, classes, sums over many countries and one table of 26 checked cases are stored, see `docs/DISCREPANCIES.md`. The import version in `data/final` is not included, and `.gitignore` keeps it out. Do not commit raw Comtrade downloads. Do not publish the records. |
| UN and US code lists | Downloaded by the scripts, not stored | No terms were checked, because nothing is republished as a file. |

This is a reading of public terms, not legal advice.
