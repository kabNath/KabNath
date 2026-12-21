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

## Why the layout is one column

The brief asked for a two-column card grid, and the first build had one. It was rendered at
1280, 768 and 390 px and the 390 px result was the problem: GitHub's Markdown tables do not
reflow, so two columns either squeeze to about 115 px of text each — breaking project names
mid-word — or scroll horizontally. Neither is acceptable on a phone, which is where a
recruiter often opens a profile first.

The layout is therefore a single column, with hierarchy carried by image width instead of
by grid position:

* **Flagships** — Boussole, Vidimus, Spec Conformance Agent, GPU AI-RAN PHY Lab — get a
  full-width cover, a lead sentence and three bullets.
* **Everything else** gets a `width="420"` cover and a single dense paragraph.

On a phone `max-width: 100%` scales both to the screen, so nothing overflows; on a laptop
the half-width covers read clearly as the second tier. Flagships also lead their own domain
section rather than sitting in a separate "featured" grid, so no project appears twice.

If you would rather have the two-column grid back, the trade is explicit: it costs the
mobile rendering.

## Light and dark

The hero ships in two variants and GitHub picks between them with `<picture>` and
`prefers-color-scheme`. The fallback `<img>` is the dark one, so a client that ignores the
media queries still gets a complete image.

The eleven covers ship in one variant each. They are self-contained panels with their own
deep field and a hairline frame, so they sit correctly on either GitHub theme without
doubling the media budget. Eleven light covers are a one-line change
(`build(fn, ..., dark=False)` in the cover loop) if you decide you want them.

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
| `hero-dark.webp` | 2000 × 525 | ~53 KB |
| `hero-light.webp` | 2000 × 525 | ~57 KB |
| 11 covers | 1440 × 600 each | 24–39 KB each |

About **402 KB on first paint** (one hero theme plus eleven covers), against the 2 MB
budget. Sources in `assets/profile/src/` add ~276 KB to the clone and are never fetched by
a reader. `scripts/check_profile.py` enforces the budget.

## What is deliberately absent

No contribution-snake, no streak counters, no `github-readme-stats` panels, no badge wall,
no flag emoji standing in for languages, no visitor counter, no typing animation. Each is
either a third-party availability dependency, an unverifiable metric, or decoration a
hiring manager has seen a thousand times. The profile also sets no green status badge by
hand; CI badges, where shown, are the repositories' own.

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
