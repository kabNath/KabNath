#!/usr/bin/env python3
"""Generate the three GitHub activity cards from real repository history.

No third-party card service, and no GitHub API: everything is computed from git
clones of the repositories themselves, so the same command produces the same
cards on a laptop and in CI, and nothing breaks when somebody else's service
goes down or changes its output.

    python3 scripts/github_cards.py --cache .cache/repos --out assets/profile/cards

What is counted, and what is deliberately not:

* Languages are measured in bytes of tracked source at HEAD. Lock files,
  vendored trees, minified bundles, notebooks, data and prose are excluded, and
  so is this profile repository in its entirety — its Python renders
  illustrations and its WebP files are generated output, neither of which is
  evidence of anything.
* Commits are counted only for the identities listed in AUTHORS. Commits made
  by assistants, bots or tooling are excluded and reported separately, so the
  number on the card is the owner's own work.
* Every figure the cards show is written to data/github_cards.json alongside
  them, with the commit each repository was measured at.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict

OWNER = "kabNath"

# The eleven project repositories. The profile repository is deliberately absent:
# see the module docstring.
REPOS = [
    "boussole-assistant-ventes",
    "vidimus",
    "spec-conformance-agentic",
    "gpu-accelerated-ai-ran-phy-lab",
    "cuda-phy-channel-estimation",
    "sionna-link-adaptation-drl",
    "federated-csi-feedback",
    "Camoe",
    "frix-project",
    "Market-regime-engine",
    "AI-Capital",
]

# Commit author emails that belong to the owner. Anything else is counted as
# "other authors" and kept out of the activity card. Add an address here only
# when it is genuinely the owner's.
AUTHORS = {
    "88325095+kabnath@users.noreply.github.com",   # GitHub noreply, account 88325095
    "nooptanio2007@gmail.com",
    "wnathankabore2026@gmail.com",
}

# ---------------------------------------------------------------- language map

EXT_LANG = {
    ".py": "Python",
    ".ts": "TypeScript", ".tsx": "TypeScript",
    ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".cu": "CUDA", ".cuh": "CUDA",
    ".cpp": "C++", ".cc": "C++", ".cxx": "C++", ".hpp": "C++",
    ".c": "C", ".h": "C",
    ".sh": "Shell", ".bash": "Shell",
    ".ps1": "PowerShell",
    ".html": "HTML",
    ".css": "CSS",
    ".sql": "SQL",
    ".m": "MATLAB",
    ".tf": "HCL",
}
NAME_LANG = {"Dockerfile": "Dockerfile", "Makefile": "Makefile"}

# Excluded from the language count. Data, prose and configuration are not
# programming languages; locks, vendored trees and bundles are not authored.
EXCLUDE_DIR = re.compile(
    r"(^|/)(node_modules|vendor|third_party|\.venv|venv|dist|build|site-packages)(/|$)"
)
EXCLUDE_FILE = re.compile(
    r"(\.lock$|-lock\.json$|\.min\.(js|css)$|\.ipynb$|\.onnx$|\.pb$|\.bin$"
    r"|^package-lock\.json$|requirements.*\.lock\.txt$)"
)

# ------------------------------------------------------------------- plumbing


def run(args: list[str], cwd: pathlib.Path | None = None) -> str:
    out = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(f"{' '.join(args[:3])}… failed: {out.stderr.strip()[:200]}")
    return out.stdout


def ensure_clone(cache: pathlib.Path, repo: str) -> pathlib.Path:
    """Clone the repository if it is not cached, otherwise update it."""
    path = cache / repo
    url = f"https://github.com/{OWNER}/{repo}.git"
    if (path / ".git").is_dir():
        try:
            run(["git", "fetch", "--quiet", "--tags", "origin"], cwd=path)
            head = run(["git", "symbolic-ref", "--quiet", "--short", "HEAD"], cwd=path).strip()
            run(["git", "reset", "--quiet", "--hard", f"origin/{head}"], cwd=path)
            return path
        except RuntimeError:
            shutil.rmtree(path, ignore_errors=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    run(["git", "clone", "--quiet", url, str(path)])
    return path


# ------------------------------------------------------------------ measuring


def measure_languages(path: pathlib.Path) -> Counter:
    """Bytes of authored source at HEAD, by language."""
    listing = run(["git", "ls-tree", "-r", "-l", "--full-name", "HEAD"], cwd=path)
    out: Counter = Counter()
    for line in listing.splitlines():
        # <mode> <type> <sha> <size>\t<path>
        head, _, name = line.partition("\t")
        parts = head.split()
        if len(parts) < 4 or parts[1] != "blob" or parts[3] == "-":
            continue
        size = int(parts[3])
        base = name.rsplit("/", 1)[-1]
        if EXCLUDE_DIR.search(name) or EXCLUDE_FILE.search(base):
            continue
        lang = NAME_LANG.get(base) or EXT_LANG.get("." + base.rsplit(".", 1)[-1].lower()
                                                   if "." in base else "")
        if lang:
            out[lang] += size
    return out


def measure_commits(path: pathlib.Path) -> tuple[Counter, Counter, int]:
    """Commits per day for the owner, plus a tally of everyone else."""
    log = run(["git", "log", "--all", "--no-merges", "--format=%ae%x09%cs"], cwd=path)
    mine: Counter = Counter()
    others: Counter = Counter()
    for line in log.splitlines():
        email, _, day = line.partition("\t")
        if email.strip().lower() in AUTHORS:
            mine[day] += 1
        else:
            others[email.strip().lower()] += 1
    return mine, others, sum(mine.values())


def streaks(days: Counter, today: dt.date) -> tuple[int, int, dt.date | None]:
    """Current streak, longest streak, and the busiest day."""
    if not days:
        return 0, 0, None
    present = {dt.date.fromisoformat(d) for d in days}
    longest = run_len = 0
    for d in sorted(present):
        run_len = run_len + 1 if (d - dt.timedelta(days=1)) in present else 1
        longest = max(longest, run_len)
    current = 0
    cursor = today if today in present else today - dt.timedelta(days=1)
    while cursor in present:
        current += 1
        cursor -= dt.timedelta(days=1)
    busiest = max(days, key=lambda d: (days[d], d))
    return current, longest, dt.date.fromisoformat(busiest)


def collect(cache: pathlib.Path, today: dt.date) -> dict:
    langs: Counter = Counter()
    per_day: Counter = Counter()
    other_authors: Counter = Counter()
    repo_rows = []

    for repo in REPOS:
        path = ensure_clone(cache, repo)
        head = run(["git", "rev-parse", "--short", "HEAD"], cwd=path).strip()
        rl = measure_languages(path)
        mine, others, total = measure_commits(path)
        langs.update(rl)
        per_day.update(mine)
        other_authors.update(others)
        tags = [t for t in run(["git", "tag"], cwd=path).split() if t]
        workflows = list((path / ".github" / "workflows").glob("*.y*ml"))
        repo_rows.append({
            "repo": repo, "head": head, "commits_owner": total,
            "tags": tags, "workflows": len(workflows),
            "licensed": any((path / n).exists() for n in ("LICENSE", "LICENSE.md", "LICENCE")),
            "top_language": rl.most_common(1)[0][0] if rl else None,
        })

    first = min(per_day) if per_day else None
    current, longest, busiest = streaks(per_day, today)
    return {
        "generated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "owner": OWNER,
        "repositories": repo_rows,
        "languages": dict(langs.most_common()),
        "commits_by_day": dict(sorted(per_day.items())),
        "commits_owner_total": sum(per_day.values()),
        "commits_other_authors": dict(other_authors.most_common()),
        "first_commit": first,
        "streak_current": current,
        "streak_longest": longest,
        "busiest_day": busiest.isoformat() if busiest else None,
        "busiest_count": max(per_day.values()) if per_day else 0,
        "release_tags": sum(len(r["tags"]) for r in repo_rows),
        "repos_with_ci": sum(1 for r in repo_rows if r["workflows"]),
        "repos_licensed": sum(1 for r in repo_rows if r["licensed"]),
    }


# ------------------------------------------------------------------ rendering

THEMES = {
    "dark": dict(
        bg="#0B1020", panel="#121A2E", grid="#1E2A44", line="#223150",
        text="#E6EDF8", dim="#8CA0C2", faint="#5A6E92", glow=0.5,
    ),
    "light": dict(
        bg="#FFFFFF", panel="#F4F7FC", grid="#E3E9F4", line="#D7DFED",
        text="#16233B", dim="#51607D", faint="#8A99B5", glow=0.22,
    ),
}

LANG_COLOR = {
    "Python": "#3B82F6", "TypeScript": "#6366F1", "JavaScript": "#F59E0B",
    "CUDA": "#22C55E", "C++": "#14B8A6", "C": "#0EA5E9", "Shell": "#A855F7",
    "HTML": "#F97316", "CSS": "#EC4899", "SQL": "#0D9488", "MATLAB": "#EF4444",
    "HCL": "#8B5CF6", "Dockerfile": "#38BDF8", "Makefile": "#94A3B8",
    "PowerShell": "#64D2FF",
}
FONT = ("-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,"
        "'Liberation Sans',sans-serif")
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"
ACCENT = "#4F46E5"


def esc(s: str) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def frame(w: int, h: int, t: dict, accent: str, title: str, eyebrow: str,
          uid: str = "") -> list[str]:
    """One card's chrome, as elements only — no <svg> wrapper.

    Cards are composed into a single SVG, so each returns a fragment that a
    <g transform> can place. Gradient ids are suffixed per card, because two
    cards in one document cannot share an id.
    """
    gid = f"g{uid or abs(hash(title)) % 99999}"
    p = [
        "<defs>",
        f'<linearGradient id="{gid}bg" x1="0" y1="0" x2="0.45" y2="1">'
        f'<stop offset="0" stop-color="{t["panel"]}"/>'
        f'<stop offset="1" stop-color="{t["bg"]}"/></linearGradient>',
        f'<radialGradient id="{gid}gl" cx="0.08" cy="0.04" r="0.9">'
        f'<stop offset="0" stop-color="{accent}" stop-opacity="{t["glow"]}"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>',
        "</defs>",
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#{gid}bg)"/>',
        f'<rect width="{w}" height="{h}" rx="14" fill="url(#{gid}gl)"/>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="13.5" '
        f'fill="none" stroke="{t["line"]}"/>',
    ]
    for i in range(1, 9):
        y = h - 4 - i * i * 1.15
        if y < h * 0.42:
            break
        p.append(f'<line x1="14" y1="{y:.1f}" x2="{w-14}" y2="{y:.1f}" '
                 f'stroke="{t["grid"]}" stroke-width="1" opacity="{0.5 - i*0.05:.2f}"/>')
    p += [
        f'<text x="22" y="30" font-size="10" letter-spacing="1.6" fill="{accent}" '
        f'font-weight="600">{esc(eyebrow.upper())}</text>',
        f'<text x="22" y="52" font-size="18" font-weight="700" '
        f'fill="{t["text"]}">{esc(title)}</text>',
        f'<line x1="22" y1="64" x2="{w-22}" y2="64" stroke="{t["line"]}"/>',
    ]
    return p


def foot(parts: list[str], w: int, h: int, t: dict, note: str) -> str:
    parts.append(f'<text x="22" y="{h-14}" font-size="9.5" fill="{t["faint"]}" '
                 f'font-family="{MONO}">{esc(note)}</text>')
    return "\n".join(parts)


def card_stats(d: dict, t: dict, w=460, h=250, uid="s") -> str:
    p = frame(w, h, t, ACCENT, "Engineering footprint", "github statistics", uid)
    rows = [
        ("Public project repositories", len(d["repositories"])),
        ("Commits authored", d["commits_owner_total"]),
        ("Repositories with CI", f'{d["repos_with_ci"]} of {len(d["repositories"])}'),
        ("Release tags published", d["release_tags"]),
        ("Repositories licensed", f'{d["repos_licensed"]} of {len(d["repositories"])}'),
        ("Languages in use", len(d["languages"])),
    ]
    y = 88
    for label, value in rows:
        p.append(f'<text x="22" y="{y}" font-size="13.5" fill="{t["dim"]}">{esc(label)}</text>')
        p.append(f'<text x="{w-22}" y="{y}" font-size="15" font-weight="700" '
                 f'text-anchor="end" fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>')
        y += 23
    span = f' · since {d["first_commit"]}' if d["first_commit"] else ""
    # No generation timestamp here: it would change the file on every run.
    # data/github_cards.json carries generated_utc for anyone who wants it.
    note = f'git history{span}' if w < 420 else f'from git history{span}'
    return foot(p, w, h, t, note)


def card_languages(d: dict, t: dict, w=460, h=214, uid="l") -> str:
    p = frame(w, h, t, "#22C55E", "Most used languages", "by bytes of source", uid)
    langs = list(d["languages"].items())
    total = sum(v for _, v in langs) or 1
    shown = langs[:6]
    rest = sum(v for _, v in langs[6:])
    if rest:
        shown.append(("Other", rest))

    # stacked bar
    x, bw = 22.0, w - 44
    p.append(f'<rect x="22" y="78" width="{bw}" height="12" rx="6" fill="{t["grid"]}"/>')
    p.append('<g>')
    for name, v in shown:
        seg = bw * v / total
        if seg < 0.6:
            continue
        col = LANG_COLOR.get(name, t["faint"])
        p.append(f'<rect x="{x:.1f}" y="78" width="{seg:.1f}" height="12" fill="{col}"/>')
        x += seg
    p.append('</g>')
    p.append(f'<rect x="22" y="78" width="{bw}" height="12" rx="6" fill="none" '
             f'stroke="{t["bg"]}" stroke-width="2"/>')

    # legend, two columns
    for i, (name, v) in enumerate(shown):
        cx = 24 + (i % 2) * (bw / 2 + 4)
        cy = 116 + (i // 2) * 22
        col = LANG_COLOR.get(name, t["faint"])
        pct = 100.0 * v / total
        p.append(f'<circle cx="{cx+4}" cy="{cy-4}" r="4.5" fill="{col}"/>')
        p.append(f'<text x="{cx+16}" y="{cy}" font-size="13" fill="{t["text"]}">{esc(name)}</text>')
        p.append(f'<text x="{cx + bw/2 - 10}" y="{cy}" font-size="12.5" text-anchor="end" '
                 f'fill="{t["dim"]}" font-family="{MONO}">{pct:.1f}%</text>')
    kb = total / 1024
    note = (f"{kb:,.0f} KB · profile repo excluded" if w < 420 else
            f"{kb:,.0f} KB of source · profile repo and generated files excluded")
    return foot(p, w, h, t, note)


def card_activity_months(d: dict, t: dict, w=460, h=262, months=12, uid="m") -> str:
    """Commits per month.

    The heatmap variant is honest but reads as near-empty, because this work
    lands in concentrated pushes — one day carries 56 commits — rather than a
    daily trickle, and because private and university work is not here. Monthly
    bars show the same commits without implying idleness on the days between.
    """
    p = frame(w, h, t, "#0D9488", "Contribution activity", "commits to these repositories", uid)
    today = dt.date.today()
    buckets: Counter = Counter()
    for k, v in d["commits_by_day"].items():
        buckets[k[:7]] += v
    keys = []
    y_, m_ = today.year, today.month
    for _ in range(months):
        keys.append(f"{y_:04d}-{m_:02d}")
        m_ -= 1
        if m_ == 0:
            m_, y_ = 12, y_ - 1
    keys.reverse()
    peak = max([buckets.get(k, 0) for k in keys] or [1]) or 1

    # On a wide card the three facts sit in a right-hand column, so the bars keep
    # a sensible aspect instead of being stretched across the whole width.
    wide = w > 600
    facts_w = 190 if wide else 0
    plot_w = w - 52 - facts_w
    x0, y0, base_h = 26.0, 84.0, (110.0 if wide else 86.0)
    slot = plot_w / months
    bw = min(22.0, slot - 7)
    for i, k in enumerate(keys):
        n = buckets.get(k, 0)
        bh = max(2.0, base_h * n / peak) if n else 2.0
        x = x0 + i * slot + (slot - bw) / 2
        y = y0 + base_h - bh
        col = "#14B8A6" if n else t["grid"]
        p.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" '
                 f'fill="{col}" opacity="{0.55 + 0.45 * (n / peak):.2f}"/>')
        if n:
            p.append(f'<text x="{x + bw/2:.1f}" y="{y - 5:.1f}" font-size="9" '
                     f'text-anchor="middle" fill="{t["dim"]}" font-family="{MONO}">{n}</text>')
        tick = f'{k[2:4]}·{k[5:]}' if slot > 34 else k[5:]
        p.append(f'<text x="{x + bw/2:.1f}" y="{y0 + base_h + 14:.1f}" font-size="8.5" '
                 f'text-anchor="middle" fill="{t["faint"]}" font-family="{MONO}">'
                 f'{tick}</text>')

    narrow = w < 420
    facts = [("Commits", f'{d["commits_owner_total"]}'),
             ("Current" if narrow else "Current streak", f'{d["streak_current"]} d'),
             ("Longest" if narrow else "Longest streak", f'{d["streak_longest"]} d')]
    if wide:
        fx = w - facts_w - 4
        p.append(f'<line x1="{fx - 18}" y1="80" x2="{fx - 18}" y2="{h - 34}" '
                 f'stroke="{t["line"]}"/>')
        for i, (label, value) in enumerate(facts):
            fy = 104 + i * 54
            p.append(f'<text x="{fx}" y="{fy}" font-size="10" fill="{t["faint"]}" '
                     f'letter-spacing="0.4">{esc(label.upper())}</text>')
            p.append(f'<text x="{fx}" y="{fy+24}" font-size="20" font-weight="700" '
                     f'fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>')
    else:
        yy = y0 + base_h + 40
        for i, (label, value) in enumerate(facts):
            cx = 26 + i * ((w - 52) / 3)
            p.append(f'<text x="{cx}" y="{yy}" font-size="10" fill="{t["faint"]}" '
                     f'letter-spacing="0.4">{esc(label.upper())}</text>')
            p.append(f'<text x="{cx}" y="{yy+19}" font-size="16" font-weight="700" '
                     f'fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>')
    note = (f'last {months} months · {d["owner"]}' if narrow else
            f'last {months} months · authored by {d["owner"]} · public repos only')
    return foot(p, w, h, t, note)




# --------------------------------------------------------------- compositions
#
# The three cards ship as one image, not three. A <picture> can swap which file
# a browser fetches, but it cannot turn a two-column HTML table into one column,
# so the layout has to live inside the SVG: a 2 + 1 arrangement for a desktop
# column, the same three cards stacked for a phone. <picture> then picks the
# composition by viewport width and by theme.

GAP = 12
FOOT_H = 30


def _provenance(d: dict) -> str:
    """One line saying what the cards count.

    The range ends at the last counted commit rather than at today, so the
    rendered files are a pure function of the measured data. That is what lets
    the refresh workflow decide "did anything change?" with a plain diff, and
    keeps it from committing a new timestamp every week for nothing.
    """
    first = d["first_commit"] or "?"
    last = max(d["commits_by_day"]) if d["commits_by_day"] else "?"
    return (f'{len(d["repositories"])} public repositories · commits authored by '
            f'{d["owner"]} · {first} to {last} · '
            f'assistant and tooling commits excluded')


def _svg(w: int, h: int, t: dict, body: str, title: str, desc: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" font-family="{FONT}" role="img" '
        f'aria-labelledby="ttl dsc">\n'
        f'<title id="ttl">{esc(title)}</title>\n'
        f'<desc id="dsc">{esc(desc)}</desc>\n'
        f'<rect width="{w}" height="{h}" fill="none"/>\n'
        f'{body}\n</svg>\n'
    )


def compose_desktop(d: dict, t: dict, w: int = 860) -> str:
    """Two cards side by side, one wide card beneath."""
    col = (w - GAP) // 2
    top_h, act_h = 250, 262
    parts = [
        f'<g transform="translate(0,0)">{card_stats(d, t, col, top_h, "a")}</g>',
        f'<g transform="translate({col + GAP},0)">'
        f'{card_languages(d, t, col, top_h, "b")}</g>',
        f'<g transform="translate(0,{top_h + GAP})">'
        f'{card_activity_months(d, t, w, act_h, uid="c")}</g>',
    ]
    h = top_h + GAP + act_h + FOOT_H
    parts.append(f'<text x="2" y="{h - 10}" font-size="10" fill="{t["faint"]}" '
                 f'font-family="{MONO}">{esc(_provenance(d))}</text>')
    return _svg(w, h, t, "\n".join(parts), "GitHub activity",
                _alt(d))


def compose_mobile(d: dict, t: dict, w: int = 330) -> str:
    """The same three cards, stacked, drawn for a narrow column."""
    stack = ((card_stats, "a", 262), (card_languages, "b", 248),
             (card_activity_months, "c", 268))
    y, parts = 0, []
    for fn, uid, hh in stack:
        parts.append(f'<g transform="translate(0,{y})">{fn(d, t, w, hh, uid=uid)}</g>')
        y += hh + GAP
    lines = _provenance(d).split(" · ")
    for n, line in enumerate(lines):
        parts.append(f'<text x="2" y="{y + 2 + n * 12}" font-size="9" '
                     f'fill="{t["faint"]}" font-family="{MONO}">{esc(line)}</text>')
    h = y + 2 + len(lines) * 12
    return _svg(w, h, t, "\n".join(parts), "GitHub activity", _alt(d))


def _alt(d: dict) -> str:
    langs = ", ".join(f"{k} {100*v/max(1,sum(d['languages'].values())):.1f}%"
                      for k, v in list(d["languages"].items())[:4])
    months = ", ".join(
        f"{k[2:]} {v}" for k, v in sorted(
            {m: sum(v for day, v in d["commits_by_day"].items() if day[:7] == m)
             for m in {day[:7] for day in d["commits_by_day"]}}.items())[-6:])
    return (
        f'Three cards generated from the git history of {len(d["repositories"])} public '
        f'repositories. Engineering footprint: {len(d["repositories"])} repositories, '
        f'{d["commits_owner_total"]} commits authored by {d["owner"]}, '
        f'{d["repos_with_ci"]} with CI, {d["release_tags"]} release tags, '
        f'{d["repos_licensed"]} licensed, {len(d["languages"])} languages. '
        f'Most used languages by bytes of source: {langs}. '
        f'Commits per month, most recent six: {months}. '
        f'Current streak {d["streak_current"]} days, longest {d["streak_longest"]}. '
        f'Counted from {d["first_commit"]}; assistant and tooling commits excluded; '
        f'this profile repository excluded from language bytes.'
    )



# ------------------------------------------------------------- README syncing
#
# The cards are not the only place these numbers appear: the image's alt text
# and the plain-text summary under it carry them too, and a refresh that moved
# the SVGs without moving those would leave the page contradicting itself. Both
# live between markers so this script owns them.

BEGIN = "<!-- github-cards:begin -->"
END = "<!-- github-cards:end -->"
CARD_DIR = "assets/profile/cards"


def readme_block(d: dict) -> str:
    alt = _alt(d).replace('"', "&quot;")
    langs = list(d["languages"].items())
    total = sum(v for _, v in langs) or 1
    top = ", ".join(f"{k} {100*v/total:.1f}%" for k, v in langs[:4])
    n = len(d["repositories"])
    return "\n".join([
        BEGIN,
        "<picture>",
        f'<source media="(max-width: 500px) and (prefers-color-scheme: dark)" '
        f'srcset="{CARD_DIR}/activity-cards-mobile.svg">',
        f'<source media="(max-width: 500px)" '
        f'srcset="{CARD_DIR}/activity-cards-mobile-light.svg">',
        f'<source media="(prefers-color-scheme: dark)" '
        f'srcset="{CARD_DIR}/activity-cards.svg">',
        f'<img src="{CARD_DIR}/activity-cards-light.svg" width="100%" alt="{alt}">',
        "</picture>",
        "",
        f'**Without the image:** {n} public project repositories · '
        f'{d["commits_owner_total"]} commits authored · {d["repos_with_ci"]} of {n} '
        f'with CI · {d["release_tags"]} release tags · {d["repos_licensed"]} of {n} '
        f'licensed · {len(d["languages"])} languages, led by {top} · current streak '
        f'{d["streak_current"]} days, longest {d["streak_longest"]}. Counted from '
        f'{d["first_commit"]}; {sum(d["commits_other_authors"].values())} commits by '
        f'assistants and tooling excluded.',
        END,
    ])


def sync_readme(d: dict, path: pathlib.Path) -> bool:
    """Rewrite the generated block in README.md. True if the file changed."""
    text = path.read_text(encoding="utf-8")
    if BEGIN not in text or END not in text:
        raise SystemExit(f"{path}: markers {BEGIN} / {END} not found")
    before = text[: text.index(BEGIN)]
    after = text[text.index(END) + len(END):]
    new = before + readme_block(d) + after
    if new == text:
        return False
    path.write_text(new, encoding="utf-8")
    return True


def validate(out: pathlib.Path, data_path: pathlib.Path, d: dict) -> None:
    """Refuse to hand anything to git that is not a usable file.

    A workflow that commits whatever the renderer produced will eventually commit
    an empty or truncated SVG, and the profile will show a broken image until
    somebody notices.
    """
    import xml.etree.ElementTree as ET

    expected = {"activity-cards.svg", "activity-cards-light.svg",
                "activity-cards-mobile.svg", "activity-cards-mobile-light.svg"}
    found = {p.name for p in out.glob("*.svg")}
    if missing := expected - found:
        raise SystemExit(f"missing generated cards: {sorted(missing)}")
    if extra := found - expected:
        raise SystemExit(f"unexpected files in {out}: {sorted(extra)}")

    for name in sorted(expected):
        path = out / name
        size = path.stat().st_size
        if size < 2048:
            raise SystemExit(f"{name}: {size} bytes, too small to be a real card")
        root = ET.parse(path).getroot()            # raises on malformed XML
        w, h = root.get("width"), root.get("height")
        if not w or not h or int(w) < 100 or int(h) < 100:
            raise SystemExit(f"{name}: implausible canvas {w}x{h}")
        if not root.findtext("{http://www.w3.org/2000/svg}desc"):
            raise SystemExit(f"{name}: no <desc>, the card would be inaccessible")

    loaded = json.loads(data_path.read_text(encoding="utf-8"))
    for key in ("repositories", "languages", "commits_by_day", "commits_owner_total"):
        if not loaded.get(key):
            raise SystemExit(f"{data_path}: {key} is empty")
    if loaded["commits_owner_total"] != d["commits_owner_total"]:
        raise SystemExit("written data disagrees with what was measured")
    print(f"  validated 4 cards and {data_path}")


COMPOSITIONS = {"activity-cards": compose_desktop,
                "activity-cards-mobile": compose_mobile}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", default=".cache/repos")
    ap.add_argument("--out", default="assets/profile/cards")
    ap.add_argument("--data", default="data/github_cards.json")
    ap.add_argument("--readme", default="README.md")
    args = ap.parse_args()

    cache = pathlib.Path(args.cache)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    data = collect(cache, dt.date.today())
    pathlib.Path(args.data).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.data).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    for name, fn in COMPOSITIONS.items():
        for theme, t in THEMES.items():
            suffix = "" if theme == "dark" else "-light"
            path = out / f"{name}{suffix}.svg"
            path.write_text(fn(data, t), encoding="utf-8")
            print(f"  {path}  {path.stat().st_size/1024:.1f} KB")

    validate(out, pathlib.Path(args.data), data)

    if sync_readme(data, pathlib.Path(args.readme)):
        print(f"  {args.readme} block updated")
    else:
        print(f"  {args.readme} already current")

    excluded = sum(data["commits_other_authors"].values())
    print(f"\n  {data['commits_owner_total']} commits by {OWNER}; "
          f"{excluded} by other authors, excluded")
    print(f"  languages: {', '.join(list(data['languages'])[:8])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
