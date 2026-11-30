#!/usr/bin/env node
'use strict';
// Collects demo URLs for the top themes of each Zhaket category.
// Polite: one request at a time, a pause between pages, only paths robots.txt allows.
// Usage: node research/collect_zhaket.js [perCategory=2] > research/zhaket/targets.json
let lib;
for (const p of ['../scripts/lib/browser.js', '../ui-ux-design-engine/scripts/lib/browser.js']) { try { lib = require(p); break; } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; } }
if (!lib) { console.error('cannot find the skill\'s scripts/lib/browser.js'); process.exit(3); }
const { launch } = lib;

const CATEGORIES = [
  ['ecommerce', 'https://www.zhaket.com/web/category/ecommerce-woocommerce'],
  ['corporate', 'https://www.zhaket.com/web/category/corporate'],
  ['education', 'https://www.zhaket.com/web/category/education'],
  ['blog-magazine', 'https://www.zhaket.com/web/category/blog-magazine'],
  ['multipurpose', 'https://www.zhaket.com/web/category/multipurpose'],
  ['personal', 'https://www.zhaket.com/web/category/personal'],
];
const PAUSE = 1500;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const per = Number(process.argv[2] || 2);
  const browser = await launch();
  const ctx = await browser.newContext({ locale: 'fa-IR' });
  const page = await ctx.newPage();
  const out = [];
  const lists = [];
  for (const [category, url] of CATEGORIES) {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 30000 });
    await sleep(PAUSE);
    const items = await page.evaluate(() => {
      const seen = new Set();
      const res = [];
      for (const a of document.querySelectorAll('a[href]')) {
        const m = /^https:\/\/www\.zhaket\.com\/web\/([a-z0-9-]+)$/.exec(a.href);
        if (!m || seen.has(m[1]) || /^category$/.test(m[1])) continue;
        const t = a.textContent.replace(/\s+/g, ' ').trim();
        if (/افزونه|plugin/i.test(t) || /plugin|elementor-pro|yoast|rank-math|wordfence|signup/.test(m[1])) continue;
        seen.add(m[1]);
        res.push({ slug: m[1], title: t.slice(0, 80) });
      }
      return res;
    });
    lists.push([category, items]);
  }
  // Links present on most category pages are site-wide (header/footer "top themes"), not this category's own.
  const freq = {};
  for (const [, items] of lists) for (const it of items) freq[it.slug] = (freq[it.slug] || 0) + 1;
  const used = new Set();
  for (const [category, all] of lists) {
    const items = all.filter((it) => freq[it.slug] <= 2);
    let got = 0;
    for (const it of items) {
      if (got >= per) break;
      if (used.has(it.slug)) continue;
      used.add(it.slug);
      await sleep(PAUSE);
      try {
        await page.goto(`https://www.zhaket.com/web/${it.slug}/demo`, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await sleep(PAUSE);
        const demo = await page.evaluate(() => {
          const f = [...document.querySelectorAll('iframe')].map((i) => i.src)
            .filter((s) => s && !/google\.com|recaptcha|zhaket\.com/.test(s));
          return f[0] || null;
        });
        if (demo) { out.push({ category, slug: it.slug, title: it.title, demo }); got++; }
      } catch (e) { /* skip theme */ }
    }
  }
  await browser.close();
  process.stdout.write(JSON.stringify(out, null, 2) + '\n');
})();
