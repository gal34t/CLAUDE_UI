"""Render a widget in several states of its controls, on one sheet, and check each state's drawings.

usage: python3 dev/states.py widget.html out/name "th=0,len=4" "th=180,len=1" [--width 361] [--mode dark]
Each state is a list of control=value pairs (the controls' name attributes). dev/preview.py shows a widget as it
opens; this shows what the sliders can do to it. For every <svg> it reports labels that overlap and shapes
that leave the drawing.
"""
import sys, re, pathlib, tempfile, argparse
from playwright.sync_api import sync_playwright
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('states', nargs='+')
ap.add_argument('--width', type=int, default=361); ap.add_argument('--mode', default='light')
a = ap.parse_args()
REPO = pathlib.Path(__file__).resolve().parent.parent
shell = (REPO / 'dev' / 'shell.css').read_text()
CDN = re.compile(r'https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^/]+/(.+)$')

def route(r):
    m = CDN.match(r.request.url)
    if m and (REPO / m.group(1)).is_file():
        f = REPO / m.group(1)
        return r.fulfill(status=200, content_type='text/css' if f.suffix == '.css' else 'application/javascript', body=f.read_text())
    return r.abort() if r.request.url.startswith('http') else r.continue_()

SET = """pairs => { for (const [k, v] of pairs) document.querySelectorAll('[name="' + k + '"]').forEach(el => {
  if (el.type === 'radio' || el.type === 'checkbox') el.checked = String(el.value) === v || v === 'true'; else el.value = v;
  el.dispatchEvent(new Event('input', {bubbles: true})); }); }"""
CHECK = """() => { const out = [];
  document.querySelectorAll('svg').forEach((s, n) => { const r = s.getBoundingClientRect(), box = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
    const t = [...s.querySelectorAll('text')].map(e => [e.textContent, box(e)]);
    t.forEach(([x, p], i) => t.slice(i + 1).forEach(([y, q]) => { if (p[0] < q[2] && q[0] < p[2] && p[1] < q[3] && q[1] < p[3]) out.push('svg ' + (n + 1) + ': labels overlap: ' + x + ' / ' + y); }));
    s.querySelectorAll('path,circle,rect,text').forEach(e => { if (e.closest('defs,[clip-path],[data-bleed]')) return; const b = box(e);
      if (b[0] < r.left - 1.5 || b[1] < r.top - 1.5 || b[2] > r.right + 1.5 || b[3] > r.bottom + 1.5) out.push('svg ' + (n + 1) + ': a <' + e.tagName + '> leaves the drawing'); }); });
  if (document.documentElement.scrollWidth > innerWidth) out.push('the page scrolls sideways');
  return [...new Set(out)]; }"""

pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
shots, bad = [], 0
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': a.width + 32, 'height': 900}, device_scale_factor=2)
    pg.route('**/*', route)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'
    f.write_text(f"<!doctype html><html data-mode='{a.mode}'><head><meta charset='utf-8'><style>{shell}</style><script>window.sendPrompt=()=>{{}}</script></head>"
                 f"<body><div id='w' style='width:{a.width}px'>{pathlib.Path(a.src).read_text()}</div></body></html>")
    pg.goto(f.as_uri(), wait_until='load'); pg.wait_for_timeout(250)
    for i, st in enumerate(a.states):
        pg.evaluate(SET, [x.split('=') for x in st.split(',')]); pg.wait_for_timeout(80)
        issues = pg.evaluate(CHECK)
        bad += len(issues)
        print(f'{st}: ' + ('clean' if not issues else '; '.join(issues)))
        name = f'{a.out}-{i}.png'
        pg.locator('#w').screenshot(path=name); shots.append(name)
    if errs: print('script errors:', errs); bad += len(errs)
    b.close()
ims = [Image.open(s) for s in shots]
ims = [im.resize((im.width // 2, im.height // 2)) for im in ims]
cols = min(len(ims), 6); rows = -(-len(ims) // cols)
w = max(i.width for i in ims); h = max(i.height for i in ims)
sheet = Image.new('RGB', (cols * (w + 12) - 12, rows * (h + 12) - 12), (128, 128, 128))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * (w + 12), (i // cols) * (h + 12)))
sheet.save(f'{a.out}-states.png')
for s in shots: pathlib.Path(s).unlink()
print(f'sheet: {a.out}-states.png {sheet.size}, {len(a.states)} states at {a.width} px, {a.mode}')
sys.exit(1 if bad else 0)
