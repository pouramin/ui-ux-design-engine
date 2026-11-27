#!/usr/bin/env node
'use strict';
/**
 * RTL / Persian layout checks on the rendered page.
 *
 * Structural checks
 *   rtl-content-ltr-doc      Arabic-script content rendered in an LTR document
 *   missing-lang             RTL document without a matching lang attribute
 *   rtl-horizontal-overflow  document overflows horizontally in RTL (often to the left)
 *   physical-css             author CSS rules using left/right properties asymmetrically (CSSOM scan)
 *   physical-text-align      RTL text forced to text-align: left
 *   not-mirrored             (--compare) elements whose position does not mirror between LTR and RTL
 *   icon-not-mirrored        direction-sensitive icons (arrows, chevrons) not flipped in RTL
 *   ltr-field-direction      email/url/tel/number inputs without dir="ltr" in an RTL form
 * Persian typography checks
 *   arabic-letters-in-persian  Arabic yeh/kaf (U+064A/U+0643) in lang="fa" text instead of Persian (U+06CC/U+06A9)
 *   mixed-digit-systems        Persian and Arabic-Indic digits mixed, or Persian and Latin mixed in one string
 *   letter-spacing-arabic      letter-spacing on Arabic-script text (breaks letter joining)
 *   no-persian-font            font stack without a Persian-capable family (rendering falls back unpredictably)
 *   small-persian-text         Persian text under 13px; tight line-height (< 1.5) on paragraphs
 *   missing-zwnj               prefixed verbs written with a space instead of ZWNJ (e.g. "می شود" -> "می\u200cشود")
 *   synthetic-italic           italic style on Persian text (most Persian fonts have no italic)
 *
 * Options let you force RTL on an LTR page (--force-rtl), compare LTR vs RTL geometry (--compare)
 * and pseudo-localise Latin text into realistic Persian strings (--pseudo-localize) to stress-test
 * layouts before translations exist.
 */
const path = require('node:path');
const fs = require('node:fs');
const B = require('./lib/browser');

const spec = {
  name: 'check_rtl.js',
  summary: 'structural RTL and Persian typography checks, LTR/RTL mirroring comparison',
  usage: [
    'node scripts/check_rtl.js http://localhost:3000/fa',
    'node scripts/check_rtl.js ./index.html --force-rtl --lang fa --compare --out-dir shots/rtl --screenshots',
    'node scripts/check_rtl.js http://localhost:3000 --pseudo-localize --compare --json --out rtl.json',
  ],
  options: {
    viewports: { type: 'string', default: '375,1280', desc: 'comma list of widths or WxH' },
    'force-rtl': { type: 'boolean', desc: 'set <html dir="rtl"> before checking' },
    lang: { type: 'string', default: 'fa', desc: 'lang to set with --force-rtl / --pseudo-localize' },
    compare: { type: 'boolean', desc: 'compare element positions between forced LTR and RTL' },
    'pseudo-localize': { type: 'boolean', desc: 'replace Latin text with Persian strings (~20% longer) and force RTL' },
    screenshots: { type: 'boolean', desc: 'save LTR/RTL screenshots to --out-dir' },
    'out-dir': { type: 'string', default: 'screenshots/rtl', desc: 'screenshot directory' },
    'wait-for': { type: 'string', desc: 'selector to wait for' },
    'browser-path': { type: 'string', desc: 'Chrome/Chromium executable (or env UIUX_BROWSER_PATH)' },
    'fail-on': { type: 'string', default: 'major', desc: 'critical | major | minor | info | none' },
  },
};

/* eslint-disable no-undef */
function pseudoLocalize() {
  const words = ['سفارش', 'پرداخت', 'تنظیمات', 'گزارش', 'مشتری', 'فروشگاه', 'محصول', 'حساب کاربری', 'ارسال', 'جستجو',
    'داشبورد', 'اعلان\u200cها', 'ذخیره', 'انصراف', 'ادامه', 'بازگشت', 'ورود', 'ثبت\u200cنام', 'قیمت', 'تومان', 'سبد خرید', 'امروز',
    'این هفته', 'ماه گذشته', 'تعداد', 'وضعیت', 'فعال', 'غیرفعال', 'می\u200cتوانید', 'مدیریت', 'کاربران', 'پشتیبانی'];
  const toFa = (s) => s.replace(/[0-9]/g, (d) => '۰۱۲۳۴۵۶۷۸۹'[d]);
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => (n.parentElement && !/^(SCRIPT|STYLE|CODE|PRE|KBD|SAMP|TEXTAREA)$/.test(n.parentElement.tagName)
      && /[A-Za-z]/.test(n.textContent) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT),
  });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  let k = 0;
  for (const n of nodes) {
    const src = n.textContent;
    const target = Math.ceil(src.trim().length * 1.2);
    let out = '';
    while (out.length < target) { out += (out ? ' ' : '') + words[k++ % words.length]; }
    const lead = src.match(/^\s*/)[0]; const trail = src.match(/\s*$/)[0];
    const nums = src.match(/\d[\d,.]*/g);
    n.textContent = lead + out + (nums ? ' ' + toFa(nums.join(' ')) : '') + trail;
  }
  for (const el of document.querySelectorAll('[placeholder]')) el.setAttribute('placeholder', 'جستجو در سفارش\u200cها');
  return nodes.length;
}

function geometry() {
  const U = window.__uiux;
  const vw = document.documentElement.clientWidth;
  const sel = 'header, nav, main, aside, footer, h1, h2, h3, img, svg, button, a[href], input, select, label, [role=navigation], [role=tab]';
  const out = {};
  for (const el of [...document.querySelectorAll(sel)].slice(0, 400)) {
    if (!U.visible(el) || U.srOnly(el)) continue;
    const r = el.getBoundingClientRect();
    out[U.selector(el)] = { cx: r.left + r.width / 2 + window.scrollX, w: r.width, vw };
  }
  return out;
}

function analyse() {
  const U = window.__uiux;
  const de = document.documentElement;
  const issues = {};
  const push = (k, v) => { (issues[k] = issues[k] || []).push(v); };
  const AR = /[؀-ۿݐ-ݿﭐ-﷿ﹰ-\ufeff]/g;
  const bodyText = document.body.innerText || '';
  const arCount = (bodyText.match(AR) || []).length;
  const latCount = (bodyText.match(/[A-Za-z]/g) || []).length;
  const ratio = arCount / Math.max(1, arCount + latCount);
  const dir = getComputedStyle(de).direction;
  const lang = (de.getAttribute('lang') || '').toLowerCase();
  const isFa = lang.startsWith('fa') || lang.startsWith('prs');
  if (ratio > 0.3 && dir !== 'rtl') push('rtl-content-ltr-doc', { selector: 'html', detail: `${Math.round(ratio * 100)}% Arabic-script letters, but direction is ${dir}` });
  if (dir === 'rtl' && !/^(fa|ar|he|ur|ps|ku|ckb|sd|ug|yi|dv|prs)/.test(lang)) push('missing-lang', { selector: 'html', detail: `lang="${lang}"` });
  if (dir === 'rtl' && de.scrollWidth > de.clientWidth + 1) push('rtl-horizontal-overflow', { selector: 'html', detail: `document ${de.scrollWidth}px in ${de.clientWidth}px viewport` });

  // ---- CSSOM scan for physical properties
  const phys = [['margin-left', 'margin-right'], ['padding-left', 'padding-right'], ['left', 'right'],
    ['border-left-width', 'border-right-width'], ['border-top-left-radius', 'border-top-right-radius']];
  const visit = (rules) => {
    for (const rule of rules) {
      if (rule.cssRules && !rule.selectorText) { try { visit(rule.cssRules); } catch (_) { /* ignore */ } continue; }
      if (!rule.style || !rule.selectorText) continue;
      const s = rule.style;
      const hits = [];
      for (const [a, b] of phys) {
        const va = s.getPropertyValue(a); const vb = s.getPropertyValue(b);
        if ((va || vb) && va !== vb) hits.push(`${va ? a + ': ' + va : b + ': ' + vb}`);
      }
      for (const p of ['float', 'text-align', 'clear']) {
        const v = s.getPropertyValue(p);
        if (v === 'left' || v === 'right') hits.push(`${p}: ${v}`);
      }
      if (hits.length) push(/dir=["']?rtl|:dir\(rtl\)|\[dir\]/.test(rule.selectorText) ? 'rtl-override-rule' : 'physical-css',
        { selector: rule.selectorText.slice(0, 120), detail: hits.join('; ') });
      if (rule.cssRules && rule.cssRules.length) { try { visit(rule.cssRules); } catch (_) { /* ignore */ } }
    }
  };
  for (const sheet of document.styleSheets) { try { visit(sheet.cssRules); } catch (_) { /* cross-origin */ } }

  // ---- text-level checks
  const PERSIAN_FONTS = /vazir|sahel|samim|shabnam|tanha|parastoo|gandom|estedad|iransans|iran ?yekan|yekan|dana|shabnam|lalezar|noto (sans|naskh|kufi) arabic|noto nastaliq|markazi|harmattan|tahoma|segoe ui|arial|times new roman|geeza|al nile|sf arabic|baloo bhaijaan|mirza|amiri|scheherazade|dejavu sans|b nazanin|b mitra|b yekan|kalameh|peyda|morabba|yekan bakh|iranyekan|anjoman|ravi/i;
  const fontsSeen = new Set();
  const all = [...document.body.querySelectorAll('*')];
  for (const el of all) {
    if (!U.visible(el)) continue;
    const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ').trim();
    if (!own) continue;
    const cs = getComputedStyle(el);
    const hasAr = /[؀-ۿ]/.test(own);
    const sel = U.selector(el);
    if (cs.direction === 'rtl' && cs.textAlign === 'left' && hasAr) push('physical-text-align', { selector: sel, detail: `"${own.slice(0, 40)}"` });
    if (!hasAr) continue;
    if (isFa && /[يك]/.test(own)) push('arabic-letters-in-persian', { selector: sel, detail: `"${own.slice(0, 50)}" contains ${/ي/.test(own) ? 'ي (U+064A)' : ''}${/ك/.test(own) ? ' ك (U+0643)' : ''}` });
    const hasFaDigit = /[۰-۹]/.test(own); const hasArDigit = /[٠-٩]/.test(own); const hasLatDigit = /[0-9]/.test(own);
    if (hasFaDigit && hasArDigit) push('mixed-digit-systems', { selector: sel, detail: `Persian and Arabic-Indic digits mixed: "${own.slice(0, 50)}"`, sev: 'major' });
    else if (isFa && hasFaDigit && hasLatDigit) push('mixed-digit-systems', { selector: sel, detail: `Persian and Latin digits mixed: "${own.slice(0, 50)}"`, sev: 'minor' });
    const ls = cs.letterSpacing;
    if (ls !== 'normal' && parseFloat(ls) !== 0) push('letter-spacing-arabic', { selector: sel, detail: `letter-spacing: ${ls}` });
    const fam = cs.fontFamily;
    fontsSeen.add(fam);
    if (!PERSIAN_FONTS.test(fam)) push('no-persian-font', { selector: sel, detail: `font-family: ${fam.slice(0, 80)}` });
    const fsz = parseFloat(cs.fontSize);
    if (fsz < 13) push('small-persian-text', { selector: sel, detail: `${fsz}px` });
    const lh = cs.lineHeight === 'normal' ? 1.2 : parseFloat(cs.lineHeight) / fsz;
    if (own.length > 80 && lh < 1.5) push('small-persian-text', { selector: sel, detail: `line-height ${lh.toFixed(2)} on a ${own.length}-character paragraph` });
    if (isFa && /(^|[\s\u200f])(ن?م[یي]) (?=[؀-ۿ])/.test(own)) push('missing-zwnj', { selector: sel, detail: `"${own.match(/(ن?م[یي]) [؀-ۿ]+/)[0]}"` });
    if (cs.fontStyle === 'italic') push('synthetic-italic', { selector: sel, detail: 'font-style: italic' });
  }

  // ---- inputs that hold LTR data
  if (dir === 'rtl') {
    for (const inp of document.querySelectorAll('input[type=email], input[type=url], input[type=tel], input[type=number], input[name*=email i], input[name*=phone i], input[name*=card i]')) {
      if (!U.visible(inp)) continue;
      // @ts-ignore DOM narrowing inside page.evaluate
      if (getComputedStyle(inp).direction === 'rtl' && inp.getAttribute('dir') !== 'auto') push('ltr-field-direction', { selector: U.selector(inp), detail: `type=${inp.type}` });
    }
    // ---- direction-sensitive icons
    const DIR_RE = /(arrow|chevron|caret|angle)[-_]?(left|right|forward|back|next|prev)|(^|[-_ ])(next|prev|previous|back|forward)([-_ ]|$)|arrow-(left|right)|icon-(left|right)/i;
    for (const el of document.querySelectorAll('svg, i, img, span[class*=icon], [data-icon]')) {
      if (!U.visible(el)) continue;
      const host = el.closest('a, button, [role=button]') || el;
      const sig = [el.getAttribute('class'), el.getAttribute('data-icon'), el.getAttribute('aria-label'), host.getAttribute('aria-label'),
        host.getAttribute('class'), el.getAttribute('src'), el.querySelector && el.querySelector('use') && el.querySelector('use').getAttribute('href')].filter(Boolean).join(' ');
      if (!DIR_RE.test(sig) || /no-?(flip|mirror)/i.test(sig)) continue;
      let mirrored = false;
      for (let n = el; n && n !== host.parentElement; n = n.parentElement) {
        const t = getComputedStyle(n).transform;
        const m = /^matrix\(([-\d.e]+)/.exec(t);
        if (m && parseFloat(m[1]) < 0) { mirrored = !mirrored; }
        if (/scaleX\(-1\)|rotate\(180deg\)/.test(n.getAttribute('style') || '')) mirrored = true;
      }
      if (!mirrored) push('icon-not-mirrored', { selector: U.selector(el), detail: sig.slice(0, 80) });
    }
  }
  return { issues, stats: { direction: dir, lang, arabicScriptRatio: Number(ratio.toFixed(2)), fonts: [...fontsSeen].slice(0, 6) } };
}
/* eslint-enable no-undef */

const META = {
  'rtl-content-ltr-doc': ['critical', 'RTL content in an LTR document', 'Persian/Arabic content is laid out left-to-right: punctuation, alignment, navigation order and bidi resolution will all be wrong.', 'Set <html lang="fa" dir="rtl"> (per page/locale), not text-align: right.'],
  'missing-lang': ['minor', 'RTL document without an RTL lang', 'dir="rtl" without lang="fa"/"ar"/... gives screen readers and fonts the wrong language.', 'Set lang to the content language, e.g. lang="fa".'],
  'rtl-horizontal-overflow': ['major', 'Horizontal overflow in RTL', 'The document overflows horizontally in RTL, usually from physical positioning or negative margins.', 'Replace left/right offsets with inset-inline-start/end; check transforms that assume LTR.'],
  'physical-css': ['major', 'Physical (left/right) CSS rules', 'These rules will not mirror in RTL.', 'Use logical properties: margin-inline-start/end, padding-inline, inset-inline-start/end, text-align: start/end, border-start-start-radius, float: inline-start.'],
  'rtl-override-rule': ['info', 'Manual RTL override rules', 'Direction-specific override rules exist. They work, but double the maintenance.', 'Prefer logical properties so a single rule serves both directions.'],
  'physical-text-align': ['major', 'RTL text forced to align left', 'Persian/Arabic text is aligned left inside an RTL context.', 'Use text-align: start (or remove the override).'],
  'not-mirrored': ['minor', 'Element does not mirror between LTR and RTL', 'The element keeps its LTR position when the document is RTL. Some exceptions are intentional (media controls, logos, charts\' time axes), most are not.', 'Use logical properties and flex/grid flow; avoid absolute left/right offsets.'],
  'icon-not-mirrored': ['minor', 'Direction-sensitive icon not mirrored', 'Arrows/chevrons that indicate direction (back, next, expand) should point the other way in RTL.', 'Flip with :dir(rtl) .icon-directional { transform: scaleX(-1) }. Do not flip clocks, media play icons, checkmarks or logos.'],
  'ltr-field-direction': ['minor', 'LTR data field without dir="ltr"', 'Email, URL, phone and number values are LTR; typing them in an RTL field misplaces symbols and the caret.', 'Add dir="ltr" (and keep the label in RTL), or dir="auto" for mixed fields.'],
  'arabic-letters-in-persian': ['major', 'Arabic yeh/kaf in Persian text', 'Arabic ي/ك (U+064A/U+0643) look different from Persian ی/ک (U+06CC/U+06A9), break search and sorting, and render incorrectly in many Persian fonts.', 'Normalise content to Persian characters at input and import time.'],
  'mixed-digit-systems': ['minor', 'Mixed digit systems', 'Digits from different systems are mixed in one string.', 'Pick one system per locale (Persian digits for fa UI text) and format via Intl.NumberFormat("fa-IR"); keep Latin digits only where users must copy them (codes, IBAN).'],
  'letter-spacing-arabic': ['major', 'Letter-spacing on Persian/Arabic text', 'Letter-spacing breaks cursive letter joining.', 'Set letter-spacing: 0 for :lang(fa), :lang(ar); use weight/size for emphasis instead.'],
  'no-persian-font': ['minor', 'No Persian-capable font in the stack', 'The browser falls back to whatever system font has Arabic-script glyphs; rendering differs per platform and often mismatches the Latin face.', 'Add a Persian family such as Vazirmatn (OFL) before the generic fallback, e.g. font-family: "Vazirmatn", "Inter", system-ui, sans-serif.'],
  'small-persian-text': ['minor', 'Persian text too small or too tight', 'Arabic-script glyphs have a small x-height and dots; small sizes and tight leading hurt legibility.', 'Use >= 14px (body 15-16px+) and line-height 1.6-1.9 for Persian paragraphs.'],
  'missing-zwnj': ['info', 'Space instead of ZWNJ', 'Persian prefixes such as "می" should join with a zero-width non-joiner (U+200C), not a space.', 'Write "می\u200cشود" (with U+200C), and keep ZWNJ through copy pipelines.'],
  'synthetic-italic': ['info', 'Italic on Persian text', 'Most Persian fonts have no italic; browsers synthesise an ugly slant.', 'Use weight or colour for emphasis in Persian.'],
};

async function main() {
  const { values, positionals } = B.cli(spec);
  const target = await B.resolveTarget(positionals[0]);
  const viewports = B.parseViewports(values.viewports);
  const browser = await B.launch({ browserPath: values['browser-path'] });
  const findings = [];
  const stats = [];
  const screenshots = [];
  try {
    for (const vp of viewports) {
      const { context, page } = await B.newPage(browser, { viewport: vp, locale: values.lang });
      await B.settle(page, target.url, { waitFor: values['wait-for'] });
      await B.freezeAnimations(page);
      if (values['pseudo-localize']) await page.evaluate(pseudoLocalize);
      if (values['force-rtl'] || values['pseudo-localize']) await B.setDirection(page, 'rtl', values.lang);
      const native = await page.evaluate(() => getComputedStyle(document.documentElement).direction);
      const res = await page.evaluate(analyse);
      stats.push({ viewport: vp.label, ...res.stats });
      if (values.compare) {
        await B.setDirection(page, 'ltr');
        await page.waitForTimeout(30);
        const ltr = await page.evaluate(geometry);
        if (values.screenshots) {
          fs.mkdirSync(values['out-dir'], { recursive: true });
          const f = path.join(values['out-dir'], `rtl-compare-${vp.width}-ltr.png`);
          await page.screenshot({ path: f, fullPage: true }); screenshots.push({ file: f, viewport: vp.label, direction: 'ltr' });
        }
        await B.setDirection(page, 'rtl', values.lang);
        await page.waitForTimeout(30);
        const rtl = await page.evaluate(geometry);
        const items = [];
        let compared = 0;
        for (const [sel, a] of Object.entries(ltr)) {
          const b = rtl[sel];
          if (!b || a.w > a.vw * 0.9) continue;
          const tol = Math.max(8, a.vw * 0.03);
          if (Math.abs(a.cx - a.vw / 2) < tol) continue;
          compared++;
          const expected = a.vw - a.cx;
          if (Math.abs(b.cx - expected) > tol) items.push({ selector: sel, detail: `LTR centre ${Math.round(a.cx)}px, RTL ${Math.round(b.cx)}px, expected ~${Math.round(expected)}px` });
        }
        if (items.length) {
          const share = items.length / Math.max(1, compared);
          const [sev, title, message, recommendation] = META['not-mirrored'];
          findings.push({ id: 'not-mirrored', severity: share > 0.3 ? 'major' : sev, title, message: `${message} ${items.length}/${compared} compared elements (${Math.round(share * 100)}%).`,
            recommendation, viewport: vp.label, count: items.length, evidence: items.slice(0, 12) });
        }
        if (native !== 'rtl' && !values['force-rtl'] && !values['pseudo-localize']) await B.setDirection(page, native);
      }
      if (values.screenshots) {
        fs.mkdirSync(values['out-dir'], { recursive: true });
        const f = path.join(values['out-dir'], `rtl-${vp.width}.png`);
        await page.screenshot({ path: f, fullPage: true }); screenshots.push({ file: f, viewport: vp.label, direction: 'rtl' });
      }
      for (const [key, items] of Object.entries(res.issues)) {
        const [severity, title, message, recommendation] = META[key];
        const sev = items.some((i) => i.sev === 'major') ? 'major' : severity;
        findings.push({ id: key, severity: sev, title, message, recommendation, viewport: vp.label, count: items.length,
          evidence: items.slice(0, 10).map(({ sev: _s, ...rest }) => rest) });
      }
      await context.close();
    }
  } finally {
    await browser.close();
    await target.close();
  }
  const result = { tool: 'check_rtl', target: positionals[0], stats, findings, screenshots, summary: B.countBySeverity(findings),
    note: 'Automated RTL checks catch structural and typographic errors. Review RTL screenshots with real Persian content; '
      + 'bidi punctuation, mixed-direction strings and icon semantics need human judgement.' };
  B.emit(result, values, (r) => [
    'RTL check:',
    ...r.stats.map((s) => `  ${s.viewport}: direction ${s.direction}, lang "${s.lang}", Arabic-script ratio ${s.arabicScriptRatio}`),
    '', B.humanFindings(r.findings, 4), '',
    `Summary: ${r.summary.critical} critical, ${r.summary.major} major, ${r.summary.minor} minor, ${r.summary.info} info`, r.note,
  ].join('\n'));
  return B.exitFor(findings, values['fail-on']);
}

B.run(main);
