import re
"""Build the BSD Plaza & Ararasa BSD case-study report (HTML -> PDF via WeasyPrint).

Usage:
  python3 src/build_report.py draft   -> output/DRAFT_BSD_Plaza_Ararasa.pdf (grey placeholders for missing photos)
  python3 src/build_report.py final   -> output/BSD_Plaza_Ararasa_Report.pdf
A manual image is embedded automatically when assets/manual/<exact file name> exists.
"""
import os, sys, csv, json, html, datetime
import qrcode
from weasyprint import HTML

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'draft'
A = lambda *p: os.path.join(ROOT, *p)
ACCESS = '15 Dec 2026'
os.makedirs(A('assets', 'qr'), exist_ok=True); os.makedirs(A('output'), exist_ok=True)
MISSING = []

# ------------------------------------------------------------------ sources
SRC = {
 'GM':   ('Google Maps place pages, directories and searches (no-login view); automated capture', 'https://www.google.com/maps', ACCESS),
 'WIKI': ('Wikipedia (ID), "BSD Plaza" (last edited 13 Nov 2025)', 'https://id.wikipedia.org/wiki/BSD_Plaza', ACCESS),
 'SGPC': ('Setiap Gedung Punya Cerita, "BSD Plaza" (9 Feb 2021)', 'https://setiapgedung.id/2021/02/bsd-plaza.html', ACCESS),
 'KFBP': ('KF Map (Knight Frank / Willson Properti), BSD Plaza leased-retail record', 'https://kfmap.asia/leased-retail/bsd-plaza-10756', ACCESS),
 'KFTK': ('KF Map, TerasKota leased-retail record', 'https://kfmap.asia/leased-retail/teraskota-10766', ACCESS),
 'KFLW': ('KF Map, Living World Alam Sutera leased-retail record', 'https://kfmap.asia/leased-retail/living-world-alam-sutera-10767', ACCESS),
 'KFEV': ('KF Map, Mall Eastvara record (developer J.O. Sinarmas Land & Ararasa)', 'https://kfmap.asia/leased-retail/mall-eastvara-18526', ACCESS),
 'PINH': ('Pinhome, "BSD Plasa" area guide (15 Feb 2023)', 'https://www.pinhome.id/info-area/bsd-plasa', ACCESS),
 'ARA1': ('Ararasa, "Market City Opening at ARARASA BSD" (29 Apr 2020)', 'https://ararasa.com/opening-market-city/', ACCESS),
 'ARA2': ('Ararasa, "Soft opening Ararasa & Temurasa Foodpark" (3 Jul 2020)', 'https://ararasa.com/soft-opening-ararasa-temurasa-foodpark/', ACCESS),
 'SALS': ('Salsa Wisata, "Ararasa BSD: alamat, jam buka" (20 Dec 2022)', 'https://salsawisata.com/ararasa-bsd/', ACCESS),
 'FOOD': ('Foodierate, restaurants at Mall Ararasa BSD (undated directory)', 'https://www.foodierate.com/id/restaurant/ararasa-bsd', ACCESS),
 'SMLM': ('Sinar Mas Land, "Pusat belanja paling lengkap di BSD City" (undated)', 'https://www.sinarmasland.com/news/pusat-belanja-paling-lengkap-di-bsd-city', ACCESS),
 'SMLR': ('Sinar Mas Land, Retail development portfolio page', 'https://www.sinarmasland.com/en/development/retail', ACCESS),
 'SMLE': ('Sinar Mas Land, "EASTVARA mall dibuka di BSD City" (Jul 2024)', 'https://www.sinarmasland.com/news/eastvara-mall-dibuka-di-bsd-city-ada-light-show-dan-festival-kuliner', ACCESS),
 'COL1': ('Real Estate Asia (Colliers data), "What\'s to blame for Jakarta\'s marginal increase in retail occupancy" (Q1 2025 data)', 'https://realestateasia.com/commercial-retail/news/whats-blame-jakartas-marginal-increase-in-retail-occupancy-rate', ACCESS),
 'COL2': ('Real Estate Asia (Colliers data), "How Jakarta\'s retail property market is evolving" (Q3 2025 data)', 'https://realestateasia.com/commercial-retail/news/how-jakartas-retail-property-market-evolving', ACCESS),
 'COL3': ('Real Estate Asia (Colliers data), "Jakarta mall occupancy holds at 74% in Q3" (Q3 2026 data)', 'https://realestateasia.com/residential/news/jakarta-mall-occupancy-holds-74-in-q3', ACCESS),
 'COL4': ('Databoks (Colliers Q4 2022), "Like Jakarta, mall occupancy in Bodetabek also declined" (12 Jan 2023)', 'https://databoks.katadata.co.id/en/property/statistics/5c3bec768ad00e7/like-jakarta-mall-occupancy-in-bodetabek-also-declined', ACCESS),
 'CBRE': ('CBRE Indonesia, Jakarta Retail Figures Q4 2025 (9 Mar 2026)', 'https://indonesia.cbre.com/insights/figures/jakarta-retail-figures-q4-2025', ACCESS),
 'KFJR': ('Knight Frank, Jakarta Retail Market Overview 1H 2023 (Sep 2023)', 'https://content.knightfrank.com/research/2843/documents/en/jakarta-retail-market-overview-h2-2023-h1-2023-11242.pdf', ACCESS),
 'CNBC': ('CNBC Indonesia, "Rojali & Rohana ramai-ramai kepung mal RI" (25 Dec 2025)', 'https://www.cnbcindonesia.com/news/20251225172932-4-697351/rojali-rohana-ramai-ramai-kepung-mal-ri-pengusaha-sampai-teriak', ACCESS),
 'KATA': ('Katadata, "Di balik Rojali dan Rohana" (6 Aug 2025)', 'https://katadata.co.id/analisisdata/6890997c98eeb/di-balik-rojali-dan-rohana-fenomena-mal-ramai-tapi-sepi-yang-berbelanja', ACCESS),
 'DETK': ('detikFinance, "APPBI buka suara soal Rojali" (20 Jul 2025)', 'https://finance.detik.com/berita-ekonomi-bisnis/d-8020310/appbi-buka-suara-soal-rojali-atau-rombongan-jarang-beli-di-mal', ACCESS),
 'BPS':  ('Bisnis.com citing BPS Susenas, "9,4 juta orang kelas menengah turun kasta" (29 Aug 2024)', 'https://ekonomi.bisnis.com/read/20240829/9/1795180/selama-periode-kedua-jokowi-94-juta-orang-kelas-menengah-turun-kasta', ACCESS),
 'BPS2': ('Detik, "Siapa saja kelas menengah di Indonesia? Ini datanya" (Aug 2024)', 'https://finance.detik.com/berita-ekonomi-bisnis/d-7517424/siapa-saja-kelas-menengah-di-indonesia-ini-datanya', ACCESS),
 'FORT': ('Fortune IDN, "Sinar Mas Land fokus peremajaan mal, hadirkan sekolah di Qbig" (14 Jul 2025)', 'https://www.fortuneidn.com/business/sinar-mas-land-fokus-rejuvinasi-mal-hadirkan-sekolah-di-qbig-00-ccw2k-v7g2c1/amp', ACCESS),
 'INVT': ('InvestorTrust, "Kawan Lama Group targetkan 3 Living Plaza baru" (21 Aug 2025)', 'https://investortrust.id/business/76455/kawan-lama-group-targetkan-3-living-plaza-baru-pada-semester-ii-2025', ACCESS),
 'KLLP': ('Kawan Lama Group, Living Plaza brand page', 'https://www.kawanlamagroup.com/en/brand/property-and-hospitality/living-plaza', ACCESS),
 'KLLW': ('Kawan Lama Group, Living World brand page', 'https://www.kawanlamagroup.com/en/brand/property-and-hospitality/living-world', ACCESS),
 'AEON': ('Kontan, "AEON Mall di BSD City akan dibuka 30 Mei 2015" (2015)', 'https://industri.kontan.co.id/news/aeon-mall-di-bsd-city-akan-dibuka-30-mei-2015', ACCESS),
 'AEO2': ('Kontan, "Okupansi AEON Mall BSD City capai 90%" (2015)', 'https://industri.kontan.co.id/news/okupansi-aeon-mall-bsd-city-capai-90', ACCESS),
 'BRZE': ('detikFinance, "BSD City punya mal unik tanpa tembok seluas 13,5 hektar" (28 Jul 2013)', 'https://finance.detik.com/properti/d-2316599/bsd-city-punya-mal-unik-tanpa-tembok-seluas-13-5-hektar', ACCESS),
 'QBIG': ('Veritas Design Group, QBig BSD City project page', 'https://www.theveritasdesigngroup.com/portfolio/qbig-bsd-city/', ACCESS),
 'LULU': ('detikFinance, "Lulu Hypermarket BSD resmi tutup pada 30 April" (2025)', 'https://finance.detik.com/berita-ekonomi-bisnis/d-7888129/beri-diskon-hingga-90-lulu-hypermarket-bsd-resmi-tutup-pada-30-april', ACCESS),
 'SMS':  ('Explore Sunda, "Summarecon Mal Serpong" history', 'https://www.exploresunda.com/summarecon-mal-serpong.html', ACCESS),
 'JUNC': ('UMN thesis (BAB I), BSD Junction background (undated)', 'https://kc.umn.ac.id/id/eprint/32114/2/BAB_I.pdf', ACCESS),
 'UNTR': ('UNTAR thesis abstract, decline of Serpong Plaza & BSD Junction (undated)', 'https://repotest.untar.ac.id/id/eprint/811/6/ABSTRAK%20TESIS%20MTP%20Endang%20Priyanto.pdf', ACCESS),
 'BSDP': ('BCA Sekuritas, BSDE land bank ~5,950 ha (2025)', 'https://bcasekuritas.co.id/latest-news/news/lampaui-target-bsde-bukukan-prapenjualan-2025-sebesar-rp1004-triliun', ACCESS),
 'AEV':  ('Kontan, "AEON Supermarket hadir di Eastvara" (Feb 2025)', 'https://industri.kontan.co.id/news/aeon-supermarket-hadir-di-eastvara-sasar-pelanggan-bsd-barat-hingga-gading-serpong', ACCESS),
 'GLKY': ('Sinar Mas Land, "GrandLucky Superstore BSD City resmi dibuka" (Nov 2023)', 'https://www.sinarmasland.com/news/grandlucky-superstore-bsd-city-resmi-dibuka-hari-ini', ACCESS),
 'OSM':  ('OpenStreetMap contributors (base map tiles, ODbL)', 'https://www.openstreetmap.org/copyright', ACCESS),
}
ORDER = list(SRC.keys())
def s(*keys):
    return '<sup class="src">[' + ','.join(str(ORDER.index(k) + 1) for k in keys) + ']</sup>'

# ------------------------------------------------------------------ helpers
def esc(t): return html.escape(str(t))
def img(path_rel, caption, source, h=None, w='100%', kind='auto', label=None):
    """kind: auto|chart (always present) or manual (placeholder if absent)."""
    full = A(path_rel)
    style = f'width:{w};' + (f'height:{h}mm;object-fit:cover;' if h else '')
    if os.path.exists(full):
        inner = f'<img src="file://{full}" style="{style}">'
    else:
        MISSING.append(os.path.basename(path_rel))
        hh = h or 60
        inner = (f'<div class="ph" style="width:{w};height:{hh}mm"><div><b>PHOTO PLACEHOLDER</b><br>{esc(os.path.basename(path_rel))}'
                 f'<br><span>see assets/shot_list.md</span></div></div>')
    return f'<figure style="width:{w}">{inner}<figcaption><b>{esc(label or "")}</b>{esc(caption)} <span class="srcline">Source: {source}</span></figcaption></figure>'
# Auto-captured Google Maps hero photos (src/gm_photos.js + src/crop_photos.py) used when no manual screenshot exists.
AUTO_PHOTO = {
 'IMG-01_bsdplaza_streetview_front.png': ('bp', 'BSD Plaza front façade and surface car park, Jl. Pahlawan Seribu side.'),
 'IMG-03_bsdplaza_interior_atrium.png': ('bp_millenia', 'Interior corridor at Millenia Outlet: tiled mall street, mid-market fit-out.'),
 'IMG-04_bsdplaza_superindo.png': ('bp_superindo', None),
 'IMG-08_bsdplaza_bezafoodcourt.png': ('bp_beza', 'BEZA food court: renovated seating hall for low-price local stalls.'),
 'IMG-09_bsdplaza_xxi.png': ('bp_xxi', None),
 'IMG-10_bsdplaza_mrdiy.png': ('bp_mrdiy', None),
 'IMG-14_ararasa_signage_entrance.png': ('ar', 'ARARASA letter sign and frontage (photo Dec 2024).'),
 'IMG-16_ararasa_burgerking.png': ('ar_bk', 'Burger King Ararasa (24h) dining room: the de-facto anchor, 1,678 reviews.'),
 'IMG-18_ararasa_L2_edutainment.png': ('ar_ampm', 'AMPM Dance Studio: a large former retail floor plate re-used as a class space.'),
 'IMG-19_ararasa_vacant_units.png': ('ar_hemat', 'Ex-supermarket frontage with Hemat Pluz signage (photo Mar 2026); the listing is now marked permanently closed.'),
 'IMG-22_peer_aeon.png': ('peer_aeon', 'AEON Mall BSD City: drop-off canopy.'),
 'IMG-23_peer_breeze.png': ('peer_breeze', 'The Breeze: open-air lifestyle corridor.'),
 'IMG-24_peer_qbig.png': ('peer_qbig', 'QBIG: AZKO anchor inside the power centre.'),
 'IMG-25_peer_sms.png': ('peer_sms', 'Summarecon Mall Serpong: atrium F&B kiosk.'),
 'IMG-26_peer_itcbsd.png': ('peer_itcbsd', 'ITC BSD City: strata trade centre.'),
 'IMG-27_peer_teraskota.png': ('peer_teraskota', 'TerasKota: façade at night.'),
 'IMG-28_peer_bsdjunction.png': ('peer_bsdjunction', 'BSD Junction: façade and signage.'),
 'IMG-29_peer_lwalamsutera.png': ('peer_lw', 'Living World Alam Sutera: Living Kitchen food hall.'),
}
PHOTO_META = {}
if os.path.exists(A('data', 'raw', 'photos_meta.jsonl')):
    for _l in open(A('data', 'raw', 'photos_meta.jsonl')):
        try: _r = json.loads(_l)
        except Exception: continue
        if _r.get('photos'):
            _k = os.path.basename(_r['photos'][0]['file'])[:-6]
            _parts = [x.strip() for x in _r['photos'][0]['meta'].split('/')]
            _date = next((x.replace('Photo - ', '') for x in _parts if x.startswith('Photo')), '')
            _who = _parts[-2] if len(_parts) >= 2 else ''
            PHOTO_META[_k] = (_who, _date)
AUTO_USED = []
def manual(fn, caption, source, h=55, w='100%'):
    if not os.path.exists(A('assets', 'manual', fn)) and fn in AUTO_PHOTO:
        key, cap = AUTO_PHOTO[fn]
        if os.path.exists(A('assets', 'auto', 'photos', key + '.jpg')):
            who, date = PHOTO_META.get(key, ('', ''))
            AUTO_USED.append(fn)
            src = f'Google Maps contributor photo ({esc(who)}, {esc(date)}), captured {ACCESS}' if who else gm_src('Google Maps Photos')
            return img(f'assets/auto/photos/{key}.jpg', cap or caption, src, h=h, w=w)
    return img(f'assets/manual/{fn}', caption, source, h=h, w=w, kind='manual')
def gm_src(what='Google Maps'):
    return f'{what}, screenshot {ACCESS}'
def qr(name, url):
    fn = A('assets', 'qr', name + '.png')
    if not os.path.exists(fn): qrcode.make(url, box_size=6, border=1).save(fn)
    return fn
def gmlink(q): return 'https://www.google.com/maps/search/?api=1&query=' + q.replace(' ', '+')
def qrblock(title, q):
    url = gmlink(q); f = qr(title.replace(' ', '_').lower(), url)
    return f'<div class="qr"><img src="file://{f}"><div><b>{esc(title)}</b><br><a href="{url}">{esc(url)}</a></div></div>'
def table(head, rows, cls='t', widths=None):
    cg = ''.join(f'<col style="width:{w}">' for w in widths) if widths else ''
    h = ''.join(f'<th>{x}</th>' for x in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><colgroup>{cg}</colgroup><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def page(section, title, body, cls=''):
    return f'<section class="page {cls}"><div class="sec">{section}</div><h2 class="at">{title}</h2>{body}</section>'
CONF = lambda c: f'<span class="cf cf{c[0]}">{c}</span>'
SC = {'Strong': '<span class="sc s3">Strong</span>', 'Medium': '<span class="sc s2">Medium</span>', 'Weak': '<span class="sc s1">Weak</span>'}

# ------------------------------------------------------------------ data
ten = list(csv.DictReader(open(A('data', 'tenants.csv'))))
mixs = json.load(open(A('data', 'tenant_mix_summary.json')))
def pct(m, c): n = mixs[m]['n']; return 100 * mixs[m]['counts'].get(c, 0) / n

pages = []

# ------------------------------------------------------------------ COVER
cover = f'''<section class="cover">
<div class="kicker">Retail &amp; Property Case Study · BSD City, South Tangerang · {"DRAFT for review" if MODE=="draft" else "Final report"}</div>
<h1>Why small malls survive:<br>BSD Plaza &amp; Ararasa BSD</h1>
<p class="sub">Convenience-centre lessons for Living Plaza format, format tiering and Kawan Lama business-unit opportunities</p>
<div class="coverimg">{manual("IMG-01_bsdplaza_streetview_front.png", "BSD Plaza front façade from Jl. Pahlawan Seribu.", gm_src("Google Street View"), h=78)}</div>
<div class="meta">Prepared for: Head of Concept Store, Kawan Lama Group · Prepared by: Retail research desk · Data as of {ACCESS}<br>
Classification: internal – for owner/BOD discussion. All figures sourced; estimates and assumptions labelled with confidence (High/Med/Low).</div>
</section>'''
pages.append(cover)

# ------------------------------------------------------------------ EXEC SUMMARY
exec_body = f'''
<div class="lead">Two very different survival stories sit 2.8 km apart. <b>BSD Plaza</b> (1993) thrives as a single-owner, needs-anchored neighbourhood
centre. <b>Ararasa BSD</b> (2020) is alive but has <b>shrunk</b>: it lost its supermarket and food-park concept and now runs on a 24-hour fast-food,
pharmacy, wellness and kids-education mix, helped by footfall spilling over from QBIG across the road.</div>
<div class="cols2"><div>
<h4>What the market says</h4>
<ul>
<li>Greater Jakarta middle-lower malls sit at ~62% occupancy vs ~84% for middle-upper (Colliers, Q1 2025){s('COL1')}. The gap persisted into Q3 2026 (~60% vs ~90%){s('COL3')}.</li>
<li>Strata-title malls under-perform leased (single-owner) malls: 71.2% vs 82.8% occupancy in Jakarta (Knight Frank, 1H 2023){s('KFJR')}.</li>
<li>The middle class shrank from 57.3 m (2019) to 47.9 m (2024){s('BPS')}. Visits rise but spending does not: "rojali/rohana"{s('CNBC','KATA')}.</li>
</ul>
<h4>Why BSD Plaza survives (scorecard)</h4>
<ul>
<li><b>Strong:</b> needs-based anchors (Super Indo, 4-screen XXI with 7,110 Google reviews, MR.DIY), a dense and mature catchment (BSD's oldest sectors, a hospital 0.8 km away, schools), single-owner leased model{s('KFBP','WIKI')}, and repeated repositioning (department-store era → grocery/value/outlets; façade renewed 2016).</li>
<li><b>Medium:</b> access/parking, low-rent local tenants (inferred), third-place role (food court, outdoor kuliner, church hall).</li>
</ul></div><div>
<h4>Why Ararasa is only partly surviving</h4>
<ul>
<li>Its grocery anchor (Market City, later "Hemat Pluz") is <b>permanently closed</b>{s('GM')}. Super Indo BSD City sits 0.2 km away, and GrandLucky (2023) and AEON Eastvara (2025) opened nearby{s('GLKY','AEV')}.</li>
<li>It survives on destination-light "habit" tenants: Burger King 24h (1,678 reviews), Thai reflexology (869), HokBen (588), Apotek 24h (334), karaoke, ballet, martial arts and dance{s('GM')}.</li>
</ul>
<h4>So what for Kawan Lama</h4>
<ol>
<li><b>Living Plaza needs a non-KLG daily-needs heartbeat</b> (grocery, 24h pharmacy, clinic, ATM) plus an affordable F&amp;B/community spine. Home-furnishing BUs alone do not create weekly visits.</li>
<li><b>Pick sites where the needs anchor is not duplicated within ~500 m</b> (the Ararasa lesson), in mature housing within 1–3 km.</li>
<li><b>BU white space:</b> no KLG home store within ~2.8 km of BSD Plaza, in old-BSD housing where MR.DIY already trades. Test an AZKO compact / Living Box. West BSD around QBIG is saturated.</li>
</ol></div></div>
<div class="note">Main data gaps: mall footfall, rents, unit-level occupancy and GFA for Ararasa are not publicly available. They are covered by the site-visit checklist (Section 9).</div>'''
pages.append(page('1 · Executive summary', 'Small, needs-anchored, single-owner centres keep winning; food-led concepts without a defensible anchor shrink', exec_body))

# ------------------------------------------------------------------ TOC
toc_items = [('1', 'Executive summary'), ('2', 'Indonesia mall market & the Class B/C challenge'), ('3', 'BSD City retail landscape'), ('4', 'BSD Plaza profile'),
             ('5', 'Ararasa BSD profile'), ('6', 'Why they survive: hypothesis scorecard'), ('7', 'Peer comparison'), ('8', 'Implications for KLG'),
             ('9', 'Recommendations & site-visit checklist'), ('A', 'Appendix: tenant list, methodology, sources')]
toc = '<ol class="toc">' + ''.join(f'<li><span>{n}</span>{t}</li>' for n, t in toc_items) + '</ol>'
toc += '''<div class="note"><b>How to read this report.</b> Every number carries a source marker [n] (see Appendix C, all accessed 15 Dec 2026).
Labels: <b>Fact</b> = stated by a source; <b>Estimate</b> = our calculation from sourced data; <b>Assumption</b> = analyst judgement to be verified.
Confidence: <span class="cf cfH">High</span> <span class="cf cfM">Med</span> <span class="cf cfL">Low</span>.</div>'''
pages.append(page('Contents', 'Contents', toc))

# ------------------------------------------------------------------ 2 MARKET
mk1 = f'''
<div class="cols2"><div>
<p>Across Greater Jakarta, occupancy has split by grade. Premium and middle-upper malls run close to 90%. Middle-lower malls hover around 60%,
and in Jakarta proper they fell to about 50% in Q1 2025{s('COL1','COL2','COL3')}. CBRE reports Jakarta stock of 3.43 m m² NLA, with 2025 demand
"led by high-end, upper-grade and experience-driven malls"{s('CBRE')}. Bodetabek occupancy slid from 82.5% (2018) to 68.9% (2022)
as new supply arrived{s('COL4')}.</p>
<h4>Class definitions used in this report</h4>
{table(['Class', 'Working definition (analyst framework)', 'Maps to'], [
 ['A', 'Destination mall, &gt;40k m² NLA, international brands, department store/hypermarket and cinema anchors, single owner', 'Colliers premium/middle-upper; KF Premium-A/A'],
 ['B', 'Mid-size community mall, 10–40k m² NLA, national brands, supermarket and cinema anchors', 'Colliers middle; KF Grade B'],
 ['C', 'Small neighbourhood or strip centre, or a strata trade centre, &lt;10–15k m² NLA, local tenants, value positioning', 'Colliers middle-lower; KF Grade C / strata'],
], widths=['8%', '62%', '30%'])}
<p class="small">Assumption <span class="cf cfM">Med</span>: brokers do not publish grade thresholds; size bands are ours. On this scale, BSD Plaza (NLA ~7k m²) is a <b>Class C+ neighbourhood centre</b> and Ararasa is a <b>Class C strip/community centre</b>.</p>
</div><div>
{img('assets/charts/C1_colliers_occupancy_grade.png', 'Occupancy by mall grade, Q1 2025. Middle-lower (orange) is the weak segment.', 'Colliers via Real Estate Asia [' + str(ORDER.index('COL1')+1) + ']', label='Fig 1. ')}
{img('assets/charts/C2_kf_leased_vs_strata.png', 'Jakarta occupancy by ownership scheme, 1H 2023.', 'Knight Frank Research [' + str(ORDER.index('KFJR')+1) + ']', w='80%', label='Fig 2. ')}
<p class="small">Knight Frank: "lower grade malls, particularly strata-titled malls, remained struggling… disruption from social commerce has been greatly affecting malls catering to lower-middle-income households"{s('KFJR')}.</p>
</div></div>'''
pages.append(page('2 · Market context', 'Class B/C malls are structurally weaker: about 60% occupancy vs about 90% for upper grades, and strata malls trail leased malls by ~12 points', mk1))

mk2 = f'''
<div class="cols2"><div>
{img('assets/charts/C3_bps_middle_class.png', 'Indonesia middle-class population (BPS Susenas). The "aspiring middle class" grew from 128.9 m to 137.5 m over the same period.', 'BPS via Bisnis.com / Detik [' + str(ORDER.index('BPS')+1) + ',' + str(ORDER.index('BPS2')+1) + ']', label='Fig 3. ')}
{table(['Signal (2025)', 'Data point', 'Src'], [
 ['Mall visits', '+10–15% YoY to May 2025 (APPBI)', s('KATA')],
 ['Visit growth, full year', '"less than 10%", below target; spending pattern shifts to cheaper unit prices', s('CNBC')],
 ['Why people come', '~80% come to watch/walk/meet; ~20% to buy (Hippindo)', s('CNBC')],
 ['F&amp;B', 'F&amp;B tenant sales +5–10% per month as browsers end up eating', s('CNBC')],
 ['Consumer confidence', 'BI index fell ~10 pts in H1 2025; layoffs 42,385 Jan–Jun 2025 (+32%)', s('KATA')],
], widths=['26%', '64%', '10%'])}
</div><div>
<h4>What "rojali / rohana" means for small malls</h4>
<p><b>Rojali</b> (rombongan jarang beli) and <b>rohana</b> (rombongan hanya nanya) describe crowds that come but do not buy.
APPBI ties this to weaker purchasing power in the middle-lower class{s('DETK','CNBC')}.</p>
<p>The implication is two-sided:</p>
<ul>
<li><b>Discretionary-led</b> Class B/C malls (fashion, gadgets, trade-centre formats) lose most, because their tenants rely on conversion.</li>
<li><b>Needs-led</b> centres are cushioned. Groceries, medicine, haircuts, bank transactions and cheap meals are bought regardless. Mall operators are already moving that way: Sinar Mas Land is "rejuvenating" QBIG with a school (ILON Academy), padel and sports tenants, arguing malls must become "community, social, experience and education spaces"{s('FORT')}.</li>
</ul>
<div class="callout"><b>Implication for this study.</b> The question is not "why do small malls survive despite the downturn". It is "which tenant and ownership model keeps conversion high when discretionary spend falls". BSD Plaza and Ararasa answer it differently.</div>
</div></div>'''
pages.append(page('2 · Market context', 'Demand side: a shrinking middle class still visits malls but spends selectively. That favours needs-based and F&amp;B tenants', mk2))

# ------------------------------------------------------------------ 3 LANDSCAPE
land_rows = [
 ['BSD Plaza', '1993', '0.0', '2.8', 'Neighbourhood, needs', '4.6'],
 ['Ararasa BSD', '2020', '2.8', '0.0', 'Strip/community, F&amp;B + services', '4.5'],
 ['ITC BSD', 'n/a', '0.8', '3.0', 'Strata trade centre', '4.4'],
 ['BSD Junction', '2006', '0.7', '3.0', 'Community (declined)', '4.1'],
 ['TerasKota', '2009', '1.9', '3.7', 'Community + cinema + hotel', '4.4'],
 ['QBIG BSD City', '2016', '2.9', '0.2', 'Power centre (home &amp; living)', '4.5'],
 ['The Breeze', '2013', '2.7', '2.8', 'Open-air lifestyle', '4.7'],
 ['AEON Mall BSD City', '2015', '3.6', '2.6', 'Regional destination', '4.7'],
 ['Living World Alam Sutera', '2011', '4.0', '4.6', 'Home-living destination (KLG)', '4.6'],
 ['Summarecon Mall Serpong', '2007', '5.7', '4.7', 'Regional destination', '4.7'],
]
l1 = f'''
<div class="cols2"><div>{img('assets/charts/M1_bsd_retail_landscape.png', 'Study malls (stars) with 1/3/5 km straight-line rings and peer malls (grey squares).', 'OpenStreetMap base; mall coordinates from Google Maps, ' + ACCESS, label='Fig 4. ')}</div>
<div>{table(['Mall', 'Open', 'km BP', 'km Ara', 'Positioning', '★'], land_rows, cls='t small', widths=['26%', '11%', '11%', '11%', '30%', '11%'])}
<p class="small">Distances: Estimate (haversine from Google Maps coordinates) <span class="cf cfH">High</span>. Opening years: see Section 7 sources. Ratings: Google Maps, {ACCESS}{s('GM')}. Review counts for mall-level listings are hidden in the no-login view (gap).</p>
<p>BSD City (≈5,950 ha permit area{s('BSDP')}) has one of the densest mall supplies in Indonesia. Within 5 km of the study malls there are at least four regional destinations (AEON, The Breeze, SMS, Living World). Yet the two oldest small formats on the eastern spine, BSD Plaza and ITC BSD, still trade, while BSD Junction next door has faded{s('UNTR')}.</p>
</div></div>'''
pages.append(page('3 · BSD City retail landscape', 'Ten malls in 5 km: destination giants in the CBD, with small convenience centres along the old Jl. Pahlawan Seribu spine and the newer west', l1))

l2 = f'''
<div class="cols2 w60"><div>{img('assets/charts/M3_catchment_anchors.png', 'Selected daily-life anchors around the two malls (housing clusters, schools, universities, hospitals, offices, transit).', 'Google Maps geocoding ' + ACCESS + '; OpenStreetMap base', label='Fig 5. ')}</div><div>
{table(['Anchor (selected)', 'km BSD Plaza', 'km Ararasa'], [
 ['RS Columbia Asia BSD (ex-RS Medika)', '0.8', '3.4'], ['Villa Melati Mas (housing)', '1.3', '2.5'], ['Al-Azhar BSD school', '1.6', '4.1'],
 ['Puspita Loka / Giri Loka (Sektor I–II)', '1.6–2.0', '4.0–4.6'], ['Wisma BCA BSD (office)', '1.8', '3.5'], ['De Park cluster', '2.1', '1.0'],
 ['Navapark / Foresta clusters', '2.4–2.8', '2.1–2.2'], ['Green Office Park (Unilever, SML HQ)', '2.6', '2.6'], ['Prasetiya Mulya Univ.', '3.4', '2.0'],
 ['ICE BSD (convention)', '3.7', '2.0'], ['KRL Rawa Buntu / Cisauk', '4.2 / 5.5', '5.6 / 4.7'],
], widths=['56%', '22%', '22%'])}
<p class="small">Estimate <span class="cf cfH">High</span> for distances; selection of anchors <span class="cf cfM">Med</span> (illustrative, not exhaustive).</p>
<h4>Catchment read-out</h4>
<ul class="small">
<li><b>BSD Plaza:</b> in the 1989–1990s first phase of BSD (Sektor I–IV), mature landed housing with older owners and a long tenure. Hospital, schools and offices sit within 2 km. Google Maps returned 17 schools and 2 housing complexes within 1 km (indicative POI count, <span class="cf cfL">Low</span>).</li>
<li><b>Ararasa:</b> western BSD next to De Park, Foresta and The Zora, newer and pricier clusters still filling up, with ICE and the university district 2 km away.</li>
<li><b>Population:</b> BSD City is cited at up to ~500,000 residents (Sinar Mas Land, Jul 2025). Kecamatan figures (BPS Tangsel / Kab. Tangerang) could not be retrieved (site blocks automated access). This gap is to be filled manually.</li>
</ul></div></div>'''
pages.append(page('3 · Catchment', 'BSD Plaza sits inside BSD\'s oldest, densest housing with a hospital 0.8 km away; Ararasa serves newer, wealthier but thinner western clusters', l2))

# ------------------------------------------------------------------ 4 BSD PLAZA
bp_facts = [
 ['Address', 'Jl. Pahlawan Seribu Sektor IV, Lengkong Wetan, Serpong, Tangerang Selatan 15322', 'Fact', CONF('High'), s('GM')],
 ['Coordinates / plus code', '-6.27942, 106.66275 · PMC7+63', 'Fact', CONF('High'), s('GM')],
 ['Opened', 'February 1993, the first mall in BSD (a June 1993 date also cited)', 'Fact', CONF('High'), s('WIKI', 'SGPC', 'KFBP')],
 ['Owner / developer', 'PT Bumi Serpong Damai Tbk (Sinar Mas Land); built with Indo Realty; contractor PT Citra Sukses Mandiri', 'Fact', CONF('Med'), s('WIKI', 'SGPC', 'KFBP')],
 ['Ownership model', '<b>Leased, single owner</b> (KF Map "Property Scheme: Lease"). No strata sale found. Pinhome shows a generic "sale price" field (conflict)', 'Fact', CONF('Med'), s('KFBP', 'PINH')],
 ['Floors', '3 (tenant listings reference GF, L1, L2 and L3: to verify)', 'Fact', CONF('Med'), s('WIKI', 'KFBP')],
 ['NLA / floor area', 'NLA 7,045 m² (KF); floor area ~15,000 m² (Wikipedia)', 'Fact', CONF('Med'), s('KFBP', 'WIKI')],
 ['Land area', '25,000 m² (Pinhome only)', 'Fact', CONF('Low'), s('PINH')],
 ['Build cost', 'Rp 15 bn (1993, phase 1)', 'Fact', CONF('Med'), s('WIKI', 'SGPC')],
 ['Renovation', 'Exterior completely redesigned, completed 2016', 'Fact', CONF('Med'), s('WIKI', 'SGPC')],
 ['Tenants (count)', '127 Google listings tagged; <b>82</b> judged in-mall and open', 'Estimate', CONF('Med'), s('GM')],
 ['Anchors', 'Super Indo (GF), XXI 4 screens / 688 seats, MR.DIY (L1), BEZA family food court', 'Fact', CONF('High'), s('GM', 'WIKI')],
 ['Hours / rating', '10:00–22:00 · Google 4.6★ (mall review count hidden)', 'Fact', CONF('High'), s('GM', 'PINH')],
 ['Parking', 'Large surface lot (also hosts evening hawker stalls). Capacity: <i>not publicly available</i>', 'Fact', CONF('Med'), s('PINH', 'GM')],
 ['Occupancy', '<i>Not publicly available.</i> Only 2 of 127 listings flagged "temporarily closed". To be measured by unit census', 'Estimate', CONF('Low'), s('GM')],
]
bp1 = f'''{table(['Item', 'Value', 'Type', 'Conf.', 'Src'], bp_facts, cls='t small', widths=['16%', '60%', '9%', '7%', '8%'])}
<div class="grid3b"><div>
{img('assets/auto/AUTO-01_bsdplaza_map.jpg', 'BSD Plaza (red circle) on Jl. Pahlawan Seribu, between old BSD sectors and the ITC BSD / BSD Junction cluster.', gm_src(), label='Fig 6. ')}</div><div>
{img('assets/auto/AUTO-02_bsdplaza_satellite.jpg', 'Satellite view: compact block with a large surface car park in front.', gm_src('Google Maps satellite'), label='Fig 7. ')}
</div><div>{qrblock('BSD Plaza', 'BSD Plaza Jl Pahlawan Seribu BSD')}</div></div>'''
pages.append(page('4 · BSD Plaza', 'BSD Plaza: a 33-year-old, 7,000 m² NLA leased centre owned by the township developer, anchored by grocery, cinema and value retail', bp1))

bp2 = f'''<div class="grid2">
{manual('IMG-02_bsdplaza_entrance.png', 'Main entrance and drop-off.', gm_src('Google Maps Photos'))}
{manual('IMG-03_bsdplaza_interior_atrium.png', 'Interior corridor / atrium (ground floor).', gm_src('Google Maps Photos'))}
{manual('IMG-04_bsdplaza_superindo.png', 'Super Indo supermarket, the weekly-visit anchor.', gm_src('Google Maps Photos, Super Indo Bumi Serpong Damai'))}
{manual('IMG-09_bsdplaza_xxi.png', 'BSD Plaza XXI: 7,110 Google reviews, the most-reviewed tenant.', gm_src('Google Maps Photos, BSD Plaza XXI'))}
</div>'''
pages.append(page('4 · BSD Plaza', 'On the ground, BSD Plaza reads as a no-frills daily-needs box: supermarket at the door, cinema upstairs', bp2))

bp3 = f'''
{img('assets/charts/Z1_bsdplaza_zoning.png', 'Indicative zoning by floor, reconstructed from tenant floor tags.', 'Analyst schematic from Google Maps listings (' + ACCESS + '), Wikipedia, Pinhome', label='Fig 8. ')}
<div class="grid3">
{manual('IMG-05_bsdplaza_directory_GF.png', 'Directory board, ground floor.', gm_src('Google Maps Photos'), h=50)}
{manual('IMG-06_bsdplaza_directory_L1.png', 'Directory board, level 1.', gm_src('Google Maps Photos'), h=50)}
{manual('IMG-07_bsdplaza_directory_L2.png', 'Directory board, level 2/3.', gm_src('Google Maps Photos'), h=50)}
</div>
<p class="small">No official floor directory was found online. The schematic is <b>INDICATIVE – not to scale</b>. Sources conflict on the XXI floor (L2 per Wikipedia, L3 per Pinhome). Directory photos will replace the schematic where legible.</p>'''
pages.append(page('4 · BSD Plaza layout', 'Layout logic: grocery and services at grade, value retail on L1, cinema and food court on top to pull shoppers through', bp3))

bpm = [r for r in ten if r['mall'] == 'BSD Plaza' and r['include_in_mix_analysis'] == 'Y']
bp4 = f'''<div class="cols2"><div>
{table(['KLG category', '# listings', '% count'], [[c, mixs['BSD Plaza']['counts'].get(c, 0), f"{pct('BSD Plaza', c):.0f}%"] for c in ['F&B', 'Fashion', 'Services', 'Health & Beauty', 'Kids & Entertainment', 'Electronics/Gadget', 'Home & Living', 'Grocery/Supermarket', 'Education/Courses', 'Other']], widths=['55%', '20%', '25%'])}
<p class="small">Estimate <span class="cf cfM">Med</span>: share of <b>listings</b>, not floor area. F&amp;B is inflated because each food-court stall is a listing. By <b>area</b>, Super Indo, XXI and MR.DIY likely dominate (Assumption <span class="cf cfL">Low</span>; area split <i>not publicly available</i>, measure on site).</p>
</div><div>
<h4>Traffic magnets (Google review counts as a footfall proxy)</h4>
{table(['Tenant', 'Role', 'Reviews', '★'], [
 ['BSD Plaza XXI', 'Cinema anchor', '7,110', '4.5'], ['Ikan Bakar Djamal', 'Destination F&amp;B', '2,553', '4.5'], ['Millenia Outlet', 'Value fashion', '774', '5.0'],
 ['Solaria', 'Family dining', '472', '3.9'], ['Super Indo', 'Grocery anchor', 'hidden', '4.3'], ['MR.DIY', 'Value home', 'hidden', '4.4'],
], widths=['38%', '32%', '15%', '15%'])}
<p class="small">Review counts are visible only for the top-4 directory entries in the no-login view{s('GM')}. For scale, AEON Mall BSD's XXI has 13,393 reviews: <b>the small mall's cinema draws ~half the engagement of the region's largest mall cinema.</b></p>
<h4>Signs of life (2023–2026)</h4>
<ul class="small"><li>Recent value/young-skewed entrants: MR.DIY, Mixue, Point Coffee, Puyo, Shihlin, JK Tea{s('GM')}.</li>
<li>Only 2 temporarily-closed listings out of 127; no "permanently closed" in-mall listing found.</li>
<li>Evening hawker economy in the car park (Pujasera, sate, pempek, pukis) adds a night-time trip reason.</li>
<li>No official website or verified Instagram found: marketing is low-touch and the mall relies on habit.</li></ul>
</div></div>'''
pages.append(page('4 · BSD Plaza tenancy', 'Tenancy is ~59% F&amp;B by count around three anchors. Its cinema alone generates half the review engagement of AEON\'s', bp4))

bp5 = f'''<div class="grid2">
{manual('IMG-08_bsdplaza_bezafoodcourt.png', 'BEZA family food court: local UMKM stalls at low price points.', gm_src('Google Maps Photos, BEZA Food Court'))}
{manual('IMG-11_bsdplaza_outdoor_kuliner.png', 'Outdoor kuliner stalls in the car park (evening).', gm_src('Google Maps Photos, Pujasera War G'))}
{manual('IMG-12_bsdplaza_public_space.png', 'Seating / public space used for hanging out (third place).', gm_src('Google Maps Photos'))}
{manual('IMG-10_bsdplaza_mrdiy.png', 'MR.DIY (L1): value home-improvement already trading here, a KLG-relevant signal.', gm_src('Google Maps Photos, MR.DIY BSD Plaza'))}
</div>'''
pages.append(page('4 · BSD Plaza third place', 'The "third place" at BSD Plaza is cheap food: an upstairs food court and a car-park kuliner scene that keeps the site busy after shops close', bp5))

# ------------------------------------------------------------------ 5 ARARASA
ar_facts = [
 ['Address', 'Jl. BSD Raya Utama No.12 (Kav. De Park Lot 1 No.9–11), Lengkong Kulon, Pagedangan, <b>Kab. Tangerang</b> 15331', 'Fact', CONF('High'), s('GM', 'FOOD')],
 ['Coordinates / plus code', '-6.28228, 106.63728 · PJ9P+3W; directly opposite QBIG (0.2 km)', 'Fact', CONF('High'), s('GM')],
 ['Opened', 'Market City supermarket 29 Apr 2020; mall + Temurasa Foodpark soft-opening 3 Jul 2020', 'Fact', CONF('High'), s('ARA1', 'ARA2')],
 ['Format at launch', '"Millennial & family" culinary centre: ~29 Temurasa food stalls + supermarket + kids, karaoke', 'Fact', CONF('High'), s('ARA2', 'SALS')],
 ['Operator', 'Ararasa (retail/culinary operator; also J.O. partner of Sinar Mas Land in EASTVARA, a different site). PT name: <i>not found</i>', 'Fact', CONF('Med'), s('KFEV', 'SMLE')],
 ['Land / developer', 'Inside the BSD City township (BSDE land); listed among BSD City retail properties', 'Fact', CONF('Low'), s('SMLM')],
 ['Ownership model', 'Likely <b>leased, single operator</b> (site carried a "Leasing Inquiries" menu). Not confirmed', 'Assumption', CONF('Low'), s('ARA1')],
 ['Floors', 'GF/L1 + L2 (per tenant listings)', 'Estimate', CONF('Med'), s('GM')],
 ['GFA / NLA', '<i>Not publicly available.</i> Method: measure footprint in Google Earth × floors, then verify on site', '—', CONF('Low'), ''],
 ['Tenants (count)', '<b>15</b> active in-mall listings (Dec 2026) vs ~30+ at launch (2020)', 'Estimate', CONF('Med'), s('GM', 'ARA2')],
 ['Closed', 'Market City → "Hemat Pluz" supermarket: <b>permanently closed</b>; 8Cultures: permanently closed; Temurasa Foodpark: no active listing', 'Fact', CONF('Med'), s('GM')],
 ['Hours / rating', 'Mall to 21:00; BK 24h; karaoke to 02:00 · Google 4.5★', 'Fact', CONF('High'), s('GM')],
 ['Digital', 'ararasa.com homepage redirects to an unrelated domain (site appears compromised)', 'Fact', CONF('High'), 'observed'],
]
ar1 = f'''{table(['Item', 'Value', 'Type', 'Conf.', 'Src'], ar_facts, cls='t small', widths=['16%', '60%', '9%', '7%', '8%'])}
<p class="small"><b>Name check:</b> "Ararasa" is also Sinar Mas Land's partner in <b>EASTVARA</b> (opened Jul 2024, 4.8 ha, AEON Supermarket). That is a different site and is excluded from this study, as instructed.</p>
<div class="grid3b"><div>
{img('assets/auto/AUTO-03_ararasa_map.jpg', 'Ararasa BSD (red circle) on Jl. BSD Raya Utama, opposite QBIG and next to the De Park cluster.', gm_src(), label='Fig 9. ')}</div><div>
{img('assets/auto/AUTO-04_ararasa_satellite.jpg', 'Satellite: a long, narrow building along the arterial. QBIG\'s large roofs sit across the road.', gm_src('Google Maps satellite'), label='Fig 10. ')}
</div><div>{qrblock('Ararasa BSD', 'Ararasa BSD')}</div></div>'''
pages.append(page('5 · Ararasa BSD', 'Ararasa BSD: a 2020 pandemic-era culinary centre opposite QBIG that has since lost its supermarket and most of its food park', ar1))

ar2 = f'''<div class="grid2">
{manual('IMG-13_ararasa_streetview_front.png', 'Street frontage on Jl. BSD Raya Utama.', gm_src('Google Street View'))}
{manual('IMG-14_ararasa_signage_entrance.png', 'ARARASA letter sign and entrance.', gm_src('Google Maps Photos'))}
{manual('IMG-15_ararasa_interior.png', 'Interior / corridor condition (look for vacant units).', gm_src('Google Maps Photos'))}
{manual('IMG-16_ararasa_burgerking.png', 'Burger King Ararasa (24h): the de-facto anchor, 1,678 reviews.', gm_src('Google Maps Photos, Burger King Ararasa'))}
</div>'''
pages.append(page('5 · Ararasa BSD', 'Today the frontage is carried by a 24-hour Burger King and a 24-hour pharmacy rather than by the mall brand', ar2))

ar3 = f'''
{img('assets/charts/Z2_ararasa_zoning.png', 'Indicative zoning by floor, Dec 2026.', 'Analyst schematic from Google Maps listings (' + ACCESS + ') and 2020 opening news', label='Fig 11. ')}
<div class="grid3">
{manual('IMG-17_ararasa_directory.png', 'Directory / floor board (if any).', gm_src('Google Maps Photos'), h=48)}
{manual('IMG-18_ararasa_L2_edutainment.png', 'L2: karaoke, ballet & martial-arts academies.', gm_src('Google Maps Photos'), h=48)}
{manual('IMG-19_ararasa_vacant_units.png', 'Vacant / shuttered units (ex-food park or ex-supermarket).', gm_src('Google Maps Photos'), h=48)}
</div>'''
pages.append(page('5 · Ararasa layout', 'The building has flipped from food park + grocery to quick-service F&amp;B at grade, with wellness and kids education upstairs', ar3))

arm = [r for r in ten if r['mall'] == 'Ararasa BSD']
ar4 = f'''<div class="cols2"><div>
<h4>Lifecycle 2020 → 2026</h4>
{table(['When', 'Event', 'Src'], [
 ['29 Apr 2020', 'Market City supermarket opens during COVID-19 restrictions', s('ARA1')],
 ['3 Jul 2020', 'Ararasa + Temurasa Foodpark soft-open with ~29 F&amp;B stalls; "millennial & family" concept', s('ARA2')],
 ['2020–22', 'Positioned as a culinary destination; directory lists 70+ restaurant entries (mostly food-park stalls)', s('FOOD', 'SALS')],
 ['Nov 2023', 'GrandLucky Superstore opens in BSD City (premium grocery competition)', s('GLKY')],
 ['Jul 2024', 'Ararasa co-develops EASTVARA with Sinar Mas Land (different site)', s('SMLE')],
 ['Feb 2025', 'AEON Supermarket opens at EASTVARA, targeting west BSD', s('AEV')],
 ['30 Apr 2025', 'Lulu Hypermarket at QBIG (across the road) closes', s('LULU')],
 ['by Dec 2026', 'Ararasa supermarket (Hemat Pluz, ex-Market City) and 8Cultures listed permanently closed; 15 active listings', s('GM')],
], widths=['18%', '72%', '10%'])}
</div><div>
<h4>Who keeps the lights on (Dec 2026)</h4>
{table(['Tenant', 'Category', 'Reviews', '★'], [
 ['Burger King (24h)', 'QSR', '1,678', '4.8'], ['Chien Khang Thang reflexology', 'Wellness', '869', '4.7'], ['HokBen (to 00:00)', 'QSR', '588', '4.2'],
 ['Apotek Glow+24', 'Pharmacy 24h', '334', '4.9'], ['Show Time Karaoke (to 02:00)', 'Night entertainment', 'n/a', '4.4'], ['AMPM Dance, Starlights ballet, Samurai Kids', 'Kids education', 'n/a', '4.9/—'],
], widths=['46%', '26%', '14%', '14%'])}
<p class="small">Tenant mix by listing count: F&amp;B {pct('Ararasa BSD','F&B'):.0f}%, health &amp; beauty {pct('Ararasa BSD','Health & Beauty'):.0f}%, education {pct('Ararasa BSD','Education/Courses'):.0f}%, entertainment {pct('Ararasa BSD','Kids & Entertainment'):.0f}%, services {pct('Ararasa BSD','Services'):.0f}% (n={mixs['Ararasa BSD']['n']}) <span class="cf cfM">Med</span>.</p>
<div class="callout"><b>Read-out.</b> Ararasa survived by turning into a <b>"habit + appointment" centre</b>: 24-hour food and medicine, plus scheduled kids classes and massages. These need no anchor and are resistant to rojali, but they generate small tickets and little cross-shopping. The supermarket failed where it was squeezed between Super Indo (0.2 km) and new premium grocers.</div>
</div></div>'''
pages.append(page('5 · Ararasa signs of life', 'Ararasa survived by trading destination dining for 24-hour convenience and appointment-based services, a defensive pivot, not a growth story', ar4))

# ------------------------------------------------------------------ 6 SCORECARD
hyp = [
 ['H1 Needs-based vs discretionary tenants', 'Strong', 'Grocery, ATM centre, salon, laundry, clinic/dental, food court, value retail (MR.DIY, outlets)', 'Medium', '24h pharmacy, QSR, reflexology, kids classes; lost grocery'],
 ['H2 Anchor strength', 'Strong', 'Super Indo + XXI (7,110 reviews) + MR.DIY; three distinct trip reasons', 'Weak', 'No anchor since the supermarket closed; Burger King is the de-facto magnet'],
 ['H3 Dense, close, loyal catchment', 'Strong', 'BSD Sektor I–IV mature housing, hospital 0.8 km, schools &lt;2 km, offices 1.8 km; 33 years of habit', 'Medium', 'Wealthier but newer, thinner western clusters (De Park 1 km); spillover from QBIG'],
 ['H4 Access &amp; parking', 'Medium', 'Arterial frontage, large surface lot; KRL 4+ km; BSD Link stop not verified', 'Medium', 'Arterial frontage opposite QBIG, parking "very large" (blog); KRL 4.7 km'],
 ['H5 Low rent lets local tenants survive', 'Medium', 'Many independent UMKM stalls and hawkers (inferred low occupancy cost); rents not public', 'Weak', 'Food-park stalls mostly gone, suggesting stall economics did not work; rents not public'],
 ['H6 Third place / community', 'Medium', 'Food court, evening kuliner, church service in-mall (GTI), cinema', 'Medium', 'Dance, ballet and martial-arts studios, karaoke, late-night QSR'],
 ['H7 Single owner + active management vs strata', 'Strong', 'Leased scheme, owned by the township developer; 2016 façade renewal; peers show strata/weak-anchor malls fading', 'Medium', 'Single operator (likely) but weak digital upkeep (compromised website)'],
 ['H8 Adaptability / repositioning', 'Strong', 'Department-store + bookstore era (1993) → grocery, value and outlets; façade renewed 2016', 'Medium', 'Pivoted from food park to services and edutainment within 6 years, a defensive move'],
]
rows = [[h, SC[a], f'<span class="small">{b}</span>', SC[c], f'<span class="small">{d}</span>'] for h, a, b, c, d in hyp]
sc1 = table(['Hypothesis', 'BSD Plaza', 'Evidence', 'Ararasa', 'Evidence'], rows, widths=['20%', '9%', '31%', '9%', '31%'])
sc1 += f'''<p class="small">Scores are analyst judgement (<span class="cf cfM">Med</span>) on desk evidence from Sections 3–5 and 7{s('GM','KFBP','KFJR','WIKI','ARA2')}. "Strong" = evidence from ≥2 independent sources and consistent with peer outcomes; "Weak" = evidence absent or contrary. H4/H5 need the site visit (traffic, parking counts, rent quotes).</p>
<div class="callout"><b>Pattern.</b> BSD Plaza scores Strong on the "hard" drivers: anchors, catchment, ownership and adaptation. Ararasa scores Medium on the "soft" drivers (services, community) and Weak on anchor and rent economics. <b>Soft drivers keep a centre alive; hard drivers keep it full.</b></div>'''
pages.append(page('6 · Hypothesis scorecard', 'BSD Plaza wins on anchors, catchment and single ownership; Ararasa survives only on soft drivers such as services and community', sc1))

why = f'''<div class="cols2"><div>
<h4>Destination vs convenience: different jobs</h4>
{table(['', 'Destination mall (AEON, SMS, LW)', 'Convenience centre (BSD Plaza)'], [
 ['Trip purpose', 'Leisure, family outing, comparison shopping', 'Groceries, ATM, medicine, quick meal, a film'],
 ['Frequency', 'Weekly–monthly (Assumption)', 'Several times a week (Assumption)'],
 ['Size / time cost', '70–77k m² NLA; parking, walking time', '~7k m² NLA; in and out in 20–40 min'],
 ['Price positioning', 'International brands, higher ticket', 'Value, local UMKM, outlets'],
 ['Rojali exposure', 'High: browsing without buying', 'Low: purchases are necessities'],
], widths=['22%', '39%', '39%'])}
<p class="small">NLA: AEON 77,000 m²{s('AEON')}; Living World 70,000 m²{s('KFLW')}; BSD Plaza 7,045 m²{s('KFBP')}. Frequencies are assumptions <span class="cf cfL">Low</span> to be tested via intercept survey.</p>
</div><div>
<h4>Why the giants do not kill them</h4>
<ol class="small">
<li><b>Different missions.</b> Big malls compete for discretionary leisure hours. BSD Plaza competes with Indomaret, pasar and ruko. With middle-class wallets squeezed, needs trips are the most stable traffic there is.</li>
<li><b>Friction.</b> A 3–4 km trip to AEON plus multi-storey parking and walking costs more time than a 5-minute stop at a surface-parked centre inside the neighbourhood.</li>
<li><b>Complementary anchors.</b> BSD Plaza's XXI and food court offer a cheaper "small night out". Its cinema draws about half the review engagement of AEON's (7,110 vs 13,393).</li>
<li><b>Failure cases share a trait.</b> BSD Junction (2006, next to ITC BSD) and Serpong Plaza declined with occupancy below 60%, blamed on a narrow tenant mix and no repositioning{s('UNTR','JUNC')}. The mall that died had no needs anchor. The one that lives has three.</li>
<li><b>But duplication does kill.</b> Ararasa's supermarket died within ~0.2 km of Super Indo BSD City while new premium grocers opened nearby. Convenience only protects you if your convenience is not duplicated next door.</li>
</ol></div></div>'''
pages.append(page('6 · Destination vs convenience', 'Big malls do not kill small ones because they do a different job; what kills a small mall is a weak or duplicated needs anchor', why))

# ------------------------------------------------------------------ 7 PEERS
peer = [
 ['BSD Plaza', '1993', 'NLA 7,045 m²; 3 fl.', 'Lease (single owner)', 'Super Indo, XXI, MR.DIY', 'Neighbourhood, needs', 'F&amp;B, fashion, services', '0.0 / 2.8', '4.6', s('KFBP','WIKI')],
 ['Ararasa BSD', '2020', 'n/a; 3 levels', 'Lease (likely)', 'None (BK 24h de facto)', 'Strip, services & F&amp;B', 'F&amp;B, H&amp;B, kids edu', '2.8 / 0.0', '4.5', s('ARA2','GM')],
 ['AEON Mall BSD City', '2015', 'NLA 77,000 m²; ~280 tenants', 'Lease (JV AEON-SML)', 'AEON store, XXI', 'Regional, Japanese family', 'Fashion, F&amp;B', '3.6 / 2.6', '4.7', s('AEON','AEO2')],
 ['The Breeze', '2013', '13.5 ha site; open-air', 'Lease (SML)', 'XXI, F&amp;B cluster', 'Lifestyle, open-air', 'F&amp;B, leisure', '2.7 / 2.8', '4.7', s('BRZE')],
 ['QBIG BSD City', '2016', '17.5 ha; GFA ~70,000 m²', 'Lease (SML)', 'AZKO, Informa, Mitra10, (Lulu closed 2025)', 'Power centre', 'Home &amp; living, kids', '2.9 / 0.2', '4.5', s('SMLR','QBIG','LULU')],
 ['Summarecon Mall Serpong', '2007', '55k m² (ph.1) + 60k (ph.2)', 'Lease (Summarecon)', 'Dept stores, XXI, market', 'Regional destination', 'Fashion, F&amp;B', '5.7 / 4.7', '4.7', s('SMS')],
 ['ITC BSD', 'n/a', 'n/a', '<b>Strata</b> trade centre', 'Ramayana, Transmart', 'Value trade centre', 'Fashion (114), F&amp;B', '0.8 / 3.0', '4.4', s('SMLR','GM')],
 ['TerasKota', '2009', 'NLA 25,000 m²; 3 fl.', 'Lease', 'CGV, Super Indo, Santika hotel', 'Community + leisure', 'F&amp;B, H&amp;B', '1.9 / 3.7', '4.4', s('KFTK','GM')],
 ['BSD Junction', '2006', 'n/a', 'n/a (to verify)', 'None identified', 'Community (faded)', 'n/a (no Google directory)', '0.7 / 3.0', '4.1', s('JUNC','UNTR')],
 ['Living World Alam Sutera (KLG)', '2011', 'NLA 70,000 m²; 5 fl.', 'Lease (Kawan Lama)', 'AZKO, Informa, XXI', 'Home-living destination', 'F&amp;B (134), H&amp;B', '4.0 / 4.6', '4.6', s('KFLW','KLLW')],
]
p1 = table(['Mall', 'Open', 'Size', 'Ownership', 'Anchors', 'Positioning', 'Dominant categories', 'km BP / Ara', '★', 'Src'], peer, cls='t small', widths=['13%', '6%', '13%', '11%', '14%', '11%', '12%', '8%', '5%', '7%'])
p1 += f'''<p class="small">Dominant categories from Google Maps directory group counts{s('GM')}. "n/a" = not publicly available in sources reviewed. Ratings: Google Maps, {ACCESS}. Distances: Estimate (haversine). Ownership for ITC: Sinar Mas Land describes itself as the pioneer of strata mall / trade centre (ITC) formats{s('SMLR')}.</p>
<div class="callout"><b>Matrix read-out.</b> The survivors among small and mid formats (BSD Plaza, TerasKota) are <b>leased, single-owner centres with a supermarket + cinema pair</b>. The faded one (BSD Junction) and the shrunk one (Ararasa) lack a functioning needs anchor. The strata trade centre (ITC) survives on value fashion and electronics plus a department-store anchor.</div>'''
pages.append(page('7 · Peer comparison', 'Survivors share a supermarket + cinema anchor pair and single ownership; the faded peers lack a working needs anchor', p1))

p2 = '<div class="grid4">' + ''.join(manual(f, c, gm_src('Google Maps Photos'), h=38) for f, c in [
 ('IMG-22_peer_aeon.png', 'AEON Mall BSD City'), ('IMG-23_peer_breeze.png', 'The Breeze BSD City'), ('IMG-24_peer_qbig.png', 'QBIG BSD City'), ('IMG-25_peer_sms.png', 'Summarecon Mall Serpong'),
 ('IMG-26_peer_itcbsd.png', 'ITC BSD City'), ('IMG-27_peer_teraskota.png', 'TerasKota'), ('IMG-28_peer_bsdjunction.png', 'BSD Junction'), ('IMG-29_peer_lwalamsutera.png', 'Living World Alam Sutera')]) + '</div>'
p2 += '<div class="qrrow">' + ''.join(qrblock(n, q) for n, q in [('AEON Mall BSD City', 'AEON Mall BSD City'), ('The Breeze', 'The Breeze BSD City'), ('QBIG', 'QBIG BSD City'), ('Summarecon Mall Serpong', 'Summarecon Mall Serpong'),
 ('ITC BSD', 'ITC BSD City'), ('TerasKota', 'TerasKota BSD'), ('BSD Junction', 'BSD Junction'), ('Living World Alam Sutera', 'Living World Alam Sutera')]) + '</div>'
pages.append(page('7 · Peer gallery', 'Peer set at a glance: four destination malls, one power centre, three community and value formats', p2))

# ------------------------------------------------------------------ 8 KLG
k1 = f'''<div class="cols2"><div>
<h4>Diagnosis: why LP traffic leans on KLG BUs</h4>
<p>Kawan Lama describes Living Plaza as "One Stop Shopping for Home Furnishing &amp; Lifestyle", combining AZKO, Informa, Toys Kingdom and Chatime with supermarkets, cinemas and F&amp;B{s('KLLP')}. It runs 30–33 sites since Cinere (2012){s('INVT','KLLP')}.
Home furnishing and hardware are <b>low-frequency, discretionary</b> purchases, exactly the categories rojali hits. A centre built around them inherits their visit frequency.</p>
<h4>Lessons from BSD Plaza → LP standards</h4>
{table(['Lever', 'BSD Plaza evidence', 'Proposed LP standard (to calibrate)'], [
 ['Needs heartbeat', 'Super Indo at the door; ATM centre; salon; laundry; dental', 'At least 1 non-KLG daily-needs anchor (grocery, or 24h pharmacy + clinic) + ATM cluster'],
 ['Small night out', '4-screen XXI; food court upstairs', 'Cinema or edutainment box (kids classes, padel/sports) as second trip reason'],
 ['Cheap F&amp;B spine', 'BEZA court + car-park kuliner stalls (UMKM)', 'Food hall with local UMKM tiers; activate parking for evening kuliner'],
 ['Community', 'Church service hall; long tenure', 'Bookable multi-purpose room / prayer room / event court; community calendar'],
 ['Hours', 'Shops to 22:00; hawkers later', '24h edge units (QSR, pharmacy) with a separate entrance'],
], cls='t small', widths=['18%', '38%', '44%'])}
</div><div>
<h4>Lessons from Ararasa (what not to do)</h4>
<ul class="small">
<li><b>Do not duplicate the needs anchor next to an incumbent.</b> A supermarket 0.2 km from Super Indo, as premium grocers arrived, did not survive.</li>
<li><b>Food-park concepts churn</b> without a steady anchor flow. Stall economics fail once novelty fades.</li>
<li><b>Services and edutainment are a floor, not a ceiling.</b> They keep units let but do not create cross-shopping.</li>
<li><b>Maintain digital basics.</b> A compromised website damages trust in a mall that relies on discovery.</li>
</ul>
<h4>Site-selection criteria (proposed)</h4>
{table(['Criterion', 'Threshold (draft)'], [
 ['Mature housing within 1 km / 3 km', 'Majority of land use residential; occupied &gt;10 years (Assumption)'],
 ['Needs-anchor duplication', 'No same-format grocer within 500 m'],
 ['Daily generators', 'Hospital / school cluster / office within 2 km'],
 ['Frontage &amp; parking', 'Arterial frontage, surface parking, easy right-in/right-out'],
 ['KLG cannibalisation', 'No AZKO/Informa within ~3 km (unless LW format)'],
], cls='t small', widths=['45%', '55%'])}
<p class="small">Thresholds are analyst assumptions <span class="cf cfL">Low</span>, to be calibrated against internal LP performance data.</p>
</div></div>'''
pages.append(page('8 · Implications: Living Plaza', 'To stand on its own traffic, Living Plaza must add a non-KLG daily-needs heartbeat and a cheap F&amp;B/community spine around the KLG boxes', k1))

k2 = f'''
{table(['', 'Living World (LW)', 'Living Plaza (LP)', 'Living Box (proposed role)'], [
 ['Benchmark', 'AEON BSD / SMS; LW Alam Sutera 70k m² NLA, 5 floors', 'BSD Plaza ~7k m² NLA, TerasKota 25k m² NLA', 'Single-box retail parks / ruko clusters'],
 ['Job', 'Destination: leisure, comparison shopping', 'Convenience-plus: weekly needs + KLG home', 'Proximity: top-up home &amp; hardware needs'],
 ['Catchment', '5–10 km, car-based', '1–3 km, mature housing', '&lt;1–2 km, dense housing or ruko corridor'],
 ['Anchors', 'Multiple KLG flagships + cinema + F&amp;B district', 'Non-KLG grocery/pharmacy + cinema/edutainment + 2–4 KLG BUs', 'AZKO compact + 1 service (Chatime / key-cut / paint mixing)'],
 ['Non-KLG share', 'High (fashion, F&amp;B)', 'Target ≥40–50% of units non-KLG needs/F&amp;B (Assumption)', 'Low'],
 ['Third place', 'Events, atrium, F&amp;B', 'Food hall, community room, evening kuliner', 'Not required'],
 ['Visit frequency target', 'Monthly', 'Weekly', 'Ad-hoc / urgent'],
], cls='t small', widths=['16%', '28%', '28%', '28%'])}
<p class="small">Living World facts{s('KLLW','KFLW')}; BSD Plaza and TerasKota{s('KFBP','KFTK')}. LP current size bands and Living Box specification: <i>internal KLG data, not in public sources</i>. Fill before the BOD session. Non-KLG share target: Assumption <span class="cf cfL">Low</span>.</p>
<div class="callout"><b>Tiering rule of thumb.</b> LW wins on <b>breadth</b>, LP must win on <b>frequency</b>, and Living Box wins on <b>proximity</b>. BSD Plaza shows that a ~7k m² NLA centre can sustain frequency for 30+ years if the frequency comes from non-discretionary tenants. LP should be specified around that frequency engine, with KLG BUs as the differentiator rather than the traffic generator.</div>'''
pages.append(page('8 · Implications: format tiering', 'Tiering: LW sells breadth, LP should sell frequency and Living Box proximity. BSD Plaza is the frequency template for LP', k2))

sn = json.load(open(A('data', 'klg_competitor_stores.json')))
near_rows = sorted([(x['name'], 'KLG' if x['brand'] in {'AZKO', 'Informa', 'Toys_Kingdom', 'Selma', 'Ataru', 'Pet_Kingdom', 'Eye_Soul', 'Ace_Hardware'} else 'Competitor', x['d_bsdplaza'], x['d_ararasa']) for x in sn], key=lambda r: r[2])
k3 = f'''<div class="cols2 w55"><div>{img('assets/charts/M2_klg_competitor_network.png', 'KLG stores (blue) and home-improvement/furnishing competitors (orange) within ~5 km.', 'Google Maps search ' + ACCESS + '; OpenStreetMap base', label='Fig 12. ')}</div><div>
{table(['Store', 'Type', 'km BP', 'km Ara'], [[esc(n[:34]), t, f'{a:.1f}', f'{b:.1f}'] for n, t, a, b in near_rows[:16]], cls='t small', widths=['56%', '18%', '13%', '13%'])}
</div></div>
<div class="cols2"><div><h4>Around Ararasa / QBIG: saturated</h4><p class="small">Within 0.5 km: AZKO QBig (3,640 reviews), Informa QBIG (3,488), Ataru, Toys Kingdom, Pet Kingdom, Eye Soul, Chatime, plus Mitra10 QBig and COURTS Megastore{s('GM')}. <b>No home-improvement white space.</b> The opportunity here is to use QBIG's KLG cluster as Ararasa's de-facto anchor, e.g. for services tie-ins (installation, key-cutting, custom furniture showroom).</p></div>
<div><h4>Around BSD Plaza: white space</h4><p class="small">No KLG home store within <b>2.8 km</b>: nearest are AZKO QBig 2.8 km, ACE AEON 3.6 km and Living World 4.0 km. MR.DIY already trades <b>inside</b> BSD Plaza and Mitra10 sits 3.0–3.3 km away. The surrounding housing dates from BSD's first phase (1989–1990s), an ageing stock that implies repair/renovation demand (Assumption <span class="cf cfM">Med</span>). <b>Test an AZKO compact / Living Box in the old-BSD sectors, or a concession in or next to BSD Plaza.</b></p></div></div>'''
pages.append(page('8 · Implications: BU opportunity', 'BU white space is east, not west: no KLG home store within 2.8 km of BSD Plaza, while the QBIG side is already saturated', k3))

# ------------------------------------------------------------------ 9 RECS
recs = f'''<ol class="recs">
<li><b>Re-anchor Living Plaza on frequency.</b> Make one non-KLG daily-needs anchor (grocery, or 24h pharmacy + clinic) and an ATM cluster a design standard for every new LP. Retrofit the 3–5 weakest LPs first. <i>KPI: share of visits not ending in a KLG transaction.</i></li>
<li><b>Build a cheap-food and community spine.</b> A food hall with local UMKM tiers, an evening kuliner zone using the car park, and a bookable community room or kids-class space. BSD Plaza's food court and car-park hawkers, and Ararasa's academies, show these keep a centre busy after retail closes.</li>
<li><b>Write anchor-duplication into site selection.</b> No same-format grocer within 500 m; mature housing within 1–3 km; hospital/school/office generators within 2 km; arterial frontage with surface parking.</li>
<li><b>Keep single ownership and refresh on a cycle.</b> Avoid strata structures (KF: strata ~12 pts lower occupancy). Budget a façade/common-area refresh every ~8–10 years, as BSD Plaza did in 2016 (Assumption on cycle length).</li>
<li><b>Pilot a Living Box / AZKO compact in old BSD (Sektor I–IV)</b>, the gap east of QBIG, ideally within 1 km of BSD Plaza to borrow its grocery traffic. Validate with a site visit and MR.DIY basket observation.</li>
<li><b>Monitor small-mall health cheaply.</b> A quarterly Google Maps scrape (tenant count, closures, ratings, review deltas) as an early-warning dashboard for LP and competitor centres. The scripts in this pack already do this.</li>
<li><b>Use Ararasa as a cautionary case in Store Concept training.</b> Novelty F&amp;B plus a duplicated grocery anchor leads to churn within 5 years.</li>
</ol>'''
pages.append(page('9 · Recommendations', 'Seven actions: re-anchor LP on frequency, add a community/food spine, codify site rules, and pilot a compact home box in old BSD', recs))

chk = table(['#', 'What to verify', 'How', 'When', 'Output'], [
 ['1', 'Footfall at main entrances', 'Clicker count 15 min/hour at each entrance', 'Weekday 11–13, 17–19; Sat 11–13, 19–21', 'Visits/hour, peak profile'],
 ['2', 'Unit census and occupancy', 'Walk every floor; mark open / closed / "disewakan" units; photo each floor', 'Any weekday 11:00', 'Occupancy % (units), vacancy map'],
 ['3', 'Directory boards', 'Photograph each floor\'s directory', 'Same visit', 'Replace schematic zoning'],
 ['4', 'Parking', 'Count bays and occupied bays (car/motor); note valet/attendant', 'Sat 19:00 and weekday 12:00', 'Capacity and peak utilisation'],
 ['5', 'Anchor productivity', 'Super Indo: open tills, queue length, basket fill', 'Sat 11:00, weekday 18:00', 'Relative grocery intensity'],
 ['6', 'Visitor profile', '30–50 intercepts: home area, frequency, purpose, travel time, other malls used', 'Weekend + weekday', 'Catchment and frequency validation (H3)'],
 ['7', 'Rents and ownership', 'Ask management / leasing: rent per m², service charge, lease vs strata, unit sizes', 'Office hours', 'Validate H5 and H7'],
 ['8', 'Third-place use', 'Count seated non-buying visitors in food court / public areas; evening hawker activity', '19:00–21:00', 'Validate H6'],
 ['9', 'Ararasa specifics', 'Status of ex-Temurasa and ex-supermarket space; floor naming; total units', 'Weekday', 'Confirm shrink and vacancy'],
 ['10', 'KLG opportunity', 'Observe MR.DIY bag carriers; price-check 20 SKUs vs AZKO; walk-time to nearest AZKO', 'Sat 11–13', 'Demand signal for Living Box'],
 ['11', 'Access', 'Nearest BSD Link / feeder stop; walking route quality; drop-off', 'Any', 'Validate H4'],
], cls='t small', widths=['4%', '20%', '36%', '20%', '20%'])
pages.append(page('9 · Site-visit checklist', 'Eleven checks close the desk-research gaps: footfall, occupancy, parking, rents and the KLG demand signal', chk + '<p class="small">Bring: clicker counter, floor sheet printouts, the QR codes in this report for navigation. Two people × two days covers both malls.</p>'))

# ------------------------------------------------------------------ APPENDIX
def tenant_tbl(mall, chunk):
    return table(['Tenant', 'KLG category', 'Floor', '★', 'Role', 'In-mall conf.'],
                 [[esc(r['tenant_name'][:40]), esc(r['klg_category']), r['floor_if_stated'], (r['google_rating'] if re.match(r'^[0-9.]+$', r['google_rating'] or '') else '–'), esc(r['role']), r['in_mall_confidence']] for r in chunk],
                 cls='t tiny', widths=['38%', '17%', '11%', '6%', '18%', '10%'])
bpi = [r for r in ten if r['mall'] == 'BSD Plaza' and r['include_in_mix_analysis'] == 'Y']
ari = [r for r in ten if r['mall'] == 'Ararasa BSD']
pages.append(page('Appendix A · Tenant list', f'BSD Plaza: {len(bpi)} in-mall, open tenant listings (of 127 tagged on Google Maps)', tenant_tbl("BSD Plaza", bpi) + f'<p class="small">Full list including excluded listings (nearby ruko, offices, mis-tagged) in data/tenants.csv. Source: Google Maps directory, {ACCESS}.</p>'))
pages.append(page('Appendix A · Tenant list', f'Ararasa BSD: {len([r for r in ari if r["include_in_mix_analysis"]=="Y"])} active listings plus closed anchors', tenant_tbl('Ararasa BSD', ari) + f'<p class="small">Includes permanently-closed listings (shown for lifecycle). Launch-era (Jul 2020) Temurasa tenants for reference: Janji Jiwa, Jiwa Toast, Dumdum Thai Tea, Montato, Bakmi Rudy, Cakwe Xi De Li, Sop Ikan Batam, Siomay Leeloo, Soto Ambengan, Kwetiau Sapi Achai, Konro Maraja and ~18 more{s("ARA2")}.</p>'))

meth = f'''<div class="cols2"><div>
<h4>Method</h4>
<ol class="small">
<li><b>Desk research</b> (news, broker reports, developer pages, theses), with sources from 2024–2026 preferred; older sources used for history only.</li>
<li><b>Google Maps automated capture</b> (headless browser, no login): place panels, mall directories (by category chip), store searches around each mall, landmark geocoding, map and satellite screenshots.</li>
<li><b>Tenant curation:</b> each listing classified into 10 KLG categories by Google type plus manual overrides; "in-mall confidence" from address and floor tags. Listings pointing to nearby ruko or offices were excluded from mix statistics.</li>
<li><b>Distances:</b> haversine straight-line from Google coordinates.</li>
<li><b>Scorecard:</b> 3-level analyst judgement against explicit evidence; peers used as natural experiments.</li>
</ol>
<h4>Limitations</h4>
<ul class="small"><li>Google's no-login view hides mall-level review counts and most tenant review counts.</li>
<li>Directory listings include some mis-tagged nearby businesses (handled via confidence flag).</li>
<li>Listing counts ≠ floor area; occupancy cannot be derived from listings.</li></ul>
</div><div>
<h4>Data not publicly available (to collect)</h4>
{table(['Item', 'Status / how to estimate'], [
 ['Footfall (both malls)', 'Not public. Site counts (checklist #1); optionally mobile-location data vendor'],
 ['Occupancy / vacancy', 'Not public. Unit census (#2)'],
 ['Rents, service charges', 'Not public. Leasing enquiry (#7)'],
 ['Ararasa GFA/NLA, unit count', 'Not public. Google Earth footprint × floors; verify on site'],
 ['BSD Plaza unit count, parking bays', 'Not public. Site count'],
 ['Population by kecamatan', 'BPS portal blocked automated access. Download Tangsel & Kab. Tangerang "Dalam Angka" manually'],
 ['ITC BSD opening year; BSD Junction ownership', 'Not found. Ask Sinar Mas Land / site management'],
 ['Official Instagram (both malls)', 'No verified account found'],
 ['Mall-level Google review counts', 'Hidden in no-login view. Read manually when logged in'],
 ['BSD Link stops serving each mall', 'Not verified. Check the BSD Link app/route map'],
], cls='t small', widths=['40%', '60%'])}
</div></div>'''
pages.append(page('Appendix B · Methodology', 'Methodology, limitations and the list of data that is not publicly available', meth))
srcs = '<ol class="srcs">' + ''.join(f'<li>{esc(t)}. <a href="{u}">{esc(u)}</a> (accessed {d})</li>' for t, u, d in SRC.values()) + '</ol>'
pages.append(page('Appendix C · Sources', 'Sources', srcs))

# ------------------------------------------------------------------ CSS + render
CSS = '''
@page { size: A4; margin: 16mm 14mm 16mm 14mm;
  @top-left { content: "BSD Plaza & Ararasa BSD · Case study''' + (' · DRAFT' if MODE == 'draft' else '') + '''"; font: 7.5pt "DejaVu Sans"; color: #888; }
  @top-right { content: "Kawan Lama Group · Internal"; font: 7.5pt "DejaVu Sans"; color: #888; }
  @bottom-right { content: counter(page); font: 8pt "DejaVu Sans"; color: #666; } }
@page:first { @top-left { content: none } @top-right { content: none } @bottom-right { content: none } }
body { font-family: "DejaVu Sans", sans-serif; font-size: 8.6pt; color: #191919; line-height: 1.38; }
.page { page-break-before: always; }
.cover { padding-top: 14mm; }
.cover h1 { font-size: 27pt; line-height: 1.12; margin: 6mm 0 3mm; color: #0d2b52; }
.kicker { font-size: 9pt; color: #257de0; font-weight: bold; text-transform: uppercase; letter-spacing: .5px; }
.sub { font-size: 12pt; color: #444; margin-bottom: 6mm; }
.meta { font-size: 8pt; color: #555; margin-top: 6mm; border-top: 1px solid #ddd; padding-top: 3mm; }
.sec { font-size: 7.5pt; color: #257de0; font-weight: bold; text-transform: uppercase; letter-spacing: .4px; }
h2.at { font-size: 13.5pt; line-height: 1.22; margin: 1mm 0 4mm; color: #0d2b52; border-bottom: 2px solid #257de0; padding-bottom: 2mm; }
h4 { font-size: 9.5pt; margin: 3mm 0 1.5mm; color: #0d2b52; }
p { margin: 0 0 2mm; } ul, ol { margin: 0 0 2mm; padding-left: 5mm; } li { margin-bottom: 1mm; }
.small, .small li { font-size: 7.6pt; } .lead { font-size: 10pt; background: #eef5fd; padding: 3mm; border-left: 3px solid #257de0; margin-bottom: 3mm; }
.cols2 { display: flex; gap: 6mm; } .cols2 > div { flex: 1; min-width: 0; }
.cols2.w60 > div:first-child { flex: 1.25; } .cols2.w55 > div:first-child { flex: 1.15; }
.grid2 { display: flex; flex-wrap: wrap; gap: 4mm; } .grid2 > figure { width: 48% !important; }
.grid3b { display: flex; gap: 4mm; } .grid3b > div { flex: 1; } .grid3b > div:last-child { flex: .55; } .grid3b .qr { flex-direction: column; align-items: flex-start; } .grid3b .qr img { width: 28mm; height: 28mm; }
.grid3 { display: flex; gap: 3mm; } .grid3 > figure { width: 32% !important; }
.grid4 { display: flex; flex-wrap: wrap; gap: 3mm; } .grid4 > figure { width: 23.5% !important; }
figure { margin: 0 0 3mm; page-break-inside: avoid; } figure img { display: block; border: 1px solid #e3e3e3; }
figcaption { font-size: 7pt; color: #444; margin-top: 1mm; } .srcline { color: #888; font-style: italic; }
.ph { background: #d9d9d9; border: 1px dashed #999; display: flex; align-items: center; justify-content: center; text-align: center; font-size: 7.5pt; color: #333; }
.ph span { font-size: 6.5pt; color: #666; }
table.t { width: 100%; border-collapse: collapse; margin-bottom: 2.5mm; table-layout: fixed; page-break-inside: avoid; }
table.t th { background: #0d2b52; color: white; font-size: 7.4pt; text-align: left; padding: 1.2mm 1.5mm; }
table.t td { border-bottom: 1px solid #e6e6e6; padding: 1.1mm 1.5mm; vertical-align: top; font-size: 7.8pt; word-wrap: break-word; }
table.small td { font-size: 7.1pt; } table.tiny { page-break-inside: auto; } table.tiny tr { page-break-inside: avoid; } table.tiny td { font-size: 6.5pt; padding: .6mm 1.2mm; } table.tiny th { font-size: 6.6pt; }
.cf { font-size: 6.5pt; padding: .2mm 1mm; border-radius: 2px; color: white; } .cfH { background: #008a17; } .cfM { background: #d28e05; } .cfL { background: #ec4647; }
.sc { font-size: 7pt; font-weight: bold; padding: .4mm 1.5mm; border-radius: 2px; } .s3 { background: #d8f0dc; color: #0b5b18; } .s2 { background: #fdeccc; color: #7a5200; } .s1 { background: #fbdada; color: #8e1c1c; }
.src { color: #257de0; font-size: 6pt; }
.callout { background: #fff6e8; border-left: 3px solid #f47230; padding: 2.5mm 3mm; margin: 2mm 0; font-size: 8pt; }
.note { background: #f4f4f4; padding: 2.5mm; font-size: 7.6pt; margin-top: 3mm; }
.qr { display: flex; gap: 3mm; align-items: center; font-size: 6.8pt; margin: 1mm 0 2mm; } .qr img { width: 19mm; height: 19mm; } .qr a { color: #257de0; word-break: break-all; }
.qrrow { display: flex; flex-wrap: wrap; gap: 1mm 4mm; } .qrrow .qr { width: 46%; } .qrrow .qr img { width: 15mm; height: 15mm; }
.toc { font-size: 11pt; list-style: none; padding: 0; } .toc li { padding: 2mm 0; border-bottom: 1px solid #e6e6e6; } .toc span { display: inline-block; width: 10mm; color: #257de0; font-weight: bold; }
.recs li { font-size: 9pt; margin-bottom: 3mm; } .srcs li { font-size: 7pt; word-break: break-all; }
a { color: #257de0; text-decoration: none; }
'''
if MODE == 'draft':
    CSS += 'body::before{content:"DRAFT";position:fixed;top:45%;left:22%;font-size:110pt;color:rgba(200,0,0,.05);transform:rotate(-30deg);}'
doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>BSD Plaza & Ararasa BSD case study</title><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
name = 'DRAFT_BSD_Plaza_Ararasa' if MODE == 'draft' else 'BSD_Plaza_Ararasa_Report'
open(A('output', name + '.html'), 'w').write(doc)
HTML(string=doc, base_url=ROOT).write_pdf(A('output', name + '.pdf'))
print('written', name, 'pages built:', len(pages), 'missing manual images:', len(set(MISSING)))
print(sorted(set(MISSING)))
print('auto photos used:', len(set(AUTO_USED)))
