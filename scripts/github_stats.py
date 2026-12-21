#!/usr/bin/env python3
"""Fetch the real GitHub account statistics for the profile cards.

Everything here comes from GitHub's own APIs — GraphQL for contributions and
REST for repository languages — so the figures are the ones GitHub itself
reports, under GitHub's own attribution rules. Nothing is reconstructed from
local clones.

    GITHUB_TOKEN=... python3 scripts/github_stats.py --probe
    GITHUB_TOKEN=... python3 scripts/github_stats.py --data data/github_stats.json

Two kinds of counter, never mixed:

* **Last year** — `contributionsCollection` with no date range covers the
  trailing 12 months. This is what the contribution calendar shows and what the
  streaks are computed from.
* **All time** — the same collection requested once per year from the account's
  creation and summed. GitHub has no single all-time counter; this is the
  standard way to build one, and the year span is reported alongside it.

Streaks are *computed here* from `contributionCalendar`, because GitHub
publishes no streak figure. The cards label them as derived, not as a native
GitHub counter.

Authentication: the workflow's built-in `GITHUB_TOKEN` is enough for public
contributions. To include private ones the account owner adds a fine-grained
PAT with the `read:user` scope as the `PROFILE_STATS_TOKEN` secret, and turns on
"Include private contributions on my profile" in GitHub settings. No token is
read from, or written to, any file in this repository.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

OWNER = "kabNath"
API = "https://api.github.com"
GRAPHQL = f"{API}/graphql"


def token() -> str:
    for name in ("PROFILE_STATS_TOKEN", "GITHUB_TOKEN", "GH_TOKEN"):
        if value := os.environ.get(name):
            return value
    raise SystemExit(
        "No token in PROFILE_STATS_TOKEN, GITHUB_TOKEN or GH_TOKEN.\n"
        "In Actions, pass: env: { GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }} }"
    )


def _post(query: str, variables: dict) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        GRAPHQL, data=body,
        headers={"Authorization": f"bearer {token()}",
                 "Content-Type": "application/json",
                 "User-Agent": f"{OWNER}-profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise RuntimeError(f"GraphQL: {payload['errors']}")
    return payload["data"]


def _rest(path: str) -> list | dict:
    req = urllib.request.Request(
        f"{API}{path}",
        headers={"Authorization": f"bearer {token()}",
                 "Accept": "application/vnd.github+json",
                 "User-Agent": f"{OWNER}-profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


# --------------------------------------------------------------------- queries

Q_PROFILE = """
query($login: String!) {
  user(login: $login) {
    login name createdAt
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes { name stargazerCount forkCount isPrivate
              primaryLanguage { name }
              languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
                edges { size node { name color } } } }
    }
  }
}
"""

Q_YEAR = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      totalRepositoriesWithContributedCommits
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def year_slice(login: str, start: dt.datetime, end: dt.datetime) -> dict:
    return _post(Q_YEAR, {"login": login,
                          "from": start.isoformat().replace("+00:00", "Z"),
                          "to": end.isoformat().replace("+00:00", "Z")})["user"]["contributionsCollection"]


def streaks(days: dict[str, int], today: dt.date) -> tuple[int, int, str, str]:
    """Current and longest run of consecutive days with at least one contribution.

    GitHub publishes no streak counter; this is derived from the calendar it
    does publish. A streak is still alive if today has nothing yet but
    yesterday did, which is the convention every streak widget uses.
    """
    active = {dt.date.fromisoformat(d) for d, n in days.items() if n > 0}
    if not active:
        return 0, 0, "", ""
    longest = run = 0
    best_end = end = None
    for d in sorted(active):
        if end is not None and d - dt.timedelta(days=1) == end:
            run += 1
        else:
            run = 1
        end = d
        if run > longest:
            longest, best_end = run, d
    current = 0
    cursor = today if today in active else today - dt.timedelta(days=1)
    while cursor in active:
        current += 1
        cursor -= dt.timedelta(days=1)
    best_start = best_end - dt.timedelta(days=longest - 1)
    return current, longest, best_start.isoformat(), best_end.isoformat()


def collect() -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    prof = _post(Q_PROFILE, {"login": OWNER})["user"]
    created = dt.datetime.fromisoformat(prof["createdAt"].replace("Z", "+00:00"))

    # Trailing twelve months: the window the calendar and the streaks use.
    last_year = year_slice(OWNER, now - dt.timedelta(days=365), now)

    # All time: GitHub exposes no lifetime counter, so sum year by year.
    totals = dict(commits=0, prs=0, issues=0, reviews=0, restricted=0, contributions=0)
    year = created
    while year < now:
        end = min(year.replace(year=year.year + 1), now)
        c = year_slice(OWNER, year, end)
        totals["commits"] += c["totalCommitContributions"]
        totals["prs"] += c["totalPullRequestContributions"]
        totals["issues"] += c["totalIssueContributions"]
        totals["reviews"] += c["totalPullRequestReviewContributions"]
        totals["restricted"] += c["restrictedContributionsCount"]
        totals["contributions"] += c["contributionCalendar"]["totalContributions"]
        year = end

    days = {d["date"]: d["contributionCount"]
            for w in last_year["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]}
    cur, longest, l_from, l_to = streaks(days, now.date())

    langs: dict[str, dict] = {}
    for repo in prof["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            entry = langs.setdefault(name, {"size": 0, "color": edge["node"]["color"]})
            entry["size"] += edge["size"]
    langs = dict(sorted(langs.items(), key=lambda kv: -kv[1]["size"]))

    return {
        "fetched_utc": now.strftime("%Y-%m-%d %H:%M UTC"),
        "source": "GitHub GraphQL API (contributionsCollection) and REST",
        "login": prof["login"],
        "account_created": created.date().isoformat(),
        "followers": prof["followers"]["totalCount"],
        "public_repos": prof["repositories"]["totalCount"],
        "stars_earned": sum(r["stargazerCount"] for r in prof["repositories"]["nodes"]),
        "forks": sum(r["forkCount"] for r in prof["repositories"]["nodes"]),
        "last_year": {
            "window_from": (now - dt.timedelta(days=365)).date().isoformat(),
            "window_to": now.date().isoformat(),
            "contributions": last_year["contributionCalendar"]["totalContributions"],
            "commits": last_year["totalCommitContributions"],
            "prs": last_year["totalPullRequestContributions"],
            "issues": last_year["totalIssueContributions"],
            "reviews": last_year["totalPullRequestReviewContributions"],
            "repos_contributed": last_year["totalRepositoriesWithContributedCommits"],
            "private_withheld": last_year["restrictedContributionsCount"],
        },
        "all_time": {
            "window_from": created.date().isoformat(),
            "window_to": now.date().isoformat(),
            "contributions": totals["contributions"],
            "commits": totals["commits"],
            "prs": totals["prs"],
            "issues": totals["issues"],
            "reviews": totals["reviews"],
            "private_withheld": totals["restricted"],
        },
        "streak": {
            "note": "computed here from contributionCalendar; GitHub publishes no streak counter",
            "current": cur, "longest": longest,
            "longest_from": l_from, "longest_to": l_to,
        },
        "calendar": days,
        "languages": {k: v["size"] for k, v in langs.items()},
        "language_colors": {k: v["color"] for k, v in langs.items()},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="data/github_stats.json")
    ap.add_argument("--probe", action="store_true",
                    help="fetch and print, writing nothing")
    args = ap.parse_args()

    path = pathlib.Path(args.data)
    try:
        data = collect()
    except (urllib.error.URLError, urllib.error.HTTPError, RuntimeError, TimeoutError) as e:
        # Never invent a figure. Keep the last verified data and say how old it is.
        if args.probe or not path.exists():
            raise SystemExit(f"GitHub API unavailable and no cached data: {e}")
        cached = json.loads(path.read_text(encoding="utf-8"))
        cached["stale"] = True
        cached["stale_reason"] = str(e)[:200]
        cached["stale_checked_utc"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        path.write_text(json.dumps(cached, indent=2) + "\n", encoding="utf-8")
        print(f"API unavailable ({e}); kept data verified {cached['fetched_utc']}")
        return 0

    data.pop("stale", None)
    if args.probe:
        shown = {k: v for k, v in data.items() if k not in ("calendar", "language_colors")}
        print(json.dumps(shown, indent=2))
        print(f"\ncalendar days: {len(data['calendar'])}, "
              f"active: {sum(1 for v in data['calendar'].values() if v)}")
        return 0

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    ly, at = data["last_year"], data["all_time"]
    print(f"  {ly['contributions']} contributions in the last year "
          f"({ly['commits']} commits, {ly['prs']} PRs, {ly['issues']} issues, "
          f"{ly['reviews']} reviews)")
    print(f"  all time since {at['window_from']}: {at['contributions']} contributions")
    print(f"  streak: current {data['streak']['current']}, "
          f"longest {data['streak']['longest']}")
    print(f"  stars {data['stars_earned']} · repos {data['public_repos']} · "
          f"languages {len(data['languages'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
