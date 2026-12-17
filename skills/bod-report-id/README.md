# Skill laporan BOD (Bahasa Indonesia)

## competitor-store-report

Membuat laporan PDF untuk BOD (A4 landscape, ±13 halaman) tentang satu brand ritel pesaing. Isinya:
- evolusi konsep toko per generasi;
- foto eksterior dan interior asli;
- analisis **maksud** di balik perubahan desain;
- format toko, merchandise, capex, persaingan & SWOT, rekomendasi.

Hasilnya PDF ditambah markdown teks lengkap. Contoh hasil: `reports/mitra10/` (brand lama, 4 generasi konsep) `reports/ace-hardware-map/` (brand yang baru masuk ulang), dan `reports/dekoruma/` (pemain online yang membangun toko offline).

Pasang di Claude Code:

```bash
cp -r skills/bod-report-id/competitor-store-report ~/.claude/skills/
pip install requests beautifulsoup4 Pillow   # Playwright + Chromium juga dibutuhkan untuk render PDF & screenshot
```

Contoh pemakaian: "buatkan laporan seperti Mitra10 untuk brand AZKO", atau "riset konsep toko Informa untuk BOD".
