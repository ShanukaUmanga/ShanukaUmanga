import json
import os
import urllib.request
from datetime import datetime

user = os.environ.get("GITHUB_REPOSITORY_OWNER", "ShanukaUmanga")
repo = os.environ.get("GITHUB_REPOSITORY", f"{user}/{user}")
token = os.environ.get("GITHUB_TOKEN", "")
url = f"https://api.github.com/users/{user}/repos?sort=updated&per_page=100&type=owner"
headers = {"Accept": "application/vnd.github+json", "User-Agent": "SHANEX-profile-updater"}
if token:
    headers["Authorization"] = f"Bearer {token}"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req, timeout=30) as response:
    repos = json.load(response)

skip = {user.lower()}
repos = [r for r in repos if not r.get("fork") and r["name"].lower() not in skip]
repos.sort(key=lambda r: r.get("pushed_at") or r.get("updated_at") or "", reverse=True)
chosen = repos[:6]

cards = []
for i in range(0, len(chosen), 2):
    pair = chosen[i:i+2]
    row = []
    for r in pair:
        name = r["name"].replace("-", " ").replace("_", " ")
        desc = (r.get("description") or "A project in my development journey.").replace("|", " ")
        row.append(f'<td width="50%" valign="top">\n\n### {name}\n{desc}\n\n[View repository →]({r["html_url"]})\n\n</td>')
    if len(row) == 1:
        row.append('<td width="50%"></td>')
    cards.append("<tr>\n" + "\n".join(row) + "\n</tr>")
section = "<table>\n" + "\n".join(cards) + "\n</table>" if cards else "No public projects found yet."

path = "README.md"
with open(path, encoding="utf-8") as f:
    content = f.read()
start = "<!-- AUTO-PROJECTS:START -->"
end = "<!-- AUTO-PROJECTS:END -->"
if start in content and end in content:
    before, rest = content.split(start, 1)
    _, after = rest.split(end, 1)
    content = before + start + "\n" + section + "\n" + end + after
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
