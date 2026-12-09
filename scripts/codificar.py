"""Codificación por diccionario de los registros incluidos frente a las 12 categorías
(6 impulsores, 6 restricciones) de la Tabla 4 del artículo. Unidad: título + resumen + palabras clave de autor.
Un registro aporta evidencia a una categoría si contiene al menos un término de su diccionario."""
import json, re, sys, collections

CODEBOOK = {
 # ---------------- IMPULSORES ----------------
 'I1 Político-institucional': r"\bpolic(y|ies)\b|(bioeconom\w*|circular economy)[^.]{0,40}(initiative|strateg|polic|goal|target|agenda|plan)|green deal|renewable energy directive|\bmandate|incentive|subsid|carbon (tax|pric)|legislat|government|single-use plastic|public (support|funding)",
 'I2 Disponibilidad de biomasa': r"\bwastes?\b|(agricultural|agro-?industrial|crop|forest|food|organic|lignocellulosic|biomass|processing) (residue|by-?product)|by-?products? (of|from) the|side[- ]stream|lignocellul|bagasse|molasses|straw|stover|glycerol|whey|\bpalm|cassava|coffee|\brice\b|sugarcane|sugar beet|sorghum|\bcorn\b|wheat|fruit|vegetable|pomace|second[- ]generation|\b2G\b|low[- ]cost (substrate|feedstock|carbon source|raw material)|non-food",
 'I3 Demanda de químicos sostenibles': r"bioplastic|biodegradable|polybutylene succinate|\bPBS\b|1,4-butan\w*|\bBDO\b|tetrahydrofuran|polyurethane|polyester|(market|demand) (growth|size|potential)|growing (market|demand)|future market|near-term market|market (potential|price|value|opportunit)|(final|demand) markets|replac\w* (the )?(traditional |conventional )?(petro|fossil)|substitut\w* (for )?(petro|fossil)|drop-in|commerciali[sz]ation of",
 'I4 Tecnológicos': r"metabolic(ally)? engineer|genetic(ally)? engineer|engineered (strain|microorganism|E\. coli|yeast)|strain (improvement|development|engineering)|process intensif|continuous (fermentation|process|operation)|in[- ]situ|pilot[- ]scale|pilot plant|scale-?up|(downstream|recovery|purification) (technolog|innovation|method)|recovery and purification|improv(ed|ement|ing) (the )?(yield|productivity|titer|titre|recovery|purity)|high(er|est)?[- ](titer|titre|yield|productivity)|novel (process|technology|route|approach|biorefinery)|emerging technolog|solid state fermentation",
 'I5 Ambiental': r"greenhouse|\bGHG\b|emission|carbon footprint|global warming|CO2[- ]?eq|life[- ]cycle|\bLCA\b|environmental (benefit|impact|performance|sustainab|assessment)|non-renewable energy|fossil (energy|resource)|CO2 (fixation|sequestration|capture|utili[sz]ation|uptake)|carbon (capture|sequestration|neutral)|decarboni",
 'I6 Económico-social': r"\bjobs?\b|employment|\brural|socio-?economic|social (impact|benefit|aspect)|regional development|income|revenue|co-?products?|value[- ]added|added[- ]value|high[- ]value|diversif|profitab|economic(ally)? (feasib|viab|attractive|competitive)|industrial symbiosis",
 # ---------------- RESTRICCIONES ----------------
 'R1 Infraestructura y logística': r"logistic|transport(ation)? (cost|distance)|transportation|supply chain|collection|storage|infrastructure|(plant|facility) location|plant site|seasonal|feedstock (supply|availability|logistics|variab)|variability|spatial|siting|existing (mill|plant|facilit|sugar)|\bmills?\b|retrofit|annexed",
 'R2 Costos': r"capital (cost|investment|expenditure)|\bCAPEX\b|investment cost|total capital|production cost|operating cost|\bOPEX\b|minimum (selling|sale) price|\bMSP\b|cost of (production|purification|separation|recovery)|(downstream|purification|separation|recovery) (processing )?cost|expensive|high cost|cost[- ]intensive|\bNPV\b|net present value|internal rate of return|\bIRR\b|payback|break-?even|feedstock (cost|price)|techno-?economic|economic (analys|assess|evaluat)|cost (analys|estimat|reduction)|reducing costs|life cycle costing|unit cost|\$\s?\d|USD|US\$|€",
 'R3 Competencia petroquímica': r"petrochemical|petroleum|fossil[- ]based|petro-?based|oil price|crude oil|maleic anhydride|conventional (route|process|production|chemical)|fossil (route|counterpart|alternative|feedstock)|compet(e|ing|itive|itiveness) (with|against)|cost[- ]competitive|price of (oil|petroleum)|natural gas",
 'R4 Brecha tecnológica': r"patent|licen[cs]|technology readiness|\bTRL\b|bottleneck|technical (challenge|barrier|hurdle)|scale-?up (challenge|issue|risk|problem)|commerciali[sz]ation (challenge|barrier|hurdle)|immature|(remain|remains|major|key|main|several) challeng|challenges? (still|remain)|limitation|hurdle|hinder|critical issue|laborator(y|ies)[- ]scale|lab[- ]scale|still (being )?develop|by-?product formation|low (titer|titre|yield|productivity)",
 'R5 Marco regulatorio y estándares': r"regulatory (?!(changes?|genes?|networks?|proteins?|elements?|mechanisms?|regions?|pathways?|sequences?))|(?<!pH)(?<!pH )(?<!pH-)(?<!gene )(?<!redox )(?<!metabolic )\bregulations?\b|standardi[sz]|\bstandards\b|quality standard|certific|approval|\bGRAS\b|(food|pharmaceutical|polymer)[- ]grade|purity requirement|required purity|to be marketed|accounting (method|rule)|allocation (method|procedure)|methodological (choice|practice)|co-?product handling",
 'R6 Percepción y aceptación del mercado': r"acceptance|perception|awareness|willingness to pay|customer|off-?take|\bbuyers?\b|(demand|market) (uncertaint|risk|volatil)|market (adoption|penetration|failure|entry)|\badoption|investors?\b|(investment|financial|economic) risk",
}
CB = {k: re.compile(v, re.I) for k, v in CODEBOOK.items()}

def code(x):
    text = f"{x['title']}. {x['abstract']}. {x['kw']}"
    hits = {}
    for k, p in CB.items():
        m = sorted(set(t.group(0).lower() for t in p.finditer(text)))
        if m: hits[k] = m
    return hits

if __name__ == '__main__':
    r = json.load(open(sys.argv[1]))
    inc = [x for x in r if x['sug'] == 'Incluir']
    for x in inc:
        h = code(x); x['codes'] = {k: 1 if k in h else 0 for k in CODEBOOK}; x['terms'] = h
    json.dump(inc, open(sys.argv[2], 'w'), ensure_ascii=False)
    print(len(inc), 'registros')
    for k in CODEBOOK:
        n = sum(x['codes'][k] for x in inc); print(f'{k:42s} {n:4d}  {100*n/len(inc):5.1f}%')
    print('sin resumen:', sum(1 for x in inc if not x['abstract']))
