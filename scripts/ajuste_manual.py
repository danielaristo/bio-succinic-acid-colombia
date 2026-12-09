"""Ajustes manuales por título sobre la preclasificación automática (2026-12-08).
Criterio: se incluye si el ácido succínico (AS) se analiza en su dimensión económica,
de mercado, comercialización/escalamiento, ambiental (LCA/GEI) o de política, aunque
sea uno de varios productos de una biorrefinería. Se excluyen estudios puramente técnicos
(cepas, catálisis, cinética) y contextos biomédicos, alimentarios o de materiales."""
import json, sys
r = json.load(open(sys.argv[1]))

INCLUIR = {17, 119, 651, 5, 15, 20, 52, 71, 139, 145, 146, 180, 183, 206, 215, 231, 262, 263, 267, 269, 275, 316, 319,
           322, 339, 341, 363, 372, 406, 407, 413, 418, 442, 453, 457, 483, 502, 506, 535, 548, 557, 585,
           598, 614, 615, 616, 618, 626, 631, 692, 694, 698, 711, 712, 727, 730, 758, 766, 771, 785, 793}
EXCLUIR_TECNICO = {11, 16, 28, 48, 76, 97, 143, 153, 182, 228, 270, 279, 291, 294, 299, 303, 328, 360, 398,
                   399, 433, 455, 482, 484, 525, 575, 630, 642, 648, 655, 671, 674, 678, 719, 731, 737, 757,
                   # del grupo "Revisar"
                   156, 175, 196, 208, 217, 223, 234, 241, 249, 256, 402, 450, 460, 461, 487, 522, 533, 783,
                   194, 243, 493, 633, 687}
EXCLUIR_OTRO = {51, 59, 61, 77, 99, 102, 113, 133, 166, 173, 202, 516, 568, 578, 582, 623, 638, 763, 774, 776}

for x in r:
    i = x['id']
    if i in INCLUIR:
        x['sug'], x['why'] = 'Incluir', 'Revisión manual del título: AS en análisis económico/ambiental/de mercado'
    elif i in EXCLUIR_TECNICO:
        x['sug'], x['why'] = 'Excluir', 'Estudio técnico (cepas, catálisis, proceso) sin dimensión económica sustantiva'
    elif i in EXCLUIR_OTRO:
        x['sug'], x['why'] = 'Excluir', 'Fuera de tema (biomédico, alimentos, materiales u otro producto)'
    elif x['cls'] == 'Incluir probable':
        x['sug'] = 'Incluir'
    elif x['cls'] == 'Excluir probable':
        x['sug'] = 'Excluir'
    else:
        x['sug'] = 'Revisar'
json.dump(r, open(sys.argv[2], 'w'), ensure_ascii=False)
import collections
print(collections.Counter(x['sug'] for x in r))
