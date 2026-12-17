# Kerangka laporan & metode analisis

Isi file ini:
1. Kerangka 13 halaman
2. Cara membaca maksud desain
3. Checklist riset & sumber
4. Checklist foto
5. Aturan menulis

---

## 1. Kerangka 13 halaman

Setiap halaman isi punya tiga bagian:
- **kicker**: nomor dan nama bagian.
- **judul**: berupa *kesimpulan*, bukan topik.
- **lead**: 1–2 kalimat.

Contoh judul yang baik: "Fasad berubah dari blok warna, ke dinding merek, lalu ke kotak gelap yang minimal". Judul seperti "Galeri eksterior" terlalu umum.

| # | Halaman | Isi wajib | Komponen report_kit |
|---|---|---|---|
| 1 | Sampul | Halaman putih berisi logo, judul, 1–2 kalimat subjudul, strip 4 foto fasad lintas generasi, dan meta (tanggal data, penyusun, klasifikasi, sumber foto) | `R.cover` |
| 2 | Ringkasan eksekutif | 4 KPI, lalu 6 blok: generasi konsep, pergantian terbaru, maksud desain, strategi investasi, target market, implikasi. Tutup dengan legenda badge | `kpis`, `blocks`, `badge_legend` |
| 3 | Profil & pertumbuhan | Grafik jumlah toko per tahun (aktual + target), struktur kepemilikan, fakta kunci | `vbar_chart`, `stack_bar`, `kv_table`, `bullets` |
| 4 | Timeline konsep | ±11 tonggak, lalu 3–5 kartu generasi berisi lokasi/ukuran, fasad, interior, dan "mengapa" | `timeline`, `gen_cards` |
| 5 | Galeri eksterior | 12 foto urut tahun. Keterangan: tahun · generasi · toko, ciri fasad, sumber | `gallery` |
| 6 | Galeri interior | 12 foto urut tahun, dengan keterangan serupa | `gallery` |
| 7 | **Maksud perubahan desain** | Tabel 6–8 baris (perubahan → bukti → maksud) dengan 3 foto pembanding dan logo di sisi kanan. Halaman ini paling penting | `intent_table`, `photo` |
| 8 | Format & tiering | Grafik rentang area jual per format, sebaran toko per wilayah, tabel contoh toko (lahan, area jual, gudang, SKU) | `range_chart`, `hbar_chart`, `table(cls="compact")` |
| 9 | Barang & marketing | Merchandise mix, proposisi nilai, taktik promosi + omnichannel, strip 4 foto merchandising | `card`, `table`, `gallery(h=118)` |
| 10 | Capex & unit economics | Capex per tahun, tabel sensitivitas payback (ESTIMASI), 4 KPI, kartu "mengapa model aset ini" | `hbar_chart`, `table`, `kpis`, `.mini` |
| 11 | Persaingan & SWOT | Jumlah toko pesaing, tabel perbandingan 3 kolom, SWOT | `hbar_chart`, `table`, `swot` |
| 12 | Rekomendasi BOD | 6 keputusan, tabel indikator pantauan, keterbatasan data | `recs`, `table`, `card(soft=True)` |
| 13 | Sumber | Dua kolom: penerbit, judul (tanggal), dan URL singkat. URL lengkap ditaruh di markdown | `sources` |

Penyesuaian kerangka:
- Kerangka ini boleh disesuaikan dengan brand. Jika user minta fokus lain (mis. hanya interior, atau hanya format kecil), tambah atau buang halaman, lalu sebutkan perubahannya saat menjelaskan rencana.
- Untuk brand privat tanpa laporan keuangan, halaman 10 diganti estimasi kualitatif atau dihapus.
- Untuk brand dengan sedikit toko atau sejarah pendek, galeri boleh 8 foto (2 baris), tetapi jangan kurang dari 4 foto per generasi yang dibahas.

**Varian: brand baru masuk atau baru masuk ulang** (mis. Ace Hardware di bawah MAP, 2026). Belum ada generasi konsep, jadi:
- Hal. 3 berisi kronologi peluncuran (grafik gerai per bulan + tabel gerai: buka, lokasi) dan kotak konteks sejarah merek sebelumnya.
- Hal. 4 menjadi **anatomi konsep**: 8 `anat_card` dalam `grid("1fr 1fr 1fr 1fr", ..., gap=10)` (fasad, identitas/logo, ambang masuk, plafon & lampu, fixture, signage zona, brand bay, konter layanan), lalu tabel compact "perbedaan antar gerai".
- Galeri diurutkan per gerai, bukan per tahun. Satu foto boleh tangkapan layar toko online.
- Hal. 8 menjadi **perbandingan langsung** 3 kolom (brand ini vs pesaing utama vs versi lama merek), masing-masing 2 foto `h=112`, lalu tabel elemen (warna, fasad, janji merek, fixture, ekosistem, skala).
- Hal. 10 hampir seluruhnya ESTIMASI (ilustrasi omzet dan payback) karena data per merek jarang diungkap.

Batas muat per halaman (A4 landscape, Inter):
- Tabel maksud desain: maksimal 8 baris.
- Galeri: 12 foto dengan h=128.
- Timeline: maksimal ±11 titik.
- Tabel compact: maksimal ±10 baris di bawah dua kartu grafik.
- Jika `render_pdf.js` melaporkan `overflowPx > 0`, perbaiki dengan urutan ini: pendekkan judul, kurangi baris, pakai `cls="compact"`, perkecil tinggi foto.

---

## 2. Cara membaca maksud desain

User adalah divisi desain. Bagi mereka, setiap keputusan desain punya maksud, jadi laporan harus menjawab **mengapa** kompetitor mengubah sesuatu, bukan hanya **apa** yang berubah.

### Elemen yang diamati per generasi

| Kelompok | Yang dicatat |
|---|---|
| Tapak & massa | Lokasi (koridor kota / arteri / mal / ruko), luas lahan, jumlah lantai, parkir, akses truk |
| Fasad | Warna dominan, material (panel, bata, kayu, kaca), ukuran dan posisi logo, panel merek pemasok, kanopi, pencahayaan malam |
| Identitas | Logo dan perubahannya, slogan, tipografi papan |
| Pintu masuk | Lebar, kanopi, area transisi, apa yang pertama terlihat |
| Tata letak | Sirkulasi (grid / racetrack / zona), mezanin, eskalator, lebar lorong |
| Fixture & display | Tinggi rak (gudang vs mata), gondola, display miring / panel, vignette atau ruang contoh |
| Cahaya & lantai | Lampu TL rata vs aksen, plafon ekspos, warna lantai |
| Signage | Papan kategori, zona bernama, wayfinding |
| Layanan | Kasir, pick-up online, konter layanan, ruang tunggu, instalasi, area konsultasi |
| Shop-in-shop & format | Anchor lain di dalam toko, format kecil, toko vertikal, anchor mal |

### Dari perubahan ke maksud

Untuk setiap perubahan, isi tiga kolom tabel di halaman 7:
1. **Perubahan desain**: apa yang berubah, dari apa ke apa.
2. **Bukti**: toko dan tahun. Harus ada foto, atau rilis yang menyebutnya.
3. **Maksud yang kami baca**: masalah bisnis yang dijawab. Hubungkan ke salah satu atau beberapa pendorong berikut:
   - **Target pelanggan bergeser**, mis. dari tukang ke pemilik rumah, atau dari kelas menengah ke menengah-atas.
   - **Nilai transaksi**: menjual "tampilan jadi" dan bundel, bukan barang satuan.
   - **Visibilitas & akses**: mobil di arteri, atau pejalan kaki di mal.
   - **Biaya & ketersediaan lahan**: format kecil, vertikal, sewa vs beli.
   - **Pendapatan non-ritel**: fasad sebagai media iklan pemasok, sewa tenant.
   - **Omnichannel**: titik ambil pesanan dan konter layanan.
   - **Respons pesaing**: siapa yang memicu, dan kapan.
   - **Efisiensi operasional**: stok di lantai jual, gudang, jumlah staf.

Bedakan jelas pernyataan manajemen (kutip, beri nama dan tanggal) dari inferensi tim. Tandai inferensi dengan badge ANALISIS dan kata "kemungkinan" bila buktinya tidak langsung.

Tutup dengan **pola besar** dalam satu kalimat. Contoh: "fasad makin tenang, interior makin seperti ruang contoh, format makin beragam: dari menjual barang ke menjual hasil renovasi".

### Menentukan generasi

Generasi ditentukan dari perubahan yang terlihat di foto dan rilis, bukan dari klaim pemasaran.

Tanda awal generasi baru:
- Rilis menyebut "konsep baru", "wajah baru", "remodel", atau "relaunching".
- Fasad atau warna berubah pada toko-toko baru di tahun yang sama.
- Muncul format baru.

Tulis di catatan bahwa batas generasi adalah klasifikasi tim, dan bahwa toko lama tidak selalu direnovasi sehingga beberapa generasi hidup bersamaan.

---

## 3. Checklist riset & sumber

Simpan setiap fakta di **buku fakta**, satu baris per fakta, berisi: fakta, angka, tanggal, URL, dan label DATA/ESTIMASI/ANALISIS. Semua halaman laporan dan markdown diambil dari buku ini.

| Kebutuhan | Sumber yang dicoba (urut) |
|---|---|
| Sejarah, tahun berdiri, toko pertama | Situs perusahaan (About), prospektus/laporan tahunan, arsip berita lama, `web.archive.org` untuk situs versi lama |
| Pembukaan toko per tahun + nomor urut toko | Rilis/blog perusahaan (sering ada foto resmi), berita daerah per pembukaan, akun media sosial resmi |
| Jumlah toko sekarang & sebaran wilayah | Halaman store locator (hitung sendiri), laporan keuangan terbaru |
| Konsep baru / remodel | Berita "konsep baru", "wajah baru", "grand relaunching"; situs arsitektur (Archify, ArchDaily) bila ada biro desain |
| Ukuran toko, SKU, luas lahan, gudang | Rilis pembukaan per toko |
| Keuangan, capex, target | Laporan keuangan & paparan publik (bila Tbk), Kontan, Bisnis, CNBC Indonesia, IDX Channel |
| Pemegang saham | Laporan tahunan, berita akuisisi |
| Pesaing | Rilis dan laporan keuangan pesaing, berita jumlah gerai terbaru |
| Merchandise & promosi | Situs/aplikasi brand, katalog promo, media sosial |

Catatan teknis:
- Halaman berita yang teksnya dirender JavaScript akan kosong di `fetch_article.py`. Pakai `page_text.js` untuk halaman seperti itu.
- Jika API atau situs menolak (rate limit, 403, 502), lewati dan cari sumber lain. Jangan berhenti di satu sumber.
- Tanggal data di sampul adalah tanggal fakta terbaru, dan setiap angka menyebut periodenya (mis. "per Sep-2026").

---

## 4. Checklist foto

Target minimal:
- 12 eksterior dan 12 interior lintas generasi, ditambah 4 foto merchandising dan logo (lama dan baru bila berubah).
- Setidaknya 2 eksterior dan 2 interior untuk tiap generasi.

Urutan cara mendapatkan foto:
1. **Unduh langsung.** Jalankan `grab_images.py` dengan daftar `tag|url` (og:image + gambar artikel ≥400×250). Pakai tag yang menyebut tahun dan toko, mis. `e2019_solo` atau `i2022_cibubur`.
2. **Bila gagal** (hotlink diblokir, galeri JS, lazy-load), ambil screenshot: `screenshot.js URL out.png` (daftar gambar besar), lalu `--img N` atau `--sel "css"`, lalu potong dengan `prep_photo.py --crop`.
3. **Poster resmi atau feed media sosial**: screenshot, lalu crop bagian fasad. Beri tahu user bila hasilnya beresolusi rendah.
4. **Google Maps (foto pengunjung)** untuk toko yang masih beroperasi: `gmaps_photos.js` lalu `grab_images.py` dengan `_list.txt` (resolusi 1600×1200). Sering lebih lengkap daripada media, terutama untuk toko baru. Cek `_panel.png`: kueri yang terlalu umum bisa membuka mal-nya, bukan tokonya.
5. **Sumber lain** bila tetap tidak ada: Street View (screenshot), video YouTube grand opening (screenshot frame), arsip `web.archive.org`.
- Foto media tanpa keterangan lokasi yang jelas (mis. fasad yang tidak cocok dengan foto gerai mana pun) jangan dipakai sebagai bukti desain gerai tertentu.

Lalu pilih dan siapkan foto:
- **Kurasi**: buat lembar kontak dengan `contact_sheet.py`, lalu lihat gambarnya. Buang foto yang tidak relevan, seperti gambar iklan, thumbnail artikel lain, atau foto orang tanpa toko.
- **Finalisasi**: `prep_photo.py` (maksimal 1400 px), simpan di `final/img/` dengan nama `e<tahun>_<toko>.jpg` atau `i<tahun>_<toko>.jpg`.
- **Kredit**: setiap foto diberi keterangan sumber (penerbit + tanggal). Foto dipakai untuk analisis internal.

---

## 5. Aturan menulis

Bahasa:
- Bahasa Indonesia baku tetapi ringkas.
- Angka memakai format Indonesia: 1.234 dan 5,7%.
- Mata uang ditulis Rp5,7 T, Rp110 M (miliar), Rp324 miliar.

Badge, bukan stabilo:
- DATA = angka dari perusahaan/media.
- ESTIMASI = hitungan kami; sertakan rumusnya di keterangan.
- ANALISIS = tafsiran desain.
- Penekanan cukup dengan **tebal** atau warna navy. Jangan pakai stabilo kuning atau blok latar berwarna untuk menyorot teks.

Isi dan sudut pandang:
- Setiap estimasi menyebut asumsinya. Tabel payback ditandai "hanya sensitivitas, bukan angka aktual".
- Rekomendasi ditulis sebagai *keputusan* untuk BOD perusahaan kita, dari sudut pandang pesaing. Masing-masing berisi tindakan, bukti dari laporan, dan angka atau jendela waktu.
- Sebutkan keterbatasan data secara jujur: belum ada store visit, angka per toko adalah estimasi, foto beresolusi rendah, nomor toko bisa meleset.
