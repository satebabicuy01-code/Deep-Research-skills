# Skill laporan BOD (Bahasa Indonesia)

## competitor-store-report

Membuat laporan PDF untuk BOD (A4 landscape, ±13 halaman) tentang satu brand ritel pesaing. Isinya:
- evolusi konsep toko per generasi;
- foto eksterior dan interior asli;
- analisis **maksud** di balik perubahan desain;
- format toko, merchandise, capex, persaingan & SWOT, rekomendasi.

Hasilnya PDF ditambah markdown teks lengkap. Contoh hasil: `reports/mitra10/` (brand lama, 4 generasi konsep), `reports/ace-hardware-map/` (brand yang baru masuk ulang), `reports/dekoruma/` (pemain online yang membangun toko offline), `reports/ikea/` (19 halaman, ±75 foto, ditambah pelajaran dari konsep toko di luar negeri), `reports/atria/` (16 halaman, ±75 foto dari 15 toko, brand shop-in-shop yang pindah ke mal), `reports/nitori/` (18 halaman, 84 foto dari 19 toko di 6 negara, ditambah tren Jepang yang berpeluang diadaptasi ke Indonesia), dan `reports/china-brands/` (laporan multi-brand: 9 brand furnitur China, satu halaman per brand plus rangkuman posisi sebagai brand China), dan `reports/local-brands/` (17 halaman: dua brand lokal, PIRA dan KJ Perabot, masing-masing dua halaman, ditambah lima pesaing lokal).

Pasang di Claude Code:

```bash
cp -r skills/bod-report-id/competitor-store-report ~/.claude/skills/
pip install requests beautifulsoup4 Pillow   # Playwright + Chromium juga dibutuhkan untuk render PDF & screenshot
```

Contoh pemakaian: "buatkan laporan seperti Mitra10 untuk brand AZKO", atau "riset konsep toko Informa untuk BOD".
