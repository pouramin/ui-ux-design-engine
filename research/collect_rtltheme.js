#!/usr/bin/env node
'use strict';
// Collects vendor demo URLs for the top themes of each rtl-theme.com category.
// Uses plain HTTP (no browser): category pages and theme pages are not disallowed by robots.txt
// (query-string URLs and /go.php are, and are never requested). Preview wrappers live on rtlr.ir
// (robots: allow all); each wraps the vendor's own demo in an iframe.
// Usage: node research/collect_rtltheme.js [themesPerCategory=3] [demosPerTheme=2] > research/rtltheme/targets.json
const UA = 'Mozilla/5.0 (design-research; polite, one request at a time)';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PAUSE = 1200;

const CATEGORIES = [
  'woocommerce-shop', 'multipurpose-wordpress', 'magazine-wordpress', 'business-wordpress', 'personal-wordpress',
  'portfolio-wordpress', 'blog-wordpress', 'medical-wordpress', 'elearning', 'restaurant-wordpress',
  'real-estate', 'travel-tour', 'architecture', 'advocacy-wordpress', 'creative-wordpress', 'single-page-wordpress',
];

async function get(url) {
  await sleep(PAUSE);
  const res = await fetch(url, { headers: { 'user-agent': UA, 'accept-language': 'fa,en;q=0.8' }, signal: AbortSignal.timeout(20000) });
  if (!res.ok) throw new Error(`${res.status} ${url}`);
  return res.text();
}

(async () => {
  const per = Number(process.argv[2] || 3);
  const demosPer = Number(process.argv[3] || 2);
  const lists = [];
  for (const cat of CATEGORIES) {
    try {
      const html = await get(`https://www.rtl-theme.com/category/wp-themes/${cat}/`);
      const slugs = [];
      for (const m of html.matchAll(/href="https:\/\/www\.rtl-theme\.com\/([a-z0-9-]+)\/"/g)) {
        if (!slugs.includes(m[1])) slugs.push(m[1]);
      }
      lists.push([cat, slugs]);
    } catch (e) { process.stderr.write(`skip category ${cat}: ${e.message}\n`); }
  }
  // site-wide links (header, footer, banners) appear on most category pages
  const freq = {};
  for (const [, s] of lists) for (const x of s) freq[x] = (freq[x] || 0) + 1;
  const NOT_THEME = /^(pro|become-vendor|checkout|authenticate|website-templates|vip-service|free-wordpress-tutorial|about|contact|blog|cart|dashboard|faq|rules|terms|privacy)/;
  const out = [];
  const used = new Set();
  for (const [category, slugs] of lists) {
    const own = slugs.filter((x) => freq[x] <= 2 && !NOT_THEME.test(x) && !used.has(x));
    let themes = 0;
    for (const slug of own) {
      if (themes >= per) break;
      try {
        const html = await get(`https://www.rtl-theme.com/${slug}/`);
        const ids = [...new Set([...html.matchAll(/rtlr\.ir\/(\d+)/g)].map((m) => m[1]))];
        if (!ids.length) continue; // plugin or item with no preview
        const title = (/<title>([^<]*)<\/title>/.exec(html) || [, slug])[1].replace(/\s+/g, ' ').slice(0, 90);
        used.add(slug);
        let demos = 0;
        for (const id of ids) {
          if (demos >= demosPer) break;
          try {
            const w = await get(`https://rtlr.ir/${id}`);
            const src = (/<iframe[^>]*\ssrc="(https?:\/\/[^"]+)"/.exec(w) || [])[1];
            if (src && !/rtl-theme\.com|rtlr\.ir/.test(src)) { out.push({ category, slug, title, demo: src, previewId: id, n: demos + 1 }); demos++; }
          } catch (e) { /* next */ }
        }
        if (demos) themes++;
      } catch (e) { process.stderr.write(`skip theme ${slug}: ${e.message}\n`); }
    }
  }
  process.stdout.write(JSON.stringify(out, null, 2) + '\n');
})();
