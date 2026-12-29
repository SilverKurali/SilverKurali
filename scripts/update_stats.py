#!/usr/bin/env python3
"""
Fetches public GitHub stats, language breakdown, and pinned repositories for SilverKurali
via GitHub GraphQL API, regenerating:
  1. assets/stats-dark.svg & assets/stats-light.svg (Urashima Starry Night / Summer Sky)
  2. <!-- PINNED_PROJECTS:START --> ... <!-- PINNED_PROJECTS:END --> inside README.md

Zero external dependencies (Python 3 stdlib only).
"""
import argparse
import datetime
import json
import math
import os
import re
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
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          url
          homepageUrl
          stargazerCount
          forkCount
          isFork
          primaryLanguage { name color }
          repositoryTopics(first: 6) {
            nodes { topic { name } }
          }
        }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        stargazerCount
        forkCount
        pushedAt
        primaryLanguage { name color }
        repositoryTopics(first: 6) {
          nodes { topic { name } }
        }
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

# Optional curated copy/icon overrides for known featured repos.
# Any newly pinned repository not listed here is rendered automatically from its live GitHub metadata!
PINNED_OVERRIDES = {
    "huabu": {
        "icon": "🎨",
        "title": "huabu · 画布",
        "subtitle": "节点式 AI 短剧 / 漫剧 / 视频创作平台（白标 · 私有化部署）",
        "summary": "无限画布多模态流水线、内嵌 <b>Three.js 3D 导演台</b> 与中文化 WASM 图像/剪辑工作台（PhotoCraft / FilmCraft），全功能支持 <b>100% CLI &amp; MCP</b> 双协议接入与多租户运营后台。",
        "tags": ["TypeScript", "React Flow", "Three.js", "FastAPI", "WASM", "Rust", "MCP"],
    },
    "Skcode": {
        "icon": "⌨️",
        "title": "Skcode",
        "subtitle": "开源三端一体 AI 编程工作台（Desktop · Web · TUI）",
        "summary": "桌面端（Electron）、浏览器界面与终端 Agent 一套打通。<b>无需注册账号、自带模型 Key（BYOK）</b>，代码与上下文完全留在本地，开箱即用。",
        "tags": ["TypeScript", "Electron", "AI Agent", "TUI", "BYOK", "MCP"],
    },
    "clevo-acpi-control": {
        "icon": "⚡",
        "title": "clevo-acpi-control",
        "subtitle": "Linux Clevo / Tongfang 笔记本 ACPI 性能模式与显卡功耗解锁",
        "summary": "直接调用原厂 ACPI 接口，在 Linux 下验证解锁 NVIDIA 移动端 GPU TGP / Dynamic Boost（<b>85W → 115W</b>），无需刷写 BIOS / vBIOS 或魔改驱动。",
        "tags": ["Linux", "ACPI", "NVIDIA TGP", "Shell", "Python", "C"],
    },
    "grub-theme-rinne": {
        "icon": "🌌",
        "title": "grub-theme-rinne",
        "subtitle": "《ISLAND》风格 GRUB 2.12 深色星空主题 + Btrfs 快照菜单",
        "summary": "以御原凛音与浦岛星海为灵感的引导界面，同时集成 <b>Btrfs 快照三层运维菜单</b>（拍快照 / 一键恢复 / 清理删除），把系统急救做成启动时的风景。",
        "tags": ["GRUB 2.12", "Btrfs", "Fedora", "Shell", "Python"],
    },
    "dsh-mesh-access": {
        "icon": "📱",
        "title": "dsh-mesh-access",
        "subtitle": "DeepSeek Harness 手机组网远程控制插件（已上架 npm）",
        "summary": "手机浏览器打开即是电脑上正在运行的 DSH 界面——同一实例、同一份会话，免 SSH、免路由器端口转发；配合 <a href=\"https://github.com/SilverKurali/dsh-mesh-kit\">dsh-mesh-kit</a> 支持星空组网 / Tailscale / WireGuard。",
        "tags": ["Node.js", "npm", "DSH Plugin", "WireGuard", "Tailscale", "Shell"],
    },
    "dsh-mesh-kit": {
        "icon": "🛰️",
        "title": "dsh-mesh-kit",
        "subtitle": "跨平台 DSH 组网命令行套件（Linux · macOS · Windows）",
        "summary": "将 DeepSeek Harness 绑定至星空组网、Tailscale 或 WireGuard 网卡，自动生成防火墙规则与扫码连接二维码，零配置跨设备访问。",
        "tags": ["Shell", "JavaScript", "PowerShell", "WireGuard", "Tailscale"],
    },
    "FluxDown-rpm": {
        "icon": "📦",
        "title": "FluxDown-rpm",
        "subtitle": "Rust 多协议高速下载器 · Fedora RPM 打包实践",
        "summary": "为 Rust 驱动的多协议下载管理器维护 Fedora RPM 打包（支持 HTTP/FTP/BitTorrent/HLS/DASH）；同步探索纯 Rust 全栈桌面架构（<code>axum</code> + <code>egui</code> + <code>wgpu</code>）。",
        "tags": ["Rust", "Fedora RPM", "egui", "wgpu", "Linux"],
    },
    "koe": {
        "icon": "🎙️",
        "title": "koe",
        "subtitle": "Fedora 44–45 (GNOME Wayland) 原生语音转文字输入法（Vibe Coding 专属）",
        "summary": "基于 <b>Rust + GTK4 / Libadwaita</b> 与原生 <b>GNOME Shell OSD 语音胶囊扩展</b>（零焦点抢占），接入豆包流式 ASR 2.0 实时预览出字，经 PipeWire + evdev + <code>/dev/uinput</code> 自动上屏并提供官方 RPM 包。",
        "tags": ["Rust", "GTK4", "Libadwaita", "GNOME Shell", "Wayland", "PipeWire", "Fedora RPM"],
    },
}

LANG_ICONS = {
    "Rust": "🦀",
    "TypeScript": "🔷",
    "JavaScript": "✨",
    "Python": "🐍",
    "Shell": "🐧",
    "C": "⚙️",
    "C++": "⚙️",
    "Go": "🐹",
}


def fetch_graphql(token: str, login: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "SilverKurali-Profile-Sync",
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

    recent_weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks[-20:]]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)

    repos = user["repositories"]["nodes"]
    total_stars = sum(r.get("stargazerCount", 0) for r in repos)
    total_forks = sum(r.get("forkCount", 0) for r in repos)
    public_repos = user["allPublicRepos"]["totalCount"]

    # Pinned repositories (fallback to top 6 non-profile public repos if none pinned)
    pinned = [n for n in (user.get("pinnedItems", {}).get("nodes") or []) if n and n.get("name")]
    if not pinned:
        candidates = [r for r in repos if r["name"].lower() != USERNAME.lower()]
        candidates.sort(key=lambda r: (r.get("stargazerCount", 0), r.get("pushedAt") or ""), reverse=True)
        pinned = candidates[:6]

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
            top.append({"name": name, "pct": sz * 100.0 / total_bytes, "color": lang_colors[name]})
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
        "pinned": pinned,
        "updated": today,
    }


def render_pinned_table(pinned: list) -> str:
    """Renders GitHub's live pinned repositories into a balanced 2-column showcase HTML table."""
    cards = []
    for repo in pinned:
        name = repo["name"]
        url = repo["url"]
        stars = repo.get("stargazerCount", 0) or 0
        forks = repo.get("forkCount", 0) or 0
        homepage = (repo.get("homepageUrl") or "").strip()
        lang = (repo.get("primaryLanguage") or {}).get("name") or ""
        topics = [
            n["topic"]["name"]
            for n in (repo.get("repositoryTopics", {}).get("nodes") or [])
            if n and n.get("topic")
        ]

        ov = PINNED_OVERRIDES.get(name)
        if ov:
            icon = ov["icon"]
            title_html = escape(ov["title"])
            subtitle_html = f'<p><b>{escape(ov["subtitle"])}</b></p>'
            summary_html = f'<p>{ov["summary"]}</p>'
            tags = ov["tags"]
        else:
            icon = LANG_ICONS.get(lang, "✦")
            title_html = escape(name)
            desc = (repo.get("description") or "Open-source project on GitHub.").strip()
            subtitle_html = ""
            summary_html = f"<p>{escape(desc)}</p>"
            tags = ([lang] if lang else []) + [t for t in topics if t.lower() != lang.lower()][:5]

        # Live stats pill inline in card heading (only show counts > 0, plus homepage link if useful)
        meta_bits = []
        if stars > 0:
            meta_bits.append(f"★ {stars}")
        if forks > 0:
            meta_bits.append(f"⑂ {forks}")
        if homepage and not homepage.startswith("https://github.com/"):
            label = "npm" if "npmjs.com" in homepage else "Site"
            meta_bits.append(f'<a href="{escape(homepage)}">{label} ↗</a>')
        meta_html = f' &nbsp;<sup>{" · ".join(meta_bits)}</sup>' if meta_bits else ""

        tags_html = " ".join(f"<code>{escape(t)}</code>" for t in tags[:7])
        parts = [
            f'      <h4>{icon} <a href="{escape(url)}">{title_html}</a>{meta_html}</h4>',
        ]
        if subtitle_html:
            parts.append(f"      {subtitle_html}")
        parts.append(f"      {summary_html}")
        if tags_html:
            parts.append(f"      <p>{tags_html}</p>")
        cards.append("\n".join(parts))

    rows = []
    for i in range(0, len(cards), 2):
        left = cards[i]
        right = cards[i + 1] if i + 1 < len(cards) else ""
        right_cell = f'    <td width="50%" valign="top">\n{right}\n    </td>' if right else '    <td width="50%" valign="top"></td>'
        rows.append(
            f'  <tr>\n    <td width="50%" valign="top">\n{left}\n    </td>\n{right_cell}\n  </tr>'
        )
    return "<table>\n" + "\n".join(rows) + "\n</table>"


def update_readme_pinned(readme_path: str, pinned: list) -> bool:
    if not os.path.isfile(readme_path):
        print(f"Skipping README update (file not found: {readme_path})")
        return False
    original = open(readme_path, "r", encoding="utf-8").read()
    pattern = re.compile(
        r"(<!-- PINNED_PROJECTS:START -->)(.*?)(<!-- PINNED_PROJECTS:END -->)",
        flags=re.DOTALL,
    )
    if not pattern.search(original):
        print("Skipping README update (PINNED_PROJECTS markers not found)")
        return False
    table_md = render_pinned_table(pinned)
    updated = pattern.sub(rf"\1\n{table_md}\n\3", original, count=1)
    if updated != original:
        with open(readme_path, "w", encoding="utf-8") as fh:
            fh.write(updated)
        print(f"Updated {readme_path} with {len(pinned)} pinned repositories")
        return True
    print(f"{readme_path} pinned section already up to date")
    return False


def render_svg(m: dict, dark: bool) -> str:
    if dark:
        p = {
            "bg0": "#080F20", "bg1": "#0D162D", "card": "#121D38",
            "border": "#A6B8FF", "border_op": "0.20",
            "inner_border": "#8FB2F8", "inner_op": "0.16",
            "title": "#A6A3FF", "fg": "#ECF1FC", "muted": "#93A8CE",
            "accent": "#7DD3FC", "gold": "#F7C972", "mint": "#6EE7B7",
            "bar_bg": "#1A2747",
        }
    else:
        p = {
            "bg0": "#EEF5FE", "bg1": "#F8FBFF", "card": "#FFFFFF",
            "border": "#3B64D6", "border_op": "0.20",
            "inner_border": "#3B64D6", "inner_op": "0.15",
            "title": "#284B9E", "fg": "#16223D", "muted": "#566C92",
            "accent": "#0284C7", "gold": "#C26A08", "mint": "#0D7A5A",
            "bar_bg": "#DCE8FA",
        }

    wks = m["recent_weeks"] or [0] * 20
    max_w = max(wks) or 1
    bar_w, gap = 18, 7
    bars_svg = []
    for i, val in enumerate(wks):
        bx = 54 + i * (bar_w + gap)
        norm = math.sqrt(val / max_w) if val > 0 else 0.0
        bh = max(7, int(round(norm * 44))) if val > 0 else 3
        by = 224 - bh
        if val == 0:
            fill, op = p["bar_bg"], "0.75"
        elif norm >= 0.72:
            fill, op = p["gold"], "0.95"
        elif norm >= 0.34:
            fill, op = p["accent"], "0.88"
        else:
            fill, op = p["title"], "0.78"
        bars_svg.append(
            f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="3.5" fill="{fill}" opacity="{op}"/>'
        )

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

    <g font-family="'Inter','Segoe UI',-apple-system,sans-serif">
      <rect x="48" y="70" width="122" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="60" y="92" fill="{p["muted"]}" font-size="11">Contributions</text>
      <text x="60" y="122" fill="{p["accent"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="24" font-weight="700">{m["total_contributions"]}</text>

      <rect x="180" y="70" width="122" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="192" y="92" fill="{p["muted"]}" font-size="11">Commits</text>
      <text x="192" y="122" fill="{p["fg"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="24" font-weight="700">{m["total_commits"]}</text>

      <rect x="312" y="70" width="122" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="324" y="92" fill="{p["muted"]}" font-size="11">Public Repos</text>
      <text x="324" y="122" fill="{p["title"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="24" font-weight="700">{m["public_repos"]}</text>
      <text x="422" y="121" text-anchor="end" fill="{p["gold"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="12" font-weight="600">★ {m["total_stars"]}</text>

      <rect x="444" y="70" width="120" height="66" rx="8" fill="{p["bg0"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}"/>
      <text x="456" y="92" fill="{p["muted"]}" font-size="11">PRs / Issues</text>
      <text x="456" y="122" fill="{p["mint"]}" font-family="'JetBrains Mono',Consolas,monospace" font-size="22" font-weight="700">{m["total_prs"]} / {m["total_issues"]}</text>
    </g>

    <text x="54" y="164" fill="{p["muted"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11">RECENT 20 WEEKS PULSE · {m["active_days"]} ACTIVE DAYS</text>
    {"".join(bars_svg)}

    <!-- Right Panel: Top Languages -->
    <rect x="612" y="20" width="564" height="220" rx="12" fill="{p["card"]}" stroke="{p["inner_border"]}" stroke-opacity="{p["inner_op"]}" stroke-width="1.2"/>
    <path class="star-tw" d="M 636,40 L 637.8,45.6 L 643.5,47.5 L 637.8,49.4 L 636,55 L 634.2,49.4 L 628.5,47.5 L 634.2,45.6 Z" fill="{p["accent"]}"/>
    <text x="652" y="52" fill="{p["title"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="13" font-weight="700" letter-spacing="1.6">MOST USED LANGUAGES · 语言分布</text>
    <text x="1150" y="52" text-anchor="end" fill="{p["muted"]}" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="11">PUBLIC REPOS</text>

    <rect x="646" y="76" width="500" height="12" rx="6" fill="{p["bar_bg"]}"/>
    <g clip-path="url(#langBarClip{mode_id})">
      {"".join(seg_svg)}
    </g>

    {"".join(legend_svg)}

    <text x="1150" y="228" text-anchor="end" fill="{p["muted"]}" opacity="0.78" font-family="'JetBrains Mono','SFMono-Regular',Consolas,monospace" font-size="10.5">
      SYNCED {m["updated"]} · AUTO-SYNCED VIA GITHUB ACTIONS
    </text>

    <rect x="0.75" y="0.75" width="1198.5" height="258.5" rx="13.25" stroke="{p["border"]}" stroke-opacity="{p["border_op"]}" stroke-width="1.5"/>
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-json", help="Read pre-fetched GraphQL JSON from local file")
    parser.add_argument("--out-dir", default="assets", help="Output directory for stats-dark.svg & stats-light.svg")
    parser.add_argument("--readme", default="README.md", help="README.md path for syncing pinned projects")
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

    if args.readme:
        update_readme_pinned(args.readme, metrics["pinned"])

    print("Pinned order:", [r["name"] for r in metrics["pinned"]])


if __name__ == "__main__":
    main()
