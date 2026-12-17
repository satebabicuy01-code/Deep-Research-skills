// Usage: node render_pdf.js in.html out.pdf [pngprefix]
// Writes the PDF; with pngprefix also prints per-page overflow JSON (overflowPx > 0 = content runs into the footer)
// and saves one PNG per page (pngprefix01.png ...) for visual checking.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [inp, out, pre] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1123, height: 794 } });
  await p.goto('file://' + path.resolve(inp), { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
  if (pre) {
    const n = await p.evaluate(() => document.querySelectorAll('.page').length);
    // overflow check
    const of = await p.evaluate(() => [...document.querySelectorAll('.page')].map((pg, i) => {
      const body = pg.querySelector('.body') || pg; const foot = pg.querySelector('footer');
      const lim = foot ? foot.getBoundingClientRect().top : pg.getBoundingClientRect().bottom;
      let max = 0; pg.querySelectorAll('*').forEach(e => { if (e.tagName !== 'FOOTER' && !e.closest('footer') && !e.closest('.cover-meta')) { const r = e.getBoundingClientRect(); if (r.height > 0) max = Math.max(max, r.bottom); } });
      return { page: i + 1, overflowPx: Math.round(max - lim) };
    }));
    console.log(JSON.stringify(of));
    const els = await p.$$('.page');
    for (let i = 0; i < els.length; i++) await els[i].screenshot({ path: `${pre}${String(i + 1).padStart(2, '0')}.png` });
  }
  await b.close();
})();
