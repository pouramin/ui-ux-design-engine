'use strict';
/**
 * Shared helpers for the Playwright-based tools of ui-ux-design-engine.
 *
 * - CLI parsing with documented options (node:util parseArgs)
 * - Target resolution: http(s) URL, or a local file/directory served by a built-in
 *   loopback-only static server (no external network access is made by the tools)
 * - Chromium launch with clear diagnostics when Playwright or a browser is missing
 * - Viewport presets, page creation with console/page-error collection
 * - In-page helper library (selectors, visibility) injected into pages
 */
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { parseArgs } = require('node:util');

const EXIT = { OK: 0, FINDINGS: 1, USAGE: 2, ENV: 3 };
const SEVERITIES = ['critical', 'major', 'minor', 'info'];
const DEFAULT_VIEWPORTS = [320, 375, 390, 768, 1024, 1280, 1440, 1920];
const KNOWN_HEIGHTS = { 320: 568, 360: 740, 375: 812, 390: 844, 414: 896, 430: 932, 768: 1024, 820: 1180,
  1024: 768, 1280: 800, 1366: 768, 1440: 900, 1536: 864, 1920: 1080, 2560: 1440 };

function fail(msg, code = EXIT.USAGE) {
  process.stderr.write(`error: ${msg}\n`);
  process.exit(code);
}

/**
 * Parse CLI arguments. `spec` = { name, summary, usage, options: {key: {type, short, default, desc, multiple}} }
 * @param {any} spec
 * @param {string[]} [argv]
 * @returns {{ values: Record<string, any>, positionals: string[] }}
 */
function cli(spec, argv = process.argv.slice(2)) {
  /** @type {any} */
  const options = { help: { type: 'boolean', short: 'h' }, json: { type: 'boolean' }, out: { type: 'string' } };
  for (const [k, v] of Object.entries(spec.options || {})) {
    options[k] = { type: v.type, ...(v.short ? { short: v.short } : {}), ...(v.multiple ? { multiple: true } : {}) };
  }
  let parsed;
  try {
    parsed = parseArgs({ args: argv, options, allowPositionals: true, strict: true });
  } catch (err) {
    fail(`${err.message}\nRun with --help for usage.`);
  }
  const values = { ...parsed.values };
  for (const [k, v] of Object.entries(spec.options || {})) {
    if (values[k] === undefined && v.default !== undefined) values[k] = v.default;
  }
  if (values.help) {
    const lines = [`${spec.name} - ${spec.summary}`, '', 'Usage:', ...spec.usage.map((u) => `  ${u}`), '', 'Options:'];
    const all = { ...spec.options, json: { type: 'boolean', desc: 'print machine-readable JSON to stdout' },
      out: { type: 'string', desc: 'also write the JSON result to this file' }, help: { type: 'boolean', desc: 'show this help' } };
    for (const [k, v] of Object.entries(all)) {
      const flag = `--${k}${v.type === 'string' ? ' <value>' : ''}`;
      lines.push(`  ${flag.padEnd(28)} ${v.desc || ''}${v.default !== undefined ? ` (default: ${v.default})` : ''}`);
    }
    if (spec.notes) lines.push('', ...spec.notes);
    lines.push('', 'Exit codes: 0 ok, 1 findings at/above --fail-on, 2 usage error, 3 environment error (browser/deps).');
    process.stdout.write(lines.join('\n') + '\n');
    process.exit(EXIT.OK);
  }
  return { values, positionals: parsed.positionals };
}

const MIME = { '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif',
  '.webp': 'image/webp', '.avif': 'image/avif', '.ico': 'image/x-icon', '.woff': 'font/woff', '.woff2': 'font/woff2',
  '.ttf': 'font/ttf', '.otf': 'font/otf', '.txt': 'text/plain; charset=utf-8', '.map': 'application/json' };

/** Ports Chromium blocks (net/base/port_util.cc, abridged to those an ephemeral port could hit). */
const UNSAFE_PORTS = new Set([1719, 1720, 1723, 2049, 3659, 4045, 4190, 5060, 5061, 6000, 6566, 6665, 6666, 6667,
  6668, 6669, 6679, 6697, 10080, 1, 7, 9, 11, 13, 15, 17, 19, 20, 21, 22, 23, 25, 37, 42, 43, 53, 69, 77, 79, 87, 95,
  101, 102, 103, 104, 109, 110, 111, 113, 115, 117, 119, 123, 135, 137, 139, 143, 161, 179, 389, 427, 465, 512, 513,
  514, 515, 526, 530, 531, 532, 540, 548, 554, 556, 563, 587, 601, 636, 989, 990, 993, 995]);

/** Serve `root` on 127.0.0.1:<random safe port>. Resolves to { origin, close }. */
function serveStatic(root) {
  const base = path.resolve(root);
  const server = http.createServer((req, res) => {
    try {
      const urlPath = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      let file = path.resolve(base, '.' + urlPath);
      if (file !== base && !file.startsWith(base + path.sep)) { res.writeHead(403); res.end('forbidden'); return; }
      if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
      if (!fs.existsSync(file)) { res.writeHead(404, { 'content-type': 'text/plain' }); res.end('not found'); return; }
      res.writeHead(200, { 'content-type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' });
      fs.createReadStream(file).pipe(res);
    } catch (e) { res.writeHead(500); res.end(String(e)); }
  });
  // Chromium refuses to navigate to "unsafe" ports (ERR_UNSAFE_PORT), e.g. 5060/5061, 6000, 6665-6669.
  // An OS-assigned random port can land on one, which made rendered checks fail intermittently.
  // Keep asking the OS for another port until it is not on the list.
  return new Promise((resolve, reject) => {
    let tries = 0;
    server.on('error', reject);
    const attempt = () => {
      server.listen(0, '127.0.0.1', () => {
        const { port } = /** @type {import('node:net').AddressInfo} */ (server.address());
        if (UNSAFE_PORTS.has(port) && tries++ < 50) { server.close(attempt); return; }
        resolve({ origin: `http://127.0.0.1:${port}`, close: () => new Promise((r) => server.close(() => r())) });
      });
    };
    attempt();
  });
}

/** Resolve a URL or local path into { url, baseUrl, close, local }. */
async function resolveTarget(target) {
  if (!target) fail('a target URL or local HTML path is required');
  if (/^https?:\/\//i.test(target)) {
    const u = new URL(target);
    return { url: u.href, baseUrl: u.origin, close: async () => {}, local: false };
  }
  if (/^file:\/\//i.test(target)) target = new URL(target).pathname;
  const abs = path.resolve(target);
  if (!fs.existsSync(abs)) fail(`target not found: ${target}`);
  const isDir = fs.statSync(abs).isDirectory();
  // Serve the file's directory, or UIUX_SERVE_ROOT when assets live above it (e.g. ../fonts).
  const root = process.env.UIUX_SERVE_ROOT ? path.resolve(process.env.UIUX_SERVE_ROOT) : (isDir ? abs : path.dirname(abs));
  if (abs !== root && !abs.startsWith(root + path.sep)) fail(`UIUX_SERVE_ROOT (${root}) must contain the target`);
  const srv = await serveStatic(root);
  const relPath = path.relative(root, isDir ? path.join(abs, 'index.html') : abs).split(path.sep).map(encodeURIComponent).join('/');
  const rel = '/' + relPath;
  return { url: srv.origin + rel, baseUrl: srv.origin, close: srv.close, local: true, root };
}

function loadPlaywright() {
  try {
    return require('playwright');
  } catch (e1) {
    // @ts-ignore optional fallback package, may not be installed
    try { return require('@playwright/test'); } catch (e2) {
      fail('Playwright is not installed. Run `npm install` in the skill directory (installs playwright and axe-core), '
        + 'then `npx playwright install chromium`.', EXIT.ENV);
    }
  }
  return null;
}

async function launch(opts = {}) {
  const pw = loadPlaywright();
  const executablePath = opts.browserPath || process.env.UIUX_BROWSER_PATH || undefined;
  // Bundled Playwright Chromium first, then locally installed Chrome / Edge.
  const attempts = executablePath ? [{ executablePath }] : [{}, { channel: 'chrome' }, { channel: 'msedge' }];
  let lastErr;
  for (const a of attempts) {
    try {
      return await pw.chromium.launch({ headless: true, ...a, args: ['--font-render-hinting=none'] });
    } catch (err) { lastErr = err; }
  }
  fail(`could not launch Chromium: ${String(lastErr && lastErr.message).split('\n')[0]}\n`
    + 'Install a browser with `npx playwright install chromium`, or set UIUX_BROWSER_PATH to a Chrome/Chromium executable.', EXIT.ENV);
  return null;
}

function parseViewports(spec) {
  const list = (spec && String(spec).trim()) ? String(spec).split(',') : DEFAULT_VIEWPORTS.map(String);
  return list.map((raw) => {
    const s = raw.trim();
    const m = /^(\d{2,5})(?:x(\d{2,5}))?$/.exec(s);
    if (!m) fail(`invalid viewport "${s}" (use 375 or 375x812)`);
    const width = Number(m[1]);
    const height = m[2] ? Number(m[2]) : (KNOWN_HEIGHTS[width] || Math.max(600, Math.round(width * 0.625)));
    return { width, height, label: `${width}x${height}` };
  });
}

/**
 * Create a context+page with diagnostics collection.
 * @param {any} browser
 * @param {{viewport?: any, colorScheme?: string, reducedMotion?: string, locale?: string, dsf?: number}} [opts]
 */
async function newPage(browser, { viewport, colorScheme = 'light', reducedMotion = 'no-preference', locale, dsf = 1 } = {}) {
  const mobile = viewport && viewport.width < 768;
  const context = await browser.newContext({
    viewport: viewport ? { width: viewport.width, height: viewport.height } : { width: 1280, height: 800 },
    deviceScaleFactor: dsf, colorScheme, reducedMotion, hasTouch: !!mobile, isMobile: false,
    ...(locale ? { locale } : {}),
  });
  const page = await context.newPage();
  const diagnostics = { consoleErrors: [], pageErrors: [], failedRequests: [], consoleWarnings: [] };
  page.on('console', (msg) => {
    const entry = { type: msg.type(), text: msg.text(), location: msg.location() };
    if (/\/favicon\.ico($|\?)/.test((entry.location && entry.location.url) || '')) return; // auto-requested by the browser
    if (msg.type() === 'error') diagnostics.consoleErrors.push(entry);
    else if (msg.type() === 'warning') diagnostics.consoleWarnings.push(entry);
  });
  page.on('pageerror', (err) => diagnostics.pageErrors.push({ text: String(err && err.message || err) }));
  page.on('requestfailed', (req) => diagnostics.failedRequests.push({ url: req.url(), error: req.failure() && req.failure().errorText }));
  page.on('response', (res) => { if (res.status() >= 400 && !/\/favicon\.ico($|\?)/.test(res.url())) diagnostics.failedRequests.push({ url: res.url(), status: res.status() }); });
  return { context, page, diagnostics };
}

/**
 * @param {any} page
 * @param {string} url
 * @param {{waitFor?: any, delay?: number, timeout?: number}} [opts]
 */
async function settle(page, url, { waitFor, delay = 0, timeout = 30000 } = {}) {
  const resp = await page.goto(url, { waitUntil: 'load', timeout });
  try { await page.waitForLoadState('networkidle', { timeout: 3000 }); } catch (_) { /* long-polling apps never idle */ }
  if (waitFor) await page.waitForSelector(waitFor, { timeout });
  try { await page.evaluate(() => document.fonts && document.fonts.ready); } catch (_) { /* ignore */ }
  if (delay) await page.waitForTimeout(Number(delay));
  await page.evaluate(IN_PAGE_HELPERS);
  return resp;
}

const FREEZE_CSS = `*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;
transition-duration:0s!important;transition-delay:0s!important;caret-color:transparent!important;scroll-behavior:auto!important}`;

async function freezeAnimations(page) {
  await page.addStyleTag({ content: FREEZE_CSS });
}

async function setDirection(page, dir, lang) {
  await page.evaluate(([d, l]) => {
    document.documentElement.setAttribute('dir', d);
    if (l) document.documentElement.setAttribute('lang', l);
  }, [dir, lang || null]);
}

/** In-page helper library, exposed as window.__uiux. Evaluated as a string so it works in any page. */
const IN_PAGE_HELPERS = `(() => {
  if (window.__uiux) return;
  const cssEsc = (s) => (window.CSS && CSS.escape) ? CSS.escape(s) : String(s).replace(/[^\\w-]/g, '\\\\$&');
  function selector(el) {
    if (!(el instanceof Element)) return '';
    if (el.id) return '#' + cssEsc(el.id);
    const parts = [];
    let node = el;
    while (node && node.nodeType === 1 && parts.length < 5) {
      let part = node.localName;
      if (node.id) { parts.unshift('#' + cssEsc(node.id)); break; }
      const cls = [...node.classList].filter((c) => !/^(is-|has-|js-)/.test(c)).slice(0, 2);
      if (cls.length) part += '.' + cls.map(cssEsc).join('.');
      const parent = node.parentElement;
      if (parent) {
        const same = [...parent.children].filter((c) => c.localName === node.localName);
        if (same.length > 1) part += ':nth-of-type(' + (same.indexOf(node) + 1) + ')';
      }
      parts.unshift(part);
      node = node.parentElement;
    }
    return parts.join(' > ');
  }
  function visible(el) {
    if (!el || !el.getClientRects().length) return false;
    if (el.checkVisibility && !el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true, contentVisibilityAuto: true })) return false;
    const closed = el.closest('details:not([open])');
    if (closed && !el.closest('summary') && el !== closed) return false;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || Number(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  }
  function srOnly(el) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return (r.width <= 2 && r.height <= 2) || (r.width <= 2 && cs.overflow === 'hidden') || cs.clip === 'rect(0px, 0px, 0px, 0px)'
      || String(cs.clipPath).startsWith('inset(50%') || cs.clipPath === 'circle(0px)';
  }
  function text(el) { return (el.innerText || el.textContent || '').replace(/\\s+/g, ' ').trim(); }
  const INTERACTIVE = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [role=checkbox], [role=radio], [role=switch], [role=tab], [role=menuitem], [role=option], [tabindex]:not([tabindex="-1"]), [contenteditable=""], [contenteditable=true]';
  window.__uiux = { selector, visible, srOnly, text, INTERACTIVE };
})();`;

function writeJson(file, data) {
  fs.mkdirSync(path.dirname(path.resolve(file)), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(data, null, 2) + '\n');
}

function countBySeverity(findings) {
  const c = { critical: 0, major: 0, minor: 0, info: 0 };
  for (const f of findings) c[f.severity] = (c[f.severity] || 0) + 1;
  return c;
}

function atOrAbove(sev, threshold) {
  if (threshold === 'none') return false;
  return SEVERITIES.indexOf(sev) <= SEVERITIES.indexOf(threshold);
}

function emit(result, values, human) {
  if (values.out) writeJson(values.out, result);
  if (values.json) process.stdout.write(JSON.stringify(result, null, 2) + '\n');
  else process.stdout.write(human(result) + '\n');
}

function exitFor(findings, failOn) {
  if (!failOn || failOn === 'none') return EXIT.OK;
  if (!SEVERITIES.includes(failOn)) fail(`--fail-on must be one of ${SEVERITIES.join(', ')}, none`);
  return findings.some((f) => atOrAbove(f.severity, failOn)) ? EXIT.FINDINGS : EXIT.OK;
}

function humanFindings(findings, max = 6) {
  const lines = [];
  const sorted = [...findings].sort((a, b) => SEVERITIES.indexOf(a.severity) - SEVERITIES.indexOf(b.severity));
  for (const f of sorted) {
    lines.push(`${f.severity.toUpperCase().padEnd(8)} ${f.id.padEnd(22)} ${f.title}${f.viewport ? ` @ ${f.viewport}` : ''}${f.wcag ? ` [WCAG ${f.wcag}]` : ''}  x${f.count || (f.evidence || []).length || 1}`);
    if (f.message) lines.push(`         ${f.message}`);
    for (const e of (f.evidence || []).slice(0, max)) {
      lines.push(`         - ${e.selector || e.url || ''}${e.detail ? `  ${e.detail}` : ''}`);
    }
    if (f.recommendation) lines.push(`         fix: ${f.recommendation}`);
  }
  return lines.join('\n');
}

/** Run async main with consistent error handling. */
function run(main) {
  main().then((code) => process.exit(code || 0)).catch((err) => {
    process.stderr.write(`error: ${err && err.stack ? err.stack.split('\n').slice(0, 3).join('\n') : err}\n`);
    process.exit(EXIT.ENV);
  });
}

function slug(s) {
  return String(s).replace(/^https?:\/\/[^/]+/, '').replace(/[^a-z0-9]+/gi, '-').replace(/^-+|-+$/g, '').toLowerCase() || 'index';
}

module.exports = { UNSAFE_PORTS, EXIT, SEVERITIES, DEFAULT_VIEWPORTS, cli, fail, resolveTarget, serveStatic, launch, parseViewports,
  newPage, settle, freezeAnimations, setDirection, IN_PAGE_HELPERS, writeJson, countBySeverity, atOrAbove, emit,
  exitFor, humanFindings, run, slug };
