// node gmaps_photos.js "nama toko + mal + kota" outprefix
// Membuka Google Maps, klik hasil pertama, buka galeri foto, scroll, lalu menulis:
//   <outprefix>_panel.png  (panel tempat: CEK bahwa ini toko yang benar, bukan mal-nya)
//   <outprefix>_photos.png (galeri)
//   <outprefix>_urls.txt   (URL googleusercontent mentah)
//   <outprefix>_list.txt   (tag|url resolusi 1600x1200, siap untuk grab_images.py)
// Jika panel menunjukkan mal/tempat lain, ulangi dengan kueri lebih spesifik (tambah kecamatan/kota).
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [q, pre] = process.argv.slice(2);
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 1000 }, locale: 'en-US', userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36' });
  const p = await ctx.newPage();
  await p.goto('https://www.google.com/maps/search/' + encodeURIComponent(q), { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(()=>{});
  await p.waitForTimeout(7000);
  // if results list, click first
  const first = p.locator('a.hfpxzc').first();
  if (await first.count()) { await first.click().catch(()=>{}); await p.waitForTimeout(6000); }
  await p.screenshot({ path: pre + '_panel.png' });
  const urls = new Set();
  const grab = async () => (await p.evaluate(() => [...document.querySelectorAll('img, [style*="googleusercontent"]')].map(e => e.src || (e.style.backgroundImage||'').replace(/^url\(["']?|["']?\)$/g,'')).filter(s => s && s.includes('googleusercontent') && !s.includes('/a/') ))).forEach(u => urls.add(u));
  await grab();
  // open photos
  const photoBtn = p.locator('button[aria-label^="Photo of"], button[jsaction*="heroHeaderImage"]').first();
  if (await photoBtn.count()) { await photoBtn.click().catch(()=>{}); await p.waitForTimeout(6000); await grab();
    for (let i = 0; i < 6; i++) { await p.mouse.wheel(0, 1500); await p.waitForTimeout(1500); await grab(); }
    await p.screenshot({ path: pre + '_photos.png' }); }
  fs.writeFileSync(pre + '_urls.txt', [...urls].join('\n'));
  const tag = require('path').basename(pre);
  const big = [...new Set([...urls].map(u => u.split('=')[0]))].map((u, i) => `${tag}_${String(i + 1).padStart(2, '0')}|${u}=w1600-h1200-k-no`);
  fs.writeFileSync(pre + '_list.txt', big.join('\n') + '\n');
  console.log('urls', urls.size, 'title', await p.title());
  await b.close();
})();
