"""Genera el libro de revisión humana que permite quitar la marca ⚠ de la sección 2.2.

Hojas: Instrucciones; 1 Codificación ciega (25 de la muestra independiente, sin códigos previos);
2 Inclusiones (155); 3 Muestra de exclusiones (50, semilla 2026, estratificada por motivo);
Libro de códigos (solo definiciones, sin expresiones regulares).
Uso: /usr/local/bin/python3.12 revision_humana.py  (desde la carpeta del artículo)
"""
import random, sys, os
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(__file__))
from manual_holdout import MANUAL

CRIB = 'cribado_scopus_wos_2026-12-08.xlsx'
PESO = 'peso_evidencia_2026-12-08.xlsx'
OUT = 'revision_humana_2026-12-08.xlsx'
CATS = ['I1', 'I2', 'I3', 'I4', 'I5', 'I6', 'R1', 'R2', 'R3', 'R4', 'R5', 'R6']

rows = list(openpyxl.load_workbook(CRIB, read_only=True)['Cribado'].iter_rows(values_only=True))
H = {k: i for i, k in enumerate(rows[0])}
recs = {r[H['ID']]: r for r in rows[1:]}
book = list(openpyxl.load_workbook(PESO, read_only=True)['Libro de códigos'].iter_rows(values_only=True))[1:]

HF = PatternFill('solid', fgColor='1F4E79'); HFont = Font(bold=True, color='FFFFFF')
YEL = PatternFill('solid', fgColor='FFF2CC')
thin = Side(style='thin', color='BBBBBB'); B = Border(top=thin, bottom=thin, left=thin, right=thin)
wrap = Alignment(wrap_text=True, vertical='top')


def header(ws, cols, widths):
    ws.append(cols)
    for c in ws[1]:
        c.fill, c.font, c.alignment, c.border = HF, HFont, wrap, B
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'C2'


def finish(ws, input_cols, dv, dv_cols=None):
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment, c.border = wrap, B
            if c.column in input_cols:
                c.fill = YEL
    ws.add_data_validation(dv)
    for col in (dv_cols or input_cols):
        L = get_column_letter(col)
        dv.add(f'{L}2:{L}{ws.max_row}')


def doi_link(cell, doi):
    if doi:
        cell.hyperlink = f'https://doi.org/{doi}'
        cell.font = Font(color='0563C1', underline='single')


wb = openpyxl.Workbook()
ws = wb.active; ws.title = 'Instrucciones'
ws.column_dimensions['A'].width = 120
for t in [
    'REVISIÓN HUMANA DEL CRIBADO Y LA CODIFICACIÓN (artículo ácido succínico, BSD)',
    '',
    'Para qué sirve: el manuscrito dice que las decisiones de inclusión y los códigos de validación fueron revisados por el autor. '
    'Hoy eso no es cierto (los hizo la IA). Al completar este libro, la afirmación pasa a ser verdadera y además la validación '
    'mejora: tu codificación ciega se compara con el diccionario automático, es decir, un codificador humano independiente.',
    '',
    'ORDEN OBLIGATORIO: empieza por la hoja 1 y no mires las otras hojas ni el archivo peso_evidencia antes de terminarla.',
    '',
    'Hoja 1 – Codificación ciega (25 estudios, unos 60–90 min). Lee título, resumen y palabras clave. Para cada una de las 12 '
    'categorías escribe 1 si el estudio aporta evidencia sobre ella y 0 si no (definiciones en la hoja "Libro de códigos"). '
    'Codifica solo con lo que dice el texto; no hace falta abrir el artículo completo.',
    '',
    'Hoja 2 – Inclusiones (155, unos 90–120 min). Para cada estudio elige Incluir o Excluir en la columna amarilla. Criterio: '
    'se incluye si analiza el ácido succínico en su dimensión económica, de mercado o escalamiento, ambiental o de política, '
    'aunque sea uno de varios productos de una biorrefinería. Se excluye si es puramente técnico (cepas, catálisis, cinética), '
    'si el AS se menciona de paso, si es biomédico, de alimentos o de materiales, o si está retractado. Si excluyes, anota el motivo.',
    '',
    'Hoja 3 – Muestra de exclusiones (50, unos 20–30 min). Misma tarea sobre una muestra aleatoria de los 864 excluidos, para '
    'estimar si se perdieron estudios relevantes.',
    '',
    'Al terminar, guarda el archivo con el mismo nombre y avísame. El script revision_resultados.py calcula el acuerdo, el kappa '
    'y los cambios, y con eso reescribo la sección 2.2, la declaración de IA y, si cambia alguna inclusión, los porcentajes.',
    '',
    'Si no puedes hacer todo, la hoja 1 es la más importante: sin ella no hay una validación humana real.',
]:
    ws.append([t])
for row in ws.iter_rows():
    for c in row:
        c.alignment = wrap
ws['A1'].font = Font(bold=True, size=13)

# Hoja 1: codificación ciega
ws = wb.create_sheet('1 Codificación ciega')
header(ws, ['ID', 'Título', 'Año', 'DOI', 'Resumen', 'Palabras clave'] + CATS + ['Comentario'],
       [7, 40, 6, 14, 90, 25] + [5] * 12 + [25])
ids = list(MANUAL)
random.Random(2026).shuffle(ids)
for i in ids:
    r = recs[i]
    ws.append([i, r[H['Título']], r[H['Año']], r[H['DOI']], r[H['Resumen']], r[H['Palabras clave']]] + [None] * 12 + [None])
    doi_link(ws.cell(ws.max_row, 4), r[H['DOI']])
finish(ws, list(range(7, 19)), DataValidation(type='list', formula1='"0,1"', allow_blank=True))

# Hoja 2: inclusiones
def screen_sheet(name, sel, note):
    ws = wb.create_sheet(name)
    header(ws, ['ID', 'Título', 'Año', 'Tipo', 'Revista', 'DOI', 'Resumen', 'Sugerencia previa', 'Tu decisión', 'Motivo si cambias'],
           [7, 40, 6, 8, 20, 14, 90, 30, 12, 30])
    for i in sel:
        r = recs[i]
        ws.append([i, r[H['Título']], r[H['Año']], r[H['Tipo']], r[H['Revista']], r[H['DOI']], r[H['Resumen']],
                   f"{r[H['Sugerencia']]}: {r[H['Motivo']]}", None, None])
        doi_link(ws.cell(ws.max_row, 6), r[H['DOI']])
    finish(ws, [9, 10], DataValidation(type='list', formula1='"Incluir,Excluir"', allow_blank=True), [9])
    return ws

inc = sorted([i for i, r in recs.items() if r[H['Sugerencia']] == 'Incluir'], key=lambda i: -(recs[i][H['Año']] or 0))
screen_sheet('2 Inclusiones', inc, '')

# Hoja 3: muestra estratificada de exclusiones
exc = [i for i, r in recs.items() if r[H['Sugerencia']] == 'Excluir']
by = {}
for i in exc:
    by.setdefault(recs[i][H['Motivo']], []).append(i)
rng = random.Random(2026); sample = []
for mot, lst in sorted(by.items()):
    k = max(1, round(50 * len(lst) / len(exc)))
    sample += rng.sample(sorted(lst), min(k, len(lst)))
sample = sample[:50] if len(sample) > 50 else sample
rng.shuffle(sample)
screen_sheet('3 Muestra exclusiones', sample, '')

ws = wb.create_sheet('Libro de códigos')
header(ws, ['Categoría', 'Definición operativa'], [38, 110])
for c, d, *_ in book:
    ws.append([c, d])
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment, c.border = wrap, B

wb.save(OUT)
print(OUT, '| ciega', len(ids), '| inclusiones', len(inc), '| muestra exclusiones', len(sample))
