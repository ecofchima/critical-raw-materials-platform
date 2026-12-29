# How to contribute

Everybody can comment, correct and add. You do not need to write code.

## Comment or ask

- **A question or an idea:** open a *Discussion*.
- **A mistake or a missing source:** open an *Issue* and choose a form. A public link that supports the correction is the most useful part.
- **On the site:** create an account and write under any page.

## Change something yourself

1. Press *Fork*, change the file, and open a *Pull request*. GitHub also lets you edit a small file in the browser with the pencil.
2. Change the inputs or the programs, not the results. Files in `site/data`, `inputs/from_study`, `trade-data/outputs` and `trade-data/data/final` are written by programs.
3. Say what changed, why, and from which source.

| To change | Edit |
|---|---|
| Text about a material | `inputs/material_profiles.txt`, with the source page |
| What is inside a product, or how it is made | `inputs/technology_parts.csv` and `inputs/technology_steps.csv` |
| A word in the glossary | `inputs/glossary.csv` |
| Chains, elasticities, past events | `study/inputs/` |
| HS codes, official lists, cargoes counted twice | `trade-data/data/inputs/`. See `docs/CONTRIBUTING-TRADE-DATA.md` |
| The pages and the charts | `site/js/` and `site/css/` |
| The log in and its emails | `server/api/`, tested with `checks/check_login.js` |

## Rules

- Every number has a source that others can open, or a calculation that can be repeated.
- Missing data are marked as missing. Never estimate them.
- BACI is the trade data of the platform. Where another source says something else, mark the difference and link both. Do not correct BACI with it.
- Laws are kept apart from plans, and scenarios are called scenarios.
- Neutral wording. No judgement of a country.
- **Never commit** a password, a key, `config.php` or records downloaded from UN Comtrade.

The maintainer reviews each pull request. By contributing you agree that programs are shared under MIT, and text and tables under CC BY 4.0. Please be kind: discuss the source, not the person.
