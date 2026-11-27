#!/usr/bin/env node
'use strict';
/**
 * Capture full-page, viewport and component screenshots of a rendered interface across
 * viewports, colour schemes and text directions, and record runtime errors while doing so.
 * Produces a manifest.json that generate_report.py and visual_regression.js understand.
 */
const fs = require('node:fs');
const path = require('node:path');
const B = require('./lib/browser');

const spec = {
  name: 'capture_screenshots.js',
  summary: 'screenshots across viewports / light-dark / LTR-RTL, plus console error capture',
  usage: [
    'node scripts/capture_screenshots.js http://localhost:3000 --routes /,/pricing --out-dir shots',
    'node scripts/capture_screenshots.js ./dist/index.html --viewports 375,1440 --color-schemes light,dark',
    'node scripts/capture_screenshots.js http://localhost:5173 --selector ".pricing-card" --selector "header"',
    'node scripts/capture_screenshots.js ./index.html --directions ltr,rtl --lang fa --json',
  ],
  options: {
    viewports: { type: 'string', desc: 'comma list of widths or WxH (default 320,375,390,768,1024,1280,1440,1920)' },
    'color-schemes': { type: 'string', default: 'light', desc: 'comma list of light,dark' },
    directions: { type: 'string', default: 'native', desc: 'native or comma list of ltr,rtl (forces <html dir>)' },
    lang: { type: 'string', desc: 'lang attribute to set when forcing a direction (e.g. fa)' },
    routes: { type: 'string', default: '', desc: 'comma list of paths relative to the target origin' },
    selector: { type: 'string', multiple: true, desc: 'CSS selector for component screenshots (repeatable)' },
    'viewport-only': { type: 'boolean', desc: 'capture the viewport instead of the full page' },
    animate: { type: 'boolean', desc: 'do not freeze CSS animations/transitions (default: frozen)' },
    'reduced-motion': { type: 'boolean', desc: 'emulate prefers-reduced-motion: reduce' },
    'wait-for': { type: 'string', desc: 'selector to wait for before capturing' },
    delay: { type: 'string', default: '0', desc: 'extra milliseconds to wait after load' },
    'out-dir': { type: 'string', default: 'screenshots', desc: 'output directory' },
    dsf: { type: 'string', default: '1', desc: 'device scale factor (2 for retina-quality captures)' },
    'browser-path': { type: 'string', desc: 'Chrome/Chromium executable (or env UIUX_BROWSER_PATH)' },
    'fail-on': { type: 'string', default: 'none', desc: 'exit 1 if runtime-error findings at/above this severity' },
  },
  notes: ['The rendered images must still be inspected visually; capturing them is not a review.'],
};

async function main() {
  const { values, positionals } = B.cli(spec);
  const target = await B.resolveTarget(positionals[0]);
  const viewports = B.parseViewports(values.viewports);
  const schemes = values['color-schemes'].split(',').map((s) => s.trim()).filter(Boolean);
  for (const s of schemes) if (!['light', 'dark'].includes(s)) B.fail(`invalid colour scheme ${s}`);
  const dirs = values.directions.split(',').map((s) => s.trim());
  for (const d of dirs) if (!['native', 'ltr', 'rtl'].includes(d)) B.fail(`invalid direction ${d}`);
  const routes = values.routes ? values.routes.split(',').map((r) => r.trim()).filter(Boolean) : [null];
  const outDir = path.resolve(values['out-dir']);
  fs.mkdirSync(outDir, { recursive: true });
  const dsf = Number(values.dsf) || 1;

  const browser = await B.launch({ browserPath: values['browser-path'] });
  const shots = [];
  const findings = [];
  const runtime = { consoleErrors: [], pageErrors: [], failedRequests: [] };
  try {
    for (const vp of viewports) {
      for (const scheme of schemes) {
        const { context, page, diagnostics } = await B.newPage(browser, {
          viewport: vp, colorScheme: scheme, reducedMotion: values['reduced-motion'] ? 'reduce' : 'no-preference', dsf });
        for (const route of routes) {
          const url = route ? new URL(route, target.baseUrl + '/').href : target.url;
          await B.settle(page, url, { waitFor: values['wait-for'], delay: values.delay });
          if (!values.animate) await B.freezeAnimations(page);
          for (const dir of dirs) {
            if (dir !== 'native') await B.setDirection(page, dir, values.lang);
            await page.waitForTimeout(50);
            const base = `${B.slug(route || path.basename(new URL(url).pathname) || 'index')}-${vp.width}-${scheme}${dir !== 'native' ? '-' + dir : ''}`;
            const file = path.join(outDir, `${base}.png`);
            await page.screenshot({ path: file, fullPage: !values['viewport-only'] });
            const dims = await page.evaluate(() => ({ w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight }));
            shots.push({ file: path.relative(process.cwd(), file), url, route: route || '/', viewport: vp.label, colorScheme: scheme,
              direction: dir, fullPage: !values['viewport-only'], documentSize: dims });
            for (const [i, sel] of (values.selector || []).entries()) {
              const els = await page.$$(sel);
              if (!els.length) {
                findings.push({ id: 'selector-not-found', severity: 'info', title: 'Component selector matched nothing',
                  message: `"${sel}" not found on ${url}`, viewport: vp.label, evidence: [{ selector: sel }] });
                continue;
              }
              for (const [j, el] of els.slice(0, 5).entries()) {
                const cf = path.join(outDir, `${base}--component-${i + 1}-${j + 1}.png`);
                try {
                  await el.screenshot({ path: cf });
                  shots.push({ file: path.relative(process.cwd(), cf), url, route: route || '/', viewport: vp.label,
                    colorScheme: scheme, direction: dir, selector: sel, index: j });
                } catch (err) {
                  findings.push({ id: 'component-capture-failed', severity: 'info', title: 'Component not capturable',
                    message: `${sel} #${j + 1}: ${String(err.message).split('\n')[0]}`, viewport: vp.label, evidence: [{ selector: sel }] });
                }
              }
            }
            if (dir !== 'native') await page.evaluate(() => {});
          }
        }
        runtime.consoleErrors.push(...diagnostics.consoleErrors.map((e) => ({ ...e, viewport: vp.label, colorScheme: scheme })));
        runtime.pageErrors.push(...diagnostics.pageErrors.map((e) => ({ ...e, viewport: vp.label })));
        runtime.failedRequests.push(...diagnostics.failedRequests);
        await context.close();
      }
    }
  } finally {
    await browser.close();
    await target.close();
  }
  const uniq = (arr, key) => [...new Map(arr.map((x) => [key(x), x])).values()];
  const ce = uniq(runtime.consoleErrors, (e) => e.text);
  const pe = uniq(runtime.pageErrors, (e) => e.text);
  const fr = uniq(runtime.failedRequests, (e) => e.url);
  if (pe.length) findings.push({ id: 'page-error', severity: 'major', title: 'Uncaught exceptions', message: `${pe.length} uncaught error(s) during load`,
    evidence: pe.slice(0, 8).map((e) => ({ detail: e.text })), recommendation: 'Fix runtime errors; a crashing script can leave the UI half-rendered.' });
  if (ce.length) findings.push({ id: 'console-error', severity: 'major', title: 'Console errors', message: `${ce.length} distinct console error(s)`,
    evidence: ce.slice(0, 8).map((e) => ({ detail: e.text })), recommendation: 'Resolve console errors before visual sign-off.' });
  if (fr.length) findings.push({ id: 'failed-request', severity: 'minor', title: 'Failed or 4xx/5xx requests', message: `${fr.length} request(s) failed`,
    evidence: fr.slice(0, 8).map((e) => ({ url: e.url, detail: e.status ? `HTTP ${e.status}` : e.error })),
    recommendation: 'Missing assets often mean broken images, fonts or icons in the screenshots.' });
  const result = { tool: 'capture_screenshots', target: positionals[0], outDir: path.relative(process.cwd(), outDir) || '.',
    screenshots: shots, consoleErrors: ce, pageErrors: pe, failedRequests: fr, findings, summary: B.countBySeverity(findings),
    note: 'Screenshots captured. Open and inspect them; capturing is not the same as reviewing.' };
  B.writeJson(path.join(outDir, 'manifest.json'), result);
  B.emit(result, values, (r) => [
    `Captured ${r.screenshots.length} screenshot(s) into ${r.outDir}/ (manifest.json written).`,
    ...r.screenshots.slice(0, 12).map((s) => `  ${s.file}  [${s.viewport} ${s.colorScheme}${s.direction !== 'native' ? ' ' + s.direction : ''}${s.selector ? ' ' + s.selector : ''}]`),
    r.screenshots.length > 12 ? `  ... ${r.screenshots.length - 12} more` : '',
    B.humanFindings(r.findings),
    r.note,
  ].filter(Boolean).join('\n'));
  return B.exitFor(findings, values['fail-on']);
}

B.run(main);
