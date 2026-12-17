// Usage: node page_text.js URL [screenshot.png]   (untuk halaman yang teksnya dirender JavaScript, mis. Kontan)
// Prints visible article text (paragraphs) and image URLs; optional full-page screenshot.
const { chromium } = require('playwright');
(async () => {
  const [url, shot] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36' });
  try { await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }); } catch (e) { console.log('GOTO ERR', e.message); }
  await p.waitForTimeout(4000);
  const out = await p.evaluate(() => {
    const ps = [...document.querySelectorAll('p, h1, h2, li')].map(e => e.innerText.trim()).filter(t => t.length > 40);
    const imgs = [...document.querySelectorAll('img')].map(i => ({ s: i.currentSrc || i.src, w: i.naturalWidth, a: (i.alt || '').slice(0, 80) })).filter(i => i.w >= 300);
    return { t: document.title, ps, imgs };
  });
  console.log('TITLE', out.t);
  console.log(out.ps.join('\n').slice(0, 6000));
  console.log('IMAGES');
  out.imgs.forEach(i => console.log(' ', i.s, i.w, '|', i.a));
  if (shot) await p.screenshot({ path: shot, fullPage: false });
  await b.close();
})();
