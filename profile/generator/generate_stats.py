#!/usr/bin/env python3
"""Generate self-hosted GitHub profile stats and language cards."""
import json
import os
import urllib.request
from collections import defaultdict
from xml.sax.saxutils import escape

USERNAME = "yicongl1"
API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
COLORS = ["#00E676", "#FF6B35", "#4DA3FF", "#B388FF", "#FFD166", "#EF476F", "#06D6A0", "#9B5DE5"]

def api_get(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "lyc6-profile-stats",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

user = api_get(f"{API}/users/{USERNAME}")
repos = []
page = 1
while True:
    batch = api_get(f"{API}/users/{USERNAME}/repos?type=owner&per_page=100&page={page}&sort=updated")
    if not batch:
        break
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1

active_repos = [r for r in repos if not r.get("archived", False)]
stars = sum(r.get("stargazers_count", 0) for r in active_repos)
forks = sum(r.get("forks_count", 0) for r in active_repos)
metrics = [
    ("PUBLIC REPOSITORIES", f'{user.get("public_repos", len(repos)):,}'),
    ("TOTAL STARS", f"{stars:,}"),
    ("TOTAL FORKS", f"{forks:,}"),
    ("FOLLOWERS", f'{user.get("followers", 0):,}'),
]

# Compact 2x2 card for the upper-left slot.
parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="495" height="195" viewBox="0 0 495 195" role="img" aria-label="GitHub statistics">',
    '<rect width="495" height="195" rx="12" fill="#020A07"/>',
    '<rect x="1" y="1" width="493" height="193" rx="11" fill="none" stroke="#12452D"/>',
    '<text x="25" y="34" fill="#00E676" font-family="Arial,sans-serif" font-size="19" font-weight="700">GitHub Statistics</text>',
    '<text x="470" y="33" text-anchor="end" fill="#83C99D" font-family="Arial,sans-serif" font-size="9" letter-spacing="1.5">LYC6 / LIVE DATA</text>',
    '<path d="M25 49 H470" stroke="#145A38"/>',
]
cells = [(25, 82), (260, 82), (25, 150), (260, 150)]
for (label, value), (x, y) in zip(metrics, cells):
    parts.append(f'<text x="{x}" y="{y}" fill="#C9F7D5" font-family="Arial,sans-serif" font-size="11" letter-spacing="1">{escape(label)}</text>')
    parts.append(f'<text x="{x}" y="{y+31}" fill="#FFFFFF" font-family="Arial,sans-serif" font-size="25" font-weight="700">{escape(value)}</text>')
parts += [
    '<text x="470" y="181" text-anchor="end" fill="#5E9B78" font-family="Arial,sans-serif" font-size="9">AUTO-UPDATED DAILY</text>',
    '</svg>',
]
os.makedirs("assets", exist_ok=True)
with open("assets/github-stats.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(parts) + "\n")

# Aggregate language bytes across public, non-archived repositories.
totals = defaultdict(int)
for repo in active_repos:
    if repo.get("private"):
        continue
    langs = api_get(repo["languages_url"])
    for name, size in langs.items():
        totals[name] += size

ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)[:8]
grand_total = sum(totals.values()) or 1
width, height = 1100, 190
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Most used programming languages">',
    '<rect width="1100" height="190" rx="12" fill="#020A07"/>',
    '<rect x="1" y="1" width="1098" height="188" rx="11" fill="none" stroke="#12452D"/>',
    '<text x="32" y="38" fill="#00E676" font-family="Arial,sans-serif" font-size="23" font-weight="700">Most Used Languages</text>',
    '<text x="1068" y="36" text-anchor="end" fill="#83C99D" font-family="Arial,sans-serif" font-size="10" letter-spacing="1.5">LYC6 / REPOSITORY DATA</text>',
]
bar_x, bar_y, bar_w = 32, 58, 1036
parts.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="9" rx="4.5" fill="#123B28"/>')
cursor = bar_x
for i, (name, size) in enumerate(ranked):
    segment = bar_w * size / grand_total
    parts.append(f'<rect x="{cursor:.2f}" y="{bar_y}" width="{max(segment, 1):.2f}" height="9" fill="{COLORS[i % len(COLORS)]}"/>')
    cursor += segment

for i, (name, size) in enumerate(ranked):
    col, row = i % 4, i // 4
    x = 32 + col * 267
    y = 112 + row * 42
    pct = size / grand_total * 100
    color = COLORS[i % len(COLORS)]
    parts.append(f'<circle cx="{x+7}" cy="{y-5}" r="6" fill="{color}"/>')
    parts.append(f'<text x="{x+22}" y="{y}" fill="#C9F7D5" font-family="Arial,sans-serif" font-size="16">{escape(name)}  {pct:.2f}%</text>')
parts.append('<text x="1068" y="176" text-anchor="end" fill="#5E9B78" font-family="Arial,sans-serif" font-size="9">AUTO-UPDATED DAILY · TOP 8</text>')
parts.append('</svg>')
with open("assets/github-languages.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(parts) + "\n")

print(f"Generated stats and languages cards; languages={len(ranked)}")
