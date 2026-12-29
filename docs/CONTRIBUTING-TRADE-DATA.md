# How to contribute

Corrections, questions and new sources are welcome. You do not need to write code.

## Comment or report a mistake

Open an issue and say:

- which HS code, material, country or year it is about
- what you think is wrong
- a link to a public source that supports it

## Propose a change

1. Fork the repository and make your change in a branch.
2. Change the inputs or the scripts, not the results. Files in `outputs` and `data/final` are made by the scripts.
3. Run the steps you changed, and the ones after them. `README.md` lists all steps.
4. Add an entry to `docs/DATASET_LOG.md`: what changed, the source, the check and its result.
5. Open a pull request and explain why.

| To change | Edit |
|---|---|
| A code added to or kept with a material | `data/inputs/code_decisions.csv` and `added_code_rules.csv` |
| Which list a material is on | `data/inputs/official_lists.csv` |
| A flow counted twice | `data/inputs/flow_adjustments.csv` |
| Why a country did not report | `data/inputs/reporting_reasons.csv` |
| A source file | `data/inputs/sources.csv`, with its link and SHA-256 |

## Rules

- **Sources:** every code and number needs a public source that others can open.
- **Classification:** where sources disagree on the material of a code, the OECD classification comes first.
- **Main data:** BACI is the main dataset. Differences with other sources are listed in `docs/DISCREPANCIES.md`, not corrected in the data.
- **Missing data:** flag it. Never estimate it.
- **Decisions:** `docs/DECISIONS.md` holds the choices behind the dataset. To question one, open an issue first.
- **Never commit** keys, passwords or UN Comtrade records. `.gitignore` covers the usual files. Check with `git status` before you commit.

By contributing you agree that your scripts are shared under MIT, and your text and tables under CC BY 4.0.
