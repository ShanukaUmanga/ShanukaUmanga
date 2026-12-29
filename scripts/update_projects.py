import json
import os
import urllib.request

user = os.environ.get("GITHUB_REPOSITORY_OWNER", "ShanukaUmanga")
api = f"https://api.github.com/users/{user}/repos?sort=updated&per_page=100&type=owner"
headers = {"Accept": "application/vnd.github+json", "User-Agent": "SHANEX-profile-project-refresh"}
token = os.environ.get("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"
request = urllib.request.Request(api, headers=headers)
with urllib.request.urlopen(request, timeout=30) as response:
    repositories = json.load(response)
repositories = [r for r in repositories if not r.get("fork") and r.get("name", "").lower() != user.lower() and not r.get("private", False)]
repositories.sort(key=lambda r: r.get("pushed_at") or r.get("updated_at") or "", reverse=True)
repositories = repositories[:6]
rows = []
for index in range(0, len(repositories), 2):
    cells = []
    for repo in repositories[index:index + 2]:
        title = repo.get("name", "Project").replace("-", " ").replace("_", " ")
        description = (repo.get("description") or "A project from my creative and development journey.").replace("|", " ").replace("<", "").replace(">", "")
        cells.append('<td width="50%" valign="top">\n\n' + f'### {title}\n\n{description}\n\n[View repository →]({repo["html_url"]})\n\n</td>')
    if len(cells) == 1:
        cells.append('<td width="50%" valign="top"></td>')
    rows.append("<tr>\n" + "\n".join(cells) + "\n</tr>")
project_table = "<table>\n" + "\n".join(rows) + "\n</table>" if rows else "No public repositories are available to feature yet."
path = "README.md"
content = open(path, encoding="utf-8").read()
start, end = "<!-- AUTO-PROJECTS:START -->", "<!-- AUTO-PROJECTS:END -->"
if start not in content or end not in content:
    raise RuntimeError("Project markers are missing from README.md")
before, remainder = content.split(start, 1)
_, after = remainder.split(end, 1)
updated = before + start + "\n" + project_table + "\n" + end + after
open(path, "w", encoding="utf-8").write(updated)
