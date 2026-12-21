#!/usr/bin/env python3
"""Draw the GitHub activity cards from data/github_stats.json.

Four groups — stats, languages, calendar, streak — composed into one SVG per
layout, because a <picture> can choose which file loads but cannot turn a
two-column grid into one column. Four files in all: desktop and mobile, each
light and dark.

    python3 scripts/stats_cards.py --data data/github_stats.json \\
        --out assets/profile/cards --readme README.md

Every figure comes from data/github_stats.json, which `github_stats.py` writes
from GitHub's own API. Nothing here computes a statistic; it only draws one.
A twelve-month window throughout, so no figure is reported twice under two
names. Counters that are zero are omitted rather than shown as zero, and the
footer says which.

Animation is CSS inside the SVG. An SVG loaded through <img> runs declarative
animation but no script, which is exactly the budget this needs: the bars grow
once, the rows rise once, the calendar washes in column by column. Nothing
loops, because a profile page is read, not watched.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys

FONT = ("-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,"
        "'Liberation Sans',sans-serif")
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

THEMES = {
    "dark": dict(bg="#0B1020", panel="#121A2E", grid="#1E2A44", line="#223150",
                 text="#E6EDF8", dim="#8CA0C2", faint="#5A6E92", glow=0.5,
                 cal=("#16304A", "#1E7F6B", "#2BB89A", "#5BE3C0")),
    "light": dict(bg="#FFFFFF", panel="#F4F7FC", grid="#E3E9F4", line="#D7DFED",
                  text="#16233B", dim="#51607D", faint="#8A99B5", glow=0.22,
                  cal=("#E6EDF6", "#9BE0CE", "#43C1A3", "#15806A")),
}

INDIGO, GREEN, TEAL, AMBER = "#4F46E5", "#22C55E", "#0D9488", "#D97706"
GAP, FOOT_H = 12, 30

CSS = """
<style>
  .fx { animation: rise .5s cubic-bezier(.2,.7,.3,1) both; }
  .bar { transform-origin: left center; animation: grow .9s cubic-bezier(.2,.8,.2,1) both; }
  .cal { animation: wash .45s ease-out both; }
  @keyframes rise { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; } }
  @keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
  @keyframes wash { from { opacity: 0; } to { opacity: 1; } }
  @media (prefers-reduced-motion: reduce) {
    .fx, .bar, .cal { animation: none; opacity: 1; transform: none; }
  }
</style>
"""


def esc(s) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def frame(w, h, t, accent, title, eyebrow, uid) -> list[str]:
    g = f"g{uid}"
    p = [
        "<defs>",
        f'<linearGradient id="{g}bg" x1="0" y1="0" x2="0.45" y2="1">'
        f'<stop offset="0" stop-color="{t["panel"]}"/>'
        f'<stop offset="1" stop-color="{t["bg"]}"/></linearGradient>',
        f'<radialGradient id="{g}gl" cx="0.08" cy="0.04" r="0.9">'
        f'<stop offset="0" stop-color="{accent}" stop-opacity="{t["glow"]}"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>',
        "</defs>",
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#{g}bg)"/>',
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#{g}gl)"/>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="13.5" '
        f'fill="none" stroke="{t["line"]}"/>',
        f'<text x="22" y="30" font-size="10" letter-spacing="1.6" fill="{accent}" '
        f'font-weight="600">{esc(eyebrow.upper())}</text>',
        f'<text x="22" y="52" font-size="18" font-weight="700" '
        f'fill="{t["text"]}">{esc(title)}</text>',
        f'<line x1="22" y1="64" x2="{w-22}" y2="64" stroke="{t["line"]}"/>',
    ]
    return p


def foot(parts, w, h, t, note) -> str:
    parts.append(f'<text x="22" y="{h-14}" font-size="9.5" fill="{t["faint"]}" '
                 f'font-family="{MONO}">{esc(note)}</text>')
    return "\n".join(parts)


# ------------------------------------------------------------------- the cards


def card_stats(d, t, w, h, uid) -> str:
    """Only the counters that have something in them."""
    ly = d["last_year"]
    rows = [("Contributions", ly["contributions"]),
            ("Commits", ly["commits"]),
            ("Pull requests", ly["prs"]),
            ("Repositories contributed to", ly["repos_contributed"]),
            ("Stars earned", d["stars_earned"])]
    if ly.get("private_withheld"):
        rows.insert(1, ("of which private", ly["private_withheld"]))
    omitted = [n for n, k in (("issues", "issues"), ("reviews", "reviews")) if not ly[k]]

    p = frame(w, h, t, INDIGO, "GitHub stats", "last 12 months", uid)
    y = 90
    for i, (label, value) in enumerate(rows):
        p.append(f'<g class="fx" style="animation-delay:{i*70}ms">'
                 f'<text x="22" y="{y}" font-size="13" fill="{t["dim"]}">{esc(label)}</text>'
                 f'<text x="{w-22}" y="{y}" font-size="16" font-weight="700" '
                 f'text-anchor="end" fill="{t["text"]}" font-family="{MONO}">{value}</text></g>')
        y += 26
    if w < 420:
        note = f'{ly["window_from"]} to {ly["window_to"]}'
    else:
        note = f'{ly["window_from"]} to {ly["window_to"]}'
        if omitted:
            note += f' · {" and ".join(omitted)} omitted at zero'
    return foot(p, w, h, t, note)


def card_languages(d, t, w, h, uid) -> str:
    langs = list(d["languages"].items())
    colors = d["language_colors"]
    total = sum(v for _, v in langs) or 1
    keep = 6 if w > 420 else 4
    shown = langs[:keep]
    rest = sum(v for _, v in langs[keep:])
    if rest:
        shown.append(("Other", rest))

    p = frame(w, h, t, GREEN, "Most used languages", "github linguist", uid)
    bw, x = w - 44, 22.0
    p.append(f'<rect x="22" y="78" width="{bw}" height="12" rx="6" fill="{t["grid"]}"/>')
    for i, (name, v) in enumerate(shown):
        seg = bw * v / total
        if seg < 0.6:
            continue
        col = colors.get(name) or t["faint"]
        p.append(f'<rect class="bar" style="animation-delay:{i*60}ms" '
                 f'x="{x:.1f}" y="78" width="{seg:.1f}" height="12" fill="{col}"/>')
        x += seg
    p.append(f'<rect x="22" y="78" width="{bw}" height="12" rx="6" fill="none" '
             f'stroke="{t["bg"]}" stroke-width="2"/>')

    cols = 2 if w > 420 else 1
    for i, (name, v) in enumerate(shown):
        cx = 24 + (i % cols) * (bw / cols + 4)
        cy = 116 + (i // cols) * 22
        col = colors.get(name) or t["faint"]
        p.append(f'<g class="fx" style="animation-delay:{140+i*50}ms">'
                 f'<circle cx="{cx+4}" cy="{cy-4}" r="4.5" fill="{col}"/>'
                 f'<text x="{cx+16}" y="{cy}" font-size="12.5" fill="{t["text"]}">{esc(name)}</text>'
                 f'<text x="{cx + bw/cols - 10}" y="{cy}" font-size="12" text-anchor="end" '
                 f'fill="{t["dim"]}" font-family="{MONO}">{100*v/total:.1f}%</text></g>')
    return foot(p, w, h, t,
                f'{total/1024/1024:.1f} MB across {d["public_repos"]} public repositories')


def card_calendar(d, t, w, h, uid, weeks=53) -> str:
    cal = {dt.date.fromisoformat(k): v for k, v in d["calendar"].items()}
    last = max(cal)
    start = last - dt.timedelta(days=last.weekday()) - dt.timedelta(weeks=weeks - 1)
    peak = max(cal.values()) or 1
    steps = t["cal"]

    p = frame(w, h, t, TEAL, "Contribution calendar", "github contributions", uid)
    avail = w - 48
    pitch = avail / weeks
    cell = max(4.0, pitch - 2.4)
    x0, y0 = 24.0, 84.0
    shown_total = 0
    month_at = {}
    for wk in range(weeks):
        col = []
        for wd in range(7):
            day = start + dt.timedelta(weeks=wk, days=wd)
            if day not in cal:
                continue
            n = cal[day]
            shown_total += n
            if n == 0:
                fill = steps[0]
            else:
                fill = steps[1] if n <= max(1, peak * .15) else (
                    steps[2] if n <= max(2, peak * .5) else steps[3])
            col.append(f'<rect x="{x0 + wk*pitch:.1f}" y="{y0 + wd*(cell+2.4):.1f}" '
                       f'width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{fill}"/>')
            if day.day <= 7 and wd == 0:
                month_at[wk] = day.strftime("%b")
        if col:
            p.append(f'<g class="cal" style="animation-delay:{wk*9}ms">{"".join(col)}</g>')

    ly = y0 + 7 * (cell + 2.4) + 13
    every = 1 if weeks <= 30 else 2
    for i, (wk, name) in enumerate(sorted(month_at.items())):
        if i % every:
            continue
        p.append(f'<text x="{x0 + wk*pitch:.1f}" y="{ly:.1f}" font-size="9" '
                 f'fill="{t["faint"]}" font-family="{MONO}">{name}</text>')

    # The legend shares the footnote line at the right, where nothing else is;
    # on the month line it would land on top of the autumn labels.
    fy = h - 14
    legend_x = w - 132
    if w < 420:
        return foot(p, w, h, t,
                    f'{shown_total} contributions · last {weeks} weeks')
    p.append(f'<text x="{legend_x - 26}" y="{fy}" font-size="9" fill="{t["faint"]}" '
             f'font-family="{MONO}">less</text>')
    for i, c in enumerate(steps):
        p.append(f'<rect x="{legend_x + i*13}" y="{fy-8}" width="9" height="9" rx="2" fill="{c}"/>')
    p.append(f'<text x="{legend_x + 4*13 + 4}" y="{fy}" font-size="9" fill="{t["faint"]}" '
             f'font-family="{MONO}">more</text>')

    span = f'{weeks} weeks' if weeks < 53 else '12 months'
    return foot(p, w, h, t, f'{shown_total} contributions over the last {span}')


def card_streak(d, t, w, h, uid) -> str:
    """Secondary by design: a strip, not a hero."""
    s = d["streak"]
    p = frame(w, h, t, AMBER, "Contribution streak", "derived from the calendar", uid)
    wide = w > 420
    items = [("Current", f'{s["current"]} d', ""),
             ("Longest", f'{s["longest"]} d',
              f'{s["longest_from"]} → {s["longest_to"]}' if s["longest_from"] else "")]
    for i, (label, value, sub) in enumerate(items):
        cx = 24 + i * ((w - 48) / 2)
        p.append(f'<g class="fx" style="animation-delay:{i*90}ms">'
                 f'<text x="{cx}" y="92" font-size="10" fill="{t["faint"]}" '
                 f'letter-spacing="0.4">{esc(label.upper())}</text>'
                 f'<text x="{cx}" y="116" font-size="19" font-weight="700" '
                 f'fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>'
                 + (f'<text x="{cx + (74 if wide else 0)}" y="{116 if wide else 134}" '
                    f'font-size="10" fill="{t["dim"]}" font-family="{MONO}">{esc(sub)}</text>'
                    if sub else "") + "</g>")
    note = ("consecutive days · not a GitHub counter" if w < 420 else
            "consecutive days with a contribution · not a GitHub counter")
    return foot(p, w, h, t, note)


# ------------------------------------------------------------------ composing


def _provenance(d) -> str:
    ly = d["last_year"]
    bits = [f'GitHub API · {ly["window_from"]} to {ly["window_to"]}',
            f'account since {d["account_created"]}']
    if d.get("stale"):
        bits.append(f'API unavailable, figures verified {d["fetched_utc"]}')
    else:
        bits.append(f'refreshed {d["fetched_utc"]}')
    return " · ".join(bits)


def _alt(d) -> str:
    ly, s = d["last_year"], d["streak"]
    langs = list(d["languages"].items())
    tot = sum(v for _, v in langs) or 1
    top = ", ".join(f"{k} {100*v/tot:.1f}%" for k, v in langs[:4])
    active = sum(1 for v in d["calendar"].values() if v)
    return (
        f'GitHub activity for {d["login"]}, from GitHub\'s own API, covering '
        f'{ly["window_from"]} to {ly["window_to"]}. '
        f'{ly["contributions"]} contributions, {ly["commits"]} commits, {ly["prs"]} '
        f'pull requests, {ly["repos_contributed"]} repositories contributed to, '
        f'{d["stars_earned"]} star earned. Issues and pull request reviews are zero and '
        f'are not shown. Most used languages by GitHub Linguist: {top}. '
        f'Contribution calendar: {active} active days of {len(d["calendar"])}. '
        f'Streak computed from that calendar, not a GitHub counter: current '
        f'{s["current"]} days, longest {s["longest"]}.'
    )


def _svg(w, h, t, body, desc) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" font-family="{FONT}" role="img" '
            f'aria-labelledby="t d">\n<title id="t">GitHub activity</title>\n'
            f'<desc id="d">{esc(desc)}</desc>\n{CSS}\n{body}\n</svg>\n')


def compose_desktop(d, t, w=860) -> str:
    col = (w - GAP) // 2
    top, cal_h, st_h = 236, 242, 148
    y = 0
    parts = [f'<g transform="translate(0,0)">{card_stats(d, t, col, top, "a")}</g>',
             f'<g transform="translate({col+GAP},0)">{card_languages(d, t, col, top, "b")}</g>']
    y = top + GAP
    parts.append(f'<g transform="translate(0,{y})">{card_calendar(d, t, w, cal_h, "c")}</g>')
    y += cal_h + GAP
    parts.append(f'<g transform="translate(0,{y})">{card_streak(d, t, w, st_h, "e")}</g>')
    y += st_h
    parts.append(f'<text x="2" y="{y+20}" font-size="10" fill="{t["faint"]}" '
                 f'font-family="{MONO}">{esc(_provenance(d))}</text>')
    return _svg(w, y + FOOT_H, t, "\n".join(parts), _alt(d))


def compose_mobile(d, t, w=330) -> str:
    y, parts = 0, []
    for fn, uid, hh, kw in ((card_stats, "a", 236, {}),
                            (card_languages, "b", 238, {}),
                            (card_calendar, "c", 212, {"weeks": 26}),
                            (card_streak, "e", 166, {})):
        parts.append(f'<g transform="translate(0,{y})">{fn(d, t, w, hh, uid, **kw)}</g>')
        y += hh + GAP
    lines = _provenance(d).split(" · ")
    for i, line in enumerate(lines):
        parts.append(f'<text x="2" y="{y + 2 + i*12}" font-size="9" fill="{t["faint"]}" '
                     f'font-family="{MONO}">{esc(line)}</text>')
    return _svg(w, y + 2 + len(lines) * 12, t, "\n".join(parts), _alt(d))


LAYOUTS = {"github-activity": compose_desktop, "github-activity-mobile": compose_mobile}

BEGIN, END = "<!-- github-stats:begin -->", "<!-- github-stats:end -->"
CARD_DIR = "assets/profile/cards"


def readme_block(d) -> str:
    ly, s = d["last_year"], d["streak"]
    langs = list(d["languages"].items())
    tot = sum(v for _, v in langs) or 1
    top = ", ".join(f"{k} {100*v/tot:.1f}%" for k, v in langs[:3])
    return "\n".join([
        BEGIN,
        "<picture>",
        f'<source media="(max-width: 500px) and (prefers-color-scheme: dark)" '
        f'srcset="{CARD_DIR}/github-activity-mobile.svg">',
        f'<source media="(max-width: 500px)" srcset="{CARD_DIR}/github-activity-mobile-light.svg">',
        f'<source media="(prefers-color-scheme: dark)" srcset="{CARD_DIR}/github-activity.svg">',
        f'<img src="{CARD_DIR}/github-activity-light.svg" width="100%" '
        f'alt="{_alt(d).replace(chr(34), "&quot;")}">',
        "</picture>",
        "",
        f'<sub>{ly["contributions"]} contributions · {ly["commits"]} commits · '
        f'{ly["prs"]} pull requests · {ly["repos_contributed"]} repositories · '
        f'{top} · streak {s["current"]}/{s["longest"]} days · '
        f'{ly["window_from"]} to {ly["window_to"]}</sub>',
        END,
    ])


def sync_readme(d, path: pathlib.Path) -> bool:
    text = path.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        raise SystemExit(f"{path}: markers {BEGIN} / {END} not found")
    new = text[:text.index(BEGIN)] + readme_block(d) + text[text.index(END) + len(END):]
    if new == text:
        return False
    path.write_text(new, encoding="utf-8")
    return True


def validate(out: pathlib.Path) -> None:
    import xml.etree.ElementTree as ET
    expected = {f"{n}{s}.svg" for n in LAYOUTS for s in ("", "-light")}
    found = {p.name for p in out.glob("github-activity*.svg")}
    if missing := expected - found:
        raise SystemExit(f"missing: {sorted(missing)}")
    for name in sorted(expected):
        p = out / name
        if p.stat().st_size < 2048:
            raise SystemExit(f"{name}: {p.stat().st_size} bytes, too small")
        root = ET.parse(p).getroot()
        if not root.findtext("{http://www.w3.org/2000/svg}desc"):
            raise SystemExit(f"{name}: no <desc>")
    print(f"  validated {len(expected)} compositions")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="data/github_stats.json")
    ap.add_argument("--out", default="assets/profile/cards")
    ap.add_argument("--readme", default="README.md")
    a = ap.parse_args()

    d = json.loads(pathlib.Path(a.data).read_text(encoding="utf-8"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in LAYOUTS.items():
        for theme, t in THEMES.items():
            p = out / f"{name}{'' if theme == 'dark' else '-light'}.svg"
            p.write_text(fn(d, t), encoding="utf-8")
            print(f"  {p}  {p.stat().st_size/1024:.1f} KB")
    validate(out)
    print(f"  README {'updated' if sync_readme(d, pathlib.Path(a.readme)) else 'already current'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
