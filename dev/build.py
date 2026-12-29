"""Build the files widgets load: kit.min.css, kit.he.min.css, kit.min.js, kit.draw.min.js, kit.full.min.js.

usage: python3 dev/build.py        (needs dev/node_modules: cd dev && npm install)
kit.he.min.css is kit.min.css with the Heebo font import in front, for Hebrew widgets.
kit.full.min.js is kit.min.js and kit.draw.min.js in one file, for a widget that draws.
"""
import re, subprocess, pathlib, gzip

REPO = pathlib.Path(__file__).resolve().parent.parent
ESBUILD = REPO / 'dev' / 'node_modules' / '.bin' / 'esbuild'
version = re.search(r"v: '([\d.]+)'", (REPO / 'kit.js').read_text()).group(1)
assert f'CLAUDE_UI kit {version}' in (REPO / 'kit.css').read_text(), 'kit.css and kit.js disagree on the version'
assert f'drawing layer {version}' in (REPO / 'kit.draw.js').read_text(), 'kit.draw.js and kit.js disagree on the version'
banner = f'/* CLAUDE_UI kit {version} | github.com/gal34t/CLAUDE_UI */'
HEEBO = "@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@400;500&display=swap');"

def minify(src):
    return subprocess.run([str(ESBUILD), str(REPO / src), '--minify', '--log-level=warning'], check=True, capture_output=True, text=True).stdout.strip()

css, js, draw = minify('kit.css'), minify('kit.js'), minify('kit.draw.js')
(REPO / 'kit.min.css').write_text(banner + '\n' + css + '\n')
(REPO / 'kit.he.min.css').write_text(HEEBO + '\n' + banner + '\n' + css + '\n')
(REPO / 'kit.min.js').write_text(banner + '\n' + js + '\n')
(REPO / 'kit.draw.min.js').write_text(banner + '\n' + draw + '\n')
(REPO / 'kit.full.min.js').write_text(banner + '\n' + js + '\n' + draw + '\n')
for f in ('kit.min.css', 'kit.he.min.css', 'kit.min.js', 'kit.draw.min.js', 'kit.full.min.js'):
    b = (REPO / f).read_bytes()
    print(f'{f}: {len(b)} bytes, {len(gzip.compress(b))} gzipped')
print('version', version)
