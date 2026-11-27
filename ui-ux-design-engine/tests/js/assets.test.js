'use strict';
/**
 * Regression tests for the shipped reference assets: the component library and layout templates
 * must stay free of critical/major findings in the skill's own rendered checks, and the component
 * behaviour scenario must pass. Skipped (with reason) when no Chromium can be launched.
 */
const test = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..');
const ASSETS = path.join(ROOT, 'assets');
const env = { UIUX_SERVE_ROOT: ASSETS };
const PAGES = ['component-library/index.html', 'layout-templates/landing.html', 'layout-templates/dashboard.html',
  'layout-templates/article.html', 'layout-templates/checkout-fa.html'];

function tool(name, args) {
  const r = spawnSync(process.execPath, [path.join(ROOT, 'scripts', name), ...args, '--json'],
    { encoding: 'utf8', cwd: os.tmpdir(), timeout: 240000, env: { ...process.env, ...env } });
  let json = null;
  try { json = JSON.parse(r.stdout); } catch (_) { /* not json */ }
  return { code: r.status, json, stderr: r.stderr };
}
const probe = (() => {
  try { require.resolve('playwright', { paths: [ROOT] }); require.resolve('axe-core', { paths: [ROOT] }); } catch (e) { return 'npm dependencies missing'; }
  const r = spawnSync(process.execPath, ['-e', `require(${JSON.stringify(path.join(ROOT, 'scripts', 'lib', 'browser.js'))}).launch().then(b=>b.close())`],
    { encoding: 'utf8', timeout: 60000 });
  return r.status === 0 ? null : 'no launchable Chromium';
})();
const opts = probe ? { skip: probe } : {};
const blocking = (res) => res.findings.filter((f) => ['critical', 'major', 'minor'].includes(f.severity));

for (const page of PAGES) {
  const file = path.join(ASSETS, page);
  test(`assets: ${page} has no accessibility findings (light + dark)`, opts, () => {
    const r = tool('check_accessibility.js', [file, '--color-schemes', 'light,dark', '--viewports', '375,1280']);
    assert.equal(r.code, 0, r.stderr);
    assert.deepEqual(blocking(r.json).map((f) => f.id), []);
  });
  test(`assets: ${page} has no responsive findings at gate viewports`, opts, () => {
    const r = tool('check_responsive.js', [file]);
    assert.equal(r.code, 0, r.stderr);
    assert.deepEqual(blocking(r.json).map((f) => `${f.id}@${f.viewport}`), []);
  });
}

test('assets: Persian checkout passes RTL checks', opts, () => {
  const r = tool('check_rtl.js', [path.join(ASSETS, 'layout-templates/checkout-fa.html')]);
  assert.equal(r.code, 0, r.stderr);
  assert.deepEqual(blocking(r.json).map((f) => f.id), []);
});

test('assets: component library mirrors cleanly when forced RTL', opts, () => {
  const r = tool('check_rtl.js', [path.join(ASSETS, 'component-library/index.html'), '--force-rtl', '--lang', 'ar', '--compare']);
  assert.equal(r.code, 0, r.stderr);
  assert.deepEqual(blocking(r.json).map((f) => f.id), []);
});

test('assets: component behaviour scenario (dialog focus, form errors, toast) passes', opts, () => {
  const out = fs.mkdtempSync(path.join(os.tmpdir(), 'uiux-scn-'));
  const r = tool('check_interactions.js', [path.join(ASSETS, 'component-library/index.html'),
    '--scenario', path.join(ROOT, 'examples', 'scenario-dialog-and-form.json'), '--out-dir', out]);
  assert.equal(r.code, 0, r.stderr);
  assert.deepEqual(blocking(r.json).map((f) => f.id), []);
  assert.ok(fs.existsSync(path.join(out, 'form-errors.png')) && fs.existsSync(path.join(out, 'saved.png')));
});
