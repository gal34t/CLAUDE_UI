"""Loading tests for kit.js: what happens when the stylesheet is late, blocked or missing.

usage: python3 dev/test_load.py        (dev/test_kit.py runs these too)
A chat app shows a finished widget in one go: it inserts the markup, then runs the scripts. The
stylesheet and the script are then fetched together, and the script can win. These tests render a
widget that way and slow down, block or drop the stylesheet.
"""
import asyncio, re, sys, json, pathlib
from playwright.async_api import async_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SHELL = (REPO / 'dev' / 'shell.css').read_text()
CDN = re.compile(r'https://cdn\.jsdelivr\.net/gh/gal34t/CLAUDE_UI@([^/]+)/(.+)$')
LINK = '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@{ref}/{css}">'
BODY = ('<div class="k"@DIR@><div class="k-field"><label for="a">A</label><input type="range" id="a" name="a" min="0" max="10" value="4">'
        '<output data-out="a">4</output></div><b id="d"></b>@FORM@</div>'
        '<script src="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@good/@JS@"></script>'
        "<script>window.__n=0;if(K.draw)K.draw(o=>{window.__n++;document.getElementById('d').textContent='a is '+o.a})</script>")
FORM = ('<form class="k-form" data-title="Round 9 answers" data-env><fieldset class="k-q" data-k="Pick"><legend>Pick one</legend>'
        '<label class="k-opt"><input type="radio" name="q1" data-s checked><span><b>First</b></span></label></fieldset>'
        '<div class="k-foot"><button type="button" class="k-btn" data-submit>Send</button></div></form>')
RENDER = """async html => {
  const w = document.getElementById('w'), tpl = document.createElement('template');
  tpl.innerHTML = html;
  const scripts = [...tpl.content.querySelectorAll('script')];
  scripts.forEach(s => s.remove());
  w.appendChild(tpl.content);
  for (const s of scripts) {
    const n = document.createElement('script');
    if (s.src) { n.src = s.src; await new Promise(r => { n.onload = n.onerror = r; w.appendChild(n); }); }
    else { n.textContent = s.textContent; w.appendChild(n); }
  }
}"""
STATE = """() => ({
  css: window.K && K.css, grid: getComputedStyle(document.querySelector('.k')).display === 'grid',
  added: [...document.querySelectorAll('link[data-kit-css]')].map(l => l.href.replace(/^.*CLAUDE_UI@/, '')),
})"""
fails = 0

def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f'\n       got  {json.dumps(got, ensure_ascii=False)}\n       want {json.dumps(want, ensure_ascii=False)}'))

async def page(b, html, css_delay=0, js_delay=0, rtl=False):
    """Render html in one go. A stylesheet at @bad never arrives; one at @good arrives after css_delay."""
    pg = await b.new_page(viewport={'width': 712, 'height': 800})
    async def route(r):
        m = CDN.match(r.request.url)
        if not m or m.group(1) == 'bad' or not (REPO / m.group(2)).is_file():
            return await (r.abort() if r.request.url.startswith('http') else r.continue_())
        f = REPO / m.group(2)
        await asyncio.sleep((css_delay if f.suffix == '.css' else js_delay) / 1000)
        await r.fulfill(status=200, content_type='text/css' if f.suffix == '.css' else 'application/javascript', body=f.read_text())
    await pg.route('**/*', route)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.set_content(f"<!doctype html><html data-mode='light'><head><meta charset='utf-8'><style>{SHELL}</style>"
                         "<script>window.__sent=[];window.sendPrompt=t=>window.__sent.push(t);</script></head><body><div id='w' style='width:680px'></div></body></html>")
    await pg.evaluate(RENDER, html)
    pg._errs = errs
    return pg

def widget(link='good', css='kit.min.css', rtl=False, form=False, js='kit.min.js'):
    return (LINK.format(ref=link, css=css) if link else '') + BODY.replace('@DIR@', ' dir="rtl"' if rtl else '').replace('@FORM@', FORM if form else '').replace('@JS@', js)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()

        pg = await page(b, widget(), js_delay=250)
        check('load: styles there before the script, as when a widget streams', await pg.evaluate(STATE), {'css': 'ok', 'grid': True, 'added': []})
        check('load: the report says so', bool(re.match(r'^kit \d+\.\d+\.\d+ · styles ok( \([^)]*\))? · browser · 712 px · light$', await pg.evaluate("K.env ? K.env() : ''"))), True)

        pg = await page(b, widget(), css_delay=150)
        check('late: the script ran first, and the kit waits', await pg.evaluate(STATE), {'css': 'wait', 'grid': False, 'added': []})
        await pg.wait_for_timeout(450)
        check('late: the widget own stylesheet arrived, nothing was added', await pg.evaluate(STATE), {'css': 'late', 'grid': True, 'added': []})
        check('late: the report gives the delay', bool(re.match(r'^kit \d+\.\d+\.\d+ · styles late \d+ ms( \([^)]*\))? · browser · 712 px · light$', await pg.evaluate("K.env ? K.env() : ''"))), True)

        pg = await page(b, widget(), css_delay=700)
        await pg.wait_for_timeout(1700)
        s = await pg.evaluate(STATE)
        check('very late: the kit adds its own copy, and the widget ends up styled', [s['grid'], s['added'], s['css'] in ('late', 'added')], [True, ['good/kit.min.css'], True])

        pg = await page(b, widget(link=None))
        await pg.wait_for_timeout(300)
        check('dropped: no stylesheet in the markup, the kit adds it at once', await pg.evaluate(STATE), {'css': 'added', 'grid': True, 'added': ['good/kit.min.css']})

        pg = await page(b, widget(link='bad'))
        await pg.wait_for_timeout(600)
        check('blocked: the widget stylesheet fails, the kit adds the one next to its script', await pg.evaluate(STATE), {'css': 'added', 'grid': True, 'added': ['good/kit.min.css']})

        pg = await page(b, widget(link=None, rtl=True))
        await pg.wait_for_timeout(300)
        check('dropped, Hebrew: the kit adds the Hebrew build', (await pg.evaluate(STATE))['added'], ['good/kit.he.min.css'])

        pg = await page(b, widget(link=None, js='kit.full.min.js'))
        await pg.wait_for_timeout(300)
        check('dropped, with the drawing layer in the script: the kit still finds its stylesheet', await pg.evaluate(STATE), {'css': 'added', 'grid': True, 'added': ['good/kit.min.css']})
        pg = await page(b, widget(link='bad', rtl=True, js='kit.full.min.js'))
        await pg.wait_for_timeout(600)
        check('blocked, Hebrew, with the drawing layer: it adds the Hebrew build', await pg.evaluate(STATE), {'css': 'added', 'grid': True, 'added': ['good/kit.he.min.css']})
        pg = await page(b, widget(js='kit.full.min.js'), js_delay=100)
        check('report: the script is timed under either file name', bool(re.search(r'script \d+ ms\)', await pg.evaluate("K.env()"))), True)

        pg = await page(b, widget())
        check('draw: runs once when it is registered', await pg.evaluate("[window.__n, document.getElementById('d').textContent]"), [1, 'a is 4'])
        await pg.evaluate("(() => { const e = document.getElementById('a'); e.value = 7; e.dispatchEvent(new Event('input', {bubbles: true})); })()")
        check('draw: runs again after a change, with the new values', await pg.evaluate("[window.__n, document.getElementById('d').textContent]"), [2, 'a is 7'])

        pg = await page(b, widget(form=True))
        await pg.click('[data-submit]')
        sent = await pg.evaluate("window.__sent")
        check('form: data-env adds the loading report to the message', bool(len(sent) == 1 and re.match(r'^Round 9 answers\. Pick: First · All suggestions kept · \[kit \d+\.\d+\.\d+ · styles ok[^\]]* · browser · 712 px · light\]$', sent[0])), True)
        check('load: no script errors', pg._errs, [])
        await b.close()
    return fails

if __name__ == '__main__':
    n = asyncio.run(main())
    print(f'{n} failed')
    sys.exit(n)
