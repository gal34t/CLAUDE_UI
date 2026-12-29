"""Build the gallery page: every gallery widget in its own frame, with a light and dark switch.

usage: python3 dev/gallery.py                 gallery/index.html, one file, frames load the kit from the CDN
       python3 dev/gallery.py --site DIR      a folder: index.html, one page per widget under w/, and the kit's
                                              own files beside them, for a host that blocks the CDN's GitHub paths

Frames and the page talk through messages only (height, mode, text sent to the chat), so the page also works
where the frames are not allowed to reach into each other.
"""
import re, html, pathlib, argparse

REPO = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument('--out', default=str(REPO / 'gallery' / 'index.html')); ap.add_argument('--site')
a = ap.parse_args()
SITE = pathlib.Path(a.site) if a.site else None

shell_src = (REPO / 'dev' / 'shell.css').read_text()
shell = re.sub(r'/\*.*?\*/', '', shell_src, flags=re.S).strip()
TITLES = {'01-stats': 'Stats and bars', '02-compare': 'Two options, side by side', '03-calculator': 'Linked controls', '04-steps': 'Timeline, checklist, steps',
          '05-figure': 'A stepped explainer', '06-form': 'A round of questions', '07-data': 'Data blocks', '08-more': 'More blocks',
          '09-figure': 'A drawing with captions', '10-hebrew': 'Right to left', '11-options': 'Options with a pick',
          '12-drawing': 'A hand-made drawing that sliders move', '13-plot': 'A graph from a spec', '14-vectors': 'A diagram from a spec',
          '15-drawing-with-the-layer': 'The hand-made drawing again, from a spec', '16-hebrew-plot': 'A graph, right to left'}
ICONS = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@3.64.0/dist/tabler-icons-outline.min.css">'
HEEBO = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500&display=swap">'
META = ('<meta name="claude:search" content="A gallery of the CLAUDE_UI kit: stackable blocks for the widgets Claude draws inside chat answers. '
        'Sample widgets, each in its own frame, with a light and dark switch: stat tiles, comparisons, a calculator with linked sliders, '
        'timelines, forms, data blocks, graphs and diagrams drawn from a short spec, and Hebrew right-to-left examples. '
        'A component library showcase, like a style guide page.">')
KIT_LINK = r'<link rel="stylesheet" href="https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^"]+">'
KIT_SCRIPT = r'<script src="https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^"]+"></script>'

def bridge(name):
    return ('<script>\n'
            'window.sendPrompt = t => parent.postMessage({ sent: t }, "*");\n'
            'addEventListener("message", e => { if (e.data && e.data.mode) document.documentElement.dataset.mode = e.data.mode; });\n'
            f'const tell = () => parent.postMessage({{ frame: "{name}", h: document.body.offsetHeight }}, "*");\n'
            'addEventListener("load", () => { new ResizeObserver(tell).observe(document.body); tell(); });\n'
            '</script>')

def inner(name, frag, rtl, head):
    title = html.escape(TITLES.get(name, name))
    attrs = 'lang="he" data-mode="light" dir="rtl"' if rtl else 'lang="en" data-mode="light"'
    return (f'<!DOCTYPE html>\n<html {attrs}>\n<head>\n<meta charset="utf-8">\n<title>{title}</title>\n{ICONS}\n{head}\n'
            f'<style>body{{padding:4px 2px;background:transparent}}</style>\n{bridge(name)}\n</head>\n<body>\n{frag.strip()}\n</body>\n</html>\n')

def frame(name):
    frag = (REPO / 'gallery' / f'{name}.html').read_text()
    rtl = 'dir="rtl"' in frag
    title = html.escape(TITLES.get(name, name))
    if SITE:
        he = HEEBO + '\n' if 'kit.he' in frag else ''
        frag = re.sub(KIT_LINK, '', frag)
        frag = re.sub(KIT_SCRIPT, lambda m: '<script src="../kit.js"></script>' + ('<script src="../kit.draw.js"></script>' if 'kit.full' in m.group(0) else ''), frag)
        (SITE / 'w' / f'{name}.html').write_text(inner(name, frag, rtl, he + '<link rel="stylesheet" href="../shell.css">\n<link rel="stylesheet" href="../kit.css">'))
        src = f'src="w/{name}.html"'
    else:
        src = 'srcdoc="' + html.escape(inner(name, frag, rtl, f'<style>{shell}</style>'), quote=True) + '"'
    return f'<section><h2>{title}</h2><p class="file">gallery/{name}.html</p><iframe title="{title}" data-n="{name}" {src}></iframe></section>'

if SITE:
    (SITE / 'w').mkdir(parents=True, exist_ok=True)
    for f in ('kit.css', 'kit.js', 'kit.draw.js'): (SITE / f).write_text((REPO / f).read_text())
    (SITE / 'shell.css').write_text(shell_src)
    a.out = str(SITE / 'index.html')

names = sorted(p.stem for p in (REPO / 'gallery').glob('[0-9]*.html'))
page = f'''<!DOCTYPE html>
<html lang="en" data-mode="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CLAUDE_UI gallery</title>
{META}
<style>
{shell}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
body{{padding:32px 20px 80px}}
main{{max-width:712px;margin:0 auto}}
header{{display:flex;align-items:baseline;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:8px}}
h1{{margin:0}}
.lead{{margin:0 0 32px;font-size:15px;color:var(--text-secondary)}}
section{{margin:0 0 40px}}
section h2{{margin:0;font-size:16px}}
.file{{margin:0 0 10px;font:12px var(--font-mono);color:var(--text-muted)}}
iframe{{display:block;width:100%;height:160px;border:0;border-top:.5px solid var(--border);padding-top:12px}}
.switch{{display:inline-flex;gap:2px;padding:3px;border-radius:16px;background:var(--bg-neutral)}}
.switch button{{height:28px;padding:0 12px;border:0;border-radius:13px;font-size:13px;color:var(--text-secondary)}}
.switch button[aria-pressed=true]{{background:var(--surface-2);color:var(--text-primary)}}
#sent{{position:sticky;bottom:12px;max-width:712px;margin:0 auto;padding:10px 14px;border-radius:12px;background:var(--text-primary);color:var(--surface-1);font-size:13px}}
#sent:empty{{display:none}}
</style>
</head>
<body>
<main>
<header><h1>CLAUDE_UI gallery</h1><div class="switch" role="group" aria-label="Mode"><button type="button" data-m="light" aria-pressed="true">Light</button><button type="button" data-m="dark" aria-pressed="false">Dark</button></div></header>
<p class="lead">Every widget below is one file from the gallery folder, shown in its own frame the way the chat would show it. The colors approximate the Claude app. Sample data is made up.</p>
{chr(10).join(frame(n) for n in names)}
</main>
<div id="sent" role="status"></div>
<script>
const frames = [...document.querySelectorAll('iframe')];
let current = 'light';
function mode(m) {{
  current = m;
  document.documentElement.dataset.mode = m;
  frames.forEach(f => f.contentWindow && f.contentWindow.postMessage({{ mode: m }}, '*'));
  document.querySelectorAll('.switch button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.m === m)));
}}
document.querySelectorAll('.switch button').forEach(b => b.addEventListener('click', () => mode(b.dataset.m)));
frames.forEach(f => f.addEventListener('load', () => f.contentWindow.postMessage({{ mode: current }}, '*')));
addEventListener('message', e => {{
  const d = e.data || {{}};
  if (d.frame) {{
    const f = frames.find(x => x.dataset.n === d.frame);
    if (f) f.style.height = d.h + 14 + 'px';
  }}
  if (d.sent) document.getElementById('sent').textContent = 'Sent to the chat: ' + d.sent;
}});
if (matchMedia('(prefers-color-scheme: dark)').matches) mode('dark');
</script>
</body>
</html>
'''
pathlib.Path(a.out).write_text(page)
print(f'{a.out}: {len(names)} widgets, {len(page.encode())} bytes')
