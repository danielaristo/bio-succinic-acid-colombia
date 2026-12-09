"""Corpus final tras la revisión humana: 155 registros incluidos por el cribado
 - 20 excluidos por el autor + 3 incorporados de la muestra de 50 exclusiones = 138 estudios.
Recodifica con el diccionario, recalcula pesos de evidencia, evolución temporal, conteos PRISMA y escribe
datos/corpus_final_resumen.json, datos/corpus_final_138.csv (sin resúmenes) y evidencia_final_138.xlsx.
Uso: /usr/local/bin/python3.12 scripts/corpus_final.py   (desde la carpeta del artículo)
"""
import csv, json, math, os, sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

sys.path.insert(0, os.path.dirname(__file__))
from codificar import CODEBOOK, code

rows = list(openpyxl.load_workbook('cribado_scopus_wos_2026-12-08.xlsx', read_only=True)['Cribado'].iter_rows(values_only=True))
H = {k: i for i, k in enumerate(rows[0])}
rec = {r[H['ID']]: r for r in rows[1:]}
inc_dec = json.load(open('datos/revision_inclusiones_decisiones.json'))
exc_dec = json.load(open('datos/revision_exclusiones_muestra_decisiones.json'))

base = [v['id'] for k, v in sorted(inc_dec.items(), key=lambda kv: int(kv[0])) if v['decision'] == 'Incluir']
removed = [v['id'] for v in inc_dec.values() if v['decision'] == 'Excluir']
added = [v['id'] for v in exc_dec.values() if v['decision'] == 'Incluir']
final = base + added
assert len(removed) == 20 and len(added) == 3, (len(removed), len(added))
print('corpus final:', len(final), '| quitados:', len(removed), '| añadidos:', len(added))

CATS = list(CODEBOOK)
studies = []
for i in final:
    r = rec[i]
    x = {'id': i, 'title': r[H['Título']] or '', 'abstract': r[H['Resumen']] or '', 'kw': r[H['Palabras clave']] or ''}
    hits = code(x)
    studies.append({'id': i, 'base': r[H['Base']], 'year': r[H['Año']], 'type': r[H['Tipo']], 'title': x['title'],
                    'journal': r[H['Revista']], 'doi': r[H['DOI']], 'added': i in added,
                    'codes': {c: 1 if c in hits else 0 for c in CATS}})
N = len(studies)

# ---- pesos de evidencia
weights = {c: sum(s['codes'][c] for s in studies) for c in CATS}
# ---- evolución por periodo
def per(y):
    return 0 if y <= 2014 else 1 if y <= 2019 else 2 if y <= 2024 else 3
PL = ['≤2014', '2015-2019', '2020-2024', '2025-2026*']
pn = [sum(1 for s in studies if per(s['year']) == k) for k in range(4)]
evol = {c: [round(100 * sum(s['codes'][c] for s in studies if per(s['year']) == k) / pn[k], 1) for k in range(4)] for c in CATS}
# ---- conteos
types = {t: sum(1 for s in studies if s['type'] == t) for t in sorted(set(s['type'] for s in studies))}
both = sum(1 for s in studies if s['base'] == 'Scopus + WoS')
# ---- PRISMA
ORIG = {'de_paso': 551, 'tecnico': 156, 'fuera': 156, 'retractado': 1}
def reason(i):
    m = rec[i][H['Motivo']] or ''
    if 'de paso' in m: return 'de_paso'
    if m.startswith('Estudio técnico'): return 'tecnico'
    if 'Retract' in m or 'retract' in m: return 'retractado'
    return 'fuera'
adj = dict(ORIG)
for i in added: adj[reason(i)] -= 1
excluded_total = sum(adj.values()) + len(removed)
assert excluded_total == 1019 - N, (excluded_total, 1019 - N)
# ---- IC de Wilson de la muestra de exclusiones
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h
lo, hi = wilson(3, 50)
summary = {
    'n_final': N, 'n_removed': len(removed), 'n_added': len(added), 'added_ids': added, 'removed_ids': removed,
    'types': types, 'both_databases': both,
    'weights': {c: [weights[c], round(100 * weights[c] / N, 1)] for c in CATS},
    'evolution_periods': PL, 'evolution_n': pn, 'evolution_pct': evol,
    'prisma': {'identified': 1465, 'duplicates': 446, 'screened': 1019, 'excluded_total': excluded_total,
               'de_paso': adj['de_paso'], 'tecnico': adj['tecnico'], 'fuera': adj['fuera'], 'retractado': adj['retractado'],
               'removed_after_review': len(removed), 'included': N},
    'exclusion_sample': {'n': 50, 'would_include': 3, 'pct': 6.0, 'ci95': [round(100 * lo, 1), round(100 * hi, 1)],
                         'implied_range': [round(864 * lo), round(864 * hi)]},
    'limit_cases': sum(1 for v in inc_dec.values() if v['limite']),
}
json.dump(summary, open('datos/corpus_final_resumen.json', 'w'), ensure_ascii=False, indent=1)

with open('datos/corpus_final_138.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['id', 'database', 'year', 'document_type', 'title', 'source', 'doi', 'added_from_exclusion_sample'] + [c.split()[0] for c in CATS])
    for s in studies:
        w.writerow([s['id'], s['base'], s['year'], s['type'], s['title'], s['journal'], s['doi'], int(s['added'])] + [s['codes'][c] for c in CATS])

# ---- libro de Excel
HF = PatternFill('solid', fgColor='1F4E79'); HFont = Font(bold=True, color='FFFFFF')
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Peso de evidencia'
ws.append(['Categoría', f'Registros con evidencia (de {N})', f'% de los {N}'])
for c in CATS: ws.append([c, weights[c], round(100 * weights[c] / N, 1)])
ws2 = wb.create_sheet('Evolución'); ws2.append(['Categoría'] + [f'{PL[k]} (n={pn[k]}) %' for k in range(4)])
for c in CATS: ws2.append([c] + evol[c])
ws2.append([]); ws2.append(['* Incluye un artículo con fecha de 2027 (publicación anticipada).'])
ws3 = wb.create_sheet('Matriz'); ws3.append(['ID', 'Base', 'Año', 'Tipo', 'Título', 'Revista', 'DOI', 'Añadido de la muestra'] + [c.split()[0] for c in CATS])
for s in studies: ws3.append([s['id'], s['base'], s['year'], s['type'], s['title'], s['journal'], s['doi'], 'sí' if s['added'] else ''] + [s['codes'][c] for c in CATS])
for w_ in (ws, ws2, ws3):
    for c in w_[1]: c.fill, c.font, c.alignment = HF, HFont, Alignment(wrap_text=True, vertical='top')
    w_.freeze_panes = 'A2'
ws.column_dimensions['A'].width = 42; ws2.column_dimensions['A'].width = 42
wb.save('evidencia_final_138.xlsx')

print(json.dumps({k: summary[k] for k in ('types', 'both_databases', 'prisma', 'exclusion_sample', 'evolution_n')}, ensure_ascii=False))
for c in CATS: print(f'{c:42s} {weights[c]:4d} {100*weights[c]/N:5.1f}%  | evol {evol[c]}')
