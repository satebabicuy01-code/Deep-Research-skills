"""Charts & schematic maps for the BSD Plaza / Ararasa study (static PNG, light mode, validated default palette)."""
import os, json, math, csv, collections, glob, re
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image, ImageDraw, ImageEnhance, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, 'assets', 'charts'); os.makedirs(FIG, exist_ok=True)
AUTO = os.path.join(ROOT, 'assets', 'auto')
RAW = os.path.join(ROOT, 'data', 'raw')
S1, S2, S3, S4 = '#257de0', '#f47230', '#00b894', '#f2a600'
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': INK2,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 200})

def save(fig, name):
    fig.savefig(os.path.join(FIG, name), bbox_inches='tight', facecolor='white'); plt.close(fig)

def hbars(ax, labels, vals, color, highlight=None, fmt='{:.0f}%', xmax=100):
    y = range(len(labels))[::-1]
    cols = [S2 if (highlight and l in highlight) else color for l in labels]
    ax.barh(list(y), vals, color=cols, height=0.55, edgecolor='white', linewidth=2)
    ax.set_yticks(list(y)); ax.set_yticklabels(labels)
    for yi, v in zip(y, vals): ax.text(v + xmax * 0.015, yi, fmt.format(v), va='center', color=INK, fontsize=9)
    ax.set_xlim(0, xmax); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0)

# 1. Colliers occupancy by grade, Q1 2025 (two panels, same scale)
fig, axs = plt.subplots(1, 2, figsize=(9, 2.8), sharex=True)
hbars(axs[0], ['Premium', 'Middle-upper', 'Middle', 'Middle-lower'], [86, 88, 71, 50], S1, highlight={'Middle-lower'})
axs[0].set_title('Jakarta', loc='left', color=INK, fontsize=10, fontweight='bold')
hbars(axs[1], ['Middle-upper', 'Middle', 'Middle-lower'], [84, 70, 62], S1, highlight={'Middle-lower'})
axs[1].set_title('Greater Jakarta (Bodetabek)', loc='left', color=INK, fontsize=10, fontweight='bold')
for a in axs: a.set_xlabel('Occupancy rate, Q1 2025')
save(fig, 'C1_colliers_occupancy_grade.png')

# 2. Knight Frank leased vs strata occupancy, 1H 2023 (Jakarta)
fig, ax = plt.subplots(figsize=(4.6, 1.9))
hbars(ax, ['Leased malls\n(single owner)', 'Strata-title malls'], [82.8, 71.2], S1, highlight={'Strata-title malls'}, fmt='{:.1f}%')
ax.set_xlabel('Occupancy rate, Jakarta, 1H 2023')
save(fig, 'C2_kf_leased_vs_strata.png')

# 3. BPS middle class (millions) - only published points plotted
yrs = [2019, 2021, 2022, 2023, 2024]; mc = [57.33, 53.83, 49.51, 48.27, 47.85]
asp = {2019: 128.85, 2024: 137.50}
fig, ax = plt.subplots(figsize=(4.8, 2.4))
ax.plot(yrs, mc, color=S1, lw=2, marker='o', ms=5, markeredgecolor='white', markeredgewidth=1.5)
for x, v in zip(yrs, mc):
    if x in (2019, 2024): ax.annotate(f'{v:.2f}m', (x, v), textcoords='offset points', xytext=(0, 8), ha='center', color=INK, fontsize=9)
ax.set_ylim(40, 60); ax.set_xticks([2019, 2020, 2021, 2022, 2023, 2024]); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
ax.set_ylabel('Middle-class population (m)'); ax.text(2020, 41.2, '2020 not published in cited source', fontsize=7.5, color=INK2, ha='center')
save(fig, 'C3_bps_middle_class.png')

# 4. Tenant mix by KLG category (% of in-mall, open listings)
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'tenants.csv'))))
cats = ['F&B', 'Fashion', 'Services', 'Health & Beauty', 'Kids & Entertainment', 'Education/Courses', 'Electronics/Gadget', 'Home & Living', 'Grocery/Supermarket', 'Other']
mix = {}
for m in ['BSD Plaza', 'Ararasa BSD']:
    inc = [r for r in rows if r['mall'] == m and r['include_in_mix_analysis'] == 'Y']
    c = collections.Counter(r['klg_category'] for r in inc); n = len(inc)
    mix[m] = (n, [100 * c.get(k, 0) / n for k in cats], c)
json.dump({m: dict(n=v[0], counts=dict(v[2])) for m, v in mix.items()}, open(os.path.join(ROOT, 'data', 'tenant_mix_summary.json'), 'w'), indent=1)
fig, ax = plt.subplots(figsize=(8, 4.2))
y = list(range(len(cats)))[::-1]; h = 0.36
for i, (m, col) in enumerate([('BSD Plaza', S1), ('Ararasa BSD', S2)]):
    n, vals, _ = mix[m]
    yy = [v + (h / 2 if i == 0 else -h / 2) for v in y]
    ax.barh(yy, vals, height=h, color=col, edgecolor='white', linewidth=1.5, label=f'{m} (n={n} listings)')
    for yi, v in zip(yy, vals):
        if v > 0: ax.text(v + 0.8, yi, f'{v:.0f}%', va='center', fontsize=8, color=INK)
ax.set_yticks(y); ax.set_yticklabels(cats); ax.set_xlim(0, 70); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0)
ax.set_xlabel('% of tenant listings (count, not area)'); ax.legend(frameon=False, loc='lower right')
save(fig, 'C4_tenant_mix.png')

# ---------- schematic maps on OSM tiles ----------
Z = 14
def deg2xy(lat, lon):
    n = 2 ** Z; x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n; return x * 256, y * 256
tiles = glob.glob(os.path.join(ROOT, 'assets', 'tiles', f'{Z}_*.png'))
xs = sorted({int(t.split('_')[-2]) for t in tiles}); ys = sorted({int(t.split('_')[-1][:-4]) for t in tiles})
base = Image.new('RGB', (256 * len(xs), 256 * len(ys)))
for t in tiles:
    _, x, y = os.path.basename(t)[:-4].split('_'); base.paste(Image.open(t).convert('RGB'), ((int(x) - xs[0]) * 256, (int(y) - ys[0]) * 256))
base = ImageEnhance.Color(base).enhance(0.25); base = ImageEnhance.Brightness(base).enhance(1.08)
X0, Y0 = xs[0] * 256, ys[0] * 256
def px(lat, lon):
    x, y = deg2xy(lat, lon); return x - X0, y - Y0
mpp = 156543.03 * math.cos(math.radians(-6.28)) / 2 ** Z  # metres per pixel

BSDP = (-6.2794175, 106.6627452); ARA = (-6.2822752, 106.6372762)
MALLS = {'AEON Mall BSD City': (-6.3048614, 106.6432633), 'The Breeze': (-6.3018351, 106.6537419), 'QBIG BSD City': (-6.2843828, 106.6368687),
         'Summarecon Mall Serpong': (-6.2410867, 106.6283384), 'ITC BSD': (-6.2862531, 106.6642867), 'TerasKota': (-6.2955633, 106.6674867),
         'BSD Junction': (-6.2856478, 106.6645141), 'Living World Alam Sutera': (-6.2443767, 106.653103)}
json.dump({'BSD Plaza': BSDP, 'Ararasa BSD': ARA, **MALLS}, open(os.path.join(ROOT, 'data', 'mall_coords.json'), 'w'), indent=1)

def map_fig(title_rings=True, figsize=(8.5, 8.5)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.imshow(base, zorder=0); ax.set_axis_off()
    return fig, ax
def rings(ax, c, col, radii=(1, 3, 5)):
    x, y = px(*c)
    for r in radii:
        ax.add_patch(plt.Circle((x, y), r * 1000 / mpp, fill=False, ec=col, lw=1.2, ls='--' if r > 1 else '-', alpha=0.8, zorder=2))
        ax.text(x, y - r * 1000 / mpp - 6, f'{r} km', color=col, fontsize=7, ha='center', va='bottom', zorder=3)
def crop(ax, c1, c2, pad_km=5.6):
    xs_ = [px(*c1)[0], px(*c2)[0]]; ys_ = [px(*c1)[1], px(*c2)[1]]; p = pad_km * 1000 / mpp
    ax.set_xlim(min(xs_) - p, max(xs_) + p); ax.set_ylim(max(ys_) + p, min(ys_) - p)
def label(ax, c, text, color=INK, dx=6, dy=-6, size=7.5, weight='normal'):
    x, y = px(*c)
    ax.text(x + dx, y + dy, text, fontsize=size, color=color, fontweight=weight, zorder=6,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.8))

# Map A: retail landscape (subject + peer malls) with 1/3/5 km rings
fig, ax = map_fig()
rings(ax, BSDP, S1); rings(ax, ARA, S2)
for n, c in MALLS.items():
    x, y = px(*c); ax.scatter([x], [y], s=60, marker='s', c='#444444', edgecolors='white', linewidths=1.5, zorder=5); label(ax, c, n, INK2)
for n, c, col in [('BSD Plaza', BSDP, S1), ('Ararasa BSD', ARA, S2)]:
    x, y = px(*c); ax.scatter([x], [y], s=150, marker='*', c=col, edgecolors='white', linewidths=1.5, zorder=7); label(ax, c, n, INK, size=9, weight='bold', dy=-12)
crop(ax, BSDP, ARA, 6.2)
ax.text(0.01, 0.01, 'Base map © OpenStreetMap contributors (ODbL). Rings: straight-line radius. Schematic.', transform=ax.transAxes, fontsize=7, color=INK2,
        bbox=dict(fc='white', ec='none', alpha=0.85))
save(fig, 'M1_bsd_retail_landscape.png')

# Map B: KLG vs competitor home/furnishing network
stores = json.load(open(os.path.join(RAW, 'stores_near.json')))
KLG = {'AZKO', 'Informa', 'Toys_Kingdom', 'Selma', 'Ataru', 'Pet_Kingdom', 'Eye_Soul', 'Ace_Hardware'}
COMP = {'Mitra10', 'Depo_Bangunan', 'IKEA', 'MR_DIY', 'Courts'}
def keep(s):
    n = s['name'].lower()
    if s['brand'] in ('Chatime', 'Super_Indo', 'Hypermart', 'Transmart'): return False
    if any(k in n for k in ['atm', 'musholla', 'head office', 'corporate', 'bus stop', 'padel', 'soccer', 'fish', 'jl. alam', 'kredit', 'pt.', 'jotun', 'karcher', 'sika', 'conwood', 'idemu', 'sanlex', 'bosch', 'toto', 'solahart', 'demix', 'danapaint', 'davies', 'milan', 'paloma', 'keramik', 'royal', 'atria', 'custom furniture', 'electronics', 'selma dinamika', 'pop-up']): return False
    if s['brand'] == 'Depo_Bangunan' and 'tangerang selatan' not in n: return False
    if s['brand'] == 'Courts' and 'megastore' not in n and 'gading' not in n: return False
    return min(s['d_bsdplaza'], s['d_ararasa']) <= 5.5
sel = [s for s in stores if keep(s)]
sel.append(dict(brand='IKEA', name='IKEA Alam Sutera', lat=-6.2196546, lng=106.6631162, d_bsdplaza=6.6, d_ararasa=7.6))
json.dump(sel, open(os.path.join(ROOT, 'data', 'klg_competitor_stores.json'), 'w'), indent=1)
fig, ax = map_fig()
rings(ax, BSDP, S1, (3, 5)); rings(ax, ARA, S2, (3, 5))
clusters = []
for s in sel:
    c = (s['lat'], s['lng']); x, y = px(*c)
    is_klg = s['brand'] in KLG
    ax.scatter([x], [y], s=55, marker='o' if is_klg else '^', c=S1 if is_klg else S2, edgecolors='white', linewidths=1.5, zorder=6)
    nm = re.sub(r'\b(BSD City|BSD|QBig|QBIG|Living World Alam Sutera|ÆON MALL BSD City|Alam Sutera)\b', '', s['name']).replace('INFORMA -', 'Informa').strip(' -')[:22]
    for cl in clusters:
        if math.hypot(cl['x'] - x, cl['y'] - y) * mpp < 450: cl['names'].append(nm); break
    else: clusters.append(dict(x=x, y=y, names=[nm]))
for cl in clusters:
    names = sorted(set(cl['names']))
    txt = '\n'.join(names) if len(names) <= 4 else '\n'.join(names[:4]) + f'\n+{len(names)-4} more'
    ax.text(cl['x'] + 8, cl['y'] + 4, txt, fontsize=6.2, color=INK, zorder=7, va='top', clip_on=True, bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.8))
for n, c in [('BSD Plaza', BSDP), ('Ararasa BSD', ARA)]:
    x, y = px(*c); ax.scatter([x], [y], s=170, marker='*', c='#191919', edgecolors='white', linewidths=1.5, zorder=8); label(ax, c, n, INK, size=9, weight='bold', dy=-16, dx=-60)
crop(ax, BSDP, ARA, 6.6)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker='o', ls='', color=S1, mec='white', ms=8, label='KLG store (AZKO, Informa, Ataru, Toys Kingdom, Pet Kingdom, Eye Soul, ACE)'),
                   Line2D([], [], marker='^', ls='', color=S2, mec='white', ms=8, label='Competitor (Mitra10, Depo Bangunan, MR.DIY, Courts, IKEA)'),
                   Line2D([], [], marker='*', ls='', color='#191919', mec='white', ms=12, label='Study malls')], loc='lower right', fontsize=7, framealpha=0.9)
ax.text(0.01, 0.01, 'Store points: Google Maps search, 15 Dec 2026. Base map © OpenStreetMap contributors. Schematic.', transform=ax.transAxes, fontsize=7, color=INK2, bbox=dict(fc='white', ec='none', alpha=0.85))
save(fig, 'M2_klg_competitor_network.png')

# Map C: catchment anchors
named = json.load(open(os.path.join(RAW, 'named_out.json')))
GROUP = {'Stasiun': 'Transit', 'Gerbang': 'Transit', 'Intermoda': 'Transit', 'RS ': 'Hospital', 'Hospital': 'Hospital', 'Universitas': 'University', 'University': 'University', 'Institut': 'University',
         'Academy': 'School', 'Sekolah': 'School', 'Penabur': 'School', 'Ursula': 'School', 'Azhar': 'School', 'Office': 'Office/CBD', 'Wisma': 'Office/CBD', 'Plaza BSD': 'Office/CBD', 'ICE': 'Office/CBD', 'Unilever': 'Office/CBD', 'Digital Hub': 'Office/CBD',
         'Loka': 'Housing', 'Melati': 'Housing', 'De Park': 'Housing', 'Foresta': 'Housing', 'Green BSD': 'Housing', 'Navapark': 'Housing', 'Vanya': 'Housing', 'Pasar': 'Traditional market'}
MK = {'Transit': ('D', S4), 'Hospital': ('P', '#ec4647'), 'University': ('^', '#6a4ce2'), 'School': ('v', S3), 'Office/CBD': ('s', '#444444'), 'Housing': ('o', '#008a17'), 'Traditional market': ('X', S2)}
cat_pts = []
for n in named:
    if not n['lat'] or n['q'] in ('Tunas Muda School BSD', 'Living Plaza Bintaro', 'IKEA Alam Sutera', 'Super Indo BSD City', 'Sekolah Pelita Harapan'): continue
    g = next((v for k, v in GROUP.items() if k.lower() in n['q'].lower()), None)
    nm = n['q'] if (not n['name'] or n['name'] in ('See photos', '') or len(n['name']) > 30) else n['name']
    nm = re.sub(r'[^\x20-\x7e]', '', nm)
    if g: cat_pts.append((g, nm.replace(' BSD City', '').replace(' BSD', '').replace('Perumahan ', ''), n['lat'], n['lng']))
fig, ax = map_fig()
rings(ax, BSDP, S1); rings(ax, ARA, S2)
for g, nm, la, lo in cat_pts:
    x, y = px(la, lo); m, col = MK[g]
    ax.scatter([x], [y], s=40, marker=m, c=col, edgecolors='white', linewidths=1.2, zorder=6)
    ax.text(x + 6, y - 4, nm[:24], fontsize=6, color=INK, zorder=7, clip_on=True, bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.7))
for n, c, col in [('BSD Plaza', BSDP, S1), ('Ararasa BSD', ARA, S2)]:
    x, y = px(*c); ax.scatter([x], [y], s=170, marker='*', c=col, edgecolors='white', linewidths=1.5, zorder=8); label(ax, c, n, INK, size=9, weight='bold', dy=-14)
crop(ax, BSDP, ARA, 6.0)
ax.legend(handles=[Line2D([], [], marker=m, ls='', color=col, mec='white', ms=7, label=g) for g, (m, col) in MK.items()], loc='upper left', fontsize=7, framealpha=0.9)
ax.text(0.01, 0.01, 'Landmarks geocoded via Google Maps, 15 Dec 2026 (selected, not exhaustive). Base © OpenStreetMap contributors.', transform=ax.transAxes, fontsize=7, color=INK2, bbox=dict(fc='white', ec='none', alpha=0.85))
save(fig, 'M3_catchment_anchors.png')
json.dump(cat_pts, open(os.path.join(ROOT, 'data', 'catchment_landmarks.json'), 'w'), indent=1)

# ---------- indicative zoning diagrams ----------
ZC = {'Anchor': S1, 'F&B': S2, 'Services/H&B': S3, 'Kids/Edu/Ent': '#6a4ce2', 'Fashion/Retail': S4, 'Closed/unknown': '#c8c8c8'}
def zoning(name, floors, fn, note):
    fig, ax = plt.subplots(figsize=(8, 0.9 + 1.05 * len(floors)))
    for i, (fl, blocks) in enumerate(floors):
        y = (len(floors) - 1 - i) * 1.1
        ax.text(-0.3, y + 0.45, fl, ha='right', va='center', fontsize=9, fontweight='bold', color=INK)
        x = 0
        for lab, w, z in blocks:
            ax.add_patch(FancyBboxPatch((x + 0.03, y), w - 0.06, 0.9, boxstyle='round,pad=0,rounding_size=0.06', fc=ZC[z], ec='white', lw=2, alpha=0.9 if z != 'Closed/unknown' else 1))
            ax.text(x + w / 2, y + 0.45, lab, ha='center', va='center', fontsize=7, color='white' if z not in ('Fashion/Retail', 'Closed/unknown', 'Services/H&B') else INK, wrap=True)
            x += w
    ax.set_xlim(-1.6, 10.2); ax.set_ylim(-0.5, len(floors) * 1.1 + 0.1); ax.set_axis_off()
    ax.text(10.2, len(floors) * 1.1 + 0.05, 'INDICATIVE – schematic, not to scale', ha='right', va='bottom', fontsize=8, color='#ec4647', fontweight='bold')
    ax.legend(handles=[Rectangle((0, 0), 1, 1, fc=c, ec='white') for c in ZC.values()], labels=list(ZC.keys()), ncol=6, loc='upper center', bbox_to_anchor=(0.5, 0.02), fontsize=7, frameon=False)
    ax.text(-1.6, -0.75, note, fontsize=6.5, color=INK2, va='top')
    save(fig, fn)
zoning('BSD Plaza', [
    ('L2 / L3', [('XXI cinema\n4 screens (floor\nconflicts: L2 vs L3)', 3, 'Kids/Edu/Ent'), ('BEZA family\nfood court\n(~15 stalls)', 3.5, 'F&B'), ('Kids play /\narcade', 1.5, 'Kids/Edu/Ent'), ('Church hall /\nother', 2, 'Services/H&B')]),
    ('L1', [('MR.DIY', 2, 'Anchor'), ('DSE Factory\nOutlet', 1.6, 'Fashion/Retail'), ('Sports Station,\nkids & baby', 2, 'Fashion/Retail'), ('Mixue, ice cream,\ndesserts', 1.8, 'F&B'), ('Travel,\nservices', 1.4, 'Services/H&B'), ('Electronics\n(Glodok)', 1.2, 'Fashion/Retail')]),
    ('GF', [('Super Indo\nsupermarket', 2.6, 'Anchor'), ('Solaria, KFC,\nbakery, cafés', 2.2, 'F&B'), ('Batik Keris,\nmenswear', 1.8, 'Fashion/Retail'), ('Johnny Andrean,\nnail, barber', 1.7, 'Services/H&B'), ('ATM centre\n(BNI, BII…)', 1.7, 'Services/H&B')]),
    ('Outdoor', [('Parking-area hawker &\nkuliner stalls (Pujasera,\nsate, pempek, pukis)', 5, 'F&B'), ('Surface parking\n(not tenant space)', 5, 'Closed/unknown')]),
], 'Z1_bsdplaza_zoning.png', 'Built from floor tags in Google Maps listings (15 Dec 2026), Wikipedia & Pinhome. Block widths are NOT floor area. Verify with directory board photos (IMG-05..07).')
zoning('Ararasa BSD', [
    ('L2', [('Show Time\nKaraoke', 2, 'Kids/Edu/Ent'), ('Thai reflexology\n(Chien Khang Thang)', 2.2, 'Services/H&B'), ('Starlights Academy\n(ballet) & Samurai\nKids (martial arts)', 2.8, 'Kids/Edu/Ent'), ('Unknown /\nvacant?', 3, 'Closed/unknown')]),
    ('L1', [('AMPM Dance\nStudio', 2, 'Kids/Edu/Ent'), ('ex-Temurasa Foodpark\n/ ex-8Cultures\n(status unclear)', 4.5, 'Closed/unknown'), ('Unknown', 3.5, 'Closed/unknown')]),
    ('GF', [('Burger King\n(24h)', 2, 'F&B'), ('HokBen', 1.4, 'F&B'), ('Apotek Glow+24\n& Nail Art', 1.8, 'Services/H&B'), ('Bagel, Bear&Butter,\nkwetiau, bubur', 2.6, 'F&B'), ('ex-Market City /\nHemat Pluz (closed)', 2.2, 'Closed/unknown')]),
], 'Z2_ararasa_zoning.png', 'Built from Google Maps listings (15 Dec 2026) and 2020 opening news. Floor naming is inconsistent across listings (Lt.1 vs GF). Block widths are NOT floor area.')
print('charts done')
