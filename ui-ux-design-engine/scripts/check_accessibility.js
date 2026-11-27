#!/usr/bin/env node
'use strict';
/**
 * Automated accessibility audit of the rendered page with axe-core (open source, MPL-2.0),
 * across viewports and colour schemes.
 *
 * Reports axe "violations" as findings (impact critical->critical, serious->major,
 * moderate->minor, minor->info), lists "incomplete" results that need human review, and
 * always returns the list of WCAG 2.2 requirements that automation cannot verify.
 *
 * IMPORTANT: passing this check does NOT mean the interface conforms to WCAG 2.2 AA.
 * Automated rules cover only part of WCAG; keyboard, screen-reader, cognitive and
 * content-meaning checks are manual (assets/checklists/accessibility-manual.md).
 */
const fs = require('node:fs');
const B = require('./lib/browser');

const spec = {
  name: 'check_accessibility.js',
  summary: 'axe-core WCAG 2.2 A/AA automated audit with impact-mapped findings',
  usage: [
    'node scripts/check_accessibility.js http://localhost:3000',
    'node scripts/check_accessibility.js ./index.html --viewports 375,1280 --color-schemes light,dark --json',
    'node scripts/check_accessibility.js http://localhost:3000/form --include "#signup" --fail-on minor',
  ],
  options: {
    viewports: { type: 'string', default: '375,1280', desc: 'comma list of widths or WxH' },
    'color-schemes': { type: 'string', default: 'light', desc: 'comma list of light,dark' },
    direction: { type: 'string', default: 'native', desc: 'native, ltr or rtl' },
    tags: { type: 'string', default: 'wcag2a,wcag2aa,wcag21a,wcag21aa,wcag22aa', desc: 'axe rule tags to run' },
    'best-practice': { type: 'boolean', desc: 'also run axe best-practice rules (reported, not WCAG failures)' },
    include: { type: 'string', desc: 'CSS selector to limit the audit to' },
    exclude: { type: 'string', desc: 'CSS selector to exclude (e.g. third-party widgets)' },
    'wait-for': { type: 'string', desc: 'selector to wait for' },
    delay: { type: 'string', default: '0', desc: 'extra ms after load' },
    'browser-path': { type: 'string', desc: 'Chrome/Chromium executable (or env UIUX_BROWSER_PATH)' },
    'fail-on': { type: 'string', default: 'major', desc: 'critical | major | minor | info | none' },
  },
};

const IMPACT = { critical: 'critical', serious: 'major', moderate: 'minor', minor: 'info' };
const MANUAL = [
  { sc: '1.1.1', what: 'Alt text is accurate and meaningful in context (axe only checks presence)' },
  { sc: '1.3.1 / 1.3.2', what: 'Reading order and relationships make sense when linearised' },
  { sc: '1.4.1', what: 'Colour is not the only means of conveying information (charts, status, links)' },
  { sc: '1.4.4 / 1.4.10', what: '200% zoom and 320px reflow without loss (run check_responsive.js and zoom manually)' },
  { sc: '1.4.11', what: 'Non-text contrast of icons, focus rings, input borders and chart marks' },
  { sc: '1.4.12', what: 'Text-spacing override does not break layout' },
  { sc: '1.4.13', what: 'Hover/focus content is dismissible, hoverable and persistent' },
  { sc: '2.1.1 / 2.1.2', what: 'Every function works by keyboard; no keyboard traps (run check_interactions.js, then test by hand)' },
  { sc: '2.4.3 / 2.4.7', what: 'Focus order is logical and focus is always visible' },
  { sc: '2.4.11', what: 'Focused element is not hidden by sticky headers, cookie bars or chat widgets' },
  { sc: '2.5.3', what: 'Visible labels are contained in accessible names (voice control)' },
  { sc: '2.5.7', what: 'Dragging operations have a single-pointer alternative' },
  { sc: '3.2.6', what: 'Help mechanisms appear in a consistent location' },
  { sc: '3.3.1 / 3.3.3', what: 'Errors are identified in text and suggestions are given' },
  { sc: '3.3.7', what: 'Previously entered information is not requested again (redundant entry)' },
  { sc: '3.3.8', what: 'Authentication does not rely on cognitive function tests' },
  { sc: '4.1.2 / 4.1.3', what: 'Custom widgets expose correct name/role/state; status messages are announced (screen reader test)' },
];

async function main() {
  const { values, positionals } = B.cli(spec);
  let axePath;
  try { axePath = require.resolve('axe-core/axe.min.js'); } catch (_) {
    B.fail('axe-core is not installed. Run `npm install` in the skill directory.', B.EXIT.ENV);
  }
  const axeSource = fs.readFileSync(axePath, 'utf8');
  const axeVersion = require('axe-core/package.json').version;
  const target = await B.resolveTarget(positionals[0]);
  const viewports = B.parseViewports(values.viewports);
  const schemes = values['color-schemes'].split(',').map((s) => s.trim()).filter(Boolean);
  const tags = values.tags.split(',').map((t) => t.trim()).filter(Boolean);
  if (values['best-practice']) tags.push('best-practice');
  const browser = await B.launch({ browserPath: values['browser-path'] });
  const byRule = new Map();
  const review = new Map();
  const runs = [];
  try {
    for (const vp of viewports) {
      for (const scheme of schemes) {
        const { context, page } = await B.newPage(browser, { viewport: vp, colorScheme: scheme });
        await B.settle(page, target.url, { waitFor: values['wait-for'], delay: values.delay });
        await B.freezeAnimations(page);
        if (values.direction !== 'native') await B.setDirection(page, values.direction);
        await page.addScriptTag({ content: axeSource });
        const res = await page.evaluate(async ([t, inc, exc]) => {
          const ctx = inc || exc ? { ...(inc ? { include: [inc] } : {}), ...(exc ? { exclude: [exc] } : {}) } : document;
          // eslint-disable-next-line no-undef
          const r = await axe.run(ctx, { runOnly: { type: 'tag', values: t }, resultTypes: ['violations', 'incomplete'] });
          const slim = (arr) => arr.map((v) => ({ id: v.id, impact: v.impact, help: v.help, helpUrl: v.helpUrl, tags: v.tags,
            description: v.description,
            nodes: v.nodes.map((n) => ({ target: n.target.join(' '), html: n.html.slice(0, 200), summary: (n.failureSummary || '').slice(0, 300) })) }));
          return { violations: slim(r.violations), incomplete: slim(r.incomplete), passes: r.passes.length };
        }, [tags, values.include || null, values.exclude || null]);
        const label = `${vp.label}/${scheme}`;
        runs.push({ viewport: vp.label, colorScheme: scheme, violations: res.violations.length, incomplete: res.incomplete.length, passes: res.passes });
        for (const v of res.violations) {
          const key = v.id;
          const prev = byRule.get(key) || { ...v, nodes: [], contexts: new Set() };
          for (const n of v.nodes) if (!prev.nodes.some((p) => p.target === n.target)) prev.nodes.push(n);
          prev.contexts.add(label);
          byRule.set(key, prev);
        }
        for (const v of res.incomplete) {
          const prev = review.get(v.id) || { id: v.id, help: v.help, helpUrl: v.helpUrl, nodes: 0, contexts: new Set() };
          prev.nodes += v.nodes.length; prev.contexts.add(label);
          review.set(v.id, prev);
        }
        await context.close();
      }
    }
  } finally {
    await browser.close();
    await target.close();
  }
  const findings = [...byRule.values()].map((v) => {
    const wcag = v.tags.filter((t) => /^wcag\d{3,4}$/.test(t)).map((t) => { const s = t.slice(4); return `${s[0]}.${s[1]}.${s.slice(2)}`; }).join(', ');
    const bp = v.tags.includes('best-practice') && !wcag;
    return { id: `axe:${v.id}`, severity: bp ? 'info' : (IMPACT[v.impact] || 'minor'), impact: v.impact, title: v.help,
      message: `${v.description} Seen in: ${[...v.contexts].join(', ')}.`, ...(wcag ? { wcag } : {}), helpUrl: v.helpUrl,
      count: v.nodes.length, evidence: v.nodes.slice(0, 10).map((n) => ({ selector: n.target, detail: n.summary.replace(/\s+/g, ' '), html: n.html })),
      recommendation: `See ${v.helpUrl}` };
  });
  const needsReview = [...review.values()].map((r) => ({ id: r.id, help: r.help, helpUrl: r.helpUrl, nodes: r.nodes, contexts: [...r.contexts] }));
  const result = { tool: 'check_accessibility', engine: `axe-core ${axeVersion}`, target: positionals[0], tags, runs, findings,
    needsReview, manualChecks: MANUAL, summary: B.countBySeverity(findings),
    limitations: 'Automated rules detect only a portion of WCAG failures. A clean result is not WCAG 2.2 AA conformance; '
      + 'complete the manual checks (keyboard, screen reader, zoom/reflow, content meaning) before claiming accessibility.' };
  B.emit(result, values, (r) => [
    `Accessibility (${r.engine}, tags ${r.tags.join(',')}):`,
    ...r.runs.map((x) => `  ${x.viewport}/${x.colorScheme}: ${x.violations} violation rule(s), ${x.incomplete} need review, ${x.passes} rules passed`),
    '', B.humanFindings(r.findings, 4), '',
    r.needsReview.length ? `Needs manual review (axe incomplete): ${r.needsReview.map((n) => n.id).join(', ')}` : 'No incomplete results.',
    `Summary: ${r.summary.critical} critical, ${r.summary.major} major, ${r.summary.minor} minor, ${r.summary.info} info`,
    '', r.limitations,
  ].join('\n'));
  return B.exitFor(findings, values['fail-on']);
}

B.run(main);
