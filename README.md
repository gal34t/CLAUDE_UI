# CLAUDE_UI

A small kit of stackable blocks for the widgets Claude draws inside a chat answer. One stylesheet and one script, loaded from a CDN, so a widget is a few lines of markup: no CSS of its own, and usually no script either. A drawing layer turns a short description into a graph or a diagram, so a drawing is a few lines too.

It is unofficial: not made or endorsed by Anthropic. It only uses the color and type tokens the Claude app already gives every widget, so a widget built with it follows the app's light and dark modes and looks like part of the page.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@kit-1.2/kit.min.css">
<div class="k">
  <div class="k-grid">
    <div class="k-card k-stat"><span>On the box</span><b>1 TB</b></div>
    <div class="k-card k-stat k-key"><span>In the system</span><b>931 GiB</b></div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@kit-1.2/kit.min.js"></script>
```

| File | Size, gzipped | For |
|---|---|---|
| `kit.min.css` | 5.2 KB | every widget |
| `kit.he.min.css` | 5.3 KB | Hebrew widgets: the same file with the Heebo font in front |
| `kit.min.js` | 4.4 KB | every widget: it wires controls, forms, pagers and sortable tables, and it guards the stylesheet (see below) |
| `kit.full.min.js` | 11.1 KB | a widget with a drawing: `kit.min.js` and the drawing layer in one file, loaded in its place |
| `kit.draw.min.js` | 7.0 KB | the drawing layer alone, for a page that already loads `kit.min.js` |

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

**A widget's own parts.** Graphs and diagrams have their own layer: see [Drawings](#drawings). `K.draw(fn)` is the hook for anything else the kit does not draw itself, such as a hand-made SVG: `fn(values, state)` runs once when it is registered and again after every change, after the kit has painted. Compute in `K.calc`, draw in `K.draw`:

```html
<script>
K.calc(s => ({ flux: s.e * s.a * Math.cos(s.th * Math.PI / 180) }));
K.draw(o => document.getElementById('plate').setAttribute('transform', 'rotate(' + -o.th + ' 190 120)'));
</script>
```

`K.state`, `K.out`, `K.set()`, `K.refresh()` and `K.fmt()` are there for a widget's own script too.

**The stylesheet guard.** An app that shows a finished widget in one go inserts the markup and then runs the scripts. The stylesheet and the script are then fetched together, and the script can run first. So the script checks that the kit's styles are in. If they are not, it waits a quarter of a second and then adds the stylesheet that sits next to it (`kit.min.css`, or `kit.he.min.css` under `dir="rtl"`). It adds it at once when the widget's own link is missing or fails. `K.css` says how it went: `ok` (the styles were there before the script), `late` (the widget's own link arrived after it), `added` (the kit's copy did the job) or `failed`. `K.env()` returns that as one line, with the load times, the app, the width and the mode. `data-env` on a `k-form` appends that line to the message the form sends.

This is why the script line belongs in every widget, also in one where nothing reacts.

## Drawings

`kit.full.min.js` adds two calls that fill an empty `<svg class="k-draw">` from a short spec, so nobody places coordinates by hand. The `viewBox` in the markup only reserves the space while the widget streams.

```html
<svg class="k-draw" id="rc" viewBox="0 0 560 336"></svg>
…
<script src="https://cdn.jsdelivr.net/gh/gal34t/CLAUDE_UI@kit-1.2/kit.full.min.js"></script>
<script>
K.plot('#rc', o => ({x: [0, 14], y: [0, 5.5], xl: 'time (s)', yl: 'voltage (V)',
  fn: [t => 5 * (1 - Math.exp(-t / o.tau)), 'v(t)'],
  hl: [5, 'supply, 5 V'], vl: [o.tau, 'τ'], pt: [o.tau, 3.16, '63%']}));
</script>
```

A spec is an object, or a function `(values, state) => object`: then the drawing follows the widget's controls, like everything else that reads `K.calc`.

**`K.plot(target, spec)`** draws a graph: axes with round ticks, curves, measured points, areas and reference lines.

| Entry | Shape | Draws |
|---|---|---|
| `x` | `[from, to]` | the horizontal range |
| `y` | `[from, to]` | the vertical range. Left out, it is found from the values: from zero when they are near it, around them when they are not. Give it when a control moves the curve, so the scale stays put |
| `xl`, `yl` | text | the axis titles |
| `xlog`, `ylog` | `true` | a logarithmic axis, with a tick per decade (10, 100, 1k) |
| `xf`, `yf` | `v => text` | your own tick labels |
| `grid` | `'both'` | vertical grid lines too |
| `h` | px | the height; left out, it follows the width |
| `fn` | `[f, name, style]` | the curve y = f(x), with its name at its right end |
| `data` | `[[[x, y], …], name, style]` | measured points, joined. A `null` y breaks the line |
| `area` | `[series number or f, from, to, style]` | the area under a curve |
| `hl`, `vl` | `[value, label, style]` | a dashed line across the plot |
| `pt` | `[x, y, label, style]` | a marked point |
| `seg` | `[x1, y1, x2, y2, label, style]` | a straight piece |
| `text` | `[x, y, string]` | a word at a place |

**`K.geo(target, spec)`** draws a diagram with one scale both ways and y pointing up.

| Entry | Shape | Draws |
|---|---|---|
| `x`, `y` | `[from, to]` | the window. Left out, it is fitted to the content |
| `axes` | `true` or `['x', 'y']` | axes with ticks, and their names |
| `grid` | `true` | a grid |
| `h` | px | the most height it may take |
| `vec` | `[x1, y1, x2, y2, label, style]` | an arrow |
| `seg` | `[x1, y1, x2, y2, label, style]` | a straight piece |
| `pt` | `[x, y, label, style]` | a point |
| `ang` | `[x, y, from, to, label, radius]` | an angle mark, in degrees. Exactly 90 apart draws a square corner |
| `fn` | `[f, name, style]` | the curve y = f(x), cut at the window |
| `curve` | `[t => [x, y], from, to, label, style]` | the path of a moving point: an arc, an orbit, a throw |
| `poly`, `path` | `[[[x, y], …], style]` | a closed shape, an open line |
| `circle` | `[x, y, r, style]` | a circle |
| `field` | `[(x, y) => [u, v], step, style]` | arrows on a grid, longer where the field is stronger. One per drawing |
| `pins` | `[x, y]` | numbered markers; the words go under the drawing in `k-caps` |
| `text` | `[x, y, string]` | a word at a place |

Every entry takes one item or a list of items: `fn: [f, 'name']` and `fn: [[f, 'name'], [g, 'other']]` both work.

**A style** is a few words in one string: a color (`acc` the accent, `pri` the text color, `mut` stepped back, `ok`, `warn`, `bad`, `s1` to `s8` the chart colors, or a hue such as `teal`), a line (`dash`, `dot`, `long`, `thin`, `bold`), and `fill` for a shape. Left out, curves take the chart colors in order and everything else is neutral.

What the layer takes care of:

- **Size.** The drawing is made at one unit per pixel for the width it gets (up to 560), on a phone and on a desktop, and again when that width changes. Text is the app's own 12 and 14 px, never scaled.
- **Labels** go where no line crosses them and never on top of each other.
- **Curves** are sampled where they bend: a narrow peak keeps its height, a root starts on the axis, a pole runs off the edge on both sides and is not joined across, and a step is drawn as separate levels.
- **Light and dark.** Colors are tokens and the app's chart palette, each with its dark value.
- **Hebrew.** A label with Hebrew letters is laid out right to left, and a number keeps its unit after it (`5 V`). Axes stay left to right.
- **A late stylesheet.** Shapes carry the plain look as attributes, so a drawing is thin lines, never black blobs, until the styles arrive.
- **Failure.** A spec that throws leaves one line in the drawing's place saying so.

`K.figure(name, render)` adds a kind of drawing of your own: `render(svg, spec, width, tools)` fills the svg, and `K[name](target, spec)` then sizes and redraws it like the built-in kinds. `tools` holds the layer's own helpers: `txt`, `cls`, `ticks`, `placer`, `label`, `head`, `trace`, `ink`.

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
| `13-plot.html` | a graph from `K.plot`: a curve, two reference lines and a point that follow a slider |
| `14-vectors.html` | a diagram from `K.geo`: two vectors, the shadow of one on the other, an angle and a square corner |
| `15-drawing-with-the-layer.html` | the drawing of file 12 again, from a spec: 2.8 KB where the hand-made one is 4.6 KB |
| `16-hebrew-plot.html` | a graph in a right-to-left widget, with Hebrew labels |

`gallery/index.html` shows them all on one page, each in its own frame, in light and dark.

## Working on the kit

```
cd dev && npm install              # fonts, icons and the minifier for the tools below
python3 dev/preview.py gallery/03-calculator.html out/calc     # lint, then light and dark at 680 and 360 px on one sheet
python3 dev/preview.py gallery/10-hebrew.html out/he --rtl
python3 dev/states.py gallery/14-vectors.html out/v "th=0,len=4" "th=180,len=1"    # the same widget at several positions of its controls
python3 dev/test_kit.py            # every check: the runtime, loading (dev/test_load.py) and drawings (dev/test_draw.py)
python3 dev/build.py               # kit.min.css, kit.he.min.css, kit.min.js, kit.draw.min.js, kit.full.min.js
python3 dev/gallery.py             # gallery/index.html
python3 dev/release.py             # point the docs at the release line and record the release
```

`dev/preview.py` works offline: it answers the CDN requests for the kit from this folder, and it flags unknown `k-` classes, unknown `data-` attributes, any `data-out` whose written value differs from the computed one, a drawing whose `viewBox` reserves a different height than the one it is drawn at, and a drawing that failed. `dev/shell.css` approximates the app's widget host; the app has the last word.

**Releasing.** A widget loads the kit from a release line: a branch named after the first two numbers of the version, such as `kit-1.2`.

- A fix (1.2.1) moves that branch, so every widget on the line gets it by itself. How long that takes: jsDelivr's servers keep a branch for up to 12 hours, and a browser that already loaded a file from the line may keep its copy for up to 7 days (`cache-control: public, max-age=604800, s-maxage=43200`). A date after a question mark in the address, such as `kit.min.css?d=2912`, makes a browser fetch the file again each day.
- A release with new parts (1.3.0) opens a new line, `kit-1.3`. A widget written for the new parts then never meets an older copy of the kit. Older lines are moved along as well, for as long as the new release passes with their gallery widgets.
- Every release also stays at its exact commit, which never changes: the table below.

1. Bump the version in `kit.css`, `kit.js` and `kit.draw.js`, run the tests, build.
2. Commit.
3. `python3 dev/release.py` writes the line's address into this README and the gallery, and adds the release to the table. Commit that too.
4. Push `main`, then move the line: `git push origin main:refs/heads/kit-1.2`.

| Version | Line | Exact | Full commit |
|---|---|---|---|
| 1.2.0 | `@kit-1.2` | `@4697d83` | `4697d835df593a5ec2a5495e74f3106faaef26fe` |
| 1.1.0 | | `@d7703bd` | `d7703bd33ee9256600079f69afdcb4663dbf634d` |
| 1.0.0 | | `@e337599` | `e33759961878b57664f92422c608d8c0fc7b2ced` |

## Credits

The ideas, not the code, owe a lot to three projects: [low-cognitive-load-widget](https://github.com/StellaLunaSousa/low-cognitive-load-widget) (a shared kit loaded by version tag), the inline visualization stylesheet in [openai/codex](https://github.com/openai/codex) (soft cards and class names a model already knows), and [OpenUI](https://github.com/thesysdev/openui) (how blocks compose and space).
