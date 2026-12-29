# CLAUDE_UI

A small kit of stackable blocks for the widgets Claude draws inside a chat answer. One stylesheet and one script, loaded from a CDN, so a widget is a few lines of markup: no CSS of its own, and usually no script either.

It is unofficial: not made or endorsed by Anthropic. It only uses the color and type tokens the Claude app already gives every widget, so a widget built with it follows the app's light and dark modes and looks like part of the page.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@d7703bd/kit.min.css">
<div class="k">
  <div class="k-grid">
    <div class="k-card k-stat"><span>On the box</span><b>1 TB</b></div>
    <div class="k-card k-stat k-key"><span>In the system</span><b>931 GiB</b></div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@d7703bd/kit.min.js"></script>
```

| File | Size, gzipped | For |
|---|---|---|
| `kit.min.css` | 4.5 KB | every widget |
| `kit.he.min.css` | 4.6 KB | Hebrew widgets: the same file with the Heebo font in front |
| `kit.min.js` | 4.4 KB | every widget: it wires controls, forms, pagers and sortable tables, and it guards the stylesheet (see below) |

## How it stacks

- **One root.** Everything sits in `<div class="k">`. Add `dir="rtl"` for a right-to-left widget.
- **Containers own the gaps.** A block has no outer margin, so any block can go in any container: the root (20 px between sections), `k-stack` (12 px), `k-row`, `k-grid`, `k-split`, a `k-card`.
- **Three spacing steps.** Sections 20, groups 12, lines inside a block 4 to 10. `k-g0` to `k-g5` override a container's gap (0, 4, 8, 12, 16, 24).
- **One accent.** The key value takes the accent color (`k-hero`, `k-key`, `k-on`); the rest stays neutral. `k-h-purple`, `k-h-teal`, `k-h-coral`, `k-h-pink`, `k-h-blue`, `k-h-green`, `k-h-amber`, `k-h-red` or `k-h-gray` on the root or on any block moves that block's accent to another hue.
- **Four tones.** `k-accent`, `k-ok`, `k-warn`, `k-bad` tint a card, note or badge.
- **Three states.** `k-on` (the active one), `k-mark` (softly highlighted), `k-dim` (stepped back) mean the same on every block that has parts.
- **Low specificity.** Every rule sits under `:where(.k)`, so a class or inline style in the widget always wins.

## Blocks

### Layout

| Class | What it does |
|---|---|
| `k-stack` | children in a column, 12 px apart |
| `k-row` | children in a line that wraps; `k-between` spreads them, `k-top` and `k-base` align them |
| `k-grid` | equal columns that fold by themselves; `style="--k-min:240px"` sets the narrowest column (160 px by default) |
| `k-split` | two columns on a wide screen, one on a phone |
| `k-grow`, `k-end` | in a row: take the free space, or sit at the far end |
| `k-center` | centers what is inside |
| `k-scroll` | lets a wide table scroll sideways |
| `k-pager` + `k-pages` | children become pages to flip through, with `data-go` buttons and a `data-page` counter |

### Text

`k-title` (15 px, medium), `k-sub` (13 px, secondary), `k-eyebrow` (12 px label above a block), `k-src` (12 px source or as-of line), `k-hero` (28 px key value in the accent color, with `<small>` for its unit), `k-xl` (44 px in the voice font), `k-small` and `k-muted` (13 px, secondary color), `k-num` (tabular digits), `k-mono`, `k-nowrap`, `k-ltr` (keeps a number, formula or path left to right inside right-to-left text), and the colors `k-c-accent`, `k-c-ok`, `k-c-warn`, `k-c-bad`, `k-c-muted`.

### Content

| Class | Markup |
|---|---|
| `k-card` | the soft block. `k-line` gives an outline instead, `k-pick` marks the suggested one |
| `k-head` | a card's first row: `k-icon` or `k-avatar`, then a title and a sub line |
| `k-stat` | `<span>label</span><b>value</b><small>note</small>`; add `k-key` for the one that matters |
| `k-kv` | `<dl>` of `<dt>` label and `<dd>` value; `k-lines` adds hairlines |
| `k-list` | `<ul>` rows with a value at the far end; `<small>` inside is a second line |
| `k-note` | a remark; `<b>` inside is its title |
| `k-badge`, `k-tag` | pills |
| `k-quote`, `k-code`, `k-kbd` | a pull quote with `<cite>`, a code block with `<mark>`, a key cap |
| `k-tip` | a term with `data-tip="what it means"`, shown on hover or focus |
| `k-acc`, `k-flip` | `<details>` as an accordion row or as a flash card |
| `k-hr` | a hairline |

### Data

| Class | Markup |
|---|---|
| `k-table` | a plain table; `k-num` on number columns, `tr.k-on` for the row that matters, `data-sort` to make headers sort |
| `k-bars` | per row `<span>label</span><i style="--v:62"></i><b>62%</b>`; `--v` runs 0 to 100, `i.k-on` is the accent bar |
| `k-cols` | per column `<i style="--v:58" data-v="14"></i><span>Mon</span>`; `--k-h` sets the height |
| `k-parts` | one bar cut into shares: `<i style="--v:55"></i><i class="k-h-teal" style="--v:30"></i>` |
| `k-progress` | `<i class="k-progress" style="--v:25"></i>` |
| `k-meter` | `<span class="k-meter"><i class="k-on"></i><i></i><i></i></span>` |
| `k-ring` | `<span class="k-ring" style="--v:72">72%</span>` |
| `k-span` | a range on a scale: `style="--a:19;--b:82;--m:50"` for from, to and a marker |
| `k-cells` | a strip of boxes for an array or a memory row; a second strip with `k-labels` puts indexes under it |
| `k-heat` | a grid of `<i data-l="0">` to `<i data-l="4">`; `--k-n` sets the columns (7 by default) |
| `k-cal` | a month: seven `<span>` day names, then a `<b>` per day; `k-on`, `k-mark`, `k-dim` |
| `k-spark` | `<svg class="k-spark" data-points="14,18,16,22"></svg>` |
| `k-legend` + `k-sw` | a key for hues: `<span><i class="k-sw k-h-teal"></i>Compile</span>` |

### Sequences

| Class | Markup |
|---|---|
| `k-timeline` | `<ol>` of `<li><time>09:00</time><div><b>Title</b><small>detail</small></div></li>` |
| `k-steps` | `<ol>` of `<li><div><b>Title</b><small>detail</small></div></li>`, numbered by itself |
| `k-caps` | the same markup, as numbered captions under a drawing in `k-fig` |
| `k-flow` | `<ol>` of short `<li>` joined by arrows |
| `k-check` | `<ul>` of `<li><label><input type="checkbox"><span>Text</span></label></li>` |
| `k-pros` | two `<ul>`: `k-plus` and `k-minus` |
| `k-tree` | nested `<ul>` with guide lines |

### Controls

| Class | Markup |
|---|---|
| `k-controls` | a soft block that groups the controls of a widget |
| `k-field` | `<label for="x">Name</label><input type="range" id="x" name="x" …><output>…</output>` |
| `k-seg` | a segmented choice: `<label><input type="radio" name="x" value="a" checked>A</label>` |
| `k-chips` | the same with radios or checkboxes, as loose pills |
| `k-stepper` | `<button data-step="-1">−</button><output data-out="n">4</output><button data-step="1">+</button><input type="hidden" name="n" value="4" min="1" max="12">` |
| `k-toggle` | `<label class="k-toggle"><input type="checkbox" name="x">Text</label>` |
| `k-btn` | on a `<button>`: `k-primary`, `k-sm`, `k-ghost` |

### Questions

For forms that ask the reader to choose and send the answers back to the chat.

| Class | Markup |
|---|---|
| `k-form` | the form; `data-title="Round 1 answers"` starts the message it sends |
| `k-q` | a `<fieldset>` per question with a `<legend>`; `data-k="Short name"` names it in the message |
| `k-why` | one line under the question: what the answer changes |
| `k-opt` | `<label class="k-opt"><input type="radio" name="q1" data-s checked><span><b>Label</b><i class="k-tag">Suggested</i><small>What you get and what it costs.</small></span></label>`; `k-multi` with a checkbox |
| `k-tiles` | options side by side, for options that show a `k-sample` |
| `k-in` | the free-text box of a question |
| `k-foot` | the last row: a `data-changed` summary and the `data-submit` button |
| `k-sent` | an empty `<p>` that receives the sent text, as a copy to fall back on |

`data-s` marks the suggested option, `k-tag k-warn` marks a choice that is hard to undo. The message reads `Round 1 answers. Short name: Label [note: …] · … · Changed from your suggestions: …`.

## The script

Scripts run once the widget has finished streaming. `kit.min.js` then wires the markup:

**State.** Every input, select and textarea with a `name` inside `.k` is one value. Sliders and number-like values are numbers. A radio or checkbox without a `value` counts as its label's `<b>` text. Several checkboxes with one name make a list; a single one is true or false. `data-count="done"` on a checklist adds `done`, `done_of` and `done_pct`.

**Computed values.** One function feeds everything, so the numbers on screen cannot disagree:

```html
<script>K.calc(s => ({ total: s.guests * 250, each: s.guests * 250 / s.days }))</script>
```

**Showing.**

| Attribute | Effect |
|---|---|
| `data-out="key"` | shows the value, formatted; `data-d="1"` fixes the decimals |
| `data-show="rule"` | shows the element only while the rule holds |
| `data-on`, `data-mark`, `data-dim="rule"` | set `k-on`, `k-mark`, `k-dim` while the rule holds |
| `data-var="key"` | writes the value into `--v` (or `data-var="key:--a"`) |

A rule is `key`, `!key`, `key=a|b`, `key!=a`, `key>5`, `key<=5`, or several joined with `&`.

**Buttons.**

| Attribute | Effect |
|---|---|
| `data-step="1"` | moves the input of its `k-stepper`, inside the input's min and max |
| `data-set="guests=6,days=3"` | sets controls to a preset |
| `data-send="Plan it for {guests} guests"` | sends that line to the chat |
| `data-go="1"` | next page of the `k-pages` in its `k-pager`; `-1` for back |
| `data-timer="600"` | a countdown in seconds, started and reset by the button |
| `data-submit` | sends a `k-form` |

**A widget's own parts.** `K.draw(fn)` is the hook for anything the kit does not draw itself, such as a hand-made SVG: `fn(values, state)` runs once when it is registered and again after every change, after the kit has painted. Compute in `K.calc`, draw in `K.draw`:

```html
<script>
K.calc(s => ({ flux: s.e * s.a * Math.cos(s.th * Math.PI / 180) }));
K.draw(o => document.getElementById('plate').setAttribute('transform', 'rotate(' + -o.th + ' 190 120)'));
</script>
```

`K.state`, `K.out`, `K.set()`, `K.refresh()` and `K.fmt()` are there for a widget's own script too.

**The stylesheet guard.** An app that shows a finished widget in one go inserts the markup and then runs the scripts. The stylesheet and the script are then fetched together, and the script can run first. So the script checks that the kit's styles are in. If they are not, it waits a quarter of a second and then adds the stylesheet that sits next to it (`kit.min.css`, or `kit.he.min.css` under `dir="rtl"`). It adds it at once when the widget's own link is missing or fails. `K.css` says how it went: `ok` (the styles were there before the script), `late` (the widget's own link arrived after it), `added` (the kit's copy did the job) or `failed`. `K.env()` returns that as one line, with the load times, the app, the width and the mode. `data-env` on a `k-form` appends that line to the message the form sends.

This is why the script line belongs in every widget, also in one where nothing reacts.

## Rules a widget should keep

1. **Write the opening values into the markup.** The script only confirms them. The widget then reads right while it streams, and still reads right if the script never loads.
2. **Hide nothing yourself.** Only the script hides (`data-show`, pages), and only after streaming. An element that starts hidden says so with the `hidden` attribute and a `data-show` rule.
3. **Text stays in the answer.** A widget holds the visual, not paragraphs.
4. **Numbers are rounded where they are shown**, and every number printed twice comes from one `K.calc`.
5. **In Hebrew**, load `kit.he.min.css`, set `dir="rtl"` on the root, and wrap a number with its Latin unit, a formula or a path in `<bdi dir="ltr">`. Arrays (`k-cells`) and ranges (`k-span`) stay left to right by themselves.

## Gallery

`gallery/` holds one widget per file, each as it would be sent to the chat:

| File | Shows |
|---|---|
| `01-stats.html` | stat tiles, bars, a source line |
| `02-compare.html` | two options side by side with a second hue |
| `03-calculator.html` | linked controls feeding a key value through `K.calc` |
| `04-steps.html` | timeline, checklist with a count, timer, steps |
| `05-figure.html` | a stepped explainer on `k-cells` with no script of its own |
| `06-form.html` | a round of questions with suggestions, samples, a slider and notes |
| `07-data.html` | sortable table, columns, parts, ring, range, heat grid, calendar, trend lines |
| `08-more.html` | notes, flow, tree, filtered list, flash cards, accordion, quote, code, small pieces |
| `09-figure.html` | a drawing with numbered captions |
| `10-hebrew.html` | a right-to-left calculator and form |
| `11-options.html` | option cards with a suggested pick and buttons that ask the chat |
| `12-drawing.html` | a hand-made drawing that three sliders move, through `K.calc` and `K.draw` |

`gallery/index.html` shows them all on one page, each in its own frame, in light and dark.

## Working on the kit

```
cd dev && npm install              # fonts, icons and the minifier for the tools below
python3 dev/preview.py gallery/03-calculator.html out/calc     # lint, then light and dark at 680 and 360 px on one sheet
python3 dev/preview.py gallery/10-hebrew.html out/he --rtl
python3 dev/test_kit.py            # runtime checks in a headless browser, and the loading checks of dev/test_load.py
python3 dev/build.py               # kit.min.css, kit.he.min.css, kit.min.js
python3 dev/gallery.py             # gallery/index.html
python3 dev/release.py             # point the docs at the newest build
```

`dev/preview.py` works offline: it answers the CDN requests for the kit from this folder, and it flags unknown `k-` classes, unknown `data-` attributes and any `data-out` whose written value differs from the computed one. `dev/shell.css` approximates the app's widget host; the app has the last word.

**Releasing.** A widget loads the kit at one exact commit, so a release never changes under an old chat.

1. Bump the version in `kit.css` and `kit.js`, run the tests, build.
2. Commit. That commit's hash is the release, and its first seven characters are enough for the address.
3. `python3 dev/release.py` points this README and the gallery at it. Commit that too.

| Version | Address | Full commit |
|---|---|---|
| 1.1.0 | `@d7703bd` | `d7703bd33ee9256600079f69afdcb4663dbf634d` |
| 1.0.0 | `@e337599` | `e33759961878b57664f92422c608d8c0fc7b2ced` |

A git tag works as well and gives a shorter address (`@1.0.1`).

## Credits

The ideas, not the code, owe a lot to three projects: [low-cognitive-load-widget](https://github.com/StellaLunaSousa/low-cognitive-load-widget) (a shared kit loaded by version tag), the inline visualization stylesheet in [openai/codex](https://github.com/openai/codex) (soft cards and class names a model already knows), and [OpenUI](https://github.com/thesysdev/openui) (how blocks compose and space).
