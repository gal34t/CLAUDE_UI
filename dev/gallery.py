"""Build gallery/index.html: every gallery widget on one page, each in its own frame, with a light and dark switch.

usage: python3 dev/gallery.py [--inline] [--out FILE]
  --inline  put the kit inside each frame, for a place that cannot reach the CDN
"""
import re, html, json, pathlib, argparse

REPO = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument('--inline', action='store_true'); ap.add_argument('--out', default=str(REPO / 'gallery' / 'index.html'))
a = ap.parse_args()

shell = (REPO / 'dev' / 'shell.css').read_text()
shell = re.sub(r'/\*.*?\*/', '', shell, flags=re.S).strip()
TITLES = {'01-stats': 'Stats and bars', '02-compare': 'Two options, side by side', '03-calculator': 'Linked controls', '04-steps': 'Timeline, checklist, steps',
          '05-figure': 'A stepped explainer', '06-form': 'A round of questions', '07-data': 'Data blocks', '08-more': 'More blocks',
          '09-figure': 'A drawing with captions', '10-hebrew': 'Right to left', '11-options': 'Options with a pick'}
ICONS = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@3.64.0/dist/tabler-icons-outline.min.css">'
HEEBO = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@400;500&display=swap">'

def frame(name):
    frag = (REPO / 'gallery' / f'{name}.html').read_text()
    rtl = 'dir="rtl"' in frag
    if a.inline:
        css = (REPO / 'kit.min.css').read_text()
        js = (REPO / 'kit.min.js').read_text().replace('</script', '<\\/script')
        frag = re.sub(r'<link rel="stylesheet" href="https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^"]+">', lambda m: f'<style>{css}</style>' + (HEEBO if 'kit.he' in m.group(0) else ''), frag)
        frag = re.sub(r'<script src="https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^"]+"></script>', lambda m: f'<script>{js}</script>', frag)
    doc = (f'<!doctype html><html data-mode="light"{" dir=rtl" if rtl else ""}><head><meta charset="utf-8">{ICONS}<style>{shell}body{{padding:4px 2px;background:transparent}}</style>'
           '<script>window.sendPrompt=t=>parent.postMessage({sent:t},"*")</script></head><body>' + frag + '</body></html>')
    return f'<section><h2>{html.escape(TITLES.get(name, name))}</h2><p class="file">gallery/{name}.html</p><iframe title="{html.escape(TITLES.get(name, name))}" srcdoc="{html.escape(doc, quote=True)}"></iframe></section>'

names = sorted(p.stem for p in (REPO / 'gallery').glob('[0-9]*.html'))
page = f'''<!doctype html>
<html lang="en" data-mode="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CLAUDE_UI gallery</title>
<style>
{shell}
body{{padding:32px 20px 80px}}
main{{max-width:712px;margin:0 auto}}
header{{display:flex;align-items:baseline;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:8px}}
h1{{margin:0}}
.lead{{margin:0 0 32px;font-size:15px;color:var(--text-secondary)}}
section{{margin:0 0 40px}}
section h2{{margin:0;font-size:16px}}
.file{{margin:0 0 10px;font:12px var(--font-mono);color:var(--text-muted)}}
iframe{{display:block;width:100%;height:120px;border:0;border-top:.5px solid var(--border);padding-top:12px;color-scheme:normal}}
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
<p class="lead">Every widget below is one file from the gallery folder, shown in its own frame the way the chat would show it. The frame's colors approximate the Claude app.</p>
{chr(10).join(frame(n) for n in names)}
</main>
<div id="sent" role="status"></div>
<script>
const frames = [...document.querySelectorAll('iframe')];
function fit() {{ frames.forEach(f => {{ try {{ f.style.height = f.contentDocument.documentElement.scrollHeight + 14 + 'px'; }} catch (e) {{}} }}); }}
function mode(m) {{
  document.documentElement.dataset.mode = m;
  frames.forEach(f => {{ try {{ f.contentDocument.documentElement.dataset.mode = m; }} catch (e) {{}} }});
  document.querySelectorAll('.switch button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.m === m)));
}}
document.querySelectorAll('.switch button').forEach(b => b.addEventListener('click', () => mode(b.dataset.m)));
frames.forEach(f => f.addEventListener('load', fit));
addEventListener('resize', fit);
setInterval(fit, 600);
addEventListener('message', e => {{ if (e.data && e.data.sent) document.getElementById('sent').textContent = 'Sent to the chat: ' + e.data.sent; }});
if (matchMedia('(prefers-color-scheme: dark)').matches) mode('dark');
</script>
</body>
</html>
'''
pathlib.Path(a.out).write_text(page)
print(f'{a.out}: {len(names)} widgets, {len(page.encode())} bytes')
