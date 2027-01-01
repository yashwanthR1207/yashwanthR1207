import urllib.request
import urllib.parse
import json
import re
import os

USERNAME = "yashwanthR1207"
EXCLUDE_FORKS = True

# Featured 3D-rendered showcase repos (displayed separately in the Project Schematics grid)
FEATURED_REPOS = {
    "yashwanthr1207",
    "inventory-qr",
    "inventory-management-system",
    "aiot-plant-detection-",
    "iotautomations",
    "robo-sumo-version-1",
    "robosoccer-version1",
    "iot-based-intelligent-godown-automation-and-safety-system",
    "smart-home-automation-system-using-esp8266",
    "hazard-node-to-base-node-sensordata",
}

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

def make_request(url):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github.v3+json")
    if GITHUB_TOKEN:
        req.add_header("Authorization", f"token {GITHUB_TOKEN}")
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode())
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def get_repos():
    url = f"https://api.github.com/users/{USERNAME}/repos?type=public&sort=updated&per_page=100"
    repos = make_request(url)
    if not repos:
        return []
    if EXCLUDE_FORKS:
        repos = [repo for repo in repos if not repo.get("fork")]
    return [repo for repo in repos if repo["name"].lower() not in FEATURED_REPOS]

def blueprint_badge(label, value="", color="2a2a2a", label_color="181818"):
    l = urllib.parse.quote(label.upper())
    if value:
        v = urllib.parse.quote(value.upper())
        return f'<img src="https://img.shields.io/badge/{l}-{v}-{color}?style=flat-square&labelColor={label_color}" height="20" align="middle" />'
    return f'<img src="https://img.shields.io/badge/{l}-{color}?style=flat-square" height="20" align="middle" />'

def format_stack(repo):
    parts = []
    lang = repo.get("language")
    if lang:
        parts.append(blueprint_badge("LANG", lang, color="3a3a3a", label_color="181818"))
    for topic in repo.get("topics", [])[:2]:
        parts.append(blueprint_badge(topic.replace("-", " "), color="2a2a2a"))
    stars = repo.get("stargazers_count", 0)
    if stars > 0:
        parts.append(blueprint_badge("STARS", str(stars), color="4ade80", label_color="181818"))
    if not parts:
        parts.append("<code>HARDWARE / DOCS</code>")
    return " ".join(parts)

def generate_markdown(repos):
    # Prioritize repos with live demos, descriptions, or stars; keep table compact (top 14)
    repos_sorted = sorted(
        repos,
        key=lambda r: (
            1 if r.get("homepage") else 0,
            r.get("stargazers_count", 0),
            1 if r.get("description") else 0,
            r.get("pushed_at", ""),
        ),
        reverse=True,
    )
    shown = [r for r in repos_sorted if r["name"].lower() not in {"179readme"}][:14]

    lines = [
        "<table>",
        "  <tr>",
        '    <th align="left">Repository</th>',
        '    <th align="left">Notes</th>',
        '    <th align="left">Stack &amp; Links</th>',
        "  </tr>",
    ]
    for repo in shown:
        raw_name = repo["name"].replace("-", " ").replace("_", " ").strip()
        name = raw_name if any(c.isupper() for c in raw_name) else raw_name.title()
        url = repo["html_url"]
        desc = (repo.get("description") or "Engineering & embedded systems repository.").replace("\n", " ").strip()
        if len(desc) > 95:
            desc = desc[:92].rstrip() + "..."
        stack_html = format_stack(repo)
        homepage = (repo.get("homepage") or "").strip()
        if homepage:
            stack_html += f' <a href="{homepage}">{blueprint_badge("LIVE", "DEMO", color="2a2a2a", label_color="181818")}</a>'

        lines.append("  <tr>")
        lines.append(f'    <td><b><a href="{url}">{name}</a></b></td>')
        lines.append(f"    <td><sub>{desc}</sub></td>")
        lines.append(f"    <td>{stack_html}</td>")
        lines.append("  </tr>")
    lines.append("</table>")
    return "\n".join(lines)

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
        markdown = generate_markdown(repos)
        update_readme(markdown)
        print(f"Updated README with {len(repos)} additional repos.")
    else:
        print("No repos returned; leaving README untouched.")
