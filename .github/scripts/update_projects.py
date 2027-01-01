"""Auto-sync all public GitHub repositories of yashwanthR1207 in a minimal, clean layout."""
import urllib.request
import json
import re
import os

USERNAME = "yashwanthR1207"
EXCLUDE_NAMES = {"yashwanthr1207", "179readme"}
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

SKILL_ICON_MAP = {
    "c++": "cpp",
    "c": "c",
    "python": "python",
    "javascript": "js",
    "typescript": "ts",
    "html": "html",
    "css": "css",
    "arduino": "arduino",
    "plpgsql": "postgres",
    "sql": "postgres",
    "shell": "bash",
    "java": "java",
    "c#": "cs",
    "php": "php",
    "vue": "vue",
    "react": "react",
    "nodejs": "nodejs",
    "docker": "docker",
    "linux": "linux",
    "ros": "ros",
    "matlab": "matlab",
}

def make_request(url):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github.v3+json")
    req.add_header("User-Agent", "yashwanthR1207-readme-sync")
    if GITHUB_TOKEN:
        req.add_header("Authorization", f"token {GITHUB_TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def get_repos():
    url = f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=pushed&per_page=100"
    repos = make_request(url)
    if not repos:
        return []
    out = []
    for r in repos:
        if r["name"].lower() in EXCLUDE_NAMES:
            continue
        r["languages"] = make_request(r["languages_url"]) or {}
        out.append(r)
    return out

def classify(repo):
    n = (repo["name"] + " " + (repo.get("description") or "")).lower()
    if any(k in n for k in ["robo", "rc-car", "rc car", "sumo", "soccer", "flysky"]):
        return "ROBOTICS"
    if any(k in n for k in ["esp", "iot", "aiot", "sensor", "godown", "smart-home", "smart home", "led-blink", "arduino", "water-level", "hazard", "relay", "nodemcu", "node-mcu", "gridmesh", "bluetooth", "bluthooth"]):
        return "IOT & HARDWARE"
    return "WEB & SOFTWARE"

def pretty_name(raw):
    s = re.sub(r"\s+", " ", raw.replace("-", " ").replace("_", " ").strip())
    return s if any(c.isupper() for c in s) else s.title()

def stack_icons(repo):
    langs = repo.get("languages") or {}
    total = sum(langs.values())
    icons = []
    if total > 0:
        for lang, b in sorted(langs.items(), key=lambda x: -x[1]):
            if (b / total) < 0.02:
                continue
            ic = SKILL_ICON_MAP.get(lang.lower())
            if ic and ic not in icons:
                icons.append(ic)
    if not icons:
        n = repo["name"].lower()
        if any(k in n for k in ["esp", "arduino"]):
            icons.append("arduino")
    if icons:
        return f'<img src="https://skillicons.dev/icons?i={",".join(icons)}&theme=dark" height="20" align="middle" alt="{",".join(icons)}" />'
    return "<code>—</code>"

def generate_markdown(repos):
    order = ["IOT & HARDWARE", "ROBOTICS", "WEB & SOFTWARE"]
    groups = {k: [] for k in order}
    for r in repos:
        groups[classify(r)].append(r)

    chunks = []
    for grp in order:
        items = groups[grp]
        if not items:
            continue
        items.sort(key=lambda r: (r.get("stargazers_count", 0), 1 if r.get("homepage") else 0, r.get("pushed_at") or ""), reverse=True)
        chunks.append(f"**{grp}** ({len(items)})\n")
        chunks.append("| Repository | Stack | Live |")
        chunks.append("| :--- | :--- | :---: |")
        for r in items:
            name = pretty_name(r["name"])
            url = r["html_url"]
            tags = ""
            if r.get("stargazers_count", 0) > 0:
                tags += f" `★ {r['stargazers_count']}`"
            if r.get("fork"):
                tags += " `fork`"
            hp = (r.get("homepage") or "").strip()
            live = f"[↗]({hp})" if hp else "—"
            chunks.append(f"| [{name}]({url}){tags} | {stack_icons(r)} | {live} |")
        chunks.append("")
    return "\n".join(chunks).strip()

def update_readme(markdown):
    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()
    pattern = r"<!-- PROJECTS:START -->.*?<!-- PROJECTS:END -->"
    replacement = f"<!-- PROJECTS:START -->\n{markdown}\n<!-- PROJECTS:END -->"
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(re.sub(pattern, replacement, content, flags=re.DOTALL))

if __name__ == "__main__":
    repos = get_repos()
    if repos:
        update_readme(generate_markdown(repos))
        print(f"Updated README with {len(repos)} repos.")
    else:
        print("No repos fetched; leaving README untouched.")
