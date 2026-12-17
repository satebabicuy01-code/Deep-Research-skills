"""For each 'tag|url' line in a file: fetch page, collect og:image + large article images, download.
Usage: python3 -I grab_images.py list.txt outdir
list.txt berisi baris "tag|url" (tag = nama pendek, mis. e2019_solo). Maks 8 gambar >=400x250 per halaman.
Writes outdir/manifest.tsv: file \t tag \t page_url \t img_url \t alt
"""
import sys, os, re, requests, hashlib, io
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from PIL import Image

lst, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
SKIP = re.compile(r"(logo|icon|avatar|penulis|/ads/|thumb|banner|sprite|emoji|gravatar|100x100|65x65|placeholder|default-)", re.I)
man = open(os.path.join(out, "manifest.tsv"), "a", encoding="utf-8")
for line in open(lst):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    tag, url = line.split("|", 1)
    try:
        r = requests.get(url, headers=H, timeout=30)
    except Exception as e:
        print("ERR page", tag, e); continue
    if r.headers.get("content-type", "").startswith("image/"):
        # URL gambar langsung (mis. daftar dari gmaps_photos.js): simpan apa adanya dengan nama = tag.
        try:
            im = Image.open(io.BytesIO(r.content)); im.load()
        except Exception as e:
            print("ERR img", tag, e); continue
        fn = f"{tag}.jpg"
        im.convert("RGB").save(os.path.join(out, fn), quality=90)
        man.write(f"{fn}\t{tag}\t{url}\t{url}\t{im.size}\n"); man.flush()
        print(tag, "->", fn, im.size); continue
    s = BeautifulSoup(r.text, "html.parser")
    cands = []
    for m in s.find_all("meta", attrs={"property": "og:image"}):
        cands.append((m.get("content"), "og"))
    art = s.find("article") or s.find(class_=re.compile("(detail|content|entry|article|post)", re.I)) or s
    for im in art.find_all("img"):
        src = im.get("data-src") or im.get("data-lazy-src") or im.get("src") or ""
        if src and not src.startswith("data:"):
            cands.append((src, (im.get("alt") or "")[:100]))
    seen = set(); n = 0
    for src, alt in cands:
        if not src: continue
        src = urljoin(url, src)
        if src in seen or SKIP.search(src): continue
        seen.add(src)
        try:
            ir = requests.get(src, headers={**H, "Referer": url}, timeout=30)
            im = Image.open(io.BytesIO(ir.content)); im.load()
        except Exception as e:
            continue
        if im.width < 400 or im.height < 250:
            continue
        n += 1
        fn = f"{tag}_{n:02d}.jpg"
        im.convert("RGB").save(os.path.join(out, fn), quality=90)
        man.write(f"{fn}\t{tag}\t{url}\t{src}\t{alt}\n"); man.flush()
        if n >= 8: break
    print(tag, "->", n, "images")
