import json, sys
sys.path.insert(0, sys.argv[2])
import importlib; MANUAL = importlib.import_module(sys.argv[4] if len(sys.argv)>4 else "manual_muestra").MANUAL
r = {x['id']: x for x in json.load(open(sys.argv[1]))}
cats = list(next(iter(r.values()))['codes'].keys())

def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0

allm, alld = [], []
print(f"{'Categoría':42s} man dic  acuerdo  kappa  FP FN")
for j, c in enumerate(cats):
    m = [int(MANUAL[i][j]) for i in MANUAL]; d = [r[i]['codes'][c] for i in MANUAL]
    po, k = kappa(m, d); allm += m; alld += d
    fp = [i for i in MANUAL if r[i]['codes'][c] and MANUAL[i][j] == '0']
    fn = [i for i in MANUAL if not r[i]['codes'][c] and MANUAL[i][j] == '1']
    print(f"{c:42s} {sum(m):3d} {sum(d):3d}  {po:6.2f}  {k:5.2f}  {len(fp)} {len(fn)}  FP={fp} FN={fn}")
po, k = kappa(allm, alld)
print(f"\nGLOBAL acuerdo={po:.3f} kappa={k:.3f} (n={len(allm)} decisiones)")
if len(sys.argv) > 3:
    for i in sys.argv[3].split(','):
        print(i, {c: r[i]['terms'].get(c) for c in cats if r[i]['terms'].get(c)})
