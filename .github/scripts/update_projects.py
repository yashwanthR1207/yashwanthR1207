"""Auto-sync ALL public GitHub repositories of yashwanthR1207 into README.md with real tech stack stickers."""
import urllib.request
import urllib.parse
import json
import re
import os

USERNAME = "yashwanthR1207"
EXCLUDE_NAMES = {"yashwanthr1207", "179readme"}
EXCLUDE_FORKS = False  # Include all repos; forks labeled explicitly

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
    "raspberry pi": "raspberrypi",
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
        if EXCLUDE_FORKS and r.get("fork"):
            continue
        langs = make_request(r["languages_url"]) or {}
        r["languages"] = langs
        out.append(r)
    return out

def classify_repo(repo):
    n = (repo["name"] + " " + (repo.get("description") or "")).lower()
    if any(k in n for k in ["robo", "rc-car", "rc car", "sumo", "soccer", "flysky"]):
        return "ROBOTICS & CONTROL"
    if any(k in n for k in ["esp", "iot", "aiot", "sensor", "godown", "smart-home", "smart home", "led-blink", "arduino", "water-level", "hazard", "relay", "nodemcu", "node-mcu", "gridmesh", "bluetooth", "bluthooth"]):
        return "IOT, EMBEDDED & HARDWARE"
    return "WEB, FULL-STACK & SOFTWARE"

def pretty_name(raw):
    cleaned = raw.replace("-", " ").replace("_", " ").strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned if any(c.isupper() for c in cleaned) else cleaned.title()

def build_stack_html(repo):
    langs = repo.get("languages") or {}
    total = sum(langs.values())
    parts = []
    if total > 0:
        for lang, b in sorted(langs.items(), key=lambda x: -x[1]):
            pct = (b / total) * 100.0
            if pct < 1.0:
                continue
            icon = SKILL_ICON_MAP.get(lang.lower())
            if icon:
                parts.append(
                    f'<img src="https://skillicons.dev/icons?i={icon}&theme=dark" height="22" alt="{lang}" title="{lang} ({pct:.1f}%)" align="middle" /> '
                    f'<sub>{pct:.0f}%</sub>'
                )
            else:
                lbl = urllib.parse.quote(lang.upper())
                parts.append(
                    f'<img src="https://img.shields.io/badge/{lbl}-{pct:.0f}%25-2a2a2a?style=flat-square&labelColor=181818" height="20" align="middle" />'
                )
    if not parts:
        # Infer clean sticker for empty/doc hardware repos based on repo name
        n = repo["name"].lower()
        if "esp32" in n or "esp-32" in n or "esp-now" in n or "espnow" in n or "esp" in n:
            parts.append('<img src="https://skillicons.dev/icons?i=arduino&theme=dark" height="22" alt="ESP / Arduino" align="middle" /> <sub>ESP</sub>')
        elif "arduino" in n:
            parts.append('<img src="https://skillicons.dev/icons?i=arduino&theme=dark" height="22" alt="Arduino" align="middle" /> <sub>INO</sub>')
        else:
            parts.append('<code>REPO</code>')

    if repo.get("fork"):
        parts.append('<img src="https://img.shields.io/badge/FORK-181818?style=flat-square" height="18" align="middle" />')
    stars = repo.get("stargazers_count", 0)
    if stars > 0:
        parts.append(f'<img src="https://img.shields.io/badge/%E2%98%85-{stars}-2a2a2a?style=flat-square&labelColor=181818" height="18" align="middle" />')
    return "&nbsp; ".join(parts)

def generate_markdown(repos):
    order = ["IOT, EMBEDDED & HARDWARE", "ROBOTICS & CONTROL", "WEB, FULL-STACK & SOFTWARE"]
    groups = {k: [] for k in order}
    for r in repos:
        groups[classify_repo(r)].append(r)

    chunks = []
    for grp in order:
        items = groups[grp]
        if not items:
            continue
        # Sort by stars desc, live homepage desc, then latest push
        items.sort(key=lambda r: (r.get("stargazers_count", 0), 1 if r.get("homepage") else 0, r.get("pushed_at") or ""), reverse=True)
        chunks.append(f"#### `[{len(items):02d}]` {grp}\n")
        chunks.append("<table>")
        chunks.append('  <tr>')
        chunks.append('    <th align="left">Repository</th>')
        chunks.append('    <th align="left">Tech Stack</th>')
        chunks.append('    <th align="center">Links</th>')
        chunks.append('  </tr>')
        for r in items:
            name = pretty_name(r["name"])
            url = r["html_url"]
            desc = (r.get("description") or "").replace("\n", " ").strip()
            if desc:
                if len(desc) > 90:
                    desc = desc[:87].rstrip() + "..."
                name_cell = f'<b><a href="{url}">{name}</a></b><br /><sub>{desc}</sub>'
            else:
                name_cell = f'<b><a href="{url}">{name}</a></b>'
            stack_cell = build_stack_html(r)
            hp = (r.get("homepage") or "").strip()
            link_parts = [f'<a href="{url}"><img src="https://img.shields.io/badge/REPO-181818?style=flat-square" height="20" alt="Repo" /></a>']
            if hp:
                link_parts.append(f'<a href="{hp}"><img src="https://img.shields.io/badge/LIVE-2a2a2a?style=flat-square&color=4ade80&labelColor=181818" height="20" alt="Live" /></a>')
            chunks.append("  <tr>")
            chunks.append(f"    <td>{name_cell}</td>")
            chunks.append(f"    <td>{stack_cell}</td>")
            chunks.append(f'    <td align="center">{" ".join(link_parts)}</td>')
            chunks.append("  </tr>")
        chunks.append("</table>\n")
    return "\n".join(chunks).strip()

def update_readme(markdown):
    with open("README.md", "r", encoding="utf-8") as f:
        content = f.read()
    start_marker = "<!-- PROJECTS:START -->"
    end_marker = "<!-- PROJECTS:END -->"
    pattern = f"{start_marker}.*?{end_marker}"
    replacement = f"{start_marker}\n{markdown}\n{end_marker}"
    new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new_content)

if __name__ == "__main__":
    repos = get_repos()
    if repos:
        update_readme(generate_markdown(repos))
        print(f"Updated README with all {len(repos)} public GitHub repos.")
    else:
        print("No repos fetched; leaving README untouched.")
