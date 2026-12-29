"""Runtime tests for kit.js, run in a headless browser against the gallery widgets.

usage: python3 dev/test_kit.py
Each check prints ok or FAIL; the exit code is the number of failures.
"""
import sys, re, json, pathlib, tempfile
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
shell = (REPO / 'dev' / 'shell.css').read_text()
fails = 0

def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f'\n       got  {json.dumps(got, ensure_ascii=False)}\n       want {json.dumps(want, ensure_ascii=False)}'))

def route(r):
    m = re.match(r'https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@[^/]+/(.+)$', r.request.url)
    if m and (REPO / m.group(1)).is_file():
        f = REPO / m.group(1)
        return r.fulfill(status=200, content_type='text/css' if f.suffix == '.css' else 'application/javascript', body=f.read_text())
    return r.abort() if r.request.url.startswith('http') else r.continue_()

def open_page(b, name, rtl=False, width=680):
    pg = b.new_page(viewport={'width': width + 32, 'height': 900})
    pg.route('**/*', route)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    f = pathlib.Path(tempfile.mkdtemp()) / 'p.html'
    f.write_text(f"<!doctype html><html data-mode='light'{' dir=rtl' if rtl else ''}><head><meta charset='utf-8'><style>{shell}</style>"
                 "<script>window.__sent=[];window.sendPrompt=t=>window.__sent.push(t);</script></head>"
                 f"<body><div id='w' style='width:{width}px'>{(REPO / 'gallery' / name).read_text()}</div></body></html>")
    pg.goto(f.as_uri(), wait_until='load'); pg.wait_for_timeout(200)
    pg._errs = errs
    return pg

SETV = "([sel, v]) => { const e = document.querySelector(sel); e.value = v; e.dispatchEvent(new Event('input', {bubbles: true})); }"
TXT = "k => document.querySelector('[data-out=\"' + k + '\"]').textContent"

with sync_playwright() as p:
    b = p.chromium.launch()

    pg = open_page(b, '03-calculator.html')
    check('calc: defaults', [pg.evaluate(TXT, k) for k in ('std', 'exact', 'real', 'mw')], ['150', '150.0', '20.0', '60'])
    pg.evaluate(SETV, ['#vs', '12'])
    check('calc: 12 V, red, 20 mA gives 500 exact, 560 standard', [pg.evaluate(TXT, k) for k in ('exact', 'std', 'real', 'mw')], ['500.0', '560', '17.9', '179'])
    pg.click('.k-seg >> text=Blue or white'); pg.evaluate(SETV, ['#vs', '3'])
    check('calc: supply below the LED shows the warning', pg.evaluate("[...document.querySelectorAll('.k-note')].map(n => n.hidden)"), [False, True])
    pg.evaluate(SETV, ['#vs', '24']); pg.evaluate(SETV, ['#ma', '30']); pg.click('.k-seg >> text=Red')
    check('calc: 24 V at 30 mA warns about heat', pg.evaluate("[...document.querySelectorAll('.k-note')].map(n => n.hidden)"), [True, False])
    check('calc: state holds numbers', pg.evaluate("[K.state.vs, K.state.ma, K.state.vf]"), [24, 30, 2])
    check('calc: K.set moves the controls', pg.evaluate("(K.set('vs=5,ma=20'), [document.querySelector('#vs').value, K.out.std])"), ['5', 150])
    check('calc: no script errors', pg._errs, [])

    pg = open_page(b, '05-figure.html')
    cls = "[...document.querySelectorAll('.k-cells:not(.k-labels)>*')].map(c => c.classList.contains('k-on') ? 'on' : c.classList.contains('k-dim') ? 'dim' : '-').join(' ')"
    check('steps: step 1', pg.evaluate(cls), '- - - - on - - - -')
    pg.click('text=Step 2')
    check('steps: step 2', pg.evaluate(cls), 'dim dim dim dim dim - on - -')
    pg.click('text=Step 3')
    check('steps: step 3', pg.evaluate(cls), 'dim dim dim dim dim on dim dim dim')
    check('steps: only the step 3 texts show', pg.evaluate("[...document.querySelectorAll('[data-show]')].filter(e => !e.hidden).map(e => e.textContent)"), ['5 to 5', '26', 'Found it at index 5'])

    pg = open_page(b, '04-steps.html')
    pg.click('text=Version number bumped'); pg.click('text=Rollback tested')
    check('checklist: count and bar', pg.evaluate("[document.querySelector('[data-out=done]').textContent, document.querySelector('.k-progress').style.getPropertyValue('--v')]"), ['3', '75'])
    pg.click('[data-timer]'); pg.wait_for_timeout(1200)
    check('timer: counts down from 20:00', pg.evaluate("document.querySelector('[data-timer]').textContent") in ('19:59', '19:58'), True)
    pg.click('[data-timer]')
    check('timer: a second click resets it', pg.evaluate("document.querySelector('[data-timer]').textContent"), 'Start a 20 minute timer')

    pg = open_page(b, '06-form.html')
    check('form: summary starts as kept', pg.evaluate("document.querySelector('[data-changed]').textContent"), 'All my suggestions kept')
    check('form: a hidden follow-up is not an answer', pg.evaluate("K.answers(document.querySelector('.k-form')).map(a => a.key)"), ['Who writes', 'First page', 'Must have', 'Pages at launch'])
    pg.click('text=A few editors'); pg.click('text=Page history'); pg.fill('[data-k="First page"] .k-in', 'cards, but with a table of contents')
    check('form: the follow-up appears for its answer', pg.evaluate("document.querySelector('[data-k=Editors]').hidden"), False)
    pg.fill('[data-k=Editors] .k-in', 'Dana and Omar')
    pg.evaluate(SETV, ['#q4', '35'])
    check('form: summary counts the changes', pg.evaluate("document.querySelector('[data-changed]').textContent"), '3 changed from my suggestions')
    pg.click('[data-submit]')
    check('form: message', pg.evaluate("window.__sent"), ['Round 1 answers. Who writes: A few editors · Editors: Dana and Omar · First page: Short cards [note: cards, but with a table of contents] · Must have: Search, Page history · Pages at launch: 35 pages · Changed from your suggestions: Who writes, Must have, Pages at launch'])
    pg.click('[data-submit]')
    check('form: a second click does not send twice', pg.evaluate("[window.__sent.length, document.querySelector('[data-submit]').textContent, document.querySelector('.k-sent').textContent.length > 50]"), [1, 'Sent', True])

    pg = open_page(b, '07-data.html')
    col = "i => [...document.querySelectorAll('.k-table tbody tr')].map(r => r.cells[i].textContent)"
    pg.click('th:nth-child(2)')
    check('sort: numbers ascending', pg.evaluate(col, 1), ['96', '187', '252', '412'])
    pg.click('th:nth-child(2)')
    check('sort: numbers descending', pg.evaluate(col, 1), ['412', '252', '187', '96'])
    pg.click('th:nth-child(3)')
    check('sort: numbers with a thousands comma', pg.evaluate(col, 2), ['960', '1,205', '1,840', '2,310'])
    pg.click('th:nth-child(1)')
    check('sort: text', pg.evaluate(col, 0), ['api', 'billing', 'search', 'web'])
    check('spark: drawn', pg.evaluate("document.querySelector('.k-spark polyline').getAttribute('points').split(' ').length"), 7)

    pg = open_page(b, '08-more.html')
    rows = "[...document.querySelectorAll('.k-list>li')].filter(l => !l.hidden).map(l => l.firstElementChild.firstChild.textContent)"
    pg.click('text=Vegetables')
    check('filter: vegetables', pg.evaluate(rows), ['Carrots', 'Lettuce'])
    pg.click('.k-chips >> text=All')
    check('filter: all', pg.evaluate(rows), ['Apples', 'Carrots', 'Bananas', 'Lettuce'])
    for _ in range(12): pg.click('[data-step="1"]')
    check('stepper: stops at max', pg.evaluate("document.querySelector('[data-out=n]').textContent"), '12')
    for _ in range(15): pg.click('[data-step="-1"]')
    check('stepper: stops at min', pg.evaluate("document.querySelector('[data-out=n]').textContent"), '1')
    pg.click('.k-toggle')
    check('toggle: one checkbox is a boolean', pg.evaluate("K.state.metric"), False)
    pg.click('[data-go="1"]'); pg.wait_for_timeout(700)
    check('pager: next', pg.evaluate("document.querySelector('[data-page]').textContent"), '2 / 3')
    pg.click('[data-go="1"]'); pg.wait_for_timeout(700); pg.click('[data-go="1"]'); pg.wait_for_timeout(700)
    check('pager: stops at the last page', pg.evaluate("document.querySelector('[data-page]').textContent"), '3 / 3')
    pg.click('[data-go="-1"]'); pg.wait_for_timeout(700)
    check('pager: back', pg.evaluate("document.querySelector('[data-page]').textContent"), '2 / 3')
    check('more: no script errors', pg._errs, [])

    pg = open_page(b, '11-options.html')
    pg.click('.k-pick button')
    check('send: button text goes to the chat', pg.evaluate("window.__sent"), ['Tell me more about hosting it on a small server'])

    pg = open_page(b, '10-hebrew.html', rtl=True)
    check('hebrew: numbers are isolated left to right', pg.evaluate("document.querySelector('[data-out=std]').dir"), 'ltr')
    pg.click('text=סוללת 9 וולט'); pg.fill('.k-in', 'אולי שתי סוללות AA')
    check('hebrew: summary', pg.evaluate("document.querySelector('[data-changed]').textContent"), 'שינית 1 מההצעות שלי')
    pg.click('[data-submit]')
    check('hebrew: message', pg.evaluate("window.__sent"), ['תשובות לסבב 1. מקור המתח: סוללת 9 וולט [הערה: אולי שתי סוללות AA] · שונה מההצעות שלך: מקור המתח'])
    check('hebrew: button', pg.evaluate("document.querySelector('[data-submit]').textContent"), 'נשלח')

    pg = open_page(b, '08-more.html', rtl=True)
    pg.evaluate("document.querySelector('.k').dir = 'rtl'"); pg.wait_for_timeout(100)
    pg.click('[data-go="1"]'); pg.wait_for_timeout(700)
    check('pager: next works right to left', pg.evaluate("document.querySelector('[data-page]').textContent"), '2 / 3')

    pg = open_page(b, '12-drawing.html', width=361)
    out = "[document.querySelector('[data-out=flux]').textContent, document.querySelector('[data-out=pct]').textContent, document.querySelectorAll('#fx path.on').length]"
    src = (REPO / 'gallery' / '12-drawing.html').read_text()
    check('drawing: the picture in the markup is the one the script draws',
          pg.evaluate("h => { const t = document.createElement('template'); t.innerHTML = h; return t.content.querySelector('#fx').innerHTML === document.querySelector('#fx').innerHTML; }", src), True)
    check('drawing: 30 degrees, 300 N/C, 2 square metres', pg.evaluate(out), ['520', '87', 5])
    pg.evaluate(SETV, ['#th', '60']); pg.evaluate(SETV, ['#e', '200']); pg.evaluate(SETV, ['#a', '1.5'])
    check('drawing: 60 degrees halves the flux', pg.evaluate(out), ['150', '50', 1])
    pg.evaluate(SETV, ['#th', '85']); pg.evaluate(SETV, ['#e', '500']); pg.evaluate(SETV, ['#a', '0.5'])
    check('drawing: almost edge-on still lets one line through', pg.evaluate(out), ['22', '9', 1])
    pg.evaluate(SETV, ['#th', '90'])
    check('drawing: edge-on gives nothing, and the note says so', pg.evaluate(out) + [pg.evaluate("document.querySelector('.k-note').hidden")], ['0', '0', 0, False])
    check('drawing: no script errors', pg._errs, [])

    b.close()

gallery = sorted((REPO / 'gallery').glob('[0-9]*.html'))
line = lambda f, kind: re.findall(r'CLAUDE_UI@([^/"]+)/(kit[\w.]*\.' + kind + ')"', f.read_text())
check('gallery: every widget loads one stylesheet and one script of the kit, the script for its guard',
      [f.name for f in gallery if len(line(f, 'css')) != 1 or len(line(f, 'js')) != 1], [])
check('gallery: all of them from one address', len({r for f in gallery for r, _ in line(f, 'css') + line(f, 'js')}), 1)
check('gallery: a widget that draws with the layer loads the script that has it',
      [f.name for f in gallery if ('K.plot(' in f.read_text() or 'K.geo(' in f.read_text()) != (line(f, 'js')[:1] == [(line(f, 'css')[0][0], 'kit.full.min.js')])], [])

import asyncio, test_load, test_draw
fails += test_draw.main()
fails += asyncio.run(test_load.main())
print(f'{fails} failed')
sys.exit(fails)
