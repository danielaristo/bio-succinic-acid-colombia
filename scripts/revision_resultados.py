"""Lee revision_humana_2026-12-08.xlsx completado por el autor y calcula:
- acuerdo y kappa de Cohen entre el autor (codificación ciega) y el diccionario, por categoría y global;
- acuerdo entre el autor y la codificación preliminar de la IA (MANUAL);
- cambios en las 155 inclusiones;
- inclusiones encontradas en la muestra de 50 exclusiones (proporción con IC de Wilson al 95%).
Uso: /usr/local/bin/python3.12 scripts/revision_resultados.py  (desde la carpeta del artículo)
"""
import math, os, sys
import openpyxl

sys.path.insert(0, os.path.dirname(__file__))
from manual_holdout import MANUAL

REV = 'revision_humana_2026-12-08.xlsx'
PESO = 'peso_evidencia_2026-12-08.xlsx'
CATS = ['I1', 'I2', 'I3', 'I4', 'I5', 'I6', 'R1', 'R2', 'R3', 'R4', 'R5', 'R6']


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return po, (None if pe == 1 else (po - pe) / (1 - pe))


def wilson(k, n, z=1.96):
    if n == 0:
        return (0, 0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


wb = openpyxl.load_workbook(REV, read_only=True)
mat = list(openpyxl.load_workbook(PESO, read_only=True)['Matriz'].iter_rows(values_only=True))
MH = {k: i for i, k in enumerate(mat[0])}
dic = {r[MH['ID']]: [int(r[MH[c]]) for c in CATS] for r in mat[1:]}

# 1. codificación ciega
rows = list(wb['1 Codificación ciega'].iter_rows(values_only=True)); h = {k: i for i, k in enumerate(rows[0])}
human, missing = {}, []
for r in rows[1:]:
    v = [r[h[c]] for c in CATS]
    if any(x is None or str(x).strip() == '' for x in v):
        missing.append(r[h['ID']]); continue
    human[r[h['ID']]] = [int(str(x).strip()) for x in v]
print(f'Codificación ciega: {len(human)}/25 completos' + (f'; faltan {missing}' if missing else ''))
if human:
    ids = list(human)
    print(f"{'Cat':4s} {'n+aut':>5s} {'n+dic':>5s} {'acuerdo':>8s} {'kappa':>6s} | {'acuerdo IA':>10s} {'kappa IA':>8s}")
    A, D, M = [], [], []
    for j, c in enumerate(CATS):
        a = [human[i][j] for i in ids]; d = [dic[i][j] for i in ids]; m = [int(MANUAL[i][j]) for i in ids]
        A += a; D += d; M += m
        po, k = kappa(a, d); po2, k2 = kappa(a, m)
        ks = '  n/a' if k is None else f'{k:6.2f}'; ks2 = '     n/a' if k2 is None else f'{k2:8.2f}'
        print(f'{c:4s} {sum(a):5d} {sum(d):5d} {po:8.2f} {ks} | {po2:10.2f} {ks2}')
    po, k = kappa(A, D); po2, k2 = kappa(A, M)
    print(f'GLOBAL autor vs diccionario: acuerdo {po:.2f}, kappa {k:.2f} ({len(A)} decisiones)')
    print(f'GLOBAL autor vs IA preliminar: acuerdo {po2:.2f}, kappa {k2:.2f}')

# 2. inclusiones
for sheet, base in (('2 Inclusiones', 'Incluir'), ('3 Muestra exclusiones', 'Excluir')):
    rows = list(wb[sheet].iter_rows(values_only=True)); h = {k: i for i, k in enumerate(rows[0])}
    dec = [(r[h['ID']], r[h['Tu decisión']], r[h['Motivo si cambias']], r[h['Título']]) for r in rows[1:]]
    done = [d for d in dec if d[1]]
    changed = [d for d in done if d[1] != base]
    print(f'\n{sheet}: {len(done)}/{len(dec)} revisados; {len(changed)} cambian a {"Excluir" if base == "Incluir" else "Incluir"}')
    for i, _, mot, t in changed:
        print(f'  {i}: {t[:90]} | {mot or ""}')
    if base == 'Excluir' and done:
        lo, hi = wilson(len(changed), len(done))
        print(f'  Proporción de inclusiones perdidas: {len(changed)}/{len(done)} (IC 95% {100*lo:.1f}–{100*hi:.1f}%), '
              f'equivale a unos {round(864*lo)}–{round(864*hi)} de los 864 excluidos')
