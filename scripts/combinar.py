"""Une el cribado de Scopus con los registros exclusivos de WoS (con ajustes manuales)."""
import json, sys
sc = json.load(open(sys.argv[1])); wo = json.load(open(sys.argv[2])); fu = json.load(open(sys.argv[3]))
en_wos = set(fu['scopus_ids_en_wos'])

W_INCLUIR = {87, 104, 118, 120}   # revisión manual de títulos
W_RETRACTADO = {58}
for x in sc:
    x['base'] = 'Scopus + WoS' if x['id'] in en_wos else 'Scopus'
    x['id'] = f"S{x['id']}"
for x in wo:
    i = x['id']; x['base'] = 'WoS'; x['id'] = f'W{i}'
    if i in W_RETRACTADO:
        x['sug'], x['why'] = 'Excluir', 'Artículo retractado'
    elif i in W_INCLUIR:
        x['sug'], x['why'] = 'Incluir', 'Revisión manual del título: AS en análisis económico/ambiental/de mercado'
    elif x['cls'] == 'Incluir probable' or x['cls'] == 'Revisar':
        x['sug'], x['why'] = 'Excluir', 'Estudio técnico (cepas, catálisis, proceso) sin dimensión económica sustantiva'
    else:
        x['sug'] = 'Excluir'
todo = sc + wo
json.dump(todo, open(sys.argv[4], 'w'), ensure_ascii=False)
inc = [x for x in todo if x['sug'] == 'Incluir']
print('únicos', len(todo), '| incluir', len(inc), '| de ellos solo WoS', sum(x['base'] == 'WoS' for x in inc),
      '| en ambas', sum(x['base'] == 'Scopus + WoS' for x in inc))
