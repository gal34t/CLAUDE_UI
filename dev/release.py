"""Point the README and the gallery at a release line of the kit, and record the release.

usage: python3 dev/release.py [commit]     (default: the last commit that changed kit.min.css)
A widget loads the kit from its release line, a branch named kit-<major>.<minor>. A fix moves that branch, so
every widget on the line gets it by itself; a release with new parts opens a new line. This script writes the
line's address into the docs and adds the release, with its exact commit, to the README's table. It pushes
nothing: it prints the command that moves the line.
"""
import re, sys, subprocess, pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
git = lambda *a: subprocess.run(['git', '-C', str(REPO), *a], check=True, capture_output=True, text=True).stdout.strip()
ref = sys.argv[1] if len(sys.argv) > 1 else git('log', '-1', '--format=%H', '--', 'kit.min.css')
sha = git('rev-parse', ref)
short = sha[:7]
version = re.search(r"v: '([\d.]+)'", git('show', f'{sha}:kit.js')).group(1)
line = 'kit-' + '.'.join(version.split('.')[:2])
files = [REPO / 'README.md', *sorted((REPO / 'gallery').glob('[0-9]*.html'))]
for f in files:
    f.write_text(re.sub(r'CLAUDE_UI@[0-9A-Za-z.-]+/', f'CLAUDE_UI@{line}/', f.read_text()))
readme = REPO / 'README.md'
s = readme.read_text()
row = f'| {version} | `@{line}` | `@{short}` | `{sha}` |'
if row not in s:
    s = re.sub(r'(\| Version \| Line \| Exact \| Full commit \|\n\|---\|---\|---\|---\|\n)', lambda m: m.group(1) + row + '\n', s)
    readme.write_text(s)
subprocess.run([sys.executable, str(REPO / 'dev' / 'gallery.py')], check=True)
print(f'docs now load {version} from @{line}; the release itself is @{short} ({sha})')
print(f'after committing and pushing main, move the line:  git push origin main:refs/heads/{line}')
