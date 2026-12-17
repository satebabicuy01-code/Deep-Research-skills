"""Fetch an article: print title, date-ish meta, main text, and image URLs.
Usage: python3 -I fetch_article.py URL [maxchars] [rawdir]
Saves raw html to <rawdir>/<md5>.html (default ./web) so it can be re-parsed without refetching.
For JS-rendered pages (empty TEXT), use page_text.js instead.
"""
import sys, re, hashlib, os, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

url = sys.argv[1]
maxc = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
r = requests.get(url, headers=H, timeout=30)
base = sys.argv[3] if len(sys.argv) > 3 else "web"
os.makedirs(base, exist_ok=True)
slug = hashlib.md5(url.encode()).hexdigest()[:10]
open(os.path.join(base, slug + ".html"), "w", encoding="utf-8").write(r.text)
s = BeautifulSoup(r.text, "html.parser")
print("STATUS", r.status_code, "SLUG", slug)
print("TITLE", (s.title.string if s.title else "").strip() if s.title and s.title.string else "")
for m in s.find_all("meta"):
    p = (m.get("property") or m.get("name") or "").lower()
    if p in ("og:image", "article:published_time", "og:title", "datepublished", "pubdate", "date"):
        print("META", p, m.get("content"))
for t in s(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
    t.decompose()
art = s.find("article") or s.find(class_=re.compile("(detail|content|entry|article|post)[-_]?(body|content|text)?", re.I)) or s.body
txt = "\n".join(p.get_text(" ", strip=True) for p in art.find_all(["p", "h1", "h2", "h3", "li"]) if len(p.get_text(strip=True)) > 30)
print("TEXT\n" + txt[:maxc])
print("IMAGES")
seen = set()
for im in (art or s).find_all("img"):
    src = im.get("data-src") or im.get("data-lazy-src") or im.get("src") or ""
    if not src or src.startswith("data:"):
        continue
    src = urljoin(url, src)
    if src in seen:
        continue
    seen.add(src)
    print(" ", src, "| alt:", (im.get("alt") or "")[:80])
