// Usage: node og_meta.js URL [URL...]  -> og:image, article:published_time, first captions per page
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36' });
  for (const u of process.argv.slice(2)) {
    try { await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 40000 }); await p.waitForTimeout(2000);
      const r = await p.evaluate(() => ({ og: (document.querySelector('meta[property="og:image"]')||{}).content, d: (document.querySelector('meta[property="article:published_time"]')||{}).content, cap: [...document.querySelectorAll('figcaption, .caption, .detail__media-caption')].map(e=>e.innerText.trim()).slice(0,2) }));
      console.log(u, '\n   OG', r.og, '\n   DATE', r.d, '\n   CAP', JSON.stringify(r.cap));
    } catch (e) { console.log(u, 'ERR', e.message.slice(0,80)); }
  }
  await b.close();
})();
