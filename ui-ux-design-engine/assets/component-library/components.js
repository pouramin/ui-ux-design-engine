/*
 * ui-ux-design-engine - reference component behaviour (no dependencies).
 * Keyboard models follow the WAI-ARIA Authoring Practices Guide; arrow keys are mirrored in RTL.
 * Each initialiser is idempotent and scoped to data-* hooks, so pieces can be copied separately.
 */
(() => {
  'use strict';
  const isRTL = (el) => getComputedStyle(el).direction === 'rtl';

  /* Tabs (APG Tabs, automatic activation) */
  function initTabs(root) {
    const tabs = [...root.querySelectorAll('[role="tab"]')];
    const select = (tab, focus = true) => {
      for (const t of tabs) {
        const on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      }
      if (focus) tab.focus();
    };
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => select(tab));
      tab.addEventListener('keydown', (e) => {
        const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
        let next = null;
        if (step) next = tabs[(i + (isRTL(root) ? -step : step) + tabs.length) % tabs.length];
        if (e.key === 'Home') next = tabs[0];
        if (e.key === 'End') next = tabs[tabs.length - 1];
        if (next) { e.preventDefault(); select(next); }
      });
    });
    select(tabs.find((t) => t.getAttribute('aria-selected') === 'true') || tabs[0], false);
  }

  /* Menu button (APG Menu Button) */
  function initMenu(root) {
    const button = root.querySelector('[aria-haspopup="menu"]');
    const list = root.querySelector('[role="menu"]');
    const items = () => [...list.querySelectorAll('[role="menuitem"]')];
    const open = (focusLast = false) => {
      list.hidden = false; button.setAttribute('aria-expanded', 'true');
      const its = items(); (focusLast ? its[its.length - 1] : its[0]).focus();
    };
    const close = (returnFocus = true) => {
      list.hidden = true; button.setAttribute('aria-expanded', 'false');
      if (returnFocus) button.focus();
    };
    button.addEventListener('click', () => (list.hidden ? open() : close()));
    button.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown' || e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); }
      if (e.key === 'ArrowUp') { e.preventDefault(); open(true); }
    });
    list.addEventListener('keydown', (e) => {
      const its = items(); const i = its.indexOf(document.activeElement);
      const go = (n) => { e.preventDefault(); its[(n + its.length) % its.length].focus(); };
      if (e.key === 'ArrowDown') go(i + 1);
      else if (e.key === 'ArrowUp') go(i - 1);
      else if (e.key === 'Home') go(0);
      else if (e.key === 'End') go(its.length - 1);
      else if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === 'Tab') close(false);
      else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); document.activeElement.click(); }
      else if (e.key.length === 1) { // typeahead
        const hit = its.find((it, k) => k > i && it.textContent.trim().toLowerCase().startsWith(e.key.toLowerCase()))
          || its.find((it) => it.textContent.trim().toLowerCase().startsWith(e.key.toLowerCase()));
        if (hit) hit.focus();
      }
    });
    list.addEventListener('click', (e) => { if (e.target.closest('[role="menuitem"]')) close(); });
    document.addEventListener('click', (e) => { if (!root.contains(e.target) && !list.hidden) close(false); });
  }

  /* Dialogs and drawers: native <dialog>.showModal() gives top layer, inert background, Escape */
  function initDialogTriggers() {
    document.querySelectorAll('[data-open-dialog]').forEach((trigger) => {
      const dlg = document.getElementById(trigger.dataset.openDialog);
      trigger.addEventListener('click', () => { dlg.showModal(); (dlg.querySelector('[autofocus]') || dlg.querySelector('h2, [tabindex="-1"]'))?.focus?.(); });
      dlg.addEventListener('close', () => trigger.focus()); // explicit focus return (also native in current browsers)
      dlg.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => dlg.close(b.value || '')));
    });
  }

  /* Toasts: polite live region, pause on hover/focus, never steal focus */
  function toast(message, { action, onAction, timeout = 6000 } = {}) {
    const region = document.querySelector('[data-toast-region]');
    const el = document.createElement('div');
    el.className = 'toast';
    const text = document.createElement('span'); text.textContent = message; el.append(text);
    if (action) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'btn btn--ghost btn--sm'; b.textContent = action;
      b.addEventListener('click', () => { onAction?.(); el.remove(); }); el.append(b);
    }
    region.append(el);
    let left = timeout; let started = Date.now(); let timer = setTimeout(() => el.remove(), left);
    const pause = () => { clearTimeout(timer); left -= Date.now() - started; };
    const resume = () => { started = Date.now(); timer = setTimeout(() => el.remove(), Math.max(left, 1500)); };
    el.addEventListener('mouseenter', pause); el.addEventListener('mouseleave', resume);
    el.addEventListener('focusin', pause); el.addEventListener('focusout', resume);
  }
  window.uiuxToast = toast;

  /* Sortable table headers (aria-sort on th, button inside) */
  function initSortable(table) {
    const body = table.tBodies[0];
    table.querySelectorAll('th[aria-sort] button').forEach((btn) => {
      btn.addEventListener('click', () => {
        const th = btn.closest('th'); const col = th.cellIndex;
        const dir = th.getAttribute('aria-sort') === 'ascending' ? 'descending' : 'ascending';
        table.querySelectorAll('th[aria-sort]').forEach((h) => h.setAttribute('aria-sort', 'none'));
        th.setAttribute('aria-sort', dir);
        const num = th.classList.contains('num');
        const val = (r) => { const t = r.cells[col].dataset.value ?? r.cells[col].textContent.trim(); return num ? Number(t) : t; };
        const coll = new Intl.Collator(document.documentElement.lang || undefined, { numeric: true });
        [...body.rows].sort((a, b) => (num ? val(a) - val(b) : coll.compare(val(a), val(b))) * (dir === 'ascending' ? 1 : -1))
          .forEach((r) => body.append(r));
        document.querySelector('[data-sort-status]').textContent = `Sorted by ${btn.textContent.trim()}, ${dir}`;
      });
    });
  }

  /* Responsive nav disclosure */
  function initNav(nav) {
    const btn = nav.querySelector('.navbar__menu-btn');
    btn?.addEventListener('click', () => {
      const open = nav.dataset.open !== 'true';
      nav.dataset.open = String(open); btn.setAttribute('aria-expanded', String(open));
    });
    nav.addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.dataset.open === 'true') { btn.click(); btn.focus(); } });
  }

  /* Tooltip: dismissible with Escape without moving focus (WCAG 1.4.13) */
  function initTips() {
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape') return;
      document.querySelectorAll('.tip:hover, .tip:focus-within').forEach((t) => {
        t.dataset.dismissed = ''; const reset = () => { delete t.dataset.dismissed; };
        t.addEventListener('mouseleave', reset, { once: true }); t.addEventListener('focusout', reset, { once: true });
      });
    });
  }

  /* File upload: real input, drag-and-drop as enhancement, client-side validation */
  function initUpload(zone) {
    const input = zone.querySelector('input[type="file"]');
    const list = document.getElementById(zone.dataset.list);
    const max = Number(zone.dataset.maxBytes || 10 * 1024 * 1024);
    const accept = (input.accept || '').split(',').map((s) => s.trim()).filter(Boolean);
    const fmt = new Intl.NumberFormat(document.documentElement.lang || undefined, { style: 'unit', unit: 'kilobyte', maximumFractionDigits: 0 });
    const add = (files) => {
      for (const f of files) {
        const li = document.createElement('li');
        const ok = (!accept.length || accept.some((a) => f.name.toLowerCase().endsWith(a))) && f.size <= max;
        li.innerHTML = '<span></span><span class="t-caption"></span>';
        li.children[0].textContent = f.name;
        li.children[1].textContent = ok ? fmt.format(f.size / 1024) : `Not added: must be ${accept.join(', ')} under ${Math.round(max / 1048576)} MB`;
        if (!ok) li.children[1].style.color = 'var(--color-status-danger-fg)';
        else { const p = document.createElement('progress'); p.max = 100; p.value = 100; p.setAttribute('aria-label', `${f.name} upload progress`); li.append(p); }
        list.append(li);
      }
      document.querySelector('[data-upload-status]').textContent = `${files.length} file(s) processed`;
    };
    input.addEventListener('change', () => add(input.files));
    zone.addEventListener('dragover', (e) => { e.preventDefault(); zone.dataset.drag = 'true'; });
    zone.addEventListener('dragleave', () => { zone.dataset.drag = 'false'; });
    zone.addEventListener('drop', (e) => { e.preventDefault(); zone.dataset.drag = 'false'; add(e.dataTransfer.files); });
  }

  /* Form validation with error summary */
  function initForm(form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const errors = [];
      form.querySelectorAll('[data-validate]').forEach((input) => {
        const msg = document.getElementById(input.getAttribute('aria-describedby').split(' ').find((id) => id.endsWith('-error')));
        const bad = input.required && !input.value.trim() || (input.type === 'email' && input.value && !input.validity.valid);
        input.setAttribute('aria-invalid', String(bad)); msg.hidden = !bad;
        if (bad) errors.push({ input, text: msg.textContent.trim() });
      });
      const summary = form.querySelector('.error-summary');
      if (errors.length) {
        summary.hidden = false;
        summary.querySelector('ul').innerHTML = '';
        for (const { input, text } of errors) {
          const li = document.createElement('li'); const a = document.createElement('a');
          a.href = `#${input.id}`; a.textContent = text; li.append(a); summary.querySelector('ul').append(li);
        }
        summary.focus();
      } else { summary.hidden = true; toast('Settings saved', { action: 'Undo' }); }
    });
  }

  /* Demo toggles: theme and direction */
  function initToggles() {
    document.querySelector('[data-toggle-theme]')?.addEventListener('click', (e) => {
      const root = document.documentElement;
      const dark = (root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) !== 'dark';
      root.dataset.theme = dark ? 'dark' : 'light'; e.currentTarget.setAttribute('aria-pressed', String(dark));
    });
    document.querySelector('[data-toggle-dir]')?.addEventListener('click', (e) => {
      const root = document.documentElement; const rtl = root.dir !== 'rtl';
      root.dir = rtl ? 'rtl' : 'ltr'; e.currentTarget.setAttribute('aria-pressed', String(rtl));
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('[data-tabs]').forEach(initTabs);
    document.querySelectorAll('[data-menu]').forEach(initMenu);
    document.querySelectorAll('table[data-sortable]').forEach(initSortable);
    document.querySelectorAll('.navbar').forEach(initNav);
    document.querySelectorAll('[data-upload]').forEach(initUpload);
    document.querySelectorAll('form[data-validate-form]').forEach(initForm);
    document.querySelectorAll('[data-toast-demo]').forEach((b) => b.addEventListener('click', () => toast('Project archived', { action: 'Undo' })));
    initDialogTriggers(); initTips(); initToggles();
  });
})();
