#!/usr/bin/env node
'use strict';
/**
 * Pixel-level visual comparison of screenshots (baseline vs current), with diff images and
 * optional side-by-side before/after composites for design review.
 *
 * Images are decoded and compared inside headless Chromium (canvas), so no native image
 * libraries are needed. Per-pixel difference uses a YIQ colour distance (as in pixelmatch);
 * a pixel counts as changed when its distance exceeds --threshold (0..1).
 *
 * A "visual change" is not automatically a regression: in a redesign most changes are
 * intended. Inspect the diff and side-by-side images and decide.
 */
const fs = require('node:fs');
const path = require('node:path');
const B = require('./lib/browser');

const spec = {
  name: 'visual_regression.js',
  summary: 'compare baseline and current screenshots; write diff and side-by-side images',
  usage: [
    'node scripts/visual_regression.js --baseline shots/baseline --current shots/current --out-dir shots/diff',
    'node scripts/visual_regression.js --baseline before.png --current after.png --side-by-side',
    'node scripts/visual_regression.js --baseline shots/baseline --current shots/current --update   # accept current as new baseline',
  ],
  options: {
    baseline: { type: 'string', desc: 'baseline PNG file or directory' },
    current: { type: 'string', desc: 'current PNG file or directory' },
    'out-dir': { type: 'string', default: 'screenshots/diff', desc: 'directory for diff images' },
    threshold: { type: 'string', default: '0.1', desc: 'per-pixel colour distance threshold 0..1' },
    'max-diff-ratio': { type: 'string', default: '0.001', desc: 'changed-pixel ratio above which an image counts as changed' },
    'side-by-side': { type: 'boolean', desc: 'also write baseline | current | diff composites' },
    update: { type: 'boolean', desc: 'copy current images over the baseline (after review)' },
    'browser-path': { type: 'string', desc: 'Chrome/Chromium executable (or env UIUX_BROWSER_PATH)' },
    'fail-on': { type: 'string', default: 'minor', desc: 'critical | major | minor | info | none' },
  },
};

function pairs(baseline, current) {
  const isDir = (p) => fs.existsSync(p) && fs.statSync(p).isDirectory();
  if (!baseline || !current) B.fail('--baseline and --current are required');
  if (!fs.existsSync(baseline)) B.fail(`baseline not found: ${baseline}`);
  if (!fs.existsSync(current)) B.fail(`current not found: ${current}`);
  if (isDir(baseline) !== isDir(current)) B.fail('--baseline and --current must both be files or both be directories');
  if (!isDir(baseline)) return { list: [{ name: path.basename(current), a: baseline, b: current }], missing: [], added: [] };
  const pngs = (d) => fs.readdirSync(d).filter((f) => f.toLowerCase().endsWith('.png'));
  const A = new Set(pngs(baseline)); const Bs = new Set(pngs(current));
  return {
    list: [...A].filter((f) => Bs.has(f)).sort().map((f) => ({ name: f, a: path.join(baseline, f), b: path.join(current, f) })),
    missing: [...A].filter((f) => !Bs.has(f)), added: [...Bs].filter((f) => !A.has(f)),
  };
}

/* eslint-disable no-undef */
async function compareInPage([aUrl, bUrl, threshold, sideBySide]) {
  const load = (src) => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('decode failed')); i.src = src; });
  const [ia, ib] = await Promise.all([load(aUrl), load(bUrl)]);
  const w = Math.max(ia.width, ib.width); const h = Math.max(ia.height, ib.height);
  /** @returns {[HTMLCanvasElement, any]} */
  const ctx = (img) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); if (img) x.drawImage(img, 0, 0); return [c, x]; };
  const [, xa] = ctx(ia); const [, xb] = ctx(ib);
  const da = xa.getImageData(0, 0, w, h).data; const db = xb.getImageData(0, 0, w, h).data;
  const [cd, xd] = ctx(null);
  const out = xd.createImageData(w, h); const od = out.data;
  const maxDelta = 35215 * threshold * threshold;
  let diff = 0; let minX = w; let minY = h; let maxX = -1; let maxY = -1;
  const inA = (x, y) => x < ia.width && y < ia.height; const inB = (x, y) => x < ib.width && y < ib.height;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const k = (y * w + x) * 4;
      let changed;
      if (!inA(x, y) || !inB(x, y)) changed = true;
      else {
        const r1 = da[k]; const g1 = da[k + 1]; const b1 = da[k + 2]; const r2 = db[k]; const g2 = db[k + 1]; const b2 = db[k + 2];
        const y1 = r1 * 0.29889531 + g1 * 0.58662247 + b1 * 0.11448223; const y2 = r2 * 0.29889531 + g2 * 0.58662247 + b2 * 0.11448223;
        const i1 = r1 * 0.59597799 - g1 * 0.2741761 - b1 * 0.32180189; const i2 = r2 * 0.59597799 - g2 * 0.2741761 - b2 * 0.32180189;
        const q1 = r1 * 0.21147017 - g1 * 0.52261711 + b1 * 0.31114694; const q2 = r2 * 0.21147017 - g2 * 0.52261711 + b2 * 0.31114694;
        const dy = y1 - y2; const di = i1 - i2; const dq = q1 - q2;
        changed = 0.5053 * dy * dy + 0.299 * di * di + 0.1957 * dq * dq > maxDelta;
      }
      if (changed) {
        diff++; od[k] = 230; od[k + 1] = 20; od[k + 2] = 60; od[k + 3] = 255;
        if (x < minX) minX = x; if (y < minY) minY = y; if (x > maxX) maxX = x; if (y > maxY) maxY = y;
      } else {
        const g = 255 - (255 - (da[k] * 0.3 + da[k + 1] * 0.59 + da[k + 2] * 0.11)) * 0.18;
        od[k] = g; od[k + 1] = g; od[k + 2] = g; od[k + 3] = 255;
      }
    }
  }
  xd.putImageData(out, 0, 0);
  let composite = null;
  if (sideBySide) {
    const gap = 16; const label = 28;
    const c = document.createElement('canvas'); c.width = w * 3 + gap * 2; c.height = h + label;
    const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
    x.fillStyle = '#222'; x.font = '600 16px system-ui, sans-serif';
    ['Baseline', 'Current', 'Diff'].forEach((t, i) => x.fillText(t, i * (w + gap) + 4, 20));
    x.drawImage(ia, 0, label); x.drawImage(ib, w + gap, label); x.drawImage(cd, 2 * (w + gap), label);
    composite = c.toDataURL('image/png');
  }
  return { width: w, height: h, sizeA: [ia.width, ia.height], sizeB: [ib.width, ib.height], diff, total: w * h,
    bbox: maxX >= 0 ? [minX, minY, maxX - minX + 1, maxY - minY + 1] : null, diffImage: cd.toDataURL('image/png'), composite };
}
/* eslint-enable no-undef */

async function main() {
  const { values } = B.cli(spec);
  const threshold = Number(values.threshold); const maxRatio = Number(values['max-diff-ratio']);
  if (!(threshold >= 0 && threshold <= 1)) B.fail('--threshold must be between 0 and 1');
  if (!(maxRatio >= 0 && maxRatio <= 1)) B.fail('--max-diff-ratio must be between 0 and 1');
  const { list, missing, added } = pairs(values.baseline, values.current);
  if (values.update) {
    const isDir = fs.statSync(values.current).isDirectory();
    const files = isDir ? fs.readdirSync(values.current).filter((f) => f.endsWith('.png')) : [path.basename(values.current)];
    for (const f of files) {
      const src = isDir ? path.join(values.current, f) : values.current;
      const dst = isDir ? path.join(values.baseline, f) : values.baseline;
      fs.copyFileSync(src, dst);
    }
    const r = { tool: 'visual_regression', mode: 'update', updated: files.length, findings: [], summary: B.countBySeverity([]) };
    B.emit(r, values, () => `Baseline updated with ${files.length} image(s).`);
    return B.EXIT.OK;
  }
  fs.mkdirSync(values['out-dir'], { recursive: true });
  const browser = await B.launch({ browserPath: values['browser-path'] });
  const results = []; const findings = []; const screenshots = [];
  try {
    const { page } = await B.newPage(browser, { viewport: { width: 800, height: 600 } });
    await page.setContent('<!doctype html><title>compare</title>');
    for (const p of list) {
      const toUrl = (f) => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
      let r;
      try { r = await page.evaluate(compareInPage, [toUrl(p.a), toUrl(p.b), threshold, !!values['side-by-side']]); } catch (e) {
        findings.push({ id: 'unreadable-image', severity: 'major', title: 'Image could not be decoded', message: `${p.name}: ${e.message}`, count: 1, evidence: [{ detail: p.name }] });
        continue;
      }
      const ratio = r.diff / r.total;
      const base = p.name.replace(/\.png$/i, '');
      const diffFile = path.join(values['out-dir'], `${base}.diff.png`);
      fs.writeFileSync(diffFile, Buffer.from(r.diffImage.split(',')[1], 'base64'));
      let compFile = null;
      if (r.composite) { compFile = path.join(values['out-dir'], `${base}.compare.png`); fs.writeFileSync(compFile, Buffer.from(r.composite.split(',')[1], 'base64')); }
      const sizeChanged = r.sizeA[0] !== r.sizeB[0] || r.sizeA[1] !== r.sizeB[1];
      const changed = ratio > maxRatio || sizeChanged;
      results.push({ name: p.name, baseline: p.a, current: p.b, changedPixels: r.diff, ratio: Number(ratio.toFixed(6)),
        changed, sizeBaseline: r.sizeA, sizeCurrent: r.sizeB, bbox: r.bbox, diff: diffFile, compare: compFile });
      screenshots.push({ file: diffFile }); if (compFile) screenshots.push({ file: compFile });
      if (changed) findings.push({ id: 'visual-change', severity: 'minor', title: 'Visual change', count: 1,
        message: `${p.name}: ${(ratio * 100).toFixed(2)}% pixels changed${sizeChanged ? `, size ${r.sizeA.join('x')} -> ${r.sizeB.join('x')}` : ''}${r.bbox ? `, region ${r.bbox.join(',')}` : ''}.`,
        evidence: [{ detail: diffFile }], recommendation: 'Review the diff: accept intended changes (--update) or fix the regression.' });
    }
  } finally { await browser.close(); }
  for (const m of missing) findings.push({ id: 'missing-screenshot', severity: 'major', title: 'Screenshot missing in current set', message: m, count: 1, evidence: [{ detail: m }], recommendation: 'A page/state may no longer render; recapture or investigate.' });
  for (const a of added) findings.push({ id: 'new-screenshot', severity: 'info', title: 'New screenshot without baseline', message: a, count: 1, evidence: [{ detail: a }] });
  const result = { tool: 'visual_regression', threshold, maxDiffRatio: maxRatio, compared: results.length, results, missing, added,
    screenshots, findings, summary: B.countBySeverity(findings),
    note: 'A pixel change is not automatically a defect. In redesigns, review changes for intent; in refactors, any change is suspect.' };
  B.emit(result, values, (r) => [
    `Visual comparison: ${r.compared} pair(s), threshold ${r.threshold}, max ratio ${r.maxDiffRatio}`,
    ...r.results.map((x) => `  ${x.changed ? 'CHANGED' : 'same   '} ${x.name}  ${(x.ratio * 100).toFixed(3)}%${x.compare ? '  -> ' + x.compare : ''}`),
    ...r.missing.map((m) => `  MISSING ${m}`), ...r.added.map((m) => `  NEW     ${m}`), r.note,
  ].join('\n'));
  return B.exitFor(findings, values['fail-on']);
}

B.run(main);
