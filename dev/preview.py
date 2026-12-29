"""Lint a widget fragment, render it in light and dark at desktop and phone width, save one contact sheet.

usage: python3 dev/preview.py widget.html out [--rtl] [--act script.js] [--widths 680,360] [--modes light,dark]
  --rtl   render inside a dir="rtl" page (for Hebrew widgets)
  --act   a JS file run in the first page after load; its return value is printed (use it to click and test)

The page is offline. Requests for the kit on the CDN are answered from this repo, and requests for the
Heebo font from dev/node_modules when it is installed (cd dev && npm install); every other request is blocked
and listed. dev/shell.css approximates the app's widget host: good for layout, contrast and wrapping,
while the app itself has the last word.
"""
import sys, re, json, pathlib, argparse, tempfile
from collections import Counter
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--rtl', action='store_true'); ap.add_argument('--act')
ap.add_argument('--widths', default='680,360'); ap.add_argument('--modes', default='light,dark')
ap.add_argument('--shell', default=str(HERE / 'shell.css')); ap.add_argument('--kit', default=str(REPO))
ap.add_argument('--vendor', default=str(HERE / 'node_modules'))
a = ap.parse_args()

LINT = r'''() => {
  const out = [], skip = 'defs,marker,clipPath,pattern,symbol,mask,[data-bleed]';
  document.querySelectorAll('svg[viewBox]').forEach((svg, n) => {
    if (svg.classList.contains('k-spark')) return;
    const r = svg.getBoundingClientRect(), k = r.width / svg.viewBox.baseVal.width;
    svg.querySelectorAll('path,line,polyline,polygon,rect,circle,ellipse,text').forEach(el => {
      if (el.closest(skip)) return;
      const e = el.getBoundingClientRect(); if (!e.width && !e.height) return;
      const cs = getComputedStyle(el), h = cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) * k / 2 : 0;
      if (e.left - h < r.left - 1 || e.top - h < r.top - 1 || e.right + h > r.right + 1 || e.bottom + h > r.bottom + 1)
        out.push(`svg ${n + 1}: a <${el.tagName}> spills past the viewBox (add data-bleed if intended)`);
    });
    const t = [...svg.querySelectorAll('text')].map(x => [x.textContent.trim().slice(0, 20), x.getBoundingClientRect()]);
    t.forEach(([s, a], i) => t.slice(i + 1).forEach(([v, b]) => {
      if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) out.push(`svg ${n + 1}: labels overlap: "${s}" / "${v}"`);
    }));
    if (svg.querySelector('text:not([class])')) out.push(`svg ${n + 1}: text without a t/ts/th class`);
  });
  const w = document.documentElement.scrollWidth;
  if (w > innerWidth) out.push(`page scrolls sideways (${w}px in ${innerWidth}px)`);
  const root = document.getElementById('w').getBoundingClientRect();
  document.querySelectorAll('#w *').forEach(el => {
    if (el.closest('svg') || el.closest('.sr-only') || el.closest('.k-pages,.k-scroll,.k-code') || el.matches('input')) return;
    const e = el.getBoundingClientRect(); if (!e.width || !e.height) return;
    if (e.right > root.right + 1 || e.left < root.left - 1) out.push(`<${el.tagName.toLowerCase()} class="${el.className}"> sticks out of the widget by ${Math.round(Math.max(e.right - root.right, root.left - e.left))}px`);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 11 && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) out.push(`text under 11px (${fs}px): "${el.textContent.trim().slice(0, 24)}"`);
  });
  return [...new Set(out)];
}'''

frag = pathlib.Path(a.src).read_text()
pathlib.Path(a.out).resolve().parent.mkdir(parents=True, exist_ok=True)
shell = pathlib.Path(a.shell).read_text()
kit = pathlib.Path(a.kit)
vendor = pathlib.Path(a.vendor)
issues, blocked = [], []

if re.search(r'(fill|stroke)="var\(', frag): issues.append('color set as an SVG attribute: use a class or style="fill:var(--x)"')
if '<!--' in frag or re.search(r'/\*.*?\*/', frag, re.S): issues.append('comment in the widget')
if re.search(r'font-weight:\s*(600|700|bold)', frag): issues.append('font weight above 500')
if re.search(r'position:\s*fixed', frag): issues.append('position:fixed collapses the widget')
if re.search(r'[\u2066-\u2069\u200e\u200f]', frag): issues.append('bidi control character in the widget')
if re.search(r'#[0-9a-fA-F]{3,8}\b', re.sub(r'<svg.*?</svg>', '', frag, flags=re.S)) and 'data-mode' not in frag:
    issues.append('hard-coded hex color outside an SVG with no dark variant')
rep = sum(len(s) * (c - 1) for s, c in Counter(re.findall(r'style="[^"]*"', frag)).items() if c > 1)
if rep > 500: issues.append(f'{rep} chars of repeated inline styles: move them into classes')

if (kit / 'kit.css').exists():
    known = set(re.findall(r'\.(k-[a-z0-9-]+)', (kit / 'kit.css').read_text())) | {'k'}
    used = set()
    for m in re.finditer(r'class=(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))', frag):
        used |= {c for c in (m.group(1) or m.group(2) or m.group(3)).split() if c == 'k' or c.startswith('k-')}
    for c in sorted(used - known): issues.append(f'class {c} is not in the kit')
    if used and 'CLAUDE_UI@' not in frag: issues.append('kit classes are used but the kit is not loaded')
    acts = {'out', 'show', 'on', 'mark', 'dim', 'var', 'step', 'set', 'send', 'go', 'submit', 'timer', 'count', 'page', 'changed', 'points', 'sort', 's', 'k',
            'title', 'lang', 'unit', 'd', 'v', 'l', 'tip', 'done', 'bleed', 'env'}
    for d in sorted(set(re.findall(r'\sdata-([a-z-]+)', frag)) - acts): issues.append(f'data-{d} is not something the kit reads')

FONTS = ''
if vendor.exists():
    def face(fam, f, w, rng=''):
        return f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{(vendor / f).as_uri()}') format('woff2');{rng}}}"
    FONTS = ''.join(face('Inter', f'@fontsource/inter/files/inter-latin-{w}-normal.woff2', w) for w in (400, 500))
    HEEBO = ''.join(face('Heebo', f'@fontsource/heebo/files/heebo-{s}-{w}-normal.woff2', w, r)
                    for w in (400, 500) for s, r in (('hebrew', 'unicode-range:U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F;'), ('latin', 'unicode-range:U+0000-00FF,U+2000-206F,U+2190-21FF;')))
    ICONS = f"<link rel='stylesheet' href='{(vendor / '@tabler/icons-webfont/dist/tabler-icons-outline.min.css').as_uri()}'>"
else:
    HEEBO, ICONS = '', ''

def route(r):
    u = r.request.url
    m = re.match(r'https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^/]+/(.+)$', u)
    if m and (kit / m.group(1)).is_file():
        f = kit / m.group(1)
        return r.fulfill(status=200, content_type='text/css' if f.suffix == '.css' else 'application/javascript', body=f.read_text())
    if 'fonts.googleapis.com' in u and 'Heebo' in u and HEEBO:
        return r.fulfill(status=200, content_type='text/css', body=HEEBO)
    if u.startswith('http'):
        blocked.append(u); return r.abort()
    return r.continue_()

authored = [t.strip() for t in re.findall(r'data-out=["\']?[\w.-]+["\']?[^>]*>([^<]*)<', frag)]
widths = [int(x) for x in a.widths.split(',')]
modes = a.modes.split(',')
shots, acted = [], None
tmp = pathlib.Path(tempfile.mkdtemp())
with sync_playwright() as p:
    b = p.chromium.launch()
    for mode in modes:
        for w in widths:
            pg = b.new_page(viewport={'width': w + 32, 'height': 900}, device_scale_factor=2)
            errs = []
            pg.route('**/*', route)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            d = ' dir="rtl"' if a.rtl else ''
            page = tmp / f'{mode}-{w}.html'
            page.write_text(f"<!doctype html><html data-mode='{mode}'{d}><head><meta charset='utf-8'><style>{FONTS}{shell}</style>{ICONS}"
                            "<script>window.__sent=[];window.sendPrompt=t=>window.__sent.push(t);window.openLink=u=>window.__sent.push('link:'+u);</script>"
                            f"</head><body><div id='w' style='width:{w}px'>{frag}</div></body></html>")
            pg.goto(page.as_uri(), wait_until='load')
            pg.wait_for_timeout(300)
            if mode == modes[0] and w == widths[0]:
                live = pg.evaluate("[...document.querySelectorAll('[data-out]')].map(e => e.textContent.trim())")
                for i, (x, y) in enumerate(zip(authored, live)):
                    if x != y: issues.append(f'data-out #{i + 1} is written as "{x}" but computes to "{y}": write the computed value')
                drawn = pg.evaluate("[...document.querySelectorAll('svg.k-draw')].map(s => [s.id || '?', s.viewBox.baseVal.width, s.viewBox.baseVal.height, /^This drawing failed/.test(s.textContent) ? s.textContent : ''])")
                for tag, (name, dw, dh, failed) in zip(re.findall(r'<svg\b[^>]*\bk-draw\b[^>]*>', frag), drawn):
                    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', tag)
                    if failed: issues.append(f'drawing #{name}: {failed}')
                    elif not m: issues.append(f'drawing #{name} holds no place while the widget streams: write viewBox="0 0 {dw:g} {dh:g}" on it')
                    elif dw == 560 and abs(float(m.group(2)) * dw / float(m.group(1)) - dh) > 10:
                        issues.append(f'drawing #{name} holds a place of {m.group(1)} by {m.group(2)} but is drawn {dw:g} by {dh:g}: write viewBox="0 0 {dw:g} {dh:g}"')
                if a.act:
                    acted = pg.evaluate(pathlib.Path(a.act).read_text())
                    pg.wait_for_timeout(200)
            issues += [f'{w}px: {m}' for m in pg.evaluate(LINT)] + [f'script error: {e}' for e in errs]
            f = f'{a.out}-{mode}-{w}.png'
            pg.locator('body').screenshot(path=f); shots.append(f); pg.close()
    b.close()

n = len(widths)
order = [shots[m * n + i] for i in range(n) for m in range(len(modes))]
ims = [Image.open(s) for s in order]
ims = [im.resize((im.width // 2, im.height // 2)) for im in ims]
sheet = Image.new('RGB', (sum(im.width for im in ims) + 16 * (len(ims) - 1), max(im.height for im in ims)), (128, 128, 128))
x = 0
for im in ims:
    sheet.paste(im, (x, 0)); x += im.width + 16
sheet.save(f'{a.out}-sheet.png')
print(f'{len(frag)} chars ({len(frag.encode())} bytes)')
print('\n'.join(dict.fromkeys(issues)) or 'lint: clean')
for u in dict.fromkeys(blocked): print('blocked (offline preview):', u)
if acted is not None: print('act:', json.dumps(acted, ensure_ascii=False, indent=1))
print(f'sheet: {a.out}-sheet.png ({sheet.width}x{sheet.height}), order: ' + ', '.join(f'{m} {w}' for w in widths for m in modes))
