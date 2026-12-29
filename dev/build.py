"""Build the files widgets load: kit.min.css, kit.he.min.css, kit.min.js.

usage: python3 dev/build.py        (needs dev/node_modules: cd dev && npm install)
kit.he.min.css is kit.min.css with the Heebo font import in front, for Hebrew widgets.
"""
import re, subprocess, pathlib, gzip

REPO = pathlib.Path(__file__).resolve().parent.parent
ESBUILD = REPO / 'dev' / 'node_modules' / '.bin' / 'esbuild'
version = re.search(r"v: '([\d.]+)'", (REPO / 'kit.js').read_text()).group(1)
assert f'CLAUDE_UI kit {version}' in (REPO / 'kit.css').read_text(), 'kit.css and kit.js disagree on the version'
banner = f'/* CLAUDE_UI kit {version} | github.com/gal34t/CLAUDE_UI */'
HEEBO = "@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@400;500&display=swap');"

def minify(src):
    return subprocess.run([str(ESBUILD), str(REPO / src), '--minify', '--log-level=warning'], check=True, capture_output=True, text=True).stdout.strip()

css, js = minify('kit.css'), minify('kit.js')
(REPO / 'kit.min.css').write_text(banner + '\n' + css + '\n')
(REPO / 'kit.he.min.css').write_text(HEEBO + '\n' + banner + '\n' + css + '\n')
(REPO / 'kit.min.js').write_text(banner + '\n' + js + '\n')
for f in ('kit.min.css', 'kit.he.min.css', 'kit.min.js'):
    b = (REPO / f).read_bytes()
    print(f'{f}: {len(b)} bytes, {len(gzip.compress(b))} gzipped')
print('version', version)
