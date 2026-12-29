/* CLAUDE_UI kit runtime 1.2.0.
   Wires a widget from its markup, so most widgets need no script of their own:
   - every named input inside .k is one value of the state (K.state)
   - K.calc(fn) adds computed values: fn(state) returns {key: value}
   - K.draw(fn) is the hook for a widget's own parts: fn(values, state) runs now and after every change
   - data-out="key" shows a value, data-show="rule" shows or hides, data-on / data-mark / data-dim="rule"
     set the k-on / k-mark / k-dim state classes, data-var="key" writes a value into the --v style variable
   - data-step, data-set, data-send, data-go, data-timer and data-submit are button actions
   Rules: key, !key, key=a|b, key!=a, key>5, key<=5, joined with &.
   It hides things only after it has loaded, so a widget stays readable while it streams or if
   this file never arrives.
   It also guards the stylesheet. An app that shows a finished widget in one go fetches the stylesheet
   and this file together, and this file can win. So it checks that the kit's styles are in, waits a
   moment if they are not, and then adds the stylesheet that sits next to it. K.css says how it went:
   ok, late, added or failed. K.env() is a one-line report of that, for a widget to send back. */
(function () {
  'use strict';
  if (window.K && window.K.v) return;
  const D = document, calcs = [], draws = [], T0 = performance.now(), SELF = D.currentScript;
  const K = window.K = { v: '1.2.0', state: {}, out: {}, sent: [], css: 'wait' };
  const SHEET = /\/kit(\.he)?(\.min)?\.css(\?|$)/, SCRIPT = /\/kit(\.full)?(\.min)?\.js(\?|$)/;
  const L = {
    en: { changed: '{n} changed from my suggestions', kept: 'All my suggestions kept', sent: 'Sent', note: 'note', none: 'no answer', diff: 'Changed from your suggestions', same: 'All suggestions kept', done: 'Done' },
    he: { changed: 'שינית {n} מההצעות שלי', kept: 'כל ההצעות שלי נשארו', sent: 'נשלח', note: 'הערה', none: 'בלי תשובה', diff: 'שונה מההצעות שלך', same: 'כל ההצעות נשארו', done: 'נגמר' }
  };
  const $ = (sel, root) => Array.from((root || D).querySelectorAll(sel));
  const numeric = s => typeof s === 'string' && s.trim() !== '' && !isNaN(s);
  const words = el => (el.dataset.lang && L[el.dataset.lang]) || (el.closest('[dir=rtl]') ? L.he : L.en);

  function label(el) {
    const l = el.closest('label');
    if (!l) return el.value;
    return (l.querySelector('b') || l).textContent.trim();
  }
  function val(el) {
    if (el.type === 'radio' || el.type === 'checkbox') {
      const v = el.hasAttribute('value') ? el.value : label(el);
      return numeric(v) ? +v : v;
    }
    if (el.type === 'text' || el.tagName === 'TEXTAREA') return el.value;
    return numeric(el.value) ? +el.value : el.value;
  }
  function read() {
    const s = {}, boxes = {};
    $('.k input[name],.k select[name],.k textarea[name]').forEach(el => {
      const n = el.name;
      if (el.type === 'checkbox') (boxes[n] = boxes[n] || []).push(el);
      else if (el.type === 'radio') { if (el.checked) s[n] = val(el); else if (!(n in s)) s[n] = ''; }
      else s[n] = val(el);
    });
    Object.keys(boxes).forEach(n => {
      s[n] = boxes[n].length > 1 ? boxes[n].filter(c => c.checked).map(val) : boxes[n][0].checked;
    });
    $('.k [data-count]').forEach(el => {
      const all = $('input[type=checkbox]', el), done = all.filter(c => c.checked).length, k = el.dataset.count;
      s[k] = done; s[k + '_of'] = all.length; s[k + '_pct'] = all.length ? Math.round(done / all.length * 100) : 0;
    });
    return s;
  }
  function fmt(v, d) {
    if (typeof v !== 'number') return Array.isArray(v) ? v.join(', ') : String(v);
    const has = d !== undefined && d !== '';
    return v.toLocaleString('en-US', { minimumFractionDigits: has ? +d : 0, maximumFractionDigits: has ? +d : 2 });
  }
  function test(rule, o) {
    return rule.split('&').every(part => {
      const m = part.trim().match(/^(!?)([\w.-]+)\s*(!=|>=|<=|=|>|<)?\s*(.*)$/);
      if (!m) return true;
      const v = o[m[2]], op = m[3], r = m[4];
      let res;
      if (!op) res = Array.isArray(v) ? v.length > 0 : !!v;
      else if (op === '=' || op === '!=') {
        const set = r.split('|').map(t => t.trim());
        const hit = Array.isArray(v) ? v.some(i => set.includes(String(i))) : set.includes(String(v));
        res = op === '=' ? hit : !hit;
      } else {
        const a = +v, b = +r;
        res = op === '>' ? a > b : op === '<' ? a < b : op === '>=' ? a >= b : a <= b;
      }
      return m[1] ? !res : res;
    });
  }
  function paint(o) {
    $('.k [data-out]').forEach(el => {
      const v = o[el.dataset.out];
      if (v === undefined) return;
      const t = fmt(v, el.dataset.d);
      if (typeof v === 'number') el.dir = 'ltr';
      if (el.textContent !== t) el.textContent = t;
    });
    $('.k [data-show]').forEach(el => { el.hidden = !test(el.dataset.show, o); });
    ['on', 'mark', 'dim'].forEach(c => $('.k [data-' + c + ']').forEach(el => el.classList.toggle('k-' + c, test(el.dataset[c], o))));
    $('.k [data-var]').forEach(el => {
      const p = el.dataset.var.split(':'), v = o[p[0]];
      if (v !== undefined) el.style.setProperty(p[1] || '--v', v);
    });
    $('.k [data-changed]').forEach(el => {
      const f = el.closest('.k-form') || el.closest('.k'), n = answers(f).filter(a => a.changed).length, w = words(f);
      el.textContent = n ? w.changed.replace('{n}', n) : w.kept;
    });
  }
  function refresh() {
    const s = read(), o = Object.assign({}, s);
    calcs.forEach(fn => { try { Object.assign(o, fn(s, o) || {}); } catch (e) { console.error('K.calc', e); } });
    K.state = s; K.out = o;
    paint(o);
    draws.forEach(fn => { try { fn(o, s); } catch (e) { console.error('K.draw', e); } });
    return o;
  }
  function set(pairs) {
    (typeof pairs === 'string' ? pairs.split(',').map(p => p.split('=')) : Object.entries(pairs)).forEach(([n, v]) => {
      n = String(n).trim(); v = String(v).trim();
      $('.k [name="' + n + '"]').forEach(el => {
        if (el.type === 'radio') el.checked = String(val(el)) === v;
        else if (el.type === 'checkbox') el.checked = v === 'true' || v === '1' || String(val(el)) === v;
        else el.value = v;
      });
    });
    return refresh();
  }
  function step(b) {
    const box = b.closest('.k-stepper') || b.parentNode, inp = box.querySelector('input');
    if (!inp) return;
    const lim = a => (inp.getAttribute(a) === null ? null : +inp.getAttribute(a));
    let v = (+inp.value || 0) + +b.dataset.step * (lim('step') || 1);
    if (lim('min') !== null) v = Math.max(lim('min'), v);
    if (lim('max') !== null) v = Math.min(lim('max'), v);
    inp.value = Math.round(v * 1e6) / 1e6;
    refresh();
  }
  function send(text, b) {
    K.sent.push(text);
    if (typeof window.sendPrompt === 'function') window.sendPrompt(text);
    return text;
  }
  const fill = tpl => tpl.replace(/\{([\w.-]+)\}/g, (m, k) => (K.out[k] === undefined ? m : fmt(K.out[k])));

  function pagesOf(el) { return ((el.closest('.k-pager') || el.closest('.k')) || D).querySelector('.k-pages'); }
  function pageIndex(p) {
    const kids = Array.from(p.children);
    let best = 0, d = Infinity;
    kids.forEach((c, i) => { const x = Math.abs(c.offsetLeft - kids[0].offsetLeft - p.scrollLeft); if (x < d) { d = x; best = i; } });
    return best;
  }
  function pageCount(p) {
    const box = p.closest('.k-pager') || p.closest('.k');
    $('[data-page]', box).forEach(el => { el.textContent = (pageIndex(p) + 1) + ' / ' + p.children.length; el.dir = 'ltr'; });
  }
  function go(b) {
    const p = pagesOf(b);
    if (!p) return;
    const kids = Array.from(p.children), i = Math.max(0, Math.min(kids.length - 1, pageIndex(p) + +b.dataset.go));
    const calm = D.documentElement.hasAttribute('data-reduce-motion') || matchMedia('(prefers-reduced-motion: reduce)').matches;
    p.scrollTo({ left: kids[i].offsetLeft - kids[0].offsetLeft, behavior: calm ? 'auto' : 'smooth' });
  }
  function sort(th) {
    const tb = th.closest('table').tBodies[0], i = th.cellIndex, dir = th.getAttribute('aria-sort') === 'ascending' ? -1 : 1;
    const key = r => {
      const c = r.cells[i], t = c.dataset.v !== undefined ? c.dataset.v : c.textContent.trim(), n = parseFloat(t.replace(/[^\d.+-]/g, ''));
      return !/[a-z\u0590-\u05ff]/i.test(t) && !isNaN(n) ? n : t.toLowerCase();
    };
    Array.from(tb.rows).sort((a, b) => {
      const x = key(a), y = key(b);
      return (typeof x === typeof y ? (x > y) - (x < y) : typeof x === 'number' ? -1 : 1) * dir;
    }).forEach(r => tb.appendChild(r));
    $('th', th.parentNode).forEach(h => h.removeAttribute('aria-sort'));
    th.setAttribute('aria-sort', dir > 0 ? 'ascending' : 'descending');
  }
  function spark(svg) {
    const p = svg.dataset.points.split(',').map(Number).filter(n => !isNaN(n));
    if (p.length < 2) return;
    const lo = Math.min(...p), hi = Math.max(...p), n = p.length - 1;
    const pts = p.map((v, i) => (i / n * 100).toFixed(1) + ',' + (26 - (hi === lo ? 0.5 : (v - lo) / (hi - lo)) * 24).toFixed(1)).join(' ');
    svg.setAttribute('viewBox', '0 0 100 28');
    svg.setAttribute('preserveAspectRatio', 'none');
    svg.innerHTML = '<polyline points="' + pts + '"/>';
  }
  function timer(b) {
    if (b._t) { clearInterval(b._t); b._t = 0; b.textContent = b._label; return; }
    const end = Date.now() + b.dataset.timer * 1000;
    b._label = b._label || b.textContent;
    b.classList.remove('k-done');
    const tick = () => {
      const s = Math.max(0, Math.round((end - Date.now()) / 1000));
      b.textContent = Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
      if (!s) { clearInterval(b._t); b._t = 0; b.classList.add('k-done'); b.textContent = b.dataset.done || words(b).done; }
    };
    tick();
    b._t = setInterval(tick, 250);
  }
  function answers(form) {
    return $('.k-q', form).filter(q => !q.closest('[hidden]')).map(q => {
      const lg = q.querySelector('legend');
      const key = q.dataset.k || (lg ? lg.textContent.trim() : '');
      const on = $('input:checked', q), sug = $('input[data-s]', q);
      const r = q.querySelector('input[type=range],input[type=number]'), t = q.querySelector('input[type=text],textarea');
      let v = on.map(label).join(', ');
      if (r) v = (v ? v + ', ' : '') + r.value + (r.dataset.unit ? ' ' + r.dataset.unit : '');
      const picks = sug.length ? !(sug.every(i => i.checked) && on.every(i => i.hasAttribute('data-s'))) : false;
      return { key, v, note: t ? t.value.trim() : '', changed: picks || (r ? r.value !== r.defaultValue : false) };
    });
  }
  function submit(b) {
    const f = b.closest('.k-form') || b.closest('.k'), w = words(f), a = answers(f);
    if (b._sent) return;
    const parts = a.map(x => x.key + ': ' + (x.v ? x.v + (x.note ? ' [' + w.note + ': ' + x.note + ']' : '') : x.note || '(' + w.none + ')'));
    const diff = a.filter(x => x.changed).map(x => x.key);
    const msg = (f.dataset.title ? f.dataset.title + '. ' : '') + parts.join(' · ') + ' · ' + (diff.length ? w.diff + ': ' + diff.join(', ') : w.same)
      + (f.hasAttribute('data-env') ? ' · [' + env() + ']' : '');
    b._sent = true;
    b.textContent = w.sent;
    $('.k-sent', f).forEach(el => { el.textContent = msg; });
    send(msg, b);
  }

  D.addEventListener('input', e => { if (e.target.closest && e.target.closest('.k')) refresh(); });
  D.addEventListener('change', e => { if (e.target.closest && e.target.closest('.k')) refresh(); });
  D.addEventListener('click', e => {
    const t = e.target.closest && e.target.closest('[data-step],[data-set],[data-send],[data-go],[data-submit],[data-timer],table[data-sort] th');
    if (!t || !t.closest('.k')) return;
    const d = t.dataset;
    if (d.step !== undefined) step(t);
    else if (d.set !== undefined) set(d.set);
    else if (d.send !== undefined) send(fill(d.send), t);
    else if (d.go !== undefined) go(t);
    else if (d.submit !== undefined) submit(t);
    else if (d.timer !== undefined) timer(t);
    else sort(t);
  });
  D.addEventListener('keydown', e => {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('table[data-sort] th')) { e.preventDefault(); sort(e.target); }
  });

  const styled = () => { const k = D.querySelector('.k'); return !k || getComputedStyle(k).getPropertyValue('--k-r').trim() !== ''; };
  const ownSheet = () => $('link[rel~="stylesheet"]').filter(l => !l.hasAttribute('data-kit-css') && SHEET.test(l.href))[0];
  function sheetUrl() {
    const s = SELF && SELF.src ? SELF : $('script[src]').filter(x => SCRIPT.test(x.src))[0], own = ownSheet();
    const he = !!D.querySelector('.k[dir=rtl]') || !!(own && /\.he\./.test(own.href));
    if (s) return s.src.replace(/\/[^\/?#]*([?#].*)?$/, he ? '/kit.he.min.css' : '/kit.min.css');
    return own ? own.href : '';
  }
  function guard() {
    if (styled()) { K.css = 'ok'; return; }
    const own = ownSheet();
    let added = null, end = false, ownIn = false;
    const done = how => {
      if (end) return;
      end = true; K.css = how; K.cssMs = Math.round(performance.now() - T0);
      $('.k .k-pages').forEach(pageCount);
    };
    const add = () => {
      if (end || added) return;
      const href = sheetUrl();
      if (!href) { done('failed'); return; }
      added = D.createElement('link');
      added.rel = 'stylesheet'; added.href = href; added.setAttribute('data-kit-css', '');
      added.onerror = () => { if (!styled()) done('failed'); };
      D.head.appendChild(added);
    };
    if (own) { own.addEventListener('load', () => { ownIn = true; }); own.addEventListener('error', add); } else add();
    (function tick() {
      if (end) return;
      if (styled()) { setTimeout(() => done(ownIn || !added ? 'late' : 'added'), 0); return; }
      const t = performance.now() - T0;
      if (t > 250) add();
      if (t > 15000) { done('failed'); return; }
      setTimeout(tick, 50);
    })();
  }
  function env() {
    let at = '';
    try {
      const end = re => { const e = performance.getEntriesByType('resource').filter(x => re.test(x.name)).map(x => x.responseEnd); return e.length ? Math.round(Math.min(...e)) + ' ms' : 'none'; };
      at = ' (css ' + end(SHEET) + ', script ' + end(SCRIPT) + ')';
    } catch (e) { at = ''; }
    const ua = navigator.userAgent, de = D.documentElement;
    const app = /iPhone|iPad|iPod/.test(ua) ? 'iOS' : /Android/.test(ua) ? 'Android' : /Electron/.test(ua) ? 'desktop app' : 'browser';
    const mode = de.dataset.mode || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark by system' : 'light by system');
    return ['kit ' + K.v, 'styles ' + K.css + (K.cssMs ? ' ' + K.cssMs + ' ms' : '') + at, app, innerWidth + ' px', mode].join(' · ');
  }

  function init() {
    guard();
    $('.k .k-pages').forEach(p => {
      p.setAttribute('data-live', '');
      p.tabIndex = 0;
      let tick = 0;
      p.addEventListener('scroll', () => { if (!tick) tick = requestAnimationFrame(() => { tick = 0; pageCount(p); }); });
      pageCount(p);
    });
    $('.k table[data-sort] th').forEach(th => { th.tabIndex = 0; });
    $('.k svg.k-spark[data-points]').forEach(spark);
    $('.k').forEach(k => k.setAttribute('data-kit', K.v));
    refresh();
  }

  K.calc = fn => { calcs.push(fn); refresh(); return K; };
  K.draw = fn => { draws.push(fn); try { fn(K.out, K.state); } catch (e) { console.error('K.draw', e); } return K; };
  K.env = env;
  K.set = set;
  K.refresh = refresh;
  K.fmt = fmt;
  K.init = init;
  K.answers = answers;
  init();
})();
