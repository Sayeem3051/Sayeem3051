#!/usr/bin/env python3
"""Refresh profile/data.json from the GitHub API (run by GitHub Actions)."""
import json, os, pathlib, urllib.request, collections

USER = os.environ.get("GITHUB_USER", "Sayeem3051")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = pathlib.Path(__file__).parent

def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-refresh",
        **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

user = get(f"https://api.github.com/users/{USER}")
repos, page = [], 1
while True:
    batch = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&page={page}")
    repos += batch
    if len(batch) < 100:
        break
    page += 1

own = [r for r in repos if not r["fork"] and not r["private"]]
langs = collections.Counter(r["language"] for r in own if r["language"])
total = sum(langs.values()) or 1
top = langs.most_common(5)
data = {
    "public_repos": user["public_repos"],
    "original_projects": len(own),
    "forks_of_others": max(user["public_repos"] - len(own), 0),
    "followers": user["followers"],
    "following": user["following"],
    "stars_earned": sum(r["stargazers_count"] for r in own),
    "forks_earned": sum(r["forks_count"] for r in own),
    "languages": [[name, round(count * 100 / total)] for name, count in top],
}
(HERE / "data.json").write_text(json.dumps(data, indent=2) + "\n")
print("refreshed:", data)
