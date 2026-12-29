#!/usr/bin/env python3
"""Builds every SVG and README.md for github.com/ShanukaUmanga.
Edit the SETTINGS block, commit, and the workflow rebuilds everything."""
import base64, io, json, math, os, random, urllib.request
from html import escape

# ---------------- SETTINGS ----------------
USER = "ShanukaUmanga"
HANDLE = "umangashanuka"
NAME = "Shanuka Umanga"
ROLES = ["Creative Designer", "Web Developer", "UI / UX Explorer",
         "Founder of SHANEX STUDIO", "Digital Creator"]
# pixel words: A-Z and space only, 8 characters maximum
WORDS = ["SHANUKA", "UMANGA", "SHANEX", "STUDIO", "DESIGN", "UI UX", "BRANDING",
         "WEB DEV", "CREATOR", "EDITING", "JS CODE", "WA BOTS", "LEARNING"]
SOCIAL = [("Instagram", f"https://www.instagram.com/{HANDLE}", "#F472B6"),
          ("Facebook", f"https://www.facebook.com/{HANDLE}", "#60A5FA"),
          ("LinkedIn", f"https://www.linkedin.com/in/{HANDLE}", "#22D3EE")]

BG, CARD, LINE, TEXT, MUTED = "#0B1020", "#111831", "#263056", "#F4F6FF", "#B4BCE0"
C = ["#22D3EE", "#A78BFA", "#F472B6", "#FBBF24", "#34D399", "#60A5FA"]
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"

# used only until the GitHub API answers
SEED = [
    ("SHANEX-STUDIO-Chrome-Experience", "HTML", "SHANEX STUDIO project"),
    ("Shanexbot", "JavaScript", "WhatsApp bot project"),
    ("Shanex-Test", "HTML", "My testing WhatsApp bot"),
    ("SHANEXUP1", "JavaScript", ""), ("SHANEXUP2", "", ""), ("SHANEXUP3", "JavaScript", ""),
]


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}" font-family="{FONT}">{body}</svg>')


def save(name, content):
    with open(name, "w", encoding="utf-8") as f:
        f.write(content)


def cycle(attr, colors, dur):
    vals = ";".join(colors + colors[:1])
    return f'<animate attributeName="{attr}" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'


def rot(i):
    return C[i % 6:] + C[:i % 6]


def panel(w, h, seed=1, stars=40, r=20):
    """shared theme background: navy card, drifting aurora, twinkling stars"""
    rnd = random.Random(seed)
    out = [f'<defs><clipPath id="p"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>']
    for i in range(3):
        out.append(f'<radialGradient id="a{i}"><stop offset="0" stop-color="{C[i]}" stop-opacity=".28">'
                   f'{cycle("stop-color", rot(i), 37 + i * 12)}</stop>'
                   f'<stop offset="1" stop-color="{C[i]}" stop-opacity="0"/></radialGradient>')
    out.append(f'</defs><g clip-path="url(#p)"><rect width="{w}" height="{h}" fill="{BG}"/>')
    for i, (x, y) in enumerate([(.12, .1), (.62, .95), (.93, .15)]):
        out.append(f'<circle cx="{x*w:.0f}" cy="{y*h:.0f}" r="{max(h, 220)*.8:.0f}" fill="url(#a{i})">'
                   f'<animateTransform attributeName="transform" type="translate" '
                   f'values="0 0;{60-i*55} {20-i*14};0 0" dur="{17+i*6}s" repeatCount="indefinite"/></circle>')
    for _ in range(stars):
        d = rnd.uniform(3, 8)
        out.append(f'<circle cx="{rnd.uniform(8, w-8):.0f}" cy="{rnd.uniform(8, h-8):.0f}" '
                   f'r="{rnd.uniform(.7, 1.8):.1f}" fill="#fff" opacity=".2">'
                   f'<animate attributeName="opacity" values=".1;.9;.1" dur="{d:.1f}s" '
                   f'begin="-{rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>')
    out.append(f'</g><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="none" '
               f'stroke="{LINE}" stroke-width="2"/>')
    return "".join(out)


# ---------------- PHOTO ----------------
def make_cutout():
    """photo.jpg / photo.png in the repo, otherwise the GitHub avatar -> cutout.png"""
    try:
        from rembg import remove, new_session
        from PIL import Image, ImageOps
        src = next((p for p in ("photo.png", "photo.jpg", "photo.jpeg") if os.path.exists(p)), None)
        if src:
            img = Image.open(src)
        else:
            raw = urllib.request.urlopen(f"https://github.com/{USER}.png?size=460", timeout=30).read()
            img = Image.open(io.BytesIO(raw))
        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((900, 900))
        out = remove(img, session=new_session("u2net_human_seg"), post_process_mask=True)
        out = out.crop(out.getchannel("A").getbbox())
        out.thumbnail((560, 640))
        out.save("cutout.png", optimize=True)
    except Exception as e:
        print("cutout skipped:", e)


# ---------------- HERO ----------------
def hero():
    w, h = 900, 360
    b = [panel(w, h, 3, 60)]
    b.append(f'<defs><linearGradient id="n" gradientUnits="userSpaceOnUse" x1="40" x2="560">'
             f'<stop offset="0" stop-color="{C[0]}">{cycle("stop-color", C, 23)}</stop>'
             f'<stop offset=".5" stop-color="{C[1]}">{cycle("stop-color", rot(2), 31)}</stop>'
             f'<stop offset="1" stop-color="{C[2]}">{cycle("stop-color", rot(4), 41)}</stop></linearGradient>'
             f'<clipPath id="face"><path d="M565 -20H855V190A145 145 0 0 1 565 190Z"/></clipPath></defs>')
    b.append(f'<text x="44" y="98" fill="{MUTED}" font-size="26">Hi there, I\'m</text>')
    b.append(f'<text x="40" y="166" fill="url(#n)" font-size="54" font-weight="800">{NAME}</text>')
    # roles: letters light up one by one, slowly, in changing colours
    step, total = 6.0, 6.0 * len(ROLES)
    for i, role in enumerate(ROLES):
        b.append(f'<text x="44" y="220" font-size="30" font-weight="700" xml:space="preserve">')
        for j, ch in enumerate(role):
            a = (i * step + j * .09) / total
            z = (i * step + step - .9) / total
            keys = f"0;{a:.4f};{a + .7/total:.4f};{z:.4f};{z + .8/total:.4f};1"
            b.append(f'<tspan fill="{C[(i+j)%6]}" fill-opacity="0">{escape(ch)}'
                     f'<animate attributeName="fill-opacity" values="0;0;1;1;0;0" keyTimes="{keys}" '
                     f'dur="{total}s" repeatCount="indefinite"/>'
                     f'{cycle("fill", rot(i+j), 19 + (j % 5) * 2)}</tspan>')
        b.append('</text>')
    b.append(f'<text x="44" y="272" fill="{TEXT}" font-size="20">Building meaningful digital experiences</text>'
             f'<text x="44" y="300" fill="{TEXT}" font-size="20">through design and technology · Sri Lanka</text>')
    # portrait
    b.append(f'<circle cx="710" cy="190" r="145" fill="{CARD}"/>')
    for k, (rad, dur, dash) in enumerate([(151, 26, "250 90"), (162, 40, "4 22")]):
        col = C[k * 2]
        b.append(f'<circle cx="710" cy="190" r="{rad}" fill="none" stroke="{col}" stroke-width="{4-k}" '
                 f'stroke-dasharray="{dash}" stroke-linecap="round">{cycle("stroke", rot(k*2), 17+k*8)}'
                 f'<animateTransform attributeName="transform" type="rotate" from="{k*360} 710 190" '
                 f'to="{360-k*360} 710 190" dur="{dur}s" repeatCount="indefinite"/></circle>')
    if os.path.exists("cutout.png"):
        data = base64.b64encode(open("cutout.png", "rb").read()).decode()
        b.append(f'<g clip-path="url(#face)"><image x="570" y="28" width="280" height="308" '
                 f'preserveAspectRatio="xMidYMax meet" href="data:image/png;base64,{data}"/></g>')
    else:
        b.append(f'<text x="710" y="226" text-anchor="middle" fill="url(#n)" font-size="104" '
                 f'font-weight="800">SU</text>')
    save("hero.svg", svg(w, h, "".join(b), f"{NAME} - Creative Designer and Developer"))


# ---------------- PIXEL WORDS (53 x 7, same as the contribution graph) ----------------
GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "G": "01111 10000 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100", "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "F": "11111 10000 10000 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "Z": "11111 00001 00010 00100 01000 10000 11111",
}
COLS, ROWS, CELL, PITCH, X0, Y0 = 53, 7, 13, 16, 27, 62


def pixels(word):
    width = sum(3 if ch == " " else 6 for ch in word) - 1
    x, pts = (COLS - width) // 2, []
    for ch in word:
        if ch == " ":
            x += 3
            continue
        for y, row in enumerate(GLYPHS[ch].split()):
            pts += [(x + dx, y) for dx, bit in enumerate(row) if bit == "1"]
        x += 6
    return sorted(pts)


def words():
    w, h = 900, 200
    rnd = random.Random(7)
    frames = [pixels(s) for s in WORDS]
    n = max(map(len, frames)) + 12
    tracks = []  # per particle: list of (x, y, visible)
    for f in frames:
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in f]
        spare = [(x, y, .28) for x, y in rnd.sample(free, n - len(f))]
        cells = [(x, y, 1) for x, y in f]
        # spread the spare "stars" evenly through the particle list
        for s in spare:
            cells.insert(rnd.randrange(len(cells) + 1), s)
        tracks.append(cells)
    hold, step = 5.0, 7.5
    total = step * len(WORDS)
    keys, splines = [], []
    for i in range(len(WORDS)):
        keys += [i * step / total, (i * step + hold) / total]
        splines += ["0 0 1 1", ".45 0 .2 1"]
    keys.append(1)
    kt, ks = ";".join(f"{k:.4f}" for k in keys), ";".join(splines)

    b = [panel(w, h, 11, 30)]
    b.append(f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="{X0}" x2="{X0+COLS*PITCH}" y1="0" y2="0">')
    for i, (off, dur) in enumerate([(0, 71), (.33, 97), (.66, 113), (1, 83)]):
        b.append(f'<stop offset="{off}" stop-color="{C[i]}">{cycle("stop-color", rot(i), dur)}</stop>')
    b.append('</linearGradient>')
    # the moving squares are a mask; one colour wash shows through, so letters stay readable
    b.append(f'<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">')
    for p in range(n):
        pos, op = [], []
        for i in range(len(WORDS)):
            x, y, o = tracks[i][p]
            o = 1 if o == 1 else .16
            pos += [f"{x*PITCH} {y*PITCH}"] * 2
            op += [str(o)] * 2
        pos.append(pos[0])
        op.append(op[0])
        x, y, o = tracks[0][p]
        common = f'keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"'
        tw = rnd.uniform(3, 7)
        b.append(f'<g transform="translate({x*PITCH} {y*PITCH})" opacity="{op[0]}">'
                 f'<animateTransform attributeName="transform" type="translate" values="{";".join(pos)}" '
                 f'calcMode="spline" keySplines="{ks}" {common}/>'
                 f'<animate attributeName="opacity" values="{";".join(op)}" {common}/>'
                 f'<rect x="{X0}" y="{Y0}" width="{CELL}" height="{CELL}" rx="3" fill="#fff">'
                 f'<animate attributeName="fill-opacity" values="1;.78;1" dur="{tw:.1f}s" repeatCount="indefinite"/>'
                 f'</rect></g>')
    b.append('</mask></defs>')
    b.append(f'<text x="{X0}" y="38" fill="{TEXT}" font-size="20" font-weight="700">What I do, one square at a time</text>')
    for x in range(COLS):
        for y in range(ROWS):
            b.append(f'<rect x="{X0+x*PITCH}" y="{Y0+y*PITCH}" width="{CELL}" height="{CELL}" rx="3" fill="#161F3D"/>')
    b.append(f'<rect x="{X0}" y="{Y0}" width="{COLS*PITCH}" height="{ROWS*PITCH}" fill="url(#g)" mask="url(#m)"/>')
    save("words.svg", svg(w, h, "".join(b), "Animated pixel words: " + ", ".join(WORDS)))


# ---------------- ABOUT / SKILLS / BUTTONS / FOOTER ----------------
def about():
    items = ["Creative designer", "Exploring web development", "UI / UX and digital products",
             "Founder of SHANEX STUDIO", "Always learning and improving", "Based in Sri Lanka"]
    b = [panel(900, 220, 5, 30),
         f'<text x="36" y="48" fill="{TEXT}" font-size="26" font-weight="800">About me</text>']
    for i, t in enumerate(items):
        x, y = 36 + (i % 2) * 440, 94 + (i // 2) * 46
        b.append(f'<circle cx="{x+9}" cy="{y-7}" r="7" fill="{C[i]}">{cycle("fill", rot(i), 21+i*3)}'
                 f'<animate attributeName="r" values="5;9;5" dur="{3+i*.4}s" repeatCount="indefinite"/></circle>'
                 f'<text x="{x+30}" y="{y}" fill="{TEXT}" font-size="21">{t}</text>')
    save("about.svg", svg(900, 220, "".join(b), "About me: " + ", ".join(items)))


def skills():
    rows = [("Development", [("HTML5", 120), ("CSS3", 110), ("JavaScript", 160), ("Git", 90), ("GitHub", 125)]),
            ("Design", [("Graphic Design", 182), ("UI / UX", 112), ("Branding", 128),
                        ("Photo Editing", 166), ("Social Media", 166)])]
    b = [panel(900, 260, 9, 30),
         f'<text x="36" y="46" fill="{TEXT}" font-size="26" font-weight="800">Skills and technologies</text>']
    k = 0
    for r, (label, chips) in enumerate(rows):
        y = 70 + r * 92
        b.append(f'<text x="36" y="{y+12}" fill="{MUTED}" font-size="18">{label}</text>')
        x = 36
        for name, width in chips:
            col = C[k % 6]
            b.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" '
                     f'dur="4s" begin="-{k*.45:.2f}s" repeatCount="indefinite"/>'
                     f'<rect x="{x}" y="{y+26}" width="{width}" height="44" rx="22" fill="{CARD}" stroke="{col}" '
                     f'stroke-width="2.5">{cycle("stroke", rot(k), 24+k)}</rect>'
                     f'<text x="{x+width/2}" y="{y+55}" text-anchor="middle" fill="{TEXT}" font-size="19" '
                     f'font-weight="600">{name}</text></g>')
            x += width + 14
            k += 1
    save("skills.svg", svg(900, 260, "".join(b), "Skills: HTML5, CSS3, JavaScript, Git, GitHub, design"))


def buttons():
    for i, (name, _, col) in enumerate(SOCIAL):
        body = (f'<rect x="3" y="3" width="274" height="78" rx="20" fill="{BG}" stroke="{col}" stroke-width="3">'
                f'{cycle("stroke", [col] + rot(i*2), 18+i*4)}</rect>'
                f'<circle cx="34" cy="42" r="8" fill="{col}"><animate attributeName="r" values="6;11;6" '
                f'dur="{2.8+i*.5}s" repeatCount="indefinite"/></circle>'
                f'<text x="58" y="37" fill="{TEXT}" font-size="23" font-weight="800">{name}</text>'
                f'<text x="58" y="63" fill="{MUTED}" font-size="17">@{HANDLE}</text>')
        save(f"btn-{name.lower()}.svg", svg(280, 84, body, f"{name} @{HANDLE}"))


def footer():
    b = [panel(900, 140, 21, 45)]
    for i, (dur, y, o) in enumerate([(14, 104, .35), (19, 116, .3)]):
        d = f"M-900 {y}" + "".join(f" q112.5 {-28 if k%2==0 else 28} 225 0" for k in range(8)) + " V140 H-900Z"
        b.append(f'<g clip-path="url(#p)"><path d="{d}" fill="{C[i]}" opacity="{o}">{cycle("fill", rot(i), 27+i*8)}'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;900 0" dur="{dur}s" '
                 f'repeatCount="indefinite"/></path></g>')
    b.append(f'<text x="450" y="62" text-anchor="middle" fill="{TEXT}" font-size="27" font-weight="800">'
             f'Keep Learning. Keep Creating. Keep Building.</text>'
             f'<text x="450" y="94" text-anchor="middle" fill="{MUTED}" font-size="17">© {NAME} · SHANEX STUDIO</text>')
    save("footer.svg", svg(900, 140, "".join(b), "Keep Learning. Keep Creating. Keep Building."))


# ---------------- LIVE DATA ----------------
def api(url, payload=None):
    head = {"User-Agent": USER, "Accept": "application/vnd.github+json"}
    if os.getenv("GITHUB_TOKEN"):
        head["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    data = json.dumps(payload).encode() if payload else None
    with urllib.request.urlopen(urllib.request.Request(url, data, head), timeout=30) as r:
        return json.load(r)


def repos():
    """public repositories only, newest work first"""
    if os.getenv("GITHUB_TOKEN"):
        try:
            data = api(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed&type=owner")
            found = [(r["name"], r["language"] or "", r["description"] or "") for r in data
                     if not r["fork"] and not r["private"] and r["name"].lower() != USER.lower()]
            if found:
                return found[:6]
        except Exception as e:
            print("repo list failed:", e)
    return SEED


def cards():
    out = repos()
    for i, (name, lang, desc) in enumerate(out):
        col = C[i % 6]
        short = lambda s, n: s if len(s) <= n else s[:n-1] + "…"
        size = 22 if len(name) <= 26 else 18
        body = (panel(440, 130, 30+i, 12, 16) +
                f'<rect x="20" y="22" width="6" height="86" rx="3" fill="{col}">{cycle("fill", rot(i), 20+i*3)}</rect>'
                f'<text x="42" y="48" fill="{TEXT}" font-size="{size}" font-weight="800">{escape(short(name, 33))}</text>'
                f'<text x="42" y="78" fill="{MUTED}" font-size="17">{escape(short(desc or "Open to view the code", 46))}</text>'
                f'<circle cx="49" cy="102" r="7" fill="{col}"><animate attributeName="opacity" values="1;.3;1" '
                f'dur="3s" repeatCount="indefinite"/></circle>'
                f'<text x="64" y="108" fill="{TEXT}" font-size="16">{escape(lang or "Project")}</text>')
        save(f"card-{i+1}.svg", svg(440, 130, body, name))
    return [r[0] for r in out]


def activity():
    """real contribution calendar; only drawn when GitHub returns data"""
    if not os.getenv("GITHUB_TOKEN"):
        return os.path.exists("activity.svg")
    try:
        q = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
             "totalContributions weeks{contributionDays{contributionCount weekday}}}}}}")
        cal = api("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})
        cal = cal["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    except Exception as e:
        print("activity failed:", e)
        return os.path.exists("activity.svg")
    weeks = cal["weeks"][-53:]
    top = max((d["contributionCount"] for wk in weeks for d in wk["contributionDays"]), default=1) or 1
    b = [panel(900, 200, 17, 25),
         f'<text x="{X0}" y="38" fill="{TEXT}" font-size="20" font-weight="700">'
         f'{cal["totalContributions"]} contributions in the last year</text>']
    for x, wk in enumerate(weeks):
        for d in wk["contributionDays"]:
            n, y = d["contributionCount"], d["weekday"]
            attrs = f'x="{X0+x*PITCH}" y="{Y0+y*PITCH}" width="{CELL}" height="{CELL}" rx="3"'
            if not n:
                b.append(f'<rect {attrs} fill="#1A2344"/>')
                continue
            level = .45 + .55 * math.sqrt(n / top)
            b.append(f'<rect {attrs} fill="{C[x//9%6]}" fill-opacity="{level:.2f}">{cycle("fill", rot(x//9), 31)}'
                     f'<animate attributeName="fill-opacity" values="{level:.2f};.25;{level:.2f}" dur="5s" '
                     f'begin="-{(x+y)*.12:.2f}s" repeatCount="indefinite"/></rect>')
    save("activity.svg", svg(900, 200, "".join(b), "Contribution activity"))
    return True


def readme(names, has_activity):
    img = lambda f, alt: f'<img src="./{f}" width="100%" alt="{alt}"/>'
    out = ['<div align="center">', "", img("hero.svg", NAME), ""]
    out.append(" ".join(f'<a href="{url}"><img src="./btn-{n.lower()}.svg" width="31%" alt="{n}"/></a>'
                        for n, url, _ in SOCIAL))
    out += ["", img("words.svg", "What I do"), "", img("about.svg", "About me"), "",
            img("skills.svg", "Skills"), "", "### 🚀 Latest projects", ""]
    out.append("\n".join(f'<a href="https://github.com/{USER}/{n}"><img src="./card-{i+1}.svg" width="49%" '
                         f'alt="{n}"/></a>' for i, n in enumerate(names)))
    if has_activity:
        out += ["", img("activity.svg", "Contribution activity")]
    out += ["", img("footer.svg", "Keep building"), "", "</div>", ""]
    save("README.md", "\n".join(out))


if __name__ == "__main__":
    make_cutout()
    hero()
    words()
    about()
    skills()
    buttons()
    footer()
    readme(cards(), activity())
    print("done")
