import json
import os
import urllib.request

user = os.environ.get("GITHUB_REPOSITORY_OWNER", "ShanukaUmanga")
api = f"https://api.github.com/users/{user}/repos?sort=updated&per_page=100&type=owner"
headers = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "SHANEX-profile-project-refresh",
}
token = os.environ.get("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"

request = urllib.request.Request(api, headers=headers)
with urllib.request.urlopen(request, timeout=30) as response:
    repositories = json.load(response)

repositories = [
    repo for repo in repositories
    if not repo.get("fork")
    and repo.get("name", "").lower() != user.lower()
]
repositories.sort(
    key=lambda repo: repo.get("pushed_at") or repo.get("updated_at") or "",
    reverse=True,
)
repositories = repositories[:6]

rows = []
for index in range(0, len(repositories), 2):
    cells = []
    for repo in repositories[index:index + 2]:
        title = repo["name"].replace("-", " ").replace("_", " ")
        description = (repo.get("description") or "A project in my development journey.").replace("|", " ")
        url = repo["html_url"]
        cells.append(
            f'<td width="50%" valign="top">\n\n'
            f'### {title}\n'
            f'{description}\n\n'
            f'[View repository →]({url})\n\n'
            f'</td>'
        )
    if len(cells) == 1:
        cells.append('<td width="50%" valign="top"></td>')
    rows.append("<tr>\n" + "\n".join(cells) + "\n</tr>")

section = "<table>\n" + "\n".join(rows) + "\n</table>"
readme_path = "README.md"
with open(readme_path, "r", encoding="utf-8") as file:
    content = file.read()

start_marker = "<!-- AUTO-PROJECTS:START -->"
end_marker = "<!-- AUTO-PROJECTS:END -->"
if start_marker not in content or end_marker not in content:
    raise RuntimeError("Project markers are missing from README.md")

before, remainder = content.split(start_marker, 1)
_, after = remainder.split(end_marker, 1)
updated = before + start_marker + "\n" + section + "\n" + end_marker + after

with open(readme_path, "w", encoding="utf-8") as file:
    file.write(updated)
