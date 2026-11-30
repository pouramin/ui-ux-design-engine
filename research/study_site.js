#!/usr/bin/env node
'use strict';
// Extracts measurable design facts from public demo pages: colours (area-weighted), fonts, type scale,
// radius, shadows, spacing, layout structure, contrast. Records observations only; copies no content.
// Polite: one page at a time, a pause between sites, skips hosts whose robots.txt disallows everything.
// Usage: node research/study_site.js research/zhaket/targets.json research/zhaket/out
const fs = require('fs');
const path = require('path');
// works from the workspace (scripts/ next to research/) and from the repo (skill folder next to research/)
let lib;
for (const p of ['../scripts/lib/browser.js', '../ui-ux-design-engine/scripts/lib/browser.js']) { try { lib = require(p); break; } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; } }
if (!lib) { console.error('cannot find the skill\'s scripts/lib/browser.js'); process.exit(3); }
const { launch } = lib;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function robotsAllows(origin) {
  try {
    const res = await fetch(origin + '/robots.txt', { signal: AbortSignal.timeout(10000) });
    if (!res.ok) return true;
    const txt = await res.text();
    let star = false;
    for (const raw of txt.split(/\r?\n/)) {
      const line = raw.split('#')[0].trim();
      if (/^user-agent:/i.test(line)) star = /\*/.test(line);
      else if (star && /^disallow:\s*\/\s*$/i.test(line)) return false;
    }
    return true;
  } catch (_) { return true; }
}

// Runs inside the page.
function measure() {
  const toRgba = (s) => {
    const m = /rgba?\(([^)]+)\)/.exec(s || '');
    if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const hex = (c) => '#' + [c.r, c.g, c.b].map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const hsl = (c) => {
    const r = c.r / 255, g = c.g / 255, b = c.b / 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
    let h = 0;
    if (d) { h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; if (h < 0) h += 360; }
    const l = (mx + mn) / 2, s = d ? d / (1 - Math.abs(2 * l - 1)) : 0;
    return { h, s, l };
  };
  const bump = (m, k, w) => m.set(k, (m.get(k) || 0) + w);
  const top = (m, n) => [...m.entries()].sort((a, b) => b[1] - a[1]).slice(0, n);
  const q4 = (v) => Math.min(255, Math.round(v / 4) * 4);
  const q = (c) => hex({ r: q4(c.r), g: q4(c.g), b: q4(c.b) });
  // null when the text sits over an image or gradient: contrast cannot be judged from computed styles there.
  const effBg = (el) => {
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const c = toRgba(s.backgroundColor);
      if (c && c.a > 0.9) return c;
    }
    return { r: 255, g: 255, b: 255, a: 1 };
  };
  const vw = innerWidth, vh = innerHeight;
  const docH = document.documentElement.scrollHeight;
  const bgArea = new Map(), textW = new Map(), ctaBg = new Map(), fonts = new Map(), sizes = new Map(), weights = new Map();
  const radius = new Map(), shadows = new Map(), lineH = [];
  let textNodes = 0, failAA = 0, checked = 0, smallText = 0;
  const all = [...document.querySelectorAll('body *')].slice(0, 4000);
  for (const el of all) {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    const bg = toRgba(cs.backgroundColor);
    if (bg && bg.a > 0.5 && r.width * r.height > 400) bump(bgArea, q(bg), Math.min(r.width, vw * 1.2) * Math.min(r.height, docH));
    if (/^(A|BUTTON)$/.test(el.tagName) || el.getAttribute('role') === 'button' || /btn|button/i.test(el.className && el.className.baseVal === undefined ? el.className : '')) {
      if (bg && bg.a > 0.9 && r.width > 50 && r.height > 24 && r.height < 90) bump(ctaBg, q(bg), 1);
    }
    const br = cs.borderTopLeftRadius;
    if (br && br !== '0px' && r.width > 40 && r.height > 24) bump(radius, br.split(' ')[0], 1);
    if (cs.boxShadow && cs.boxShadow !== 'none' && r.width > 100) bump(shadows, cs.boxShadow.replace(/rgba?\([^)]*\)/g, 'C').slice(0, 60), 1);
    // direct text
    const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent.trim()).join(' ').trim();
    if (!own) continue;
    textNodes++;
    const col = toRgba(cs.color);
    const w = own.length;
    if (col) bump(textW, q(col), w);
    const fam = cs.fontFamily.split(',')[0].replace(/["']/g, '').trim();
    bump(fonts, fam, w);
    const fs = Math.round(parseFloat(cs.fontSize));
    bump(sizes, fs, w);
    bump(weights, cs.fontWeight, w);
    if (fs < 12) smallText += 1;
    const lh = parseFloat(cs.lineHeight);
    if (lh && fs) lineH.push(+(lh / fs).toFixed(2));
    const ebg = col ? effBg(el) : null;
    if (col && ebg) { checked++; const R = ratio(col, ebg); const large = fs >= 24 || (fs >= 18.66 && Number(cs.fontWeight) >= 700); if (R < (large ? 3 : 4.5)) failAA++; }
  }
  // structure
  const h1 = document.querySelector('h1');
  const h1cs = h1 ? getComputedStyle(h1) : null;
  const headerEl = document.querySelector('header, [class*="header"], nav');
  const sections = [...document.querySelectorAll('section, main > div, [class*="section"], .elementor-section, .e-con')].filter((e) => e.getBoundingClientRect().height > 120);
  const secPad = sections.slice(0, 40).map((e) => parseFloat(getComputedStyle(e).paddingTop) || 0).filter((v) => v > 0).sort((a, b) => a - b);
  const median = (a) => (a.length ? a[Math.floor(a.length / 2)] : null);
  const widths = [];
  for (const e of all.slice(0, 1500)) { const r = e.getBoundingClientRect(); if (r.width > 600 && r.width < vw - 20 && Math.abs((r.left + r.right) / 2 - vw / 2) < 4) widths.push(Math.round(r.width)); }
  const wm = new Map(); widths.forEach((x) => bump(wm, x, 1));
  const body = getComputedStyle(document.body);
  const bgBody = toRgba(body.backgroundColor);
  const imgs = [...document.images].filter((i) => i.getBoundingClientRect().width > 100);
  const bgImgs = all.filter((e) => /url\(/.test(getComputedStyle(e).backgroundImage)).length;
  const grads = all.filter((e) => /gradient/.test(getComputedStyle(e).backgroundImage)).length;
  const hasDark = !!document.querySelector('[class*="dark-mode"],[class*="darkmode"],[data-theme],[class*="theme-switch"],[class*="mode-switch"]');
  // share = relative weight among background fills (overlapping layers are counted, so it is a ranking, not page coverage)
  const bgTotal = [...bgArea.values()].reduce((a, b) => a + b, 0) || 1;
  const bgList = top(bgArea, 12).map(([k, v]) => { const c = toRgba('rgb(' + parseInt(k.slice(1, 3), 16) + ',' + parseInt(k.slice(3, 5), 16) + ',' + parseInt(k.slice(5, 7), 16) + ')'); const h = hsl(c); return { hex: k, share: +(v / bgTotal).toFixed(3), h: Math.round(h.h), s: +h.s.toFixed(2), l: +h.l.toFixed(2) }; });
  const ctaList = top(ctaBg, 5).map(([k, n]) => ({ hex: k, n }));
  const sat = (list) => list.filter((c) => c.s > 0.35 && c.l > 0.15 && c.l < 0.85);
  const bodyText = (document.body.innerText || '');
  const demoLinks = [...document.querySelectorAll('a')].filter((a) => /دمو|demo|پیش.?نمایش|preview/i.test(a.textContent)).length;
  const hasCart = !!document.querySelector('[class*="cart"],[class*="woocommerce"],[class*="product"]');
  // heuristic page type: vendor marketing page (many "demo" links, few real sections) vs a theme demo
  const pageKind = (demoLinks >= 6 && !hasCart) || /خرید از ژاکت|buy now|خرید قالب/i.test(bodyText.slice(0, 4000)) ? 'vendor-landing' : 'demo';
  return {
    pageKind,
    viewport: { w: vw, h: vh, docHeight: docH },
    lang: document.documentElement.lang || null,
    dir: document.documentElement.dir || getComputedStyle(document.body).direction,
    bodyBg: bgBody && bgBody.a > 0.5 ? hex(bgBody) : '#ffffff',
    colours: {
      backgrounds: bgList,
      text: top(textW, 6).map(([k, v]) => ({ hex: k, chars: v })),
      cta: ctaList,
      accentHues: sat(bgList).map((c) => c.h),
      saturatedBgCount: sat(bgList).length,
    },
    type: {
      families: top(fonts, 5).map(([k, v]) => ({ family: k, chars: v })),
      sizes: top(sizes, 8).map(([k, v]) => ({ px: k, chars: v })),
      weights: top(weights, 4).map(([k, v]) => ({ weight: k, chars: v })),
      bodyPx: top(sizes, 1)[0] ? top(sizes, 1)[0][0] : null,
      h1: h1cs ? { px: Math.round(parseFloat(h1cs.fontSize)), weight: h1cs.fontWeight, family: h1cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), lh: +(parseFloat(h1cs.lineHeight) / parseFloat(h1cs.fontSize) || 0).toFixed(2) } : null,
      bodyLineHeight: median(lineH.slice().sort((a, b) => a - b)),
      under12: smallText,
    },
    shape: { radius: top(radius, 4).map(([k, n]) => ({ r: k, n })), shadows: top(shadows, 3).map(([k, n]) => ({ s: k, n })) },
    layout: {
      header: headerEl ? Math.round(headerEl.getBoundingClientRect().height) : null,
      sections: sections.length,
      sectionPaddingTopMedian: median(secPad),
      containerWidths: top(wm, 3).map(([k, n]) => ({ w: k, n })),
      images: imgs.length, bgImages: bgImgs, gradients: grads,
      h1Count: document.querySelectorAll('h1').length,
      darkModeToggleHint: hasDark,
    },
    contrast: { textChecked: checked, belowAA: failAA, share: checked ? +(failAA / checked).toFixed(3) : null },
  };
}

(async () => {
  const [targetsFile, outDir] = process.argv.slice(2);
  if (!targetsFile || !outDir) { console.error('usage: study_site.js targets.json outDir'); process.exit(2); }
  const targets = JSON.parse(fs.readFileSync(targetsFile, 'utf8'));
  fs.mkdirSync(path.join(outDir, 'shots'), { recursive: true });
  const browser = await launch();
  const results = [];
  for (const t of targets) {
    const id = `${t.category}-${t.slug}${t.n ? '-' + t.n : ''}`.replace(/[^a-z0-9-]/gi, '-').slice(0, 64);
    const origin = new URL(t.demo).origin;
    process.stderr.write(`${id}  ${t.demo}\n`);
    if (!(await robotsAllows(origin))) { results.push({ ...t, id, skipped: 'robots.txt disallows' }); continue; }
    const rec = { ...t, id };
    for (const width of [1280, 375]) {
      const ctx = await browser.newContext({ viewport: { width, height: width === 375 ? 812 : 800 }, locale: 'fa-IR' });
      const page = await ctx.newPage();
      try {
        await page.goto(t.demo, { waitUntil: 'load', timeout: 45000 });
        try { await page.waitForLoadState('networkidle', { timeout: 5000 }); } catch (_) { /* ok */ }
        await page.evaluate(() => document.fonts && document.fonts.ready);
        await page.addStyleTag({ content: '*{animation:none!important;transition:none!important}' });
        // trigger lazy content by scrolling down once, then back
        await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight && y < 9000; y += 700) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 120)); } window.scrollTo(0, 0); });
        await page.waitForTimeout(600);
        if (width === 1280) rec.facts = await page.evaluate(measure);
        else rec.mobile = await page.evaluate(() => ({ overflowX: document.documentElement.scrollWidth > innerWidth + 1, docWidth: document.documentElement.scrollWidth }));
        if (width === 1280 || !process.env.STUDY_LIGHT) await page.screenshot({ path: path.join(outDir, 'shots', `${id}-${width}.jpg`), type: 'jpeg', quality: 60, fullPage: false });
        if (width === 1280 && !process.env.STUDY_LIGHT) await page.screenshot({ path: path.join(outDir, 'shots', `${id}-full.jpg`), type: 'jpeg', quality: 45, fullPage: true, clip: undefined }).catch(() => {});
      } catch (e) { rec.error = String(e.message || e).split('\n')[0]; }
      await ctx.close();
    }
    results.push(rec);
    fs.writeFileSync(path.join(outDir, 'results.json'), JSON.stringify(results, null, 2));
    await sleep(2500);
  }
  await browser.close();
  fs.writeFileSync(path.join(outDir, 'results.json'), JSON.stringify(results, null, 2));
  console.log(`done: ${results.length} sites -> ${outDir}/results.json`);
})();
