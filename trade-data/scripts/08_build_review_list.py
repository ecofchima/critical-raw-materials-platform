"""Step 8. Build outputs/hs_codes_to_confirm.xlsx, the code list for review.

Every kept code gets its material and a link to the page it was read from.
"""
import collections
import csv
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from config import DERIVED, INPUTS, OUT

MCS = 'https://pubs.usgs.gov/periodicals/mcs2026/mcs2026.pdf'
OFR = 'https://pubs.usgs.gov/of/2025/1047/ofr20251047.pdf'
OECD = 'https://www.oecd.org/en/topics/export-restrictions-on-critical-raw-materials'
HS = 'https://comtradeapi.un.org/files/v1/app/reference/H3.json'


SECTION = {**{c: '05' for c in ('25', '26', '27')}, **{str(c): '06' for c in range(28, 39)}, '71': '14', **{str(c): '15' for c in range(72, 84)}}


def wco(code):
    """Page of the World Customs Organization for one HS2007 code."""
    return f'https://www.wcotradetools.org/en/harmonized-system/2007/en/{SECTION[code[:2]]}{code}'


def read(path):
    return list(csv.DictReader(open(path)))


codes = read(DERIVED / 'code_comparison.csv')
rules = {(r['material'], r['hs2007']): r for r in read(INPUTS / 'added_code_rules.csv')}
why = {(r['material'], r['hs2007']): r['reason'] for r in read(INPUTS / 'code_decisions.csv')}
annex = {(r['material'], r['hs2007']): r['pdf_page'] for r in read(INPUTS / 'oecd_annex2_pages.csv')}
lists = {r['material']: r for r in read(INPUTS / 'official_lists.csv')}
thesis = collections.defaultdict(list)
for r in read(DERIVED / 'previous_mapping.csv'):
    for c in r['HSCodes'].split(','):
        thesis[c.strip()].append(r['crm_gp'])
ofr_text = open(DERIVED / 'ofr20251047.txt', encoding='utf8').read().replace('\u200b', '').split('\f')
tables = [i for i, p in enumerate(ofr_text, 1) if re.search(r'Table 2\.[13]\.', p)]
mcs, ofr = collections.defaultdict(list), collections.defaultdict(list)
for r in read(DERIVED / 'us_code_conversion.csv'):
    k = r['material'], r['hs2007']
    if r['source'] == 'MCS 2026':
        mcs[k].append((r['code'], r['pdf_page']))
    else:
        ofr[k].append((r['code'], next(i for i in tables if r['code'] in ofr_text[i - 1])))
on = lambda m: ', '.join(n for c, n in (('usgs_2025', 'USGS'), ('eu_2024', 'EU'), ('japan_2026', 'Japan'), ('korea_38', 'Korea')) if lists[m][c])

wb = Workbook()
HEAD, LINK = PatternFill('solid', fgColor='1F3864'), Font(name='Arial', size=10, color='0563C1', underline='single')
line = Border(bottom=Side(style='thin', color='D9D9D9'))


def sheet(title, heading, note, head, rows, widths, colour_col=None):
    ws = wb.create_sheet(title)
    ws['A1'], ws['A2'] = heading, note
    ws['A1'].font, ws['A2'].font = Font(name='Arial', size=14, bold=True), Font(name='Arial', size=10)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(head))
    ws['A2'].alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[2].height = 45
    for j, h in enumerate(head, 1):
        c = ws.cell(4, j, h)
        c.font, c.fill, c.alignment = Font(name='Arial', size=10, bold=True, color='FFFFFF'), HEAD, Alignment(wrap_text=True, vertical='center')
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    for i, r in enumerate(rows, 5):
        for j, x in enumerate(r, 1):
            c = ws.cell(i, j)
            c.font = Font(name='Arial', size=10)
            if isinstance(x, tuple):
                c.value, url = x
                c.hyperlink = url
                c.font = LINK
            else:
                c.value = x
            if isinstance(x, float):
                c.number_format = '#,##0.000'
            c.alignment, c.border = Alignment(wrap_text=True, vertical='top'), line
        if colour_col is not None:
            t = r[colour_col]
            colour = {'Add': 'DDEBF7', 'Keep, with a note': 'F8CBAD', 'Main results': 'E2EFDA', 'Main results, shared code': 'FFF2CC', 'Keep apart from main results': 'F8CBAD'}.get(t)
            if colour:
                ws.cell(i, colour_col + 1).fill = PatternFill('solid', fgColor=colour)
    ws.freeze_panes = 'C5'
    ws.sheet_view.showGridLines = False
    ws.auto_filter.ref = f'A4:{get_column_letter(len(head))}{4 + len(rows)}'
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 'landscape', 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    if head[-2] == 'Your answer':
        dv = DataValidation(type='list', formula1='"OK,Change,Question"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f'{get_column_letter(len(head) - 1)}5:{get_column_letter(len(head) - 1)}{4 + len(rows)}')
        for i in range(5, 5 + len(rows)):
            for j in (len(head) - 1, len(head)):
                ws.cell(i, j).fill = PatternFill('solid', fgColor='FFFFE5')
    return ws


def source_cells(k):
    a = (f'Annex 2, PDF page {annex[k]}', OECD) if k in annex else ''
    m = (f"{', '.join(c for c, _ in mcs[k])} (page {mcs[k][0][1]})", f'{MCS}#page={mcs[k][0][1]}') if mcs[k] else ''
    o = (f"{', '.join(sorted({c for c, _ in ofr[k]}))} (page {ofr[k][0][1]})", f'{OFR}#page={ofr[k][0][1]}') if ofr[k] else ''
    return a, m, o


REASON = {
    'Beryllium': 'Beryllium belongs to the alkaline-earth group in chemistry, but the HS explanatory notes send it to 8112',
    'Magnesium': 'Magnesium belongs to the alkaline-earth group in chemistry, but the HS explanatory notes send it to 8104',
    'Fluorspar': 'Heading 2529 covers feldspar, leucite, nepheline and fluorspar together, so the code sits next to the two fluorspar codes'}
DATA = {
    '280519': 'The OECD measures for this code (Brazil, Madagascar, Morocco) never name the material. Brazil names lithium.',
    '252930': 'The OECD measures for this code (Kenya, Morocco, Vietnam) never name fluorspar.'}
OWN = {'Beryllium': '811212, 811213, 811219', 'Magnesium': '810411 to 810490, 281610, 282731, 283321', 'Fluorspar': '252921, 252922'}
OLD = 'https://t4.oecd.org/trade/topics/trade-in-raw-materials/documents/methodological-note-inventory-export-restrictions-industrial-raw-materials.pdf'
review = []
for r in codes:
    if r['status'] == 'Keep, with a note':
        k = r['material'], r['hs2007']
        review.append([*k, r['description'], ('Yes, already in the 2022 edition', OLD), (f'Yes, 20 April 2026 edition, PDF page {annex[k]}', OECD), 'No. The text of the code does not name it in any version from HS1992 to HS2022.',
                       DATA[k[1]], REASON[k[0]] + ' (my inference).', OWN[k[0]], (f'WCO page for {k[1]}', wco(k[1])), float(r['value_2022_bn'])])
added = []
for r in codes:
    if r['status'] == 'Add':
        k = r['material'], r['hs2007']
        _, m, o = source_cells(k)
        added.append([*k, r['description'], rules[k]['why_added'], rules[k]['use'], rules[k]['when_to_leave_out'], ', '.join(thesis[k[1]]) or 'Not in the thesis',
                      m, o, (f'WCO page for {k[1]}', wco(k[1])), float(r['value_2022_bn']), None, None])
kept = [r for r in codes if r['status'] in ('Confirmed', 'Keep (OECD only)', 'Add', 'Keep, with a note')]
full = []
for r in kept:
    k = r['material'], r['hs2007']
    full.append([*k, r['description'], r['status'] if r['status'] in ('Add', 'Keep, with a note') else 'In your thesis', *source_cells(k), (f'WCO page for {k[1]}', wco(k[1])), r['shared_with'], on(r['material']), float(r['value_2022_bn']), None, None])
share = collections.defaultdict(list)
for r in kept:
    share[r['hs2007']].append(r)
uses = {r['material']: r for r in read(INPUTS / 'material_uses.csv')}
shared, networks = [], [h for h, v in sorted(share.items()) if len(v) > 1]
for h in networks:
    for r in share[h]:
        u = uses[r['material']]
        shared.append([h, r['description'], r['material'], r['status'] if r['status'] == 'Keep, with a note' else 'Included', u['main_uses'],
                       (f"USGS MCS 2026, page {u['mcs2026_pdf_page']}", f"{MCS}#page={u['mcs2026_pdf_page']}"), on(r['material']), float(r['value_2022_bn'])])
ws = wb.active
ws.title = 'Start here'
ws.column_dimensions['A'].width, ws.column_dimensions['B'].width, ws.column_dimensions['C'].width = 34, 12, 90
new = sum(a[6] == 'Not in the thesis' for a in added)
use = collections.Counter(a[4] for a in added)
text = [('HS codes to confirm', '', ''), ('', '', ''), ('Sheet', 'Count', 'What to check'),
        ('1 Kept with a note', len(review), 'Three pairs that the OECD lists but the HS text does not support, with the evidence. You decided to keep them.'),
        ('2 Added', len(added), f'Pairs that were missing for the material. {len(added) - new} of the codes were already in your thesis under another group, mostly iron and steel. {new} are new.'),
        ('3 All codes', len(full), 'Every code proposed for the dataset, by material, with the page it was read from.'),
        ('4 Shared codes', len(networks), 'Codes that cover more than one material. Each code is analysed as one network, with all its materials and their uses.'),
        ('', '', ''), ('How the added pairs are used', 'Pairs', ''),
        ('Main results', use['Main results'], 'Always included.'),
        ('Main results, shared code', use['Main results, shared code'], 'Always included. The code also covers other materials, so it is one network that names them all.'),
        ('Keep apart from main results', use['Keep apart from main results'], 'Stored in the dataset with a label, but not added to the main totals. They are later-stage products (fertiliser, pigment), artificial graphite, and depleted uranium.'),
        ('', '', ''), ('How to answer', '', 'In sheets 2 and 3, choose OK, Change or Question in the yellow column. Leave a row empty if you agree.'),
        ('Classification', '', 'All codes are HS2007, the same for every year from 2007 to 2024. US codes were cut to 6 digits and converted with the UN table.'),
        ('OECD page numbers', '', 'They refer to the PDF of the methodological note updated on 20 April 2026, the copy in your CRM-US-EU folder. The link opens the OECD topic page.'),
        ('HS text', '', 'The WCO publishes the Harmonized System. Each code links to its page in the 2007 edition. The code and its text are open, the detailed notes need a login.'),
        ('Trade values', '', 'World trade in 2022, USD billion, from BACI HS07 V202601.')]
for i, row in enumerate(text, 1):
    for j, x in enumerate(row, 1):
        c = ws.cell(i, j, x if x != '' else None)
        c.font = Font(name='Arial', size=14 if i == 1 else 10, bold=i in (1, 3, 9) or j == 1)
        c.alignment = Alignment(wrap_text=i > 1, vertical='top')
        if i in (3, 9):
            c.fill, c.font = HEAD, Font(name='Arial', size=10, bold=True, color='FFFFFF')
ws.sheet_view.showGridLines = False

sheet('1 Kept with a note', 'Three pairs kept as the OECD lists them', 'All three were copied correctly from the OECD. You decided on 28 December 2026 to keep them. The full evidence is in docs/OECD_PAIRS_NOTE.md in the repository.',
      ['Material', 'HS2007 code', 'Official description', 'In older OECD lists?', 'In the current OECD list?', 'Does the HS text name it?', 'Does the OECD data name it?', 'Likely reason for the pair', 'Codes that name the material', 'HS text', 'Trade 2022, USD bn'],
      review, [14, 11, 36, 20, 22, 32, 40, 46, 26, 18, 11])
sheet('2 Added', 'Pairs to add', 'A code was added only when the official text of the 6-digit code names the material or a product made of it. "Use" says whether it goes into the main totals. Filter that column to see each group.',
      ['Material', 'HS2007 code', 'Official description', 'Why added', 'Use', 'When to leave it out, and why', 'Group in your thesis', 'USGS Mineral Commodity Summaries 2026', 'USGS Open-File Report 2025-1047', 'HS text', 'Trade 2022, USD bn', 'Your answer', 'Your comment'],
      added, [16, 11, 42, 42, 18, 46, 22, 26, 26, 18, 11, 12, 30], 4)
sheet('3 All codes', 'Every code proposed for the dataset', 'Each source cell links to the document, and to the exact page for the two USGS reports. US codes are shown as USGS prints them.',
      ['Material', 'HS2007 code', 'Official description', 'Status', 'OECD Inventory, Annex 2', 'USGS Mineral Commodity Summaries 2026', 'USGS Open-File Report 2025-1047', 'HS text', 'Shared with', 'On these lists', 'Trade 2022, USD bn', 'Your answer', 'Your comment'],
      full, [20, 11, 55, 14, 20, 30, 30, 18, 24, 20, 11, 12, 30], 3)
sheet('4 Shared codes', 'Codes that cover more than one material', 'BACI cannot split these codes. Each code is one network. Every material it covers is named here with its own uses, and none is left out. The trade value belongs to the whole code, so do not add the rows together.',
      ['HS2007 code', 'Official description', 'Material', 'Status', 'Main uses', 'Source for the uses', 'On these lists', 'Trade 2022 of the whole code, USD bn'], shared, [11, 55, 24, 14, 55, 26, 24, 16], 3)
wb.save(OUT / 'hs_codes_to_confirm.xlsx')
nosource = [r[:2] for r in full if not (r[4] or r[5] or r[6])]
print(len(review), 'kept with a note,', len(added), 'added,', len(full), 'kept,', len(networks), 'shared codes; only from the HS text:', nosource)
print(dict(use), 'new codes', new)
