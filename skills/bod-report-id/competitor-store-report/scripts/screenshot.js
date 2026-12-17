// Ambil foto dengan screenshot bila gambar tidak bisa diunduh (hotlink diblokir, lazy-load, galeri JS,
// poster di media sosial, Google Maps/Street View, frame video).
//
// Usage: node screenshot.js URL out.png [opsi]
//   --img N         screenshot gambar besar ke-N di halaman (0 = pertama). Tanpa opsi apa pun, skrip
//                   mendaftar gambar besar (>=300px) beserta nomornya, lalu memotret viewport.
//   --sel "css"     screenshot elemen pertama yang cocok (mis. "figure", ".gallery img")
//   --full          seluruh halaman (bukan hanya viewport 1440x1000)
//   --wait ms       tunggu sebelum memotret (default 4000)
//   --scroll px     gulir dulu ke posisi ini
// Bila --sel/--img tidak ketemu, otomatis jatuh ke screenshot viewport. Lanjutkan dengan prep_photo.py --crop.
// Cantumkan halaman sumbernya di keterangan foto.
const { chromium } = require('playwright');
(async () => {
  const args = process.argv.slice(2);
  const [url, out] = args;
  const opt = (k) => { const i = args.indexOf(k); return i > -1 ? args[i + 1] : undefined; };
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 2,
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36' });
  try { await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 }); } catch (e) { console.log('GOTO ERR', e.message); }
  if (opt('--scroll')) await p.evaluate(y => window.scrollTo(0, y), Number(opt('--scroll')));
  // picu lazy-load: gulir pelan ke bawah lalu kembali
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 800) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 150)); } window.scrollTo(0, 0); });
  await p.waitForTimeout(Number(opt('--wait') || 4000));
  for (const t of ['Accept', 'Accept all', 'Terima', 'Setuju', 'OK', 'Tutup', 'Close']) {
    const btn = p.getByRole('button', { name: t, exact: true });
    if (await btn.count().catch(() => 0)) await btn.first().click({ timeout: 1500 }).catch(() => {});
  }
  const imgs = await p.evaluate(() => [...document.querySelectorAll('img')].map((im, i) => ({ i, w: im.naturalWidth, h: im.naturalHeight, s: (im.currentSrc || im.src).slice(0, 110), a: (im.alt || '').slice(0, 50) })).filter(x => x.w >= 300 && x.h >= 200));
  let done = false;
  try {
    if (opt('--img') !== undefined) {
      const it = imgs[Number(opt('--img'))];
      if (it) { const el = p.locator('img').nth(it.i); await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(1200); await el.screenshot({ path: out, timeout: 15000 }); done = true; }
      else console.log('WARN: --img', opt('--img'), 'tidak ada; hanya', imgs.length, 'gambar besar');
    } else if (opt('--sel')) {
      const el = p.locator(opt('--sel')).first();
      if (await el.count()) { await el.scrollIntoViewIfNeeded(); await p.waitForTimeout(1200); await el.screenshot({ path: out, timeout: 15000 }); done = true; }
      else console.log('WARN: selector tidak ditemukan:', opt('--sel'));
    }
  } catch (e) { console.log('WARN: gagal memotret elemen:', e.message.split('\n')[0]); }
  if (!done) await p.screenshot({ path: out, fullPage: args.includes('--full') });
  console.log('GAMBAR BESAR DI HALAMAN (pakai --img N):');
  imgs.forEach((x, n) => console.log(`  [${n}] ${x.w}x${x.h} ${x.s} | ${x.a}`));
  console.log('wrote', out, done ? '(elemen)' : '(viewport/halaman)');
  await b.close();
})();
