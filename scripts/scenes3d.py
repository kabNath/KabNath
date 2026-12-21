#!/usr/bin/env python3
"""The twelve animated scenes: eleven project covers and the hero banner.

Each scene is a function of normalised loop time ``t`` in [0, 1) that builds world-space
geometry; ``engine3d`` projects, lights and blooms it. Loops are seamless because every
motion is driven by ``t`` through a periodic function.

What the animation shows is the point: each loop traces the path a real request, signal
or decision takes through that project's architecture. Nothing here depicts a measured
value — bars and curves are unlabelled shapes, as in the static covers.

    python scripts/scenes3d.py --out assets/profile          # everything
    python scripts/scenes3d.py --only boussole --frames 12   # one scene, quick look
    python scripts/scenes3d.py --still                       # static fallbacks only
"""

from __future__ import annotations

import argparse
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine3d import (  # noqa: E402
    AMBER, CYAN, INDIGO, ROSE, TURQ, VIOLET, Camera, Scene, draw_text, hx, lerp, mul,
    pulse, render,
)

W, H = 960, 560
FONT_D = "Inter Display"
FONT_T = "Inter"
FONT_M = "DejaVu Sans Mono"

# Surfaces: a dark body on dark, a pale body on light, both tinted by the accent.
def body(accent, k, dark):
    return lerp(hx("#17233C"), accent, k) if dark else lerp(hx("#FFFFFF"), accent, 0.10 + k * 0.42)


def deep(accent, k, dark):
    return lerp(hx("#070C1C"), accent, k) if dark else lerp(hx("#E8EEF9"), accent, 0.22 + k * 0.45)


def wire(accent, dark, k=1.0):
    return mul(accent, 1.1 * k) if dark else mul(accent, 0.55 * k)


def flow(scene, a, b, accent, t, *, n=3, lift=0.0, speed=1.0, r=3.0, glow=1.0, offset=0.0):
    """Packets travelling a path — the animated data flow shared by every scene."""
    pts = scene.arc(a, b, lift=lift, n=40) if lift else np.linspace(
        np.array(a, float), np.array(b, float), 40)
    for i in range(n):
        u = ((t * speed) + offset + i / n) % 1.0
        idx = int(u * (len(pts) - 1))
        fade = math.sin(math.pi * u) ** 0.35
        scene.node(pts[idx], r * (0.6 + 0.4 * fade), mul(accent, 1.35), glow=glow * fade)
    return pts


# =========================================================================== scenes
# Each returns (Scene, Camera, accent, eyebrow, title).


def sc_boussole(t, dark):
    A = CYAN
    s = Scene()
    s.grid((-6, -5, 0), (12, 10), 24, 20, A, alpha=0.17 if dark else 0.26)
    # the question arrives
    s.box((-4.6, -0.7, 0), (1.3, 1.3, 0.3), body(A, 0.10, dark), edge=0.6)
    s.node((-3.95, -0.05, 0.42), 4.2, mul(A, 1.3), glow=0.9 + 0.5 * pulse(t, 1))
    # router
    s.box((-2.6, -0.75, 0), (1.3, 1.5, 1.0), deep(A, 0.30, dark), edge=0.9)
    s.plate((-2.6, -0.75, 1.005), (1.3, 1.5), A, emissive=0.35 + 0.35 * pulse(t, 2), alpha=0.95)
    flow(s, (-3.3, -0.05, 0.4), (-2.7, 0.0, 0.7), A, t, n=2, speed=2.0, r=3.4)
    # lower lane: read-only SQL store, three stacked slabs
    for i in range(3):
        lit = 0.22 + 0.5 * pulse(t, 1, -0.12 * i)
        s.box((0.2, -2.9 + i * 0.06, i * 0.34), (2.3, 1.6, 0.3),
              body(A, 0.08 + 0.05 * i, dark), edge=0.6, emissive=0.0)
    s.plate((0.3, -2.8, 1.03), (2.1, 1.4), A, emissive=0.18 + 0.30 * pulse(t, 1, 0.1), alpha=0.75)
    flow(s, (-1.4, -0.3, 0.8), (0.3, -2.2, 1.1), A, t, lift=0.9, n=3, speed=1.0, offset=0.15)
    # upper lane: hybrid retrieval index
    s.plate((0.2, 1.3, 0.9), (2.3, 1.7), deep(A, 0.12, dark), alpha=0.95, edge=0.5)
    s.grid((0.2, 1.3, 0.91), (2.3, 1.7), 7, 5, wire(A, dark), alpha=0.5, fade=False)
    rng = np.random.default_rng(7)
    for k in range(12):
        gx = 0.2 + 2.3 * rng.random()
        gy = 1.3 + 1.7 * rng.random()
        s.node((gx, gy, 0.95), 2.6, mul(A, 1.2), glow=0.25 + 0.75 * pulse(t, 1, k * 0.08))
    flow(s, (-1.4, 0.4, 0.8), (0.3, 1.8, 1.0), A, t, lift=0.9, n=3, speed=1.0, offset=0.4)
    # evidence gate
    s.box((3.3, -0.75, 0.0), (1.1, 1.5, 1.2), deep(A, 0.36, dark), edge=1.0)
    chk = pulse(t, 1, 0.55)
    s.plate((3.3, -0.75, 1.205), (1.1, 1.5), A, emissive=0.3 + 0.6 * chk, alpha=0.95)
    flow(s, (2.4, -2.1, 1.1), (3.4, -0.4, 1.0), A, t, n=2, speed=1.0, offset=0.55)
    flow(s, (2.4, 2.0, 0.95), (3.4, 0.2, 1.0), A, t, n=2, speed=1.0, offset=0.55)
    # answer card with rows filling in
    s.box((5.1, -0.9, 0), (2.0, 1.8, 0.22), body(A, 0.12, dark), edge=0.6)
    for i in range(4):
        on = pulse(t, 1, 0.72 - i * 0.05)
        s.polyline([[5.3, -0.6 + i * 0.42, 0.23], [6.3 + 0.4 * (i % 2), -0.6 + i * 0.42, 0.23]],
                   mul(A, 1.0 + 0.5 * on), width=3.0, alpha=0.35 + 0.6 * on, glow=0.7 * on)
    flow(s, (4.5, -0.1, 1.1), (5.3, 0.0, 0.3), A, t, n=2, speed=1.0, offset=0.78)
    # two serving adapters
    for i in range(2):
        s.box((5.3 + i * 1.1, -3.0, 0), (0.85, 0.85, 0.28), body(VIOLET, 0.16, dark), edge=0.7)
        s.node((5.72 + i * 1.1, -2.58, 0.4), 2.6, VIOLET, glow=0.4 + 0.5 * pulse(t, 2, i * 0.5))
    cam = Camera(eye=(7.2, -11.5, 6.6), target=(0.9, -0.3, 0.7), fov=27, width=W, height=H)
    return s, cam, A, "LLM · agentic · evaluation", "Boussole"


def sc_vidimus(t, dark):
    A = VIOLET
    s = Scene()
    s.grid((-6, -5, 0), (12, 10), 24, 20, A, alpha=0.16 if dark else 0.25)
    # leaves: events appear one by one, then the tree builds upward
    build = (t * 2.2) % 1.0
    leaves = []
    for i in range(8):
        x = -4.6 + i * 1.0
        appear = min(1.0, max(0.0, build * 10 - i * 0.7))
        s.box((x, -0.4, 0), (0.62, 0.8, 0.18 + 0.1 * appear),
              body(A, 0.08 + 0.16 * appear, dark), edge=0.55, emissive=0.25 * appear)
        leaves.append(np.array([x + 0.31, 0.0, 0.3]))
    level, z = leaves, 0.3
    stage = 0
    while len(level) > 1:
        stage += 1
        z += 1.05
        nxt = []
        on = min(1.0, max(0.0, build * 4.2 - 0.55 * stage))
        for i in range(0, len(level), 2):
            a, b = level[i], level[i + 1]
            m = np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.25, z])
            nxt.append(m)
            for ch in (a, b):
                p = np.array([ch, ch + (m - ch) * on])
                s.polyline(p, wire(A, dark), width=1.5, alpha=0.3 + 0.6 * on, glow=0.5 * on)
            s.node(m, 3.2 + 0.8 * on, mul(A, 1.2), glow=on)
        level = nxt
    root = level[0]
    s.node(root, 5.5, mul(A, 1.35), glow=0.8 + 0.5 * pulse(t, 2))
    # signed envelope
    seal = pulse(t, 1, 0.55)
    s.box((3.3, -1.6, root[2] - 0.5), (1.9, 1.5, 0.26), deep(A, 0.3, dark), edge=0.9)
    s.plate((3.3, -1.6, root[2] - 0.235), (1.9, 1.5), A, emissive=0.25 + 0.55 * seal, alpha=0.95)
    s.polyline([root, [3.4, -0.9, root[2] - 0.2]], wire(A, dark), width=2.2,
               alpha=0.9, glow=0.4 + 0.5 * seal)
    flow(s, root, (3.4, -0.9, root[2] - 0.2), A, t, n=2, speed=1.0, offset=0.4)
    # independent verifier across an offline gap
    ok = pulse(t, 1, 0.8)
    s.box((3.6, -4.2, 0), (1.8, 1.4, 0.24), body(TURQ, 0.18, dark), edge=0.8)
    s.plate((3.6, -4.2, 0.245), (1.8, 1.4), TURQ, emissive=0.2 + 0.6 * ok, alpha=0.95)
    gap = np.linspace(np.array([4.2, -1.7, root[2] - 0.35]), np.array([4.5, -3.0, 0.3]), 9)
    for i in range(0, 8, 2):
        s.polyline(gap[i:i + 2], wire(A, dark), width=1.6, alpha=0.55)
    cam = Camera(eye=(6.0, -12.0, 7.4), target=(0.2, -1.2, 1.4), fov=28, width=W, height=H)
    return s, cam, A, "AI assurance · provenance", "Vidimus"


def sc_spec(t, dark):
    A = CYAN
    s = Scene()
    s.grid((-6, -5, 0), (12, 10), 24, 20, A, alpha=0.16 if dark else 0.25)
    for i in range(5):
        s.plate((-5.0 + i * 0.09, -1.2 + i * 0.09, 0.08 + i * 0.16), (2.0, 2.4),
                body(A, 0.05 + 0.04 * i, dark), alpha=0.97, edge=0.5)
    for i in range(6):
        s.polyline([[-4.6, -0.7 + i * 0.34, 0.88], [-3.5 - 0.3 * (i % 2), -0.7 + i * 0.34, 0.88]],
                   wire(A, dark, 0.9), width=2.0, alpha=0.4)
    # clause graph, walked node by node
    nodes = [(-1.8, -1.4), (-0.6, -2.2), (0.7, -1.3), (-1.0, 0.1), (0.4, 0.4),
             (1.7, -0.3), (-0.2, 1.6), (1.4, 1.4)]
    edges = [(0, 1), (1, 2), (0, 3), (3, 4), (2, 5), (4, 5), (3, 6), (4, 7), (6, 7), (1, 4)]
    walk = [0, 1, 4, 3, 6, 7, 5, 2]
    head = (t * len(walk)) % len(walk)
    for a, b in edges:
        pa = np.array([*nodes[a], 0.95])
        pb = np.array([*nodes[b], 0.95])
        s.polyline([pa, pb], wire(A, dark, 0.85), width=1.3, alpha=0.32)
    for i, n in enumerate(nodes):
        d = min(abs(walk.index(i) - head), len(walk) - abs(walk.index(i) - head))
        hot = max(0.0, 1.0 - d / 2.2)
        s.node((*n, 0.95), 3.0 + 2.2 * hot, mul(A, 1.0 + 0.4 * hot), glow=0.25 + 0.9 * hot)
    i0 = walk[int(head) % len(walk)]
    i1 = walk[(int(head) + 1) % len(walk)]
    seg = head % 1.0
    pa = np.array([*nodes[i0], 0.95])
    pb = np.array([*nodes[i1], 0.95])
    s.polyline([pa, pa + (pb - pa) * seg], mul(A, 1.5), width=3.0, alpha=1.0, glow=1.0)
    s.polyline([[-3.0, -0.2, 0.9], [-2.1, -1.2, 0.95]], wire(A, dark), width=2.0, alpha=0.8)
    # verdict matrix filling row by row
    mx, my = 3.0, -2.2
    s.plate((mx, my, 0.9), (2.6, 3.6), deep(A, 0.10, dark), alpha=0.96, edge=0.6)
    states = [A, A, AMBER, A, ROSE, A, AMBER, A]
    for r in range(8):
        yy = my + 0.22 + r * 0.44
        on = max(0.0, min(1.0, (t * 8) - r * 0.8))
        col = states[r]
        s.polyline([[mx + 0.18, yy, 0.92], [mx + 1.3, yy, 0.92]],
                   mul(col, 1.1), width=3.2, alpha=0.25 + 0.7 * on, glow=0.5 * on)
        s.polyline([[mx + 1.5, yy, 0.92], [mx + 2.1, yy, 0.92]],
                   wire(SLATEC, dark) if False else mul(hx("#64748B"), 1.0),
                   width=2.4, alpha=0.2 + 0.3 * on)
        s.node((mx + 2.42, yy, 0.92), 3.0, mul(col, 1.2), glow=0.15 + 0.85 * on)
    cam = Camera(eye=(6.4, -12.5, 7.2), target=(0.2, -0.5, 0.8), fov=27, width=W, height=H)
    return s, cam, A, "agentic retrieval · 3GPP", "Spec Conformance Agent"


SLATEC = hx("#64748B")


def sc_gpu_airan(t, dark):
    A = INDIGO
    s = Scene()
    s.grid((-6, -6, 0), (13, 12), 26, 24, A, alpha=0.15 if dark else 0.24)
    # package and die, SM tiles firing
    s.box((-5.0, -2.0, 0), (3.6, 3.6, 0.22), body(A, 0.06, dark), edge=0.5)
    s.box((-4.4, -1.4, 0.22), (2.4, 2.4, 0.3), deep(A, 0.4, dark), edge=0.9)
    rng = np.random.default_rng(11)
    for i in range(8):
        for j in range(8):
            ph = rng.random()
            on = pulse(t, 2, ph)
            if on > 0.45:
                s.plate((-4.4 + 2.4 * i / 8 + 0.03, -1.4 + 2.4 * j / 8 + 0.03,
                         0.525), (0.24, 0.24), A, emissive=0.35 + 0.6 * on, alpha=0.9)
    s.grid((-4.4, -1.4, 0.53), (2.4, 2.4), 8, 8, wire(A, dark), alpha=0.42, fade=False)
    # IQ lanes into the resource grid
    gx, gy = -0.5, -1.7
    s.plate((gx, gy, 0.75), (3.2, 3.2), deep(A, 0.08, dark), alpha=0.95, edge=0.6)
    s.grid((gx, gy, 0.76), (3.2, 3.2), 10, 10, wire(A, dark, 0.9), alpha=0.35, fade=False)
    for j in range(0, 10, 3):          # pilot comb
        for i in range(10):
            s.plate((gx + 3.2 * j / 10, gy + 3.2 * i / 10, 0.775), (0.32, 0.32),
                    TURQ, emissive=0.22 + 0.3 * pulse(t, 1, (i + j) * 0.05), alpha=0.5)
    for i in range(5):
        y0 = -1.1 + i * 0.5
        flow(s, (-1.9, y0, 0.5), (-0.3, y0 - 0.2, 0.85), A, t, n=2, speed=1.6,
             offset=i * 0.13, r=3.0)
    # sector masts, radiating in turn
    for k, (ax, ay, hgt) in enumerate(((3.6, -1.9, 2.4), (4.6, 0.1, 2.0), (3.3, 1.9, 2.2))):
        s.polyline([[ax, ay, 0], [ax, ay, hgt]], wire(TURQ, dark), width=2.4, alpha=0.95)
        for arm in range(3):
            zz = hgt * (0.6 + arm * 0.15)
            s.polyline([[ax - 0.22, ay - 0.22, zz], [ax + 0.22, ay + 0.22, zz]],
                       wire(TURQ, dark), width=1.6, alpha=0.8)
        for r_ in range(3):
            rr = 0.5 + r_ * 0.45
            a_ = max(0.0, pulse(t, 1, k * 0.2 - r_ * 0.12) - 0.25) * 0.9
            th = np.linspace(0, 2 * math.pi, 26)
            circ = np.stack([ax + rr * np.cos(th), ay + rr * np.sin(th),
                             np.full_like(th, hgt)], axis=-1)
            s.polyline(circ, mul(TURQ, 1.2), width=1.4, alpha=a_, glow=a_ * 0.8)
        flow(s, (gx + 3.2, gy + 1.0 + k * 0.9, 0.85), (ax - 0.3, ay, hgt * 0.62), TURQ, t,
             n=2, speed=1.3, offset=k * 0.3, r=2.6)
    cam = Camera(eye=(7.8, -12.0, 7.0), target=(0.0, -0.2, 0.9), fov=27, width=W, height=H)
    return s, cam, A, "GPU computing · AI-native RAN", "GPU AI-RAN PHY Lab"


def sc_cuda(t, dark):
    A = INDIGO
    s = Scene()
    s.grid((-7, -5, 0), (14, 10), 28, 20, A, alpha=0.15 if dark else 0.24)
    # a request climbing the memory hierarchy, DRAM -> L2 -> SM
    stage = (t * 3) % 3
    for i, w in enumerate((3.0, 2.3, 1.6)):
        hot = max(0.0, 1.0 - abs(stage - i) * 1.8)
        s.box((-6.2, -0.6 + i * 0.12, i * 0.8), (w, 1.7, 0.56),
              body(A, 0.08 + 0.16 * i + 0.3 * hot, dark), edge=0.7, emissive=0.55 * hot)
        if hot > 0.3:
            s.plate((-6.2, -0.6 + i * 0.12, i * 0.8 + 0.565), (w, 1.7), A,
                    emissive=0.3 + 0.6 * hot, alpha=0.5 + 0.4 * hot)
    n = 8
    for k in range(3):
        ox, oy = -2.6 + k * 2.6, -1.1
        s.plate((ox, oy, 0.6), (2.1, 2.1), deep(A, 0.09, dark), alpha=0.96, edge=0.7)
        # a wavefront crosses every variant, so the difference between them is how much
        # of the matrix each one lights at once, not whether anything moves
        wave = ((t * 1.0) + k * 0.06) % 1.0
        if k == 0:                                   # naive: one thread at a time
            s.grid((ox, oy, 0.61), (2.1, 2.1), n, n, wire(A, dark), alpha=0.3, fade=False)
            lead = int(wave * n * n)
            for q in range(n * n):
                d = (lead - q) % (n * n)
                on = max(0.0, 1.0 - d / 9.0)
                if on > 0.05:
                    i, j = q % n, q // n
                    s.plate((ox + 2.1 * j / n, oy + 2.1 * i / n, 0.625), (2.1 / n, 2.1 / n),
                            A, emissive=0.25 + 0.6 * on, alpha=0.25 + 0.6 * on)
        elif k == 1:                                 # tiled: a block at a time
            s.grid((ox, oy, 0.61), (2.1, 2.1), n, n, wire(A, dark), alpha=0.22, fade=False)
            act = int(wave * 4) % 4
            for ti in range(2):
                for tj in range(2):
                    on = 1.0 if (ti * 2 + tj) == act else 0.12
                    s.plate((ox + 1.05 * ti, oy + 1.05 * tj, 0.625), (1.05, 1.05),
                            A, emissive=0.18 + 0.6 * on, alpha=0.18 + 0.6 * on)
            s.grid((ox, oy, 0.64), (2.1, 2.1), 2, 2, mul(A, 1.5), alpha=0.85, width=1.6,
                   fade=False)
        else:                                        # cuBLAS: a broad diagonal front
            for i in range(n):
                for j in range(n):
                    ph = (i + j) / (2 * n - 1)
                    d = (wave - ph) % 1.0
                    on = max(0.0, 1.0 - d / 0.45)
                    s.plate((ox + 2.1 * j / n, oy + 2.1 * i / n, 0.625), (2.1 / n, 2.1 / n),
                            A, emissive=0.2 + 0.7 * on, alpha=0.25 + 0.65 * on)
        # throughput standpipe: relative height only, with a travelling highlight
        hgt = 0.5 + k * 0.95
        s.box((ox + 2.25, oy + 0.7, 0.6), (0.45, 0.45, hgt),
              body(A, 0.2 + 0.18 * k, dark), edge=0.8, emissive=0.12 + 0.12 * k)
        zz = 0.6 + hgt * wave
        s.plate((ox + 2.25, oy + 0.7, min(zz, 0.6 + hgt) + 0.003), (0.45, 0.45), A,
                emissive=0.9, alpha=0.85)
    cam = Camera(eye=(6.0, -12.5, 6.4), target=(-0.3, -0.2, 0.9), fov=28, width=W, height=H)
    return s, cam, A, "CUDA kernels · profiling", "CUDA Channel Estimation"


def sc_sionna(t, dark):
    A = TURQ
    s = Scene()
    s.grid((-6, -5, 0), (12, 10), 24, 20, A, alpha=0.16 if dark else 0.25)
    bx, by, bh = -4.6, -0.6, 3.0
    s.box((bx - 0.6, by - 0.6, 0), (1.2, 1.2, 0.35), body(A, 0.18, dark), edge=0.7)
    s.polyline([[bx, by, 0.35], [bx, by, bh]], wire(A, dark), width=2.6, alpha=0.95)
    for arm in range(3):
        zz = bh * (0.62 + arm * 0.14)
        s.polyline([[bx - 0.26, by - 0.26, zz], [bx + 0.26, by + 0.26, zz]],
                   wire(A, dark), width=1.7, alpha=0.85)
    # the terminal moves, so the channel is non-stationary
    ux = -1.2 + 0.22 * math.sin(2 * math.pi * t)
    uy = 1.6 + 0.18 * math.cos(2 * math.pi * t)
    s.box((ux, uy, 0), (0.5, 0.5, 1.0), body(A, 0.3, dark), edge=0.9)
    flow(s, (bx + 0.1, by + 0.1, bh - 0.2), (ux + 0.25, uy, 1.0), A, t, lift=1.1, n=4,
         speed=1.0, r=3.2)
    # ACK / NACK returning
    for i in range(3):
        ph = pulse(t, 1, -0.18 * i)
        ok = i != 1
        col = mul(A, 1.3) if ok else ROSE
        s.node((-3.3 + i * 0.9, 2.5, 0.4 + 0.25 * ph), 3.6, col, glow=0.3 + 0.7 * ph)
    s.polyline(s.arc((ux, uy + 0.4, 0.9), (bx + 0.3, by + 0.6, 0.6), lift=-0.6, n=24),
               wire(A, dark, 0.8), width=1.6, alpha=0.5)
    # the MCS ladder, with the chosen rung lit
    sel = int((0.5 + 0.5 * math.sin(2 * math.pi * t - 1.0)) * 9)
    for i in range(10):
        hgt = 0.3 + i * 0.3
        on = 1.0 if i == sel else 0.0
        s.box((1.4 + i * 0.36, -1.6, 0), (0.32, 1.5, hgt),
              body(A, 0.12 + i * 0.06 + 0.25 * on, dark), edge=0.8, emissive=0.5 * on)
    cam = Camera(eye=(6.6, -11.8, 6.6), target=(0.1, 0.1, 0.9), fov=28, width=W, height=H)
    return s, cam, A, "deep RL · link adaptation", "Sionna Link Adaptation"


def sc_fedcsi(t, dark):
    A = TURQ
    s = Scene()
    s.grid((-7, -6, 0), (14, 12), 28, 24, A, alpha=0.16 if dark else 0.25)
    agg = np.array([0.6, 0.0, 3.4])
    clients = [(-5.2, -2.6), (-5.8, -0.4), (-5.0, 1.6), (-3.4, 3.0)]
    # round phase: local training, then upload, then broadcast back
    ph = (t * 1.0) % 1.0
    up = max(0.0, min(1.0, (ph - 0.15) / 0.45))
    down = max(0.0, min(1.0, (ph - 0.68) / 0.3))
    for i, (cx, cy) in enumerate(clients):
        train = pulse(t, 3, i * 0.17)
        s.box((cx, cy, 0), (0.5, 0.7, 1.0), body(A, 0.22 + 0.2 * train, dark), edge=0.9,
              emissive=0.25 * train)
        s.box((cx + 0.9, cy - 0.1, 0), (0.9, 0.9, 0.3), body(A, 0.14, dark), edge=0.7)
        # each client's own channel signature
        for k in range(6):
            kind = i
            hh = (0.12 + 0.05 * (k % 2) if kind == 0 else
                  0.26 if (kind == 1 and k in (1, 4)) else
                  0.28 if (kind == 2 and k in (2, 3)) else
                  0.05 + k * 0.045 if kind == 3 else 0.05)
            s.polyline([[cx + 0.95 + k * 0.14, cy + 1.2, 0.03],
                        [cx + 0.95 + k * 0.14, cy + 1.2, 0.03 + hh]],
                       mul(A, 1.2), width=2.4, alpha=0.75)
        if up > 0:
            flow(s, (cx + 1.4, cy + 0.3, 0.35), tuple(agg), A, t, lift=1.4, n=2,
                 speed=1.0, offset=i * 0.1, r=2.8, glow=up)
    s.node(tuple(agg), 7.0, mul(A, 1.3), glow=0.5 + 0.6 * pulse(t, 1, 0.55))
    if down > 0:
        for i, (cx, cy) in enumerate(clients):
            p = np.linspace(agg, np.array([cx + 1.4, cy + 0.3, 0.35]), 20)
            s.polyline(p[:max(2, int(down * 20))], wire(A, dark, 0.7), width=1.3, alpha=0.4)
    # reconstructed angular-delay map, sharpening after aggregation
    gx, gy, n = 2.6, -1.6, 9
    s.plate((gx, gy, 0.5), (3.0, 3.0), deep(A, 0.08, dark), alpha=0.96, edge=0.6)
    sharp = 0.6 + 1.1 * down
    for i in range(n):
        for j in range(n):
            d = math.hypot((i - 2.4) / 2.6, (j - 3.0) / 3.0)
            v = math.exp(-d * d * 1.5 * sharp)
            if v > 0.05:
                s.plate((gx + 3.0 * j / n, gy + 3.0 * i / n, 0.51), (3.0 / n, 3.0 / n),
                        A, emissive=0.15 + 0.7 * v, alpha=0.15 + 0.75 * v)
    s.grid((gx, gy, 0.52), (3.0, 3.0), n, n, wire(A, dark), alpha=0.22, fade=False)
    cam = Camera(eye=(8.0, -12.5, 7.6), target=(-0.2, 0.1, 1.1), fov=28, width=W, height=H)
    return s, cam, A, "federated learning · CSI", "Federated CSI Feedback"


def sc_camoe(t, dark):
    A = TURQ
    s = Scene()
    s.grid((-6, -5, 0), (12, 10), 24, 20, A, alpha=0.16 if dark else 0.25)
    # channel quality drives the decision: a slow sweep decides local vs remote
    q = 0.5 + 0.5 * math.sin(2 * math.pi * t)
    remote = q > 0.5
    for i in range(3):
        s.box((-5.0, -1.4 + i * 0.9, 0), (0.9, 0.55, 0.22), body(A, 0.14, dark), edge=0.6)
        flow(s, (-4.1, -1.12 + i * 0.9, 0.25), (-2.5, 0.0, 0.5), A, t, n=2, speed=2.0,
             offset=i * 0.2, r=2.4)
    s.box((-2.7, -0.7, 0), (1.4, 1.4, 0.6), deep(A, 0.34, dark), edge=1.0)
    s.plate((-2.7, -0.7, 0.605), (1.4, 1.4), A, emissive=0.3 + 0.4 * pulse(t, 2), alpha=0.95)
    # channel-state gauge above the router
    for k in range(5):
        lit = 1.0 if (k + 1) / 5 <= q + 0.12 else 0.12
        s.box((-2.5 + k * 0.26, -0.1, 1.0 + 0.0), (0.16, 0.16, 0.18 + k * 0.16),
              mul(A, 0.8 + 0.7 * lit), edge=0.5, emissive=0.55 * lit, shadow=False)
    # local fallback
    s.box((-0.9, -3.4, 0), (1.3, 1.3, 0.5), body(A, 0.18 + 0.22 * (1 - q), dark), edge=0.8,
          emissive=0.4 * (1 - q))
    flow(s, (-1.8, -1.2, 0.6), (-0.6, -2.8, 0.55), A, t, n=2, speed=1.4,
         offset=0.3, r=3.0, glow=1.2 * (1 - q))
    # the hop to the remote experts
    hop_a, hop_b = (-1.5, 0.3, 0.7), (1.6, 1.1, 0.9)
    s.polyline(s.arc(hop_a, hop_b, lift=1.3, n=30), wire(A, dark), width=2.6,
               alpha=0.35 + 0.55 * q, glow=0.8 * q)
    flow(s, hop_a, hop_b, A, t, lift=1.3, n=3, speed=1.2, offset=0.2, r=3.2, glow=1.3 * q)
    for i, (ex, ey, hgt) in enumerate(((2.2, 0.2, 1.1), (3.5, 1.3, 1.6), (2.4, 2.6, 0.9))):
        lit = q * (0.4 + 0.6 * pulse(t, 2, i * 0.3))
        s.box((ex, ey, 0), (1.1, 1.1, hgt), body(INDIGO, 0.18 + 0.2 * lit, dark), edge=0.85,
              emissive=0.4 * lit)
        s.node((ex + 0.55, ey + 0.55, hgt + 0.12), 3.0, INDIGO, glow=0.2 + 0.9 * lit)
    cam = Camera(eye=(6.8, -11.5, 6.4), target=(0.1, 0.1, 0.8), fov=28, width=W, height=H)
    return s, cam, A, "routing · edge/cloud trade-off", "CAMoE"


def sc_frix(t, dark):
    A = AMBER
    s = Scene()
    s.grid((-7, -6, 0), (14, 12), 28, 24, A, alpha=0.15 if dark else 0.24)
    # the book breathes: depth shifts, the spread drifts
    for side, (col, sgn) in enumerate(((TURQ, -1), (ROSE, 1))):
        for i in range(8):
            wob = (0.26 * math.sin(2 * math.pi * (t + i * 0.1) + side * 1.7)) if i < 3 else 0.0
            hgt = max(0.12, 0.25 + (8 - i) * 0.2 + wob)
            y = sgn * (0.5 + i * 0.46)
            s.box((-6.0, y, 0), (3.2 - i * 0.08, 0.32, hgt),
                  body(col, 0.12 + (8 - i) * 0.05, dark), edge=0.6)
    s.polyline([[-6.1, 0, 0.02], [-2.6, 0, 0.02]], mul(hx("#CBD5E1"), 1.0), width=2.0, alpha=0.8)
    # the schedule releases child orders across the horizon
    hx0, hy = -1.4, 4.0
    s.plate((hx0, hy, 0), (6.4, 0.6), deep(A, 0.12, dark), alpha=0.95, edge=0.6)
    head = (t * 1.0) % 1.0
    for i in range(9):
        u = i / 8
        fired = u <= head
        hgt = 0.2 + 0.42 * (0.5 + 0.5 * math.sin(i * 0.8))
        s.box((hx0 + 0.35 + i * 0.68, hy + 0.12, 0), (0.3, 0.3, hgt),
              body(A, 0.14 + 0.3 * fired, dark), edge=0.8, emissive=0.45 * fired)
    s.node((hx0 + 0.5 + head * 5.4, hy + 0.27, 0.8), 4.0, mul(A, 1.4), glow=1.0)
    # three policy lanes into the cost stack
    lanes = ((A, 0.0), (INDIGO, 1.2), (CYAN, 2.4))
    for i, (col, dy) in enumerate(lanes):
        y = -0.6 + dy
        s.box((0.4, y, 0), (1.5, 0.6, 0.26), body(col, 0.2, dark), edge=0.8)
        flow(s, (2.0, y + 0.3, 0.3), (3.4, 1.0, 0.5), col, t, n=2, speed=1.1,
             offset=i * 0.22, r=2.6)
    # implementation shortfall, decomposed, each band rising in turn
    cx0, cy0 = 3.6, 0.3
    s.box((cx0, cy0, 0), (1.6, 1.6, 0.18), body(A, 0.1, dark), edge=0.6)
    z = 0.18
    for k, (col, hgt) in enumerate(((TURQ, 0.55), (A, 0.42), (ROSE, 0.32), (SLATEC, 0.22))):
        g = pulse(t, 1, -0.12 * k)
        s.box((cx0 + 0.3, cy0 + 0.3, z), (1.0, 1.0, hgt), body(col, 0.3, dark), edge=0.85,
              emissive=0.35 * g)
        z += hgt
    cam = Camera(eye=(8.4, -12.0, 7.4), target=(-0.3, 0.6, 0.9), fov=28, width=W, height=H)
    return s, cam, A, "market microstructure · benchmark", "FRIX"


def sc_regime(t, dark):
    A = AMBER
    s = Scene()
    s.grid((-6, -5, 0), (12, 10), 24, 20, A, alpha=0.16 if dark else 0.25)
    for i in range(6):
        hgt = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(2 * math.pi * t + i * 1.1))
        s.box((-5.2, -1.4 + i * 0.56, 0), (0.36, 0.36, hgt), body(A, 0.16 + i * 0.04, dark),
              edge=0.7)
        flow(s, (-4.8, -1.22 + i * 0.56, hgt * 0.7), (-3.0, 0.2, 0.7), A, t, n=1,
             speed=1.6, offset=i * 0.12, r=2.2)
    s.box((-3.0, -0.6, 0), (1.5, 1.5, 0.65), deep(A, 0.3, dark), edge=1.0)
    s.plate((-3.0, -0.6, 0.655), (1.5, 1.5), A, emissive=0.3 + 0.35 * pulse(t, 2), alpha=0.95)
    # four regimes; the active one rises and lights
    order = [0, 1, 2, 3]
    active = int((t * 4) % 4)
    tiles = ((TURQ, "bull"), (SLATEC, "neutral"), (AMBER, "bear"), (ROSE, "crisis"))
    for i in order:
        col, _ = tiles[i]
        tx = -1.0 + (i % 2) * 1.6
        ty = -1.1 + (i // 2) * 1.6
        on = 1.0 if i == active else 0.0
        rise = 0.18 + 0.5 * on
        s.box((tx, ty, 0), (1.35, 1.35, rise), body(col, 0.26 + 0.25 * on, dark), edge=0.9,
              emissive=0.45 * on)
    flow(s, (-1.5, 0.2, 0.7), (-0.8, -0.4, 0.5), A, t, n=2, speed=1.6, r=2.6)
    # risk gate: slats close as the crisis tile comes round
    crisis = 1.0 if active == 3 else 0.0
    gx, gy = 2.6, -1.0
    s.box((gx, gy, 0), (0.5, 2.0, 1.5), body(A, 0.14, dark), edge=0.8)
    for k in range(3):
        zz = 0.3 + k * 0.42
        openness = 1.0 - crisis
        s.polyline([[gx + 0.25, gy + 0.12, zz], [gx + 0.25, gy + 0.12 + 1.76 * (0.25 + 0.75 * openness), zz]],
                   mul(A, 1.25), width=3.0, alpha=0.8)
    kill = crisis * pulse(t, 6)
    s.node((gx + 0.25, gy + 1.0, 2.1), 5.5, ROSE if crisis else mul(SLATEC, 1.0),
           glow=0.2 + 0.9 * kill)
    for i in range(3):
        s.polyline([[gx + 0.6, gy + 0.4 + i * 0.6, 0.9], [4.6, gy + 0.4 + i * 0.6, 0.9]],
                   mul(A, 1.1), width=1.4 + i * 0.5, alpha=(0.25 + 0.4 * i / 2) * (1 - 0.7 * crisis))
    cam = Camera(eye=(6.6, -11.5, 6.6), target=(0.0, -0.1, 0.8), fov=28, width=W, height=H)
    return s, cam, A, "regime detection · risk control", "Market Regime Engine"


def sc_aicapital(t, dark):
    A = AMBER
    s = Scene()
    s.grid((-7, -5, 0), (14, 10), 28, 20, A, alpha=0.15 if dark else 0.24)
    # nine asset tracks, six risk and three defensive
    for i in range(9):
        y = -2.1 + i * 0.52
        col = A if i < 6 else TURQ
        s.plate((-6.2, y, 0), (2.4, 0.28), body(col, 0.1, dark), alpha=0.9, edge=0.45)
        for k in range(5):
            hgt = 0.1 + 0.32 * abs(math.sin(i * 0.9 + k * 0.7 + math.pi * t))
            s.polyline([[-6.0 + k * 0.46, y + 0.14, 0.02], [-6.0 + k * 0.46, y + 0.14, 0.02 + hgt]],
                       mul(col, 1.2), width=2.2, alpha=0.8)
        flow(s, (-3.7, y + 0.14, 0.1), (-2.3, 0.0, 0.5), col, t, n=1, speed=1.4,
             offset=i * 0.09, r=2.0)
    s.box((-2.3, -0.75, 0), (1.5, 1.5, 0.6), deep(A, 0.3, dark), edge=1.0)
    s.plate((-2.3, -0.75, 0.605), (1.5, 1.5), A, emissive=0.3 + 0.4 * pulse(t, 2), alpha=0.95)
    # top-3 lifted out of the field
    for i in range(3):
        lift = 0.45 + 0.18 * pulse(t, 1, -0.12 * i)
        s.box((0.0, -1.2 + i * 1.0, lift), (1.0, 0.7, 0.3), body(A, 0.4, dark), edge=0.9,
              emissive=0.25)
        flow(s, (-0.8, 0.0, 0.6), (-0.1, -0.85 + i * 1.0, lift + 0.15), A, t, n=1,
             speed=1.3, offset=0.2 + i * 0.1, r=2.4)
    # inverse-volatility weights
    for i, hgt in enumerate((1.0, 0.68, 0.44)):
        s.box((1.7, -1.2 + i * 1.0, 0), (0.75, 0.75, hgt), body(A, 0.3 + i * 0.05, dark),
              edge=0.85)
    # the caps, then the allocation column
    cap = pulse(t, 1, 0.5)
    s.polyline([[3.2, -1.4, 0.1], [3.7, -0.5, 0.1], [3.2, 0.4, 0.1]], mul(A, 1.25),
               width=3.2, alpha=0.6 + 0.4 * cap, glow=0.5 * cap)
    s.polyline([[3.2, 0.9, 0.1], [3.7, 1.8, 0.1], [3.2, 2.7, 0.1]], mul(ROSE, 1.2),
               width=3.2, alpha=0.6 + 0.4 * cap, glow=0.5 * cap)
    z = 0.0
    for col, hgt in ((A, 0.85), (A, 0.6), (A, 0.45), (TURQ, 0.75)):
        s.box((5.0, 0.2, z), (1.0, 1.0, hgt), body(col, 0.3, dark), edge=0.9,
              emissive=0.2 * pulse(t, 1, -z * 0.3))
        z += hgt
    cam = Camera(eye=(7.6, -12.2, 7.0), target=(-0.2, 0.2, 0.9), fov=28, width=W, height=H)
    return s, cam, A, "systematic allocation · QuantConnect", "AI-Capital"


def sc_hero(t, dark):
    """The banner: one orchestration running models -> agents -> GPU, wireless behind,
    the quantitative lane in front."""
    A = CYAN
    s = Scene()
    s.grid((-16, -8, 0), (32, 16), 32, 16, A, alpha=0.13 if dark else 0.22)
    # wireless context, behind and above
    for k, (ax, ay, hgt) in enumerate(((-7.0, 5.2, 1.5), (0.5, 6.0, 1.2), (7.5, 5.0, 1.4))):
        s.polyline([[ax, ay, 0], [ax, ay, hgt]], wire(TURQ, dark, 0.8), width=1.8, alpha=0.5)
        for r_ in range(3):
            rr = 0.4 + r_ * 0.4
            a_ = max(0.0, pulse(t, 1, k * 0.25 - r_ * 0.14) - 0.3) * 0.6
            th = np.linspace(0, 2 * math.pi, 22)
            s.polyline(np.stack([ax + rr * np.cos(th), ay + rr * np.sin(th),
                                 np.full_like(th, hgt)], -1), mul(TURQ, 1.2),
                       width=1.2, alpha=a_, glow=a_)
    # stage 1 — data and models
    for i in range(3):
        s.box((-9.6, -1.4 + i * 0.1, i * 0.3), (1.8, 1.3, 0.26), body(CYAN, 0.1 + 0.06 * i, dark),
              edge=0.6)
    s.box((-7.0, -0.9, 0), (1.5, 1.5, 1.5), deep(CYAN, 0.36, dark), edge=0.9)
    s.plate((-7.0, -0.9, 1.505), (1.5, 1.5), CYAN,
            emissive=0.3 + 0.45 * pulse(t, 1.5), alpha=0.95)
    flow(s, (-8.0, -0.6, 0.4), (-6.9, -0.4, 0.9), CYAN, t, n=2, speed=1.6, r=3.0)
    # stage 2 — agent and attestation
    s.box((-3.6, -0.8, 0), (1.4, 1.4, 0.6), deep(CYAN, 0.32, dark), edge=1.0)
    s.plate((-3.6, -0.8, 0.605), (1.4, 1.4), CYAN, emissive=0.3 + 0.4 * pulse(t, 2), alpha=0.95)
    for i, (tx, ty) in enumerate(((-1.9, -2.1), (-1.5, -0.3), (-2.1, 1.4))):
        on = pulse(t, 2, i * 0.3)
        s.box((tx, ty, 0), (0.8, 0.8, 0.3), body(CYAN, 0.16 + 0.2 * on, dark), edge=0.7,
              emissive=0.3 * on)
        flow(s, (-2.2, -0.1, 0.5), (tx + 0.4, ty + 0.4, 0.35), CYAN, t, n=1, speed=1.8,
             offset=i * 0.3, r=2.2)
    leaves = [np.array([-3.9 + i * 0.5, 2.6, 0.12]) for i in range(4)]
    for lf in leaves:
        s.node(tuple(lf), 2.6, VIOLET, glow=0.5)
    mids = [np.array([-3.65, 2.35, 0.8]), np.array([-2.65, 2.35, 0.8])]
    for i, m in enumerate(mids):
        for ch in leaves[i * 2:i * 2 + 2]:
            s.polyline([ch, m], wire(VIOLET, dark, 0.9), width=1.3, alpha=0.5)
        s.node(tuple(m), 3.0, VIOLET, glow=0.6)
    root = np.array([-3.15, 2.1, 1.6])
    for m in mids:
        s.polyline([m, root], wire(VIOLET, dark, 0.9), width=1.4, alpha=0.6)
    s.node(tuple(root), 4.6, mul(VIOLET, 1.25), glow=0.5 + 0.6 * pulse(t, 1, 0.3))
    flow(s, (-2.9, -0.1, 0.7), (-1.0, 0.0, 0.7), CYAN, t, n=2, speed=1.3, offset=0.4, r=2.8)
    # stage 3 — GPU and deployed services
    s.box((1.6, -1.4, 0), (2.6, 2.6, 0.2), body(INDIGO, 0.1, dark), edge=0.5)
    s.box((2.0, -1.0, 0.2), (1.8, 1.8, 0.3), deep(INDIGO, 0.42, dark), edge=0.9)
    rng = np.random.default_rng(19)
    for i in range(6):
        for j in range(6):
            on = pulse(t, 2.5, rng.random())
            if on > 0.5:
                s.plate((2.0 + 1.8 * i / 6 + 0.03, -1.0 + 1.8 * j / 6 + 0.03, 0.505),
                        (0.24, 0.24), INDIGO, emissive=0.4 + 0.5 * on, alpha=0.9)
    s.grid((2.0, -1.0, 0.51), (1.8, 1.8), 6, 6, wire(INDIGO, dark), alpha=0.4, fade=False)
    for i in range(3):
        s.box((5.0, -0.9 + i * 0.1, i * 0.38), (1.4, 1.1, 0.3),
              body(INDIGO, 0.16 + 0.08 * i, dark), edge=0.7)
    flow(s, (4.0, -0.1, 0.5), (5.1, -0.3, 0.7), INDIGO, t, n=2, speed=1.5, offset=0.6, r=2.8)
    for k in range(3):
        g = pulse(t, 1, -k * 0.2)
        s.polyline([[7.0, -0.6 + k * 0.5, 0.25], [8.0 + k * 0.35, -0.6 + k * 0.5, 0.25]],
                   mul(INDIGO, 1.2), width=2.6, alpha=0.3 + 0.5 * g, glow=0.5 * g)
    # the spine
    spine = np.array([[-10.0, 0.0, 0.02], [-5.0, 0.3, 0.02], [0.0, 0.0, 0.02],
                      [5.0, 0.3, 0.02], [9.0, 0.0, 0.02]])
    s.polyline(spine, wire(CYAN, dark, 0.8), width=1.6, alpha=0.3)
    # quantitative lane in front
    for i in range(9):
        hgt = 0.18 + 0.34 * abs(math.sin(i * 0.85 + 2 * math.pi * t))
        s.box((-2.4 + i * 0.6, -4.4, 0), (0.3, 0.3, hgt), body(AMBER, 0.24, dark), edge=0.7)
    cam = Camera(eye=(6.0, -21.0, 9.5), target=(-1.2, 0.0, 1.0), fov=30, width=1600, height=420)
    return s, cam, A, "", ""


SCENES = (
    ("boussole", sc_boussole),
    ("vidimus", sc_vidimus),
    ("spec-conformance-agent", sc_spec),
    ("gpu-ai-ran-phy-lab", sc_gpu_airan),
    ("cuda-phy-channel-estimation", sc_cuda),
    ("sionna-link-adaptation-drl", sc_sionna),
    ("federated-csi-feedback", sc_fedcsi),
    ("camoe", sc_camoe),
    ("frix", sc_frix),
    ("market-regime-engine", sc_regime),
    ("ai-capital", sc_aicapital),
)


# ============================================================================ output


# Scene rectangles: the artwork is framed inside these, clear of the eyebrow and title.
COVER_RECT = (34, 74, 926, 448)
HERO_RECT = (640, 40, 1566, 386)


def frame(fn, t, dark):
    s, cam, accent, eyebrow, title = fn(t, dark)
    cam.fit(s, *(HERO_RECT if cam.width > 1000 else COVER_RECT))
    img = render(s, cam, dark=dark, bg_accent=accent)
    ink = hx("#F8FAFC") if dark else hx("#0B1222")
    sub = mul(accent, 1.0 if dark else 0.62)
    items = []
    if eyebrow:
        items.append((40, 50, eyebrow.upper(), 15, sub, 600, FONT_M))
    if title:
        items.append((40, 500, title, 38, ink, 700, FONT_D))
    if items:
        img = draw_text(img, items)
        if title:
            img = cv2.line(img, (41, 516), (95, 516),
                           tuple(int(255 * c) for c in sub[::-1]), 4)
    return img


def hero_frame(t, dark):
    img = frame(sc_hero, t, dark)
    ink = hx("#F8FAFC") if dark else hx("#0B1222")
    t2 = hx("#CBD5E1") if dark else hx("#30405C")
    t3 = hx("#94A3B8") if dark else hx("#55657F")
    img = draw_text(img, [
        (78, 150, "Wendenda Nathanael Kaboré", 52, ink, 700, FONT_D),
        (78, 194, "AI Engineer & Researcher", 26,
         mul(CYAN, 1.0 if dark else 0.62), 600, FONT_D),
        (78, 258, "LLM & Agentic Systems  ·  GPU Computing  ·  AI-Native Wireless", 18.5,
         t2, 500, FONT_T),
        (78, 288, "From research and model training to evaluation, deployment "
                  "and observability.", 16, t3, 400, FONT_T),
    ])
    col = tuple(int(255 * c) for c in mul(CYAN, 1.0 if dark else 0.62)[::-1])
    return cv2.line(img, (80, 222), (132, 222), col, 4)


def encode(frames, path, quality, fps):
    from PIL import Image
    pil = [Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)) for f in frames]
    pil[0].save(path, save_all=True, append_images=pil[1:],
                duration=int(1000 / fps), loop=0, quality=quality, method=4,
                minimize_size=True)
    return os.path.getsize(path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="assets/profile")
    ap.add_argument("--frames", type=int, default=64)
    ap.add_argument("--fps", type=int, default=13)
    ap.add_argument("--quality", type=int, default=58)
    ap.add_argument("--only", default=None)
    ap.add_argument("--still", action="store_true", help="only the static fallbacks")
    args = ap.parse_args()

    proj = os.path.join(args.out, "projects")
    os.makedirs(proj, exist_ok=True)
    from PIL import Image
    total = 0

    jobs = [(slug, fn, os.path.join(proj, slug)) for slug, fn in SCENES]
    if args.only in (None, "hero"):
        jobs.append(("hero", None, os.path.join(args.out, "hero")))
    if args.only not in (None, "hero"):
        jobs = [j for j in jobs if j[0] == args.only]

    for slug, fn, stem in jobs:
        for theme, dark in (("dark", True), ("light", False)):
            suffix = "" if dark else "-light"
            maker = (lambda tt, d: hero_frame(tt, d)) if slug == "hero" else \
                (lambda tt, d, f=fn: frame(f, tt, d))
            still = maker(0.18, dark)
            sp = f"{stem}{suffix}.webp"
            Image.fromarray(cv2.cvtColor(still, cv2.COLOR_BGR2RGB)).save(
                sp, "WEBP", quality=86, method=4)
            total += os.path.getsize(sp)
            print(f"  still  {os.path.basename(sp):<44} {os.path.getsize(sp)/1024:7.1f} KB")
            if args.still:
                continue
            frames = [maker(i / args.frames, dark) for i in range(args.frames)]
            ap_ = f"{stem}-anim{suffix}.webp"
            n = encode(frames, ap_, args.quality, args.fps)
            total += n
            print(f"  anim   {os.path.basename(ap_):<44} {n/1024:7.1f} KB "
                  f"({args.frames}f @ {args.fps}fps = {args.frames/args.fps:.1f}s)")
    print(f"\ntotal written: {total/1024/1024:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
