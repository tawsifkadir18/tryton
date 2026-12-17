#!/usr/bin/env python3
"""Generate 09_RFQ_COMPLIANCE_MATRIX.xlsx and a markdown summary from
rfq_requirements.py and evidence/verification_results.json."""
import json
import os
import sys
from collections import Counter, OrderedDict

from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rfq_requirements as rq  # noqa: E402

DOCS = os.path.dirname(HERE)
CLS = OrderedDict([('C', 'Compliant'), ('CF', 'Configurable'),
        ('CD', 'Custom Development'), ('TP', 'Third-Party Integration'),
        ('NA', 'Not Available'),
        ('SV', 'Service / Commercial (not a software feature)')])
CUR = {'D': 'Demonstrated in local demo', 'W': 'Demo workaround only',
    'P': 'Partially implemented', 'N': 'Not implemented',
    'X': 'Not applicable'}
VER = {'R': 'Verified - runtime test', 'S': 'Verified - source review',
    'U': 'Unverified', 'X': 'Not applicable'}
RISK = {'C': 'Low: standard, upgrade-safe',
    'CF': 'Configuration error; needs training and documented settings',
    'CD': 'Scope/estimate risk; custom code to maintain across upgrades',
    'TP': 'Dependency on external provider, cost and data processing terms',
    'NA': 'Requirement cannot be met', 'SV': 'Vendor capacity/evidence'}
FILL = {'C': 'C6EFCE', 'CF': 'DDEBF7', 'CD': 'FFEB9C', 'TP': 'FCE4D6',
    'NA': 'FFC7CE', 'SV': 'EDEDED'}
HDR = PatternFill('solid', fgColor='1F3864')
WRAP = Alignment(wrap_text=True, vertical='top')


def rows():
    out = []
    counters = Counter()
    for r in rq.ROWS:
        sec = r['sec']
        counters[sec] += 1
        rid = f'RFQ-{sec}-{counters[sec]:02d}'
        page = rq.PAGES.get(sec, rq.PAGES.get(sec.split('.')[0], ''))
        dep = ', '.join(x for x in (r['dep'],) if x)
        if r['dep'] and r['dep'] in rq.CM:
            dep = f"{r['dep']} ({rq.CM[r['dep']].split(' - ')[0]})"
        runtime = (f"Test {r['test']} in evidence/verification_results.json"
            if r['test'] and r['test'][0] == 'T' else
            ('Demo dataset ecass_demo (scripts/build_ngo_demo*.py)'
                if r['test'] else '-'))
        src = r['module'] if r['module'] not in ('-', '') else '-'
        accept = ('Vendor provides documentary evidence accepted by E-CASS'
            if r['cls'] == 'SV' else
            f"UAT script shows: {r['text'][:90]}; posted data reconciles; "
            "control cannot be bypassed via API")
        out.append([rid, sec, page, r['text'], r['mand'], r['module'],
                CLS[r['cls']], CUR[r['cur']], VER[r['ver']],
                f'Source: modules/{src}' if src != '-' else '-', runtime,
                r['exist'], r['missing'], r['solution'], r['pd'], r['prio'],
                dep or '-', RISK[r['cls']], accept, r['cls'], r['cur'],
                r['ver']])
    return out


HEAD = ['Req ID', 'RFQ section', 'Page', 'Requirement', 'Mandatory / '
    'Preferred', 'Tryton module(s)', 'Classification (RFQ)',
    'Current local status', 'Verification status', 'Source / doc evidence',
    'Running-application evidence', 'Existing functionality',
    'Missing functionality', 'Recommended solution',
    'Indicative effort (person-days)', 'Priority', 'Dependencies', 'Risks',
    'Acceptance criteria', 'cls', 'cur', 'ver']
WIDTH = [13, 7, 5, 48, 11, 24, 18, 20, 20, 24, 26, 36, 36, 30, 10, 9, 18,
    26, 40, 5, 5, 5]


def stats(data):
    sw = [d for d in data if d[19] != 'SV']
    def pct(n, d):
        return round(100.0 * n / d, 1) if d else 0
    res = {}
    for label, subset in (('All software requirements', sw),
            ('Mandatory software requirements',
                [d for d in sw if d[4] == 'Mandatory'])):
        n = len(subset)
        c = Counter(d[19] for d in subset)
        verified_now = [d for d in subset if d[19] in ('C', 'CF')
            and d[20] == 'D' and d[21] in ('R', 'S')]
        runtime_now = [d for d in verified_now if d[21] == 'R']
        res[label] = OrderedDict([
            ('Total', n),
            ('Compliant', c['C']), ('Configurable', c['CF']),
            ('Custom Development', c['CD']),
            ('Third-Party Integration', c['TP']),
            ('Not Available', c['NA']),
            ('Unverified', sum(1 for d in subset if d[21] == 'U')),
            ('Met now & verified (C/CF, demonstrated, verified)',
                len(verified_now)),
            ('  of which runtime-tested', len(runtime_now)),
            ('Current verified compliance %', pct(len(verified_now), n)),
            ('Standard capability % (C+CF, classification only)',
                pct(c['C'] + c['CF'], n)),
            ('Potential % after proposed implementation (all but NA)',
                pct(n - c['NA'], n)),
            ])
    res['Service / commercial obligations (excluded)'] = {
        'Total': len(data) - len(sw)}
    res['All rows'] = {'Total': len(data)}
    return res


def build(out_xlsx, out_md):
    data = rows()
    wb = Workbook()
    # ---------------- Summary
    ws = wb.active
    ws.title = 'Summary'
    ws['A1'] = ('E-CASS RFQ E-CASS/RFQ/FIN-SYS/2026/001 - Tryton compliance '
        'summary (assessment of Tryton 8.3 dev, 15 Dec 2026)')
    ws['A1'].font = Font(bold=True, size=13)
    ws['A2'] = ('Formulas below count the Matrix sheet live (filters do not '
        'affect them). Planned development is NOT counted as compliant.')
    st = stats(data)
    r = 4
    for block, values in st.items():
        ws.cell(r, 1, block).font = Font(bold=True)
        r += 1
        for k, v in values.items():
            ws.cell(r, 1, k)
            ws.cell(r, 2, v)
            r += 1
        r += 1
    # live formulas block
    ws.cell(r, 1, 'Live counts by classification (all rows)').font = Font(
        bold=True)
    r += 1
    ws.cell(r, 1, 'Classification')
    ws.cell(r, 2, 'All')
    ws.cell(r, 3, 'Mandatory')
    first = r + 1
    for code, name in CLS.items():
        r += 1
        ws.cell(r, 1, name)
        ws.cell(r, 2, f'=COUNTIF(Matrix!$G:$G,A{r})')
        ws.cell(r, 3, f'=COUNTIFS(Matrix!$G:$G,A{r},Matrix!$E:$E,'
            '"Mandatory")')
    last = r
    ch = BarChart()
    ch.type = 'bar'
    ch.title = 'Requirements by RFQ classification'
    ch.add_data(Reference(ws, min_col=2, max_col=3, min_row=first - 1,
            max_row=last), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=first, max_row=last))
    ch.height, ch.width = 9, 18
    ws.add_chart(ch, 'E4')
    r += 2
    ws.cell(r, 1, 'Custom module catalogue (see doc 11)').font = Font(
        bold=True)
    for k, v in rq.CM.items():
        r += 1
        ws.cell(r, 1, k)
        ws.cell(r, 2, v)
    ws.column_dimensions['A'].width = 52
    ws.column_dimensions['B'].width = 14
    ws.column_dimensions['C'].width = 12

    # ---------------- Matrix
    wm = wb.create_sheet('Matrix')
    wm.append(HEAD)
    for d in data:
        wm.append(d)
    for i, w in enumerate(WIDTH, 1):
        wm.column_dimensions[get_column_letter(i)].width = w
    for c in wm[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = HDR
        c.alignment = WRAP
    for row in wm.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    n = len(data) + 1
    wm.auto_filter.ref = f'A1:{get_column_letter(len(HEAD))}{n}'
    wm.freeze_panes = 'E2'
    for code, color in FILL.items():
        wm.conditional_formatting.add(f'G2:G{n}', FormulaRule(
                formula=[f'$T2="{code}"'], fill=PatternFill('solid',
                    fgColor=color)))
    for col in 'TUV':
        wm.column_dimensions[col].hidden = True

    # ---------------- Mandatory by section
    wsm = wb.create_sheet('Mandatory by section')
    wsm.append(['Section', 'Mandatory rows', 'Compliant', 'Configurable',
            'Custom Development', 'Third-Party', 'Not Available',
            'Service/Commercial', 'Met now & verified', '% met now'])
    secs = OrderedDict()
    for d in data:
        if d[4] != 'Mandatory':
            continue
        s = secs.setdefault(d[1], Counter())
        s['n'] += 1
        s[d[19]] += 1
        if d[19] in ('C', 'CF') and d[20] == 'D' and d[21] in ('R', 'S'):
            s['met'] += 1
    for sec, c in secs.items():
        sw = c['n'] - c['SV']
        wsm.append([sec, c['n'], c['C'], c['CF'], c['CD'], c['TP'], c['NA'],
                c['SV'], c['met'], round(100 * c['met'] / sw, 1) if sw
                else None])
    for c in wsm[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = HDR
    wsm.auto_filter.ref = f'A1:J{len(secs) + 1}'
    bc = BarChart()
    bc.type = 'col'
    bc.grouping = 'stacked'
    bc.overlap = 100
    bc.title = 'Mandatory requirements per section (stacked by class)'
    bc.add_data(Reference(wsm, min_col=3, max_col=8, min_row=1,
            max_row=len(secs) + 1), titles_from_data=True)
    bc.set_categories(Reference(wsm, min_col=1, min_row=2,
            max_row=len(secs) + 1))
    bc.height, bc.width = 11, 26
    wsm.add_chart(bc, 'L2')
    pc = PieChart()
    pc.title = 'Mandatory software requirements - status now'
    ms = st['Mandatory software requirements']
    base = len(secs) + 4
    wsm.cell(base, 1, 'Met now & verified')
    wsm.cell(base, 2, ms['Met now & verified (C/CF, demonstrated, verified)'])
    wsm.cell(base + 1, 1, 'Not yet met')
    wsm.cell(base + 1, 2, ms['Total'] - ms[
            'Met now & verified (C/CF, demonstrated, verified)'])
    pc.add_data(Reference(wsm, min_col=2, min_row=base, max_row=base + 1))
    pc.set_categories(Reference(wsm, min_col=1, min_row=base,
            max_row=base + 1))
    wsm.add_chart(pc, 'L26')

    # ---------------- Tests
    wt = wb.create_sheet('Test evidence')
    wt.append(['Test', 'Title', 'Expected', 'Actual', 'Status', 'Evidence'])
    res_path = os.path.join(DOCS, 'evidence', 'verification_results.json')
    if os.path.exists(res_path):
        for t in json.load(open(res_path)):
            wt.append([t['id'], t['title'], t['expected'], t['actual'],
                    t['status'], t['evidence'][:300]])
    for i, w in enumerate([7, 40, 40, 70, 15, 40], 1):
        wt.column_dimensions[get_column_letter(i)].width = w
    for row in wt.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    wt.auto_filter.ref = f'A1:F{wt.max_row}'

    # ---------------- Legend
    wl = wb.create_sheet('Legend & method')
    for line in [
            'Classification: the five RFQ classes (section 11B) plus '
            '"Service / Commercial" for vendor obligations that are not '
            'software features; those rows are excluded from software %.',
            'Current local status: what exists in the local ecass_demo '
            'database today. "Demo workaround" means the outcome was '
            'simulated with generic features; it is NOT counted as met.',
            'Verification: runtime = automated test against ecass_test '
            '(scripts/verify_scenarios.py); source = code inspection of '
            'the cloned repository; unverified = not tested.',
            'Current verified compliance % = rows classified Compliant or '
            'Configurable AND demonstrated locally AND verified, divided by '
            'all software rows (Service/Commercial excluded).',
            'Potential % = all software rows except Not Available (i.e. '
            'assumes every Custom Development and Third-Party item is '
            'delivered).',
            'Indicative effort is per row and overlaps where one custom '
            'module serves many rows. Totals: 16_EFFORT_AND_COST_'
            'ESTIMATION.xlsx.',
            'Page numbers come from a LibreOffice PDF rendering of the RFQ '
            'DOCX (19 pages); Word may differ by one page.',
            ]:
        wl.append([line])
    wl.column_dimensions['A'].width = 140
    wb.save(out_xlsx)

    # ---------------- markdown
    with open(out_md, 'w') as fh:
        fh.write('| Req ID | Sec | p. | Requirement | M/P | Class | Now | '
            'Verified | Gap / solution |\n|---|---|---|---|---|---|---|---|'
            '---|\n')
        for d in data:
            gap = d[12] if d[12] not in ('-', '') else ''
            sol = d[13] if d[13] not in ('-', 'Use standard') else ''
            txt = '; '.join(x for x in (gap, sol) if x) or '-'
            fh.write(f'| {d[0]} | {d[1]} | {d[2]} | {d[3]} | '
                f'{"M" if d[4] == "Mandatory" else "P"} | {d[6]} | {d[7]} | '
                f'{d[8]} {d[10] if d[10] != "-" else ""} | '
                f'{txt.replace("|", "/")} |\n')
    return st


if __name__ == '__main__':
    st = build(os.path.join(DOCS, '09_RFQ_COMPLIANCE_MATRIX.xlsx'),
        os.path.join(DOCS, 'evidence', 'compliance_matrix_table.md'))
    print(json.dumps(st, indent=1))
