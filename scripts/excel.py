import json, sys, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

r = json.load(open(sys.argv[1])); out = sys.argv[2]
wb = Workbook(); ws = wb.active; ws.title = 'Cribado'
cols = ['ID', 'Base', 'Año', 'Tipo', 'Título', 'Revista', 'Citas', 'DOI', 'Sugerencia', 'Motivo',
        'Temas detectados', 'Decisión final', 'Nota del revisor', 'Resumen', 'Palabras clave']
ws.append(cols)
order = {'Incluir': 0, 'Excluir': 1}
for x in sorted(r, key=lambda x: (order[x['sug']], -int(x['year'] or 0), x['id'])):
    ws.append([x['id'], x.get('base', 'Scopus'), int(x['year'] or 0), x['doctype'], x['title'], x['source'], x['cited'],
               x['doi'], x['sug'], x['why'], x['themes'], '', '', x['abstract'], x['kw']])
hdr = PatternFill('solid', fgColor='1F3864')
for c in ws[1]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = hdr
    c.alignment = Alignment(vertical='center', wrap_text=True)
widths = [7, 13, 7, 9, 70, 35, 7, 28, 11, 45, 40, 13, 30, 90, 40]
for i, w in enumerate(widths):
    ws.column_dimensions[chr(65 + i)].width = w
for row in ws.iter_rows(min_row=2):
    for c in row[:13]:
        c.alignment = Alignment(vertical='top', wrap_text=c.column in (5, 10))
    row[13].alignment = Alignment(vertical='top', wrap_text=False)
ws.freeze_panes = 'F2'; ws.auto_filter.ref = ws.dimensions
dv = DataValidation(type='list', formula1='"Incluir,Excluir,Dudoso"', allow_blank=True)
ws.add_data_validation(dv); dv.add(f'L2:L{ws.max_row}')
ws.conditional_formatting.add(f'I2:I{ws.max_row}', FormulaRule(formula=['$I2="Incluir"'], fill=PatternFill('solid', fgColor='E2EFDA')))
ws.conditional_formatting.add(f'I2:I{ws.max_row}', FormulaRule(formula=['$I2="Excluir"'], fill=PatternFill('solid', fgColor='FBE5D6')))

# Resumen
s = wb.create_sheet('Resumen')
inc = [x for x in r if x['sug'] == 'Incluir']
fu = json.load(open(sys.argv[3]))
s.append(['Cribado preliminar Scopus + WoS — 2026-12-08']); s['A1'].font = Font(bold=True, size=13)
s.append([])
s.append(['PRISMA — Identificación', '']); s.cell(s.max_row, 1).font = Font(bold=True)
s.append(['Registros de Scopus', sum(1 for x in r if x['base'] != 'WoS')])
s.append(['Registros de WoS', fu['wos_total']])
s.append(['Total identificados', sum(1 for x in r if x['base'] != 'WoS') + fu['wos_total']])
s.append(['Duplicados eliminados (DOI o título)', fu['dup_con_scopus']])
s.append(['Registros únicos para cribado', len(r)])
s.append([])
s.append(['PRISMA — Cribado por título y resumen (preliminar)', '']); s.cell(s.max_row, 1).font = Font(bold=True)
s.append(['Sugeridos para incluir', len(inc)])
s.append(['Sugeridos para excluir', len(r) - len(inc)])
s.append(['   técnicos sin dimensión económica', sum(1 for x in r if x['sug'] == 'Excluir' and 'técnico' in x['why'].lower())])
s.append(['   AS solo mencionado de paso', sum(1 for x in r if x['sug'] == 'Excluir' and 'de paso' in x['why'])])
s.append(['   retractados', sum(1 for x in r if x['why'] == 'Artículo retractado')])
s.append(['   fuera de tema / otros', sum(1 for x in r if x['sug'] == 'Excluir' and 'de paso' not in x['why'] and 'técnico' not in x['why'].lower() and x['why'] != 'Artículo retractado')])
s.append([])
s.append(['Incluidos por base', '']); s.cell(s.max_row, 1).font = Font(bold=True)
for k, v in collections.Counter(x['base'] for x in inc).most_common(): s.append([k, v])
s.append([])
s.append(['Incluidos por tipo', '']); s.cell(s.max_row, 1).font = Font(bold=True)
for k, v in collections.Counter(x['doctype'] for x in inc).most_common(): s.append([k, v])
s.append([])
s.append(['Temas en los incluidos (un registro puede tener varios)', '']); s.cell(s.max_row, 1).font = Font(bold=True)
th = collections.Counter(t for x in inc for t in x['themes'].split('; ') if t)
for k, v in th.most_common(): s.append([k, v])
s.append([])
s.append(['Incluidos por periodo', '']); s.cell(s.max_row, 1).font = Font(bold=True)
per = collections.Counter('2000-2009' if int(x['year']) < 2010 else '2010-2014' if int(x['year']) < 2015 else
                          '2015-2019' if int(x['year']) < 2020 else '2020-2024' if int(x['year']) < 2025 else '2025-2027' for x in inc)
for k in sorted(per): s.append([k, per[k]])
s.append([])
s.append(['Nota: la sugerencia combina reglas de texto sobre título/resumen y revisión manual de títulos dudosos.'])
s.append(['La decisión final (columna L de Cribado) corresponde al revisor humano, como exige PRISMA.'])
s.column_dimensions['A'].width = 58; s.column_dimensions['B'].width = 10
wb.save(out)
print('ok', len(inc)); print(th.most_common()); print(sorted(per.items()))
