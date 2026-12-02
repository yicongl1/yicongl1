#!/usr/bin/env python3
"""Build all three self-hosted LYC6 GitHub profile cards."""
import json
import os
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from xml.sax.saxutils import escape

USERNAME = "yicongl1"
API = "https://api.github.com"
TOKEN = os.environ["GITHUB_TOKEN"]
BG = "#14231C"
GREEN = "#86D6A9"
TEXT = "#DCEBE1"
MUTED = "#A8CBB4"
BORDER = "#3B6650"
COLORS = ["#00E676", "#FF6B35", "#4DA3FF", "#B388FF", "#FFD166", "#EF476F", "#06D6A0", "#9B5DE5"]

def request(url, data=None):
    body = json.dumps(data).encode() if data is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "lyc6-profile-stats",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))

def card_start(width, height, label):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">',
        f'<rect width="{width}" height="{height}" rx="12" fill="{BG}"/>',
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="11" fill="none" stroke="{BORDER}"/>',
    ]

def write_svg(path, parts):
    parts.append("</svg>")
    os.makedirs("assets", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts) + "\n")

# 1. Repository / account statistics.
user = request(f"{API}/users/{USERNAME}")
repos, page = [], 1
while True:
    batch = request(f"{API}/users/{USERNAME}/repos?type=owner&per_page=100&page={page}&sort=updated")
    if not batch:
        break
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1
active = [r for r in repos if not r.get("archived", False)]
metrics = [
    ("公开仓库", f'{user.get("public_repos", len(repos)):,}'),
    ("获得星标", f'{sum(r.get("stargazers_count", 0) for r in active):,}'),
    ("被复刻数", f'{sum(r.get("forks_count", 0) for r in active):,}'),
    ("关注者", f'{user.get("followers", 0):,}'),
]
p = card_start(495, 195, "GitHub statistics")
p += [
    f'<text x="25" y="34" fill="{GREEN}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="22" font-weight="700">GitHub 统计</text>',
    f'<text x="470" y="33" text-anchor="end" fill="{MUTED}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="12" letter-spacing="1">实时数据</text>',
    f'<path d="M25 49 H470" stroke="#355B45"/>',
]
for (label, value), (x, y) in zip(metrics, [(25,82),(260,82),(25,150),(260,150)]):
    p.append(f'<text x="{x}" y="{y}" fill="{TEXT}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="14" letter-spacing="0.5">{escape(label)}</text>')
    p.append(f'<text x="{x}" y="{y+31}" fill="#FFFFFF" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="25" font-weight="700">{escape(value)}</text>')
p.append(f'<text x="470" y="181" text-anchor="end" fill="#789E86" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="11">每日自动更新</text>')
write_svg("assets/github-stats.svg", p)

# 2. Language distribution from GitHub's repository language API.
totals = defaultdict(int)
for repo in active:
    if repo.get("private"):
        continue
    for name, size in request(repo["languages_url"]).items():
        totals[name] += size
ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)[:8]
if not ranked:
    raise RuntimeError("GitHub returned no language data; refusing to publish an empty languages card.")
grand = sum(totals.values())
p = card_start(1100, 190, "常用编程语言")
p += [
    f'<text x="32" y="38" fill="{GREEN}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="28" font-weight="700">常用编程语言</text>',
    f'<text x="1068" y="36" text-anchor="end" fill="{MUTED}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="13" letter-spacing="1">仓库语言分布</text>',
    '<rect x="32" y="58" width="1036" height="9" rx="4.5" fill="#355B45"/>',
]
cursor = 32
for i, (name, size) in enumerate(ranked):
    segment = 1036 * size / grand
    p.append(f'<rect x="{cursor:.2f}" y="58" width="{segment:.2f}" height="9" fill="{COLORS[i]}"/>')
    cursor += segment
for i, (name, size) in enumerate(ranked):
    col, row = i % 4, i // 4
    x, y = 32 + col * 267, 112 + row * 42
    p.append(f'<circle cx="{x+7}" cy="{y-5}" r="6" fill="{COLORS[i]}"/>')
    p.append(f'<text x="{x+22}" y="{y}" fill="{TEXT}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="19">{escape(name)}  {size/grand*100:.2f}%</text>')
p.append(f'<text x="1068" y="176" text-anchor="end" fill="#5E9B78" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="11">每日自动更新 · 前八项</text>')
write_svg("assets/github-languages.svg", p)

# 3. Contribution totals and streak, sourced from GitHub GraphQL.
today = datetime.now(timezone.utc).date()
start = today - timedelta(days=364)
query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""
result = request("https://api.github.com/graphql", {
    "query": query,
    "variables": {
        "login": USERNAME,
        "from": f"{start.isoformat()}T00:00:00Z",
        "to": f"{today.isoformat()}T23:59:59Z",
    },
})
if result.get("errors"):
    raise RuntimeError("GitHub GraphQL contribution query failed: " + json.dumps(result["errors"]))
calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
days = [d for week in calendar["weeks"] for d in week["contributionDays"]]
counts = {date.fromisoformat(d["date"]): d["contributionCount"] for d in days}
longest = current = 0
for d in sorted(counts):
    if counts[d] > 0:
        current += 1
        longest = max(longest, current)
    else:
        current = 0
# Current streak remains active if the latest contribution was today or yesterday.
last_day = today if counts.get(today, 0) > 0 else today - timedelta(days=1)
streak = 0
cursor_day = last_day
while counts.get(cursor_day, 0) > 0:
    streak += 1
    cursor_day -= timedelta(days=1)
total = calendar["totalContributions"]
p = card_start(495, 195, "GitHub 贡献统计")
p += [
    f'<text x="25" y="34" fill="{GREEN}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="22" font-weight="700">贡献活动</text>',
    f'<text x="470" y="33" text-anchor="end" fill="{MUTED}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="11" letter-spacing="0.5">最近一年</text>',
    '<path d="M165 58 V165 M330 58 V165" stroke="#A8B5AE" stroke-width="1"/>',
    f'<text x="82" y="103" text-anchor="middle" fill="#FFFFFF" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="32" font-weight="700">{total:,}</text>',
    f'<text x="82" y="126" text-anchor="middle" fill="{TEXT}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="12">总贡献数</text>',
    f'<text x="247" y="103" text-anchor="middle" fill="#FFFFFF" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="32" font-weight="700">{streak}</text>',
    f'<text x="247" y="126" text-anchor="middle" fill="{GREEN}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="12" font-weight="700">当前连续贡献</text>',
    f'<text x="412" y="103" text-anchor="middle" fill="#FFFFFF" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="32" font-weight="700">{longest}</text>',
    f'<text x="412" y="126" text-anchor="middle" fill="{TEXT}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="12">最长连续贡献</text>',
    f'<text x="82" y="148" text-anchor="middle" fill="{MUTED}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="10">{start.strftime("%Y年%m月%d日")} 至 {today.strftime("%Y年%m月%d日")}</text>',
    f'<text x="247" y="148" text-anchor="middle" fill="{MUTED}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="11">连续天数</text>',
    f'<text x="412" y="148" text-anchor="middle" fill="{MUTED}" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="11">最近一年</text>',
    f'<text x="470" y="181" text-anchor="end" fill="#5E9B78" font-family="Noto Sans CJK SC,Microsoft YaHei,sans-serif" font-size="8">每日自动更新</text>',
]
write_svg("assets/github-streak.svg", p)
print("Generated all three GitHub profile cards successfully.")
