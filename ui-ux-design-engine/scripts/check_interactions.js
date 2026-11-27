#!/usr/bin/env node
'use strict';
/**
 * Interaction checks on the rendered page: keyboard focus walk, visible focus indicators,
 * focus obscured by sticky UI, pointer-only controls, hover feedback, runtime errors,
 * same-origin link/anchor integrity, and optional scripted scenarios (including a modal
 * dialog check: focus moves in, Tab stays in, Escape closes, focus returns).
 *
 * Scenario file (JSON array of steps):
 *   [{"action": "click", "selector": "#open-cart"},
 *    {"action": "expectVisible", "selector": "[role=dialog]"},
 *    {"action": "checkDialog", "selector": "#open-cart"},
 *    {"action": "fill", "selector": "#email", "value": "a@b.co"},
 *    {"action": "press", "key": "Enter"},
 *    {"action": "expectText", "selector": ".toast", "text": "Saved"},
 *    {"action": "goto", "path": "/settings"}, {"action": "hover", "selector": "nav a"},
 *    {"action": "waitFor", "selector": ".loaded"}, {"action": "wait", "ms": 300},
 *    {"action": "expectHidden", "selector": ".spinner"}, {"action": "screenshot", "name": "after-save"}]
 */
const fs = require('node:fs');
const path = require('node:path');
const B = require('./lib/browser');

const spec = {
  name: 'check_interactions.js',
  summary: 'keyboard focus walk, focus visibility, pointer-only controls, hover feedback, links and scenarios',
  usage: [
    'node scripts/check_interactions.js http://localhost:3000',
    'node scripts/check_interactions.js ./index.html --scenario flows/cart.json --out-dir shots/flows',
    'node scripts/check_interactions.js http://localhost:3000 --check-links --max-links 40 --json --out interactions.json',
  ],
  options: {
    viewport: { type: 'string', default: '1280', desc: 'viewport width or WxH' },
    'max-tabs': { type: 'string', default: '80', desc: 'maximum Tab presses in the focus walk' },
    scenario: { type: 'string', desc: 'JSON file with scripted interaction steps' },
    'check-links': { type: 'boolean', desc: 'request same-origin links and verify in-page anchors' },
    'max-links': { type: 'string', default: '25', desc: 'maximum links to request' },
    'hover-sample': { type: 'string', default: '20', desc: 'controls to hover-test' },
    'out-dir': { type: 'string', default: 'screenshots/interactions', desc: 'scenario screenshot directory' },
    'wait-for': { type: 'string', desc: 'selector to wait for' },
    'browser-path': { type: 'string', desc: 'Chrome/Chromium executable (or env UIUX_BROWSER_PATH)' },
    'fail-on': { type: 'string', default: 'major', desc: 'critical | major | minor | info | none' },
  },
};

/* eslint-disable no-undef */
const SNAP = `(() => {
  const props = ['outlineStyle','outlineWidth','outlineColor','boxShadow','borderTopColor','borderBottomColor','borderTopWidth','backgroundColor','color','textDecorationLine','transform','opacity'];
  const pseudo = ['boxShadow','backgroundColor','opacity','transform','borderBottomColor','outlineStyle','content'];
  window.__uiuxSnap = (el) => {
    const cs = getComputedStyle(el); const o = {};
    for (const p of props) o[p] = cs[p];
    for (const ps of ['::before','::after']) { const c = getComputedStyle(el, ps); for (const p of pseudo) o[ps + p] = c[p]; }
    if (el.parentElement) { const pc = getComputedStyle(el.parentElement); o.parentShadow = pc.boxShadow; o.parentOutline = pc.outlineStyle + pc.outlineWidth; o.parentBg = pc.backgroundColor; }
    return o;
  };
  window.__uiuxDiff = (a, b) => Object.keys(a).filter((k) => a[k] !== b[k]);
})()`;

function prepare() {
  const U = window.__uiux;
  const tabbables = [...document.querySelectorAll(U.INTERACTIVE)].filter((el) => {
    if (el.disabled || el.closest('[inert]')) return false;
    const ti = el.getAttribute('tabindex');
    if (ti !== null && Number(ti) < 0) return false;
    return U.visible(el);
  });
  window.__uiuxBase = new Map();
  tabbables.forEach((el, i) => { el.setAttribute('data-uiux-idx', String(i)); window.__uiuxBase.set(el, window.__uiuxSnap(el)); });
  // pointer-only controls
  const native = 'a[href],button,input,select,textarea,summary,label,option,[tabindex],[contenteditable]';
  const pointerOnly = [];
  for (const el of document.body.querySelectorAll('div,span,li,img,svg,i,p,td,tr,section,article,figure,h1,h2,h3,h4')) {
    if (!U.visible(el) || el.closest(native) || el.matches(native)) continue;
    const cs = getComputedStyle(el);
    const parentPointer = el.parentElement && getComputedStyle(el.parentElement).cursor === 'pointer';
    // @ts-ignore DOM narrowing inside page.evaluate
    if ((cs.cursor === 'pointer' && !parentPointer) || el.onclick || el.hasAttribute('onclick')) {
      // @ts-ignore DOM narrowing inside page.evaluate
      if (!el.hasAttribute('role') || el.getAttribute('tabindex') === null) pointerOnly.push({ selector: U.selector(el), detail: `<${el.localName}> cursor:${cs.cursor}${el.onclick || el.hasAttribute('onclick') ? ' onclick' : ''} "${U.text(el).slice(0, 30)}"` });
    }
  }
  const navLinks = document.querySelectorAll('header a[href], nav a[href]').length;
  const first = tabbables[0];
  const skip = first && first.tagName === 'A' && /^#/.test(first.getAttribute('href') || '') ;
  return { tabbable: tabbables.length, pointerOnly: pointerOnly.slice(0, 40), pointerOnlyCount: pointerOnly.length, navLinks, hasSkipLink: !!skip,
    hasMain: !!document.querySelector('main, [role=main]') };
}

function inspectFocus() {
  const U = window.__uiux;
  const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return { body: true };
  const r = el.getBoundingClientRect();
  const base = window.__uiuxBase && window.__uiuxBase.get(el);
  const now = window.__uiuxSnap(el);
  const changed = base ? window.__uiuxDiff(base, now) : ['unknown-baseline'];
  const visibleOutline = now.outlineStyle !== 'none' && parseFloat(now.outlineWidth) > 0;
  const shadow = now.boxShadow !== 'none';
  const vis = U.visible(el) && r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight;
  // focus obscured: sample points inside the element
  let covered = 0; const pts = [[0.5, 0.5], [0.15, 0.2], [0.85, 0.2], [0.15, 0.8], [0.85, 0.8]];
  let coveredBy = null;
  for (const [fx, fy] of pts) {
    const x = r.left + r.width * fx; const y = r.top + r.height * fy;
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
    const top = document.elementFromPoint(x, y);
    if (top && top !== el && !el.contains(top) && !top.contains(el)) {
      let n = top; let layered = false;
      while (n && n !== document.body) { const p = getComputedStyle(n).position; if (p === 'fixed' || p === 'sticky') { layered = true; break; } n = n.parentElement; }
      if (layered) { covered++; coveredBy = U.selector(n); }
    }
  }
  const dialog = !!document.querySelector('dialog[open], [role=dialog][aria-modal=true], [role=alertdialog]');
  // @ts-ignore DOM narrowing inside page.evaluate
  return { selector: U.selector(el), idx: el.getAttribute('data-uiux-idx'), tag: el.localName, type: el.type || '', y: r.top + scrollY, x: r.left, w: r.width,
    rtl: getComputedStyle(el).direction === 'rtl',
    visible: vis, changed, indicator: changed.length > 0 || visibleOutline || shadow, covered, coveredBy, inDialog: dialog,
    label: (U.text(el) || el.getAttribute('aria-label') || el.getAttribute('name') || '').slice(0, 40) };
}
/* eslint-enable no-undef */

async function focusWalk(page, maxTabs, findings, vp) {
  const info = await page.evaluate(prepare);
  const seq = [];
  const noIndicator = []; const hidden = []; const obscured = []; const partial = [];
  let stuck = 0; let last = null; let trap = null;
  const n = Math.min(maxTabs, info.tabbable + 5);
  // @ts-ignore DOM narrowing inside page.evaluate
  await page.evaluate(() => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); window.scrollTo(0, 0); });
  for (let i = 0; i < n; i++) {
    await page.keyboard.press('Tab');
    await page.waitForTimeout(15);
    const f = await page.evaluate(inspectFocus);
    if (f.body) { if (seq.length) break; continue; }
    // date/time inputs move between internal segments with Tab, so allow more repeats there
    const limit = /^(date|time|datetime-local|month|week)$/.test(f.type || '') ? 7 : 3;
    if (last && f.selector === last.selector) { stuck++; if (stuck >= limit) { trap = f; break; } continue; } else stuck = 0;
    if (seq.length && seq[0].selector === f.selector && !f.inDialog && new Set(seq.map((s) => s.selector)).size < info.tabbable * 0.8) {
      trap = { ...f, loop: true }; break;
    }
    seq.push(f); last = f;
    if (!f.visible) hidden.push({ selector: f.selector, detail: `<${f.tag}> "${f.label}" receives focus while not visible` });
    else if (!f.indicator) noIndicator.push({ selector: f.selector, detail: `<${f.tag}> "${f.label}": no style change on focus` });
    if (f.covered >= 4) obscured.push({ selector: f.selector, detail: `fully covered by ${f.coveredBy}` });
    else if (f.covered > 0) partial.push({ selector: f.selector, detail: `partly covered by ${f.coveredBy}` });
  }
  let jumps = 0; const jumpEv = [];
  for (let i = 1; i < seq.length; i++) {
    const a = seq[i - 1]; const b = seq[i];
    // moving up into the next column (to the right in LTR, left in RTL) is normal multi-column reading order
    const nextColumn = b.rtl ? b.x + b.w < a.x + 4 : b.x > a.x + a.w - 4;
    if (b.y < a.y - 250 && !nextColumn && i < seq.length - 1) { jumps++; jumpEv.push({ selector: seq[i].selector, detail: `focus jumps up ${Math.round(seq[i - 1].y - seq[i].y)}px from ${seq[i - 1].selector}` }); }
  }
  const add = (id, severity, title, message, recommendation, wcag, evidence) => {
    if (evidence.length) findings.push({ id, severity, title, message, recommendation, wcag, viewport: vp, count: evidence.length, evidence: evidence.slice(0, 12) });
  };
  add('no-focus-indicator', 'major', 'No visible focus indicator', 'Focused elements show no visual change.',
    'Add :focus-visible styles (outline 2px+ with >= 3:1 contrast, offset 2px).', '2.4.7', noIndicator);
  add('focus-on-hidden', 'major', 'Focus lands on hidden elements', 'Keyboard focus moves to elements that are invisible or off-screen (e.g. closed menus).',
    'Use display:none, the hidden attribute or inert for collapsed UI; do not just move it off-screen.', '2.4.7, 2.4.3', hidden);
  add('focus-obscured', 'major', 'Focused element hidden by sticky/fixed UI', 'Sticky headers, banners or chat widgets cover the focused element.',
    'Add scroll-padding-top equal to sticky header height; keep overlays from covering focus.', '2.4.11', obscured);
  add('focus-partly-obscured', 'minor', 'Focused element partly covered', 'Part of the focused element is covered by fixed/sticky content.',
    'Increase scroll-padding / scroll-margin; WCAG 2.4.12 (AAA) requires no part be hidden.', '2.4.12', partial);
  add('focus-order-jump', 'minor', 'Focus order jumps backwards', 'Focus moves up the page unexpectedly, suggesting DOM order differs from visual order.',
    'Align DOM order with visual order; avoid CSS order/positive tabindex for reordering.', '2.4.3', jumpEv);
  if (trap) findings.push({ id: trap.loop ? 'focus-loop' : 'keyboard-trap', severity: trap.loop ? 'major' : 'critical',
    title: trap.loop ? 'Focus cycles through a subset of the page' : 'Keyboard trap', viewport: vp, count: 1,
    message: trap.loop ? 'Tab returns to the start before reaching most focusable elements, outside any modal dialog.' : 'Focus cannot leave this element with Tab.',
    recommendation: 'Only trap focus inside open modal dialogs; release it on close.', wcag: '2.1.2', evidence: [{ selector: trap.selector }] });
  if (info.pointerOnlyCount) findings.push({ id: 'pointer-only-control', severity: 'major', title: 'Pointer-only controls', viewport: vp,
    message: `${info.pointerOnlyCount} element(s) look clickable (cursor:pointer / onclick) but are not keyboard-focusable controls.`,
    recommendation: 'Use <button> / <a href>; or add role, tabindex="0" and key handlers.', wcag: '2.1.1, 4.1.2', count: info.pointerOnlyCount, evidence: info.pointerOnly.slice(0, 12) });
  if (info.navLinks > 6 && !info.hasSkipLink && !info.hasMain) findings.push({ id: 'no-bypass', severity: 'minor', title: 'No skip link or main landmark', viewport: vp,
    message: `${info.navLinks} navigation links precede content without a skip link or <main> landmark.`, recommendation: 'Add a "Skip to content" link and a <main> landmark.', wcag: '2.4.1', count: 1, evidence: [{ selector: 'nav' }] });
  return { tabbable: info.tabbable, visited: seq.length, sequence: seq.slice(0, 60).map((s) => s.selector) };
}

async function hoverCheck(page, sample, findings, vp) {
  const handles = await page.$$('button, a[href], [role=button], summary');
  const none = [];
  let tested = 0;
  for (const h of handles) {
    if (tested >= sample) break;
    const ok = await h.evaluate((el) => {
      const U = window.__uiux;
      if (!U.visible(el)) return false;
      const cs = getComputedStyle(el);
      if (el.tagName === 'A' && cs.display === 'inline' && el.parentElement && U.text(el.parentElement).length > U.text(el).length + 15) return false;
      return true;
    });
    if (!ok) continue;
    tested++;
    try {
      await page.mouse.move(0, 0);
      const before = await h.evaluate((el) => window.__uiuxSnap(el));
      await h.hover({ timeout: 1500 });
      await page.waitForTimeout(30);
      const after = await h.evaluate((el) => window.__uiuxSnap(el));
      const changed = Object.keys(before).filter((k) => before[k] !== after[k]);
      const cursor = await h.evaluate((el) => getComputedStyle(el).cursor);
      if (!changed.length) none.push({ selector: await h.evaluate((el) => window.__uiux.selector(el)), detail: `cursor:${cursor}` });
    } catch (_) { /* element not hoverable at this size */ }
  }
  if (none.length) findings.push({ id: 'no-hover-feedback', severity: 'info', title: 'No hover feedback', viewport: vp,
    message: `${none.length}/${tested} sampled controls do not change on hover.`, recommendation: 'Give controls a hover state (background, underline, colour) distinct from focus and pressed states.',
    count: none.length, evidence: none.slice(0, 10) });
  return tested;
}

async function checkDialog(page, trigger, record) {
  const res = [];
  await page.click(trigger);
  await page.waitForTimeout(350);
  const st = await page.evaluate(() => {
    const d = [...document.querySelectorAll('dialog[open], [role=dialog], [role=alertdialog]')].find((x) => window.__uiux.visible(x));
    if (!d) return { found: false };
    return { found: true, sel: window.__uiux.selector(d), inside: d.contains(document.activeElement), modal: d.matches('dialog[open]') || d.getAttribute('aria-modal') === 'true',
      named: !!(d.getAttribute('aria-label') || d.getAttribute('aria-labelledby')) };
  });
  if (!st.found) { res.push(['dialog-not-found', 'major', `No visible dialog after clicking ${trigger}`]); return record(res); }
  if (!st.inside) res.push(['dialog-focus-not-moved', 'major', 'Focus did not move into the dialog when it opened (2.4.3)']);
  if (!st.modal) res.push(['dialog-not-modal', 'minor', 'Dialog lacks aria-modal="true" / native modal semantics']);
  if (!st.named) res.push(['dialog-unnamed', 'minor', 'Dialog has no accessible name (aria-labelledby the heading)']);
  let escaped = 0;
  for (let i = 0; i < 12; i++) {
    await page.keyboard.press('Tab');
    // focus moving to the browser UI (activeElement = body) is allowed; landing on page content behind the modal is not
    const inside = await page.evaluate((s) => { const d = document.querySelector(s); const a = document.activeElement;
      return !d || !a || a === document.body || a === document.documentElement || d.contains(a); }, st.sel);
    if (!inside) escaped++;
  }
  if (escaped && st.modal) res.push(['dialog-focus-escapes', 'major', `Focus left the modal dialog ${escaped} time(s) while it was open (2.4.3)`]);
  await page.keyboard.press('Escape');
  await page.waitForTimeout(350);
  const after = await page.evaluate(([s, trig]) => {
    const d = document.querySelector(s);
    const open = d && window.__uiux.visible(d);
    const t = document.querySelector(trig);
    return { open: !!open, returned: !!t && (document.activeElement === t || t.contains(document.activeElement)) };
  }, [st.sel, trigger]);
  if (after.open) res.push(['dialog-no-escape', 'major', 'Escape does not close the dialog (2.1.2)']);
  else if (!after.returned) res.push(['dialog-focus-not-restored', 'major', 'Focus did not return to the trigger after closing (2.4.3)']);
  return record(res);
}

async function runScenario(page, steps, base, outDir, findings, shots) {
  for (const [i, s] of steps.entries()) {
    const where = `step ${i + 1} (${s.action}${s.selector ? ' ' + s.selector : ''})`;
    const failStep = (msg) => findings.push({ id: 'scenario-step-failed', severity: 'major', title: 'Scenario step failed', message: `${where}: ${msg}`,
      count: 1, evidence: [{ selector: s.selector || s.path || '' }], recommendation: 'Fix the interaction or update the scenario.' });
    try {
      switch (s.action) {
        case 'goto': await B.settle(page, new URL(s.path || '/', base + '/').href); break;
        case 'click': await page.click(s.selector, { timeout: 5000 }); break;
        case 'fill': await page.fill(s.selector, String(s.value ?? ''), { timeout: 5000 }); break;
        case 'press': await page.keyboard.press(s.key); break;
        case 'hover': await page.hover(s.selector, { timeout: 5000 }); break;
        case 'wait': await page.waitForTimeout(Number(s.ms || 250)); break;
        case 'waitFor': await page.waitForSelector(s.selector, { timeout: Number(s.timeout || 5000) }); break;
        case 'expectVisible': if (!(await page.isVisible(s.selector))) failStep('expected visible'); break;
        case 'expectHidden': if (await page.isVisible(s.selector)) failStep('expected hidden'); break;
        case 'expectText': {
          const t = await page.textContent(s.selector, { timeout: 5000 });
          if (!t || !t.includes(s.text)) failStep(`expected text "${s.text}", got "${(t || '').slice(0, 60)}"`);
          break;
        }
        case 'expectFocusInside': {
          const ok = await page.evaluate((sel) => { const c = document.querySelector(sel); return !!c && c.contains(document.activeElement); }, s.selector);
          if (!ok) failStep('focus is not inside the element');
          break;
        }
        case 'screenshot': {
          fs.mkdirSync(outDir, { recursive: true });
          const f = path.join(outDir, `${B.slug(s.name || 'step-' + (i + 1))}.png`);
          await page.screenshot({ path: f, fullPage: !!s.fullPage });
          shots.push({ file: f, step: i + 1 });
          break;
        }
        case 'checkDialog':
          await checkDialog(page, s.selector, (items) => {
            for (const [id, severity, msg] of items) findings.push({ id, severity, title: 'Dialog behaviour', message: `${where}: ${msg}`, wcag: '2.1.2, 2.4.3', count: 1, evidence: [{ selector: s.selector }],
              recommendation: 'Use <dialog> with showModal() or a vetted dialog pattern (focus in, trap, Escape, restore).' });
          });
          break;
        default: failStep(`unknown action "${s.action}"`);
      }
    } catch (err) { failStep(String(err.message).split('\n')[0]); }
  }
}

async function main() {
  const { values, positionals } = B.cli(spec);
  const target = await B.resolveTarget(positionals[0]);
  const [vp] = B.parseViewports(values.viewport);
  let steps = null;
  if (values.scenario) {
    try { steps = JSON.parse(fs.readFileSync(values.scenario, 'utf8')); } catch (e) { B.fail(`cannot read scenario: ${e.message}`); }
    if (!Array.isArray(steps)) B.fail('scenario must be a JSON array of steps');
  }
  const browser = await B.launch({ browserPath: values['browser-path'] });
  const findings = [];
  const shots = [];
  let walk; let hovered = 0; let links = null; let diag;
  try {
    const { context, page, diagnostics } = await B.newPage(browser, { viewport: vp });
    diag = diagnostics;
    await B.settle(page, target.url, { waitFor: values['wait-for'] });
    await B.freezeAnimations(page);
    await page.evaluate(SNAP);
    walk = await focusWalk(page, Number(values['max-tabs']) || 80, findings, vp.label);
    hovered = await hoverCheck(page, Number(values['hover-sample']) || 20, findings, vp.label);
    if (values['check-links']) {
      const hrefs = await page.evaluate((origin) => {
        const out = { pages: new Set(), anchors: [] };
        for (const a of document.querySelectorAll('a[href]')) {
          const raw = a.getAttribute('href');
          if (/^(mailto|tel|javascript):/i.test(raw)) continue;
          if (raw.startsWith('#') && raw.length > 1) { if (!document.getElementById(decodeURIComponent(raw.slice(1)))) out.anchors.push(raw); continue; }
          // @ts-ignore DOM narrowing inside page.evaluate
          const u = new URL(a.href, location.href);
          if (u.origin === origin) { u.hash = ''; out.pages.add(u.href); }
        }
        return { pages: [...out.pages], anchors: [...new Set(out.anchors)] };
      }, target.baseUrl);
      const broken = [];
      for (const href of hrefs.pages.slice(0, Number(values['max-links']) || 25)) {
        try { const r = await page.request.get(href, { timeout: 10000 }); if (r.status() >= 400) broken.push({ url: href, detail: `HTTP ${r.status()}` }); } catch (e) { broken.push({ url: href, detail: String(e.message).split('\n')[0] }); }
      }
      links = { checked: Math.min(hrefs.pages.length, Number(values['max-links']) || 25), broken: broken.length, brokenAnchors: hrefs.anchors.length };
      if (broken.length) findings.push({ id: 'broken-link', severity: 'major', title: 'Broken same-origin links', message: `${broken.length} link(s) return errors.`, count: broken.length, evidence: broken.slice(0, 12), recommendation: 'Fix or remove dead links.' });
      if (hrefs.anchors.length) findings.push({ id: 'broken-anchor', severity: 'minor', title: 'In-page anchors without targets', message: `${hrefs.anchors.length} #fragment link(s) point to missing ids.`, count: hrefs.anchors.length, evidence: hrefs.anchors.slice(0, 12).map((a) => ({ selector: `a[href="${a}"]` })), recommendation: 'Add matching ids or correct the hrefs.' });
    }
    if (steps) {
      await B.settle(page, target.url, { waitFor: values['wait-for'] });
      await B.freezeAnimations(page);
      await page.evaluate(SNAP);
      await runScenario(page, steps, target.baseUrl, values['out-dir'], findings, shots);
    }
    await context.close();
  } finally {
    await browser.close();
    await target.close();
  }
  const errs = [...diag.pageErrors, ...diag.consoleErrors];
  if (errs.length) findings.push({ id: 'runtime-errors', severity: 'major', title: 'Runtime errors during interaction', message: `${errs.length} console/page error(s).`,
    count: errs.length, evidence: errs.slice(0, 8).map((e) => ({ detail: e.text })), recommendation: 'Fix errors; they often break handlers silently.' });
  const result = { tool: 'check_interactions', target: positionals[0], viewport: vp.label, focusWalk: walk, hoverTested: hovered, links,
    scenarioSteps: steps ? steps.length : 0, screenshots: shots, findings, summary: B.countBySeverity(findings),
    note: 'Automated keyboard walk approximates real use. Complete primary tasks by keyboard and with a screen reader before sign-off.' };
  B.emit(result, values, (r) => [
    `Interaction check @ ${r.viewport}: ${r.focusWalk.visited}/${r.focusWalk.tabbable} tabbable elements visited, ${r.hoverTested} hover-tested`
      + (r.links ? `, ${r.links.checked} links checked` : '') + (r.scenarioSteps ? `, ${r.scenarioSteps} scenario steps` : ''),
    '', B.humanFindings(r.findings, 4), '',
    `Summary: ${r.summary.critical} critical, ${r.summary.major} major, ${r.summary.minor} minor, ${r.summary.info} info`, r.note,
  ].join('\n'));
  return B.exitFor(findings, values['fail-on']);
}

B.run(main);
