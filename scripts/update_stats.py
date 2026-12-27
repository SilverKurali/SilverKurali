#!/usr/bin/env python3
"""
Fetches public GitHub stats & language breakdown for SilverKurali via GitHub GraphQL API
and generates adaptive Dark (Urashima Starry Night) & Light (Urashima Summer Sky) SVG cards.
Zero external dependencies (Python 3 stdlib only) so GitHub Actions runs in < 2 seconds.
"""
import argparse
import datetime
import json
import math
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GH_USERNAME", "SilverKurali")
GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    allPublicRepos: repositories(privacy: PUBLIC) {
      totalCount
    }
  }
}
"""


def fetch_graphql(token: str, login: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "SilverKurali-Profile-Stats",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data


def extract_metrics(raw: dict) -> dict:
    user = raw["data"]["user"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]

    # Last 20 weeks contribution totals for sparkline
    recent_weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-20:]]
    # Active days count in past year
    all_days = [d for w in weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)

    repos = user["repositories"]["nodes"]
    total_stars = sum(r.get("stargazerCount", 0) for r in repos)
    total_forks = sum(r.get("forkCount", 0) for r in repos)
    public_repos = user["allPublicRepos"]["totalCount"]

    # Aggregate language bytes across original public repos
    lang_bytes = {}
    lang_colors = {}
    for r in repos:
        for edge in r.get("languages", {}).get("edges", []):
            name = edge["node"]["name"]
            color = edge["node"].get("color") or "#8b949e"
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
            lang_colors[name] = color

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    top = []
    other_bytes = 0
    for idx, (name, sz) in enumerate(sorted_langs):
        if idx < 6:
            top.append({
                "name": name,
                "pct": sz * 100.0 / total_bytes,
                "color": lang_colors[name],
            })
        else:
            other_bytes += sz
    if other_bytes > 0:
        pct_other = other_bytes * 100.0 / total_bytes
        if pct_other >= 0.2:
            top.append({"name": "Other", "pct": pct_other, "color": "#8EA3CE"})

    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    return {
        "total_contributions": cal["totalContributions"],
        "total_commits": cc["totalCommitContributions"],
        "total_prs": cc["totalPullRequestContributions"],
        "total_issues": cc["totalIssueContributions"],
        "total_stars": total_stars,
        "total_forks": total_forks,
        "public_repos": public_repos,
        "active_days": active_days,
        "recent_weeks": recent_weeks,
        "langs": top,
        "updated": today,
    }


def render_svg(m: dict, dark: bool) -> str:
    if dark:
        p = {
            "bg0": "#080F20", "bg1": "#0D162D", "card": "#121D38",
            "border": "#A6B8FF", "border_op": "0.20",
            "inner_border": "#8FB2F8", "inner_op": "0.16",
            "title": "#A6A3FF", "fg": "#ECF1FC", "muted": "#93A8CE",
            "accent": "#7DD3FC", "gold": "#F7C972", "mint": "#6EE7B7",
            "bar_bg": "#1A2747", "wave_stroke": "#7DD3FC",
        }
    else:
        p = {
            "bg0": "#EEF5FE", "bg1": "#F8FBFF", "card": "#FFFFFF",
            "border": "#3B64D6", "border_op": "0.20",
            "inner_border": "#3B64D6", "inner_op": "0.15",
            "title": "#284B9E", "fg": "#16223D", "muted": "#566C92",
            "accent": "#0284C7", "gold": "#C26A08", "mint": "#0D7A5A",
            "bar_bg": "#DCE8FA", "wave_stroke": "#3B64D6",
        }

    # Build 20-week activity sparkline bars inside left panel (x=54..554, baseline y=226, max h=44)
    wks = m["recent_weeks"] or [0] * 20
    max_w = max(wks) or 1
    bar_w = 18
    gap = 7
    bars_svg = []
    for i, val in enumerate(wks):
        bx = 54 + i * (bar_w + gap)
        norm = math.sqrt(val / max_w) if val > 0 else 0.0
        bh = max(7, int(round(norm * 44))) if val > 0 else 3
        by = 224 - bh
        if val == 0:
            fill = p["bar_bg"]
            op = "0.75"
        elif norm >= 0.72:
            fill = p["gold"]
            op = "0.95"
        elif norm >= 0.34:
            fill = p["accent"]
            op = "0.88"
        else:
            fill = p["title"]
            op = "0.78"
        bars_svg.append(
            f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="3.5" fill="{fill}" opacity="{op}"/>'
        )

    # Build segmented language bar (x=646..1146, total width=500, y=76, h=12)
    bar_total_w = 500.0
    cur_x = 646.0
    seg_svg = []
    langs = m["langs"]
    for idx, lg in enumerate(langs):
        seg_w = max(4.0, (lg["pct"] / 100.0) * bar_total_w)
        if idx == len(langs) - 1:
            seg_w = max(2.0, (646.0 + bar_total_w) - cur_x)
        seg_svg.append(
            f'<rect x="{cur_x:.1f}" y="76" width="{seg_w:.1f}" height="12" fill="{escape(lg["color"])}"/>'
        )
        cur_x += seg_w

    # Build 2-column language legend (up to 7 items -> 2 cols x 4 rows)
    legend_svg = []
    for idx, lg in enumerate(langs):
        col = idx % 2
        row = idx // 2
        lx = 646 + col * 256
        ly = 118 + row * 31
        legend_svg.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{escape(lg["color"])}"/>'
            f'<text x="{lx + 19}" y="{ly}" fill="{p["fg"]}" font-family="\'Inter\',\'Segoe UI\',-apple-system,sans-serif" font-size="13.5" font-weight="500">{escape(lg["name"])}</text>'
            f'<text x="{lx + 236}" y="{ly}" text-anchor="end" fill="{p["muted"]}" font-family="\'JetBrains Mono\',\'SFMono-Regular\',Consolas,monospace" font-size="12.5">{lg["pct"]:.1f}%</text>'
        )

    mode_id = "D" if dark else "L"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" fill="none">
  <defs>
    <linearGradient id="sBg{mode_id}" x1="0" y1="0" x2="1200" y2="260" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{p["bg0"]}"/>
      <stop offset="100%" stop-color="{p["bg1"]}"/>
    </linearGradient>
    <clipPath id="sClip{mode_id}"><rect width="1200" height="260" rx="14"/></clipPath>
    <clipPath id="langBarClip{mode_id}"><rect x="646" y="76" width="500" height="12" rx="6"/></clipPath>
  </defs>

  <style>
    .star-tw {{ animation: stw 4.8s ease-in-out infinite; }}
    @keyframes stw {{ 0%,100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{ .star-tw {{ animation: none !important; }} }}
  </style>

  <g clip-path="url(#sClip{mode_id})">
    <rect width="1200" height="260" fill="url(#sBg{mode_id})"/>

    <!-- Left Panel: GitHub Activity -->
    <rect x="24" y="20" width="564" height="220" rx="12" fill="{p["card"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}" stroke-width="1.2"/>
    <path class="star-tw" d="M 48,40 L 49.8,45.6 L 55.5,47.5 L 49.8,49.4 L 48,55 L 46.2,49.4 L 40.5,47.5 L 46.2,45.6 Z" fill="{p["gold"]}"/>
    <text x="64" y="52" fill="{p["title"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="13" font-weight="700" letter-spacing="1.6">GITHUB ACTIVITY · 代码足迹</text>
    <text x="562" y="52" text-anchor="end" fill="{p["muted"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11.5">PAST 12 MONTHS</text>

    <!-- 4 Metric Tiles -->
    <g font-family="'Inter','Segoe UI',-apple-system,sans-serif">
      <!-- Contributions -->
      <rect x="48" y="70" width="122" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="60" y="92" fill="{p["muted"]}" font-size="11">Contributions</text>
      <text x="60" y="122" fill="{p["accent"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="24" font-weight="700">{m["total_contributions"]}</text>

      <!-- Commits -->
      <rect x="180" y="70" width="122" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="192" y="92" fill="{p["muted"]}" font-size="11">Commits</text>
      <text x="192" y="122" fill="{p["fg"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="24" font-weight="700">{m["total_commits"]}</text>

      <!-- Public Repos & Stars -->
      <rect x="312" y="70" width="122" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="324" y="92" fill="{p["muted"]}" font-size="11">Public Repos</text>
      <text x="324" y="122" fill="{p["title"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="24" font-weight="700">{m["public_repos"]}</text>
      <text x="422" y="121" text-anchor="end" fill="{p["gold"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="12" font-weight="600">★ {m["total_stars"]}</text>

      <!-- Issues & PRs -->
      <rect x="444" y="70" width="120" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="456" y="92" fill="{p["muted"]}" font-size="11">PRs / Issues</text>
      <text x="456" y="122" fill="{p["mint"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="22" font-weight="700">{m["total_prs"]} / {m["total_issues"]}</text>
    </g>

    <!-- 20-Week Contribution Sparkline -->
    <text x="54" y="164" fill="{p["muted"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11">RECENT 20 WEEKS PULSE · {m["active_days"]} ACTIVE DAYS</text>
    {"".join(bars_svg)}

    <!-- Right Panel: Top Languages -->
    <rect x="612" y="20" width="564" height="220" rx="12" fill="{p["card"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}" stroke-width="1.2"/>
    <path class="star-tw" d="M 636,40 L 637.8,45.6 L 643.5,47.5 L 637.8,49.4 L 636,55 L 634.2,49.4 L 628.5,47.5 L 634.2,45.6 Z" fill="{p["accent"]}"/>
    <text x="652" y="52" fill="{p["title"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="13" font-weight="700" letter-spacing="1.6">MOST USED LANGUAGES · 语言分布</text>
    <text x="1150" y="52" text-anchor="end" fill="{p["muted"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11">PUBLIC REPOS</text>

    <!-- Segmented Language Bar -->
    <rect x="646" y="76" width="500" height="12" rx="6" fill="{p["bar_bg"]}"/>
    <g clip-path="url(#langBarClip{mode_id})">
      {"".join(seg_svg)}
    </g>

    <!-- Legend -->
    {"".join(legend_svg)}

    <!-- Synced footnote -->
    <text x="1150" y="228" text-anchor="end" fill="{p["muted"]}" opacity="0.78" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="10.5">
      SYNCED {m["updated"]} · SELF-HOSTED VIA GITHUB ACTIONS
    </text>

    <rect x="0.75" y="0.75" width="1198.5" height="258.5" rx="13.25" stroke="{p["border"]}" stroke-opacity="{p["border_op"]}" stroke-width="1.5"/>
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-json", help="Read pre-fetched GraphQL JSON from local file")
    parser.add_argument("--out-dir", default="assets", help="Output directory for stats-dark.svg & stats-light.svg")
    args = parser.parse_args()

    if args.from_json:
        raw = json.load(open(args.from_json, "r", encoding="utf-8"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            sys.exit("Error: GITHUB_TOKEN environment variable is required")
        raw = fetch_graphql(token, USERNAME)

    metrics = extract_metrics(raw)
    os.makedirs(args.out_dir, exist_ok=True)
    for dark, fname in [(True, "stats-dark.svg"), (False, "stats-light.svg")]:
        svg = render_svg(metrics, dark=dark)
        out_p = os.path.join(args.out_dir, fname)
        with open(out_p, "w", encoding="utf-8") as fh:
            fh.write(svg)
        print(f"Wrote {out_p} ({len(svg)} bytes)")
    print("Metrics:", json.dumps({k: v for k, v in metrics.items() if k != "recent_weeks"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
