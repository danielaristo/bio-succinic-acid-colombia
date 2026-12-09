"""Lee WoS (texto plano), detecta duplicados con Scopus (DOI y título normalizado)
y escribe los registros exclusivos de WoS en un CSV con columnas tipo Scopus."""
import csv, re, sys, json, unicodedata
csv.field_size_limit(10**9)
scopus_csv, out_csv, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
wos_files = sys.argv[4:]

def parse_wos(path):
    recs, cur, tag = [], {}, None
    for line in open(path, encoding='utf-8-sig'):
        line = line.rstrip('\n')
        if line.startswith('ER'):
            recs.append(cur); cur, tag = {}, None; continue
        if len(line) >= 3 and line[:2].strip() and line[2] == ' ':
            tag = line[:2]; cur.setdefault(tag, []).append(line[3:])
        elif line.startswith('   ') and tag:
            cur[tag].append(line[3:])
    return recs

def norm(t):
    t = unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', t)

def ndoi(d):
    return (d or '').strip().lower().replace('https://doi.org/', '')

sc = list(csv.DictReader(open(scopus_csv, encoding='utf-8-sig')))
sc_doi = {ndoi(r['DOI']): i for i, r in enumerate(sc, 1) if r['DOI'].strip()}
sc_tit = {norm(r['Title']): i for i, r in enumerate(sc, 1)}

wos = [r for f in wos_files for r in parse_wos(f)]
uts = set()
dup, solo, dup_internos = [], [], 0
for w in wos:
    ut = ' '.join(w.get('UT', ['']))
    if ut in uts: dup_internos += 1; continue
    uts.add(ut)
    ti = ' '.join(w.get('TI', [''])); doi = ndoi(' '.join(w.get('DI', [''])))
    m = sc_doi.get(doi) if doi else None
    how = 'DOI'
    if m is None:
        m = sc_tit.get(norm(ti)); how = 'título'
    rec = {'Title': ti, 'Abstract': ' '.join(w.get('AB', [''])),
           'Author Keywords': ' '.join(w.get('DE', [''])), 'Index Keywords': ' '.join(w.get('ID', [''])),
           'Document Type': ' '.join(w.get('DT', [''])), 'Year': ' '.join(w.get('PY', w.get('EA', ['']))) [-4:],
           'Source title': ' '.join(w.get('SO', [''])), 'Cited by': ' '.join(w.get('TC', ['0'])),
           'DOI': doi, 'UT': ut}
    if m is None: solo.append(rec)
    else: dup.append({'UT': ut, 'scopus_id': m, 'via': how})

with open(out_csv, 'w', newline='', encoding='utf-8') as f:
    wr = csv.DictWriter(f, fieldnames=list(solo[0].keys())); wr.writeheader(); wr.writerows(solo)
json.dump({'wos_total': len(wos), 'dup_internos': dup_internos, 'dup_con_scopus': len(dup),
           'dup_por_doi': sum(d['via'] == 'DOI' for d in dup), 'solo_wos': len(solo),
           'scopus_ids_en_wos': sorted(d['scopus_id'] for d in dup)}, open(out_json, 'w'))
print('WoS', len(wos), '| duplicados internos', dup_internos, '| en Scopus', len(dup),
      f"(DOI {sum(d['via']=='DOI' for d in dup)}, título {sum(d['via']=='título' for d in dup)})", '| solo WoS', len(solo))
