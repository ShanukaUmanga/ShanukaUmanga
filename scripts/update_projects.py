import json
import os
import urllib.request

user = os.environ.get("GITHUB_REPOSITORY_OWNER", "ShanukaUmanga")
api = f"https://api.github.com/users/{user}/repos?sort=updated&per_page=100&type=owner"
headers = {"Accept": "application/vnd.github+json", "User-Agent": "SHANEX-profile-refresh"}
token = os.environ.get("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"
req = urllib.request.Request(api, headers=headers)
with urllib.request.urlopen(req, timeout=30) as response:
    repos = json.load(response)

repos = [r for r in repos if not r.get("fork") and not r.get("private", False) and r.get("name", "").lower() != user.lower()]
repos.sort(key=lambda r: r.get("pushed_at") or r.get("updated_at") or "", reverse=True)
repos = repos[:6]
rows = []
for i in range(0, len(repos), 2):
    cells = []
    for r in repos[i:i+2]:
        name = r.get("name", "Project").replace("-", " ").replace("_", " ")
        desc = (r.get("description") or "A project from my creative and development journey.").replace("|", " ").replace("<", "").replace(">", "")
        cells.append(f'<td width="50%" valign="top">\n\n### {name}\n\n{desc}\n\n[View repository →]({r["html_url"]})\n\n</td>')
    if len(cells) == 1:
        cells.append('<td width="50%" valign="top"></td>')
    rows.append("<tr>\n" + "\n".join(cells) + "\n</tr>")
table = "<table>\n" + "\n".join(rows) + "\n</table>" if rows else "No public repositories found."
path = "README.md"
content = open(path, encoding="utf-8").read()
start, end = "<!-- AUTO-PROJECTS:START -->", "<!-- AUTO-PROJECTS:END -->"
if start not in content or end not in content:
    raise RuntimeError("README project markers not found")
before, rest = content.split(start, 1)
_, after = rest.split(end, 1)
open(path, "w", encoding="utf-8").write(before + start + "\n" + table + "\n" + end + after)
