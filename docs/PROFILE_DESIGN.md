# Profile design notes

How the profile is built, why it is built that way, and what to change if you want it
different. Companion to [`PROFILE_CLAIMS.md`](PROFILE_CLAIMS.md), which covers the content.

---

## Concept

**Scientific Systems Atlas.** Each project is drawn as the part of its own architecture
that makes it what it is, in one shared isometric grammar: deep midnight-navy field, solids
lit from high and to the right, hairline edges, thin data lines, a faint reference lattice
underneath. The reader should be able to tell two covers apart by silhouette alone before
reading a word — a Merkle tree, a staircase of order-book depth, a radial federation, a
GPU die feeding a resource grid.

Colour carries the domain, not decoration:

| Hue | Meaning | Used by |
|---|---|---|
| Cyan `#38BDF8` | LLM, agents, retrieval | Boussole, Spec Conformance Agent |
| Violet `#A78BFA` | assurance and provenance | Vidimus |
| Indigo `#6366F1` | GPU and compute | GPU AI-RAN PHY Lab, CUDA PHY |
| Turquoise `#2DD4BF` | wireless | Sionna LA, Federated CSI, CAMoE |
| Amber `#F59E0B` | quantitative | FRIX, Market Regime Engine, AI-Capital |
| Rose `#FB7185` | refusal, risk, a withheld verdict | crisis gate, kill-switch, review rows |

Type is Inter Display for headings, Inter for text and Anonymous Pro for technical tags.

## Honesty rules the artwork follows

These are enforced by hand, and they are the reason no cover shows a number:

1. **No fabricated screenshots.** Nothing imitates a real UI, dashboard or plot from the
   projects. Every cover is a schematic.
2. **No invented measurements.** Where a chart-like shape appears — the error-rate curve on
   Sionna, the throughput standpipes on CUDA PHY — it is unlabelled, carries no axis values
   and is tagged `SCHEMATIC` in the artboard. Heights encode order, not magnitude.
3. **No third-party marks.** No logos, product marks, vendor artwork or borrowed banners.
   The seal glyph on the Vidimus cover is an invented shape, not a certification mark.
4. **Results live in text.** Every figure is in the README prose, next to its denominator
   and a link, where it is selectable, searchable and screen-reader accessible.

## Why there is no small text inside the images

A cover is 960 × 400 in the artboard and renders about 420–860 px wide in a README, so a
15 px in-artwork label lands at roughly 7 px: too small to read, and large enough to collide
with the geometry. Early drafts had per-element labels and they fought the drawing at every
display size.

The in-scene labels are therefore switched off through `SHOW_SCENE_LABELS` in
`scripts/render_profile_assets.py`. The calls are still in the scene code, so they can be
turned back on for a larger surface — a poster, a slide, a conference booth. Only the domain
eyebrow and the project name remain in the artwork, both well above the legibility floor,
and every image carries descriptive alt text.

## Why the layout is two columns, and how that was actually tested

The first build of this profile was two columns. It was then rewritten to a single column
on the strength of a measurement that turned out to be wrong, and has now been rewritten
back. The mistake is worth recording so nobody repeats it.

GitHub's own stylesheet renders a Markdown table as:

```css
.markdown-body table { display: block; width: max-content; max-width: 100%; overflow: auto; }
.markdown-body img   { max-width: 100%; }
```

`width: max-content` with `max-width: 100%` resolves to `min(max-content, 100%)`. Because a
card's paragraphs have a very wide max-content, the table takes the full container width and
the two columns share it. It only gains a horizontal scrollbar if its **min-content** —
the widest thing in it that cannot wrap — exceeds the viewport.

That is the number to control, and there are two ways to blow it:

* **Fixed pixel widths on the cover images.** An `<img width="420">` contributes 420 px of
  min-content per cell, so two cells force 860 px and a phone scrolls sideways. Every cover
  here uses `width="100%"` instead, whose min-content contribution is zero; the three
  section-leading cards use `width="72%"` so a full-width illustration does not bury the
  text beneath it.
* **Long unbreakable tokens.** Hyphens are line-break opportunities, underscores and slashes
  are not. `insufficient_evidence` in a narrow cell set a ~170 px floor on its own; it is
  now written as prose, and `Prisma / PostgreSQL` carries spaces around the slash.
* **Ordinary long words.** Less obvious, and the one that actually bit. At 375 px three of
  the four tables still needed 27–30 px more than their slot. The first guess was oversized
  badges; shortening them changed the numbers not at all. Probing every cell settled it: the
  covers shrink to a 28 px floor, and the floor was prose — a cell holding
  "interchangeable" cannot narrow past 177 px, and two such cells plus GitHub's 13 px cell
  padding overflow a 309 px slot. Soft hyphens (`U+00AD`) give those words a break
  opportunity. They are invisible unless the word actually breaks, so desktop is unchanged
  character for character. 102 of them, placed at syllable boundaries by pyphen (en_GB,
  four characters minimum either side), never inside code spans, link targets, HTML
  attributes, or CamelCase product names such as OpenTelemetry and QuantConnect, which would
  otherwise show a hyphen that is not part of the name. Row minimum widths fell to 261, 263
  and 253 px. The cost is an invisible character in copied text; find-in-page and screen
  readers ignore it.

**The measurement error.** Headless Chrome enforces a minimum window width of about 500 px,
so `--window-size=390,…` silently lays the page out at 485 px and then crops the screenshot
to 390. That looks exactly like horizontal overflow and is not. The earlier single-column
decision rested on it.

Mobile is now measured through real device emulation — Playwright driving the same Chrome
with `viewport 390×844`, `isMobile`, `deviceScaleFactor 2`. The result at 390 px:

| | document | tables |
|---|---|---|
| 390 px viewport | `scrollWidth 390` = viewport | `370/370` on all four, no scroll |
| 414 px viewport | `scrollWidth 414` = viewport | `394/394` on all four, no scroll |
| 375 px, on github.com | `scrollWidth 375` = viewport | `309/309` on all four, no scroll |

So the grid squeezes to two ~175 px columns on a phone and the page scrolls vertically only.
It is cramped — long words wrap hard — but every card, image, badge and link stays reachable,
which is the stated trade: an excellent desktop presentation for a workable phone one.

## The animations

Twelve loops: eleven covers and the banner, each in a light and a dark variant, all
960 × 560 (the banner 1600 × 420), 64 frames at 13 fps, a 4.9 s loop that returns to its
first frame so the repeat is seamless.

They are rendered by `scripts/engine3d.py`, a small software renderer written for this:
a look-at camera with a fitted focal length and principal point, quads depth-sorted by the
painter's algorithm, a key light with a fill and a rim term, projected contact shadows
blurred at full size, and an emissive pass bloomed at quarter size and added back. No
Blender: the scenes are built from boxes, plates, grids and tubes, and a renderer that only
has to draw those is faster to direct than a DCC file, reproducible from source, and small
enough to re-render all twenty-four variants in one command.

Each loop shows that project's own behaviour rather than generic motion — a query crossing
Boussole's LLM, SQL, retrieval and verifier stages; a Merkle tree building upward in Vidimus
and a signature closing it; a wavefront crossing CUDA's three matrices, one cell at a time,
then a block, then a diagonal front. The static `-light` and dark stills are the same
scene at t = 0, served to `prefers-reduced-motion: reduce`.

`minimize_size=True` folds away frames the encoder judges identical, which is a useful
check: a loop that survives as 20 frames of 64 was barely moving. That is how the CUDA
scene was caught and rebuilt.

Hierarchy comes from the grid itself. Paired cards share a row; the project that leads a
section gets a `colspan="2"` row of its own. Where a section has an odd number of projects,
the last one takes the full width, which is why Spec Conformance Agent, CAMoE and AI-Capital
each close their section.

## Pipeline

```text
scripts/iso.py                     isometric primitives: projection, solids, grids,
                                   nodes, links, panel, auto-fit
scripts/render_profile_assets.py   one scene function per project, plus the hero
assets/profile/src/*.svg           generated SVG sources, kept for provenance
assets/profile/*.webp              rendered output referenced by the README
```

Regenerate everything with:

```bash
python scripts/render_profile_assets.py --out assets/profile
python scripts/render_profile_assets.py --only camoe      # one cover
python scripts/render_profile_assets.py --check           # tool availability only
```

Requirements: Python 3.10+, `rsvg-convert` (librsvg) and Pillow with WebP. No network
access, no paid service, no proprietary asset. Rendering runs SVG → PNG at 1440 px (2000 px
for the hero) → WebP at quality 82–84.

### The auto-fit pass

Each scene is drawn twice. The first pass runs on a unit-scale canvas purely to record the
extent of the geometry; the second scales and offsets it to fill a target rectangle. Only
the geometry is scaled — stroke widths and type sizes stay in absolute pixels — so a dense
cover and a sparse one keep the same line weight and the set reads as one system.

The vertical scale may drop to 0.52 of the horizontal one. That lowers the camera: the
projection stays axonometric and every parallel stays parallel, but a diagonal flow can fill
a wide card instead of shrinking to fit its own height. Background lattices are excluded
from the extent, or the floor would decide the framing.

## Weight

| Asset | Pixels | Size |
|---|---|---|
| hero, each theme | 2000 × 525 | ~53 KB |
| 11 covers, each theme | 1440 × 840 | 24–52 KB each |

About **470 KB on first paint** — one theme only, since the browser fetches a single
`<source>` — against the 2 MB budget. The second theme and the SVG sources in
`assets/profile/src/` sit in the repository without ever reaching a reader.
`scripts/check_profile.py` enforces the budget.

Covers moved from 960 × 400 to **960 × 560**. At half width in a two-column grid the older
ratio left the diagram about 100 px tall at display size; the taller artboard gives it room
without making the card dominate its own text.

## What is deliberately absent

No contribution-snake, no streak counters, no `github-readme-stats` panels, no flag emoji
standing in for languages, no visitor counter, no typing animation. Each is
either a third-party availability dependency, an unverifiable metric, or decoration a
hiring manager has seen a thousand times. The profile also sets no green status badge by
hand. The per-card badges are four to seven `shields.io` labels naming techniques that
project actually demonstrates, plus live `pypi/v` badges that update themselves rather than
freezing a version number into the page. They are the one third-party dependency on this
page: if `shields.io` is unreachable the badges fail to paint, which is why every technique
they name is also written in the card's prose. `check_profile.py` still rejects any
hand-written *status* badge claiming a result.

## Constraints of the surface

GitHub renders the README with a strict HTML sanitiser. No scripts, iframes, stylesheets,
inline `style` attributes, custom CSS, WebGL or hover behaviour survive it. The profile uses
only GFM plus the HTML GitHub actually keeps: `<picture>`, `<source>`, `<img>` with `width`
and `alt`, `<a>`, `<sub>`. "Responsive" here means legibility, sizing and theme adaptation —
there is no interactive layer, and the README does not claim one.

## Verification

```bash
python scripts/check_profile.py            # paths, anchors, budget, alt text, placeholders
python scripts/check_profile.py --net      # also probe external URLs
```

The checker also fails the build on anything GitHub strips (`<script>`, `<iframe>`,
`<style>`, inline `style=`) and on third-party stats widgets or hand-written status badges,
so the README cannot quietly drift back toward them.
