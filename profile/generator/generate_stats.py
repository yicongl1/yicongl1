#!/usr/bin/env python3
"""Generate a self-hosted GitHub profile stats card (no third-party stats service)."""
import json
import os
import urllib.request
from datetime import datetime, timezone
from xml.sax.saxutils import escape

USERNAME = "yicongl1"
API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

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

# Count repositories owned by the profile, including forks, but exclude archived repos.
active_repos = [r for r in repos if not r.get("archived", False)]
stars = sum(r.get("stargazers_count", 0) for r in active_repos)
forks = sum(r.get("forks_count", 0) for r in active_repos)
public_repos = user.get("public_repos", len(repos))
followers = user.get("followers", 0)

def fmt(value):
    return f"{value:,}"

metrics = [
    ("PUBLIC REPOSITORIES", fmt(public_repos)),
    ("TOTAL STARS", fmt(stars)),
    ("TOTAL FORKS", fmt(forks)),
    ("FOLLOWERS", fmt(followers)),
]

width, height = 495, 195
cells = [(25, 82), (260, 82), (25, 150), (260, 150)]
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="GitHub statistics for {USERNAME}">',
    '<rect width="495" height="195" rx="12" fill="#020A07"/>',
    '<rect x="1" y="1" width="493" height="193" rx="11" fill="none" stroke="#12452D"/>',
    '<text x="25" y="34" fill="#00E676" font-family="Arial, sans-serif" font-size="19" font-weight="700">GitHub Statistics</text>',
    '<text x="470" y="33" text-anchor="end" fill="#83C99D" font-family="Arial, sans-serif" font-size="9" letter-spacing="1.5">LYC6 / LIVE DATA</text>',
    '<path d="M25 49 H470" stroke="#145A38" stroke-width="1"/>',
]
for (label, value), (x, y) in zip(metrics, cells):
    parts.append(f'<text x="{x}" y="{y}" fill="#C9F7D5" font-family="Arial, sans-serif" font-size="11" letter-spacing="1">{escape(label)}</text>')
    parts.append(f'<text x="{x}" y="{y+31}" fill="#FFFFFF" font-family="Arial, sans-serif" font-size="25" font-weight="700">{escape(value)}</text>')
parts.extend([
    '<text x="470" y="181" text-anchor="end" fill="#5E9B78" font-family="Arial, sans-serif" font-size="9">AUTO-UPDATED DAILY</text>',
    '</svg>',
])
os.makedirs("assets", exist_ok=True)
with open("assets/github-stats.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(parts) + "\n")
print(f"Generated stats card: repos={public_repos}, stars={stars}, forks={forks}, followers={followers}")
