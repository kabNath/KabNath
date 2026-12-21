"""A small 3-D renderer for the profile artwork: perspective, lighting, bloom, motion.

Not a toy isometric projector. Geometry lives in world space, a look-at camera with a
real field of view projects it, quads are depth-sorted and shaded per face with a key
light, a fill and a rim term, contact shadows are projected onto the ground plane, and
emissive surfaces are bloomed in a separate pass.

Everything is drawn with cairo (antialiased polygon fill) and composited with OpenCV.
No external assets, no network, no GPU.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import cairo
import cv2
import numpy as np

# --------------------------------------------------------------------------- palette

INK = (0.023, 0.039, 0.094)
CYAN = (0.220, 0.741, 0.973)
INDIGO = (0.388, 0.400, 0.945)
TURQ = (0.176, 0.831, 0.749)
AMBER = (0.961, 0.620, 0.043)
VIOLET = (0.655, 0.545, 0.980)
ROSE = (0.984, 0.443, 0.522)
SLATE = (0.580, 0.639, 0.722)
WHITE = (0.973, 0.980, 0.988)


def hx(s: str) -> tuple[float, float, float]:
    s = s.lstrip("#")
    return tuple(int(s[i: i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def mul(c, k: float):
    return (min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k))


def lerp(a, b, t: float):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


# ---------------------------------------------------------------------------- camera


@dataclass
class Camera:
    eye: tuple[float, float, float] = (7.5, -9.0, 6.0)
    target: tuple[float, float, float] = (0.0, 0.0, 0.6)
    up: tuple[float, float, float] = (0.0, 0.0, 1.0)
    fov: float = 26.0
    width: int = 960
    height: int = 560

    def __post_init__(self) -> None:
        e = np.array(self.eye, float)
        t = np.array(self.target, float)
        f = t - e
        f /= np.linalg.norm(f)
        u0 = np.array(self.up, float)
        r = np.cross(f, u0)
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        self._basis = np.stack([r, u, -f])          # world -> camera rotation
        self._eye = e
        self._focal = (self.height / 2) / math.tan(math.radians(self.fov) / 2)
        self.cx = self.width / 2
        self.cy = self.height / 2

    def view(self, p: np.ndarray) -> np.ndarray:
        """World points (..., 3) to camera space."""
        return (p - self._eye) @ self._basis.T

    def project(self, p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """World points to (pixels (...,2), depth). Depth is distance along the axis."""
        c = self.view(p)
        z = np.maximum(-c[..., 2], 1e-4)
        x = self.cx + self._focal * c[..., 0] / z
        y = self.cy - self._focal * c[..., 1] / z
        return np.stack([x, y], axis=-1), z

    def fit(self, scene, x0, y0, x1, y1) -> None:
        """Zoom and recentre so the scene fills a rectangle, without moving the camera.

        Only the focal length and the principal point change, so the viewpoint,
        perspective and lighting are exactly the ones the scene was composed for; the
        frame is just cropped to what is actually there. Two passes: the second uses the
        new focal length, because recentring depends on it.
        """
        pts = []
        for q in scene.quads:
            pts.append(q.v)
        for ln in scene.lines:
            if len(ln) > 5 and ln[5] is False:      # backdrop, excluded from the fit
                continue
            pts.append(np.asarray(ln[0]))
        for sp in scene.sprites:
            pts.append(sp[0][None, :])
        if not pts:
            return
        world = np.concatenate(pts, axis=0)
        for _ in range(2):
            p, _z = self.project(world)
            bx0, by0 = p.min(axis=0)
            bx1, by1 = p.max(axis=0)
            bw, bh = max(bx1 - bx0, 1e-3), max(by1 - by0, 1e-3)
            k = min((x1 - x0) / bw, (y1 - y0) / bh)
            self._focal *= k
            p, _z = self.project(world)
            bx0, by0 = p.min(axis=0)
            bx1, by1 = p.max(axis=0)
            self.cx += (x0 + x1) / 2 - (bx0 + bx1) / 2
            self.cy += (y0 + y1) / 2 - (by0 + by1) / 2


# ------------------------------------------------------------------------------ mesh


@dataclass
class Quad:
    v: np.ndarray                 # (4, 3) world space, counter-clockwise seen from outside
    color: tuple[float, float, float]
    emissive: float = 0.0         # 0 lit surface, 1 pure light
    alpha: float = 1.0
    edge: float = 0.0             # hairline strength
    shadow: bool = True           # contributes a contact shadow
    unlit: bool = False           # skip the lighting model (flat panels, grids)


@dataclass
class Scene:
    quads: list[Quad] = field(default_factory=list)
    lines: list[tuple] = field(default_factory=list)   # (pts(N,3), color, width, alpha, glow)
    sprites: list[tuple] = field(default_factory=list)  # (pos(3), radius_px, color, glow)

    # -- primitives ---------------------------------------------------------
    def box(self, pos, size, color, *, emissive=0.0, alpha=1.0, edge=0.55, shadow=True):
        x, y, z = pos
        dx, dy, dz = size
        p = np.array([
            [x, y, z], [x + dx, y, z], [x + dx, y + dy, z], [x, y + dy, z],
            [x, y, z + dz], [x + dx, y, z + dz], [x + dx, y + dy, z + dz], [x, y + dy, z + dz],
        ], float)
        faces = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for f in faces:
            self.quads.append(Quad(p[list(f)], color, emissive, alpha, edge, shadow))

    def plate(self, pos, size, color, *, emissive=0.0, alpha=1.0, edge=0.4, unlit=False):
        x, y, z = pos
        dx, dy = size
        v = np.array([[x, y, z], [x + dx, y, z], [x + dx, y + dy, z], [x, y + dy, z]], float)
        self.quads.append(Quad(v, color, emissive, alpha, edge, False, unlit))

    def grid(self, pos, size, nx, ny, color, *, alpha=0.3, width=1.0, fade=True,
             in_fit=True):
        """A ground lattice. in_fit=False keeps it out of Camera.fit's bounding box:
        a backdrop that is deliberately larger than the subject should not decide
        how the subject is framed. Segments fade with distance from the centre so the
        floor dissolves instead of ending in a hard rectangle."""
        x, y, z = pos
        dx, dy = size
        cx, cy = x + dx / 2, y + dy / 2
        rmax = 0.5 * math.hypot(dx, dy)

        def seg(a, b):
            if not fade:
                self.lines.append((np.array([a, b]), color, width, alpha, 0.0, in_fit))
                return
            steps = 12
            pa, pb = np.array(a, float), np.array(b, float)
            for k in range(steps):
                t0, t1 = k / steps, (k + 1) / steps
                s0, s1 = pa + (pb - pa) * t0, pa + (pb - pa) * t1
                m = (s0 + s1) / 2
                r = math.hypot(m[0] - cx, m[1] - cy) / rmax
                a_ = alpha * max(0.0, 1.0 - r ** 2.2)
                if a_ > 0.012:
                    self.lines.append((np.array([s0, s1]), color, width, a_, 0.0, in_fit))

        for i in range(nx + 1):
            xx = x + dx * i / nx
            seg([xx, y, z], [xx, y + dy, z])
        for j in range(ny + 1):
            yy = y + dy * j / ny
            seg([x, yy, z], [x + dx, yy, z])

    def polyline(self, pts, color, *, width=2.0, alpha=0.9, glow=0.0):
        self.lines.append((np.asarray(pts, float), color, width, alpha, glow))

    def arc(self, a, b, lift=1.0, n=28):
        a = np.asarray(a, float)
        b = np.asarray(b, float)
        t = np.linspace(0, 1, n)[:, None]
        p = a + (b - a) * t
        p[:, 2] += lift * np.sin(np.pi * t[:, 0])
        return p

    def node(self, pos, r_px, color, *, glow=1.0):
        self.sprites.append((np.asarray(pos, float), r_px, color, glow))


# ---------------------------------------------------------------------------- render

KEY = np.array([0.55, -0.42, 0.72])
KEY /= np.linalg.norm(KEY)
FILL = np.array([-0.62, -0.30, 0.30])
FILL /= np.linalg.norm(FILL)


def _shade(n: np.ndarray, base, to_cam: np.ndarray, rim_col):
    """Key + fill + rim. Returns a colour; the geometry does the rest."""
    kd = max(0.0, float(n @ KEY))
    fd = max(0.0, float(n @ FILL))
    h = KEY + to_cam
    h /= max(np.linalg.norm(h), 1e-6)
    spec = max(0.0, float(n @ h)) ** 42
    rim = (1.0 - max(0.0, float(n @ to_cam))) ** 2.6
    amb = 0.20
    lit = [min(1.0, base[i] * (amb + 0.92 * kd + 0.26 * fd) + 0.34 * spec
               + 0.40 * rim * rim_col[i]) for i in range(3)]
    return lit


def render(scene: Scene, cam: Camera, *, dark=True, bg_accent=CYAN, ground_z=0.0,
           bloom=0.85, vignette=0.30, paper=False) -> np.ndarray:
    W, H = cam.width, cam.height
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    em_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ec = cairo.Context(em_surf)

    # ---- background ---------------------------------------------------
    # paper: a flat white field, for a banner that has to sit on a white page
    # without reading as a tinted slab pasted onto it.
    if paper and not dark:
        cr.set_source_rgb(1, 1, 1)
        cr.paint()
        vignette = 0.0
    else:
        if dark:
            top, bot = hx("#0B1228"), hx("#070C1C")
        else:
            top, bot = hx("#F4F8FE"), hx("#D6DFEE")
        g = cairo.LinearGradient(0, 0, W * 0.35, H)
        g.add_color_stop_rgb(0, *top)
        g.add_color_stop_rgb(1, *bot)
        cr.set_source(g)
        cr.paint()
        rg = cairo.RadialGradient(W * 0.62, H * 0.16, 10, W * 0.62, H * 0.16, W * 0.78)
        a0 = 0.30 if dark else 0.26
        rg.add_color_stop_rgba(0, *bg_accent, a0)
        rg.add_color_stop_rgba(1, *bg_accent, 0.0)
        cr.set_source(rg)
        cr.paint()

    rim_col = WHITE if dark else bg_accent

    # ---- contact shadows ------------------------------------------------
    sh = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    sc = cairo.Context(sh)
    for q in scene.quads:
        if not q.shadow:
            continue
        flat = q.v.copy()
        if float(np.ptp(flat[:, 2])) > 1e-6:      # vertical face: skip, the top casts
            continue
        flat[:, 2] = ground_z + 0.002
        flat[:, 0] += 0.22 * (q.v[:, 2].mean() - ground_z)
        flat[:, 1] -= 0.16 * (q.v[:, 2].mean() - ground_z)
        pts, _ = cam.project(flat)
        sc.move_to(*pts[0])
        for p in pts[1:]:
            sc.line_to(*p)
        sc.close_path()
        sc.set_source_rgba(0, 0, 0, 0.55 if dark else 0.30)
        sc.fill()
    sh.flush()
    shadow_np = np.ndarray((H, W, 4), dtype=np.uint8, buffer=sh.get_data()).copy()
    shadow_np[..., 3] = cv2.GaussianBlur(shadow_np[..., 3], (0, 0), 11)
    sh2 = cairo.ImageSurface.create_for_data(
        bytearray(shadow_np.tobytes()), cairo.FORMAT_ARGB32, W, H)
    cr.set_source_surface(sh2, 0, 0)
    cr.paint_with_alpha(0.9)

    # ---- collect drawables with a depth key -----------------------------
    items: list[tuple[float, str, object]] = []
    for q in scene.quads:
        c = cam.view(q.v)
        items.append((float(np.mean(-c[:, 2])), "q", q))
    for ln in scene.lines:
        c = cam.view(ln[0])
        items.append((float(np.mean(-c[:, 2])), "l", ln))
    for sp in scene.sprites:
        c = cam.view(sp[0][None, :])
        items.append((float(-c[0, 2]), "s", sp))
    items.sort(key=lambda it: -it[0])              # far to near

    for _, kind, obj in items:
        if kind == "q":
            q: Quad = obj                           # type: ignore[assignment]
            e0, e1, e2 = q.v[1] - q.v[0], q.v[3] - q.v[0], q.v[0]
            n = np.cross(e0, e1)
            ln_ = np.linalg.norm(n)
            if ln_ < 1e-9:
                continue
            n = n / ln_
            to_cam = cam._eye - e2
            to_cam = to_cam / max(np.linalg.norm(to_cam), 1e-9)
            if float(n @ to_cam) < 0:
                n = -n
            col = q.color if (q.unlit or q.emissive >= 1.0) else _shade(n, q.color, to_cam, rim_col)
            if q.emissive > 0:
                col = lerp(col, mul(q.color, 1.9), q.emissive)
            pts, _ = cam.project(q.v)
            cr.move_to(*pts[0])
            for p in pts[1:]:
                cr.line_to(*p)
            cr.close_path()
            cr.set_source_rgba(*col, q.alpha)
            cr.fill_preserve()
            if q.edge:
                cr.set_source_rgba(*mul(q.color, 2.1 if dark else 0.55), q.alpha * q.edge)
                cr.set_line_width(1.0)
                cr.stroke()
            else:
                cr.new_path()
            if q.emissive > 0.25:
                ec.move_to(*pts[0])
                for p in pts[1:]:
                    ec.line_to(*p)
                ec.close_path()
                ec.set_source_rgba(*q.color, q.emissive)
                ec.fill()

        elif kind == "l":
            pts3, color, width, alpha, glow = obj[:5]   # a 6th slot may carry the fit flag
            pts, _ = cam.project(np.asarray(pts3))
            cr.set_line_width(width)
            cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.set_line_join(cairo.LINE_JOIN_ROUND)
            cr.move_to(*pts[0])
            for p in pts[1:]:
                cr.line_to(*p)
            cr.set_source_rgba(*color, alpha)
            cr.stroke()
            if glow > 0:
                ec.set_line_width(width * 1.6)
                ec.set_line_cap(cairo.LINE_CAP_ROUND)
                ec.move_to(*pts[0])
                for p in pts[1:]:
                    ec.line_to(*p)
                ec.set_source_rgba(*color, glow)
                ec.stroke()

        else:
            pos, r, color, glow = obj               # type: ignore[misc]
            p, z = cam.project(pos[None, :])
            p = p[0]
            rr = r * (8.0 / max(z[0], 0.3))
            cr.arc(p[0], p[1], rr, 0, 2 * math.pi)
            cr.set_source_rgba(*mul(color, 1.35), 1.0)
            cr.fill()
            if glow > 0:
                ec.arc(p[0], p[1], rr * 1.5, 0, 2 * math.pi)
                ec.set_source_rgba(*color, glow)
                ec.fill()

    # ---- composite --------------------------------------------------------
    surf.flush()
    em_surf.flush()
    base = np.ndarray((H, W, 4), dtype=np.uint8, buffer=surf.get_data()).copy()
    emi = np.ndarray((H, W, 4), dtype=np.uint8, buffer=em_surf.get_data()).copy()
    img = cv2.cvtColor(base, cv2.COLOR_BGRA2BGR).astype(np.float32)

    if bloom > 0:
        e = cv2.cvtColor(emi, cv2.COLOR_BGRA2BGR).astype(np.float32)
        e *= (emi[..., 3:4].astype(np.float32) / 255.0)
        small = cv2.resize(e, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        blur = cv2.GaussianBlur(small, (0, 0), 7)
        blur2 = cv2.GaussianBlur(small, (0, 0), 18)
        glow = cv2.resize(blur * 0.75 + blur2 * 0.55, (W, H), interpolation=cv2.INTER_LINEAR)
        img = img + glow * bloom

    if vignette > 0:
        yy, xx = np.mgrid[0:H, 0:W]
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.46) / (H / 2)) ** 2)
        v = np.clip(1.0 - vignette * np.clip(d - 0.55, 0, None) / 0.65, 0, 1)[..., None]
        img *= v if dark else (0.55 + 0.45 * v)

    return np.clip(img, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------ text layer


def draw_text(img: np.ndarray, items) -> np.ndarray:
    """Overlay crisp text with cairo. items: (x, y, text, size, rgb, weight, family)."""
    H, W = img.shape[:2]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    for x, y, text, size, col, weight, family in items:
        cr.select_font_face(
            family,
            cairo.FONT_SLANT_NORMAL,
            cairo.FONT_WEIGHT_BOLD if weight >= 600 else cairo.FONT_WEIGHT_NORMAL,
        )
        cr.set_font_size(size)
        cr.move_to(x, y)
        cr.set_source_rgba(*col, 1.0)
        cr.show_text(text)
    surf.flush()
    lay = np.ndarray((H, W, 4), dtype=np.uint8, buffer=surf.get_data()).copy()
    a = lay[..., 3:4].astype(np.float32) / 255.0
    rgb = cv2.cvtColor(lay, cv2.COLOR_BGRA2BGR).astype(np.float32)
    return np.clip(img.astype(np.float32) * (1 - a) + rgb * a, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------- easing


def ease(t: float) -> float:
    return t * t * (3 - 2 * t)


def loop_phase(t: float, offset: float = 0.0) -> float:
    return (t + offset) % 1.0


def pulse(t: float, k: float = 1.0, offset: float = 0.0) -> float:
    """0..1..0, smooth, k cycles per loop."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * (t * k + offset))
