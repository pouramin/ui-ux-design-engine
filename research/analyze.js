#!/usr/bin/env node
'use strict';
// Aggregates results.json files into patterns. Usage: node research/analyze.js label=path/to/results.json ...
const fs = require('fs');

function hexToHsl(hex) {
  const r = parseInt(hex.slice(1, 3), 16) / 255, g = parseInt(hex.slice(3, 5), 16) / 255, b = parseInt(hex.slice(5, 7), 16) / 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d) { h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; if (h < 0) h += 360; }
  const l = (mx + mn) / 2, s = d ? d / (1 - Math.abs(2 * l - 1)) : 0;
  return { h, s, l };
}
const hueName = (h) => (h < 15 || h >= 345 ? 'red' : h < 40 ? 'orange' : h < 65 ? 'yellow' : h < 160 ? 'green' : h < 195 ? 'teal' : h < 250 ? 'blue' : h < 290 ? 'violet' : 'pink');
const med = (a) => { const s = a.filter((x) => x != null && !Number.isNaN(x)).sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : null; };
const pct = (n, d) => (d ? Math.round((100 * n) / d) + '%' : '-');
const count = (arr) => { const m = {}; arr.forEach((x) => { m[x] = (m[x] || 0) + 1; }); return Object.entries(m).sort((a, b) => b[1] - a[1]); };
const fmt = (c, n = 8) => c.slice(0, n).map(([k, v]) => `${k} ${v}`).join(', ');
const norm = (f) => f.toLowerCase().replace(/\(.*?\)|\s*fanum|\s*web|num/gi, '').replace(/[^a-z]/g, '');

const sets = process.argv.slice(2).map((a) => { const [label, p] = a.split('='); return { label, rows: JSON.parse(fs.readFileSync(p, 'utf8')) }; });
let all = [];
for (const s of sets) all = all.concat(s.rows.map((r) => ({ ...r, src: s.label })));
// drop failed captures (error pages and near-empty documents are under ~1800 px tall)
const ok = all.filter((r) => r.facts && r.facts.viewport.docHeight >= 1800);
const demos = ok.filter((r) => (r.facts.pageKind || 'demo') === 'demo');
console.log(`records ${all.length}, measured ${ok.length}, real demos ${demos.length}, vendor landing ${ok.length - demos.length}`);

function report(title, rows) {
  const f = rows.map((r) => r.facts);
  console.log(`\n=== ${title} (n=${rows.length}) ===`);
  console.log('fonts:', fmt(count(f.map((x) => (x.type.families[0] ? x.type.families[0].family : '?')).map(norm).filter(Boolean)), 10));
  console.log('body px median', med(f.map((x) => x.type.bodyPx)), '| dist', fmt(count(f.map((x) => x.type.bodyPx)), 7));
  console.log('body line-height median', med(f.map((x) => x.type.bodyLineHeight)));
  console.log('h1 px median', med(f.map((x) => x.type.h1 && x.type.h1.px)), '| h1 weight', fmt(count(f.map((x) => x.type.h1 && x.type.h1.weight).filter(Boolean)), 4));
  console.log('text under 12px present', pct(f.filter((x) => x.type.under12 > 5).length, f.length));
  console.log('radius (most common)', fmt(count(f.map((x) => x.shape.radius[0] && x.shape.radius[0].r).filter(Boolean)), 8));
  console.log('section padding-top median', med(f.map((x) => x.layout.sectionPaddingTopMedian)), '| container', fmt(count(f.map((x) => x.layout.containerWidths[0] && x.layout.containerWidths[0].w).filter(Boolean)), 6));
  console.log('uses gradients', pct(f.filter((x) => x.layout.gradients > 3).length, f.length), '| header height median', med(f.map((x) => x.layout.header)));
  const dark = f.filter((x) => { const bg = x.colours.backgrounds[0]; return bg && bg.l < 0.25; });
  console.log('dark dominant background', pct(dark.length, f.length), '| white/near-white body', pct(f.filter((x) => hexToHsl(x.bodyBg).l > 0.9).length, f.length));
  const ctaHue = []; const accHue = [];
  for (const r of f) {
    for (const c of r.colours.cta.slice(0, 1)) { const h = hexToHsl(c.hex); if (h.s > 0.3 && h.l > 0.15 && h.l < 0.85) ctaHue.push(hueName(h.h)); }
    const sat = r.colours.backgrounds.filter((c) => c.s > 0.35 && c.l > 0.15 && c.l < 0.85);
    if (sat[0]) accHue.push(hueName(sat[0].h));
  }
  console.log('primary CTA hue (saturated only)', fmt(count(ctaHue), 8), '| n', ctaHue.length);
  console.log('main accent bg hue', fmt(count(accHue), 8), '| n', accHue.length);
  console.log('saturated fills per page: median', med(f.map((x) => x.colours.saturatedBgCount)), '| two or more distinct hues', pct(f.filter((x) => new Set(x.colours.accentHues.map((h) => hueName(h))).size >= 2).length, f.length));
  console.log('phone overflow', pct(rows.filter((r) => r.mobile && r.mobile.overflowX).length, rows.length), '| text contrast below AA median (rough)', med(f.map((x) => x.contrast.share)));
}
report('all real demos', demos);
for (const s of sets) { const rows = demos.filter((r) => r.src === s.label); if (rows.length) report(s.label + ' demos', rows); }
const byCat = {};
for (const r of demos) (byCat[r.category] = byCat[r.category] || []).push(r);
console.log('\n=== per category (real demos) ===');
for (const [cat, rows] of Object.entries(byCat)) {
  if (rows.length < 2) continue;
  const f = rows.map((r) => r.facts);
  console.log(`${cat.padEnd(24)} n=${rows.length} body ${med(f.map((x) => x.type.bodyPx))}px  lh ${med(f.map((x) => x.type.bodyLineHeight))}  radius ${fmt(count(f.map((x) => x.shape.radius[0] && x.shape.radius[0].r).filter(Boolean)), 2)}  dark ${pct(f.filter((x) => x.colours.backgrounds[0] && x.colours.backgrounds[0].l < 0.25).length, f.length)}`);
}
