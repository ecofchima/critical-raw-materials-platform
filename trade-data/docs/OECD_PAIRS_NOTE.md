# Three OECD pairs kept with a note

**Decision, 28 December 2026:** the author keeps the three pairs as the OECD lists them. The HS text does not support them, so they carry the status "Keep, with a note", and results for these materials should say so.

| Pair | HS2007 text of the code |
|---|---|
| Beryllium, 280519 | Alkali or alkaline-earth metals: other than sodium and calcium |
| Magnesium, 280519 | The same code |
| Fluorspar, 252930 | Leucite; nepheline and nepheline syenite |

## Where they came from

The three pairs were in the OECD code list, and the earlier mapping copied them correctly.

| Document | 280519, beryllium | 280519, magnesium | 252930, fluorspar |
|---|---|---|---|
| [OECD methodological note, 2022 edition](https://t4.oecd.org/trade/topics/trade-in-raw-materials/documents/methodological-note-inventory-export-restrictions-industrial-raw-materials.pdf) | Listed | Listed | Listed |
| OECD Trade Policy Paper 269 (April 2023) | Listed, PDF page 61 | Listed, PDF page 68 | Listed, PDF page 62 |
| OECD methodological note, 20 April 2026 | Listed, PDF page 40 | Listed, PDF page 48 | Listed, PDF page 42 |

None of these documents gives a reason for the pairs. The 2022 edition was read through a web reader, the others from the PDF files.

**Another HS version does not explain them.** The UN lists for HS1992 to HS2022 were compared. 252930 has the same text in all seven. 280519 never names beryllium or magnesium. In HS1992 and HS1996 it was "Alkali metals: other", and strontium and barium had their own code, 280522.

## Does the OECD data support the link?

The OECD measures file (editions 2024 and 2025) was searched for both codes.

- **280519:** measures by Brazil, Madagascar and Morocco. Only Brazil's names a product, and it is "lithium and its compounds". None names beryllium or magnesium.
- **252930:** measures by Kenya, Morocco and Vietnam. None names fluorspar. Vietnam's entries cite heading 25.29 or code 25293000.

## Likely explanation (an inference, not stated by the OECD)

- **280519:** in chemistry, beryllium and magnesium belong to the alkaline-earth group. In the HS they do not. The explanatory notes to heading 28.05 cover only calcium, strontium and barium, and send magnesium to 8104 and beryllium to 8112. The official notes are behind a login at the WCO. They were read in a [Russian version](https://www.tks.ru/db/tnved/prim/c2805/) on a private customs site, so check them against the official text.
- **252930:** heading 2529 covers four minerals together: feldspar, leucite, nepheline (with nepheline syenite) and fluorspar. The code was probably filed with fluorspar because it sits in the same heading. Fluorspar has its own two codes, 252921 and 252922.

## Effect on the earlier data

- Trade in 280519 was $0.33 billion in 2022, and 252930 was $0.19 billion.
- In `oecd_restrictions.csv`, Brazil's lithium licence appears as a beryllium restriction because of this pair.

## Options considered

1. **Take the three pairs out.** 280519 stays under strontium. The explanatory notes also place lithium, rubidium, caesium, potassium and barium metal in it, so the network for this code should name the critical ones.
2. **Keep them for full consistency with the OECD list**, with a note that the HS text does not support them. **Chosen.**
3. **Ask the OECD** (the contact address is on the first page of its methodological note) and decide after the answer.
