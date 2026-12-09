import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

out = sys.argv[1]
HEAD, BODY, EDGE, TXT, GREY = '#2F4B66', '#F3F5F7', '#4A5568', '#1F2933', '#8A96A3'
plt.rcParams['font.family'] = 'DejaVu Serif'

# ---------------- Figura 1: diseño metodológico (actualizada) ----------------
fig = plt.figure(figsize=(30, 13.8), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 3000); ax.set_ylim(1380, 0); ax.axis('off')
fases = [
    ('Phase 1', 'Design', ['Producer variable matrix', 'Characterization form', '(2 dimensions,', '20 variables)']),
    ('Phase 2', 'Collection', ['Document review', 'Systematic review', '(Web of Science, Scopus)', 'Trade Map (ITC)', 'HS subheading 2917.19']),
    ('Phase 3', 'Systematization', ['13 company profiles', '25 drivers', '26 restraints', '155 studies coded', 'Series 2003–2025']),
    ('Phase 4', 'Analysis', ['Weight of evidence', "Porter's five forces", 'Segmentation', 'Foreign trade', 'Company profiles']),
    ('Phase 5', 'Foresight', ['Scenarios 2026–2030', 'Recommendations', 'Status update', 'November 2026']),
]
w, gap, x0 = 530, 66, 56
for i, (f, n, lines) in enumerate(fases):
    x = x0 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, 420), w, 780, boxstyle='round,pad=0,rounding_size=28', fc=BODY, ec=EDGE, lw=3))
    ax.add_patch(FancyBboxPatch((x, 145), w, 290, boxstyle='round,pad=0,rounding_size=28', fc=HEAD, ec=HEAD, lw=0))
    ax.text(x + w / 2, 222, f, ha='center', va='center', color='white', fontsize=34, fontweight='bold')
    ax.text(x + w / 2, 348, n, ha='center', va='center', color='white', fontsize=31)
    top, bot = 520, 1110
    step = (bot - top) / (len(lines) - 1)
    for j, t in enumerate(lines):
        ax.text(x + w / 2, top + j * step, t, ha='center', va='center', color=TXT, fontsize=23)
    if i < 4:
        ax.add_patch(FancyArrowPatch((x + w + 8, 805), (x + w + gap - 8, 805), arrowstyle='-|>', mutation_scale=40, color=EDGE, lw=5))
ax.add_patch(FancyArrowPatch((330, 1235), (2700, 1235), arrowstyle='<|-|>', mutation_scale=30, color=GREY, lw=3))
ax.text(1500, 1320, 'Source triangulation; discrepancies reported as ranges', ha='center', va='center',
        color='#4A5568', fontsize=27, style='italic')
fig.savefig(f'{out}/fig1_en.png', dpi=100); plt.close(fig)

# ---------------- Figura 2: diagrama de flujo PRISMA ----------------
fig = plt.figure(figsize=(26, 19), dpi=100)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 2600); ax.set_ylim(1900, 0); ax.axis('off')

def box(x, y, w, h, lines, bold_first=False, fs=30):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=14', fc=BODY, ec=EDGE, lw=3))
    n = len(lines); lh = 50
    y0 = y + h / 2 - (n - 1) * lh / 2
    for k, t in enumerate(lines):
        ax.text(x + 40 if not t.startswith('§') else x + 40, y0 + k * lh, t.lstrip('§'), ha='left', va='center', color=TXT,
                fontsize=fs, fontweight='bold' if (bold_first and k == 0) else 'normal')

def stage(y, h, label):
    ax.add_patch(FancyBboxPatch((40, y), 150, h, boxstyle='round,pad=0,rounding_size=14', fc=HEAD, ec=HEAD))
    ax.text(115, y + h / 2, label, ha='center', va='center', color='white', fontsize=32, fontweight='bold', rotation=90)

def arrow(p, q):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=38, color=EDGE, lw=4))

ax.text(1300, 60, 'Identification of studies via databases', ha='center', va='center', color=TXT, fontsize=36, fontweight='bold')
stage(120, 420, 'Identification')
box(240, 140, 1100, 380, ['Records identified (8 December 2026):', '   Scopus (n = 795)', '   Web of Science (n = 670)',
                          '   Total (n = 1,465)'], fs=31)
box(1500, 140, 1040, 380, ['Records removed before screening:', '   Duplicates by DOI (n = 441)', '   Duplicates by title (n = 5)',
                           '   Total (n = 446)'], fs=31)
arrow((1340, 330), (1500, 330))
stage(640, 760, 'Screening')
box(240, 700, 1100, 300, ['Records screened by title,', 'abstract and keywords', '(n = 1,019)'], fs=31)
box(1500, 660, 1040, 560, ['Records excluded (n = 864):', '   Succinic acid mentioned', '   only in passing (n = 551)',
                           '   Technical studies without an', '   economic, market, environmental', '   or policy dimension (n = 156)',
                           '   Out of scope: biomedical,', '   food, materials (n = 156)', '   Retracted article (n = 1)'], fs=29)
arrow((790, 520), (790, 700))
arrow((1340, 850), (1500, 850))
stage(1500, 340, 'Included')
box(240, 1520, 1100, 300, ['Studies included in the', 'content analysis (n = 155):', '   124 articles and 31 reviews'], fs=31)
arrow((790, 1000), (790, 1520))
fig.savefig(f'{out}/fig2_prisma_en.png', dpi=100); plt.close(fig)
print('ok')
