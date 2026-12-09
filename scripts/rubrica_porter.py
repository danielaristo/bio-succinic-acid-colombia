"""Anchored scoring rubric for Porter's five forces (bio-SA market), scores,
sensitivity analysis and Excel export.

Run: /usr/local/bin/python3.12 rubrica_porter.py <out.xlsx> <out.json>
Each force is decomposed into four indicators drawn from the determinants in
Porter (2008). Each indicator is scored 1-5 against explicit anchors for 1, 3
and 5 (2 and 4 are intermediate). Higher score = more intense force = less
attractive for the entrant. Force score = unweighted mean of its indicators.
G = global (international) market; N = Colombian market for a domestic entrant.
"""
import json, sys
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

# (code, indicator, anchor 1, anchor 3, anchor 5, G, N, evidence G, evidence N, sources)
RUBRIC = {
 'Threat of new entrants': [
  ('E1', 'Capital requirements and scale economies',
   'Minimum efficient plant > USD 100 million', 'USD 20-100 million', '< USD 20 million',
   1, 1,
   'Commercial plant of 30,000 t/year required USD 147 million in fixed capital',
   'Same technology and scale; no domestic plant to share infrastructure yet',
   'Li and Mupondwa (2021)'),
  ('E2', 'Proprietary technology (strains, processes)',
   'Core strains and processes patented and not licensable', 'Patented but available under licence',
   'Mature, unprotected technology',
   3, 3,
   'Incumbent patents on strains, fermentation and purification; licensing has been offered by technology holders',
   'All technology would be licensed from foreign holders',
   'Document review; company profiles (Table 4)'),
  ('E3', 'Expected incumbent reaction and industry track record',
   'Recent failures or exits and incumbents with idle capacity', 'Stable incumbents, mixed track record',
   'Growing market, no exits, no dominant incumbent',
   1, 2,
   'Only 2 of 13 profiled producers report active biological production; BioAmber failed; idle or historical capacity',
   'No domestic incumbents, but a dominant import origin (China, 76% of volume in 2023-2025) sets the price reference',
   'Company profiles (Table 4); Trade Map (Table 5)'),
  ('E4', 'Access to distribution channels and regulatory approvals',
   'Channels controlled by incumbents and lengthy mandatory approvals',
   'Channels through distributors; approvals required in some segments',
   'Open channels and no approvals required',
   3, 3,
   'B2B sales through distributors and offtake contracts; food, pharma and cosmetic grades need approvals',
   'Imports reach buyers through distributors; INVIMA approval required for food, pharmaceutical and cosmetic niches',
   'Document review; Section 4.2'),
 ],
 'Bargaining power of buyers': [
  ('B1', 'Price sensitivity of buyers',
   'Specialty input bought for function or certification', 'Mixed portfolio of bulk and specialty uses',
   'Commodity input bought mainly on price',
   4, 4,
   'Polymers, polyurethanes, resins and coatings dominate demand and are price-sensitive; pharma and cosmetics value purity',
   'Domestic buyers of plastics, packaging and food are price-sensitive; specialty grades also imported',
   'Section 4.3; unit values (Section 4.5)'),
  ('B2', 'Availability of equivalent supply and switching costs',
   'Few suppliers and high switching costs', 'Some alternatives with moderate switching costs',
   'Drop-in equivalent supply widely available',
   4, 4,
   'Petrochemical succinic acid is chemically identical (drop-in) and widely available',
   'Chinese supply entered at USD 1,836/t in 2025, close to bulk quotations',
   'Silva et al. (2025); ITC (2026)'),
  ('B3', 'Buyer concentration relative to suppliers',
   'Many small, fragmented buyers', 'Mix of large and small buyers', 'Few large buyers absorb most volume',
   3, 4,
   'Large chemical groups and PBS/BDO producers coexist with many specialty users',
   'Few domestic buyers, supplied by imports (about 1,000 t/year)',
   'Section 4.3; Table 5'),
  ('B4', 'Credible threat of backward integration',
   'Buyers cannot integrate backwards', 'Some buyers integrated or able to',
   'Major buyers already produce the input',
   3, 2,
   'Integration into BDO and PBS by producers such as C LAND',
   'Domestic buyers are converters and formulators without fermentation capacity',
   'Company profiles (Table 4)'),
 ],
 'Bargaining power of suppliers': [
  ('S1', 'Concentration of technology suppliers (strains, enzymes, equipment)',
   'Many alternative providers', 'Several providers, some proprietary',
   'Few licensors imposing long-term contracts',
   4, 5,
   'Licensors of strains, enzymes and patented processes impose long-term contracts',
   'All strains, enzymes, equipment and standards are of foreign origin',
   'Document review; Table 2 (technology gap restraint)'),
  ('S2', 'Availability of biomass feedstock',
   'Abundant feedstock with alternative sources', 'Available but seasonal or contested',
   'Scarce feedstock with no alternatives',
   2, 3,
   'Glucose and sugars are widely traded; residual biomass is a growing option',
   'Palm oil residues, sugarcane bagasse (about 6.6 million t in 2025, already used for paper and energy), molasses and marketplace organic waste are available but partly used',
   'Fedepalma (2024); Asocaña (2026); MinAmbiente and MinAgricultura (2022)'),
  ('S3', 'Concentration of feedstock suppliers',
   'Many competing feedstock sellers', 'Moderately concentrated supply',
   'Few suppliers control feedstock access',
   2, 4,
   'Global sugar and starch markets have many sellers',
   'Twelve sugar mills (13 plants) process the cane of the Cauca River valley and control bagasse and molasses',
   'Asocaña (2026)'),
  ('S4', 'Weight of energy and utility inputs in cost',
   'Minor share of cost', 'Relevant share with some price risk', 'Dominant share with high price risk',
   3, 3,
   'Electricity and heat are the main life cycle hotspots; purification is energy-intensive',
   'Same process requirements under Colombian tariffs',
   'Mancini et al. (2022); Shaji et al. (2021)'),
 ],
 'Threat of substitutes': [
  ('T1', 'Relative price of the substitute',
   'Bio-SA cheaper than the substitute', 'Cost parity (gap within 10%)',
   'Substitute more than 25% cheaper',
   5, 5,
   'Bio-SA costs and minimum selling prices USD 2.23-2.50/kg versus USD 1.59-1.77/kg for petrochemical SA in 2023 (gap 26-57%)',
   'Chinese imports at USD 1,836/t in 2025',
   'Li and Mupondwa (2021); Stylianou et al. (2020); Silva et al. (2025); ITC (2026)'),
  ('T2', 'Buyer switching costs to the substitute',
   'Switching requires requalification or reformulation', 'Partial reformulation',
   'Drop-in substitution at no cost',
   4, 4,
   'Petrochemical SA is drop-in; functional substitutes (adipic acid, PLA, citric acid) require reformulation',
   'Same as global; buyers already use imported product',
   'Section 4.3'),
  ('T3', 'Number and maturity of functional substitutes',
   'No established substitutes', 'Some substitutes in some applications',
   'Mature substitutes in all main applications',
   4, 4,
   'Adipic acid in polyurethanes and plasticizers; PLA and other polyesters versus PBS; citric and malic acids as acidulants',
   'Same substitutes available through imports',
   'Section 4.3'),
  ('T4', 'Premium or mandates for bio-based origin',
   'Mandates or premiums that neutralize the price gap', 'Voluntary premiums in some markets',
   'No premium, mandate or incentive',
   3, 5,
   'Voluntary certification (ISCC PLUS) and green procurement in Europe; no mandates',
   'No specific standards or tax incentives for bio-based chemicals in Colombia',
   'Roquette Frères (2025); Table 2 (regulatory restraint)'),
 ],
 'Rivalry among competitors': [
  ('R1', 'Number and balance of competitors',
   'No domestic competitors', 'Few competitors of different size',
   'Many competitors of similar size',
   4, 1,
   'Large chemical groups and Asian petrochemical producers compete with two active biological producers',
   'No domestic producers; the market is supplied by imports',
   'Company profiles (Table 4); Table 5'),
  ('R2', 'Market growth',
   'Fast growth (> 10%/year)', 'Moderate growth (3-10%/year)', 'Stagnant or declining market',
   3, 2,
   'Global market growing about 6.7% a year (Silva et al., 2025), while supply has consolidated: capacity installed in 2010-2018 is historical or nominal',
   'Average annual Colombian imports rose from about 450 t in 2013-2017 to about 1,040 t in 2023-2025',
   'Silva et al. (2025); company profiles; Trade Map (Table 5)'),
  ('R3', 'Fixed costs, idle capacity and exit barriers',
   'Low fixed costs and no idle capacity', 'Moderate fixed costs', 'High fixed costs, idle capacity and specific assets',
   5, 1,
   'Capital-intensive plants, idle capacity and specific assets; Asian capacity expansion',
   'No installed domestic capacity',
   'Li and Mupondwa (2021); company profiles'),
  ('R4', 'Product differentiation',
   'Highly differentiated products', 'Differentiation by grade or certification',
   'Undifferentiated commodity',
   4, 3,
   'Mostly commodity; differentiation only through certification and footprint',
   'Bulk Chinese grades (USD 1,836/t) coexist with US specialty grades (USD 5,260/t)',
   'Roquette Frères (2025); ITC (2026)'),
 ],
}
FORCES = list(RUBRIC)
SHORT = {'Threat of new entrants': 'Entrants', 'Bargaining power of buyers': 'Buyers',
         'Bargaining power of suppliers': 'Suppliers', 'Threat of substitutes': 'Substitutes',
         'Rivalry among competitors': 'Rivalry'}
# Scores of the original (holistic) assessment, for comparison
ORIGINAL_G = {'Threat of new entrants': 3, 'Bargaining power of buyers': 3,
              'Bargaining power of suppliers': 4, 'Threat of substitutes': 4, 'Rivalry among competitors': 5}


def scores(ctx):
    k = 5 if ctx == 'G' else 6
    return {f: np.array([row[k] for row in RUBRIC[f]], float) for f in FORCES}


def force_means(sc, w=None):
    return {f: float(np.average(sc[f], weights=None if w is None else w[f])) for f in FORCES}


def sensitivity(ctx, n=10000, seed=2026):
    base = scores(ctx)
    bm = force_means(base)
    rank_base = sorted(FORCES, key=lambda f: -bm[f])
    # 1) one-at-a-time +/-1 on each indicator
    oat = {}
    for f in FORCES:
        lo, hi = [], []
        for i in range(4):
            for d, store in ((-1, lo), (1, hi)):
                s = {g: v.copy() for g, v in base.items()}
                s[f][i] = np.clip(s[f][i] + d, 1, 5)
                store.append(force_means(s)[f])
        oat[f] = (min(lo), max(hi))
    # 2) leave one indicator out
    loo = {f: (min(np.delete(base[f], i).mean() for i in range(4)),
               max(np.delete(base[f], i).mean() for i in range(4))) for f in FORCES}
    # 3) Monte Carlo: each indicator shifted by -1/0/+1 (p = .25/.50/.25, clipped),
    #    and indicator weights drawn from a flat Dirichlet within each force
    rng = np.random.default_rng(seed)
    sims = {f: np.empty(n) for f in FORCES}
    first = {f: 0 for f in FORCES}
    same_top2 = 0
    for t in range(n):
        m = {}
        for f in FORCES:
            s = np.clip(base[f] + rng.choice([-1, 0, 1], 4, p=[.25, .5, .25]), 1, 5)
            w = rng.dirichlet(np.ones(4))
            m[f] = float(s @ w)
            sims[f][t] = m[f]
        top = max(FORCES, key=lambda f: m[f])
        first[top] += 1
        if set(sorted(FORCES, key=lambda f: -m[f])[:2]) == set(rank_base[:2]):
            same_top2 += 1
    mc = {f: (float(np.median(sims[f])), float(np.percentile(sims[f], 5)),
              float(np.percentile(sims[f], 95)), first[f] / n) for f in FORCES}
    return {'base': bm, 'rank': rank_base, 'oat': oat, 'loo': loo, 'mc': mc,
            'p_same_top2': same_top2 / n, 'n': n}


def label(x):
    return ('Low' if x < 1.8 else 'Moderate-low' if x < 2.6 else 'Moderate' if x < 3.4
            else 'High' if x < 4.2 else 'Very high')


def main(out_xlsx, out_json):
    res = {c: sensitivity(c) for c in ('G', 'N')}
    wb = Workbook()
    H = Font(bold=True, color='FFFFFF'); HF = PatternFill('solid', fgColor='1F4E79')
    thin = Side(style='thin', color='BBBBBB'); B = Border(top=thin, bottom=thin, left=thin, right=thin)
    wrap = Alignment(wrap_text=True, vertical='top')

    def sheet(ws, head, rows, widths):
        ws.append(head)
        for c in ws[1]:
            c.font, c.fill, c.alignment, c.border = H, HF, wrap, B
        for r in rows:
            ws.append(r)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment, c.border = wrap, B
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = 'A2'

    ws = wb.active; ws.title = 'Rubric'
    rows = []
    for f in FORCES:
        for code, ind, a1, a3, a5, g, n, eg, en, src in RUBRIC[f]:
            rows.append([f, code, ind, a1, a3, a5, g, n, eg, en, src])
    sheet(ws, ['Force', 'Code', 'Indicator', 'Anchor 1 (low)', 'Anchor 3', 'Anchor 5 (high)',
               'Score global', 'Score Colombia', 'Evidence (global)', 'Evidence (Colombia)', 'Sources'],
          rows, [22, 6, 30, 28, 28, 28, 9, 9, 45, 45, 30])

    ws = wb.create_sheet('Force scores')
    rows = []
    for f in FORCES:
        g, n = res['G']['base'][f], res['N']['base'][f]
        rows.append([f, ORIGINAL_G[f], round(g, 2), label(g), round(n, 2), label(n)])
    sheet(ws, ['Force', 'Original holistic score (global)', 'Rubric score global', 'Level global',
               'Rubric score Colombia', 'Level Colombia'], rows, [30, 16, 14, 16, 14, 16])
    ws.append([]); ws.append(['Force score = unweighted mean of four indicators (1-5). Levels: <1.8 low; 1.8-2.6 moderate-low; '
                             '2.6-3.4 moderate; 3.4-4.2 high; >=4.2 very high. Higher = more intense force (less attractive).'])

    ws = wb.create_sheet('Sensitivity')
    rows = []
    for c, name in (('G', 'Global'), ('N', 'Colombia')):
        r = res[c]
        for f in FORCES:
            o, l, m = r['oat'][f], r['loo'][f], r['mc'][f]
            rows.append([name, f, round(r['base'][f], 2), f'{o[0]:.2f}-{o[1]:.2f}', f'{l[0]:.2f}-{l[1]:.2f}',
                         round(m[0], 2), f'{m[1]:.2f}-{m[2]:.2f}', round(100 * m[3], 1)])
    sheet(ws, ['Context', 'Force', 'Base score', 'One-at-a-time +/-1 range', 'Leave-one-indicator-out range',
               'Monte Carlo median', 'Monte Carlo 90% interval', 'P(most intense force) %'],
          rows, [10, 30, 10, 16, 18, 12, 16, 14])
    ws.append([])
    for c, name in (('G', 'Global'), ('N', 'Colombia')):
        ws.append([f'{name}: probability that the two most intense forces are the same pair as in the base case = '
                   f'{100 * res[c]["p_same_top2"]:.1f}% ({res[c]["n"]:,} draws; indicator shifts of -1/0/+1 with '
                   f'p = .25/.50/.25 and flat Dirichlet weights; seed 2026)'])

    ws = wb.create_sheet('Second rater form')
    rows = [[f, code, ind, a1, a3, a5, None, None, None] for f in FORCES
            for code, ind, a1, a3, a5, *_ in RUBRIC[f]]
    sheet(ws, ['Force', 'Code', 'Indicator', 'Anchor 1 (low)', 'Anchor 3', 'Anchor 5 (high)',
               'Score global (1-5)', 'Score Colombia (1-5)', 'Justification / source'],
          rows, [22, 6, 30, 28, 28, 28, 12, 12, 45])
    ws.append([])
    ws.append(['Instructions: score each indicator independently, without looking at the Rubric sheet scores. '
               'Use 2 and 4 for intermediate cases. Agreement with the first rater can then be measured with '
               'a quadratic-weighted kappa over the 40 scores.'])
    wb.save(out_xlsx)

    out = {c: {'base': res[c]['base'], 'rank': res[c]['rank'], 'p_same_top2': res[c]['p_same_top2'],
               'mc': res[c]['mc'], 'oat': res[c]['oat'], 'loo': res[c]['loo']} for c in res}
    out['rubric'] = {f: [list(r) for r in RUBRIC[f]] for f in FORCES}
    json.dump(out, open(out_json, 'w'), indent=1, ensure_ascii=False)
    for c in res:
        print(c, {SHORT[f]: round(v, 2) for f, v in res[c]['base'].items()})
        print('  rank', [SHORT[f] for f in res[c]['rank']], 'P(top2 same)', round(res[c]['p_same_top2'], 3))
        for f in FORCES:
            m = res[c]['mc'][f]
            print(f'  {SHORT[f]:12s} OAT {res[c]["oat"][f][0]:.2f}-{res[c]["oat"][f][1]:.2f}  '
                  f'MC {m[0]:.2f} [{m[1]:.2f}-{m[2]:.2f}] P1 {100*m[3]:.1f}%')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
