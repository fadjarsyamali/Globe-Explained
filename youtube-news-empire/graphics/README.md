# Red Ticker — Graphics Kit

Every Red Ticker graphic (thumbnails, video overlays, Shorts frames and brand assets) is generated from a **JSON job file**. To make a new episode's graphics, you edit the words and render. The design stays consistent without anyone opening Photoshop.

```
graphics/
├── render.js          ← run this
├── jobs/
│   ├── brand.json     ← avatar, logo, wordmark, watermark, banner
│   ├── library.json   ← one example of every template (copy from here)
│   ├── lf-01.json     ← everything for LF-01 "Buy, Borrow, Die"
│   └── lf-02.json     ← everything for LF-02 "Which Jobs Is AI Actually Replacing?"
├── images/            ← drop images here (documents, licensed editorial photos…)
├── src/               ← templates + brand tokens (colours, fonts)
├── fonts/             ← Anton, Inter, JetBrains Mono, Montserrat (OFL licences included)
└── out/               ← rendered PNGs, created on your computer by render.js (not stored in Git)
```

## Quick start

On your own computer (needs Node.js 18+):
```bash
cd youtube-news-empire/graphics
```
```bash
npm install && npx playwright install chromium
```
```bash
node render.js
```
Render one job only: `node render.js jobs/lf-01.json` · List templates: `node render.js --list`

Rendering all 56 graphics takes about 10 seconds. Then open `out/_overview.png` to check everything at a glance, including a **160×90 legibility test** of every thumbnail.

## Making a new episode (5 minutes)

1. Copy `jobs/lf-01.json` to `jobs/lf-02.json`.
2. Change every `"out"` path to `lf-02/...` and rewrite the `"text"`, `"source"` and so on.
3. Put any images in `images/` and reference them (e.g. `"image": "images/filing-page-47.png"`). Red Ticker is faceless: use objects, icons, documents or licensed editorial photos of the public figures in the story, never your own face. If a file is missing, the template draws a labelled placeholder so you can still check the layout.
4. `node render.js jobs/lf-02.json`
5. Drag the PNGs from `out/lf-02/` into your editor.

### Text markup
- `*word*` → accent colour (yellow on thumbnails and WHAT IF cards, cyan on FACT cards, red on TAKE cards)
- `\n` → line break
- Long text **shrinks automatically** to fit Shorts frames and thumbnail boxes. If it gets too small, cut words. A thumbnail should have 2–4 words.

### `"verify": true`
Puts a pink **VERIFY BEFORE USE** stamp on a card. Use it on any card with a figure that hasn't been fact-checked yet. Once you've checked the figure against its source, set it to `false` and re-render. The LF-01 cards for the ProPublica numbers, the estate tax and the steelman source are stamped until you complete the fact-check sheet in `scripts/LF-01_buy_borrow_die.md`.

## Template reference

### Brand (`jobs/brand.json`)
| Template | Size | Use |
|----------|------|-----|
| `avatar` | 800×800 | YouTube profile picture (circle crop safe) |
| `logo-mark` | 1200×800, transparent | Logo on its own |
| `wordmark` | 1600×360, transparent | Logo + name. `color` prop for a black version |
| `watermark` | 150×150, transparent | YouTube Studio → Customisation → Branding → Video watermark |
| `banner` | 2560×1440 | Channel banner. `guides: true` renders the safe-area check version |

### Video overlays: 1920×1080, transparent PNG (place above footage)
| Template | Props | When in the script |
|----------|-------|--------------------|
| `card` | `kind` (`fact` · `whatif` · `take` · `steelman`), `text`, `source`, `tag`, `position: "lower"`, `size`, `verify` | 🟦 FACT = sourced fact · 🟨 WHAT IF = labelled theory · 🟥 OUR TAKE = opinion · ⬜ THE OTHER SIDE = steelman |
| `data-card` | `title`, `rows: [[label, value, highlight?]]`, `note`, `kind` (colour: `example` · `fact` · `take`), `tag`, `verify` | Worked examples, numbers |
| `lower-third` | `name`, `title` | Names of people speaking in clips, or the host |
| `source-tag` | `source`, `date` | Bottom-left source line under any clip or screenshot |
| `text-pop` | `text`, `size`, `style: "yellow"` | The punchy on-screen phrases marked `[T: …]` in scripts |
| `headline-card` | `outlet`, `headline`, `date`, `kicker`, `size`, `verify` | Replaces website screenshots. **The headline must be copied word for word from the real article** |
| `quote-card` | `quote`, `who`, `role`, `source`, `size`, `verify` | Public statements by CEOs, officials and so on. Exact wording only |
| `ticker-crawl` | `label`, `items[]` | 3840 px wide: animate its X position from 0 to −1920 over ~10 s. Real headlines only |

### Full-screen cards: 1920×1080, opaque
| Template | Props | Use |
|----------|-------|-----|
| `step-card` | `number`, `label`, `sub`, `kicker` | Chapter / step breaks |
| `scenario-split` | `a`, `b`, `labelA`, `labelB`, `question` | The "two scenarios" segment |
| `you-decide` | `a`, `aSub`, `b`, `bSub`, `title` | Comment-bait outro |
| `end-screen` | `heading`, `guides` | Final 20 s. Place YouTube's end-screen elements over the frames (use the GUIDES version to line them up) |

### Shorts: 1080×1920
| Template | Props | Use |
|----------|-------|-----|
| `shorts-hook` | `hook`, `kicker` | First frame / cover frame (doubles as the loop target) |
| `shorts-ab` | `question`, `a`, `b` | The debate prompt at the end |
| `shorts-caption` | `lines[]` | Caption style reference. Match this style in CapCut/Submagic: Montserrat Black, white, thick black outline, key word yellow |
| `shorts-safezone` | — | Overlay while editing to keep text clear of YouTube's buttons (approximate; check in the app) |

### Thumbnails: 1280×720 (the five layouts from `02_content_pillars_and_packaging.md`)
| Template | Layout | Key props |
|----------|--------|-----------|
| `thumb-split` | 1 Reaction Split | `face`, `object` **or** `builtin: "certificates" \| "doc"`, `circle: {x,y,r}`, `text`, `textStyle: "yellow"` |
| `thumb-then-now` | 2 Then vs Now | `then`, `now` (left is auto-greyscaled), `thenYear`, `nowYear`, `quote`, `text` |
| `thumb-map` | 3 Big Map | `hot: {x,y}` glowing hotspot, `icon` (`chip`, `phone`, `dollar`…), `inset` image, `text` |
| `thumb-detail` | 4 Arrow & Detail | `doc: {title, subtitle, rows}` (drawn document) **or** `image` (your screenshot), `arrow: {x,y,len,angle}`, `circle`, `text` |
| `thumb-steps` | 4 variant | `steps: [{icon,label}]`, `highlight`, `text` |
| `thumb-versus` | 5 Versus | `a`, `b`, `text` (always a question) |
| `thumb-compare` | 6 Compare (**faceless default**) | `left` / `right`: each `{icon \| builtin: "doc" \| "certificates" \| image, doc, label, stamp, stampColor, stampX, stampY, ring}`, `text`, `divider: "vs" \| "bolt"` |

All thumbnails accept `series` (e.g. `"THE BILLIONAIRE PLAYBOOK"`), which adds the red series tag. Use it on every episode of a series so the videos are recognisable as a set.

**Built-in icons:** `bag`, `bank`, `grave`, `chip`, `phone`, `dollar`, `person`, `briefcase`, `crown`, `robot`.

## Rules baked into the templates
- **Colours mean something:** cyan = verified fact, yellow = theory, red = opinion. Never put an opinion on a cyan card.
- The thumbnail series tag sits top-left and the bottom-right corner is left clear for the duration stamp.
- Text stays above the vignette, so it's always full brightness.
- No realistic AI images of real people in image slots: use licensed editorial photos, your own shots, or the drawn built-ins.

## Changing the brand
All colours and fonts live in `src/brand.js` (`C` object + `@font-face`). Change a HEX code there and re-render: every graphic updates.

## Not included (do these in your editor)
- **Animated logo sting (1.5 s):** in Resolve/Premiere/CapCut, animate `out/brand/logo-mark.png`: slide in from the left (8 frames), scale punch 100→108→100 (4 frames), 2-frame glitch, plus a "news hit" sound effect.
- **Card animations:** slide each card up 40 px with a 6-frame fade-in, plus a short whoosh sound.
