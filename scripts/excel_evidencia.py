import json, sys, collections, importlib
sys.path.insert(0, '.')
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import ColorScaleRule
from codificar import CODEBOOK

r = json.load(open(sys.argv[1])); out = sys.argv[2]
byid = {x['id']: x for x in r}
cats = list(CODEBOOK)
N = len(r)
ART = {  # nº de factores listados en la Tabla 4 del artículo
 'I1 Político-institucional': 6, 'I2 Disponibilidad de biomasa': 4, 'I3 Demanda de químicos sostenibles': 7,
 'I4 Tecnológicos': 3, 'I5 Ambiental': 2, 'I6 Económico-social': 3, 'R1 Infraestructura y logística': 4,
 'R2 Costos': 5, 'R3 Competencia petroquímica': 5, 'R4 Brecha tecnológica': 3,
 'R5 Marco regulatorio y estándares': 4, 'R6 Percepción y aceptación del mercado': 5}
DEF = {
 'I1 Político-institucional': 'Políticas, estrategias, incentivos, subsidios o legislación que favorecen el bio-AS o la bioeconomía.',
 'I2 Disponibilidad de biomasa': 'Residuos, subproductos o cultivos usados o evaluados como materia prima.',
 'I3 Demanda de químicos sostenibles': 'Mercados, derivados (PBS, BDO, poliuretanos, poliésteres) o sustitución de productos fósiles que generan demanda.',
 'I4 Tecnológicos': 'Avances en cepas, fermentación, escalamiento o purificación que mejoran el desempeño.',
 'I5 Ambiental': 'Ciclo de vida, emisiones de GEI, energía no renovable o captura de CO2.',
 'I6 Económico-social': 'Rentabilidad, ingresos, coproductos de valor, empleo, diversificación o desarrollo regional.',
 'R1 Infraestructura y logística': 'Cadena de suministro, transporte, localización, acopio o integración con plantas existentes.',
 'R2 Costos': 'Inversión de capital, costos de producción o purificación, precio mínimo de venta, indicadores financieros.',
 'R3 Competencia petroquímica': 'Comparación con la ruta fósil, precio del petróleo o competitividad frente a productos petroquímicos.',
 'R4 Brecha tecnológica': 'Patentes, madurez tecnológica (TRL), cuellos de botella o retos de escalamiento.',
 'R5 Marco regulatorio y estándares': 'Regulación, normas, certificación, grados de pureza o reglas metodológicas de contabilidad.',
 'R6 Percepción y aceptación del mercado': 'Aceptación, percepción, compradores, inversionistas, adopción o riesgo de mercado.'}

def metrics(manual):
    rows = []
    allm, alld = [], []
    for j, c in enumerate(cats):
        m = [int(manual[i][j]) for i in manual]; d = [byid[i]['codes'][c] for i in manual]
        allm += m; alld += d; rows.append((c,) + km(m, d) + (sum(m), sum(d)))
    return rows, km(allm, alld)

def km(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return po, ((po - pe) / (1 - pe) if pe < 1 else 1.0)

tr, trg = metrics(importlib.import_module('manual_muestra').MANUAL)
ho, hog = metrics(importlib.import_module('manual_holdout').MANUAL)
HO = {x[0]: x for x in ho}

def label(c):
    _, po, k, nm, nd = HO[c]
    if nm + nd <= 2: return 'Baja prevalencia: kappa no informativo; revisar a mano'
    if k >= 0.75: return 'Alta'
    if k >= 0.6: return 'Sustancial'
    if k >= 0.4: return 'Moderada'
    return 'Baja: revisar a mano'

H = PatternFill('solid', fgColor='1F3864'); HF = Font(bold=True, color='FFFFFF')
def header(ws, cols, widths):
    ws.append(cols)
    for c in ws[ws.max_row]:
        c.font = HF; c.fill = H; c.alignment = Alignment(wrap_text=True, vertical='center')
    for i, w in enumerate(widths): ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w

wb = Workbook()
# 1. Peso de evidencia
ws = wb.active; ws.title = 'Peso de evidencia'
header(ws, ['Categoría', 'Tipo', 'Factores en el artículo (Tabla 4)', 'Registros con evidencia', '% de los 155',
            'Acuerdo (validación indep.)', 'Kappa (validación indep.)', 'Confiabilidad', 'Definición operativa'],
       [40, 12, 14, 13, 10, 12, 12, 34, 80])
for c in sorted(cats, key=lambda c: (c[0], -sum(x['codes'][c] for x in r))):
    n = sum(x['codes'][c] for x in r); _, po, k, _, _ = HO[c]
    ws.append([c, 'Impulsor' if c[0] == 'I' else 'Restricción', ART[c], n, round(100 * n / N, 1),
               round(po, 2), round(k, 2), label(c), DEF[c]])
ws.append([]); ws.append([f'Base: {N} registros sugeridos para inclusión (Scopus + WoS, 2026-12-08). '
           f'Validación independiente: 25 registros, acuerdo global {hog[0]:.2f}, kappa {hog[1]:.2f}.'])
ws.conditional_formatting.add(f'E2:E{1+len(cats)}', ColorScaleRule(start_type='num', start_value=0, start_color='FFFFFF', end_type='num', end_value=80, end_color='5B9BD5'))
for row in ws.iter_rows(min_row=2, max_row=1 + len(cats)):
    for cell in row: cell.alignment = Alignment(wrap_text=True, vertical='top')

# 2. Evolución temporal
ev = wb.create_sheet('Evolución')
def per(y):
    y = int(y); return '≤2014' if y < 2015 else '2015-2019' if y < 2020 else '2020-2024' if y < 2025 else '2025-2027'
P = ['≤2014', '2015-2019', '2020-2024', '2025-2027']
cnt = collections.Counter(per(x['year']) for x in r)
header(ev, ['Categoría'] + [f'{p} (n={cnt[p]}) %' for p in P], [40, 16, 16, 16, 16])
for c in cats:
    ev.append([c] + [round(100 * sum(x['codes'][c] for x in r if per(x['year']) == p) / cnt[p], 1) for p in P])
ev.conditional_formatting.add(f'B2:E{1+len(cats)}', ColorScaleRule(start_type='num', start_value=0, start_color='FFFFFF', end_type='num', end_value=90, end_color='5B9BD5'))

# 3. Matriz
mx = wb.create_sheet('Matriz')
header(mx, ['ID', 'Base', 'Año', 'Título', 'Revista', 'DOI'] + [c.split(' ')[0] for c in cats] + ['Términos encontrados'],
       [7, 12, 6, 60, 30, 26] + [5] * 12 + [80])
for x in sorted(r, key=lambda x: (-int(x['year']), x['id'])):
    terms = ' | '.join(f"{k.split(' ')[0]}: {', '.join(v)}" for k, v in x['terms'].items())
    mx.append([x['id'], x['base'], int(x['year']), x['title'], x['source'], x['doi']] + [x['codes'][c] for c in cats] + [terms])
mx.freeze_panes = 'E2'; mx.auto_filter.ref = mx.dimensions
mx.conditional_formatting.add(f'G2:R{mx.max_row}', ColorScaleRule(start_type='num', start_value=0, start_color='FFFFFF', end_type='num', end_value=1, end_color='A9D08E'))

# 4. Validación
va = wb.create_sheet('Validación')
header(va, ['Categoría', 'Muestra de ajuste (n=30): acuerdo', 'kappa', 'Validación independiente (n=25): acuerdo', 'kappa',
            'Positivos manual', 'Positivos diccionario'], [40, 16, 9, 18, 9, 11, 11])
for a, b in zip(tr, ho):
    va.append([a[0], round(a[1], 2), round(a[2], 2), round(b[1], 2), round(b[2], 2), b[3], b[4]])
va.append(['GLOBAL', round(trg[0], 3), round(trg[1], 3), round(hog[0], 3), round(hog[1], 3)])
va.append([])
va.append(['Procedimiento: (1) diccionario v1 desde la Tabla 4; (2) codificación manual de una muestra aleatoria de 30 resúmenes (semilla 2026) y ajuste del diccionario (v2);'])
va.append(['(3) codificación manual de una segunda muestra independiente de 25 (semilla 77) antes de ver el resultado del diccionario; las cifras de esa muestra son las que se reportan.'])
va.append(['Corrección posterior a la validación: solo un error de programación en R5 (se contaba "pH regulation" y "downregulation" como regulación).'])
va.append(['La codificación manual de ambas muestras la hizo Claude (Anthropic) y debe verificarla un investigador antes de publicar.'])
va.append([]); va.append(['Códigos manuales (orden: ' + ' '.join(c.split(' ')[0] for c in cats) + ')'])
for nm, mod in (('ajuste', 'manual_muestra'), ('independiente', 'manual_holdout')):
    for i, v in importlib.import_module(mod).MANUAL.items():
        va.append([f'{i} ({nm})'] + [int(ch) for ch in v])

# 5. Libro de códigos
lc = wb.create_sheet('Libro de códigos')
header(lc, ['Categoría', 'Definición operativa', 'Expresión regular (título + resumen + palabras clave de autor)'], [40, 70, 120])
for c in cats:
    lc.append([c, DEF[c], CODEBOOK[c]])
    for cell in lc[lc.max_row]: cell.alignment = Alignment(wrap_text=True, vertical='top')
wb.save(out)
print('ok', round(hog[0], 3), round(hog[1], 3))
