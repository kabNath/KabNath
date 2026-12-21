#!/usr/bin/env python3
"""Render the profile hero and the eleven project covers.

Usage:
    python scripts/render_profile_assets.py --out assets/profile

Dependencies: Python 3.10+, ``rsvg-convert`` (librsvg) and Pillow with WebP support.
No network access and no proprietary assets. Every scene is drawn from the isometric
primitives in ``scripts/iso.py``; nothing here traces, embeds or recolours third-party
artwork, and no element depicts a measured value.

Charts that appear inside a cover are *shape only*: they carry no axis values and are
tagged SCHEMATIC. Results live in the README text, next to their denominators.
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from iso import (  # noqa: E402
    AMBER, BG_DARK, BG_LIGHT, CYAN, FONT_MONO, FONT_SANS, FONT_TEXT, INDIGO,
    INK, ROSE, SLATE_0, SLATE_1, SLATE_2, SLATE_3, SLATE_4, SLATE_5, SLATE_6,
    SLATE_7, TURQ, VIOLET, Canvas, caption, circle, curve, eyebrow, flow_dots,
    ground, iso_box, iso_grid, iso_link, iso_node, iso_plate, line, mix, panel,
    path, poly, schematic_tag, shade, text,
)

COVER_W, COVER_H = 960, 400
HERO_W, HERO_H = 1600, 420

# Cover text geometry, shared by all eleven so the grid reads as one system.
EYEBROW_XY = (40, 46)
TITLE_XY = (40, 330)


def cover_canvas(accent: str, dark: bool = True, sx: float = 1.0, sy: float = 1.0) -> Canvas:
    c = Canvas(COVER_W, COVER_H, BG_DARK if dark else BG_LIGHT, scale=1.0, ox=sx, oy=sy)
    panel(c, dark, accent)
    return c


def frame_text(c: Canvas, domain: str, title: str, accent: str, dark: bool = True) -> None:
    eyebrow(c, EYEBROW_XY, domain, accent, dark)
    c.add(
        text(TITLE_XY, title, 34, SLATE_0 if dark else "#0F172A", FONT_SANS, 700, spacing=-0.4)
    )
    c.add(
        line(
            (TITLE_XY[0], TITLE_XY[1] + 16),
            (TITLE_XY[0] + 54, TITLE_XY[1] + 16),
            accent, 3.0, 0.9,
        )
    )


# A cover is displayed about 440 px wide inside a two-column README table, so a 15 px
# label in a 960 px artboard lands at roughly 7 px: too small to read and large enough
# to collide with the geometry underneath. The naming is carried by the README text
# beside each card instead, where it is real selectable text. The calls are kept so the
# labels can be switched back on for a larger surface, such as a poster or a slide.
SHOW_SCENE_LABELS = False


def label(c: Canvas, xy, s, accent=SLATE_3, size=17, weight=600, anchor="middle"):
    if not SHOW_SCENE_LABELS:
        return
    c.add(text(xy, s, size, accent, FONT_MONO, weight, anchor=anchor, spacing=0.6))


# ===========================================================================
# 1. Boussole — question to inspectable SQL and retrieved evidence
# ===========================================================================

def antenna(c: Canvas, x, y, h, color, *, arcs=3, sw=2.0, opacity=0.9):
    """A sector mast: vertical pole, three cross-arms, and tight radiation arcs."""
    base, top = c.p(x, y, 0.0), c.p(x, y, h)
    out = [line(base, top, shade(color, 0.95), sw, opacity)]
    out.append(circle(base, 2.4, shade(color, 0.8), None, 0, 0.55 * opacity))
    for k in range(3):
        zz = h * (0.62 + k * 0.16)
        aw = 0.26 - k * 0.05
        out.append(line(c.p(x - aw, y - aw, zz), c.p(x + aw, y + aw, zz),
                        shade(color, 1.15), sw * 0.6, opacity * 0.9))
    for k in range(arcs):
        r = 5.0 + k * 4.5
        out.append(path(
            f"M{top[0] - r:.1f},{top[1] + r * 0.42:.1f} "
            f"A{r:.1f},{r * 0.5:.1f} 0 0 1 {top[0] + r:.1f},{top[1] + r * 0.42:.1f}",
            "none", shade(color, 1.25), 1.3, opacity * (0.62 - k * 0.16),
        ))
    c.add("".join(out))
    return top


def scene_boussole(c, dark=True) -> Canvas:
    A = CYAN
    ground(c, -5, -5, 11, 11, 11, 11, A, dark)

    # question token entering from the left
    iso_box(c, -4.6, 1.2, 0.0, 1.5, 1.5, 0.55, mix(SLATE_6, A, 0.35))
    iso_node(c, -3.85, 1.95, 0.9, 3.0, A, ring=True)

    # router prism
    rp = c.p(-1.4, 1.95, 1.5)
    c.add(poly(
        [c.p(-2.1, 1.25, 0.0), c.p(-0.7, 1.25, 0.0), c.p(-0.7, 2.65, 0.0), c.p(-2.1, 2.65, 0.0)],
        shade(A, 0.35), shade(A, 0.8), 0.8, 0.85,
    ))
    c.add(poly(
        [c.p(-2.1, 1.25, 0.0), c.p(-0.7, 2.65, 0.0), rp], shade(A, 0.55), shade(A, 1.1), 0.9, 0.9,
    ))
    c.add(poly(
        [c.p(-0.7, 1.25, 0.0), c.p(-0.7, 2.65, 0.0), rp], shade(A, 0.75), shade(A, 1.25), 0.9, 0.95,
    ))
    iso_link(c, (-3.7, 1.95, 0.6), (-2.2, 1.95, 0.7), A, sw=2.0, opacity=0.9)

    # lower lane: read-only relational store (stacked slabs)
    for i in range(3):
        iso_box(c, 0.7, 3.3, i * 0.42, 2.3, 1.7, 0.34,
                mix(SLATE_7, A, 0.18 + i * 0.1), edge=shade(A, 0.75))
    c.add(path(
        f"M{c.p(0.95, 3.55, 1.3)[0]:.1f},{c.p(0.95, 3.55, 1.3)[1]:.1f} "
        f"l 14,8 l -14,8", "none", shade(A, 1.3), 1.8, 0.85,
    ))
    iso_link(c, (-0.9, 2.4, 0.9), (0.6, 3.5, 1.3), A, sw=1.8, opacity=0.8, lift=10)
    flow_dots(c, (-0.9, 2.4, 0.9), (0.6, 3.5, 1.3), A, 3, 1.8, 0.75, lift=10)

    # upper lane: hybrid retrieval index (sparse + dense cells)
    iso_plate(c, 0.7, -0.5, 0.95, 2.3, 1.7, mix(INK, A, 0.14), opacity=0.95,
              stroke=shade(A, 0.7), sw=0.8)
    iso_grid(c, 0.7, -0.5, 0.96, 2.3, 1.7, 6, 5, shade(A, 0.95), sw=0.5, opacity=0.4)
    import random as _r
    _r.seed(7)
    for _ in range(11):
        gx = 0.7 + 2.3 * (_r.randrange(6) + 0.5) / 6
        gy = -0.5 + 1.7 * (_r.randrange(5) + 0.5) / 5
        c.add(circle(c.p(gx, gy, 0.97), 2.4, A, None, 0, _r.uniform(0.35, 0.95)))
    iso_link(c, (-0.9, 1.5, 0.9), (0.6, 0.35, 0.95), A, sw=1.8, opacity=0.8, lift=10)
    flow_dots(c, (-0.9, 1.5, 0.9), (0.6, 0.35, 0.95), A, 3, 1.8, 0.75, lift=10)

    # evidence / numeric validation gate
    gx, gy = 4.0, 1.95
    g = [c.p(gx, gy - 1.05, 0.95), c.p(gx + 1.05, gy, 0.95),
         c.p(gx, gy + 1.05, 0.95), c.p(gx - 1.05, gy, 0.95)]
    c.add(poly(g, mix(INK, A, 0.3), shade(A, 1.2), 1.4, 0.95))
    cp = c.p(gx, gy, 0.95)
    c.add(path(
        f"M{cp[0] - 7:.1f},{cp[1]:.1f} l5,5 l10,-11", "none", shade(A, 1.45), 2.6, 1.0,
    ))
    iso_link(c, (3.0, 3.9, 1.35), (gx - 0.6, gy + 0.5, 0.95), A, sw=1.7, opacity=0.8)
    iso_link(c, (3.0, 0.1, 1.0), (gx - 0.6, gy - 0.5, 0.95), A, sw=1.7, opacity=0.8)

    # answer card with rows and citations
    iso_box(c, 5.6, 1.1, 0.0, 2.1, 1.7, 0.22, mix(SLATE_7, A, 0.22), edge=shade(A, 0.8))
    for i in range(4):
        yy = 1.28 + i * 0.34
        c.add(line(c.p(5.78, yy, 0.23), c.p(7.0 if i % 2 else 7.25, yy, 0.23),
                   shade(A, 1.15 if i == 0 else 0.95), 2.0, 0.85 if i == 0 else 0.5))
    iso_link(c, (5.15, 1.95, 0.95), (5.5, 1.95, 0.3), A, sw=2.0, opacity=0.9)

    # serving plane: two small, separate adapter services
    for i, lab in enumerate(("sql", "agent")):
        iso_box(c, 5.7 + i * 1.25, 4.3, 0.0, 0.95, 0.95, 0.28,
                mix(SLATE_7, VIOLET, 0.22), edge=shade(VIOLET, 0.8))
        iso_node(c, 6.17 + i * 1.25, 4.77, 0.45, 2.2, VIOLET, halo=False)
    c.add(line(c.p(5.9, 5.45, 0.0), c.p(7.75, 5.45, 0.0), shade(VIOLET, 0.85), 1.0, 0.5))

    frame_text(c, "LLM · agentic · evaluation", "Boussole", A, dark)
    return c


# ===========================================================================
# 2. Vidimus — chained events, Merkle root, signed envelope, offline verify
# ===========================================================================
def scene_vidimus(c, dark=True) -> Canvas:
    A = VIOLET
    ground(c, -5, -3, 10, 9, 10, 9, A, dark)

    # timestamped event chips on a baseline
    leaves = []
    for i in range(8):
        x = -4.3 + i * 0.95
        iso_box(c, x, 4.2, 0.0, 0.62, 0.62, 0.16 + (i % 3) * 0.05,
                mix(SLATE_7, A, 0.2), edge=shade(A, 0.7))
        leaves.append((x + 0.31, 4.51, 0.3))
    c.add(line(c.p(-4.4, 5.1, 0.0), c.p(3.6, 5.1, 0.0), shade(A, 0.8), 1.0, 0.45))
    label(c, (c.p(-0.4, 5.1, 0.0)[0], c.p(-0.4, 5.1, 0.0)[1] + 20),
          "append-only trace", SLATE_4, 15, 600)

    # Merkle tree rising in perspective
    level = leaves
    z = 0.3
    while len(level) > 1:
        z += 1.05
        nxt = []
        for i in range(0, len(level), 2):
            a, b = level[i], level[i + 1]
            mxp = (a[0] + b[0]) / 2
            myp = (a[1] + b[1]) / 2 - 0.45
            nxt.append((mxp, myp, z))
            for child in (a, b):
                iso_link(c, child, (mxp, myp, z), A, sw=1.3, opacity=0.6, arrow=False)
        for n in nxt:
            iso_node(c, *n, 3.2, A, halo=len(nxt) <= 2, ring=len(nxt) == 1)
        level = nxt
    root = level[0]

    # signed envelope slab
    ex, ey, ez = 3.9, 1.0, root[2] - 0.6
    iso_box(c, ex, ey, ez, 2.0, 1.5, 0.26, mix(SLATE_7, A, 0.3), edge=shade(A, 1.0))
    tp = c.p(ex + 1.0, ey + 0.75, ez + 0.27)
    c.add(path(
        f"M{tp[0] - 26:.1f},{tp[1] - 8:.1f} l26,13 l26,-13", "none", shade(A, 1.35), 2.0, 0.9,
    ))
    # wax-seal glyph: a ring with a key bit, not any real certification mark
    sp = (tp[0] + 2, tp[1] + 16)
    c.add(circle(sp, 8.5, mix(INK, A, 0.45), shade(A, 1.4), 1.6, 0.98))
    c.add(circle(sp, 3.2, shade(A, 1.5), None, 0, 0.95))
    c.add(path(f"M{sp[0] + 3:.1f},{sp[1]:.1f} l9,0 m-3,0 l0,3.5", "none", shade(A, 1.5), 1.8, 0.95))
    iso_link(c, root, (ex + 0.1, ey + 0.75, ez + 0.3), A, sw=1.8, opacity=0.85)

    # independent verifier, detached across an explicit offline gap
    vx, vy = 4.1, 4.0
    iso_box(c, vx, vy, 0.0, 1.9, 1.4, 0.24, mix(SLATE_7, TURQ, 0.18), edge=shade(TURQ, 0.85))
    vp = c.p(vx + 0.95, vy + 0.7, 0.25)
    c.add(path(f"M{vp[0] - 9:.1f},{vp[1]:.1f} l6,6 l12,-13", "none", shade(TURQ, 1.4), 2.6, 1.0))
    c.add(path(
        f"M{c.p(ex + 1.0, ey + 1.6, ez)[0]:.1f},{c.p(ex + 1.0, ey + 1.6, ez)[1]:.1f} "
        f"L{c.p(vx + 0.95, vy - 0.35, 0.3)[0]:.1f},{c.p(vx + 0.95, vy - 0.35, 0.3)[1]:.1f}",
        "none", shade(A, 1.1), 1.6, 0.7, dash="5 5",
    ))
    label(c, (vp[0] + 96, vp[1] + 2), "offline", SLATE_4, 15, 600)
    # pinned trust key
    kp = c.p(vx + 2.35, vy + 0.7, 0.25)
    c.add(circle(kp, 6.0, "none", shade(TURQ, 1.3), 1.8, 0.9))
    c.add(path(f"M{kp[0] + 6:.1f},{kp[1]:.1f} l11,0 m-4,0 l0,4", "none", shade(TURQ, 1.3), 1.8, 0.9))

    frame_text(c, "AI assurance · provenance", "Vidimus", A, dark)
    return c


# ===========================================================================
# 3. Spec Conformance Agent — clauses to a cited verdict matrix
# ===========================================================================
def scene_spec(c, dark=True) -> Canvas:
    A = CYAN
    ground(c, -5, -4, 11, 10, 11, 10, A, dark)

    # specification + implementation documents, stacked in perspective
    for i in range(5):
        iso_plate(c, -4.5 + i * 0.1, 0.6 + i * 0.1, 0.1 + i * 0.17, 1.9, 2.4,
                  mix(SLATE_7, A, 0.08 + i * 0.05), opacity=0.96,
                  stroke=shade(A, 0.7), sw=0.7)
    for i in range(6):
        yy = 1.0 + i * 0.33
        c.add(line(c.p(-3.85, yy, 0.96), c.p(-2.75 if i % 2 else -2.45, yy, 0.96),
                   shade(A, 0.95), 1.6, 0.45))

    # clause cross-reference graph
    nodes = [(-1.3, 0.2), (-0.2, -0.6), (0.9, 0.1), (-0.6, 1.4), (0.6, 1.6),
             (1.7, 1.0), (0.1, 2.6), (1.4, 2.5)]
    edges = [(0, 1), (1, 2), (0, 3), (3, 4), (2, 5), (4, 5), (3, 6), (4, 7), (6, 7), (1, 4)]
    for a, b in edges:
        iso_link(c, (*nodes[a], 0.9), (*nodes[b], 0.9), shade(A, 0.95),
                 sw=1.1, opacity=0.5, arrow=False)
    for i, n in enumerate(nodes):
        iso_node(c, *n, 0.9, 3.4 if i in (1, 4) else 2.5, A,
                 halo=i in (1, 4), ring=i == 4)
    iso_link(c, (-2.4, 1.8, 1.0), (-1.55, 0.6, 0.9), A, sw=1.8, opacity=0.8)
    label(c, (c.p(0.2, 3.5, 0.9)[0], c.p(0.2, 3.5, 0.9)[1] + 6), "clause graph", SLATE_4, 15, 600)

    # verdict matrix: committed / cited / routed to review — states, never counts
    mx, my = 3.3, -0.4
    iso_plate(c, mx, my, 0.9, 2.6, 3.4, mix(INK, A, 0.12), opacity=0.96,
              stroke=shade(A, 0.75), sw=0.8)
    states = [A, A, AMBER, A, ROSE, A, AMBER, A]
    for r in range(8):
        yy = my + 0.2 + r * 0.4
        col = states[r]
        c.add(line(c.p(mx + 0.18, yy, 0.92), c.p(mx + 1.35, yy, 0.92),
                   shade(col, 1.1), 2.4, 0.8))
        c.add(line(c.p(mx + 1.55, yy, 0.92), c.p(mx + 2.1, yy, 0.92),
                   shade(SLATE_4, 1.0), 2.0, 0.45))
        dot = c.p(mx + 2.42, yy, 0.92)
        c.add(circle(dot, 2.8, shade(col, 1.2), None, 0, 0.95))
    iso_link(c, (2.0, 1.2, 0.95), (mx - 0.25, 1.0, 0.95), A, sw=1.8, opacity=0.85)

    # human review lane leaving the matrix
    hp = c.p(mx + 1.3, my + 3.9, 0.9)
    c.add(circle((hp[0], hp[1] - 9), 5.2, "none", shade(AMBER, 1.2), 1.8, 0.9))
    c.add(path(f"M{hp[0] - 9:.1f},{hp[1] + 8:.1f} q9,-11 18,0", "none", shade(AMBER, 1.2), 1.8, 0.9))
    label(c, (hp[0] + 74, hp[1] + 4), "human review", SLATE_4, 15, 600)

    frame_text(c, "agentic retrieval · 3GPP", "Spec Conformance Agent", A, dark)
    return c


# ===========================================================================
# 4. GPU-Accelerated AI-RAN PHY Lab — die, kernels, resource grid, antennas
# ===========================================================================
def scene_gpu_airan(c, dark=True) -> Canvas:
    A = INDIGO
    ground(c, -6, -5, 12, 11, 12, 11, A, dark)

    # package substrate and GPU die
    iso_box(c, -4.6, 0.4, 0.0, 3.5, 3.5, 0.22, mix(SLATE_7, A, 0.12), edge=shade(A, 0.6))
    iso_box(c, -4.0, 1.0, 0.22, 2.3, 2.3, 0.3, mix(INK, A, 0.42), edge=shade(A, 1.05))
    iso_grid(c, -4.0, 1.0, 0.53, 2.3, 2.3, 8, 8, shade(A, 1.3), sw=0.45, opacity=0.5)
    # a few SMs lit — occupancy, not a measurement
    import random as _r
    _r.seed(11)
    for _ in range(14):
        i, j = _r.randrange(8), _r.randrange(8)
        c.add(circle(c.p(-4.0 + 2.3 * (i + 0.5) / 8, 1.0 + 2.3 * (j + 0.5) / 8, 0.54),
                     2.6, shade(A, 1.45), None, 0, _r.uniform(0.4, 1.0)))
    # solder pads
    for i in range(7):
        for side in (0.25, 3.62):
            c.add(circle(c.p(-4.45 + i * 0.52, 0.4 + side, 0.23), 1.7, shade(A, 0.9), None, 0, 0.55))

    # complex IQ tensor lanes leaving the die
    for i in range(5):
        y0 = 1.25 + i * 0.45
        iso_link(c, (-1.4, y0, 0.45), (0.5, y0 - 0.3, 0.75), shade(A, 1.15),
                 sw=1.5, opacity=0.5 + i * 0.07, arrow=False)
        flow_dots(c, (-1.4, y0, 0.45), (0.5, y0 - 0.3, 0.75), shade(A, 1.3), 2, 1.6, 0.7)

    # OFDM resource grid: subcarriers x symbols
    gx, gy = 0.7, -0.4
    iso_plate(c, gx, gy, 0.75, 3.1, 3.1, mix(INK, A, 0.1), opacity=0.95,
              stroke=shade(A, 0.8), sw=0.8)
    iso_grid(c, gx, gy, 0.76, 3.1, 3.1, 10, 10, shade(A, 1.0), sw=0.45, opacity=0.4)
    _r.seed(3)
    for i in range(10):          # pilot pattern: regular, every third subcarrier
        for j in range(0, 10, 3):
            c.add(poly([
                c.p(gx + 3.1 * j / 10, gy + 3.1 * i / 10, 0.77),
                c.p(gx + 3.1 * (j + 1) / 10, gy + 3.1 * i / 10, 0.77),
                c.p(gx + 3.1 * (j + 1) / 10, gy + 3.1 * (i + 1) / 10, 0.77),
                c.p(gx + 3.1 * j / 10, gy + 3.1 * (i + 1) / 10, 0.77),
            ], shade(TURQ, 1.0), None, 0, 0.42))
    label(c, (c.p(gx + 1.55, gy + 3.45, 0.76)[0], c.p(gx + 1.55, gy + 3.45, 0.76)[1] + 20),
          "resource grid", SLATE_4, 15, 600)

    # antenna masts with radiation arcs
    for i, (ax, ay, h) in enumerate(((4.7, 0.1, 2.6), (5.9, 1.9, 2.0), (4.3, 3.2, 2.3))):
        antenna(c, ax, ay, h, TURQ)
        iso_link(c, (gx + 3.1, gy + 1.0 + i * 0.9, 0.8), (ax - 0.35, ay + 0.2, h * 0.55),
                 shade(TURQ, 1.1), sw=1.3, opacity=0.5, arrow=False)

    frame_text(c, "GPU computing · AI-native RAN", "GPU AI-RAN PHY Lab", A, dark)
    return c


# ===========================================================================
# 5. CUDA PHY Channel Estimation — naive, tiled, vendor library
# ===========================================================================
def scene_cuda(c, dark=True) -> Canvas:
    A = INDIGO

    # memory hierarchy column: DRAM, L2, SM registers
    for i, (name, col, w) in enumerate((
        ("dram", SLATE_6, 2.6), ("l2", mix(SLATE_6, A, 0.45), 2.0), ("sm", A, 1.4),
    )):
        iso_box(c, -5.0, 0.6 + i * 0.1, i * 0.75, w, 1.5 - i * 0.1, 0.5,
                col, edge=shade(A, 0.8 + i * 0.15))
        tp = c.p(-5.0 + w + 0.35, 1.35, i * 0.75 + 0.3)
        label(c, (tp[0] + 2, tp[1] + 6), name, SLATE_4, 15, 700, anchor="start")
    c.add(path(
        f"M{c.p(-5.35, 1.35, 0.1)[0]:.1f},{c.p(-5.35, 1.35, 0.1)[1]:.1f} "
        f"L{c.p(-5.35, 1.35, 2.05)[0]:.1f},{c.p(-5.35, 1.35, 2.05)[1]:.1f}",
        "none", shade(A, 1.1), 1.4, 0.55, dash="4 4",
    ))

    # three matrix planes: the optimisation path, left to right
    variants = (
        ("naive", 0.0, "scatter"),
        ("tiled", 0.0, "tiles"),
        ("cuBLAS", 0.0, "solid"),
    )
    for k, (name, _, kind) in enumerate(variants):
        ox = -1.6 + k * 2.35
        oy = -0.9 + k * 0.35
        lit = 0.45 + k * 0.27
        iso_plate(c, ox, oy, 0.6, 1.95, 1.95, mix(INK, A, 0.1), opacity=0.95,
                  stroke=shade(A, 0.7 + k * 0.2), sw=0.9)
        n = 8
        if kind == "scatter":
            import random as _r
            _r.seed(5)
            iso_grid(c, ox, oy, 0.61, 1.95, 1.95, n, n, shade(A, 0.95), sw=0.4, opacity=0.35)
            for _ in range(18):
                i, j = _r.randrange(n), _r.randrange(n)
                c.add(circle(c.p(ox + 1.95 * (i + 0.5) / n, oy + 1.95 * (j + 0.5) / n, 0.62),
                             2.2, shade(A, 1.3), None, 0, 0.75))
        elif kind == "tiles":
            iso_grid(c, ox, oy, 0.61, 1.95, 1.95, n, n, shade(A, 0.95), sw=0.35, opacity=0.25)
            for ti in range(2):
                for tj in range(2):
                    c.add(poly([
                        c.p(ox + 1.95 * ti / 2, oy + 1.95 * tj / 2, 0.62),
                        c.p(ox + 1.95 * (ti + 1) / 2, oy + 1.95 * tj / 2, 0.62),
                        c.p(ox + 1.95 * (ti + 1) / 2, oy + 1.95 * (tj + 1) / 2, 0.62),
                        c.p(ox + 1.95 * ti / 2, oy + 1.95 * (tj + 1) / 2, 0.62),
                    ], shade(A, 1.15), shade(A, 1.4), 1.1, 0.26 + 0.1 * ((ti + tj) % 2)))
            iso_grid(c, ox, oy, 0.63, 1.95, 1.95, 2, 2, shade(A, 1.45), sw=1.3, opacity=0.85)
        else:
            for i in range(n):
                for j in range(n):
                    c.add(poly([
                        c.p(ox + 1.95 * j / n, oy + 1.95 * i / n, 0.62),
                        c.p(ox + 1.95 * (j + 1) / n, oy + 1.95 * i / n, 0.62),
                        c.p(ox + 1.95 * (j + 1) / n, oy + 1.95 * (i + 1) / n, 0.62),
                        c.p(ox + 1.95 * j / n, oy + 1.95 * (i + 1) / n, 0.62),
                    ], shade(A, 1.25), None, 0, 0.30 + 0.5 * ((i * 7 + j * 5) % 3) / 3))
            iso_grid(c, ox, oy, 0.63, 1.95, 1.95, n, n, shade(A, 1.5), sw=0.4, opacity=0.5)

        # throughput standpipe — relative height only, no scale, no figures
        iso_box(c, ox + 2.05, oy + 0.6, 0.6, 0.42, 0.42, 0.5 + k * 0.85,
                mix(SLATE_7, A, lit), edge=shade(A, 1.2))
        tp = c.p(ox + 0.98, oy + 2.35, 0.6)
        label(c, (tp[0], tp[1] + 20), name, SLATE_3 if k == 2 else SLATE_4, 16, 700)
        if k < 2:
            iso_link(c, (ox + 2.6, oy + 0.95, 0.75), (ox + 2.35 + 0.35, oy + 0.6 + 0.35, 0.75),
                     shade(A, 1.2), sw=1.8, opacity=0.8)

    c.add(text((COVER_W - 40, 46), "RELATIVE HEIGHTS · SCHEMATIC", 11, SLATE_4,
               FONT_MONO, 600, anchor="end", spacing=1.3, opacity=0.85))

    frame_text(c, "CUDA kernels · profiling", "CUDA PHY Channel Estimation", A, dark)
    return c


# ===========================================================================
# 6. Sionna Link Adaptation DRL — feedback loop and the MCS ladder
# ===========================================================================
def scene_sionna(c, dark=True) -> Canvas:
    A = TURQ
    ground(c, -6, -4, 12, 10, 12, 10, A, dark)

    # base station
    bx, by = -4.4, 1.6
    iso_box(c, bx, by, 0.0, 1.2, 1.2, 0.35, mix(SLATE_7, A, 0.2), edge=shade(A, 0.8))
    bt = antenna(c, bx + 0.6, by + 0.6, 2.9, A, arcs=3, sw=2.4)

    # mobile terminal across a non-stationary channel
    ux, uy = -0.6, 2.9
    iso_box(c, ux, uy, 0.0, 0.5, 0.75, 1.0, mix(SLATE_7, A, 0.3), edge=shade(A, 1.0))
    # downlink transmission
    iso_link(c, (bx + 0.9, by + 0.7, 2.4), (ux - 0.1, uy + 0.2, 1.1), A,
             sw=2.0, opacity=0.85, lift=26)
    flow_dots(c, (bx + 0.9, by + 0.7, 2.4), (ux - 0.1, uy + 0.2, 1.1), A, 4, 2.0, 0.85, lift=26)
    # ACK / NACK feedback returning
    iso_link(c, (ux + 0.1, uy + 0.9, 0.9), (bx + 1.0, by + 1.3, 0.6), shade(A, 0.85),
             sw=1.6, opacity=0.7, lift=-18, dash="5 4")
    for i, ok in enumerate((True, False, True)):
        px = c.p(-3.3 + i * 0.95, 3.6, 0.35)
        col = shade(A, 1.3) if ok else ROSE
        c.add(circle(px, 6.4, mix(INK, col, 0.3), col, 1.3, 0.95))
        if ok:
            c.add(path(f"M{px[0] - 3:.1f},{px[1]:.1f} l2.2,2.4 l4.4,-5", "none", col, 1.9, 1.0))
        else:
            c.add(path(f"M{px[0] - 2.6:.1f},{px[1] - 2.6:.1f} l5.2,5.2 m0,-5.2 l-5.2,5.2",
                       "none", col, 1.9, 1.0))
    label(c, (c.p(-2.35, 4.35, 0.35)[0], c.p(-2.35, 4.35, 0.35)[1] + 16),
          "ack / nack", SLATE_4, 15, 600)

    # MCS ladder: a staircase of modulation-and-coding steps
    sx0, sy0 = 2.2, -0.4
    for i in range(10):
        h = 0.3 + i * 0.3
        iso_box(c, sx0 + i * 0.33, sy0, 0.0, 0.3, 1.5, h,
                mix(SLATE_7, A, 0.15 + i * 0.07), edge=shade(A, 0.85 + i * 0.04))
    label(c, (c.p(sx0 + 1.7, sy0 + 1.95, 0.0)[0], c.p(sx0 + 1.7, sy0 + 1.95, 0.0)[1] + 22),
          "mcs ladder", SLATE_4, 15, 600)
    iso_link(c, (1.1, 1.4, 0.9), (sx0 - 0.3, 0.6, 0.8), A, sw=1.8, opacity=0.8)

    # schematic error-rate against signal quality — shape only
    px0, py0 = COVER_W - 212, 96
    c.add(line((px0, py0), (px0, py0 + 74), shade(A, 0.8), 1.2, 0.6))
    c.add(line((px0, py0 + 74), (px0 + 148, py0 + 74), shade(A, 0.8), 1.2, 0.6))
    curve(c, [(px0 + 6 + i * 17, py0 + 6 + 66 / (1 + math.exp(-(i - 4.0) * 1.15)))
              for i in range(9)], shade(A, 1.25), 2.2, 0.95)
    curve(c, [(px0 + 6 + i * 17, py0 + 10 + 62 / (1 + math.exp(-(i - 5.4) * 1.15)))
              for i in range(9)], SLATE_4, 1.8, 0.7, dash="5 4")
    c.add(text((px0 + 150, py0 + 90), "SCHEMATIC", 10.5, SLATE_4, FONT_MONO, 600,
               anchor="end", spacing=1.2, opacity=0.85))

    frame_text(c, "deep RL · link adaptation", "Sionna Link Adaptation DRL", A, dark)
    return c


# ===========================================================================
# 7. Federated CSI Feedback — non-IID clients, aggregation, reconstruction
# ===========================================================================
def scene_fedcsi(c, dark=True) -> Canvas:
    A = TURQ
    ground(c, -7, -5, 13, 11, 13, 11, A, dark)

    # four clients on an arc, each with a visibly different channel signature
    clients = [(-5.0, 0.2), (-5.6, 2.2), (-4.6, 4.1), (-2.9, 5.3)]
    agg = (0.6, 2.2, 3.5)
    sigs = ("dense", "sparse", "burst", "tilt")
    for i, (cx, cy) in enumerate(clients):
        iso_box(c, cx, cy, 0.0, 0.45, 0.7, 0.95, mix(SLATE_7, A, 0.28), edge=shade(A, 0.95))
        # local encoder
        iso_box(c, cx + 0.85, cy - 0.1, 0.0, 0.85, 0.85, 0.3,
                mix(SLATE_7, A, 0.16), edge=shade(A, 0.75))
        # the client's own channel statistics: four distinct textures, not data
        bx0 = cx + 0.9
        by0 = cy + 1.05
        iso_plate(c, bx0, by0, 0.02, 0.8, 0.5, mix(INK, A, 0.12), opacity=0.9,
                  stroke=shade(A, 0.6), sw=0.5)
        kind = sigs[i]
        for k in range(6):
            fx = bx0 + 0.8 * (k + 0.5) / 6
            if kind == "dense":
                hh = 0.1 + 0.05 * ((k % 2) + 1)
            elif kind == "sparse":
                hh = 0.22 if k in (1, 4) else 0.03
            elif kind == "burst":
                hh = 0.26 if k in (2, 3) else 0.04
            else:
                hh = 0.04 + k * 0.042
            c.add(line(c.p(fx, by0 + 0.25, 0.03), c.p(fx, by0 + 0.25, 0.03 + hh),
                       shade(A, 1.25), 2.1, 0.9))
        iso_link(c, (cx + 1.3, cy + 0.3, 0.35), agg, shade(A, 1.05),
                 sw=1.4, opacity=0.6, lift=16 + i * 4, arrow=True)
        flow_dots(c, (cx + 1.3, cy + 0.3, 0.35), agg, shade(A, 1.2), 2, 1.7, 0.6, lift=4)

    # global aggregation node
    ap = iso_node(c, *agg, 6.0, A, ring=True)
    c.add(circle(ap, 13.0, "none", shade(A, 1.2), 1.2, 0.45))
    c.add(circle(ap, 19.5, "none", shade(A, 1.0), 1.0, 0.22))
    label(c, (ap[0], ap[1] - 30), "fedavg", SLATE_3, 16, 700)

    # broadcast of the global model back down
    for i, (cx, cy) in enumerate(clients):
        iso_link(c, agg, (cx + 1.3, cy + 0.75, 0.35), SLATE_4,
                 sw=1.0, opacity=0.35, lift=-10, dash="4 4")

    # reconstructed angular-delay representation
    gx, gy = 2.9, 0.4
    iso_plate(c, gx, gy, 0.5, 3.0, 3.0, mix(INK, A, 0.1), opacity=0.95,
              stroke=shade(A, 0.8), sw=0.8)
    n = 9
    for i in range(n):
        for j in range(n):
            # a smooth concentrated kernel: the shape of a compressed CSI map
            d = math.hypot((i - 2.2) / 2.6, (j - 2.6) / 3.0)
            v = math.exp(-d * d * 1.5)
            if v > 0.05:
                c.add(poly([
                    c.p(gx + 3.0 * j / n, gy + 3.0 * i / n, 0.51),
                    c.p(gx + 3.0 * (j + 1) / n, gy + 3.0 * i / n, 0.51),
                    c.p(gx + 3.0 * (j + 1) / n, gy + 3.0 * (i + 1) / n, 0.51),
                    c.p(gx + 3.0 * j / n, gy + 3.0 * (i + 1) / n, 0.51),
                ], shade(A, 1.0 + v * 0.5), None, 0, round(0.12 + v * 0.8, 3)))
    iso_grid(c, gx, gy, 0.52, 3.0, 3.0, n, n, shade(A, 1.1), sw=0.35, opacity=0.25)
    iso_link(c, (1.3, 2.2, 3.0), (gx + 0.3, gy + 1.4, 0.65), A, sw=1.8, opacity=0.8, lift=22)
    label(c, (c.p(gx + 1.5, gy + 3.35, 0.5)[0], c.p(gx + 1.5, gy + 3.35, 0.5)[1] + 20),
          "reconstructed csi", SLATE_4, 15, 600)

    frame_text(c, "federated learning · CSI", "Federated CSI Feedback", A, dark)
    return c


# ===========================================================================
# 8. CAMoE — channel-aware routing between a local fallback and remote experts
# ===========================================================================
def scene_camoe(c, dark=True) -> Canvas:
    A = TURQ
    ground(c, -5, -4, 11, 10, 11, 10, A, dark)

    # incoming queries
    for i in range(3):
        iso_box(c, -4.7, 1.3 + i * 0.75, 0.0, 0.85, 0.5, 0.2,
                mix(SLATE_7, A, 0.18), edge=shade(A, 0.7))
        iso_link(c, (-3.7, 1.55 + i * 0.75, 0.25), (-2.4, 2.1, 0.5), shade(A, 1.0),
                 sw=1.2, opacity=0.55)

    # the router, with a channel-quality gauge above it
    rx, ry = -2.2, 1.5
    iso_box(c, rx, ry, 0.0, 1.3, 1.3, 0.55, mix(INK, A, 0.35), edge=shade(A, 1.15))
    rp = c.p(rx + 0.65, ry + 0.65, 0.56)
    c.add(circle(rp, 8.5, "none", shade(A, 1.35), 1.6, 0.9))
    c.add(line((rp[0], rp[1]), (rp[0] + 6, rp[1] - 6), shade(A, 1.5), 1.9, 1.0))
    gp = (rp[0], rp[1] - 54)
    for k in range(5):
        hh = 4 + k * 4.5
        col = shade(A, 1.0 + k * 0.1)
        c.add(line((gp[0] - 22 + k * 11, gp[1] + 10), (gp[0] - 22 + k * 11, gp[1] + 10 - hh),
                   col, 3.0, 0.4 + k * 0.14))
    label(c, (gp[0] - 1, gp[1] + 30), "channel state", SLATE_4, 15, 600)
    c.add(path(f"M{gp[0]:.1f},{gp[1] + 14:.1f} L{rp[0]:.1f},{rp[1] - 12:.1f}",
               "none", shade(A, 1.1), 1.3, 0.5, dash="3 4"))

    # local fallback expert, close by, thin weighted path
    iso_box(c, -0.1, 3.6, 0.0, 1.25, 1.25, 0.45, mix(SLATE_7, A, 0.2), edge=shade(A, 0.85))
    iso_link(c, (-0.9, 2.3, 0.6), (-0.2, 3.7, 0.5), shade(A, 1.0), sw=1.6, opacity=0.65)
    label(c, (c.p(0.5, 5.1, 0.0)[0], c.p(0.5, 5.1, 0.0)[1] + 12), "local fallback", SLATE_4, 15, 600)

    # the hop to the remote site, drawn as real distance
    hop_a, hop_b = (-0.7, 1.2, 0.7), (2.5, 0.2, 0.9)
    iso_link(c, hop_a, hop_b, shade(A, 1.2), sw=3.4, opacity=0.9, lift=30)
    flow_dots(c, hop_a, hop_b, shade(A, 1.35), 4, 2.3, 0.9, lift=7)
    mp = c.p(0.9, 0.7, 0.8)
    for k in range(3):
        r = 6 + k * 6
        c.add(path(
            f"M{mp[0] - r:.1f},{mp[1] - 26 + r * 0.5:.1f} "
            f"A{r:.1f},{r * 0.6:.1f} 0 0 1 {mp[0] + r:.1f},{mp[1] - 26 + r * 0.5:.1f}",
            "none", shade(A, 1.2), 1.3, 0.5 - k * 0.12,
        ))

    # remote specialist experts of different capacity
    for i, (ex, ey, h) in enumerate(((3.0, -0.9, 1.1), (4.3, 0.1, 1.5), (3.2, 1.3, 0.8))):
        iso_box(c, ex, ey, 0.0, 1.1, 1.1, h, mix(SLATE_7, INDIGO, 0.22 + i * 0.1),
                edge=shade(INDIGO, 0.95))
        iso_node(c, ex + 0.55, ey + 0.55, h + 0.12, 2.6, INDIGO, halo=i == 1)
        iso_link(c, hop_b, (ex, ey + 0.4, h * 0.6), shade(INDIGO, 1.1),
                 sw=1.0 + i * 0.7, opacity=0.5 + i * 0.15)
    label(c, (c.p(3.9, 2.6, 0.0)[0], c.p(3.9, 2.6, 0.0)[1] + 14), "remote experts", SLATE_4, 15, 600)

    frame_text(c, "routing · edge/cloud trade-off", "CAMoE", A, dark)
    return c


# ===========================================================================
# 9. FRIX — order-book depth, an execution schedule, and cost attribution
# ===========================================================================
def scene_frix(c, dark=True) -> Canvas:
    A = AMBER
    ground(c, -6, -4, 12, 10, 12, 10, A, dark)

    # twin depth staircases: bids falling away, asks rising
    for side, (col, sgn) in enumerate(((TURQ, -1), (ROSE, 1))):
        for i in range(8):
            h = 0.25 + (8 - i) * 0.22 if side == 0 else 0.25 + (8 - i) * 0.2
            y = 2.0 + sgn * (0.45 + i * 0.42)
            iso_box(c, -5.0, y, 0.0, 3.4 - i * 0.08, 0.3, h,
                    mix(SLATE_7, col, 0.14 + (8 - i) * 0.055), edge=shade(col, 0.8))
    # the spread
    c.add(line(c.p(-5.1, 2.0, 0.0), c.p(-1.4, 2.0, 0.0), SLATE_2, 1.6, 0.8, dash="6 4"))
    label(c, (c.p(-3.2, 2.0, 0.0)[0], c.p(-3.2, 2.0, 0.0)[1] - 8), "spread", SLATE_3, 15, 700)
    label(c, (c.p(-3.4, -2.3, 0.0)[0], c.p(-3.4, -2.3, 0.0)[1] + 4), "book depth", SLATE_4, 15, 600)

    # execution horizon ribbon with child orders
    hx, hy = -0.4, 4.9
    iso_plate(c, hx, hy, 0.0, 6.2, 0.55, mix(INK, A, 0.14), opacity=0.95,
              stroke=shade(A, 0.75), sw=0.8)
    for i in range(9):
        xx = hx + 0.35 + i * 0.68
        hh = 0.2 + 0.4 * (0.5 + 0.5 * math.sin(i * 0.8))
        iso_box(c, xx, hy + 0.1, 0.0, 0.3, 0.3, hh, mix(SLATE_7, A, 0.3), edge=shade(A, 1.0))
    label(c, (c.p(hx + 3.1, hy + 1.05, 0.0)[0], c.p(hx + 3.1, hy + 1.05, 0.0)[1] + 14),
          "execution schedule", SLATE_4, 15, 600)

    # three competing policy lanes feeding a cost block
    lanes = (("classical", A, 0.0), ("deep RL", INDIGO, 1.0), ("LLM", CYAN, 2.0))
    for i, (name, col, dy) in enumerate(lanes):
        y = 0.1 + dy * 1.25
        iso_box(c, 1.1, y, 0.0, 1.5, 0.62, 0.26, mix(SLATE_7, col, 0.22), edge=shade(col, 0.9))
        tp = c.p(1.85, y + 0.31, 0.3)
        label(c, (tp[0], tp[1] + 5), name, SLATE_3, 15, 700)
        iso_link(c, (2.75, y + 0.31, 0.3), (4.1, 1.6, 0.4), shade(col, 1.1),
                 sw=1.5, opacity=0.7)

    # implementation-shortfall attribution: stacked components, no values
    cx0, cy0 = 4.4, 0.7
    iso_box(c, cx0, cy0, 0.0, 1.6, 1.6, 0.2, mix(SLATE_7, A, 0.12), edge=shade(A, 0.8))
    stack = ((TURQ, 0.55), (A, 0.4), (ROSE, 0.3), (SLATE_4, 0.22))
    z = 0.2
    for col, hh in stack:
        iso_box(c, cx0 + 0.3, cy0 + 0.3, z, 1.0, 1.0, hh, mix(SLATE_7, col, 0.45),
                edge=shade(col, 1.0))
        z += hh
    label(c, (c.p(cx0 + 0.8, cy0 + 2.0, 0.0)[0], c.p(cx0 + 0.8, cy0 + 2.0, 0.0)[1] + 16),
          "cost attribution", SLATE_4, 15, 600)
    c.add(text((COVER_W - 40, 46), "SCHEMATIC", 11, SLATE_4, FONT_MONO, 600,
               anchor="end", spacing=1.3, opacity=0.85))

    frame_text(c, "market microstructure · benchmark", "FRIX", A, dark)
    return c


# ===========================================================================
# 10. Market Regime Engine — indicators, four regimes, risk gate, kill-switch
# ===========================================================================
def scene_regime(c, dark=True) -> Canvas:
    A = AMBER
    ground(c, -5, -4, 11, 10, 11, 10, A, dark)

    # six indicator columns
    for i in range(6):
        hh = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(i * 1.3 + 0.4))
        iso_box(c, -4.8, 0.3 + i * 0.52, 0.0, 0.34, 0.34, hh,
                mix(SLATE_7, A, 0.18 + i * 0.05), edge=shade(A, 0.85))
        iso_link(c, (-4.2, 0.47 + i * 0.52, hh * 0.6), (-2.8, 1.8, 0.7),
                 shade(A, 1.05), sw=1.1, opacity=0.5)
    label(c, (c.p(-4.6, 3.75, 0.0)[0], c.p(-4.6, 3.75, 0.0)[1] + 16),
          "six indicators", SLATE_4, 15, 600)

    # classifier block
    iso_box(c, -2.6, 1.2, 0.0, 1.4, 1.4, 0.6, mix(INK, A, 0.32), edge=shade(A, 1.15))
    cp = c.p(-1.9, 1.9, 0.62)
    c.add(path(f"M{cp[0] - 10:.1f},{cp[1] + 4:.1f} l6,-8 l5,5 l8,-10",
               "none", shade(A, 1.45), 2.2, 0.95))

    # four regime tiles, each a distinct tone and elevation
    tiles = ((TURQ, 0.62, "bull"), (SLATE_3, 0.44, "neutral"),
             (A, 0.3, "bear"), (ROSE, 0.16, "crisis"))
    for i, (col, h, name) in enumerate(tiles):
        tx = -0.4 + (i % 2) * 1.5
        ty = 0.2 + (i // 2) * 1.5
        iso_box(c, tx, ty, 0.0, 1.25, 1.25, h, mix(SLATE_7, col, 0.4), edge=shade(col, 1.05))
        tp = c.p(tx + 0.62, ty + 0.62, h + 0.08)
        label(c, (tp[0], tp[1] + 5), name, SLATE_1 if i != 1 else SLATE_2, 14.5, 700)
    iso_link(c, (-1.1, 1.9, 0.7), (-0.5, 1.45, 0.6), A, sw=1.8, opacity=0.85)
    # the crisis tile overrides the score
    iso_link(c, (1.15, 2.6, 0.3), (1.15, 1.6, 0.45), ROSE, sw=1.6, opacity=0.75, dash="4 3")

    # risk gate
    gx, gy = 3.0, 1.2
    iso_box(c, gx, gy, 0.0, 0.5, 1.9, 1.35, mix(SLATE_7, A, 0.16), edge=shade(A, 0.9))
    for k in range(3):
        zz = 0.28 + k * 0.38
        c.add(line(c.p(gx, gy + 0.1, zz), c.p(gx, gy + 1.8, zz), shade(A, 1.25), 2.0, 0.75))
    label(c, (c.p(gx + 0.25, gy + 2.35, 0.0)[0], c.p(gx + 0.25, gy + 2.35, 0.0)[1] + 16),
          "risk gate", SLATE_4, 15, 600)
    iso_link(c, (2.3, 1.45, 0.5), (gx - 0.25, 2.15, 0.8), A, sw=1.8, opacity=0.8)

    # trailing-drawdown kill-switch
    kp = c.p(gx + 0.25, gy + 0.95, 2.2)
    c.add(circle(kp, 11.0, mix(INK, ROSE, 0.3), shade(ROSE, 1.2), 1.8, 0.95))
    c.add(circle(kp, 4.0, shade(ROSE, 1.35), None, 0, 0.95))
    c.add(line((kp[0], kp[1] - 11), (kp[0], kp[1] - 20), shade(ROSE, 1.1), 1.6, 0.8))
    label(c, (kp[0] + 2, kp[1] - 27), "kill-switch", shade(ROSE, 1.15), 14.5, 700)

    # bounded exposure leaving the gate
    for i in range(3):
        iso_link(c, (gx + 0.6, gy + 0.35 + i * 0.6, 0.9), (4.7, gy + 0.35 + i * 0.6, 0.9),
                 shade(A, 1.1), sw=1.2 + i * 0.4, opacity=0.5 + i * 0.14)

    frame_text(c, "regime detection · risk control", "Market Regime Engine", A, dark)
    return c


# ===========================================================================
# 11. AI-Capital — cross-asset scoring, selection, allocation, protection
# ===========================================================================
def scene_aicapital(c, dark=True) -> Canvas:
    A = AMBER
    ground(c, -6, -3, 12, 9, 12, 9, A, dark)

    # nine asset tracks — six risk, three defensive
    for i in range(9):
        y = 0.2 + i * 0.52
        col = A if i < 6 else TURQ
        iso_plate(c, -5.2, y, 0.0, 2.3, 0.26, mix(SLATE_7, col, 0.14), opacity=0.9,
                  stroke=shade(col, 0.7), sw=0.5)
        for k in range(5):
            xx = -5.05 + k * 0.45
            hh = 0.1 + 0.3 * abs(math.sin(i * 0.9 + k * 0.7))
            c.add(line(c.p(xx, y + 0.13, 0.02), c.p(xx, y + 0.13, 0.02 + hh),
                       shade(col, 1.2), 1.7, 0.75))
        iso_link(c, (-2.8, y + 0.13, 0.1), (-1.5, 2.4, 0.5), shade(col, 1.0),
                 sw=0.9, opacity=0.4)
    label(c, (c.p(-4.1, 5.0, 0.0)[0], c.p(-4.1, 5.0, 0.0)[1] + 16),
          "cross-asset universe", SLATE_4, 15, 600)

    # scoring block: cross-sectional and time-series momentum
    iso_box(c, -1.4, 1.7, 0.0, 1.45, 1.45, 0.58, mix(INK, A, 0.3), edge=shade(A, 1.15))
    sp = c.p(-0.68, 2.42, 0.6)
    c.add(path(f"M{sp[0] - 11:.1f},{sp[1] + 5:.1f} l7,-6 l5,4 l8,-9",
               "none", shade(A, 1.45), 2.2, 0.95))
    c.add(line((sp[0] - 11, sp[1] + 9), (sp[0] + 11, sp[1] + 9), shade(A, 1.1), 1.3, 0.55))

    # top-3 selection, elevated out of the field
    for i in range(3):
        iso_box(c, 0.9, 0.9 + i * 0.95, 0.5 + i * 0.0, 1.0, 0.7, 0.3,
                mix(SLATE_7, A, 0.42), edge=shade(A, 1.2))
        iso_node(c, 1.4, 1.25 + i * 0.95, 0.85, 2.4, A, halo=False)
        iso_link(c, (-0.1, 2.4, 0.6), (0.8, 1.25 + i * 0.95, 0.65), shade(A, 1.1),
                 sw=1.3, opacity=0.65)
    label(c, (c.p(1.4, 4.0, 0.5)[0], c.p(1.4, 4.0, 0.5)[1] + 14), "top-3 selection", SLATE_4, 15, 600)

    # inverse-volatility weights, then the protective caps
    wx = 3.0
    for i, h in enumerate((0.95, 0.65, 0.42)):
        iso_box(c, wx, 0.9 + i * 0.95, 0.0, 0.72, 0.72, h,
                mix(SLATE_7, A, 0.3 + i * 0.06), edge=shade(A, 1.0))
        iso_link(c, (2.0, 1.25 + i * 0.95, 0.65), (wx - 0.15, 1.25 + i * 0.95, h * 0.7),
                 shade(A, 1.05), sw=1.3, opacity=0.6)
    label(c, (c.p(wx + 0.36, 4.0, 0.0)[0], c.p(wx + 0.36, 4.0, 0.0)[1] + 14),
          "inverse-vol weights", SLATE_4, 15, 600)

    # risk-control chevrons: vol target, then a hard exposure cap
    for i, (cy, col, lab) in enumerate(((1.0, A, "vol target"), (2.6, ROSE, "hard cap"))):
        bx = 4.55
        c.add(path(
            f"M{c.p(bx, cy, 0.1)[0]:.1f},{c.p(bx, cy, 0.1)[1]:.1f} "
            f"L{c.p(bx + 0.45, cy + 0.85, 0.1)[0]:.1f},{c.p(bx + 0.45, cy + 0.85, 0.1)[1]:.1f} "
            f"L{c.p(bx, cy + 1.7, 0.1)[0]:.1f},{c.p(bx, cy + 1.7, 0.1)[1]:.1f}",
            "none", shade(col, 1.2), 3.0, 0.85,
        ))
        tp = c.p(bx + 0.5, cy + 0.85, 0.1)
        label(c, (tp[0] + 30, tp[1] + 5), lab, SLATE_4, 14.5, 600, anchor="start")

    # resulting portfolio as one stacked column — composition, not performance
    px0, py0 = 6.6, 1.6
    z = 0.0
    for col, hh in ((A, 0.85), (A, 0.6), (A, 0.45), (TURQ, 0.75)):
        iso_box(c, px0, py0, z, 1.0, 1.0, hh, mix(SLATE_7, col, 0.34), edge=shade(col, 1.05))
        z += hh
    label(c, (c.p(px0 + 0.5, py0 + 1.5, 0.0)[0], c.p(px0 + 0.5, py0 + 1.5, 0.0)[1] + 16),
          "allocation", SLATE_4, 15, 600)

    frame_text(c, "systematic allocation · QuantConnect", "AI-Capital", A, dark)
    return c


# ===========================================================================
# Hero — Data & models, agents & verification, GPU computing & deployment
# ===========================================================================
def hero_scene(c, dark=True) -> Canvas:
    """One continuous isometric scene: data and models, agents and verification,
    GPU computing and deployment, with the wireless research layer behind it and the
    quantitative application as a discrete lane in front.

    The three stages are laid out along a single row: ``u`` runs left to right across
    the canvas, ``v`` runs back to front, so the stages stay on one eye level.
    """

    def P(u, v, z=0.0):
        return c.p(v + u, v - u, z)


    # ---- wireless research layer, behind and above ------------------------
    was, c.ignore = c.ignore, True
    iso_grid(c, -8.4, -8.4, 0.0, 15.0, 15.0, 15, 15, shade(TURQ, 0.8),
             sw=0.5, opacity=0.15 if dark else 0.22)
    c.ignore = was
    for au, av, hh in ((-3.6, -1.25, 0.95), (0.5, -1.55, 0.8), (4.0, -1.1, 0.9)):
        antenna(c, av + au, av - au, hh, TURQ, arcs=3, sw=1.5, opacity=0.5)

    c.stage_marks = []

    # ---- stage 1 · data and models ----------------------------------------
    for i in range(3):
        _box(c, P, -4.9, 1.05, i * 0.3, 1.5, 1.1, 0.26,
             mix(SLATE_7, CYAN, 0.16 + i * 0.09), shade(CYAN, 0.75))
    _box(c, P, -2.85, 0.15, 0.0, 1.15, 1.15, 1.15, mix(INK, CYAN, 0.38), shade(CYAN, 1.15))
    for k in range(4):
        t = (k + 1) / 5
        c.add(line(P(-2.85 + 1.15 * t, 0.15, 1.16), P(-2.85 + 1.15 * t, 1.3, 1.16),
                   shade(CYAN, 1.4), 0.6, 0.55))
        c.add(line(P(-2.85, 0.15 + 1.15 * t, 1.16), P(-1.7, 0.15 + 1.15 * t, 1.16),
                   shade(CYAN, 1.4), 0.6, 0.55))
    a, b = P(-3.4, 1.6, 0.45), P(-2.9, 0.95, 0.6)
    c.add(path(f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}", "none", CYAN, 1.7, 0.85))
    for t in (0.35, 0.65):
        c.add(circle((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), 1.8, CYAN, None, 0, 0.9))

    c.stage_marks.append(P(-3.3, 1.0, 0.0))

    # ---- stage 2 · agents and verification ---------------------------------
    _box(c, P, -0.75, 0.3, 0.0, 1.05, 1.05, 0.45, mix(INK, CYAN, 0.32), shade(CYAN, 1.1))
    rp = P(-0.22, 0.82, 0.46)
    c.add(circle(rp, 7.0, "none", shade(CYAN, 1.35), 1.5, 0.92))
    c.add(line((rp[0], rp[1]), (rp[0] + 5, rp[1] - 5), shade(CYAN, 1.5), 1.7, 1.0))
    for tu, tv in ((0.75, -0.5), (1.35, 0.55), (0.6, 1.5)):
        _box(c, P, tu, tv, 0.0, 0.6, 0.6, 0.24, mix(SLATE_7, CYAN, 0.24), shade(CYAN, 0.9))
        s0, s1 = P(0.35, 0.82, 0.4), P(tu + 0.3, tv + 0.3, 0.26)
        c.add(path(f"M{s0[0]:.1f},{s0[1]:.1f} L{s1[0]:.1f},{s1[1]:.1f}",
                   "none", shade(CYAN, 1.1), 1.2, 0.6))
    leaves = [(-0.55 + i * 0.42, 2.45, 0.1) for i in range(4)]
    for lf in leaves:
        c.add(circle(P(*lf), 2.2, shade(VIOLET, 1.2), None, 0, 0.85))
    mids = [(-0.34, 2.15, 0.72), (0.5, 2.15, 0.72)]
    for i, m in enumerate(mids):
        for ch in leaves[i * 2:i * 2 + 2]:
            c.add(path(f"M{P(*ch)[0]:.1f},{P(*ch)[1]:.1f} L{P(*m)[0]:.1f},{P(*m)[1]:.1f}",
                       "none", VIOLET, 1.0, 0.5))
        c.add(circle(P(*m), 2.7, shade(VIOLET, 1.25), None, 0, 0.9))
    root = (0.08, 1.95, 1.35)
    for m in mids:
        c.add(path(f"M{P(*m)[0]:.1f},{P(*m)[1]:.1f} L{P(*root)[0]:.1f},{P(*root)[1]:.1f}",
                   "none", VIOLET, 1.1, 0.6))
    rt = P(*root)
    gid = c.radial_gradient([(0, VIOLET, 0.5), (0.55, VIOLET, 0.14), (1, VIOLET, 0.0)])
    c.add(circle(rt, 15.0, f"url(#{gid})"))
    c.add(circle(rt, 3.4, shade(VIOLET, 1.3), shade(VIOLET, 1.6), 0.9))
    c.add(circle(rt, 6.6, "none", VIOLET, 1.0, 0.55))

    c.stage_marks.append(P(0.2, 1.0, 0.0))

    # ---- stage 3 · GPU computing and deployment ----------------------------
    _box(c, P, 2.5, -0.1, 0.0, 1.9, 1.9, 0.18, mix(SLATE_7, INDIGO, 0.14), shade(INDIGO, 0.6))
    _box(c, P, 2.85, 0.25, 0.18, 1.2, 1.2, 0.3, mix(INK, INDIGO, 0.62), shade(INDIGO, 1.3))
    for k in range(5):
        t = (k + 1) / 6
        c.add(line(P(2.85 + 1.2 * t, 0.25, 0.49), P(2.85 + 1.2 * t, 1.45, 0.49),
                   shade(INDIGO, 1.45), 0.55, 0.6))
        c.add(line(P(2.85, 0.25 + 1.2 * t, 0.49), P(4.05, 0.25 + 1.2 * t, 0.49),
                   shade(INDIGO, 1.45), 0.55, 0.6))
    import random as _r
    _r.seed(19)
    for _ in range(9):
        c.add(circle(P(2.95 + _r.random() * 1.0, 0.35 + _r.random() * 1.0, 0.50),
                     1.9, shade(INDIGO, 1.45), None, 0, _r.uniform(0.45, 1.0)))
    for i in range(3):
        _box(c, P, 5.05, 0.35 + i * 0.08, i * 0.36, 1.05, 0.85, 0.28,
             mix(SLATE_7, INDIGO, 0.2 + i * 0.1), shade(INDIGO, 0.85))
    s0, s1 = P(4.25, 0.85, 0.4), P(4.95, 0.82, 0.5)
    c.add(path(f"M{s0[0]:.1f},{s0[1]:.1f} L{s1[0]:.1f},{s1[1]:.1f}", "none", INDIGO, 1.7, 0.85))
    for k in range(3):
        bp = P(6.35, 0.4 + k * 0.42, 0.2)
        c.add(line((bp[0], bp[1]), (bp[0] + 22 + k * 8, bp[1]), shade(INDIGO, 1.2),
                   2.2, 0.4 + k * 0.18))

    c.stage_marks.append(P(4.3, 1.0, 0.0))

    # ---- the spine that ties the three stages together ----------------------
    sp = [P(u, 1.95, 0.0) for u in (-4.6, -2.4, -0.2, 2.2, 4.6, 6.4)]
    curve(c, sp, shade(CYAN, 1.1), 1.8, 0.4, dash="7 6")

    # ---- quantitative application, a discrete lane in front ------------------
    for i in range(9):
        hh = 0.18 + 0.34 * abs(math.sin(i * 0.85))
        _box(c, P, -2.0 + i * 0.44, 2.85, 0.0, 0.26, 0.26, hh,
             mix(SLATE_7, AMBER, 0.25), shade(AMBER, 0.95))
    return c


def _box(c, P, u, v, z, du, dv, dz, color, edge=None, opacity=None):
    """A box anchored in stage space but extruded along the true isometric axes.

    ``(u, v)`` only *places* the object — u across the canvas, v back to front — while
    ``du``/``dv`` are real isometric footprint depths, so the solid keeps its 30-degree
    faces instead of collapsing into an axis-aligned rectangle.
    """
    x0, y0 = v + u, v - u
    e = edge or shade(color, 1.45)
    c.add(
        iso_faces(c, x0, y0, z, du, dv, dz, color, e, opacity)
    )
    return None


def iso_faces(c, x0, y0, z, dx, dy, dz, color, edge, opacity=None) -> str:
    top = [c.p(x0, y0, z + dz), c.p(x0 + dx, y0, z + dz),
           c.p(x0 + dx, y0 + dy, z + dz), c.p(x0, y0 + dy, z + dz)]
    right = [c.p(x0 + dx, y0, z + dz), c.p(x0 + dx, y0, z),
             c.p(x0 + dx, y0 + dy, z), c.p(x0 + dx, y0 + dy, z + dz)]
    left = [c.p(x0, y0 + dy, z + dz), c.p(x0 + dx, y0 + dy, z + dz),
            c.p(x0 + dx, y0 + dy, z), c.p(x0, y0 + dy, z)]
    return (poly(left, shade(color, 0.72), edge, 0.7, opacity)
            + poly(right, shade(color, 0.92), edge, 0.7, opacity)
            + poly(top, shade(color, 1.22), edge, 0.7, opacity))


def hero_chrome(c: Canvas, dark=True) -> None:
    """Wordmark and stage tags, drawn in absolute canvas pixels."""
    t1 = SLATE_0 if dark else "#0B1222"
    t2 = SLATE_2 if dark else "#30405C"
    t3 = SLATE_3 if dark else "#55657F"
    c.add(text((78, 150), "Wendenda Nathanael Kaboré", 52, t1, FONT_SANS, 700, spacing=-1.1))
    c.add(text((78, 194), "AI Engineer & Researcher", 26,
               mix(CYAN, t1, 0.18) if dark else shade(CYAN, 0.72), FONT_SANS, 600))
    c.add(line((80, 222), (132, 222), CYAN, 3.4, 0.95))
    c.add(text((78, 258), "LLM & Agentic Systems  ·  GPU Computing  ·  AI-Native Wireless",
               18.5, t2, FONT_TEXT, 500))
    c.add(text((78, 288),
               "From research and model training to evaluation, deployment and observability.",
               16, t3, FONT_TEXT, 400))
    marks = getattr(c, "stage_marks", [])
    tags = (("data & models", CYAN), ("agents & verification", CYAN),
            ("GPU & deployment", INDIGO))
    for i, (lab, col) in enumerate(tags):
        x = marks[i][0] if i < len(marks) else 800 + i * 258
        x = min(max(x, 760), HERO_W - 120)
        c.add(text((x, 396), lab.upper(), 12.5,
                   shade(col, 1.1) if dark else shade(col, 0.62), FONT_MONO, 700,
                   anchor="middle", spacing=1.5, opacity=0.92))


# =========================================================================== build

# slug, scene function, accent, scene rectangle (x0, y0, x1, y1) in canvas pixels
COVERS = (
    ("boussole",                    scene_boussole,  CYAN,   (44, 74, 920, 300)),
    ("vidimus",                     scene_vidimus,   VIOLET, (44, 74, 920, 300)),
    ("spec-conformance-agent",      scene_spec,      CYAN,   (44, 74, 920, 300)),
    ("gpu-ai-ran-phy-lab",          scene_gpu_airan, INDIGO, (44, 74, 920, 300)),
    ("cuda-phy-channel-estimation", scene_cuda,      INDIGO, (44, 80, 920, 296)),
    ("sionna-link-adaptation-drl",  scene_sionna,    TURQ,   (44, 74, 700, 300)),
    ("federated-csi-feedback",      scene_fedcsi,    TURQ,   (44, 74, 920, 300)),
    ("camoe",                       scene_camoe,     TURQ,   (44, 74, 920, 300)),
    ("frix",                        scene_frix,      AMBER,  (44, 74, 920, 300)),
    ("market-regime-engine",        scene_regime,    AMBER,  (44, 74, 920, 300)),
    ("ai-capital",                  scene_aicapital, AMBER,  (44, 74, 920, 300)),
)

HERO_RECT = (656, 46, 1576, 364)


def build(scene_fn, w, h, accent, rect, dark, chrome=None):
    """Probe the scene at unit scale to learn its extent, then draw it to fit.

    Two passes keep stroke widths and type sizes in absolute pixels: only the
    geometry is scaled, so a dense cover and a sparse one still look like the
    same drawing system.
    """
    probe = Canvas(w, h, BG_DARK, scale=1.0, ox=0.0, oy=0.0)
    scene_fn(probe, dark)
    sx, sy, ox, oy = probe.fit(*rect)

    c = Canvas(w, h, BG_DARK if dark else BG_LIGHT, scale=sx, ox=ox, oy=oy, scale_y=sy)
    panel(c, dark, accent)
    scene_fn(c, dark)
    if chrome:
        chrome(c, dark)
    return c


def rasterize(svg_path: str, out_webp: str, width: int, quality: int, method: int = 6) -> None:
    """SVG -> PNG (librsvg) -> WebP (Pillow). Both are checked before any render."""
    from PIL import Image

    png = out_webp.replace(".webp", ".tmp.png")
    subprocess.run(
        ["rsvg-convert", "-w", str(width), "-f", "png", "-o", png, svg_path], check=True
    )
    with Image.open(png) as im:
        im.convert("RGB").save(out_webp, "WEBP", quality=quality, method=method)
    os.remove(png)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="assets/profile")
    ap.add_argument("--cover-width", type=int, default=1440)
    ap.add_argument("--hero-width", type=int, default=2000)
    ap.add_argument("--cover-quality", type=int, default=82)
    ap.add_argument("--hero-quality", type=int, default=84)
    ap.add_argument("--only", default=None, help="render a single slug, or 'hero'")
    ap.add_argument("--check", action="store_true", help="only report tool availability")
    args = ap.parse_args()

    if not shutil.which("rsvg-convert"):
        print("rsvg-convert not found (install librsvg2-bin)", file=sys.stderr)
        return 2
    try:
        from PIL import features
        if not features.check("webp"):
            print("Pillow was built without WebP support", file=sys.stderr)
            return 2
    except ImportError:
        print("Pillow not found", file=sys.stderr)
        return 2
    if args.check:
        print("rsvg-convert and Pillow with WebP are available")
        return 0

    src = os.path.join(args.out, "src")
    proj = os.path.join(args.out, "projects")
    os.makedirs(src, exist_ok=True)
    os.makedirs(proj, exist_ok=True)

    sizes = {}
    if args.only in (None, "hero"):
        for theme, dark in (("dark", True), ("light", False)):
            c = build(hero_scene, HERO_W, HERO_H, CYAN, HERO_RECT, dark, hero_chrome)
            svg_path = os.path.join(src, f"hero-{theme}.svg")
            with open(svg_path, "w", encoding="utf-8") as fh:
                fh.write(c.svg())
            out = os.path.join(args.out, f"hero-{theme}.webp")
            rasterize(svg_path, out, args.hero_width, args.hero_quality)
            sizes[f"hero-{theme}"] = os.path.getsize(out)
            print(f"hero-{theme}.webp{'':>18} {sizes[f'hero-{theme}'] / 1024:7.1f} KB")

    for slug, fn, accent, rect in COVERS:
        if args.only not in (None, slug):
            continue
        c = build(fn, COVER_W, COVER_H, accent, rect, True)
        svg_path = os.path.join(src, f"{slug}.svg")
        with open(svg_path, "w", encoding="utf-8") as fh:
            fh.write(c.svg())
        out = os.path.join(proj, f"{slug}.webp")
        rasterize(svg_path, out, args.cover_width, args.cover_quality)
        sizes[slug] = os.path.getsize(out)
        print(f"{slug}.webp{'':>{max(1, 30 - len(slug))}} {sizes[slug] / 1024:7.1f} KB")

    if args.only is None:
        first_paint = sum(v for k, v in sizes.items() if k != "hero-light")
        print(f"\ntotal {sum(sizes.values()) / 1024:.1f} KB on disk · "
              f"{first_paint / 1024:.1f} KB on first paint (one hero theme + 11 covers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
