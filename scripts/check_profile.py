#!/usr/bin/env python3
"""Non-destructive checks on the profile README and its assets.

Reads only. Verifies that:

* every relative link and image path resolves on disk, case-sensitively;
* every image referenced actually exists, decodes, and reports its real pixels and bytes;
* the media budget is within the stated ceiling;
* no placeholder text survived;
* every in-page anchor has a matching heading;
* external URLs respond — those that this environment can reach. Hosts the sandbox
  blocks are reported as ``unreachable here`` and are never claimed as verified.

Usage:  python scripts/check_profile.py [--net] [--root .]
Exit status is non-zero if any hard check fails.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import urllib.error
import urllib.request

# Case-sensitive markers: these are conventionally shouted, and lower-case "placeholder"
# is legitimate prose ("nothing is a placeholder").
PLACEHOLDERS_CS = ("TODO", "TBD", "FIXME", "PLACEHOLDER", "XXX", "<!-- fill")
PLACEHOLDERS_CI = ("lorem ipsum", "coming soon", "example.com")

# One theme, one motion preference: a browser fetches a single <source> per <picture>,
# so the budget is the heaviest single combination, not everything on disk.
MEDIA_BUDGET_KB = 2600
HERO_MAX_KB = 400
COVER_MAX_KB = 420


def slugify(heading: str) -> str:
    s = heading.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    return re.sub(r"\s+", "-", s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--net", action="store_true", help="also probe external URLs")
    args = ap.parse_args()
    root = os.path.abspath(args.root)
    readme = os.path.join(root, "README.md")

    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []

    if not os.path.isfile(readme):
        print("README.md not found")
        return 2
    text = open(readme, encoding="utf-8").read()

    # ---------------------------------------------------------------- links
    md_links = re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", text)
    html_src = re.findall(r'(?:src|srcset|href)="([^"]+)"', text)
    targets = md_links + html_src

    local = [t for t in targets if not t.startswith(("http://", "https://", "mailto:", "#"))]
    for t in sorted(set(local)):
        p = os.path.join(root, t)
        if not os.path.exists(p):
            errors.append(f"missing local path: {t}")
            continue
        # case-sensitive check: the path must appear verbatim in its parent listing
        parent, name = os.path.split(p)
        if name and name not in os.listdir(parent):
            errors.append(f"case mismatch on disk: {t}")

    # -------------------------------------------------------------- anchors
    headings = re.findall(r"^#{1,6}\s+(.*)$", text, flags=re.M)
    slugs = {slugify(re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h)) for h in headings}
    for t in targets:
        if t.startswith("#") and t[1:] not in slugs:
            errors.append(f"anchor has no matching heading: {t}")

    # --------------------------------------------------------------- images
    try:
        from PIL import Image
    except ImportError:
        Image = None
        warnings.append("Pillow missing: image dimensions not checked")

    total = 0
    img_paths = sorted({t for t in local if t.lower().endswith((".webp", ".png", ".jpg", ".svg"))})
    for t in img_paths:
        p = os.path.join(root, t)
        kb = os.path.getsize(p) / 1024
        # count one variant per illustration: the animated dark one, the heaviest path
        if "/src/" not in t and t.endswith("-anim.webp"):
            total += kb
        dims = ""
        if Image and not t.endswith(".svg"):
            try:
                with Image.open(p) as im:
                    dims = f"{im.width}x{im.height}"
            except Exception as exc:                       # noqa: BLE001
                errors.append(f"image will not decode: {t} ({exc})")
                continue
        cap = HERO_MAX_KB if "hero" in t else COVER_MAX_KB
        flag = ""
        if "/src/" not in t and kb > cap:
            warnings.append(f"{t} is {kb:.0f} KB, over the {cap} KB guide")
            flag = "  <-- over guide"
        notes.append(f"  {t:<56} {dims:>10} {kb:7.1f} KB{flag}")

    if total > MEDIA_BUDGET_KB:
        errors.append(f"media total {total:.0f} KB exceeds the {MEDIA_BUDGET_KB} KB budget")

    # ------------------------------------------------------ alt text on images
    for m in re.finditer(r"!\[([^\]]*)\]\(([^)\s]+)\)", text):
        alt, src = m.group(1), m.group(2)
        if "shields.io" in src:          # a badge's alt is its label, deliberately short
            if not alt.strip():
                errors.append(f"badge without alt text: {src}")
            continue
        if len(alt.strip()) < 25:
            warnings.append(f"alt text too short or generic for {src}: {alt!r}")
    for m in re.finditer(r"<img\b[^>]*>", text):
        if 'alt="' not in m.group(0):
            errors.append("an <img> tag has no alt attribute")

    # --------------------------------------------------------- placeholders
    for ph in PLACEHOLDERS_CS:
        if ph in text:
            errors.append(f"placeholder text present: {ph!r}")
    low = text.lower()
    for ph in PLACEHOLDERS_CI:
        if ph in low:
            errors.append(f"placeholder text present: {ph!r}")

    # ----------------------------------------------------- disallowed on GitHub
    for pat, why in (
        (r"<script", "script tags are stripped by GitHub"),
        (r"<iframe", "iframes are stripped by GitHub"),
        (r"<style", "style blocks are stripped by GitHub"),
        (r'style="', "inline style attributes are stripped by GitHub"),
        (r"\bshields\.io/badge/[^)\"]*(?:passing|100%25|A\+)", "hand-written status badge"),
    ):
        if re.search(pat, text, flags=re.I):
            errors.append(f"{why}: matched /{pat}/")

    # Third-party widgets are a deliberate choice here, not an oversight, so they
    # warn rather than fail. They render on every page load, which is why the
    # figures are always current — and they go dark whenever someone else's
    # service does, which is why the page says where they come from.
    for pat, why in (
        (r"github-readme-stats", "third-party stats widget"),
        (r"streak-stats\.demolab", "third-party streak widget"),
        (r"skillicons\.dev", "third-party icon service"),
        (r"github-profile-trophy", "third-party trophy widget"),
    ):
        if re.search(pat, text, flags=re.I):
            warnings.append(f"{why} ({pat}): renders live, breaks if the service does")

    # ------------------------------------------------------------------ net
    ext = sorted({t for t in targets if t.startswith("https://")})
    if args.net:
        for u in ext:
            req = urllib.request.Request(u, method="HEAD",
                                         headers={"User-Agent": "profile-check/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    code = r.status
                if code >= 400:
                    errors.append(f"{u} -> HTTP {code}")
                else:
                    notes.append(f"  OK   {code}  {u}")
            except urllib.error.HTTPError as e:
                if e.code in (403, 405):          # HEAD refused, not a broken link
                    notes.append(f"  ?    {e.code}  {u}  (HEAD refused)")
                else:
                    errors.append(f"{u} -> HTTP {e.code}")
            except Exception as exc:                        # noqa: BLE001
                notes.append(f"  --         {u}  unreachable here ({type(exc).__name__})")
    else:
        notes.append(f"  {len(ext)} external URLs found; re-run with --net to probe them")

    # ---------------------------------------------------------------- report
    print("profile check\n" + "=" * 60)
    print(f"local paths  : {len(set(local))} referenced, all resolved"
          if not any(e.startswith(("missing", "case")) for e in errors)
          else f"local paths  : {len(set(local))} referenced, PROBLEMS BELOW")
    print(f"media on page: {total:.1f} KB of a {MEDIA_BUDGET_KB} KB budget")
    print(f"headings     : {len(headings)}   external URLs: {len(ext)}")
    print("-" * 60)
    for n in notes:
        print(n)
    if warnings:
        print("-" * 60)
        for w in warnings:
            print(f"WARN  {w}")
    if errors:
        print("-" * 60)
        for e in errors:
            print(f"FAIL  {e}")
        print(f"\n{len(errors)} failing check(s)")
        return 1
    print("-" * 60)
    print("all hard checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
