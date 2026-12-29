/* CLAUDE_UI kit drawing layer 1.2.0. Needs kit.js; kit.full.min.js holds both.
   It turns a short spec into a drawing inside <svg class="k-draw">, so nobody places coordinates by hand.

   K.plot(target, spec)    a graph: axes with round ticks, curves, measured points, areas, reference lines
     x: [from, to]   y: [from, to], or left out and found from the values   h: height in px
     xl, yl: axis titles   xlog, ylog: true for a logarithmic axis   xf, yf: v => tick label   grid: 'both'
     fn:   [f, name, style]                 the curve y = f(x)
     data: [[[x, y], ...], name, style]     measured points, joined; a null y breaks the line
     area: [series number or f, from, to, style]   the area under a curve
     hl, vl: [value, label, style]          a dashed line across the plot
     pt:   [x, y, label, style]             a marked point
     seg:  [x1, y1, x2, y2, label, style]   text: [x, y, string]

   K.geo(target, spec)     a diagram with one scale both ways, y up
     x, y: [from, to], or left out and fitted to the content   h: the most height in px
     axes: true or ['x', 'y']   grid: true
     vec:  [x1, y1, x2, y2, label, style]   an arrow; seg is the same without the head
     pt:   [x, y, label, style]             ang: [x, y, from, to, label, radius] in degrees; 90 apart is a square corner
     fn:   [f, name, style]                 curve: [t => [x, y], from, to, label, style]
     poly: [[[x, y], ...], style]           path is the same, left open; circle: [x, y, r, style]
     pins: [x, y]                           numbered markers, for captions under the drawing
     text: [x, y, string]                   field: [(x, y) => [u, v], step, style], one field of arrows

   Every entry but field takes one item or a list of items. A style is a few words: a color (acc, pri, mut, ok,
   warn, bad, s1 to s8, or a hue such as teal), a line (dash, dot, long, thin, bold) and fill.
   A spec is an object, or a function (values, state) => object: then the drawing follows the widget's controls.
   K.figure(name, render) adds another kind, drawn by your own function, with the same sizing and redrawing.

   The drawing is made at one unit per pixel for the width it gets, on a phone and on a desktop, and again when
   that width changes. Text takes the app's own classes (t, ts, th), colors come from tokens, labels are put
   where no line crosses them, and a curve is sampled where it bends and broken where its value jumps. */
(function () {
  'use strict';
  const K = window.K;
  if (!K || K.plot) return;
  const D = document;
  const r1 = v => Math.round(v * 10) / 10;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const HUE = /^(purple|teal|coral|pink|blue|green|amber|red|gray)$/, DASH = ['', ' d-long', ' d-dot', ' d-dd'];
  const cls = st => String(st || '').split(/\s+/).filter(Boolean).map(t => (HUE.test(t) ? 'k-h-' + t + ' d-acc' : 'd-' + t)).join(' ');
  const tw = (s, px) => {
    let w = 0;
    for (const c of String(s)) w += /[0-9−+=]/.test(c) ? 0.6 : /[ilj.,:;|!'()[\] ]/.test(c) ? 0.32 : /[mwMW@%]/.test(c) ? 0.86 : /[A-Z]/.test(c) ? 0.66 : 0.54;
    return w * px;
  };
  const num = (v, d) => (v < 0 ? '−' : '') + Math.abs(v).toFixed(d);
  const si = v => {
    const a = Math.abs(v);
    if (!a) return '0';
    const u = a >= 1e9 ? [1e9, 'G'] : a >= 1e6 ? [1e6, 'M'] : a >= 1e3 ? [1e3, 'k'] : a >= 1 ? [1, ''] : a >= 1e-3 ? [1e-3, 'm'] : a >= 1e-6 ? [1e-6, 'µ'] : [1e-9, 'n'];
    return (v < 0 ? '−' : '') + +(a / u[0]).toPrecision(3) + u[1];
  };
  const big = (a, b) => Math.max(Math.abs(a), Math.abs(b)) >= 1e4 || b - a < 0.02;
  function ticks(a, b, n) {
    const raw = (b - a) / Math.max(1, n), p = Math.pow(10, Math.floor(Math.log10(raw))), m = raw / p;
    const st = (m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * p, v = [];
    for (let i = Math.ceil(a / st - 1e-9); i * st <= b + st * 1e-9; i++) v.push(i ? +(i * st).toPrecision(12) : 0);
    return { v, st, d: Math.max(0, -Math.floor(Math.log10(st) + 1e-9)) };
  }
  function decades(a, b) {
    const v = [];
    for (let k = Math.ceil(Math.log10(a) - 1e-9); k <= Math.floor(Math.log10(b) + 1e-9); k++) v.push(Math.pow(10, k));
    return { v, d: 0 };
  }
  const HE = /[\u0590-\u05ff]/;
  /* One text. a says which edge of it sits at x: 0 the left, 1 the middle, 2 the right. A Hebrew line gets
     its direction, so that brackets, commas and numbers fall on the right side of the words. */
  const UNIT = /[-+−]?\d[\d.,]*(?:[ \u00a0]?[A-Za-zµΩ°][A-Za-z0-9µΩ°/²³·]*)+/g;
  const txt = (c, x, y, s, a) => {
    const he = HE.test(s);
    /* In a Hebrew line a number and its Latin unit stay one left-to-right piece: 5 V, not V 5. */
    const body = he ? esc(s).replace(UNIT, m => '<tspan direction="ltr" unicode-bidi="embed">' + m + '</tspan>') : esc(s);
    return '<text class="' + c + '" x="' + r1(x) + '" y="' + r1(y) + '"' + (a === 1 ? ' text-anchor="middle"' : (a === 2) !== he ? ' text-anchor="end"' : '') + (he ? ' direction="rtl"' : '') + '>' + body + '</text>';
  };
  /* A spec may give one item where a list of items is expected: fn: [f, 'name'] or fn: [[f, 'name'], [g]]. */
  const arr = Array.isArray;
  const many = v => (v == null ? [] : typeof v === 'function' ? [[v]] : arr(v[0]) ? v : [v]);
  const lists = v => (v == null ? [] : arr(v[0]) && typeof v[0][0] === 'number' ? [[v]] : arr(v[0]) && arr(v[0][0]) && (!v[0][0].length || arr(v[0][0][0])) ? v : [v]);
  const lin = (a, b) => v => (v - a) / (b - a);
  const lg = (a, b) => v => (Math.log10(v) - Math.log10(a)) / (Math.log10(b) - Math.log10(a));

  /* Where a label may go: it scores each candidate spot by what it would cover. */
  function placer(W, H) {
    const segs = [], boxes = [];
    const cut = (s, x, y, w, h) => {
      let t0 = 0, t1 = 1;
      const dx = s[2] - s[0], dy = s[3] - s[1];
      for (const [p, q] of [[-dx, s[0] - x], [dx, x + w - s[0]], [-dy, s[1] - y], [dy, y + h - s[1]]]) {
        if (p === 0) { if (q < 0) return false; continue; }
        const r = q / p;
        if (p < 0) { if (r > t1) return false; if (r > t0) t0 = r; } else { if (r < t0) return false; if (r < t1) t1 = r; }
      }
      return true;
    };
    return {
      seg(x1, y1, x2, y2) { segs.push([x1, y1, x2, y2]); },
      box(x, y, w, h) { boxes.push([x, y, w, h]); },
      around(ax, ay, w, h, g) {
        g = g || 7;
        return [[ax + g, ay - g - h], [ax - g - w, ay - g - h], [ax + g, ay + g], [ax - g - w, ay + g], [ax - w / 2, ay - g - h - 2], [ax - w / 2, ay + g + 2], [ax + g + 3, ay - h / 2], [ax - g - w - 3, ay - h / 2]];
      },
      put(cands, w, h) {
        let best = cands[0], bs = Infinity;
        for (const [x, y] of cands) {
          let s = 0;
          if (x < 2 || y < 2 || x + w > W - 2 || y + h > H - 2) s += 40;
          for (const b of boxes) if (x < b[0] + b[2] && b[0] < x + w && y < b[1] + b[3] && b[1] < y + h) s += 25;
          for (const q of segs) if (cut(q, x - 3, y - 2, w + 6, h + 4)) { s += 8; if (s >= bs) break; }
          if (s < bs) { bs = s; best = [x, y]; if (!s) break; }
        }
        boxes.push([best[0], best[1], w, h]);
        return best;
      },
    };
  }
  const label = (P, c, s, cands, px) => {
    const w = tw(s, px), h = px + 3, at = P.put(cands(w, h), w, h);
    return txt(c, at[0], at[1] + px - 1, s, 0);
  };
  /* Places for a label beside the line from a to b: either side of its middle, then nearer each end. */
  const along = (a, b) => (ww, hh) => {
    const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (b[1] - a[1]) / L, ny = -(b[0] - a[0]) / L, out = [];
    [0.5, 0.68, 0.32].forEach(t => [1, -1].forEach(sd => {
      const cx = a[0] + (b[0] - a[0]) * t + nx * sd * (9 + (Math.abs(nx) * ww + Math.abs(ny) * hh) / 2), cy = a[1] + (b[1] - a[1]) * t + ny * sd * (9 + (Math.abs(nx) * ww + Math.abs(ny) * hh) / 2);
      out.push([cx - ww / 2, cy - hh / 2]);
    }));
    return out.concat([[mx - ww / 2, my - hh - 12]]);
  };
  const head = (x1, y1, x2, y2, n) => {
    const a = Math.atan2(y2 - y1, x2 - x1);
    n = n || 7;
    return 'M' + r1(x2 - n * Math.cos(a - 0.42)) + ' ' + r1(y2 - n * Math.sin(a - 0.42)) + 'L' + r1(x2) + ' ' + r1(y2) + 'L' + r1(x2 - n * Math.cos(a + 0.42)) + ' ' + r1(y2 - n * Math.sin(a + 0.42));
  };
  let uid = 0;

  /* A curve, sampled where it bends: more points at a peak, at the start of a root and next to a pole, and a
     break where the value jumps. x(t) takes 0..1 to the argument, sx and sy give the place on screen, and
     only screen heights from lo to hi are kept. Returns the unbroken pieces, as lists of [x, y]. */
  function trace(f, n, x, sx, sy, lo, hi) {
    const runs = [];
    let run = null, left = 9000, stop = 0;
    const at = t => { const v = sy(f(x(t))); return v >= lo && v <= hi ? v : NaN; };
    const leaf = (ya, t, yb, cut) => {
      if (yb !== yb) return;
      if (ya !== ya || cut || !run) runs.push(run = []);
      run.push([sx(x(t)), yb]);
    };
    const go = (a, ya, b, yb, up, d) => {
      const both = ya === ya && yb === yb, j = both ? Math.abs(yb - ya) : Infinity;
      if (d < 9 && left > stop) {
        const m = (a + b) / 2, ym = at(m), om = ym === ym;
        left--;
        if (both && om && Math.abs(ym - (ya + yb) / 2) < 0.3) { leaf(ya, m, ym); leaf(ym, b, yb); return; }
        if (om || ya === ya || yb === yb) { go(a, ya, m, ym, j, d + 1); go(m, ym, b, yb, j, d + 1); }
        return;
      }
      /* Still not flat at the finest step: a jump, if the gap did not shrink with the step. */
      leaf(ya, b, yb, both && d > 0 && j > 1 && j > 0.75 * up);
    };
    let py = at(0);
    leaf(NaN, 0, py);
    for (let i = 1; i <= n; i++) { const y = at(i / n); stop = Math.max(0, left - 120); go((i - 1) / n, py, i / n, y, Infinity, 0); py = y; }
    return runs;
  }
  /* The values a plot has to show when its spec gives no y: from zero when they are near it, around them
     when they are not, a little room above, and not the far ends of a pole. */
  function range(series, xt, extra, log, n) {
    let v = [];
    series.forEach(s => { if (s.f) for (let j = 0; j <= 96; j++) v.push(s.f(xt(j / 96))); else s.pts.forEach(q => v.push(q[1])); });
    v = v.filter(q => q != null && isFinite(q) && (!log || q > 0)).sort((a, b) => a - b);
    if (!v.length) return log ? [1, 10] : [0, 1];
    const q = f => v[Math.round(f * (v.length - 1))], mid = q(0.9) - q(0.1);
    let lo = v[0], hi = v[v.length - 1];
    if (mid > 0 && hi - lo > 12 * mid) { lo = Math.max(lo, q(0.1) - mid); hi = Math.min(hi, q(0.9) + mid); }
    extra.forEach(e => { if (isFinite(e) && (!log || e > 0)) { lo = Math.min(lo, e); hi = Math.max(hi, e); } });
    if (log) { const a = Math.floor(Math.log10(lo) + 1e-9), b = Math.ceil(Math.log10(hi) - 1e-9); return [Math.pow(10, a), Math.pow(10, b > a ? b : a + 1)]; }
    if (lo >= 0 && lo < 0.35 * hi) lo = 0;
    if (hi <= 0 && hi > 0.35 * lo) hi = 0;
    if (hi === lo) { lo -= 1; hi += 1; }
    const st = ticks(lo, hi, n).st;
    let a = Math.floor(lo / st + 1e-9) * st, b = Math.ceil(hi / st - 1e-9) * st;
    if (b - hi < (b - a) * 0.04) b += st;
    if (a && lo - a < (b - a) * 0.04) a -= st;
    return [+a.toPrecision(12), +b.toPrecision(12)];
  }
  /* The path through those pieces. It also tells the label placer where the line runs. */
  function ink(runs, P, note) {
    let d = '';
    runs.forEach(r => {
      if (r.length < 2) return;
      let a = r[0], was = '';
      r.forEach((q, i) => {
        const s = r1(q[0]) + ' ' + r1(q[1]);
        if (s !== was) d += (i ? 'L' : 'M') + s;
        was = s;
        if (i && (i === r.length - 1 || Math.hypot(q[0] - a[0], q[1] - a[1]) > 5)) { P.seg(a[0], a[1], q[0], q[1]); a = q; }
        if (note) note(q);
      });
    });
    return d;
  }

  function plot(el, sp, W) {
    const H = sp.h || Math.max(180, Math.min(340, Math.round(W * 0.6)));
    const xa = sp.x[0], xb = sp.x[1], xt = t => (sp.xlog ? xa * Math.pow(xb / xa, t) : xa + (xb - xa) * t);
    const series = [];
    many(sp.fn).forEach(f => series.push({ f: f[0], name: f[1], st: f[2] }));
    lists(sp.data).forEach(d => series.push({ pts: d[0], name: d[1], st: d[2] }));
    const hls = many(sp.hl), pts = many(sp.pt || sp.pts);
    const names = series.map(s => s.name).filter(Boolean);
    const mr = names.length ? Math.min(W * 0.3, Math.max.apply(0, names.map(n => tw(n, 12))) + 12) : 12;
    const mt = sp.yl ? 28 : 10, mb = sp.xl ? 42 : 24, yn = Math.floor((H - mt - mb) / 44);
    const yr = sp.y || range(series, xt, hls.map(h => h[0]).concat(pts.map(q => q[1])), sp.ylog, yn), ya = yr[0], yb = yr[1];
    const yT = sp.ylog ? decades(ya, yb) : ticks(ya, yb, yn);
    const yL = yT.v.map(v => (sp.yf ? sp.yf(v) : sp.ylog || big(ya, yb) ? si(v) : num(v, yT.d)));
    const ml = Math.max(26, Math.max.apply(0, yL.map(s => tw(s, 12))) + 10);
    const x0 = ml, x1 = W - mr, y0 = mt, y1 = H - mb, span = y1 - y0;
    const nx = sp.xlog ? lg(xa, xb) : lin(xa, xb), ny = sp.ylog ? lg(ya, yb) : lin(ya, yb);
    const X = v => x0 + nx(v) * (x1 - x0), Y = v => y1 - ny(v) * span;
    const xT = sp.xlog ? decades(xa, xb) : ticks(xa, xb, Math.floor((x1 - x0) / 56));
    const xL = xT.v.map(v => (sp.xf ? sp.xf(v) : sp.xlog || big(xa, xb) ? si(v) : num(v, xT.d)));
    const P = placer(W, H), id = el._kid || (el._kid = 'kd' + ++uid);
    let back = '', inner = '', dots = '', text = '';

    yT.v.forEach((v, i) => {
      const y = r1(Y(v));
      back += '<path class="d-grid" d="M' + r1(x0) + ' ' + y + 'H' + r1(x1) + '"/>' + txt('ts d-yt', x0 - 6, y + 4, yL[i], 2);
    });
    xT.v.forEach((v, i) => {
      const x = r1(X(v));
      if (sp.grid === 'both' || sp.xlog) back += '<path class="d-grid" d="M' + x + ' ' + r1(y0) + 'V' + r1(y1) + '"/>';
      back += txt('ts d-xt', x, y1 + 16, xL[i], 1);
    });
    const zx = !sp.ylog && ya <= 0 && yb >= 0 ? Y(0) : y1, zy = !sp.xlog && xa <= 0 && xb >= 0 ? X(0) : x0;
    back += '<path class="d-axis" d="M' + r1(x0) + ' ' + r1(zx) + 'H' + r1(x1) + 'M' + r1(zy) + ' ' + r1(y0) + 'V' + r1(y1) + '"/>';
    if (sp.xl) back += txt('ts', (x0 + x1) / 2, H - 6, sp.xl, 1);
    if (sp.yl) { back += txt('ts', 2, 14, sp.yl, 0); P.box(0, 0, tw(sp.yl, 12) + 4, 18); }
    P.seg(x0, zx, x1, zx); P.seg(zy, y0, zy, y1);

    series.forEach((s, i) => {
      let runs = [[]];
      if (s.f) runs = trace(s.f, Math.max(40, Math.round((x1 - x0) / 4)), xt, X, Y, y0 - span * 2, y1 + span * 2);
      else s.pts.forEach(pt => { const y = pt[1] == null ? NaN : Y(pt[1]); if (isFinite(y)) runs[runs.length - 1].push([X(pt[0]), y]); else runs.push([]); });
      s.end = null;
      s.c = s.st ? cls(s.st) : 'd-s' + ((i % 8) + 1) + DASH[i % 4];
      inner += '<path class="d-fn ' + s.c + '" d="' + ink(runs, P, q => { if (q[1] >= y0 - 1 && q[1] <= y1 + 1) s.end = q; }) + '"/>';
      if (!s.f) runs.forEach(r => r.forEach(q => { dots += '<circle class="d-pt ' + s.c + '" cx="' + r1(q[0]) + '" cy="' + r1(q[1]) + '" r="3"/>'; }));
    });
    let areas = '';
    many(sp.area).forEach(a => {
      const f = typeof a[0] === 'function' ? a[0] : series[a[0]].f, base = sp.ylog ? ya : Math.max(ya, Math.min(yb, 0)), n = 48;
      let d = 'M' + r1(X(a[1])) + ' ' + r1(Y(base));
      for (let j = 0; j <= n; j++) { const x = a[1] + ((a[2] - a[1]) * j) / n; d += 'L' + r1(X(x)) + ' ' + r1(Y(Math.max(ya, Math.min(yb, f(x))))); }
      areas += '<path class="d-area ' + (a[3] ? cls(a[3]) : typeof a[0] === 'number' ? 'd-s' + ((a[0] % 8) + 1) : '') + '" d="' + d + 'L' + r1(X(a[2])) + ' ' + r1(Y(base)) + 'Z"/>';
    });
    const want = [];
    hls.forEach(h => {
      const y = Y(h[0]);
      inner += '<path class="d-ref ' + cls(h[2]) + '" d="M' + r1(x0) + ' ' + r1(y) + 'H' + r1(x1) + '"/>';
      P.seg(x0, y, x1, y);
      if (h[1]) want.push([h[1], 'ts d-ink d-rl', (w, hh) => [[x0 + 6, y - hh - 3], [x1 - w - 6, y - hh - 3], [x0 + 6, y + 4], [x1 - w - 6, y + 4]]]);
    });
    many(sp.vl).forEach(v => {
      const x = X(v[0]);
      inner += '<path class="d-ref ' + cls(v[2]) + '" d="M' + r1(x) + ' ' + r1(y0) + 'V' + r1(y1) + '"/>';
      P.seg(x, y0, x, y1);
      if (v[1]) want.push([v[1], 'ts d-ink d-rl', (w, hh) => [[x + 5, y0 + 2], [x - w - 5, y0 + 2], [x + 5, y1 - hh - 3], [x - w - 5, y1 - hh - 3], [x + 5, (y0 + y1) / 2], [x - w - 5, (y0 + y1) / 2]]]);
    });
    many(sp.seg).forEach(q => {
      const a = [X(q[0]), Y(q[1])], b = [X(q[2]), Y(q[3])];
      inner += '<path class="d-seg ' + cls(q[5]) + '" d="M' + r1(a[0]) + ' ' + r1(a[1]) + 'L' + r1(b[0]) + ' ' + r1(b[1]) + '"/>';
      P.seg(a[0], a[1], b[0], b[1]);
      if (q[4]) want.push([q[4], 'ts d-ink d-rl', along(a, b)]);
    });
    const pl = [];
    pts.forEach(p => {
      const x = X(p[0]), y = Y(p[1]);
      dots += '<circle class="d-pt ' + (p[3] ? cls(p[3]) : 'd-s1') + '" cx="' + r1(x) + '" cy="' + r1(y) + '" r="4"/>';
      P.box(x - 6, y - 6, 12, 12);
      if (p[2]) pl.push([p[2], 'ts d-ink d-pl', (w, hh) => P.around(x, y, w, hh)]);
    });
    xT.v.forEach((v, i) => { const w = tw(xL[i], 12); P.box(X(v) - w / 2, y1 + 4, w, 14); });
    const ends = series.filter(s => s.name).map(s => ({ s, y: s.end ? s.end[1] : (y0 + y1) / 2 })).sort((a, b) => a.y - b.y);
    ends.forEach((e, i) => { e.y = Math.max(e.y, i ? ends[i - 1].y + 15 : y0 + 6); });
    for (let i = ends.length - 1; i >= 0; i--) ends[i].y = Math.min(ends[i].y, i < ends.length - 1 ? ends[i + 1].y - 15 : y1 - 4);
    series.forEach(s => {
      const e = ends.find(q => q.s === s);
      if (!e) return;
      text += txt('ts d-ink d-sl', x1 + 6, e.y + 4, s.name, 0);
      P.box(x1 + 4, e.y - 8, tw(s.name, 12) + 4, 16);
    });
    pl.concat(want).forEach(q => { text += label(P, q[1], q[0], q[2], 12); });
    many(sp.text).forEach(q => { text += txt('ts d-ink', X(q[0]), Y(q[1]) + 4, q[2], 1); });

    el.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    el.setAttribute('role', 'img');
    el.setAttribute('aria-label', sp.label || 'Plot' + (names.length ? ' of ' + names.join(' and ') : '') + (sp.xl ? ' against ' + sp.xl : '') + ', from ' + xa + ' to ' + xb);
    el.innerHTML = '<defs><clipPath id="' + id + '"><rect x="' + r1(x0) + '" y="' + r1(y0 - 2) + '" width="' + r1(x1 - x0) + '" height="' + r1(span + 4) + '"/></clipPath></defs>' + back +
      '<g clip-path="url(#' + id + ')">' + areas + inner + '</g>' + dots + text;
    el._k = { X, Y, W, H, x: [xa, xb], y: [ya, yb] };
  }

  function geo(el, sp, W) {
    const all = [], g = {};
    ['vec', 'seg', 'pt', 'pins', 'text', 'circle', 'ang', 'fn', 'curve'].forEach(k => { g[k] = many(sp[k]); });
    ['poly', 'path'].forEach(k => { g[k] = lists(sp[k]); });
    ['vec', 'seg'].forEach(k => g[k].forEach(q => all.push([q[0], q[1]], [q[2], q[3]])));
    ['pt', 'pins', 'text'].forEach(k => g[k].forEach(q => all.push([q[0], q[1]])));
    ['poly', 'path'].forEach(k => g[k].forEach(q => q[0].forEach(c => all.push(c))));
    g.circle.forEach(q => all.push([q[0] - q[2], q[1] - q[2]], [q[0] + q[2], q[1] + q[2]]));
    /* A curve traced by a moving point: [t => [x, y], from, to, label, style]. */
    g.curve.forEach(q => {
      const a = q[1] == null ? 0 : q[1], b = q[2] == null ? 1 : q[2];
      q.p = [];
      for (let j = 0; j <= 96; j++) { const c = q[0](a + ((b - a) * j) / 96); q.p.push(c); if (isFinite(c[0]) && isFinite(c[1])) all.push(c); }
    });
    const auto = i => {
      const v = all.map(c => c[i]), a = v.length ? Math.min.apply(0, v) : -1, b = v.length ? Math.max.apply(0, v) : 1, m = (b - a || 2) * 0.12;
      return [a - m, b + m];
    };
    const wx = sp.x || auto(0), wy = sp.y || auto(1), xa = wx[0], xb = wx[1], ya = wy[0], yb = wy[1];
    const pad = 16, ex = sp.field ? sp.field[1] * 0.4 : 0;
    const s = Math.min((W - 2 * pad) / (xb - xa + 2 * ex), (sp.h || 340) / (yb - ya + 2 * ex));
    const w = (xb - xa) * s, h = (yb - ya) * s, ox = (W - w) / 2, oy = pad + ex * s, H = Math.round(h + 2 * oy);
    const X = v => ox + (v - xa) * s, Y = v => oy + (yb - v) * s, P = placer(W, H);
    const p = (x, y) => r1(X(x)) + ' ' + r1(Y(y));
    let under = '', lines = '', over = '', text = '';
    const want = [], names = [];

    if (sp.axes || sp.grid) {
      const t = ticks(xa, xb, Math.floor(w / 40)), u = ticks(ya, yb, Math.floor(h / 40));
      const ax = Y(Math.max(ya, Math.min(yb, 0))), ay = X(Math.max(xa, Math.min(xb, 0)));
      if (sp.grid) {
        t.v.forEach(v => { under += '<path class="d-grid" d="M' + r1(X(v)) + ' ' + r1(oy) + 'V' + r1(oy + h) + '"/>'; });
        u.v.forEach(v => { under += '<path class="d-grid" d="M' + r1(ox) + ' ' + r1(Y(v)) + 'H' + r1(ox + w) + '"/>'; });
      }
      if (sp.axes) {
        under += '<path class="d-axis" d="M' + r1(ox) + ' ' + r1(ax) + 'H' + r1(ox + w) + 'M' + r1(ay) + ' ' + r1(oy) + 'V' + r1(oy + h) + '"/>';
        P.seg(ox, ax, ox + w, ax); P.seg(ay, oy, ay, oy + h);
        if (arr(sp.axes)) {
          const nx = String(sp.axes[0] || ''), ny = String(sp.axes[1] || '');
          if (nx) { text += txt('ts', ox + w - 2, ax - 7, nx, 2); P.box(ox + w - 2 - tw(nx, 12), ax - 20, tw(nx, 12), 16); }
          if (ny) { text += txt('ts', ay + 7, oy + 11, ny, 0); P.box(ay + 7, oy, tw(ny, 12), 16); }
        }
        t.v.forEach(v => {
          if (!(v > xa && v < xb && v)) return;
          const x = X(v), sv = num(v, t.d);
          under += '<path class="d-axis" d="M' + r1(x) + ' ' + r1(ax - 3) + 'V' + r1(ax + 3) + '"/>' + txt('ts d-xt', x, ax + 16, sv, 1);
          P.box(x - tw(sv, 12) / 2, ax + 4, tw(sv, 12), 14);
        });
        u.v.forEach(v => {
          if (!(v > ya && v < yb && v)) return;
          const y = Y(v), sv = num(v, u.d);
          under += '<path class="d-axis" d="M' + r1(ay - 3) + ' ' + r1(y) + 'H' + r1(ay + 3) + '"/>' + txt('ts d-yt', ay - 7, y + 4, sv, 2);
          P.box(ay - 7 - tw(sv, 12), y - 7, tw(sv, 12), 14);
        });
      }
    }
    g.poly.forEach(q => {
      under += '<path class="d-shape ' + cls(q[1]) + '" d="M' + q[0].map(c => p(c[0], c[1])).join('L') + 'Z"/>';
      q[0].forEach((c, i) => { const n = q[0][(i + 1) % q[0].length]; P.seg(X(c[0]), Y(c[1]), X(n[0]), Y(n[1])); });
    });
    g.circle.forEach(q => { under += '<circle class="d-shape ' + cls(q[3]) + '" cx="' + r1(X(q[0])) + '" cy="' + r1(Y(q[1])) + '" r="' + r1(q[2] * s) + '"/>'; });
    g.fn.forEach(f => {
      let end = null;
      lines += '<path class="d-fn ' + cls(f[2]) + '" d="' + ink(trace(f[0], Math.max(40, Math.round(w / 4)), t => xa + (xb - xa) * t, X, Y, oy, oy + h), P, q => { end = q; }) + '"/>';
      if (f[1] && end) want.push([f[1], (ww, hh) => P.around(end[0], end[1], ww, hh)]);
    });
    g.curve.forEach(q => {
      const runs = [[]];
      q.p.forEach(c => { if (isFinite(c[0]) && isFinite(c[1])) runs[runs.length - 1].push([X(c[0]), Y(c[1])]); else runs.push([]); });
      lines += '<path class="d-fn ' + cls(q[4]) + '" d="' + ink(runs, P) + '"/>';
      const m = runs[0][runs[0].length >> 1];
      if (q[3] && m) want.push([q[3], (ww, hh) => P.around(m[0], m[1], ww, hh)]);
    });
    g.path.forEach(q => {
      lines += '<path class="d-seg ' + cls(q[1]) + '" d="M' + q[0].map(c => p(c[0], c[1])).join('L') + '"/>';
      q[0].forEach((c, i) => { if (i) P.seg(X(q[0][i - 1][0]), Y(q[0][i - 1][1]), X(c[0]), Y(c[1])); });
    });
    g.seg.forEach(q => {
      const a = [X(q[0]), Y(q[1])], b = [X(q[2]), Y(q[3])];
      lines += '<path class="d-seg ' + cls(q[5]) + '" d="M' + r1(a[0]) + ' ' + r1(a[1]) + 'L' + r1(b[0]) + ' ' + r1(b[1]) + '"/>';
      P.seg(a[0], a[1], b[0], b[1]);
      if (q[4]) want.push([q[4], along(a, b)]);
    });
    g.vec.forEach(q => {
      const a = [X(q[0]), Y(q[1])], b = [X(q[2]), Y(q[3])];
      lines += '<path class="d-vec ' + cls(q[5]) + '" d="M' + r1(a[0]) + ' ' + r1(a[1]) + 'L' + r1(b[0]) + ' ' + r1(b[1]) + head(a[0], a[1], b[0], b[1]) + '"/>';
      P.seg(a[0], a[1], b[0], b[1]);
      if (q[4]) want.push([q[4], along(a, b)]);
    });
    if (sp.field) {
      const f = sp.field[0], st = sp.field[1], items = [];
      let mx = 0;
      for (let i = Math.ceil(xa / st - 1e-9); i * st <= xb + 1e-9; i++) for (let j = Math.ceil(ya / st - 1e-9); j * st <= yb + 1e-9; j++) {
        const v = f(i * st, j * st), m = Math.hypot(v[0], v[1]);
        if (m > 1e-12) { items.push([i * st, j * st, v, m]); mx = Math.max(mx, m); }
      }
      items.forEach(it => {
        const L = (st * s * 0.78 * (0.35 + (0.65 * it[3]) / mx)) / 2, ux = it[2][0] / it[3], uy = -it[2][1] / it[3], cx = X(it[0]), cy = Y(it[1]);
        lines += '<path class="d-fld ' + cls(sp.field[2]) + '" d="M' + r1(cx - ux * L) + ' ' + r1(cy - uy * L) + 'L' + r1(cx + ux * L) + ' ' + r1(cy + uy * L) + head(cx - ux * L, cy - uy * L, cx + ux * L, cy + uy * L, 4.5) + '"/>';
      });
    }
    g.ang.forEach(q => {
      const cx = X(q[0]), cy = Y(q[1]), a0 = (q[2] * Math.PI) / 180, a1 = (q[3] * Math.PI) / 180, R = q[5] ? q[5] * s : 24;
      const at = (a, r) => [cx + r * Math.cos(a), cy - r * Math.sin(a)];
      if (Math.abs(Math.abs(q[3] - q[2]) - 90) < 0.01) {
        const A = at(a0, 11), B = at(a1, 11);
        lines += '<path class="d-ang" d="M' + r1(A[0]) + ' ' + r1(A[1]) + 'L' + r1(A[0] + B[0] - cx) + ' ' + r1(A[1] + B[1] - cy) + 'L' + r1(B[0]) + ' ' + r1(B[1]) + '"/>';
      } else {
        const A = at(a0, R), B = at(a1, R);
        lines += '<path class="d-ang" d="M' + r1(A[0]) + ' ' + r1(A[1]) + 'A' + r1(R) + ' ' + r1(R) + ' 0 ' + (Math.abs(q[3] - q[2]) > 180 ? 1 : 0) + ' ' + (q[3] > q[2] ? 0 : 1) + ' ' + r1(B[0]) + ' ' + r1(B[1]) + '"/>';
        for (let i = 0; i < 6; i++) { const u = at(a0 + ((a1 - a0) * i) / 6, R), v = at(a0 + ((a1 - a0) * (i + 1)) / 6, R); P.seg(u[0], u[1], v[0], v[1]); }
      }
      if (q[4]) { const m = at((a0 + a1) / 2, R + 13); want.push([q[4], (ww, hh) => [[m[0] - ww / 2, m[1] - hh / 2]].concat(P.around(m[0], m[1], ww, hh, 3))]); }
    });
    g.pt.forEach(q => {
      const x = X(q[0]), y = Y(q[1]);
      over += '<circle class="d-pt ' + (q[3] ? cls(q[3]) : 'd-pri') + '" cx="' + r1(x) + '" cy="' + r1(y) + '" r="3.5"/>';
      P.box(x - 5, y - 5, 10, 10);
      if (q[2]) want.push([q[2], (ww, hh) => P.around(x, y, ww, hh)]);
    });
    g.pins.forEach((q, i) => {
      const x = X(q[0]), y = Y(q[1]);
      over += '<g class="d-pin"><circle cx="' + r1(x) + '" cy="' + r1(y) + '" r="10"/><text class="ts" x="' + r1(x) + '" y="' + r1(y) + '">' + (i + 1) + '</text></g>';
      P.box(x - 11, y - 11, 22, 22);
    });
    g.text.forEach(q => {
      const ww = tw(q[2], 14);
      text += txt('t', X(q[0]), Y(q[1]) + 5, q[2], 1);
      P.box(X(q[0]) - ww / 2, Y(q[1]) - 9, ww, 18);
      names.push(q[2]);
    });
    want.forEach(q => { text += label(P, 't d-lab', q[0], q[1], 14); names.push(q[0]); });

    el.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    el.setAttribute('role', 'img');
    el.setAttribute('aria-label', sp.label || 'Diagram' + (names.length ? ' with ' + names.join(', ') : ''));
    el.innerHTML = under + lines + over + text;
    el._k = { X, Y, W, H, s, x: [xa, xb], y: [ya, yb] };
  }

  const R = {}, tools = { cls, tw, txt, ticks, decades, placer, label, along, head, trace, ink, many, lists, r1, esc, num, si };
  /* Until the stylesheet is in, an SVG shape is a black blob. So every shape gets the plain look as
     attributes, which any rule of the stylesheet overrides: thin lines in the text color, nothing filled. */
  const plain = el => el.querySelectorAll('path,circle,rect,ellipse,line,polygon,polyline').forEach(e => {
    if (e.closest('defs')) return;
    if (!e.hasAttribute('fill')) e.setAttribute('fill', 'none');
    if (!e.hasAttribute('stroke')) e.setAttribute('stroke', 'currentColor');
  });
  function fig(kind, sel, fn) {
    const el = typeof sel === 'string' ? D.querySelector(sel) : sel;
    if (!el) return K;
    let last = 0;
    const run = () => {
      const W = Math.max(220, Math.round(el.getBoundingClientRect().width) || 340);
      last = W;
      try { const sp = typeof fn === 'function' ? fn(K.out, K.state) : fn; if (sp) { R[kind](el, sp, W, tools); plain(el); } } catch (e) {
        /* A drawing that cannot be made says so where it would have been, so the failure is seen. */
        console.error('K.' + kind, e);
        el.setAttribute('viewBox', '0 0 ' + W + ' 44');
        el.innerHTML = txt('ts', 8, 26, 'This drawing failed: ' + ((e && e.message) || e), 0);
      }
    };
    K.draw(run);
    if (window.ResizeObserver) new ResizeObserver(() => { const W = Math.round(el.getBoundingClientRect().width); if (W && Math.abs(W - last) > 1) run(); }).observe(el);
    return K;
  }
  /* K.figure(name, render) adds a kind of drawing: render(svg, spec, width, tools) fills the svg, and
     K[name](target, spec) then behaves like the built-in kinds. */
  K.figure = (name, render) => { R[name] = render; K[name] = (sel, fn) => fig(name, sel, fn); return K; };
  K.figure('plot', plot);
  K.figure('geo', geo);
})();
