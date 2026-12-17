"""Template laporan BOD 13 halaman. Salin ke folder kerja brand (mis. work/scripts/build.py), lalu ganti
setiap teks [ISI ...] dan nama file foto dengan hasil riset. Struktur halaman mengikuti
references/report_outline.md. Hapus/ubah halaman jika brand memang tidak punya datanya
(mis. brand privat tanpa laporan keuangan -> halaman capex jadi estimasi kualitatif).

Jalankan:  python3 build.py <folder_kerja>
           -> <folder_kerja>/final/report.html (foto dibaca dari <folder_kerja>/final/img/)
Render:    node <skill>/scripts/render_pdf.js <folder_kerja>/final/report.html <folder_kerja>/final/<Brand>-BOD-Report.pdf <folder_kerja>/shots/p
"""
import os, sys
SKILL = os.environ.get("REPORT_SKILL_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
from report_kit import *  # noqa

WORK = sys.argv[1] if len(sys.argv) > 1 else "."
BRAND = "[ISI Brand]"
R = Report(brand=BRAND, footer=f"{BRAND} · Laporan BOD · Divisi Desain", img_dir="img")

# ---------- 1. SAMPUL (putih, tanpa blok warna) ----------
R.cover(
    kicker="LAPORAN UNTUK BOARD OF DIRECTORS · COMPETITOR INTELLIGENCE · DIVISI DESAIN",
    logo="logo.jpg",
    title=f"{BRAND}: Evolusi Konsep Toko,<br/>Maksud Desain &amp; Strategi Ekspansi",
    subtitle="[ISI 1–2 kalimat: dari apa menjadi apa, berapa kali berganti wajah, dalam berapa tahun, posisi terakhir (jumlah toko, wilayah, bulan-tahun)]",
    strip=[("ext_gen1.jpg", "[thn]", "Generasi 1 · [label]"),
           ("ext_gen2.jpg", "[thn]", "Generasi 2 · [label]"),
           ("ext_gen3.jpg", "[thn]", "Generasi 3 · [label]"),
           ("ext_gen4.jpg", "[thn]", "Generasi 4 · [label]", "center 20%")],
    meta=[("Tanggal data", "[tgl bln thn]"), ("Disusun oleh", "Divisi Desain · Business Analysis"),
          ("Klasifikasi", "Internal · Rahasia"), ("Foto", "[sumber utama foto] (lihat keterangan)")])

# ---------- 2. RINGKASAN EKSEKUTIF ----------
R.page("01 · RINGKASAN EKSEKUTIF", "[ISI kesimpulan utama dalam satu kalimat]",
       "[ISI: pola besar perubahan desain mengikuti perubahan model bisnis]",
       kpis([("[62]", "Jumlah toko per [bln-thn]", "[+x toko baru tahun ini]"),
             ("[Rp x T]", "Penjualan [periode]", "[pertumbuhan, SSSG]"),
             ("[x m²]", "Ukuran toko baru", "[SKU, kategori]"),
             ("[x]", "Target toko [tahun]", "[laju yang dibutuhkan vs aktual]")])
       + grid("1fr 1fr",
              blocks(["<b>Generasi konsep.</b> [ISI]", "<b>Pergantian terbaru.</b> [ISI]",
                      f"<b>Maksud desain (analisis kami).</b> [ISI] "]),
              blocks([f"<b>Strategi investasi.</b> [ISI] {badge('EST')}", "<b>Target market.</b> [ISI]",
                      "<b>Implikasi.</b> [ISI]"]), gap=22)
       + badge_legend())

# ---------- 3. PROFIL & PERTUMBUHAN ----------
growth = [("[thn]", 10, "a"), ("[thn]", 20, "a"), ("[thn]", 40, "a"), ("[thn]", 60, "a"), ("[target]", 100, "t")]
R.page("02 · PROFIL &amp; TRAJEKTORI PERTUMBUHAN", "[ISI: kapan pertumbuhan dipercepat dan mengapa]", "[ISI]",
       grid("6fr 4fr",
            card("Jumlah toko (akhir periode)", legend([(BLUE, "Aktual"), (LBLUE, "Target manajemen")])
                 + vbar_chart(growth, w=600, h=290) + note("Sumber: [ISI]. Catatan cara menghitung: [ISI].")),
            card("Struktur kepemilikan", stack_bar([(69, GREY, "[pemilik A] ±69%"), (31, ORANGE, "[pemilik B] 31%")])
                 + kv_table([("[entitas]", "[peran]"), ("[entitas]", "[peran]")]), soft=True)
            + card("Fakta kunci", bullets(["[tahun]: [fakta]", "[tahun]: [fakta]"]), soft=True, style="margin-top:12px")))

# ---------- 4. TIMELINE & GENERASI KONSEP ----------
R.page("03 · TIMELINE EVOLUSI KONSEP TOKO", "[ISI: berapa generasi, kapan dimulai]",
       "[ISI: dua titik pergantian paling tajam]",
       timeline([("[thn]", "[tonggak]")] * 9)
       + gen_cards([("GEN 1 · [thn–thn]", "[nama konsep]", ["[lokasi/ukuran]", "[fasad]", "[interior]"], "[mengapa]"),
                    ("GEN 2 · [thn–thn]", "[nama konsep]", ["[lokasi/ukuran]", "[fasad]", "[interior]"], "[mengapa]"),
                    ("GEN 3 · [thn–thn]", "[nama konsep]", ["[lokasi/ukuran]", "[fasad]", "[interior]"], "[mengapa]"),
                    ("GEN 4 · [thn–thn]", "[nama konsep]", ["[lokasi/ukuran]", "[fasad]", "[interior]"], "[mengapa]")])
       + note("Pembagian generasi adalah klasifikasi tim kami berdasarkan foto dan rilis resmi; peralihan berlangsung bertahap."))

# ---------- 5. GALERI EKSTERIOR (12 foto, urut tahun) ----------
R.page("04 · GALERI EKSTERIOR", "[ISI: fasad berubah dari ... ke ... lalu ke ...]", "[ISI]",
       gallery([("ext_gen1.jpg", "[thn] · Gen 1 · [toko]", "[ciri fasad]", "[sumber, tgl]")] * 12))

# ---------- 6. GALERI INTERIOR (12 foto, urut tahun) ----------
R.page("05 · GALERI INTERIOR", "[ISI: interior bergeser dari ... ke ...]", "[ISI]",
       gallery([("int_gen1.jpg", "[thn] · [toko]", "[ciri interior]", "[sumber]")] * 12))

# ---------- 7. MAKSUD PERUBAHAN DESAIN (inti laporan) ----------
R.page("06 · MEMBACA MAKSUD PERUBAHAN DESAIN", "Setiap perubahan desain menjawab satu masalah bisnis",
       "[ISI: pola besar — fasad, interior, format]",
       grid("76fr 24fr",
            intent_table([("[perubahan]", "[toko/tahun]", "[masalah bisnis yang dijawab]")] * 8)
            + note("Kolom \"maksud\" adalah interpretasi tim desain. Pernyataan resmi manajemen: \"[kutipan]\" ([nama], [bln-thn])."),
            '<div class="side-ph">' + photo("ext_gen1.jpg", "[thn]", "[makna visual]", h=92)
            + photo("ext_gen2.jpg", "[thn]", "[makna visual]", h=92) + photo("ext_gen4.jpg", "[thn]", "[makna visual]", h=92)
            + photo("logo.jpg", "Logo", "[catatan logo]", h=60, cls="contain") + "</div>"))

# ---------- 8. FORMAT & TIERING ----------
R.page("07 · FORMAT &amp; TIERING TOKO", "[ISI: dari x format menjadi y]", "[ISI]",
       grid("6fr 4fr",
            card("Area jual per format (m²)", range_chart([("[format]", 1000, 2500, GREY, "±1.000–2.500"),
                                                           ("[format]", 3000, 3800, BLUE, "3.000–3.800")])
                 + note(f"[cara menghitung] {badge('EST')}")),
            card("Sebaran toko per wilayah", hbar_chart([("[wilayah]", 24, BLUE, True), ("[wilayah]", 8, GREY, False)],
                                                        w=360, xmax=24, rowh=24, labw=100) + note("[sumber]")))
       + '<div style="margin-top:10px">' + table(["Toko", "Tahun", "Lahan m²", "Area jual m²", "SKU"],
                                                 [("<b>[toko]</b>", "[thn]", "[x]", "[x]", "[x]")] * 6, cls="compact", right=(2, 3, 4)) + "</div>")

# ---------- 9. BARANG & MARKETING ----------
R.page("08 · BARANG JUALAN &amp; STRATEGI MARKETING", "[ISI]", "[ISI]",
       grid("1fr 1fr 1fr",
            card("Merchandise mix", table(["Kategori", "Catatan"], [("<b>[kategori #1]</b>", "<b>[porsi]</b>"), ("[kategori]", "[catatan]")],
                                         cls="sm", hl_rows=(0,))),
            card("Proposisi nilai", kv_table([("Slogan", "[ISI]"), ("Layanan", "[ISI]"), ("Pembiayaan", "[ISI]")])),
            card("Taktik promosi", bullets(["[ISI]", "[ISI]"])), gap=14)
       + '<h3 style="margin:14px 0 8px">Merchandising di toko</h3>'
       + gallery([("int_gen1.jpg", "[kategori]", "[cara display] · [toko thn]", "[sumber]")] * 4, h=118))

# ---------- 10. CAPEX & UNIT ECONOMICS ----------
R.page("09 · CAPEX &amp; UNIT ECONOMICS", "[ISI: model aset dan konsekuensinya]", "[ISI]",
       grid("55fr 45fr",
            card("Anggaran capex per tahun (Rp miliar)", hbar_chart([("[thn]", 250, GREY, False), ("[thn]", 580, BLUE, False)],
                                                                   w=470, xmax=600, labw=60, valfmt="Rp{} M") + note("[sumber]")),
            card(f"Ilustrasi payback per toko {badge('EST')}",
                 table(["Margin EBITDA toko", "EBITDA/tahun", "Payback (thn)"], [("6%", "[x]", "[x]"), ("8%", "[x]", "[x]")],
                       cls="sm", right=(1, 2)) + note("Asumsi: [ISI]. Hanya sensitivitas, bukan angka aktual.")))
       + '<div style="margin-top:12px">' + kpis([("[x]", "[metrik]", f"{badge('EST')} [cara hitung]")] * 4) + "</div>"
       + card(f"Mengapa [brand] memilih model ini? {badge('AN')}",
              grid("1fr 1fr 1fr", *[f'<div class="mini"><b>[alasan].</b> [ISI]</div>'] * 3, gap=20), soft=True))

# ---------- 11. PERSAINGAN & SWOT ----------
R.page("10 · LANSKAP PERSAINGAN &amp; SWOT", "[ISI: siapa unggul di mana]", "[ISI]",
       grid("1fr 1fr",
            card("Jumlah toko pesaing ([thn])", hbar_chart([("[pesaing]", 282, GREY, False), (BRAND, 62, BLUE, True),
                                                            ("[pesaing]", "5–7 rencana", GREY, False)], w=480, xmax=282, rowh=27, labw=135))
            + '<div style="margin-top:10px">' + table(["", BRAND, "[pesaing]"], [("Fokus", "[ISI]", "[ISI]"), ("Format", "[ISI]", "[ISI]")], cls="sm") + "</div>",
            swot(["[S]"], ["[W]"], ["[O]"], ["[T]"])))

# ---------- 12. REKOMENDASI ----------
R.page("11 · IMPLIKASI &amp; REKOMENDASI UNTUK BOD", "[ISI: berapa] keputusan yang perlu dipertimbangkan", "[ISI]",
       recs([("[keputusan]", "[alasan + bukti + angka]")] * 6)
       + '<h3 style="margin:16px 0 6px">Indikator pantauan yang disarankan</h3>'
       + table(["Indikator", "Posisi terakhir", "Sumber", "Frekuensi"], [("<b>[indikator]</b>", "[x]", "[sumber]", "[Bulanan]")] * 4, cls="compact")
       + card("Keterbatasan data", bullets(["[apa yang tidak diungkapkan]", "[klasifikasi generasi = milik tim]",
                                            "[store visit belum/sudah]"]), soft=True, style="margin-top:12px"))

# ---------- 13. SUMBER ----------
R.page("LAMPIRAN · SUMBER", "Daftar sumber", "",
       sources([("[penerbit, judul (tgl)]", "[domain/path singkat]")] * 6, [("[penerbit, judul (tgl)]", "[domain/path singkat]")] * 6)
       + note("Foto digunakan untuk analisis internal dengan mencantumkan sumber pada setiap gambar. Laporan teks lengkap: [nama file markdown]"))

R.write(os.path.join(WORK, "final", "report.html"))
