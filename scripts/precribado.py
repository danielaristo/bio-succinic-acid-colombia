import csv, re, sys, json, collections
csv.field_size_limit(10**9)
src, out = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(src, encoding='utf-8-sig')))

SA = re.compile(r'succinic|succinate|butanedioic', re.I)
SA_PROD = re.compile(r'(succinic acid|succinate|\bSA\b)[^.]{0,80}(production|producer|fermentat|biosynth|manufactur|plant|process|recover|purif|biorefiner)|'
                     r'(produc|fermentat|biosynth|manufactur|recover|purif)[^.]{0,80}succinic', re.I)
THEMES = {
    'TEA_costos': r'techno-?economic|economic (analys|assess|evaluat|feasib|viab|perform)|production cost|minimum selling price|\bMSP\b|capital cost|operating cost|CAPEX|OPEX|payback|net present value|\bNPV\b|internal rate of return|profitab',
    'LCA_ambiente': r'life[- ]cycle|\bLCA\b|greenhouse gas|\bGHG\b|carbon footprint|global warming potential|CO2[- ]eq|environmental impact',
    'mercado_comercial': r'\bmarket(s|ed|ing)?\b|commerciali|industrial[- ]scale|scale-?up|demonstration plant|pilot plant|business|investor|offtake|supply chain|value chain|price',
    'politica_bioeconomia': r'bioeconom|\bpolic(y|ies)\b|regulat|incentive|circular economy|subsid',
    'materia_prima': r'lignocellul|bagasse|waste|residue|by-?product|molasses|glycerol|whey|food waste|bread|straw|stover|crude glycerol|municipal',
    'purificacion': r'downstream|purificat|recover(y|ed)|separation|crystalli|electrodialy|extraction|membrane',
    'derivados': r'1,4-butanediol|\bBDO\b|polybutylene succinate|\bPBS\b|polyurethane|plasticizer|tetrahydrofuran|gamma-butyrolactone|\bGBL\b',
}
THEMES = {k: re.compile(v, re.I) for k, v in THEMES.items()}
# Señales de que el ácido succínico es incidental (farmacia, clínica, alimentos analíticos, etc.)
OFF = re.compile(r'patient|clinical|tumou?r|cancer|mice|\bmouse\b|\brats?\b|in vivo|disease|metabolom|serum|plasma|urine|gut microbi|'
                 r'drug delivery|cocrystal|co-crystal|tablet|wine|beer|sake|cheese|meat|silage|rumen|soil|corrosion|'
                 r'battery|electrolyte additive|perovskite|nanoparticle|hydrogel|dental|cosmetic formulation|mitochondri', re.I)
ECON_CORE = ('TEA_costos', 'LCA_ambiente', 'mercado_comercial', 'politica_bioeconomia')

res = []
for i, r in enumerate(rows, 1):
    title = r['Title']; ab = r['Abstract'] if 'No abstract' not in r['Abstract'] else ''
    kw = r['Author Keywords'] + '; ' + r['Index Keywords']
    text = f'{title}. {ab}'
    n_sa_title = len(SA.findall(title)); n_sa = len(SA.findall(text))
    th = {k: len(p.findall(text)) for k, p in THEMES.items()}
    th_title = [k for k, p in THEMES.items() if p.search(title)]
    econ = sum(th[k] for k in ECON_CORE)
    off = len(OFF.findall(text))
    prod = bool(SA_PROD.search(text))
    # Reglas
    econ_title = any(k in ECON_CORE for k in th_title)
    if off >= 3 and not econ_title:
        cls, why = 'Excluir probable', 'Contexto biomédico/alimentario/materiales'
    elif (n_sa_title or n_sa >= 3) and prod and (econ >= 2 or econ_title) and off <= 1:
        cls, why = 'Incluir probable', 'Foco en producción de AS + dimensión económica/mercado/ambiental'
    elif n_sa >= 1 and econ >= 4 and off == 0:
        cls, why = 'Revisar', 'AS como uno de varios productos en análisis económico/ambiental'
    elif n_sa_title == 0 and n_sa <= 1:
        cls, why = 'Excluir probable', 'AS solo mencionado de paso'
    elif econ == 0:
        cls, why = 'Excluir probable', 'Sin dimensión económica, de mercado ni ambiental'
    elif econ == 1 and r['Document Type'] != 'Review' and not econ_title:
        cls, why = 'Excluir probable', 'Estudio técnico; la dimensión económica es solo una mención'
    else:
        cls, why = 'Revisar', 'Señales mixtas'
    res.append(dict(id=i, year=r['Year'], title=title, source=r['Source title'], doctype=r['Document Type'],
                    cited=int(r['Cited by'] or 0), doi=r['DOI'], cls=cls, why=why,
                    themes='; '.join(k for k, v in th.items() if v), econ=econ, n_sa=n_sa, off=off,
                    abstract=ab, kw=kw))
json.dump(res, open(out, 'w'), ensure_ascii=False)
c = collections.Counter(x['cls'] for x in res); print(c)
for k in THEMES: print(k, sum(1 for x in res if x['cls']!='Excluir probable' and k in x['themes']))
