#!/usr/bin/env node
'use strict';
/**
 * Responsive layout checks on the rendered page at representative viewport widths.
 *
 * Detects per viewport:
 *   horizontal-overflow    document wider than the viewport, with the culprit elements
 *   hidden-overflow        content extending past the viewport but masked by overflow-x:hidden
 *   clipped-text           text cut off by overflow:hidden containers (ellipsis/line-clamp reported as info)
 *   overlap                flow content (text, media, controls) overlapping other flow content
 *   small-text             rendered text below 12px
 *   long-lines             paragraphs wider than ~90 characters per line
 *   target-size            pointer targets smaller than 24x24 CSS px without the spacing exception (WCAG 2.5.8)
 *   touch-target-advisory  targets below 44px on touch viewports (platform guidance, not WCAG AA)
 *   offscreen-control      interactive elements positioned outside the viewport horizontally
 *   upscaled-image         raster images displayed larger than their intrinsic size (blurry)
 *   missing-viewport-meta  no <meta name=viewport> (mobile browsers render a zoomed-out desktop page)
 *
 * The checks are geometric. They do not judge whether a layout is *good* at a width, only
 * whether it is broken. Review the annotated screenshots.
 */
const path = require('node:path');
const fs = require('node:fs');
const B = require('./lib/browser');

const spec = {
  name: 'check_responsive.js',
  summary: 'detect overflow, clipping, overlap, unreadable text and undersized targets per viewport',
  usage: [
    'node scripts/check_responsive.js http://localhost:3000',
    'node scripts/check_responsive.js ./index.html --viewports 320,768,1440 --annotate --out-dir shots',
    'node scripts/check_responsive.js http://localhost:3000/dashboard --direction rtl --json --out responsive.json',
  ],
  options: {
    viewports: { type: 'string', desc: 'comma list of widths or WxH (default 320,375,390,768,1024,1280,1440,1920)' },
    'color-scheme': { type: 'string', default: 'light', desc: 'light or dark' },
    direction: { type: 'string', default: 'native', desc: 'native, ltr or rtl (forces <html dir>)' },
    'wait-for': { type: 'string', desc: 'selector to wait for before checking' },
    delay: { type: 'string', default: '0', desc: 'extra ms after load' },
    annotate: { type: 'boolean', desc: 'save screenshots with problem elements outlined' },
    'out-dir': { type: 'string', default: 'screenshots/responsive', desc: 'directory for annotated screenshots' },
    'max-evidence': { type: 'string', default: '10', desc: 'max evidence items per finding' },
    'browser-path': { type: 'string', desc: 'Chrome/Chromium executable (or env UIUX_BROWSER_PATH)' },
    'fail-on': { type: 'string', default: 'major', desc: 'critical | major | minor | info | none' },
  },
};

/* eslint-disable no-undef */
function analyse(opts) {
  const U = window.__uiux;
  const de = document.documentElement;
  const vw = de.clientWidth;
  const sx = window.scrollX;
  const sy = window.scrollY;
  const out = { vw, scrollWidth: de.scrollWidth, issues: {} };
  const push = (k, item) => { (out.issues[k] = out.issues[k] || []).push(item); };
  const rtl = getComputedStyle(de).direction === 'rtl';
  const all = [...document.body.querySelectorAll('*')].filter((el) => !['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'HEAD', 'META', 'LINK'].includes(el.tagName));
  const vis = all.filter((el) => U.visible(el));
  const rectOf = (el) => { const r = el.getBoundingClientRect(); return { x: r.left + sx, y: r.top + sy, w: r.width, h: r.height, r: r.right + sx, b: r.bottom + sy }; };
  const clipAncestor = (el) => {
    for (let p = el.parentElement; p && p !== document.body && p !== de; p = p.parentElement) {
      const cs = getComputedStyle(p);
      if (/(hidden|auto|scroll|clip)/.test(cs.overflowX)) return p;
    }
    return null;
  };
  const posLayered = (el, stop) => {
    for (let n = el; n && n !== stop && n !== document.body; n = n.parentElement) {
      const p = getComputedStyle(n).position;
      if (p === 'absolute' || p === 'fixed' || p === 'sticky') return true;
    }
    return false;
  };
  const hasOwnText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim().length > 0);

  // ---- overflow
  const bodyCs = getComputedStyle(document.body);
  const masked = /(hidden|clip)/.test(getComputedStyle(de).overflowX) || /(hidden|clip)/.test(bodyCs.overflowX);
  const over = [];
  for (const el of vis) {
    const r = el.getBoundingClientRect();
    const beyond = rtl ? r.left < -1 : r.right > vw + 1;
    if (!beyond || U.srOnly(el)) continue;
    if (getComputedStyle(el).position === 'fixed' && r.width < 2) continue;
    const ca = clipAncestor(el);
    if (ca) { const cr = ca.getBoundingClientRect(); if (rtl ? cr.left >= -1 : cr.right <= vw + 1) continue; }
    const parent = el.parentElement;
    const pr = parent && parent.getBoundingClientRect();
    const parentBeyond = parent && parent !== document.body && (rtl ? pr.left < -1 : pr.right > vw + 1);
    if (parentBeyond && !ca) continue; // report the outermost culprit only
    over.push({ selector: U.selector(el), detail: `${Math.round(rtl ? -r.left : r.right - vw)}px past the ${rtl ? 'left' : 'right'} edge (width ${Math.round(r.width)}px)` });
  }
  if (de.scrollWidth > vw + 1) push('horizontal-overflow', { selector: 'html', detail: `document ${de.scrollWidth}px wide in a ${vw}px viewport` }, over);
  if (de.scrollWidth > vw + 1) over.forEach((o) => push('horizontal-overflow', o));
  else if (masked && over.length) over.forEach((o) => push('hidden-overflow', o));

  // ---- clipped text
  for (const el of vis) {
    if (!hasOwnText(el) || U.srOnly(el)) continue;
    const cs = getComputedStyle(el);
    const ox = /(hidden|clip)/.test(cs.overflowX);
    const oy = /(hidden|clip)/.test(cs.overflowY);
    if (!ox && !oy) continue;
    const cx = ox && el.scrollWidth > el.clientWidth + 1;
    const cy = oy && el.scrollHeight > el.clientHeight + 2;
    if (!cx && !cy) continue;
    const intentional = cs.textOverflow === 'ellipsis' || (cs.webkitLineClamp && cs.webkitLineClamp !== 'none');
    push(intentional ? 'truncated-text' : 'clipped-text', { selector: U.selector(el), detail: `"${U.text(el).slice(0, 60)}" (${cx ? 'horizontal' : 'vertical'} clip${intentional ? ', ellipsis' : ''})` });
  }

  // ---- overlap of flow content
  const leaves = vis.filter((el) => (hasOwnText(el) || /^(IMG|SVG|VIDEO|CANVAS|INPUT|SELECT|TEXTAREA|BUTTON)$/.test(el.tagName))
    && !U.srOnly(el)).slice(0, opts.maxLeaves);
  const rects = leaves.map(rectOf);
  let overlapCount = 0;
  for (let i = 0; i < leaves.length && overlapCount < 60; i++) {
    for (let j = i + 1; j < leaves.length; j++) {
      const a = rects[i]; const b = rects[j];
      const ix = Math.min(a.r, b.r) - Math.max(a.x, b.x);
      const iy = Math.min(a.b, b.b) - Math.max(a.y, b.y);
      if (ix <= 2 || iy <= 2) continue;
      const area = ix * iy;
      const smaller = Math.min(a.w * a.h, b.w * b.h);
      if (area < 40 || area < smaller * 0.25) continue;
      const A = leaves[i]; const Bl = leaves[j];
      if (A.contains(Bl) || Bl.contains(A)) continue;
      let common = A.parentElement; while (common && !common.contains(Bl)) common = common.parentElement;
      if (posLayered(A, common) || posLayered(Bl, common)) continue;
      overlapCount++;
      push('overlap', { selector: U.selector(A), detail: `overlaps ${U.selector(Bl)} by ${Math.round(ix)}x${Math.round(iy)}px` });
      break;
    }
  }

  // ---- text size and measure
  for (const el of vis) {
    if (!hasOwnText(el) || U.srOnly(el)) continue;
    const cs = getComputedStyle(el);
    const fs = parseFloat(cs.fontSize);
    if (fs < 12) push('small-text', { selector: U.selector(el), detail: `${fs}px: "${U.text(el).slice(0, 40)}"` });
    if (/^(P|LI|DD|BLOCKQUOTE)$/.test(el.tagName) && U.text(el).length > 160) {
      const cpl = el.getBoundingClientRect().width / (fs * 0.5);
      if (cpl > 95) push('long-lines', { selector: U.selector(el), detail: `~${Math.round(cpl)} characters per line` });
    }
  }

  // ---- targets
  const targets = [...document.querySelectorAll(U.INTERACTIVE)].filter((el) => U.visible(el) && !U.srOnly(el));
  const tRects = targets.map(rectOf);
  targets.forEach((el, i) => {
    const r = tRects[i];
    const cs = getComputedStyle(el);
    if (el.tagName === 'A' && cs.display === 'inline') {
      const p = el.parentElement; const pt = p ? U.text(p) : '';
      if (pt.length > U.text(el).length + 15) return; // inline link in a sentence: exempt (2.5.8 inline exception)
    }
    if (el.tagName === 'INPUT' && ['checkbox', 'radio'].includes(el.type)) {
      const lab = el.labels && el.labels[0];
      if (lab && U.visible(lab)) { const lr = lab.getBoundingClientRect(); if (lr.width >= 24 && lr.height >= 24) return; }
    }
    if (r.w < 24 || r.h < 24) {
      const cx = r.x + r.w / 2; const cy = r.y + r.h / 2;
      let ok = true;
      for (let j = 0; j < tRects.length && ok; j++) {
        if (j === i || targets[j].contains(el) || el.contains(targets[j])) continue;
        const o = tRects[j];
        const dx = Math.max(o.x - cx, 0, cx - o.r); const dy = Math.max(o.y - cy, 0, cy - o.b);
        if (Math.hypot(dx, dy) < 12) ok = false; // 24px circle would hit another target
        const ocx = o.x + o.w / 2; const ocy = o.y + o.h / 2;
        if ((o.w < 24 || o.h < 24) && Math.hypot(ocx - cx, ocy - cy) < 24) ok = false;
      }
      if (!ok) push('target-size', { selector: U.selector(el), detail: `${Math.round(r.w)}x${Math.round(r.h)}px "${(U.text(el) || el.getAttribute('aria-label') || '').slice(0, 30)}"` });
    } else if (opts.touch && (r.w < 44 || r.h < 44)) {
      push('touch-target-advisory', { selector: U.selector(el), detail: `${Math.round(r.w)}x${Math.round(r.h)}px` });
    }
    const vr = el.getBoundingClientRect();
    const scroller = (() => { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { if (/(auto|scroll)/.test(getComputedStyle(p).overflowX)) return p; } return null; })();
    if ((vr.right < 0 || vr.left > vw) && !scroller) push('offscreen-control', { selector: U.selector(el), detail: `at x=${Math.round(vr.left)}px` });
  });

  // ---- images
  for (const img of document.images) {
    if (!U.visible(img) || !img.naturalWidth || /\.svg($|\?)/i.test(img.currentSrc || img.src)) continue;
    const r = img.getBoundingClientRect();
    if (img.naturalWidth < r.width * 0.9 * opts.dsf) push('upscaled-image', { selector: U.selector(img), detail: `${img.naturalWidth}px image shown at ${Math.round(r.width)}px` });
  }
  out.hasViewportMeta = !!document.querySelector('meta[name="viewport"]');
  return out;
}
/* eslint-enable no-undef */

const META = {
  'horizontal-overflow': ['major', 'Horizontal overflow', 'The page scrolls sideways; content is wider than the viewport.',
    'Remove fixed widths, allow wrapping (min-width: 0 on flex/grid children, overflow-wrap: anywhere for long strings), use max-width: 100% on media.', '1.4.10'],
  'hidden-overflow': ['major', 'Overflow masked by overflow-x: hidden', 'Content extends beyond the viewport but is cut off by overflow-x: hidden on html/body, so it is invisible rather than scrollable.',
    'Fix the overflowing element instead of masking it.', '1.4.10'],
  'clipped-text': ['major', 'Clipped text', 'Text is cut off by a fixed-size container with overflow hidden.',
    'Let the container grow (min-height instead of height), wrap text, or truncate deliberately with an accessible full value.', '1.4.4, 1.4.12'],
  'truncated-text': ['info', 'Truncated text (ellipsis/line-clamp)', 'Text is truncated intentionally. Ensure the full value is available (tooltip, detail view, title).',
    'Keep truncation for secondary data; never truncate labels, prices, or error messages.', null],
  overlap: ['major', 'Overlapping content', 'Flow content overlaps other content at this width.',
    'Check fixed heights, negative margins and absolute positioning; prefer grid/flex with gap.', '1.4.10'],
  'small-text': ['minor', 'Text below 12px', 'Small rendered text is hard to read, especially on mobile.',
    'Raise to the type-scale minimum (12px auxiliary, 14-16px+ body).', null],
  'long-lines': ['minor', 'Overlong line length', 'Paragraphs exceed ~90 characters per line, which slows reading.',
    'Constrain text to a measure of ~45-75 characters (max-inline-size: 65ch).', null],
  'target-size': ['major', 'Target smaller than 24x24px', 'Pointer targets below 24x24 CSS px without enough spacing fail WCAG 2.2 SC 2.5.8 (AA).',
    'Increase the hit area (padding, min-block-size: 24px; 44px+ on touch) or add spacing.', '2.5.8'],
  'touch-target-advisory': ['info', 'Touch target below 44px', 'Below the 44pt (Apple HIG) / 48dp (Material) touch recommendation on a touch viewport.',
    'Consider larger targets for primary mobile actions.', null],
  'offscreen-control': ['major', 'Control outside the viewport', 'An interactive element is positioned horizontally off-screen but still visible and focusable.',
    'Hide inactive off-canvas UI with display:none/inert, or bring it into view.', '2.4.7, 2.1.1'],
  'upscaled-image': ['minor', 'Upscaled raster image', 'Images are displayed larger than their intrinsic size and will look blurry.',
    'Provide srcset/sizes with sufficiently large sources (2x for high-density screens).', null],
};

async function main() {
  const { values, positionals } = B.cli(spec);
  const target = await B.resolveTarget(positionals[0]);
  const viewports = B.parseViewports(values.viewports);
  const maxEv = Number(values['max-evidence']) || 10;
  const browser = await B.launch({ browserPath: values['browser-path'] });
  const findings = [];
  const perViewport = [];
  const screenshots = [];
  try {
    for (const vp of viewports) {
      const { context, page } = await B.newPage(browser, { viewport: vp, colorScheme: values['color-scheme'] });
      await B.settle(page, target.url, { waitFor: values['wait-for'], delay: values.delay });
      await B.freezeAnimations(page);
      if (values.direction !== 'native') await B.setDirection(page, values.direction);
      const res = await page.evaluate(analyse, { maxLeaves: 700, touch: vp.width < 768, dsf: 1 });
      perViewport.push({ viewport: vp.label, documentWidth: res.scrollWidth, viewportWidth: res.vw,
        counts: Object.fromEntries(Object.entries(res.issues).map(([k, v]) => [k, v.length])) });
      for (const [key, items] of Object.entries(res.issues)) {
        const [severity, title, message, recommendation, wcag] = META[key];
        findings.push({ id: key, severity, title, message, recommendation, ...(wcag ? { wcag } : {}), viewport: vp.label,
          count: items.length, evidence: items.slice(0, maxEv) });
      }
      if (!res.hasViewportMeta && vp.width < 768) {
        findings.push({ id: 'missing-viewport-meta', severity: 'major', title: 'Missing viewport meta tag', viewport: vp.label,
          message: 'Mobile browsers will render a zoomed-out desktop layout.', count: 1, evidence: [{ selector: 'head' }],
          recommendation: 'Add <meta name="viewport" content="width=device-width, initial-scale=1">.' });
      }
      if (values.annotate) {
        const sels = Object.entries(res.issues).filter(([k]) => META[k][0] !== 'info').flatMap(([, v]) => v.map((x) => x.selector));
        await page.evaluate((list) => {
          for (const s of list) {
            let el; try { el = document.querySelector(s); } catch (_) { el = null; }
            if (el) { el.style.outline = '3px solid #e00'; el.style.outlineOffset = '-1px'; }
          }
        }, [...new Set(sels)].slice(0, 80));
        fs.mkdirSync(values['out-dir'], { recursive: true });
        const file = path.join(values['out-dir'], `responsive-${vp.width}.png`);
        await page.screenshot({ path: file, fullPage: true });
        screenshots.push({ file, viewport: vp.label });
      }
      await context.close();
    }
  } finally {
    await browser.close();
    await target.close();
  }
  const result = { tool: 'check_responsive', target: positionals[0], viewports: perViewport, findings,
    summary: B.countBySeverity(findings), screenshots,
    note: 'Geometric checks only: they detect broken layouts, not whether a layout is well composed at each width.' };
  B.emit(result, values, (r) => [
    `Responsive check: ${r.viewports.length} viewport(s)`,
    ...r.viewports.map((v) => `  ${v.viewport.padEnd(10)} document ${v.documentWidth}px  ${Object.entries(v.counts).map(([k, n]) => `${k}:${n}`).join(' ') || 'no issues'}`),
    '', B.humanFindings(r.findings, 4), '',
    `Summary: ${r.summary.critical} critical, ${r.summary.major} major, ${r.summary.minor} minor, ${r.summary.info} info`, r.note,
  ].join('\n'));
  return B.exitFor(findings, values['fail-on']);
}

B.run(main);
