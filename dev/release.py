"""Point the README and the gallery at a released build of the kit.

usage: python3 dev/release.py [commit]     (default: the last commit that changed kit.min.css)
A widget loads the kit at one exact commit, so the address in the docs has to name it.
"""
import re, sys, subprocess, pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
git = lambda *a: subprocess.run(['git', '-C', str(REPO), *a], check=True, capture_output=True, text=True).stdout.strip()
ref = sys.argv[1] if len(sys.argv) > 1 else git('log', '-1', '--format=%H', '--', 'kit.min.css')
sha = git('rev-parse', ref)
version = re.search(r"v: '([\d.]+)'", git('show', f'{sha}:kit.js')).group(1)
files = [REPO / 'README.md', *sorted((REPO / 'gallery').glob('[0-9]*.html'))]
for f in files:
    f.write_text(re.sub(r'CLAUDE_UI@[0-9A-Za-z.]+/', f'CLAUDE_UI@{sha}/', f.read_text()))
readme = REPO / 'README.md'
s = readme.read_text()
row = f'| {version} | `@{sha}` |'
if row not in s:
    s = re.sub(r'(\| Version \| Address \|\n\|---\|---\|\n)', lambda m: m.group(1) + row + '\n', s)
    readme.write_text(s)
subprocess.run([sys.executable, str(REPO / 'dev' / 'gallery.py')], check=True)
print(f'docs now load {version} at {sha}')
