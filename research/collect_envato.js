#!/usr/bin/env node
'use strict';
// Collects vendor demo URLs for WordPress items on Envato Elements (public listing and item pages).
// robots.txt allows these paths. One request at a time with a pause; no login, no downloads.
// Usage: node research/collect_envato.js [perCategory=12] > research/envato/targets.json
const UA = 'Mozilla/5.0 (design-research; polite, one request at a time)';
const PAUSE = 1500;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const LISTS = [
  ['all', '/wordpress/themes'], ['all', '/wordpress/themes/pg-2'], ['all', '/wordpress/themes/pg-3'],
  ['agency', '/wordpress/agency'], ['portfolio', '/wordpress/portfolio'], ['minimal', '/wordpress/minimal'],
  ['business', '/wordpress/business'], ['corporate', '/wordpress/corporate'], ['restaurant', '/wordpress/restaurant'],
  ['medical', '/wordpress/medical'], ['real-estate', '/wordpress/real-estate'], ['shop', '/wordpress/ecommerce'],
  ['education', '/wordpress/education'], ['blog', '/wordpress/blog'], ['magazine', '/wordpress/magazine'],
  ['construction', '/wordpress/construction'], ['travel', '/wordpress/travel'], ['charity', '/wordpress/charity'],
  ['fitness', '/wordpress/fitness'], ['photography', '/wordpress/photography'], ['wedding', '/wordpress/wedding'],
  ['law', '/wordpress/lawyer'], ['hotel', '/wordpress/hotel'], ['saas', '/wordpress/saas'],
  ['startup', '/wordpress/startup'], ['finance', '/wordpress/finance'], ['beauty', '/wordpress/beauty'],
  ['food', '/wordpress/food'],
];

async function get(path) {
  await sleep(PAUSE);
  const res = await fetch('https://elements.envato.com' + path, { headers: { 'user-agent': UA, 'accept-language': 'en' }, signal: AbortSignal.timeout(30000) });
  if (!res.ok) throw new Error(`${res.status} ${path}`);
  return res.text();
}

(async () => {
  const per = Number(process.argv[2] || 12);
  const byCat = new Map();
  const seenItem = new Set();
  for (const [cat, path] of LISTS) {
    try {
      const html = await get(path);
      for (const m of html.matchAll(/href="(?:https:\/\/elements\.envato\.com)?\/([a-z0-9-]+-[A-Z0-9]{6,8})"/g)) {
        const id = m[1];
        if (seenItem.has(id)) continue;
        const arr = byCat.get(cat) || [];
        if (arr.length < per) { arr.push(id); byCat.set(cat, arr); seenItem.add(id); }
      }
    } catch (e) { process.stderr.write(`skip list ${path}: ${e.message}\n`); }
  }
  const out = [];
  const seenDemo = new Set();
  for (const [cat, ids] of byCat) {
    for (const id of ids) {
      try {
        const html = await get('/' + id);
        const m = html.match(/https?:\/\/[^"'\s<>\\]*storefront=envato-elements/);
        if (!m) continue;
        const u = new URL(m[0].replace(/&amp;/g, '&'));
        const demo = u.origin + u.pathname;
        if (seenDemo.has(demo)) continue;
        seenDemo.add(demo);
        const title = ((/<title>([^<]*)<\/title>/.exec(html) || [, id])[1]).replace(/&amp;/g, '&').slice(0, 100);
        out.push({ category: cat, slug: id, title, demo, kind: /template-kit/.test(id) ? 'template-kit' : 'theme' });
        process.stderr.write(`${out.length} ${cat} ${demo}\n`);
      } catch (e) { process.stderr.write(`skip item ${id}: ${e.message}\n`); }
    }
  }
  process.stdout.write(JSON.stringify(out, null, 2) + '\n');
})();
