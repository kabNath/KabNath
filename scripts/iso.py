"""Isometric SVG primitives for the Scientific Systems Atlas profile artwork.

Pure-geometry drawing helpers: no external assets, no network, no fonts beyond the
families declared in ``FONT_*``. Every scene in ``render_profile_assets.py`` is built
from these primitives so the eleven project covers share one graphic grammar.

Projection: a true 2:1 isometric (dimetric) projection, x to the lower-right,
y to the lower-left, z straight up.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

# --------------------------------------------------------------------------- palette

INK = "#060A18"          # deepest shadow
BG_DARK = "#0A1024"      # midnight navy, dark theme page
BG_DARK_2 = "#0D1530"    # panel
BG_LIGHT = "#EEF2FA"     # light theme page (never pure white)
BG_LIGHT_2 = "#E2E8F4"

CYAN = "#38BDF8"         # LLM / agents
INDIGO = "#6366F1"       # GPU / compute
TURQ = "#2DD4BF"         # wireless
AMBER = "#F59E0B"        # quantitative
ROSE = "#FB7185"         # failure / withheld / risk
VIOLET = "#A78BFA"

SLATE_0 = "#F8FAFC"
SLATE_1 = "#E2E8F0"
SLATE_2 = "#CBD5E1"
SLATE_3 = "#94A3B8"
SLATE_4 = "#64748B"
SLATE_5 = "#475569"
SLATE_6 = "#334155"
SLATE_7 = "#1E293B"

FONT_SANS = "Inter Display, Inter, DejaVu Sans, sans-serif"
FONT_TEXT = "Inter, DejaVu Sans, sans-serif"
FONT_MONO = "Anonymous Pro, DejaVu Sans Mono, monospace"

ACCENTS = {
    "llm": CYAN,
    "gpu": INDIGO,
    "wireless": TURQ,
    "quant": AMBER,
}

# ------------------------------------------------------------------------ projection

ISO_X = (math.cos(math.radians(30)), math.sin(math.radians(30)))
ISO_Y = (-math.cos(math.radians(30)), math.sin(math.radians(30)))


def iso(x: float, y: float, z: float = 0.0, scale: float = 1.0) -> tuple[float, float]:
    """Project a point in isometric space to 2-D canvas space."""
    px = (x * ISO_X[0] + y * ISO_Y[0]) * scale
    py = (x * ISO_X[1] + y * ISO_Y[1] - z) * scale
    return px, py


def shade(hex_color: str, factor: float) -> str:
    """Lighten (factor > 1) or darken (factor < 1) a hex colour."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    if factor >= 1.0:
        t = min(factor - 1.0, 1.0)
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    else:
        r, g, b = (int(c * max(factor, 0.0)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def mix(a: str, b: str, t: float) -> str:
    """Linear blend between two hex colours."""
    a, b = a.lstrip("#"), b.lstrip("#")
    out = []
    for i in (0, 2, 4):
        ca, cb = int(a[i : i + 2], 16), int(b[i : i + 2], 16)
        out.append(int(ca + (cb - ca) * t))
    return "#{:02x}{:02x}{:02x}".format(*out)



# --------------------------------------------------------------- theme-aware colour
# One scene function draws both themes. Rather than branch inside every scene, the
# three helpers below resolve a role (body, dense core, stroke) against the active
# theme, so a cover is authored once and rendered twice.

THEME = {"dark": True}
PAPER = "#FFFFFF"
PAPER_2 = "#EEF3FB"


def set_theme(dark: bool) -> None:
    THEME["dark"] = dark


def surf(accent: str, t: float) -> str:
    """Body of an ordinary solid: a tinted slate on dark, tinted paper on light."""
    if THEME["dark"]:
        return mix(SLATE_7, accent, t)
    return mix(PAPER, accent, min(0.95, 0.30 + t * 0.55))


def core(accent: str, t: float) -> str:
    """Body of an emphasised solid — a die, a router, a classifier."""
    if THEME["dark"]:
        return mix(INK, accent, t)
    return mix(PAPER_2, accent, min(0.97, 0.46 + t * 0.52))


def ink(accent: str, f: float = 1.0) -> str:
    """A stroke, edge or data line. On dark these brighten; on light they darken."""
    if THEME["dark"]:
        return shade(accent, f)
    return shade(accent, max(0.34, min(0.92, 1.72 - f)))


def paper(dark: bool | None = None) -> str:
    d = THEME["dark"] if dark is None else dark
    return SLATE_0 if d else "#0F172A"


# ------------------------------------------------------------------------- SVG canvas


@dataclass
class Canvas:
    """Accumulates SVG fragments and emits a standalone document."""

    width: int
    height: int
    background: str = BG_DARK
    scale: float = 1.0        # horizontal scale, px per isometric unit
    ox: float = 0.0
    oy: float = 0.0
    scale_y: float = 0.0      # vertical scale; 0 means "same as scale"

    def __post_init__(self) -> None:
        self.defs: list[str] = []
        self.body: list[str] = []
        self._uid = 0
        self.bbox: list[float] | None = None
        self.ignore = False   # when True, p() places but does not extend the extent
        if not self.scale_y:
            self.scale_y = self.scale

    # -- coordinate helpers -------------------------------------------------
    def p(self, x: float, y: float, z: float = 0.0) -> tuple[float, float]:
        """Project to canvas space, recording the extent for the auto-fit pass."""
        ux, uy = iso(x, y, z, 1.0)
        if self.ignore:
            return ux * self.scale + self.ox, uy * self.scale_y + self.oy
        if self.bbox is None:
            self.bbox = [ux, uy, ux, uy]
        else:
            b = self.bbox
            if ux < b[0]:
                b[0] = ux
            if uy < b[1]:
                b[1] = uy
            if ux > b[2]:
                b[2] = ux
            if uy > b[3]:
                b[3] = uy
        return ux * self.scale + self.ox, uy * self.scale_y + self.oy

    def fit(self, x0: float, y0: float, x1: float, y1: float, pad: float = 0.0,
            min_ratio: float = 0.44):
        """Scale and offset so the recorded extent fills the given canvas rectangle.

        Run after a probe pass has drawn the scene once on a unit-scale canvas. The
        returned values go to the real canvas, so only the geometry is scaled: stroke
        widths and type sizes stay in absolute pixels and every cover keeps the same
        line weight whether its scene is dense or sparse.

        The vertical scale is allowed to fall to ``min_ratio`` of the horizontal one.
        That lowers the camera — the projection stays axonometric and every parallel
        stays parallel — so a diagonal flow can fill a wide card instead of shrinking
        to fit its height. Below that ratio the whole scene is scaled down instead.
        """
        if self.bbox is None:
            return 1.0, 1.0, 0.0, 0.0
        bx0, by0, bx1, by1 = self.bbox
        bw, bh = max(bx1 - bx0, 1e-6), max(by1 - by0, 1e-6)
        tw, th = (x1 - x0) - 2 * pad, (y1 - y0) - 2 * pad
        sx = tw / bw
        sy = min(sx, th / bh)
        if sy < sx * min_ratio:          # too tall even flattened: shrink uniformly
            sy = sx * min_ratio
            k = min(1.0, th / (bh * sy))
            sx, sy = sx * k, sy * k
        ox = x0 + pad + (tw - bw * sx) / 2 - bx0 * sx
        oy = y0 + pad + (th - bh * sy) / 2 - by0 * sy
        return sx, sy, ox, oy

    def uid(self, stem: str) -> str:
        self._uid += 1
        return f"{stem}{self._uid}"

    # -- raw ----------------------------------------------------------------
    def add(self, fragment: str) -> None:
        self.body.append(fragment)

    def add_def(self, fragment: str) -> None:
        self.defs.append(fragment)

    # -- gradients ----------------------------------------------------------
    def linear_gradient(self, stops, x1=0, y1=0, x2=0, y2=1) -> str:
        gid = self.uid("lg")
        body = "".join(
            f'<stop offset="{o}" stop-color="{c}"'
            + (f' stop-opacity="{a}"' if a is not None else "")
            + "/>"
            for o, c, a in stops
        )
        self.add_def(
            f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{body}</linearGradient>'
        )
        return gid

    def radial_gradient(self, stops, cx=0.5, cy=0.5, r=0.5) -> str:
        gid = self.uid("rg")
        body = "".join(
            f'<stop offset="{o}" stop-color="{c}"'
            + (f' stop-opacity="{a}"' if a is not None else "")
            + "/>"
            for o, c, a in stops
        )
        self.add_def(
            f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">{body}</radialGradient>'
        )
        return gid

    def blur(self, std: float) -> str:
        fid = self.uid("bl")
        self.add_def(
            f'<filter id="{fid}" x="-60%" y="-60%" width="220%" height="220%">'
            f'<feGaussianBlur stdDeviation="{std}"/></filter>'
        )
        return fid

    # -- document -----------------------------------------------------------
    def svg(self) -> str:
        defs = "".join(self.defs)
        body = "".join(self.body)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
            f'height="{self.height}" viewBox="0 0 {self.width} {self.height}">'
            f"<defs>{defs}</defs>"
            f'<rect width="{self.width}" height="{self.height}" fill="{self.background}"/>'
            f"{body}</svg>"
        )


# ------------------------------------------------------------------------- 2-D sugar


def poly(points, fill, stroke=None, sw=1.0, opacity=None, extra="") -> str:
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    s = f'<polygon points="{pts}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
    if opacity is not None:
        s += f' opacity="{opacity}"'
    return s + extra + "/>"


def line(a, b, stroke, sw=1.0, opacity=None, dash=None, cap="round", extra="") -> str:
    s = (
        f'<line x1="{a[0]:.2f}" y1="{a[1]:.2f}" x2="{b[0]:.2f}" y2="{b[1]:.2f}" '
        f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}"'
    )
    if opacity is not None:
        s += f' opacity="{opacity}"'
    if dash:
        s += f' stroke-dasharray="{dash}"'
    return s + extra + "/>"


def path(d, fill="none", stroke=None, sw=1.0, opacity=None, dash=None, extra="") -> str:
    s = f'<path d="{d}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
    if opacity is not None:
        s += f' opacity="{opacity}"'
    if dash:
        s += f' stroke-dasharray="{dash}"'
    return s + extra + "/>"


def circle(c, r, fill, stroke=None, sw=1.0, opacity=None, extra="") -> str:
    s = f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{r:.2f}" fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}"'
    if opacity is not None:
        s += f' opacity="{opacity}"'
    return s + extra + "/>"


def text(
    xy,
    s,
    size=13,
    fill=SLATE_1,
    family=FONT_TEXT,
    weight=500,
    anchor="start",
    spacing=0.0,
    opacity=None,
) -> str:
    esc = (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return (
        f'<text x="{xy[0]:.2f}" y="{xy[1]:.2f}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}" letter-spacing="{spacing}"{o}>{esc}</text>'
    )


# -------------------------------------------------------------------- iso primitives


def iso_box(c: Canvas, x, y, z, dx, dy, dz, color, *, edge=None, opacity=None,
            top_factor=1.22, left_factor=0.72, right_factor=0.92):
    """A solid isometric box with its three visible faces shaded consistently.

    Light is fixed high and to the viewer's right for every scene.
    """
    top = [
        c.p(x, y, z + dz),
        c.p(x + dx, y, z + dz),
        c.p(x + dx, y + dy, z + dz),
        c.p(x, y + dy, z + dz),
    ]
    right = [
        c.p(x + dx, y, z + dz),
        c.p(x + dx, y, z),
        c.p(x + dx, y + dy, z),
        c.p(x + dx, y + dy, z + dz),
    ]
    left = [
        c.p(x, y + dy, z + dz),
        c.p(x + dx, y + dy, z + dz),
        c.p(x + dx, y + dy, z),
        c.p(x, y + dy, z),
    ]
    e = edge or shade(color, 1.45)
    out = [
        poly(left, shade(color, left_factor), e, 0.7, opacity),
        poly(right, shade(color, right_factor), e, 0.7, opacity),
        poly(top, shade(color, top_factor), e, 0.7, opacity),
    ]
    c.add("".join(out))
    return top


def iso_plate(c: Canvas, x, y, z, dx, dy, color, *, opacity=0.9, stroke=None, sw=0.8):
    """A flat quadrilateral lying in the z-plane."""
    pts = [c.p(x, y, z), c.p(x + dx, y, z), c.p(x + dx, y + dy, z), c.p(x, y + dy, z)]
    c.add(poly(pts, color, stroke, sw, opacity))
    return pts


def iso_grid(c: Canvas, x, y, z, dx, dy, nx, ny, stroke, *, sw=0.6, opacity=0.5):
    """A lattice of lines in the z-plane — OFDM grids, matrices, order books."""
    out = []
    for i in range(nx + 1):
        xx = x + dx * i / nx
        out.append(line(c.p(xx, y, z), c.p(xx, y + dy, z), stroke, sw, opacity))
    for j in range(ny + 1):
        yy = y + dy * j / ny
        out.append(line(c.p(x, yy, z), c.p(x + dx, yy, z), stroke, sw, opacity))
    c.add("".join(out))


def iso_node(c: Canvas, x, y, z, r, color, *, halo=True, ring=None):
    """A glowing node marker on the isometric plane."""
    p = c.p(x, y, z)
    out = []
    if halo:
        gid = c.radial_gradient(
            [(0, color, 0.55), (0.55, color, 0.16), (1, color, 0.0)]
        )
        out.append(circle(p, r * 4.2, f"url(#{gid})"))
    out.append(circle(p, r, shade(color, 1.25), shade(color, 1.6), 0.8))
    if ring:
        out.append(circle(p, r * 1.9, "none", color, 0.9, 0.55))
    c.add("".join(out))
    return p


def iso_link(c: Canvas, a, b, color, *, sw=1.6, opacity=0.85, arrow=True, lift=0.0,
             dash=None):
    """A connection between two isometric points, optionally arched and arrowed."""
    pa, pb = c.p(*a), c.p(*b)
    if lift:
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 - lift
        d = f"M{pa[0]:.2f},{pa[1]:.2f} Q{mx:.2f},{my:.2f} {pb[0]:.2f},{pb[1]:.2f}"
    else:
        d = f"M{pa[0]:.2f},{pa[1]:.2f} L{pb[0]:.2f},{pb[1]:.2f}"
    out = [path(d, "none", color, sw, opacity, dash)]
    if arrow:
        out.append(arrow_head(pa, pb, color, sw * 2.6, opacity))
    c.add("".join(out))
    return pa, pb


def arrow_head(pa, pb, color, size, opacity=0.9) -> str:
    ang = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
    tip = pb
    l = (
        tip[0] - size * math.cos(ang - 0.42),
        tip[1] - size * math.sin(ang - 0.42),
    )
    r = (
        tip[0] - size * math.cos(ang + 0.42),
        tip[1] - size * math.sin(ang + 0.42),
    )
    return poly([tip, l, r], color, None, 0, opacity)


def flow_dots(c: Canvas, a, b, color, n=3, r=1.9, opacity=0.9, lift=0.0):
    """Discrete packets travelling along a link — data in motion, no numbers."""
    pa, pb = c.p(*a), c.p(*b)
    out = []
    for i in range(n):
        t = (i + 1) / (n + 1)
        x = pa[0] + (pb[0] - pa[0]) * t
        y = pa[1] + (pb[1] - pa[1]) * t
        if lift:
            y -= 4 * lift * t * (1 - t)
        out.append(circle((x, y), r, color, None, 0, opacity))
    c.add("".join(out))


# ------------------------------------------------------------------- scene furniture


def panel(c: Canvas, dark=True, accent=CYAN, *, vignette=True):
    """The shared card background: deep field, soft accent bloom, hairline frame."""
    w, h = c.width, c.height
    if dark:
        g = c.linear_gradient(
            [(0, "#0B1228", None), (0.55, BG_DARK, None), (1, "#070C1C", None)],
            x1=0, y1=0, x2=1, y2=1,
        )
    else:
        g = c.linear_gradient(
            [(0, "#F3F7FE", None), (0.5, "#E7EDF8", None), (1, "#D5DEEE", None)],
            x1=0, y1=0, x2=1, y2=1,
        )
    c.add(f'<rect width="{w}" height="{h}" fill="url(#{g})"/>')

    bloom = c.radial_gradient(
        [(0, accent, 0.22 if dark else 0.24), (0.6, accent, 0.05 if dark else 0.08), (1, accent, 0.0)],
        cx=0.62, cy=0.18, r=0.72,
    )
    c.add(f'<rect width="{w}" height="{h}" fill="url(#{bloom})"/>')

    if vignette:
        vg = c.radial_gradient(
            [(0.55, "#000000", 0.0), (1, "#000000", 0.30 if dark else 0.08)],
            cx=0.5, cy=0.45, r=0.78,
        )
        c.add(f'<rect width="{w}" height="{h}" fill="url(#{vg})"/>')

    frame = shade(accent, 0.6) if dark else shade(accent, 0.9)
    c.add(
        f'<rect x="0.6" y="0.6" width="{w - 1.2}" height="{h - 1.2}" rx="10" '
        f'fill="none" stroke="{frame}" stroke-width="1.2" opacity="0.45"/>'
    )


def ground(c: Canvas, x, y, dx, dy, nx, ny, accent, dark=True, z=0.0):
    """A faint reference lattice the scene sits on.

    Excluded from the auto-fit extent: the lattice is backdrop, and letting its
    corners drive the framing would shrink every scene to fit its own floor.
    """
    col = shade(accent, 0.75) if dark else shade(accent, 0.62)
    was, c.ignore = c.ignore, True
    iso_grid(c, x, y, z, dx, dy, nx, ny, col, sw=0.5, opacity=0.18 if dark else 0.30)
    c.ignore = was


def eyebrow(c: Canvas, xy, label, accent, dark=True):
    """Small domain tag, upper-left of a cover."""
    col = accent if dark else shade(accent, 0.72)
    c.add(
        text(xy, label.upper(), 11, col, FONT_MONO, 700, spacing=1.6)
    )


def caption(c: Canvas, xy, title, subtitle, dark=True, size=22, sub=12.5):
    """Cover wordmark: the project name plus one line of what the picture shows."""
    t_col = SLATE_0 if dark else "#0F172A"
    s_col = SLATE_3 if dark else SLATE_5
    c.add(text(xy, title, size, t_col, FONT_SANS, 700, spacing=-0.2))
    if subtitle:
        c.add(text((xy[0], xy[1] + sub + 7), subtitle, sub, s_col, FONT_TEXT, 500))


def schematic_tag(c: Canvas, xy, dark=True, label="SCHEMATIC"):
    """Marks any chart-like element as a diagram, never as measured data."""
    col = SLATE_4 if dark else SLATE_4
    c.add(text(xy, label, 9.5, col, FONT_MONO, 600, spacing=1.3, opacity=0.8))


def curve(c: Canvas, pts, color, sw=2.0, opacity=0.95, smooth=True, dash=None):
    """A smooth polyline in canvas space (shape only — never labelled with values)."""
    if not pts:
        return
    d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
    if smooth and len(pts) > 2:
        for i in range(1, len(pts)):
            x0, y0 = pts[i - 1]
            x1, y1 = pts[i]
            cx = (x0 + x1) / 2
            d += f" C{cx:.2f},{y0:.2f} {cx:.2f},{y1:.2f} {x1:.2f},{y1:.2f}"
    else:
        for x, y in pts[1:]:
            d += f" L{x:.2f},{y:.2f}"
    c.add(path(d, "none", color, sw, opacity, dash))
