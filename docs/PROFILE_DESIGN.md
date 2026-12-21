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

Twelve loops — the banner and eleven project covers — each in a light and a dark variant,
plus a still of each for `prefers-reduced-motion: reduce`. Covers are 960 × 560 and 48
frames; the banner is 1200 × 315 and 54 frames.

The covers are schematics rather than scenery. Each one names its project, carries an
eyebrow for its domain, diagrams the actual path through the system in labelled blocks,
and ends on a caption line that states that path in words: *Question → SQL / RAG →
evidence-checked answer*, *Trace hashes → Merkle root → signed attestation*, *OFDM pilots →
LS / MMSE → channel reconstruction*. Where a result is not a measurement the picture says
so inside the frame — *Schematic grid*, *schematic compute*, *Synthetic MoE experiment*,
*Conceptual execution replay · no comparative performance implied*.

The banner is a rotating 3-D network globe over a wave backdrop, labelled with three
specialties. The rotation is real: vertices are transformed per frame, not a 2-D picture
spun. It is pure white and borderless in both themes — the same two files are served to
each — so it sits on the page rather than as a panel pasted onto it. It depicts research
domains, not a deployed system, and names no project.

## Pipeline

```text
scripts/profile_motion/render_hero.py     the banner: 3-D globe, wave backdrop, labels
scripts/profile_motion/render_motion.py   the eleven project schematics
scripts/profile_motion/build_package.py   packages the rendered set
scripts/profile_motion/descriptions.json  per-cover alt text and visual description
scripts/profile_motion/hero-source/       the wave backdrop the banner composites over
scripts/profile_motion/fonts/             Inter, Space Grotesk, DejaVu Sans Mono, with
                                          their OFL and licence files
```

```sh
python3 -m pip install Pillow numpy scipy
python3 scripts/profile_motion/render_hero.py
python3 scripts/profile_motion/render_motion.py
```

Everything is rendered from code with NumPy, SciPy and Pillow. No external logo, no
screenshot, no generated image.

The earlier pipeline — `render_profile_assets.py`, `scenes3d.py`, `engine3d.py` and
`iso.py`, which drew isometric scenes — is removed rather than left in place. Two
generators writing the same paths is a trap: the next person to run the old one would
quietly overwrite this artwork. The history has them if they are ever wanted.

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
