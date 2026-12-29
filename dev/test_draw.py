"""Tests for the drawing layer (kit.draw.js): K.plot and K.geo, in a headless browser.

usage: python3 dev/test_draw.py        (dev/test_kit.py runs these too)
The layer turns a short spec into an SVG drawn at one unit per pixel, with the app's text classes.
"""
import sys, re, json, pathlib, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SHELL = (REPO / 'dev' / 'shell.css').read_text()
CDN = re.compile(r'https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^/]+/(.+)$')
HEAD = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@t/kit.min.css">'
FULL = '<script src="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@t/kit.full.min.js"></script>'
fails = 0

PLOT = HEAD + '''<div class="k"><svg class="k-draw" id="p" viewBox="0 0 560 320"></svg>
<div class="k-field"><label for="tau">tau</label><input type="range" id="tau" name="tau" min="1" max="4" step="1" value="2"><output data-out="tau">2</output></div></div>''' + FULL + '''
<script>K.plot('#p', o => ({x: [0, 10], y: [0, 6], xl: 't (s)', yl: 'v (V)',
  fn: [[t => 5 * (1 - Math.exp(-t / o.tau)), 'v(t)'], [t => 5 * Math.exp(-t / o.tau), 'i(t)']],
  hl: [[5, '5 V']], vl: [[o.tau, 'tau']], pt: [[o.tau, 5 * (1 - 1 / Math.E), '63%']], area: [[0, 0, o.tau]]}))</script>'''
LOGX = HEAD + '<div class="k"><svg class="k-draw" id="p" viewBox="0 0 560 320"></svg></div>' + FULL + '''
<script>K.plot('#p', {x: [10, 100000], y: [-40, 0], xlog: true, xl: 'f (Hz)', yl: 'gain (dB)', fn: [[f => -10 * Math.log10(1 + (f / 1000) ** 2), 'low-pass']]})</script>'''
POLE = HEAD + '<div class="k"><svg class="k-draw" id="p" viewBox="0 0 560 320"></svg></div>' + FULL + '''
<script>K.plot('#p', {x: [0, 10], y: [-5, 5], fn: [[x => 1 / (x - 5)]]})</script>'''
GEO = HEAD + '<div class="k"><svg class="k-draw" id="g" viewBox="0 0 440 300"></svg></div>' + FULL + '''
<script>K.geo('#g', {x: [-1, 5], y: [-1, 4], axes: true, vec: [[0, 0, 4, 1, 'a'], [0, 0, 2, 3, 'b', 'acc']],
  seg: [[2, 3, 2.588, 0.647, '', 'dash']], ang: [[0, 0, 14.04, 56.31, 'θ']], pt: [[2, 3, 'P']], pins: [[4, 1]]})</script>'''
RIGHT = HEAD + '<div class="k"><svg class="k-draw" id="g" viewBox="0 0 440 300"></svg></div>' + FULL + '''
<script>K.geo('#g', {x: [-1, 3], y: [-1, 3], vec: [[0, 0, 2, 0, 'u'], [0, 0, 0, 2, 'v']], ang: [[0, 0, 0, 90]]})</script>'''
MORE = HEAD + '<div class="k"><svg class="k-draw" id="p" viewBox="0 0 560 320"></svg></div>' + FULL + '''
<script>K.plot('#p', {x: [0, 4], y: [0, 10], data: [[[[1, 1], [2, 4], [3, 9]], 'samples']], seg: [[0, 0, 2, 4, 'slope 2', 'dash']], pts: [[3.5, 5, 'old name']], text: [[3, 2, 'note']]})</script>'''
SHAPES = HEAD + '<div class="k"><svg class="k-draw" id="g" viewBox="0 0 440 300"></svg></div>' + FULL + '''
<script>K.geo('#g', {x: [-1, 4], y: [-1, 3], poly: [[[[0, 0], [2, 0], [2, 1]], 'fill']], circle: [[1, 1, 1]], fn: [[x => x * x / 2, 'half square', 'acc']],
  path: [[[[0, 2], [1, 2.5], [3, 1]], 'dash']], text: [[3, 2.5, 'hello']]})</script>'''
AUTO = HEAD + '<div class="k"><svg class="k-draw" id="g" viewBox="0 0 440 300"></svg></div>' + FULL + '''
<script>K.geo('#g', {vec: [[0, 0, 30, 10, 'far']], pt: [[-10, 20, 'Q']]})</script>'''
OWN = HEAD + '<div class="k"><svg class="k-draw" id="g" viewBox="0 0 440 60"></svg><div class="k-field"><label for="n">n</label><input type="range" id="n" name="n" min="1" max="5" value="2"><output data-out="n">2</output></div></div>' + FULL + '''
<script>K.figure('boxes', (el, sp, W, d) => { el.setAttribute('viewBox', '0 0 ' + W + ' 40'); let g = '';
  for (let i = 0; i < sp.n; i++) g += '<rect class="' + d.cls('acc') + '" x="' + (4 + i * 30) + '" y="4" width="24" height="24"/>'; el.innerHTML = g; });
K.boxes('#g', o => ({n: o.n}))</script>'''
def curve(spec, kind='plot', box='560 320'):
    return HEAD + '<div class="k"><svg class="k-draw" id="c" viewBox="0 0 ' + box + '"></svg></div>' + FULL + '<script>window.N = 0; K.' + kind + "('#c', " + spec + ')</script>'
WEAK = curve('{x: [0, 4], y: [-10, 10], fn: [[x => 0.1 / (x - 2)]]}')
STEP = curve('{x: [0.5, 3.5], y: [0, 4], fn: [[x => Math.floor(x)]]}')
STEEP = curve('{x: [0, 4], y: [-1.2, 1.2], fn: [[x => Math.tanh(200 * (x - 2))], [x => 0.5 * Math.tanh(5000 * (x - 2))]]}')
PEAK = curve('{x: [0, 4], y: [0, 1.1], fn: [[x => 1 / (1 + ((x - 2.003) / 0.004) ** 2)]]}')
ROOT = curve('{x: [-1.003, 4], y: [0, 2.2], fn: [[x => Math.sqrt(x)]]}')
WILD = curve('{x: [0, 4], y: [-10, 10], fn: [[x => (N++, x < 1 ? Math.sin(1e6 * x) : 0.1 / (x - 3))]]}')
GAPS = curve('{x: [0, 5], y: [0, 5], data: [[[[0, 1], [1, 2], [2, null], [3, 3], [4, 4]]]]}')
GPOLE = curve('{x: [-3, 3.1], y: [-3, 3], axes: true, fn: [[x => 1 / x, "", "acc"]]}', 'geo', '440 300')
def he(spec, kind='plot'):
    return HEAD + '<div class="k" dir="rtl"><svg class="k-draw" id="c" viewBox="0 0 560 320"></svg></div>' + FULL + "<script>K." + kind + "('#c', " + spec + ')</script>'
HEB = he("{x: [0, 10], y: [0, 6], xl: 'זמן (שניות)', yl: 'מתח (V)', fn: [[t => 5 * (1 - Math.exp(-t / 2)), 'מתח הקבל']], hl: [[5, 'מתח המקור, 5 V']], pt: [[2, 3.16, '63% אחרי τ']]}")
HEBG = he("{x: [-1, 5], y: [-1, 4], vec: [[0, 0, 4, 1, 'כוח'], [0, 0, 2, 3, 'b', 'acc']], pt: [[2, 3, 'נקודה P']], text: [[4, 3.5, 'מישור xy']]}", 'geo')
LOOSEP = curve("{x: [0, 4], y: [0, 10], fn: [x => x * x, 'square'], hl: [5, 'five'], vl: [2, 'two'], pt: [2, 4, 'P'], seg: [0, 0, 1, 8], area: [0, 1, 2], text: [3, 2, 'note']}")
LOOSEF = curve("{x: [0, 4], y: [0, 10], fn: x => x * x, data: [[[1, 2], [2, 3], [3, 7]], 'three']}")
LOOSEG = curve("{x: [-1, 3], y: [-1, 3], vec: [0, 0, 2, 1, 'a'], seg: [0, 0, 1, 2], pt: [1, 1, 'Q'], ang: [0, 0, 0, 45, 'θ'], pins: [2, 2], poly: [[[0, 0], [1, 0], [1, 1]], 'fill'], circle: [1, 1, 0.5], path: [[[0, 2], [1, 2.5]], 'dash'], fn: [x => x / 2, 'half']}", 'geo', '440 300')
AUTOY = curve("{x: [0, 10], fn: [[t => 5 * (1 - Math.exp(-t / 2)), 'v']]}")
AUTOD = curve("{x: [0, 4], data: [[[[1, 12.3], [2, 15.1], [3, 14.2]]]]}")
AUTOZ = curve("{x: [0, 4], data: [[[[1, 3], [2, 6], [3, 9.7]]]]}")
AUTOP = curve("{x: [0, 10], fn: [[x => 1 / (x - 5.01)]]}")
AUTON = curve("{x: [0, 6.3], fn: [[x => Math.sin(x)]]}")
PARAM = curve("{x: [-2, 2], y: [-2, 2], axes: ['Re', 'Im'], curve: [[t => [Math.cos(t), Math.sin(t)], 0, Math.PI, 'half turn', 'acc'], [t => [t, t * t - 1.5]]]}", 'geo', '440 300')
PARAUTO = curve("{curve: [t => [3 * Math.cos(t), 2 * Math.sin(t)], 0, 6.2832]}", 'geo', '440 300')
BROKEN = curve("{x: [0, 1], y: [0, 1], fn: [[x => nope(x)]]}")
FIELD = HEAD + '<div class="k"><svg class="k-draw" id="g" viewBox="0 0 440 300"></svg></div>' + FULL + '''
<script>K.geo('#g', {x: [0, 3], y: [0, 2], field: [(x, y) => [1, 0], 1]})</script>'''

def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f'\n       got  {json.dumps(got, ensure_ascii=False)}\n       want {json.dumps(want, ensure_ascii=False)}'))

BARE = False

def route(r):
    m = CDN.match(r.request.url)
    if m and BARE and m.group(1).endswith('.css'):
        return r.abort()
    if m and (REPO / m.group(1)).is_file():
        f = REPO / m.group(1)
        return r.fulfill(status=200, content_type='text/css' if f.suffix == '.css' else 'application/javascript', body=f.read_text())
    return r.abort() if r.request.url.startswith('http') else r.continue_()

def page(b, html, width=680, mode='light'):
    pg = b.new_page(viewport={'width': width + 32, 'height': 900})
    pg.route('**/*', route)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'
    f.write_text(f"<!doctype html><html data-mode='{mode}'><head><meta charset='utf-8'><style>{SHELL}</style></head>"
                 f"<body><div id='w' style='width:{width}px'>{html}</div></body></html>")
    pg.goto(f.as_uri(), wait_until='load'); pg.wait_for_timeout(250)
    pg._errs = errs
    raw = pg.evaluate
    def safe(js, *a):
        try:
            return raw(js, *a)
        except Exception as e:
            return 'error: ' + str(e).split('\n')[0][:150]
    pg.evaluate = safe
    return pg

# helpers that run in the page
LIB = '''
window.T = {
  s: document.querySelector('svg.k-draw'),
  box(e) { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; },
  texts(c) { return [...this.s.querySelectorAll('text' + (c ? '.' + c : ''))].map(t => t.textContent); },
  size() { return [this.s.viewBox.baseVal.width, Math.round(this.s.getBoundingClientRect().width)]; },
  pts(sel) { const d = this.s.querySelector(sel).getAttribute('d'); return (d.match(/-?\\d+(\\.\\d+)?/g) || []).map(Number); },
  segs(sel) { const d = this.s.querySelector(sel).getAttribute('d'), out = []; let p = null;
    for (const m of d.matchAll(/([ML])(-?[\\d.]+) (-?[\\d.]+)/g)) { const q = [+m[2], +m[3]]; if (m[1] === 'L' && p) out.push([p[0], p[1], q[0], q[1]]); p = q; } return out; },
  runs(sel) { return (this.s.querySelector(sel).getAttribute('d').match(/M/g) || []).length; },
  over(sel, x) { return this.segs(sel).filter(q => (q[0] - x) * (q[2] - x) < 0 || (q[0] === x && q[2] === x)).length; },
  near(sel, x, y) { const n = this.pts(sel); let m = 1e9; for (let i = 0; i + 1 < n.length; i += 2) m = Math.min(m, Math.hypot(n[i] - x, n[i + 1] - y)); return m; },
  overlap() { const b = [...this.s.querySelectorAll('text')].map(t => [t.textContent, this.box(t)]), out = []; if (!b.length) return ['no text drawn'];
    b.forEach(([s, a], i) => b.slice(i + 1).forEach(([v, c]) => { if (a[0] < c[2] && c[0] < a[2] && a[1] < c[3] && c[1] < a[3]) out.push(s + ' / ' + v); })); return out; },
  spill() { const r = this.box(this.s), out = []; if (!this.s.querySelector('path,circle,text')) return ['nothing drawn'];
    [...this.s.querySelectorAll('path,line,circle,rect,text,polygon,polyline')].forEach(e => { if (e.closest('clipPath,defs') || e.closest('[clip-path]')) return; const b = this.box(e);
      if (b[0] < r[0] - 1.5 || b[1] < r[1] - 1.5 || b[2] > r[2] + 1.5 || b[3] > r[3] + 1.5) out.push(e.tagName + '.' + e.getAttribute('class')); }); return out; },
  unclassed() { if (!this.s.querySelector('text')) return -1; return [...this.s.querySelectorAll('text')].filter(t => !/(^| )(t|ts|th)( |$)/.test(t.getAttribute('class') || '')).length; },
  crosses(label, lines) { const t = [...this.s.querySelectorAll('text')].find(e => e.textContent === label); if (!t) return 'no label ' + label;
    const o = this.s.getBoundingClientRect(), b = this.box(t).map((v, i) => v - (i % 2 ? o.top : o.left)), hit = [];
    lines.forEach(([x1, y1, x2, y2], n) => { for (let i = 0; i <= 200; i++) { const x = x1 + (x2 - x1) * i / 200, y = y1 + (y2 - y1) * i / 200;
      if (x > b[0] && x < b[2] && y > b[1] && y < b[3]) { hit.push(n); break; } } }); return hit; },
};
'''

def main():
    with sync_playwright() as p:
        b = p.chromium.launch()

        pg = page(b, PLOT); pg.evaluate(LIB)
        check('plot: drawn at one unit per pixel', pg.evaluate('T.size()'), [560, 560])
        check('plot: x ticks are round numbers', pg.evaluate("T.texts('d-xt')"), ['0', '2', '4', '6', '8', '10'])
        check('plot: y ticks are round numbers', pg.evaluate("T.texts('d-yt')"), ['0', '1', '2', '3', '4', '5', '6'])
        check('plot: the curve goes through f(2)', pg.evaluate("T.near('path.d-s1.d-fn', T.s._k.X(2), T.s._k.Y(5 * (1 - Math.exp(-1)))) < 1.2"), True)
        check('plot: a second series gets its own color and a dash', pg.evaluate("(() => { const a = getComputedStyle(T.s.querySelector('path.d-s1.d-fn')), c = getComputedStyle(T.s.querySelector('path.d-s2.d-fn')); return [a.stroke !== c.stroke, a.strokeDasharray, c.strokeDasharray !== 'none']; })()"), [True, 'none', True])
        check('plot: series color in light mode', pg.evaluate("getComputedStyle(T.s.querySelector('path.d-s1.d-fn')).stroke"), 'rgb(37, 125, 224)')
        check('plot: each series is named at its right end', pg.evaluate("[T.texts('d-sl'), [...T.s.querySelectorAll('text.d-sl')].every(t => +t.getAttribute('x') >= T.s._k.X(10))]"), [['v(t)', 'i(t)'], True])
        check('plot: reference lines carry their labels', pg.evaluate("[T.texts('d-rl').sort(), T.s.querySelectorAll('path.d-ref').length, getComputedStyle(T.s.querySelector('path.d-ref')).strokeDasharray]"), [['5 V', 'tau'], 2, '6px, 4px'])
        check('plot: the point sits on the curve', pg.evaluate("(() => { const c = T.s.querySelector('circle.d-pt'); return [Math.abs(c.getAttribute('cx') - T.s._k.X(2)) < 1, Math.abs(c.getAttribute('cy') - T.s._k.Y(5 * (1 - 1 / Math.E))) < 1]; })()"), [True, True])
        check('plot: the point label stays off both curves', pg.evaluate("(() => { const k = T.s._k, f = [t => 5 * (1 - Math.exp(-t / 2)), t => 5 * Math.exp(-t / 2)], L = []; f.forEach(g => { for (let i = 0; i < 100; i++) { const a = i / 10, c = (i + 1) / 10; L.push([k.X(a), k.Y(g(a)), k.X(c), k.Y(g(c))]); } }); return T.crosses('63%', L); })()"), [])
        check('plot: no two labels overlap', pg.evaluate('T.overlap()'), [])
        check('plot: nothing spills past the drawing', pg.evaluate('T.spill()'), [])
        check('plot: every text carries one of the app text classes', pg.evaluate('T.unclassed()'), 0)
        check('plot: the area runs from 0 to tau under the first curve', pg.evaluate("(() => { const a = T.box(T.s.querySelector('path.d-area')), o = T.s.getBoundingClientRect(), k = T.s._k; return [Math.abs(a[0] - o.left - k.X(0)) < 1.5, Math.abs(a[2] - o.left - k.X(2)) < 1.5]; })()"), [True, True])
        check('plot: labelled for screen readers', pg.evaluate("[T.s.getAttribute('role'), /v\\(t\\)/.test(T.s.getAttribute('aria-label')), /t \\(s\\)/.test(T.s.getAttribute('aria-label'))]"), ['img', True, True])
        pg.evaluate("(() => { const e = document.getElementById('tau'); e.value = 4; e.dispatchEvent(new Event('input', {bubbles: true})); })()")
        check('plot: redraws when a slider moves', pg.evaluate("Math.abs(T.s.querySelector('circle.d-pt').getAttribute('cx') - T.s._k.X(4)) < 1"), True)
        pg.evaluate("document.getElementById('w').style.width = '400px'"); pg.wait_for_timeout(200)
        check('plot: redraws at the new width when its box changes', pg.evaluate('T.size()'), [400, 400])
        check('plot: no script errors', pg._errs, [])

        pg = page(b, PLOT, mode='dark'); pg.evaluate(LIB)
        check('plot: series color in dark mode', pg.evaluate("getComputedStyle(T.s.querySelector('path.d-s1.d-fn')).stroke"), 'rgb(51, 140, 237)')

        pg = page(b, PLOT, width=361); pg.evaluate(LIB)
        check('plot: on a phone it is still one unit per pixel, with 12 px text', pg.evaluate("[T.size(), getComputedStyle(T.s.querySelector('text.d-xt')).fontSize]"), [[361, 361], '12px'])
        check('plot: phone labels do not overlap or spill', pg.evaluate('[T.overlap(), T.spill()]'), [[], []])

        pg = page(b, LOGX); pg.evaluate(LIB)
        check('plot: a log axis ticks at the decades', pg.evaluate("T.texts('d-xt')"), ['10', '100', '1k', '10k', '100k'])
        check('plot: one series needs no name at its end unless given, and this one is given', pg.evaluate("T.texts('d-sl')"), ['low-pass'])

        pg = page(b, POLE); pg.evaluate(LIB)
        check('plot: a curve is not joined across a pole', pg.evaluate("(T.s.querySelector('path.d-fn').getAttribute('d').match(/M/g) || []).length >= 2"), True)

        pg = page(b, GEO); pg.evaluate(LIB)
        check('geo: one unit is the same length both ways', pg.evaluate("(() => { const k = T.s._k; return Math.abs((k.X(1) - k.X(0)) - (k.Y(0) - k.Y(1))) < 0.01; })()"), True)
        check('geo: a vector ends at its tip, with a head', pg.evaluate("(() => { const v = T.s.querySelectorAll('path.d-vec'), k = T.s._k; return [v.length, T.near('path.d-vec', k.X(4), k.Y(1)) < 0.2, (v[0].getAttribute('d').match(/M/g) || []).length >= 2]; })()"), [2, True, True])
        check('geo: the angle arc sits between its two directions', pg.evaluate("(() => { const n = T.pts('path.d-ang'), k = T.s._k, a = (x, y) => Math.round(Math.atan2(k.Y(0) - y, x - k.X(0)) * 180 / Math.PI); return [a(n[0], n[1]), a(n[n.length - 2], n[n.length - 1])]; })()"), [14, 56])
        check('geo: labels stay off the lines', pg.evaluate("(() => { const k = T.s._k, L = [[k.X(0), k.Y(0), k.X(4), k.Y(1)], [k.X(0), k.Y(0), k.X(2), k.Y(3)], [k.X(2), k.Y(3), k.X(2.588), k.Y(0.647)]]; return [T.crosses('a', L), T.crosses('b', L), T.crosses('θ', L), T.crosses('P', L)]; })()"), [[], [], [], []])
        check('geo: no two labels overlap, nothing spills', pg.evaluate('[T.overlap(), T.spill()]'), [[], []])
        check('geo: points and numbered pins land where they are put', pg.evaluate("(() => { const k = T.s._k, c = T.s.querySelector('circle.d-pt'), p = T.s.querySelector('g.d-pin'); return [Math.abs(c.getAttribute('cx') - k.X(2)) < 0.2, Math.abs(c.getAttribute('cy') - k.Y(3)) < 0.2, p.querySelector('text').textContent, Math.abs(p.querySelector('circle').getAttribute('cx') - k.X(4)) < 0.2]; })()"), [True, True, '1', True])
        check('geo: the axes tick at whole numbers', pg.evaluate("[T.texts('d-xt'), T.texts('d-yt')]"), [['1', '2', '3', '4'], ['1', '2', '3']])
        check('geo: every text carries one of the app text classes', pg.evaluate('T.unclassed()'), 0)
        check('geo: no script errors', pg._errs, [])

        pg = page(b, RIGHT); pg.evaluate(LIB)
        check('geo: a right angle gets a square corner, not an arc', pg.evaluate("/A/.test(T.s.querySelector('path.d-ang').getAttribute('d'))"), False)

        pg = page(b, FIELD); pg.evaluate(LIB)
        check('geo: a field draws one arrow per grid point', pg.evaluate("T.s.querySelectorAll('path.d-fld').length"), 12)

        pg = page(b, WEAK); pg.evaluate(LIB)
        check('curve: a weak pole is not joined either', pg.evaluate("[T.segs('path.d-fn').length > 50, T.over('path.d-fn', T.s._k.X(2))]"), [True, 0])
        check('curve: nothing is drawn far outside the plot', pg.evaluate("T.pts('path.d-fn').every(v => Math.abs(v) < 2000)"), True)
        check('curve: it runs to the edge on both sides of a pole', pg.evaluate("(() => { const k = T.s._k, n = T.segs('path.d-fn'), x = k.X(2); return [n.some(q => q[2] < x && q[3] >= k.Y(-10)), n.some(q => q[0] > x && q[1] <= k.Y(10))]; })()"), [True, True])
        pg = page(b, STEP); pg.evaluate(LIB)
        check('curve: a step is drawn as separate levels', pg.evaluate("(() => { const n = T.segs('path.d-fn'); return [T.runs('path.d-fn'), n.length > 20, n.every(q => Math.abs(q[3] - q[1]) < 0.5)]; })()"), [4, True, True])
        check('curve: each level reaches the jump', pg.evaluate("(() => { const k = T.s._k, n = T.segs('path.d-fn'), x = k.X(2), at = y => n.some(q => Math.abs(q[2] - x) < 0.6 && Math.abs(q[3] - k.Y(y)) < 0.5 || Math.abs(q[0] - x) < 0.6 && Math.abs(q[1] - k.Y(y)) < 0.5); return [at(1), at(2)]; })()"), [True, True])
        pg = page(b, STEEP); pg.evaluate(LIB)
        check('curve: a steep curve stays in one piece, however steep', pg.evaluate("[[...T.s.querySelectorAll('path.d-fn')].map(e => (e.getAttribute('d').match(/M/g) || []).length), T.near('path.d-fn', T.s._k.X(2), T.s._k.Y(0)) < 6]"), [[1, 1], True])
        pg = page(b, PEAK); pg.evaluate(LIB)
        check('curve: a narrow peak keeps its height', pg.evaluate("(() => { const k = T.s._k, n = T.pts('path.d-fn'); let top = 1e9; for (let i = 1; i < n.length; i += 2) top = Math.min(top, n[i]); return top <= k.Y(0.97); })()"), True)
        pg = page(b, ROOT); pg.evaluate(LIB)
        check('curve: it starts where the function starts', pg.evaluate("T.near('path.d-fn', T.s._k.X(0), T.s._k.Y(0)) < 1"), True)
        pg = page(b, WILD); pg.evaluate(LIB)
        check('curve: a wild stretch costs a bounded amount of work', pg.evaluate("[N > 100, N < 12000, T.segs('path.d-fn').length < 12000]"), [True, True, True])
        check('curve: and leaves enough for a pole further along', pg.evaluate("(() => { const k = T.s._k, n = T.segs('path.d-fn'), x = k.X(3); return [T.over('path.d-fn', x), n.some(q => q[2] < x && q[3] >= k.Y(-10)), n.some(q => q[0] > x && q[1] <= k.Y(10))]; })()"), [0, True, True])
        pg = page(b, GAPS); pg.evaluate(LIB)
        check('curve: a data series breaks at a missing value', pg.evaluate("[T.runs('path.d-fn'), T.segs('path.d-fn').length, T.s.querySelectorAll('circle.d-pt').length]"), [2, 2, 4])
        check('curve: no script errors', pg._errs, [])
        pg = page(b, GPOLE); pg.evaluate(LIB)
        check('geo: a curve is not joined across a pole', pg.evaluate("[T.segs('path.d-fn').length > 30, T.over('path.d-fn', T.s._k.X(0))]"), [True, 0])
        check('geo: a curve stops at the edge of the window', pg.evaluate("(() => { const k = T.s._k, n = T.pts('path.d-fn'), y = []; for (let i = 1; i < n.length; i += 2) y.push(n[i]); return [Math.min(...y) >= k.Y(3) - 0.5, Math.max(...y) <= k.Y(-3) + 0.5, Math.min(...y) < k.Y(3) + 1.5, Math.max(...y) > k.Y(-3) - 1.5, T.spill()]; })()"), [True, True, True, True, []])

        global BARE
        BARE = True
        pg = page(b, PLOT); pg.evaluate(LIB)
        check('bare: with no stylesheet yet, a drawing is thin lines and no black shapes', pg.evaluate("(() => { const cs = s => { const e = T.s.querySelector(s), c = getComputedStyle(e); return [c.fill, c.stroke !== 'none']; }; return [document.querySelectorAll('link[data-kit-css]').length > 0, getComputedStyle(document.querySelector('.k')).display, cs('path.d-fn'), cs('path.d-area'), cs('circle.d-pt'), cs('path.d-grid')]; })()"),
              [True, 'block', ['none', True], ['none', True], ['none', True], ['none', True]])
        BARE = False

        pg = page(b, MORE); pg.evaluate(LIB)
        check('plot: a data series draws its points and joins them', pg.evaluate("(() => { const k = T.s._k, c = [...T.s.querySelectorAll('circle.d-pt')].filter(e => e.getAttribute('r') === '3'); return [c.length, Math.abs(c[1].getAttribute('cx') - k.X(2)) < 0.2, Math.abs(c[1].getAttribute('cy') - k.Y(4)) < 0.2, T.near('path.d-fn', k.X(3), k.Y(9)) < 0.2]; })()"), [3, True, True, True])
        check('plot: a segment runs between its two points', pg.evaluate("(() => { const k = T.s._k; return [T.near('path.d-seg', k.X(0), k.Y(0)) < 0.2, T.near('path.d-seg', k.X(2), k.Y(4)) < 0.2]; })()"), [True, True])
        check('plot: a segment takes a label and a style, as in a diagram', pg.evaluate("(() => { const k = T.s._k; return [T.s.querySelector('path.d-seg').classList.contains('d-dash'), T.crosses('slope 2', [[k.X(0), k.Y(0), k.X(2), k.Y(4)]])]; })()"), [True, []])
        check('plot: the old name for points still works', pg.evaluate("[T.texts().includes('old name'), T.s.querySelectorAll('circle.d-pt').length]"), [True, 4])
        check('plot: free text sits where it is put', pg.evaluate("(() => { const k = T.s._k, t = [...T.s.querySelectorAll('text')].find(e => e.textContent === 'note'); return !!t && Math.abs(t.getAttribute('x') - k.X(3)) < 0.2; })()"), True)

        pg = page(b, SHAPES); pg.evaluate(LIB)
        check('geo: a filled shape has its corners where they are put', pg.evaluate("(() => { const k = T.s._k, e = T.s.querySelector('path.d-shape'); return [T.near('path.d-shape', k.X(2), k.Y(1)) < 0.2, getComputedStyle(e).fill !== 'none']; })()"), [True, True])
        check('geo: a circle has its radius in the same scale', pg.evaluate("(() => { const k = T.s._k, c = T.s.querySelector('circle.d-shape'); return [Math.abs(c.getAttribute('r') - k.s) < 0.2, Math.abs(c.getAttribute('cx') - k.X(1)) < 0.2]; })()"), [True, True])
        check('geo: a curve goes through its values', pg.evaluate("(() => { const k = T.s._k; return T.near('path.d-fn', k.X(2), k.Y(2)) < 1.2; })()"), True)
        check('geo: a path goes through its points', pg.evaluate("(() => { const k = T.s._k, e = [...T.s.querySelectorAll('path.d-seg')].find(x => x.classList.contains('d-dash')); if (!e) return 'no path'; const n = (e.getAttribute('d').match(/-?\\d+(\\.\\d+)?/g) || []).map(Number); return [n.length, Math.abs(n[2] - k.X(1)) < 0.2, Math.abs(n[3] - k.Y(2.5)) < 0.2]; })()"), [6, True, True])
        check('geo: a curve leaving the window is cut there', pg.evaluate("(() => { const k = T.s._k, n = T.pts('path.d-fn'), y = []; for (let i = 1; i < n.length; i += 2) y.push(n[i]); return [Math.min(...y) >= k.Y(3) - 0.5, Math.min(...y) < k.Y(3) + 1.5]; })()"), [True, True])
        check('geo: a curve takes a name and a style, as in a plot', pg.evaluate("[T.texts().includes('half square'), T.s.querySelector('path.d-fn').classList.contains('d-acc'), T.spill(), T.overlap()]"), [True, True, [], []])
        check('geo: free text sits where it is put', pg.evaluate("(() => { const k = T.s._k, t = [...T.s.querySelectorAll('text')].find(e => e.textContent === 'hello'); return !!t && Math.abs(t.getAttribute('x') - k.X(3)) < 0.2; })()"), True)

        pg = page(b, AUTO); pg.evaluate(LIB)
        check('geo: with no window given, everything still fits', pg.evaluate("(() => { const k = T.s._k; return [k.X(-10) > 0, k.X(30) < k.W, k.Y(20) > 0, k.Y(0) < k.H, T.spill(), T.texts().sort()]; })()"), [True, True, True, True, [], ['Q', 'far']])

        pg = page(b, OWN); pg.evaluate(LIB)
        check('figure: a widget can add its own kind of drawing', pg.evaluate("[typeof K.boxes, T.s.querySelectorAll('rect').length, T.size()]"), ['function', 2, [560, 560]])
        pg.evaluate("(() => { const e = document.getElementById('n'); e.value = 4; e.dispatchEvent(new Event('input', {bubbles: true})); })()")
        check('figure: it redraws with the controls like the built-in kinds', pg.evaluate("T.s.querySelectorAll('rect').length"), 4)

        HEBREW = "(() => { const k = T.s._k, he = [...T.s.querySelectorAll('text')].filter(e => /[\\u0590-\\u05ff]/.test(e.textContent)); return [he.length, he.every(e => e.getAttribute('direction') === 'rtl'), getComputedStyle(he[0]).fontFamily.split(',')[0].trim(), T.spill(), T.overlap()]; })()"
        pg = page(b, HEB); pg.evaluate(LIB)
        check('hebrew: labels read right to left, in the widget font, inside the drawing', pg.evaluate(HEBREW), [5, True, 'Heebo', [], []])
        check('hebrew: a label still sits where the placer put it', pg.evaluate("(() => { const k = T.s._k, o = T.s.getBoundingClientRect(), box = s => { const e = [...T.s.querySelectorAll('text')].find(x => x.textContent === s); const b = T.box(e); return [b[0] - o.left, b[2] - o.left]; }; const n = box('מתח הקבל'), y = box('מתח (V)'); return [n[0] >= k.X(10) + 2, y[0] >= 0, y[1] < 80, T.crosses('מתח המקור, 5 V', [[k.X(0), k.Y(5), k.X(10), k.Y(5)]]), T.crosses('63% אחרי τ', [[k.X(2) - 4, k.Y(3.16), k.X(2) + 4, k.Y(3.16)]])]; })()"), [True, True, True, [], []])
        check('hebrew: a number keeps its unit after it, as one piece', pg.evaluate("(() => { const e = [...T.s.querySelectorAll('text')].find(x => x.textContent === 'מתח המקור, 5 V'), s = e.textContent, at = c => e.getStartPositionOfChar(s.indexOf(c)).x; return [at('5') < at('V'), at('V') < at('מ'), T.crosses('מתח המקור, 5 V', [[T.s._k.X(0), T.s._k.Y(5), T.s._k.X(10), T.s._k.Y(5)]])]; })()"), [True, True, []])
        pg = page(b, HEBG); pg.evaluate(LIB)
        check('hebrew: the same in a diagram', pg.evaluate(HEBREW), [3, True, 'Heebo', [], []])
        check('hebrew: no script errors', pg._errs, [])

        pg = page(b, LOOSEP); pg.evaluate(LIB)
        check('loose: one item may be given without the outer list', pg.evaluate("[T.runs('path.d-fn'), T.texts().filter(s => ['square', 'five', 'two', 'P', 'note'].includes(s)).sort(), T.s.querySelectorAll('path.d-ref').length, T.s.querySelectorAll('path.d-seg').length, T.s.querySelectorAll('path.d-area').length, T.s.querySelectorAll('circle.d-pt').length]"), [1, ['P', 'five', 'note', 'square', 'two'], 2, 1, 1, 1])
        pg = page(b, LOOSEF); pg.evaluate(LIB)
        check('loose: a bare function, and one data series', pg.evaluate("[T.s.querySelectorAll('path.d-fn').length, T.s.querySelectorAll('circle.d-pt').length, T.texts().includes('three')]"), [2, 3, True])
        check('loose: no script errors', pg._errs, [])
        pg = page(b, LOOSEG); pg.evaluate(LIB)
        check('loose: the same in a diagram', pg.evaluate("[T.s.querySelectorAll('path.d-vec').length, T.s.querySelectorAll('path.d-seg').length, T.s.querySelectorAll('circle.d-pt').length, T.s.querySelectorAll('path.d-ang').length, T.s.querySelectorAll('g.d-pin').length, T.s.querySelectorAll('path.d-shape').length, T.s.querySelectorAll('circle.d-shape').length, T.s.querySelectorAll('path.d-fn').length, T.texts().filter(s => ['a', 'Q', 'θ', 'half'].includes(s)).sort()]"), [1, 2, 1, 1, 1, 1, 1, 1, ['Q', 'a', 'half', 'θ']])
        check('loose: no script errors in a diagram', pg._errs, [])

        YT = "(() => { const v = T.texts('d-yt').map(s => parseFloat(s.replace('−', '-'))), k = T.s._k, n = T.pts('path.d-fn'); let lo = 1e9, hi = -1e9; for (let i = 1; i < n.length; i += 2) { lo = Math.min(lo, n[i]); hi = Math.max(hi, n[i]); } return [v[0], v[v.length - 1], v.length >= 3, lo >= k.Y(v[v.length - 1]) - 1, hi <= k.Y(v[0]) + 1]; })()"
        pg = page(b, AUTOY); pg.evaluate(LIB)
        check('range: with no y given, the plot starts at zero and leaves room on top', [pg.evaluate("T.s._k.y"), pg.evaluate(YT)], [[0, 6], [0, 6, True, True, True]])
        pg = page(b, AUTOD); pg.evaluate(LIB)
        check('range: measured points far from zero get a window around them', pg.evaluate("(() => { const y = T.s._k.y; return [y[0] >= 10 && y[0] <= 12.3, y[1] >= 15.1 && y[1] <= 18, T.texts('d-yt').length >= 3]; })()"), [True, True, True])
        pg = page(b, AUTOZ); pg.evaluate(LIB)
        check('range: values that start near zero get an axis from zero', pg.evaluate("(() => { const y = T.s._k.y; return [y[0], y[1] >= 9.7 && y[1] <= 12]; })()"), [0, True])
        pg = page(b, AUTOP); pg.evaluate(LIB)
        check('range: a pole does not decide the scale', pg.evaluate("(() => { const y = T.s._k.y; return [y[0] < 0 && y[0] >= -10, y[1] > 0 && y[1] <= 10]; })()"), [True, True])
        pg = page(b, AUTON); pg.evaluate(LIB)
        check('range: a curve around zero gets both signs', pg.evaluate("T.s._k.y"), [-1.5, 1.5])
        check('range: no script errors', pg._errs, [])

        pg = page(b, PARAM); pg.evaluate(LIB)
        check('geo: a curve given by a moving point goes where the point goes', pg.evaluate("(() => { const k = T.s._k, e = T.s.querySelectorAll('path.d-fn'), n = T.pts('path.d-fn'); return [e.length, e[0].classList.contains('d-acc'), T.near('path.d-fn', k.X(0), k.Y(1)) < 1, Math.hypot(n[0] - k.X(1), n[1] - k.Y(0)) < 0.2, Math.hypot(n[n.length - 2] - k.X(-1), n[n.length - 1] - k.Y(0)) < 0.2, T.texts().includes('half turn')]; })()"), [2, True, True, True, True, True])
        check('geo: the axes can be named', pg.evaluate("(() => { const k = T.s._k, o = T.s.getBoundingClientRect(), box = s => { const e = [...T.s.querySelectorAll('text')].find(x => x.textContent === s); if (!e) return [0, 0, 0, 0]; const b = T.box(e); return [b[0] - o.left, b[1] - o.top, b[2] - o.left, b[3] - o.top]; }; const re = box('Re'), im = box('Im'); return [re[0] > k.X(1.2), re[3] <= k.Y(0), im[1] < k.Y(1.4), im[0] >= k.X(0), T.spill(), T.overlap()]; })()"), [True, True, True, True, [], []])
        pg = page(b, PARAUTO); pg.evaluate(LIB)
        check('geo: such a curve sets the window when none is given', pg.evaluate("(() => { const k = T.s._k; return [k.x[0] < -3 && k.x[0] > -4.5, k.x[1] > 3 && k.x[1] < 4.5, k.y[0] < -2, k.y[1] > 2, T.spill(), T.s.querySelectorAll('path.d-fn').length]; })()"), [True, True, True, True, [], 1])

        pg = page(b, BROKEN); pg.evaluate(LIB)
        check('failure: a drawing that cannot be made says so, in the drawing', pg.evaluate("[T.texts().some(s => /nope/.test(s)), T.unclassed(), T.s.viewBox.baseVal.height < 80]"), [True, 0, True])

        pg = page(b, GEO, width=361, mode='dark'); pg.evaluate(LIB)
        check('geo: on a phone, in dark mode: one unit per pixel, lines not black, nothing overlaps or spills', pg.evaluate("[T.size(), getComputedStyle(T.s.querySelector('path.d-vec')).stroke !== 'rgb(0, 0, 0)', T.overlap(), T.spill()]"), [[361, 361], True, [], []])
        b.close()
    return fails

if __name__ == '__main__':
    n = main()
    print(f'{n} failed')
    sys.exit(n)
