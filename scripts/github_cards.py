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


def frame(w: int, h: int, t: dict, accent: str, title: str, eyebrow: str) -> list[str]:
    """Shared card chrome: ground plane, accent bloom, title block."""
    gid = f"g{abs(hash(title)) % 99999}"
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" font-family="{FONT}">',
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
    # a faint ground lattice, the same motif as the project illustrations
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
    parts.append("</svg>")
    return "\n".join(parts)


def card_stats(d: dict, t: dict, w=460, h=250) -> str:
    p = frame(w, h, t, ACCENT, "Engineering footprint", "github statistics")
    rows = [
        ("Public project repositories", len(d["repositories"])),
        ("Commits authored", d["commits_owner_total"]),
        ("Repositories with CI", f'{d["repos_with_ci"]} of {len(d["repositories"])}'),
        ("Release tags published", d["release_tags"]),
        ("Repositories licensed", f'{d["repos_licensed"]} of {len(d["repositories"])}'),
        ("Languages in use", len(d["languages"])),
    ]
    y = 90
    for label, value in rows:
        p.append(f'<text x="22" y="{y}" font-size="13.5" fill="{t["dim"]}">{esc(label)}</text>')
        p.append(f'<text x="{w-22}" y="{y}" font-size="15" font-weight="700" '
                 f'text-anchor="end" fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>')
        y += 24
    span = ""
    if d["first_commit"]:
        span = f' · since {d["first_commit"]}'
    return foot(p, w, h, t, f'from git history{span} · {d["generated_utc"]}')


def card_languages(d: dict, t: dict, w=460, h=214) -> str:
    p = frame(w, h, t, "#22C55E", "Most used languages", "by bytes of source")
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
    return foot(p, w, h, t,
                f"{kb:,.0f} KB of source · profile repo and generated files excluded")


def card_activity(d: dict, t: dict, w=460, h=250, weeks=35) -> str:
    p = frame(w, h, t, "#0D9488", "Contribution activity", "commits to these repositories")
    today = dt.date.today()
    start = today - dt.timedelta(days=today.weekday()) - dt.timedelta(weeks=weeks - 1)
    counts = {dt.date.fromisoformat(k): v for k, v in d["commits_by_day"].items()}
    window = sorted(v for k, v in counts.items() if k >= start and v)

    # One 56-commit import day would flatten every ordinary day to the palest
    # shade, so the scale tops out at the 90th percentile of active days. The
    # true maximum stays in data/github_cards.json.
    peak = window[int(0.9 * (len(window) - 1))] if window else 1
    peak = max(peak, 3)

    cell, gap = 9.0, 2.6
    x0, y0 = 24.0, 84.0
    active = 0
    for wk in range(weeks):
        for wd in range(7):
            day = start + dt.timedelta(weeks=wk, days=wd)
            if day > today:
                continue
            n = counts.get(day, 0)
            active += 1 if n else 0
            x = x0 + wk * (cell + gap)
            y = y0 + wd * (cell + gap)
            box = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" ')
            if n == 0:
                p.append(box + f'fill="{t["grid"]}"/>')
            else:
                op = 0.32 + 0.68 * min(1.0, n / peak)
                p.append(box + f'fill="#14B8A6" opacity="{op:.2f}"/>')

    y = y0 + 7 * (cell + gap) + 26
    facts = [("Active days", f"{active}"),
             ("Current streak", f'{d["streak_current"]} d'),
             ("Longest streak", f'{d["streak_longest"]} d')]
    for i, (label, value) in enumerate(facts):
        cx = 24 + i * ((w - 48) / 3)
        p.append(f'<text x="{cx}" y="{y}" font-size="10" fill="{t["faint"]}" '
                 f'letter-spacing="0.4">{esc(label.upper())}</text>')
        p.append(f'<text x="{cx}" y="{y+19}" font-size="16" font-weight="700" '
                 f'fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>')
    return foot(p, w, h, t,
                f'last {weeks} weeks · commits authored by {d["owner"]} · public repos only')


def card_activity_months(d: dict, t: dict, w=460, h=262, months=12) -> str:
    """Commits per month.

    The heatmap variant is honest but reads as near-empty, because this work
    lands in concentrated pushes — one day carries 56 commits — rather than a
    daily trickle, and because private and university work is not here. Monthly
    bars show the same commits without implying idleness on the days between.
    """
    p = frame(w, h, t, "#0D9488", "Contribution activity", "commits to these repositories")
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

    x0, y0, base_h = 26.0, 84.0, 86.0
    slot = (w - 52) / months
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
        p.append(f'<text x="{x + bw/2:.1f}" y="{y0 + base_h + 14:.1f}" font-size="8.5" '
                 f'text-anchor="middle" fill="{t["faint"]}" font-family="{MONO}">'
                 f'{k[2:4]}·{k[5:]}</text>')

    yy = y0 + base_h + 40
    facts = [("Commits", f'{d["commits_owner_total"]}'),
             ("Current streak", f'{d["streak_current"]} d'),
             ("Longest streak", f'{d["streak_longest"]} d')]
    for i, (label, value) in enumerate(facts):
        cx = 26 + i * ((w - 52) / 3)
        p.append(f'<text x="{cx}" y="{yy}" font-size="10" fill="{t["faint"]}" '
                 f'letter-spacing="0.4">{esc(label.upper())}</text>')
        p.append(f'<text x="{cx}" y="{yy+19}" font-size="16" font-weight="700" '
                 f'fill="{t["text"]}" font-family="{MONO}">{esc(value)}</text>')
    return foot(p, w, h, t,
                f'last {months} months · authored by {d["owner"]} · public repos only')


CARDS = {"stats": card_stats, "languages": card_languages,
         "activity": card_activity, "activity-months": card_activity_months}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", default=".cache/repos")
    ap.add_argument("--out", default="assets/profile/cards")
    ap.add_argument("--data", default="data/github_cards.json")
    args = ap.parse_args()

    cache = pathlib.Path(args.cache)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    data = collect(cache, dt.date.today())
    pathlib.Path(args.data).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.data).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    for name, fn in CARDS.items():
        for theme, t in THEMES.items():
            suffix = "" if theme == "dark" else "-light"
            path = out / f"{name}{suffix}.svg"
            path.write_text(fn(data, t), encoding="utf-8")
            print(f"  {path}  {path.stat().st_size/1024:.1f} KB")

    excluded = sum(data["commits_other_authors"].values())
    print(f"\n  {data['commits_owner_total']} commits by {OWNER}; "
          f"{excluded} by other authors, excluded")
    print(f"  languages: {', '.join(list(data['languages'])[:8])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
