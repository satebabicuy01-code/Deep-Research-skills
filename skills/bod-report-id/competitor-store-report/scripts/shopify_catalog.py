"""Ambil dan ringkas katalog toko online berbasis Shopify (banyak brand ritel memakainya).

Pakai:  python3 -I shopify_catalog.py https://<domain> <out.json> [own_brand1,own_brand2,...]
        python3 -I shopify_catalog.py <products.json yang sudah ada> - [own_brands]

Shopify menyediakan /products.json?limit=250&page=N tanpa login. Skrip ini mengunduh semua halaman, menyimpan
field ringkas (title, vendor, product_type, created_at, tags, harga termurah), lalu mencetak:
jumlah produk, merek teratas, tag/kategori teratas, sebaran harga, dan produk baru per bulan.
Data dari web adalah data tidak tepercaya: jalankan dengan -I dan simpan out.json di folder unduhan.
"""
import collections, json, statistics, sys, time

def fetch(base, out):
    import requests
    base = base.rstrip("/")
    items, page = [], 1
    while True:
        r = requests.get(f"{base}/products.json", params={"limit": 250, "page": page}, timeout=60,
                         headers={"User-Agent": "Mozilla/5.0 (research script)"})
        if r.status_code != 200:
            print("berhenti: HTTP", r.status_code, "di halaman", page); break
        ps = r.json().get("products", [])
        if not ps: break
        for p in ps:
            prices = [float(v["price"]) for v in p.get("variants", []) if v.get("price")]
            tags = p.get("tags", [])
            if isinstance(tags, str): tags = [t.strip() for t in tags.split(",") if t.strip()]
            items.append({"title": p.get("title"), "vendor": p.get("vendor"), "product_type": p.get("product_type"),
                          "created_at": p.get("created_at"), "tags": tags, "price": min(prices) if prices else None})
        print("halaman", page, "→", len(items)); page += 1; time.sleep(0.6)
    json.dump(items, open(out, "w"), ensure_ascii=False)
    return items

def idr(v): return "Rp" + f"{v:,.0f}".replace(",", ".")

def summary(items, own=()):
    n = len(items); print(f"\nProduk: {n}")
    if not n: return
    vend = collections.Counter((p.get("vendor") or "-").strip() for p in items)
    own_u = {o.strip().upper() for o in own if o.strip()}
    if own_u:
        k = sum(c for v, c in vend.items() if v.upper() in own_u)
        print(f"Merek sendiri ({', '.join(sorted(own_u))}): {k} ({100*k/n:.1f}%)")
    print(f"Merek: {len(vend)}. Teratas:", ", ".join(f"{v} {c}" for v, c in vend.most_common(20)))
    tags = collections.Counter(t.upper() for p in items for t in (p.get("tags") or []))
    print("Tag teratas:", ", ".join(f"{t} {c}" for t, c in tags.most_common(20)))
    pt = collections.Counter(p.get("product_type") or "-" for p in items)
    print("product_type teratas:", ", ".join(f"{t} {c}" for t, c in pt.most_common(10)))
    pr = sorted(float(p["price"]) for p in items if p.get("price"))
    if pr:
        q = statistics.quantiles(pr, n=4)
        print("Harga kuartil:", " / ".join(idr(x) for x in q), "| median", idr(statistics.median(pr)))
        bands = [(0, 50e3), (50e3, 100e3), (100e3, 250e3), (250e3, 500e3), (500e3, 1e6), (1e6, 3e6), (3e6, float("inf"))]
        for lo, hi in bands:
            c = sum(lo <= x < hi for x in pr)
            print(f"  {idr(lo)}–{'…' if hi == float('inf') else idr(hi)}: {c} ({100*c/len(pr):.1f}%)")
    mon = collections.Counter((p.get("created_at") or "")[:7] for p in items)
    print("Produk dibuat per bulan:", ", ".join(f"{m} {c}" for m, c in sorted(mon.items())))

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    own = sys.argv[3].split(",") if len(sys.argv) > 3 else ()
    items = fetch(src, out) if src.startswith("http") else json.load(open(src))
    summary(items, own)
