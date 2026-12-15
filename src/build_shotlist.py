"""Builds assets/shot_list.md and data/shot_links.json (input for src/check_links.js)."""
import json, os, sys
from urllib.parse import quote_plus

def gm(q):
    return 'https://www.google.com/maps/search/?api=1&query=' + quote_plus(q)

def sv(lat, lng):
    return f'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint={lat},{lng}'

BP = (-6.2794175, 106.6627452)
AR = (-6.2822752, 106.6372762)
CROP = ' Simpan **fotonya saja**: crop menu/tombol Google (atau biarkan, saya yang crop).'
SVI = 'Klik link → di pojok **kanan bawah** peta ada ikon **orang kecil kuning** (Street View). Tarik ikon itu ke **jalan di depan mall** (jalan berubah biru), lepaskan. Putar gambar dengan drag mouse sampai gedung + tulisan nama mall terlihat utuh, lalu screenshot.'
PHOTOS = 'Klik link → panel kiri muncul → klik tab **Foto / Photos** (atau klik foto besar paling atas).'

# (file, link, what, used_in, priority)
ROWS = [
 ('IMG-01_bsdplaza_streetview_front.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  'Street View tampak depan BSD Plaza dari **Jl. Pahlawan Seribu**. ' + SVI,
  'Cover + Section 4 (hal. 1, 9)', 'Wajib'),
 ('IMG-02_bsdplaza_entrance.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  PHOTOS + ' Pilih foto **pintu masuk / lobby** mall (tampak orang & pintu kaca).' + CROP,
  'Section 4 – On the ground (hal. 9)', 'Wajib'),
 ('IMG-03_bsdplaza_interior_atrium.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  PHOTOS + ' Pilih filter **"Di dalam" / "Inside"** atau **"Suasana" / "Vibe"** → foto koridor/atrium di dalam mall.' + CROP,
  'Section 4 – On the ground (hal. 9)', 'Wajib'),
 ('IMG-04_bsdplaza_superindo.png', gm('Super Indo Bumi Serpong Damai BSD Plaza'),
  PHOTOS + ' Pilih foto **depan toko Super Indo** (logo kuning-merah terlihat) atau lorong rak.' + CROP,
  'Section 4 – On the ground (hal. 9)', 'Wajib'),
 ('IMG-05_bsdplaza_directory_GF.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  PHOTOS + ' Scroll foto sampai ketemu **papan direktori / peta lantai** (daftar nama toko). Yang ini untuk Lantai Dasar/GF. Kalau hanya ada 1 papan untuk semua lantai, simpan dengan nama ini saja dan lewati No. 6 & 7. Pastikan tulisan terbaca (zoom dulu sebelum screenshot).',
  'Section 4 – Layout (hal. 10)', 'Wajib'),
 ('IMG-06_bsdplaza_directory_L1.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  'Sama seperti No. 5, tapi papan direktori **Lantai 1 / UG**. Kalau tidak ada, lewati.',
  'Section 4 – Layout (hal. 10)', 'Opsional'),
 ('IMG-07_bsdplaza_directory_L2.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  'Sama seperti No. 5, tapi papan direktori **Lantai 2** (lantai XXI). Kalau tidak ada, lewati.',
  'Section 4 – Layout (hal. 10)', 'Opsional'),
 ('IMG-08_bsdplaza_bezafoodcourt.png', gm('BEZA Food Court BSD Plaza'),
  PHOTOS + ' Pilih foto **area duduk food court** dengan deretan stand makanan.' + CROP,
  'Section 4 – Third place (hal. 12)', 'Wajib'),
 ('IMG-09_bsdplaza_xxi.png', gm('BSD Plaza XXI'),
  PHOTOS + ' Pilih foto **lobby bioskop / loket tiket XXI**.' + CROP,
  'Section 4 – On the ground (hal. 9)', 'Wajib'),
 ('IMG-10_bsdplaza_mrdiy.png', gm('MR.DIY BSD Plaza'),
  PHOTOS + ' Pilih foto **depan toko MR.DIY** atau lorong raknya (relevan untuk KLG).' + CROP,
  'Section 4 – Third place (hal. 12)', 'Wajib'),
 ('IMG-11_bsdplaza_outdoor_kuliner.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  PHOTOS + ' Cari foto **area parkir/halaman pada malam hari dengan tenda/gerobak kuliner** (filter "Suasana"/"Vibe" atau "Terbaru"/"Latest"). Kalau tidak ada, lewati.',
  'Section 4 – Third place (hal. 12)', 'Opsional'),
 ('IMG-12_bsdplaza_public_space.png', gm('BSD Plaza Jl. Pahlawan Seribu Serpong'),
  PHOTOS + ' Cari foto **area duduk/nongkrong umum** (bangku, teras, area depan). Kalau tidak ada, lewati.',
  'Section 4 – Third place (hal. 12)', 'Opsional'),
 ('IMG-13_ararasa_streetview_front.png', gm('Ararasa BSD'),
  'Street View tampak depan Ararasa dari **Jl. BSD Raya Utama** (seberang QBIG). ' + SVI,
  'Section 5 – Ararasa (hal. 14)', 'Wajib'),
 ('IMG-14_ararasa_signage_entrance.png', gm('Ararasa BSD'),
  PHOTOS + ' Pilih foto **papan nama / pintu masuk Ararasa**. Utamakan foto terbaru (filter "Terbaru"/"Latest" kalau ada).' + CROP,
  'Section 5 – Ararasa (hal. 14)', 'Wajib'),
 ('IMG-15_ararasa_interior.png', gm('Ararasa BSD'),
  PHOTOS + ' Pilih foto **bagian dalam mall** (koridor, eskalator, atau area tengah). Utamakan foto 2024–2026.' + CROP,
  'Section 5 – Ararasa (hal. 14)', 'Wajib'),
 ('IMG-16_ararasa_burgerking.png', gm('Burger King Ararasa'),
  PHOTOS + ' Pilih foto **tampak depan Burger King** (menempel di gedung Ararasa).' + CROP,
  'Section 5 – Ararasa (hal. 14)', 'Wajib'),
 ('IMG-17_ararasa_directory.png', gm('Ararasa BSD'),
  PHOTOS + ' Cari foto **papan direktori / daftar tenant**. Zoom supaya tulisan terbaca. Kalau tidak ada sama sekali, tulis "tidak ada" saat upload.',
  'Section 5 – Layout (hal. 15)', 'Wajib'),
 ('IMG-18_ararasa_L2_edutainment.png', gm('AMPM Dance Studio Ararasa BSD'),
  PHOTOS + ' Pilih foto **studio/kelas** (dance, balet, atau karate) di lantai atas Ararasa. Alternatif: cari "Starlights Academy Ararasa" atau "Samurai Kids BSD".' + CROP,
  'Section 5 – Layout (hal. 15)', 'Opsional'),
 ('IMG-19_ararasa_vacant_units.png', gm('Ararasa BSD'),
  PHOTOS + ' Cari foto yang menunjukkan **unit kosong / toko tutup / area eks-supermarket (Market City / Hemat Pluz)**. Filter "Terbaru"/"Latest" membantu. Kalau tidak ada, lewati.',
  'Section 5 – Layout (hal. 15)', 'Opsional'),
 ('IMG-20_ararasa_social_x.png', 'https://x.com/ararasa_bsd',
  'Akun X (Twitter) @Ararasa_BSD: screenshot **halaman profil** (foto profil, bio, tanggal post terakhir). Mungkin perlu login X. Catatan: website ararasa.com saat ini mengarah ke situs lain (kemungkinan diretas) – **jangan dibuka**. Instagram resmi tidak ditemukan.',
  'Section 5 – Signs of life (cadangan)', 'Opsional'),
 ('IMG-21_bsdplaza_wikipedia.png', 'https://id.wikipedia.org/wiki/BSD_Plaza',
  'Halaman Wikipedia BSD Plaza: screenshot **bagian atas artikel + kotak info di kanan** (tahun buka, luas). Website/Instagram resmi BSD Plaza tidak ditemukan.',
  'Section 4 – Profile (cadangan)', 'Opsional'),
 ('IMG-22_peer_aeon.png', gm('AEON Mall BSD City'),
  PHOTOS + ' Pilih **1 foto tampak luar gedung** (fasad + logo AEON).' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-23_peer_breeze.png', gm('The Breeze BSD City'),
  PHOTOS + ' Pilih **1 foto suasana outdoor The Breeze** (danau/jalur pejalan kaki).' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-24_peer_qbig.png', gm('QBIG BSD City'),
  PHOTOS + ' Pilih **1 foto tampak luar QBIG** (area parkir terbuka + deretan toko).' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-25_peer_sms.png', gm('Summarecon Mall Serpong'),
  PHOTOS + ' Pilih **1 foto tampak luar / atrium utama** Summarecon Mall Serpong.' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-26_peer_itcbsd.png', gm('ITC BSD City'),
  PHOTOS + ' Pilih **1 foto tampak depan ITC BSD**.' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-27_peer_teraskota.png', gm('TerasKota BSD'),
  PHOTOS + ' Pilih **1 foto tampak depan TerasKota**.' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-28_peer_bsdjunction.png', gm('BSD Junction'),
  PHOTOS + ' Pilih **1 foto tampak depan BSD Junction** (utamakan foto terbaru untuk menunjukkan kondisinya sekarang).' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-29_peer_lwalamsutera.png', gm('Living World Alam Sutera'),
  PHOTOS + ' Pilih **1 foto tampak luar gedung Living World** (logo terlihat).' + CROP,
  'Section 7 – Peer gallery (hal. 20)', 'Wajib'),
 ('IMG-30_klg_azko_qbig.png', gm('AZKO QBig BSD'),
  PHOTOS + ' Pilih **1 foto tampak depan AZKO QBig** (contoh cluster KLG di seberang Ararasa).' + CROP,
  'Section 8 – BU opportunity (cadangan)', 'Opsional'),
 ('IMG-31_klg_competitor_map.png', 'https://www.google.com/maps/search/AZKO/@-6.2850,106.6550,13z',
  'Peta Google Maps hasil pencarian "AZKO" di sekitar BSD. Tunggu titik-titik merah muncul, lalu screenshot **seluruh peta** (boleh termasuk daftar di kiri). Ulangi juga dengan mengetik "Informa" atau "Mitra10" di kotak pencarian kalau mau (beri nama IMG-31b, IMG-31c). Peta KLG & kompetitor versi rapi sudah saya buat otomatis (Gambar M2).',
  'Section 8 – BU opportunity (cadangan)', 'Opsional'),
]

AUTO_FILLED = {
 'IMG-01_bsdplaza_streetview_front.png': 'bp', 'IMG-03_bsdplaza_interior_atrium.png': 'bp_millenia', 'IMG-04_bsdplaza_superindo.png': 'bp_superindo',
 'IMG-08_bsdplaza_bezafoodcourt.png': 'bp_beza', 'IMG-09_bsdplaza_xxi.png': 'bp_xxi', 'IMG-10_bsdplaza_mrdiy.png': 'bp_mrdiy',
 'IMG-14_ararasa_signage_entrance.png': 'ar', 'IMG-16_ararasa_burgerking.png': 'ar_bk', 'IMG-18_ararasa_L2_edutainment.png': 'ar_ampm',
 'IMG-19_ararasa_vacant_units.png': 'ar_hemat', 'IMG-22_peer_aeon.png': 'peer_aeon', 'IMG-23_peer_breeze.png': 'peer_breeze',
 'IMG-24_peer_qbig.png': 'peer_qbig', 'IMG-25_peer_sms.png': 'peer_sms', 'IMG-26_peer_itcbsd.png': 'peer_itcbsd',
 'IMG-27_peer_teraskota.png': 'peer_teraskota', 'IMG-28_peer_bsdjunction.png': 'peer_bsdjunction', 'IMG-29_peer_lwalamsutera.png': 'peer_lw',
 'IMG-30_klg_azko_qbig.png': 'klg_azko_qbig',
}
AUTO = [
 ('AUTO-01_bsdplaza_map.jpg', 'Peta Google Maps BSD Plaza (zoom 17)', 'Section 4 – Profile'),
 ('AUTO-02_bsdplaza_satellite.jpg', 'Satelit BSD Plaza', 'Section 4 – Profile'),
 ('AUTO-03_ararasa_map.jpg', 'Peta Google Maps Ararasa', 'Section 5 – Profile'),
 ('AUTO-04_ararasa_satellite.jpg', 'Satelit Ararasa', 'Section 5 – Profile'),
 ('AUTO-05_bsd_overview_map.jpg', 'Peta overview BSD City', 'Section 3'),
 ('AUTO-06..13_peer_*_satellite.jpg', 'Satelit 8 mall pembanding', 'Section 7'),
 ('photos/*.jpg (19 foto)', 'Foto utama kontributor Google Maps (hero photo) per tempat: lihat kolom ✅ di tabel atas', 'Section 4, 5, 7'),
 ('charts/M1, M2, M3, Z1, Z2, C1–C4', 'Peta skematis (OSM) & grafik', 'Section 2–8'),
]

def main(mode):
    os.makedirs('data', exist_ok=True)
    if mode == 'links':
        seen = {}
        for i, r in enumerate(ROWS, 1):
            seen.setdefault(r[1], i)
        json.dump([{'id': i, 'url': u} for u, i in seen.items()], open('data/shot_links.json', 'w'), indent=1)
        print(len(seen), 'unique links'); return
    chk = {c['url']: c for c in json.load(open('data/shot_links_checked.json'))} if os.path.exists('data/shot_links_checked.json') else {}
    L = ['# Daftar link gambar (shot list): BSD Plaza & Ararasa BSD', '',
         'Upload semua screenshot ke folder **`assets/manual/`** dengan **nama file persis** seperti kolom 2 (huruf kecil/besar dan `.png` harus sama).', '',
         '**Cara umum (Google Maps di laptop):** klik link → tunggu panel kiri muncul → klik **foto besar paling atas** atau tab **Foto / Photos** → di bagian atas ada filter (mis. *Semua, Terbaru, Di dalam, Suasana, Menu*) → klik foto yang diminta sampai tampil besar → screenshot (Windows: `Win + Shift + S`; Mac: `Cmd + Shift + 4`). Tidak perlu crop rapi, saya yang crop. Kalau foto yang diminta tidak ada, lewati saja dan beri tahu saya.', '',
         '| No | Nama file (wajib persis) | Link | Apa yang harus di-screenshot | Dipakai di halaman/section | Prioritas (Wajib/Opsional) |',
         '|---|---|---|---|---|---|']
    for i, (f, u, what, used, pr) in enumerate(ROWS, 1):
        if f in AUTO_FILLED:
            what = f'✅ **Sudah terisi otomatis** (foto kontributor Google Maps, `assets/auto/photos/{AUTO_FILLED[f]}.jpg`). Upload hanya kalau Anda punya foto yang lebih bagus/terbaru. Yang dicari: ' + what
            pr = 'Opsional (sudah ada)'
        L.append(f'| {i} | `{f}` | [buka link]({u}) | {what} | {used} | {pr} |')
    w = sum(1 for r in ROWS if r[4] == 'Wajib' and r[0] not in AUTO_FILLED)
    todo = [r[0] for r in ROWS if r[0] not in AUTO_FILLED]
    L += ['', f'Total: **{len(ROWS)} item**: {len(AUTO_FILLED)} sudah terisi otomatis, **{w} Wajib** masih perlu screenshot manual, {len(todo)-w} Opsional. Nomor halaman mengacu ke `output/DRAFT_BSD_Plaza_Ararasa.pdf`.', '',
          '## Sudah diambil otomatis (tidak perlu screenshot)', '',
          '| File | Isi | Dipakai di |', '|---|---|---|']
    for f, d, s in AUTO:
        L.append(f'| `assets/auto/{f}` | {d} | {s} |' if not f.startswith('charts') else f'| `assets/{f}` | {d} | {s} |')
    L += ['', '## Hasil pengecekan link (otomatis, Chromium headless, ' + 'tanggal ' + '15 Des 2026' + ')', '',
          '| No | Hasil | Halaman yang terbuka |', '|---|---|---|']
    for i, (f, u, *_ ) in enumerate(ROWS, 1):
        c = chk.get(u)
        if not c: L.append(f'| {i} | – | (sama dengan link sebelumnya / belum dicek) |'); continue
        L.append(f'| {i} | {c.get("verdict","?")} | {c.get("note","")} |')
    L += ['', 'Catatan: Street View tidak bisa diambil otomatis (layar hitam di browser server), jadi No. 1 & 13 perlu manual. Instagram resmi kedua mall tidak ditemukan; X/Twitter dan Wikipedia dipakai sebagai pengganti.']
    open('assets/shot_list.md', 'w').write('\n'.join(L) + '\n'); print('written', len(ROWS))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'md')
