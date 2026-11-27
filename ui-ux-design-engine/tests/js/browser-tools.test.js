'use strict';
/**
 * End-to-end tests for the Playwright tools against the HTML fixtures.
 * Run: node --test tests/js/
 * Requires: npm install (playwright, axe-core) and a Chromium (npx playwright install chromium,
 * or UIUX_BROWSER_PATH). If no browser can be launched the suite is skipped with a reason.
 */
const test = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..');
const FIX = (n) => path.join(ROOT, 'tests', 'fixtures', n, 'index.html');
const GOOD = ['marketing-site', 'saas-dashboard', 'ecommerce', 'admin-panel', 'mobile-responsive', 'persian-rtl'];

function tool(name, args, opts = {}) {
  const run = () => spawnSync(process.execPath, [path.join(ROOT, 'scripts', name), ...args, '--json'],
    { encoding: 'utf8', cwd: opts.cwd || os.tmpdir(), timeout: 240000, env: { ...process.env, ...(opts.env || {}) } });
  let r = run();
  // A browser that fails to launch under load (observed once on Windows) exits 3 with no JSON.
  // Retry once so a transient launch failure is not reported as a tool defect.
  if (r.status === 3 && !r.stdout.trim().startsWith('{')) r = run();
  let json = null;
  try { json = JSON.parse(r.stdout); } catch (_) { /* not json */ }
  if (json === null && process.env.UIUX_TEST_DEBUG) console.error(name, 'exit', r.status, r.stderr);
  return { code: r.status, json, stderr: r.stderr, stdout: r.stdout };
}

const probe = (() => {
  try {
    require.resolve('playwright', { paths: [ROOT] });
    require.resolve('axe-core', { paths: [ROOT] });
  } catch (e) { return 'npm dependencies missing (run npm install)'; }
  const r = spawnSync(process.execPath, ['-e', `
    const B=require(${JSON.stringify(path.join(ROOT, 'scripts', 'lib', 'browser.js'))});
    B.launch().then(b=>b.close()).then(()=>process.exit(0));`], { encoding: 'utf8', timeout: 60000 });
  return r.status === 0 ? null : `no launchable Chromium: ${(r.stderr || '').split('\n')[0]}`;
})();
const opts = probe ? { skip: probe } : {};
const ids = (res) => new Set(res.findings.map((f) => f.id));
const severe = (res) => res.findings.filter((f) => ['critical', 'major'].includes(f.severity));

test('CLI: --help exits 0 and documents options', opts, () => {
  for (const s of ['capture_screenshots.js', 'check_responsive.js', 'check_accessibility.js', 'check_rtl.js', 'check_interactions.js', 'visual_regression.js']) {
    const r = spawnSync(process.execPath, [path.join(ROOT, 'scripts', s), '--help'], { encoding: 'utf8' });
    assert.equal(r.status, 0, s);
    assert.match(r.stdout, /Options:/);
    assert.match(r.stdout, /Exit codes/);
  }
});

test('CLI: usage errors exit 2', opts, () => {
  assert.equal(tool('check_responsive.js', ['/nonexistent/page.html']).code, 2);
  assert.equal(tool('check_responsive.js', [FIX('marketing-site'), '--viewports', 'abc']).code, 2);
  assert.equal(tool('check_responsive.js', [FIX('marketing-site'), '--bogus']).code, 2);
  assert.equal(tool('visual_regression.js', ['--baseline', 'x']).code, 2);
});

for (const name of GOOD) {
  test(`responsive: ${name} has no major layout defects`, opts, () => {
    const r = tool('check_responsive.js', [FIX(name)]);
    assert.equal(r.code, 0, JSON.stringify(severe(r.json || { findings: [] }).map((f) => [f.id, f.viewport, f.evidence.slice(0, 2)])));
    assert.equal(r.json.viewports.length, 8);
  });
  test(`accessibility: ${name} has no serious axe violations (light + dark)`, opts, () => {
    const r = tool('check_accessibility.js', [FIX(name), '--color-schemes', 'light,dark']);
    assert.equal(r.code, 0, JSON.stringify(severe(r.json).map((f) => [f.id, f.evidence.slice(0, 2)])));
    assert.ok(r.json.manualChecks.length >= 10);
    assert.match(r.json.limitations, /not WCAG 2\.2 AA conformance/);
  });
  test(`interactions: ${name} keyboard walk finds no major problems`, opts, () => {
    const r = tool('check_interactions.js', [FIX(name)]);
    assert.equal(r.code, 0, JSON.stringify(severe(r.json).map((f) => [f.id, f.evidence.slice(0, 2)])));
    assert.ok(r.json.focusWalk.visited > 3);
  });
}

test('responsive: defects fixture -> overflow, clipping, overlap, targets, small text, offscreen controls', opts, () => {
  const r = tool('check_responsive.js', [FIX('defects'), '--viewports', '320,1280']);
  assert.equal(r.code, 1);
  for (const id of ['horizontal-overflow', 'clipped-text', 'overlap', 'target-size', 'small-text', 'offscreen-control']) assert.ok(ids(r.json).has(id), id);
  const overflow = r.json.findings.find((f) => f.id === 'horizontal-overflow');
  assert.equal(overflow.viewport, '320x568');
  assert.ok(overflow.evidence.some((e) => /container/.test(e.selector)));
});

test('responsive: annotated screenshots are written', opts, () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uiux-'));
  const r = tool('check_responsive.js', [FIX('defects'), '--viewports', '375', '--annotate', '--out-dir', dir]);
  assert.equal(r.json.screenshots.length, 1);
  assert.ok(fs.statSync(r.json.screenshots[0].file).size > 1000);
});

test('accessibility: defects fixture -> axe finds alt, names, lang, contrast, target size', opts, () => {
  const r = tool('check_accessibility.js', [FIX('defects')]);
  assert.equal(r.code, 1);
  for (const id of ['axe:image-alt', 'axe:button-name', 'axe:html-has-lang', 'axe:color-contrast', 'axe:meta-viewport']) assert.ok(ids(r.json).has(id), id);
  const alt = r.json.findings.find((f) => f.id === 'axe:image-alt');
  assert.equal(alt.severity, 'critical');
  assert.equal(alt.wcag, '1.1.1');
});

test('interactions: defects fixture -> focus indicator, hidden focus, pointer-only control', opts, () => {
  const r = tool('check_interactions.js', [FIX('defects')]);
  assert.equal(r.code, 1);
  for (const id of ['no-focus-indicator', 'focus-on-hidden', 'pointer-only-control']) assert.ok(ids(r.json).has(id), id);
});

test('interactions: scenario with dialog check passes on an accessible dialog and fails on a broken one', opts, () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uiux-'));
  const page = (good) => `<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1"><title>d</title>
  <style>:focus-visible{outline:2px solid #00f}</style></head><body><main><button id="launch">Open</button>
  ${good ? '<dialog id="d" aria-labelledby="t"><h2 id="t">Title</h2><button id="c">Close</button></dialog><script>launch.onclick=()=>d.showModal();c.onclick=()=>d.close();d.addEventListener("close",()=>launch.focus())</script>'
    : '<div id="d" role="dialog" hidden><p>Unnamed</p><button>Close</button></div><a href="#x">after</a><script>launch.onclick=()=>{d.hidden=false}</script>'}
  </main></body></html>`;
  fs.writeFileSync(path.join(dir, 'good.html'), page(true));
  fs.writeFileSync(path.join(dir, 'bad.html'), page(false));
  fs.writeFileSync(path.join(dir, 'flow.json'), JSON.stringify([{ action: "checkDialog", selector: "#launch" }, { action: 'screenshot', name: 'after' }]));
  const good = tool('check_interactions.js', [path.join(dir, 'good.html'), '--scenario', path.join(dir, 'flow.json'), '--out-dir', dir]);
  assert.equal(severe(good.json).length, 0, JSON.stringify(good.json.findings));
  assert.equal(good.json.screenshots.length, 1);
  const bad = tool('check_interactions.js', [path.join(dir, 'bad.html'), '--scenario', path.join(dir, 'flow.json'), '--out-dir', dir]);
  const bi = ids(bad.json);
  assert.ok(bi.has('dialog-focus-not-moved') && bi.has('dialog-unnamed') && bi.has('dialog-no-escape'), [...bi].join(','));
});

test('rtl: Persian fixture passes structural + typographic checks and mirrors', opts, () => {
  const r = tool('check_rtl.js', [FIX('persian-rtl'), '--compare']);
  assert.equal(r.code, 0, JSON.stringify(r.json.findings.map((f) => [f.id, f.evidence.slice(0, 2)])));
  assert.ok(r.json.stats.every((s) => s.direction === 'rtl' && s.lang === 'fa' && s.arabicScriptRatio > 0.9));
});

test('rtl: broken fixture -> LTR document, Arabic letters, digits, letter-spacing, physical CSS, font', opts, () => {
  const r = tool('check_rtl.js', [FIX('rtl-broken'), '--viewports', '1280']);
  assert.equal(r.code, 1);
  for (const id of ['rtl-content-ltr-doc', 'arabic-letters-in-persian', 'mixed-digit-systems', 'letter-spacing-arabic', 'physical-css', 'no-persian-font', 'small-persian-text', 'missing-zwnj']) assert.ok(ids(r.json).has(id), id);
  assert.equal(r.json.findings.find((f) => f.id === 'rtl-content-ltr-doc').severity, 'critical');
});

test('rtl: forced RTL comparison -> non-mirroring layout, unmirrored icons, LTR fields', opts, () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uiux-'));
  const r = tool('check_rtl.js', [FIX('rtl-broken'), '--viewports', '1280', '--force-rtl', '--compare', '--screenshots', '--out-dir', dir]);
  for (const id of ['not-mirrored', 'icon-not-mirrored', 'ltr-field-direction', 'physical-text-align']) assert.ok(ids(r.json).has(id), id);
  assert.ok(r.json.screenshots.length >= 2);
});

test('rtl: pseudo-localisation of an LTR page produces Persian text and RTL direction', opts, () => {
  const r = tool('check_rtl.js', [FIX('marketing-site'), '--viewports', '1280', '--pseudo-localize']);
  const s = r.json.stats[0];
  assert.equal(s.direction, 'rtl');
  assert.ok(s.arabicScriptRatio > 0.8, String(s.arabicScriptRatio));
});

test('capture + visual regression: identical -> same; changed accent -> changed with diff + compare images', opts, () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uiux-'));
  const html = fs.readFileSync(FIX('marketing-site'), 'utf8');
  fs.mkdirSync(path.join(dir, 'a')); fs.mkdirSync(path.join(dir, 'b'));
  fs.writeFileSync(path.join(dir, 'a', 'index.html'), html);
  fs.writeFileSync(path.join(dir, 'b', 'index.html'), html.replace('--moss: #2f5d3a', '--moss: #8a3b12'));
  const cap = (d, out) => tool('capture_screenshots.js', [path.join(dir, d, 'index.html'), '--viewports', '375,1280', '--color-schemes', 'light,dark', '--selector', '.plan', '--out-dir', path.join(dir, out)], { cwd: dir });
  const c1 = cap('a', 'base'); const c2 = cap('b', 'cur'); const c3 = cap('a', 'same');
  assert.equal(c1.code, 0, c1.stderr);
  assert.equal(c1.json.screenshots.length, 12); // 2 viewports x 2 schemes x (page + 2 plan cards)
  assert.ok(fs.existsSync(path.join(dir, 'base', 'manifest.json')));
  assert.equal(c2.json.screenshots.length, 12); assert.equal(c3.json.findings.length, 0);
  const same = tool('visual_regression.js', ['--baseline', path.join(dir, 'base'), '--current', path.join(dir, 'same'), '--out-dir', path.join(dir, 'd1')]);
  assert.equal(same.code, 0); assert.equal(same.json.results.filter((x) => x.changed).length, 0);
  const diff = tool('visual_regression.js', ['--baseline', path.join(dir, 'base'), '--current', path.join(dir, 'cur'), '--side-by-side', '--out-dir', path.join(dir, 'd2')]);
  assert.equal(diff.code, 1);
  const changed = diff.json.results.filter((x) => x.changed);
  assert.ok(changed.length >= 8, String(changed.length));
  assert.ok(changed.every((x) => fs.existsSync(x.diff) && fs.existsSync(x.compare)));
  const upd = tool('visual_regression.js', ['--baseline', path.join(dir, 'base'), '--current', path.join(dir, 'cur'), '--update']);
  assert.equal(upd.json.updated, 12);
});

test('capture: console and page errors are reported as findings', opts, () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uiux-'));
  fs.writeFileSync(path.join(dir, 'e.html'), '<!doctype html><html lang="en"><title>e</title><body><img src="missing.png" alt="x"><script>console.error("boom");undefinedFn()</script></body></html>');
  const r = tool('capture_screenshots.js', [path.join(dir, 'e.html'), '--viewports', '800', '--out-dir', path.join(dir, 's'), '--fail-on', 'major'], { cwd: dir });
  assert.equal(r.code, 1);
  for (const id of ['console-error', 'page-error', 'failed-request']) assert.ok(ids(r.json).has(id), id);
});
