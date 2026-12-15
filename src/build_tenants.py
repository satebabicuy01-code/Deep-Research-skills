"""Build data/tenants.csv from Google Maps directory scrapes (accessed 15 Dec 2026)."""
import json, csv, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'data', 'raw')
ACCESS = '2026-12-15'

def load_dir(fn):
    d = json.load(open(os.path.join(RAW, fn)))
    gcat = {}
    for k, v in d.items():
        if k in ('chips', 'all'): continue
        for n in v: gcat[n] = k
    out = []
    for x in d['all']:
        parts = [p.strip() for p in x['lines'].split('|')]
        rating = parts[0] if parts else ''
        rest = parts[1] if len(parts) > 1 else ''
        typ, _, addr = rest.partition('·')
        status = 'Temporarily closed' if 'Temporarily closed' in x['lines'] else ('Permanently closed' if 'Permanently closed' in x['lines'] else 'Open')
        out.append(dict(name=x['name'], gmaps_dir_cat=gcat.get(x['name'], ''), gmaps_type=typ.strip(), address=addr.strip(), rating=rating, status=status))
    return out

# --- KLG 10-category taxonomy -------------------------------------------------
def klg_cat(t, name):
    s = (t + ' ' + name).lower()
    rules = [
        ('Grocery/Supermarket', r'supermarket|convenience store|grocery|alfamart|indomaret|minimarket'),
        ('Kids & Entertainment', r'movie|cinema|xxi|amusement|toy|karaoke|children|play|terrazone|game store|futsal|dance hall|bee season'),
        ('Education/Courses', r'education|school|academy|ballet|martial|course|tutor|inkos'),
        ('Health & Beauty', r'pharmacy|apotek|salon|barber|nail|spa|massage|reflex|clinic|dental|doctor|cosmetic|wax|beauty|optic'),
        ('Services', r'atm|bank|laundry|money|insurance|travel|courier|freight|repair|church|mosque|musholla|property management|real estate|corporate|engineer|construction|car repair|telecommunication'),
        ('Electronics/Gadget', r'electronic|cell phone|phone|gadget|computer|allma|mooncell|starphone'),
        ('Home & Living', r'home improvement|home goods|furniture|hardware|masonry|building material|florist|mr\.diy|tanaman|taman|gift shop'),
        ('Fashion', r'clothing|batik|shoe|sportswear|watch|baby store|fladeo|sandal|outlet|store$'),
        ('F&B', r'restaurant|food|cafe|coffee|bakery|dessert|ice cream|juice|tea|noodle|bakso|soto|sate|satay|deli|diner|creperie|cake|porridge|hawker|kitchen|bagel|kwetiau|chicken|burger'),
    ]
    for cat, rx in rules:
        if re.search(rx, s): return cat
    return 'Other'

OVERRIDE = {  # manual fixes where Google type is misleading
    'Super Indo Bumi Serpong Damai': 'Grocery/Supermarket',
    'Glodok Elektronik (BSD)': 'Electronics/Gadget',
    'SPORTS STATION BSD PLAZA': 'Fashion',
    'Pet Kingdom': 'Other',
    'Rizki Petshop': 'Other',
    'Eunoia Sandal BSD Plaza': 'Fashion',
    'Cindy Gift Shop': 'Other',
    'Vanessa Arloji & Aksesoris': 'Fashion',
    'Elite 9 Fitness': 'Other',
    'Nail Art House BSD': 'Health & Beauty',
    'Samurai Kids BSD | Best Kids Martial Art ( Beladiri Anak Karate & Sports Chanbara)': 'Education/Courses',
    'AMPM Dance Studio': 'Education/Courses',
    'Show Time Karaoke & Lounge BSD': 'Kids & Entertainment',
    'Musholla Al Ikhlas - Ararasa': 'Services',
    'GTI Tiberias': 'Services',
    'Terrazone BSD Plaza': 'Kids & Entertainment',
}

# in-mall confidence: is the listing physically inside the mall building?
EXCLUDE_RX = r'ruko|teraskota|itc bsd|residence one|jl\. g(n|\.)|jl\. gn|gunung|sukahati|juction|jelupang|tanaman hias|sentra gading|nusaloka|sektor vii|sektor 7|cbd bidex|golden boulevard|jl\. raya serpong no\.36|komplek bsd blok i|pekanbaru|kav\. 17|jl\. jade'
def in_mall_conf(r, mall):
    a = (r['address'] + ' ' + r['name']).lower()
    if re.search(EXCLUDE_RX, a): return 'Low'
    if r['gmaps_type'] in ('', 'Store') and 'No reviews' in r['rating'] and not re.search(r'lt|lantai|floor|fl\.|gf|foodcourt|food court', a): return 'Low'
    if re.search(r'\b(pt|cv|ud)\b', a) or re.search(r'corporate office|freight|courier|construction|engineer|property management|real estate|holiday apartment|housing complex|business park|insurance agency', r['gmaps_type'].lower()): return 'Low'
    key = 'bsd plaza' if mall == 'BSD Plaza' else 'ararasa'
    if re.search(r'lt\.? ?\d|lt dasar|lantai|floor|fl\.|\bgf\b|ground floor|foodcourt|food court|parking area|unit g', a) and (key in a or mall=='Ararasa BSD'): return 'High'
    if key in a: return 'Medium'
    return 'Low'

def floor_of(a):
    a = a.lower()
    if re.search(r'lt\.? ?dasar|lantai dasar|\bgf\b|ground floor|lt dasar|lantai unit gc|unit g', a): return 'GF'
    m = re.search(r'(?:lt\.?|lantai|fl\.?|floor)\s*(\d)', a)
    if m: return 'L' + m.group(1)
    if 'parking area' in a or 'outdoor' in a: return 'Outdoor/parking'
    return ''

ANCHOR = {'Super Indo Bumi Serpong Damai': 'Anchor (grocery)', 'BSD Plaza XXI': 'Anchor (cinema, 4 screens)',
          'MR.DIY': 'Mini-anchor (value home)', 'BEZA Food Court': 'Mini-anchor (food court)', 'Glodok Elektronik (BSD)': 'Mini-anchor (electronics)',
          'Burger King Ararasa': 'De-facto anchor (24h QSR)', 'HokBen Ararasa': 'Traffic magnet (QSR)', 'Apotek Glow+24': 'Traffic magnet (24h pharmacy)',
          'Show Time Karaoke & Lounge BSD': 'Traffic magnet (night)', 'Chien Khang Thang Thai Reflexiology Ararasa': 'Traffic magnet (wellness)'}
MAGNET = {'Ikan Bakar Djamal Portal BSD Plaza', 'Solaria - BSD Plaza', 'KFC BSD Plaza', 'Millenia Outlet BSD Plaza', 'Point Coffee Gedhe BSD Plaza', 'Holland Bakery BSD Plaza', 'Batik Keris BSD Plaza', 'Johnny Andrean', 'Mixue BSD Plaza'}

rows = []
for fn, mall in [('dir_bsdplaza.json', 'BSD Plaza'), ('dir_ararasa.json', 'Ararasa BSD')]:
    for r in load_dir(fn):
        rows.append(dict(mall=mall, **r))
# extra Ararasa listings found by search but not in directory widget
for x in json.load(open(os.path.join(RAW, 'ara_list2.json'))):
    if x['name'] == 'Ararasa BSD' or any(r['name'] == x['name'] for r in rows): continue
    info = x['info'].split(' | ')
    typ, _, addr = (info[2] if len(info) > 2 else '').partition('·')
    st = 'Permanently closed' if 'Permanently closed' in x['info'] else 'Open'
    rows.append(dict(mall='Ararasa BSD', name=x['name'], gmaps_dir_cat='(search result)', gmaps_type=typ.strip(), address=addr.strip(' ·'), rating=x.get('rating') or '', status=st))
rows.append(dict(mall='Ararasa BSD', name='Hemat Pluz BSD Mal Ararasa (ex-Market City)', gmaps_dir_cat='(place search)', gmaps_type='Supermarket', address='Kavling De Park Lot 1 No.9-11, Jl. BSD Raya Utama', rating='4.6', status='Permanently closed'))

out = []
for r in rows:
    cat = OVERRIDE.get(r['name']) or klg_cat(r['gmaps_type'], r['name'])
    conf = 'High' if r['mall'] == 'Ararasa BSD' and r['name'] != 'Musholla Al Ikhlas - Ararasa' else in_mall_conf(r, r['mall'])
    if r['name'] in ANCHOR or r['name'] in MAGNET: conf = 'High'
    out.append({
        'mall': r['mall'], 'tenant_name': r['name'], 'klg_category': cat, 'google_type': r['gmaps_type'], 'google_directory_group': r['gmaps_dir_cat'],
        'floor_if_stated': floor_of(r['address']), 'google_rating': r['rating'].split('(')[0], 'status_on_google': r['status'],
        'role': ANCHOR.get(r['name'], 'Traffic magnet' if r['name'] in MAGNET else ''),
        'in_mall_confidence': conf, 'include_in_mix_analysis': 'Y' if conf in ('High', 'Medium') and r['status'] == 'Open' else 'N',
        'address_as_listed': r['address'],
        'source': 'Google Maps place directory (limited/no-login view)', 'source_url': 'https://www.google.com/maps/search/?api=1&query=' + r['mall'].replace(' ', '+'), 'accessed': ACCESS})
with open(os.path.join(ROOT, 'data', 'tenants.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
import collections
for m in ['BSD Plaza', 'Ararasa BSD']:
    sub = [o for o in out if o['mall'] == m]
    inc = [o for o in sub if o['include_in_mix_analysis'] == 'Y']
    print(m, 'listed', len(sub), 'included', len(inc), collections.Counter(o['in_mall_confidence'] for o in sub))
    print('  ', collections.Counter(o['klg_category'] for o in inc).most_common())
