"""report_kit: komponen HTML untuk laporan BOD A4 landscape (cetak-ramah, tanpa stabilo).

Pemakaian singkat (lihat templates/build_report.py untuk contoh 13 halaman lengkap):

    import sys; sys.path.insert(0, "<skill>/scripts")
    from report_kit import *
    R = Report(brand="NamaBrand", footer="NamaBrand · Laporan BOD · Divisi Desain", img_dir="img")
    R.cover(kicker=..., logo="logo.jpg", title=..., subtitle=..., strip=[...], meta=[...])
    R.page("01 · RINGKASAN EKSEKUTIF", "Judul berupa kesimpulan", "Lead 1–2 kalimat", body_html)
    R.write("final/report.html")
    # lalu: node render_pdf.js final/report.html final/Report.pdf shots/p

Semua teks yang dimasukkan sebagai HTML mentah (body, lead, sel tabel) TIDAK di-escape,
supaya <b>, &amp;, badge() dll bisa dipakai. Escape sendiri teks dari sumber luar dengan esc().
"""
import html, os

# ---------- palet (divalidasi dengan dataviz validate_palette.js: light, surface #fff) ----------
BLUE = "#2a6fd0"     # seri utama / brand yang dianalisis
LBLUE = "#9dbdea"    # target / proyeksi
ORANGE = "#e8743b"   # sorotan tunggal (mis. tahun lonjakan) / weaknesses
GREEN = "#1f9e74"    # strengths
GREY = "#a7adb5"     # pesaing / pembanding
NAVY = "#0d3466"     # judul & teks tegas
TXT = "#1d1d1f"; MUTED = "#5b6470"; GRID = "#e7e7e7"; AXIS = "#c2c2c2"


def esc(s):
    """Escape teks untuk HTML/SVG. Entitas yang sudah ditulis (mis. '&amp;') tidak di-escape dua kali,
    jadi label boleh ditulis 'A & B' maupun 'A &amp; B'."""
    return html.escape(html.unescape(str(s)), quote=True)


def num_id(v):
    """1234567 -> '1.234.567' (format angka Indonesia)."""
    return f"{v:,}".replace(",", ".")


# ---------- grafik SVG statis ----------
def vbar_chart(data, w=560, h=300, ymax=100, yticks=(0, 25, 50, 75, 100)):
    """Bar vertikal. data: list (label, nilai, jenis) jenis: 'a' aktual (biru), 't' target, 'e' estimasi (biru muda)."""
    ml, mr, mt, mb = 34, 8, 18, 26
    pw, ph = w - ml - mr, h - mt - mb
    n = len(data); slot = pw / n; bw = min(26, slot * 0.62)
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">']
    for t in yticks:
        y = mt + ph - ph * t / ymax
        s.append(f'<line x1="{ml}" x2="{w-mr}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        s.append(f'<text x="{ml-6}" y="{y+3:.1f}" font-size="9" fill="{MUTED}" text-anchor="end">{num_id(t)}</text>')
    s.append(f'<line x1="{ml}" x2="{w-mr}" y1="{mt+ph}" y2="{mt+ph}" stroke="{AXIS}" stroke-width="1"/>')
    for i, (lab, v, kind) in enumerate(data):
        x = ml + slot * i + (slot - bw) / 2
        bh = ph * v / ymax; y = mt + ph - bh
        col = {"a": BLUE, "t": LBLUE, "e": LBLUE}[kind]
        r = min(4, bh / 2)
        s.append(f'<path d="M{x:.1f},{mt+ph} L{x:.1f},{y+r:.1f} Q{x:.1f},{y:.1f} {x+r:.1f},{y:.1f} L{x+bw-r:.1f},{y:.1f} '
                 f'Q{x+bw:.1f},{y:.1f} {x+bw:.1f},{y+r:.1f} L{x+bw:.1f},{mt+ph} Z" fill="{col}"/>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{y-4:.1f}" font-size="9.5" font-weight="700" fill="{TXT}" text-anchor="middle">{esc(v)}</text>')
        s.append(f'<text x="{x+bw/2:.1f}" y="{mt+ph+14}" font-size="8.6" fill="{MUTED}" text-anchor="middle">{esc(lab)}</text>')
    s.append("</svg>")
    return "".join(s)


def hbar_chart(data, w=520, xmax=100, rowh=30, labw=150, valfmt="{}"):
    """Bar horizontal. data: list (label, nilai, warna, tebal?). Nilai berupa string (mis. '5–7 rencana')
    digambar sebagai bar pendek 8px dengan teksnya, untuk data yang bukan angka pasti."""
    h = len(data) * rowh + 10
    pw = w - labw - 60
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">']
    s.append(f'<line x1="{labw}" x2="{labw}" y1="0" y2="{h-6}" stroke="{AXIS}" stroke-width="1"/>')
    for i, (lab, v, col, bold) in enumerate(data):
        y = 6 + i * rowh; bh = rowh * 0.6
        bw = 8 if isinstance(v, str) else max(3, pw * v / xmax)
        fw = "700" if bold else "400"
        val = v if isinstance(v, str) else valfmt.format(num_id(v) if isinstance(v, int) else v)
        s.append(f'<text x="{labw-8}" y="{y+bh/2+3.5:.1f}" font-size="10.5" font-weight="{fw}" fill="{TXT}" text-anchor="end">{esc(lab)}</text>')
        s.append(f'<rect x="{labw}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{col}"/>')
        s.append(f'<text x="{labw+bw+6:.1f}" y="{y+bh/2+3.5:.1f}" font-size="10.5" font-weight="700" fill="{TXT}">{esc(val)}</text>')
    s.append("</svg>")
    return "".join(s)


def range_chart(data, w=540, xmax=8000, ticks=(0, 2000, 4000, 6000, 8000), labw=170, rowh=34):
    """Rentang (mis. luas area jual per format). data: (label, lo, hi, warna, teks).
    Pilih xmax ± 20% di atas nilai tertinggi supaya label di kanan bar tidak terpotong."""
    h = len(data) * rowh + 28
    pw = w - labw - 20
    sx = lambda v: labw + pw * v / xmax
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="Inter">']
    for t in ticks:
        s.append(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="0" y2="{h-22}" stroke="{GRID}"/>')
        s.append(f'<text x="{sx(t):.1f}" y="{h-8}" font-size="8.8" fill="{MUTED}" text-anchor="middle">{num_id(t)}</text>')
    for i, (lab, lo, hi, col, txt) in enumerate(data):
        y = 6 + i * rowh; bh = 16
        s.append(f'<text x="{labw-8}" y="{y+12}" font-size="10.3" font-weight="600" fill="{TXT}" text-anchor="end">{esc(lab)}</text>')
        s.append(f'<rect x="{sx(lo):.1f}" y="{y}" width="{max(6, sx(hi)-sx(lo)):.1f}" height="{bh}" rx="4" fill="{col}"/>')
        s.append(f'<text x="{sx(hi)+6:.1f}" y="{y+12}" font-size="9.6" font-weight="700" fill="{TXT}">{esc(txt)}</text>')
    s.append("</svg>")
    return "".join(s)


def legend(items):
    """items: list (warna, label) -> legenda kecil di atas grafik."""
    return '<div class="lg">' + "".join(f'<i style="background:{c}"></i>{esc(t)} ' for c, t in items) + "</div>"


# ---------- komponen ----------
def badge(kind):
    """'DATA' angka dari perusahaan/media · 'EST' hitungan analis · 'AN' interpretasi desain tim."""
    return {"DATA": '<span class="b b-data">DATA</span>',
            "EST": '<span class="b b-est">ESTIMASI</span>',
            "AN": '<span class="b b-an">ANALISIS</span>'}[kind]


def badge_legend():
    return (f'<p class="legend">{badge("DATA")} diungkapkan perusahaan/media · {badge("EST")} perhitungan analis · '
            f'{badge("AN")} interpretasi desain oleh tim kami.</p>')


class _Img:
    img_dir = "img"


def photo(src, cap, src_note, h=150, cls="", pos=None):
    """Foto dengan keterangan + sumber. cls='contain' untuk logo; pos='center 20%' untuk object-position."""
    st = f' style="object-position:{pos}"' if pos else ""
    return (f'<figure class="ph {cls}"><div class="imgw" style="height:{h}px"><img src="{_Img.img_dir}/{src}"{st}/></div>'
            f'<figcaption><b>{cap}</b><span class="src">{src_note}</span></figcaption></figure>')


def gallery(items, h=128, cols=4):
    """items: list (file, judul, ciri, sumber). 12 foto = 3 baris x 4 pada satu halaman (h=128)."""
    return (f'<div class="gal" style="grid-template-columns:repeat({cols},1fr)">'
            + "".join(photo(f, c, f"{d} · <i>{s}</i>", h=h) for f, c, d, s in items) + "</div>")


def kpis(items):
    """items: list (nilai, judul, keterangan) — 4 kotak KPI."""
    return '<div class="kpis">' + "".join(
        f'<div class="kpi"><div class="v">{v}</div><div class="k">{k}</div><div class="s">{s}</div></div>' for v, k, s in items) + "</div>"


def blocks(items):
    """items: list HTML paragraf (awali dengan <b>Label.</b>). Garis kiri biru, bukan stabilo."""
    return "".join(f'<div class="blk">{x}</div>' for x in items)


def card(title, inner, soft=False, style=""):
    return f'<div class="card{" soft" if soft else ""}" style="{style}"><h3>{title}</h3>{inner}</div>'


def note(text):
    return f'<p class="note">{text}</p>'


def bullets(items):
    return '<ul class="tight">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def grid(cols, *children, gap=16):
    """cols: '6fr 4fr', '1fr 1fr 1fr', dst. Setiap argumen = satu kolom (dibungkus <div>, jadi
    gabungan string seperti card(...) + table(...) tetap berada di kolom yang sama)."""
    return (f'<div style="display:grid;grid-template-columns:{cols};gap:{gap}px">'
            + "".join(f'<div style="min-width:0">{c}</div>' for c in children) + "</div>")


def table(headers, rows, cls="", right=(), widths=None, hl_rows=()):
    """Tabel. right: indeks kolom rata kanan (angka). hl_rows: indeks baris yang diberi latar biru sangat muda
    (penanda baris kunci — bukan stabilo kuning). cls: 'sm' | 'compact' | 'intent'."""
    th = "".join(f'<th{" class=r" if i in right else ""}{f" style=width:{widths[i]}" if widths and widths[i] else ""}>{h}</th>'
                 for i, h in enumerate(headers)) if headers else ""
    body = "".join(
        f'<tr{" class=hl" if ri in hl_rows else ""}>' + "".join(
            f'<td{" class=r" if i in right else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for ri, r in enumerate(rows))
    return f'<table class="tbl {cls}">' + (f"<thead><tr>{th}</tr></thead>" if th else "") + f"<tbody>{body}</tbody></table>"


def kv_table(rows):
    return '<table class="kv">' + "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in rows) + "</table>"


def stack_bar(parts):
    """Bar komposisi (mis. kepemilikan). parts: list (persen, warna, label)."""
    return '<div class="stack">' + "".join(
        f'<div style="width:{p}%;background:{c}">{t}</div>' for p, c, t in parts) + "</div>"


def timeline(milestones):
    """milestones: list (tahun, teks pendek). Muat ±11 titik dalam satu baris."""
    return '<div class="tl">' + "".join(
        f'<div class="tl-i"><div class="dot"></div><b>{y}</b><span>{t}</span></div>' for y, t in milestones) + "</div>"


def gen_cards(gens):
    """gens: list (label 'GEN 1 · 1997–2008', judul, [poin], 'mengapa' [ANALISIS]). Ideal 3–5 kartu."""
    n = len(gens)
    return (f'<div class="gens" style="grid-template-columns:repeat({n},1fr)">' + "".join(
        f'<div class="gen"><div class="gk">{k}</div><h4>{t}</h4>{bullets(pts)}'
        f'<div class="why">{badge("AN")} {why}</div></div>' for k, t, pts, why in gens) + "</div>")


def anat_card(img, title, text, h=96, pos=None):
    """Kartu anatomi konsep: foto kecil + judul elemen + 1–2 kalimat. Pakai 8 kartu dalam grid("1fr 1fr 1fr 1fr")
    untuk brand baru yang belum punya generasi konsep (fasad, identitas, ambang, plafon, fixture, signage, brand bay, layanan)."""
    return ('<div class="card" style="padding:8px 10px">' + photo(img, title, "", h=h, pos=pos)
            + f'<div class="mini" style="margin-top:4px">{text}</div></div>')


def intent_table(rows):
    """Inti laporan. rows: list (perubahan desain, bukti toko/tahun, maksud yang dibaca)."""
    return table(["Perubahan desain", "Bukti (toko/tahun)", f"Maksud yang kami baca {badge('AN')}"],
                 [(f"<b>{a}</b>", b, c) for a, b, c in rows], cls="intent", widths=["27%", "20%", None])


def swot(s, w, o, t):
    sec = [("s", "Strengths", s), ("w", "Weaknesses", w), ("o", "Opportunities", o), ("t", "Threats", t)]
    return '<div class="swot">' + "".join(f'<div class="sw {k}"><h4>{h}</h4>{bullets(x)}</div>' for k, h, x in sec) + "</div>"


def recs(items):
    """items: list (judul keputusan, penjelasan). 6 rekomendasi = 3 baris x 2."""
    return '<div class="recs">' + "".join(
        f'<div class="rec"><div class="n">{i+1}</div><div><b>{t}</b><p>{d}</p></div></div>' for i, (t, d) in enumerate(items)) + "</div>"


def sources(left, right):
    """left/right: list (judul sumber, url singkat). Daftar lengkap URL ditaruh di markdown."""
    lst = lambda L: "<ul class='src'>" + "".join(f"<li><b>{a}</b> <span>{b}</span></li>" for a, b in L) + "</ul>"
    return f'<div class="two">{lst(left)}{lst(right)}</div>'


# ---------- dokumen ----------
class Report:
    def __init__(self, brand, footer=None, img_dir="img", title=None, lang="id"):
        self.brand = brand
        self.footer = footer or f"{brand} · Laporan BOD · Divisi Desain"
        self.title = title or f"{brand} · Laporan BOD"
        self.lang = lang
        self.pages = []
        _Img.img_dir = img_dir

    def cover(self, kicker, title, subtitle, logo=None, strip=(), meta=()):
        """Sampul PUTIH (hemat tinta): logo + judul + strip 4 foto fasad lintas generasi + baris meta.
        strip: list (file, tahun, keterangan[, object-position]). meta: list (label, nilai)."""
        def fig(s):
            st = ' style="object-position:%s"' % s[3] if len(s) > 3 and s[3] else ""
            return (f'<figure><div class="imgw"><img src="{_Img.img_dir}/{s[0]}"{st}/></div>'
                    f'<figcaption><b>{s[1]}</b> &nbsp;{s[2]}</figcaption></figure>')
        figs = "".join(fig(s) for s in strip)
        cols = "1fr 1.3fr 1fr 2fr" if len(meta) == 4 else f"repeat({max(1, len(meta))},1fr)"
        self.pages.append(f'''
<section class="page cover">
  <div class="kicker">{kicker}</div>
  {f'<img class="cover-logo" src="{_Img.img_dir}/{logo}"/>' if logo else ''}
  <h1 class="cover-title">{title}</h1>
  <p class="cover-sub">{subtitle}</p>
  {f'<div class="cover-strip" style="grid-template-columns:repeat({len(strip)},1fr)">{figs}</div>' if strip else ''}
  <div class="cover-meta" style="grid-template-columns:{cols}">{"".join(f"<div><span>{a}</span><b>{b}</b></div>" for a, b in meta)}</div>
</section>''')

    def page(self, kicker, title, lead, body):
        """Satu halaman isi. Judul = kesimpulan (bukan topik). Nomor halaman otomatis (sampul = 1)."""
        pno = len(self.pages) + 1
        self.pages.append(f'''
<section class="page">
  <div class="kicker">{kicker}</div>
  <h1>{title}</h1>
  {f'<p class="lead">{lead}</p>' if lead else ''}
  <div class="body">{body}</div>
  <footer><span>{self.footer}</span><span>{pno}</span></footer>
</section>''')

    def html(self):
        return (f'<!DOCTYPE html><html lang="{self.lang}"><head><meta charset="utf-8"><title>{esc(self.title)}</title>'
                f'<style>{CSS}</style></head><body>{"".join(self.pages)}</body></html>')

    def write(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        doc = self.html()
        open(path, "w", encoding="utf-8").write(doc)
        print("wrote", path, len(self.pages), "pages")


CSS = f'''
@page {{ size: 297mm 210mm; margin: 0; }}
* {{ box-sizing: border-box; }}
.body svg {{ max-width:100%; height:auto; }}
html, body {{ margin:0; padding:0; background:#fff; }}
body {{ font-family: Inter, 'Helvetica Neue', Arial, sans-serif; color:{TXT}; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.page {{ width:297mm; height:210mm; padding:15mm 16mm 12mm; position:relative; page-break-after:always; overflow:hidden; background:#fff; }}
.kicker {{ font-size:9.5px; font-weight:700; letter-spacing:.14em; color:{BLUE}; text-transform:uppercase; margin-bottom:6px; }}
h1 {{ font-family:'Inter Display',Inter,sans-serif; font-size:27px; line-height:1.15; color:{NAVY}; margin:0 0 6px; font-weight:700; letter-spacing:-.01em; max-width:255mm; }}
.lead {{ font-size:13.2px; line-height:1.45; color:#4a4f57; margin:0 0 14px; max-width:240mm; }}
footer {{ position:absolute; left:16mm; right:16mm; bottom:8mm; border-top:1px solid #e3e5e8; padding-top:6px; display:flex; justify-content:space-between; font-size:9px; color:{MUTED}; }}
h3 {{ font-size:13.5px; margin:0 0 8px; color:{TXT}; }}
h4 {{ font-size:12.5px; margin:2px 0 6px; color:{NAVY}; }}
.card {{ border:1px solid #e1e4e8; border-radius:12px; padding:14px 16px; background:#fff; }}
.card.soft {{ background:#f7f8fa; border-color:#eceef1; }}
.note {{ font-size:9.3px; color:{MUTED}; line-height:1.4; margin:8px 0 0; }}
.legend {{ font-size:9.5px; color:{MUTED}; margin-top:10px; }}
.b {{ display:inline-block; font-size:7.8px; font-weight:700; letter-spacing:.05em; padding:2px 5px; border-radius:4px; vertical-align:1px; }}
.b-data {{ background:#e3edfb; color:#1d4f9c; }} .b-est {{ background:#fde5da; color:#a3401a; }} .b-an {{ background:#e4f2ec; color:#1b6b4c; }}
.kpis {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:14px; }}
.kpi {{ border:1px solid #e1e4e8; border-radius:12px; padding:12px 16px; }}
.kpi .v {{ font-family:'Inter Display',Inter; font-size:25px; font-weight:700; color:{NAVY}; }}
.kpi .k {{ font-size:11px; color:{TXT}; margin-top:2px; }} .kpi .s {{ font-size:9.5px; color:{MUTED}; margin-top:4px; line-height:1.35; }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:22px; }}
.three {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:14px; }}
.blk {{ border-left:3px solid {BLUE}; padding:3px 0 3px 12px; margin-bottom:14px; font-size:12.4px; line-height:1.5; }}
.blk b {{ color:{NAVY}; }}
.lg {{ font-size:9.5px; color:{MUTED}; margin-bottom:4px; }} .lg i {{ display:inline-block; width:9px; height:9px; border-radius:2px; margin:0 4px 0 10px; vertical-align:-1px; }} .lg i:first-child {{ margin-left:0; }}
.stack {{ display:flex; gap:2px; height:26px; margin:4px 0 10px; font-size:9.5px; font-weight:700; color:#fff; }}
.stack div {{ display:flex; align-items:center; padding-left:8px; border-radius:4px; white-space:nowrap; overflow:hidden; }}
table.kv {{ width:100%; border-collapse:collapse; font-size:10.3px; }} table.kv td {{ padding:6px 4px; border-top:1px solid #e3e5e8; vertical-align:top; line-height:1.35; }}
table.kv td:first-child {{ width:38%; }}
ul.tight {{ margin:0; padding-left:15px; font-size:10.8px; line-height:1.45; }} ul.tight li {{ margin-bottom:3px; }}
.tl {{ display:flex; justify-content:space-between; position:relative; margin:4px 0 16px; padding-top:4px; }}
.tl:before {{ content:''; position:absolute; left:0; right:0; top:10px; height:2px; background:#d5dbe3; }}
.tl-i {{ position:relative; flex:1 1 0; padding-right:8px; font-size:9px; line-height:1.3; color:{MUTED}; }}
.tl-i .dot {{ width:12px; height:12px; border-radius:50%; background:{BLUE}; border:2px solid #fff; position:relative; margin-bottom:5px; }}
.tl-i b {{ display:block; font-size:11px; color:{NAVY}; }}
.gens {{ display:grid; gap:12px; }}
.gen {{ border:1px solid #e1e4e8; border-radius:12px; padding:12px 13px; display:flex; flex-direction:column; }}
.gen .gk {{ font-size:9px; font-weight:700; letter-spacing:.1em; color:{BLUE}; }}
.gen ul {{ font-size:11.2px; flex:1; }}
.gen .why {{ font-size:11px; line-height:1.4; margin-top:8px; padding-top:8px; border-top:1px dashed #d5dbe3; }}
.gal {{ display:grid; gap:10px 12px; }}
figure.ph {{ margin:0; }}
.imgw {{ width:100%; overflow:hidden; border-radius:8px; background:#f1f2f4; }}
.imgw img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.contain .imgw {{ background:#fff; border:1px solid #eee; }} .contain .imgw img {{ object-fit:contain; }}
figcaption {{ font-size:9.6px; line-height:1.3; margin-top:4px; color:{TXT}; }}
figcaption b {{ display:block; color:{NAVY}; font-size:10.2px; }}
figcaption .src {{ color:{MUTED}; }}
table.tbl {{ width:100%; border-collapse:collapse; font-size:10.4px; }}
table.tbl th {{ text-align:left; font-size:8.6px; letter-spacing:.07em; text-transform:uppercase; color:{MUTED}; font-weight:700; border-bottom:1.5px solid {TXT}; padding:6px 6px; }}
table.tbl td {{ padding:5px 6px; border-bottom:1px solid #e3e5e8; vertical-align:top; line-height:1.38; }}
table.tbl .r {{ text-align:right; }}
table.tbl.sm td {{ font-size:10.2px; }} table.tbl.compact td {{ padding:3.5px 6px; font-size:10px; }} table.tbl.compact th {{ padding:4px 6px; }}
table.tbl tr.hl td {{ background:#eef4fc; }}
table.intent td {{ font-size:10.4px; padding:6px 7px; }}
.side-ph {{ display:flex; flex-direction:column; gap:8px; }}
.swot {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }}
.sw {{ border-radius:12px; padding:12px 14px; border:1px solid #e1e4e8; }}
.sw h4 {{ color:{TXT}; }}
.sw.s {{ border-top:4px solid {GREEN}; }} .sw.w {{ border-top:4px solid {ORANGE}; }} .sw.o {{ border-top:4px solid {BLUE}; }} .sw.t {{ border-top:4px solid #8a8f98; }}
.mini {{ font-size:10.8px; line-height:1.48; color:#3f444b; }} .mini b {{ color:{NAVY}; }}
.recs {{ display:grid; grid-template-columns:1fr 1fr; gap:12px 26px; }}
.rec {{ display:flex; gap:12px; }}
.rec .n {{ flex:0 0 26px; height:26px; border-radius:50%; background:{BLUE}; color:#fff; font-weight:700; font-size:12px; display:flex; align-items:center; justify-content:center; }}
.rec b {{ font-size:12.5px; color:{TXT}; }} .rec p {{ margin:3px 0 0; font-size:10.8px; line-height:1.45; color:#3f444b; }}
ul.src {{ margin:0; padding-left:14px; font-size:9.8px; line-height:1.4; }} ul.src li {{ margin-bottom:5px; }} ul.src span {{ color:{MUTED}; }}
.cover {{ padding:16mm 18mm; }}
.cover-logo {{ height:54px; margin:14px 0 18px; display:block; }}
.cover-title {{ font-size:38px; line-height:1.12; margin-bottom:10px; }}
.cover-sub {{ font-size:15px; line-height:1.5; color:#4a4f57; max-width:205mm; margin:0 0 18px; }}
.cover-strip {{ display:grid; gap:10px; }}
.cover-strip figure {{ margin:0; }} .cover-strip .imgw {{ height:176px; }} .cover-strip figcaption {{ font-size:10.5px; }} .cover-strip figcaption b {{ display:inline; }}
.cover-meta {{ position:absolute; left:18mm; right:18mm; bottom:12mm; border-top:1px solid #dfe2e6; padding-top:10px; display:grid; gap:14px; }}
.cover-meta span {{ display:block; font-size:9.5px; color:{MUTED}; }} .cover-meta b {{ font-size:11px; }}
'''
