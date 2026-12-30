"""Draws snake.svg, streak.svg and languages.svg into out/ from data/days.json and data/repos.json."""
import json, collections, datetime as dt
F = json.load(open("scripts/fonts.json"))
TODAY = dt.date.today().isoformat()
days = [d for d in json.load(open("data/days.json")) if d["date"] <= TODAY]
D = dt.date.fromisoformat
FONT = "".join(f"@font-face{{font-family:{k};src:url({v}) format('woff2');font-weight:300 800}}" for k, v in F.items())
TXT = ".n{font:800 92px Changa,sans-serif;fill:#fff9eb;letter-spacing:-1px}.o{fill:#ff8739}.t{font:600 30px Grotesk,sans-serif;fill:#fff9eb}.m{font:500 24px Grotesk,sans-serif;fill:#bbcafa}"
def page(w, h, label, body, css="", font=True, glow=".5"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><style>{FONT + TXT if font else ""}{css}</style>'
            f'<defs><radialGradient id="g" cx=".5" cy="{glow}" r=".6"><stop offset="0" stop-color="#1d2778"/><stop offset=".5" stop-color="#10164a"/><stop offset="1" stop-color="#06081b"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="#06081b"/><rect width="{w}" height="{h}" fill="url(#g)"/>{body}</svg>')
# streaks
runs, start, prev = [], None, None
for d in days:
    if d["contributionCount"]:
        start = start or d["date"]; prev = d["date"]
    elif start: runs.append((start, prev)); start = None
if start: runs.append((start, prev))
ln = lambda r: (D(r[1]) - D(r[0])).days + 1
best, cur = max(runs, key=ln), runs[-1]
live = (D(TODAY) - D(cur[1])).days <= 1  # today may still be empty
now = ln(cur) if live else 0
total, first = sum(d["contributionCount"] for d in days), min(d["date"] for d in days if d["contributionCount"])
f = lambda s, y=True: D(s).strftime("%b %-d, %Y" if y else "%b %-d")
c = lambda x, y, k, s: f'<text class="{k}" x="{x}" y="{y}" text-anchor="middle">{s}</text>'
import math
flame = '<path transform="translate(640 62) scale(1.5)" fill="#ff8739" d="M2-22C4-12 14-8 14 4 14 13 8 18 0 18S-14 13-14 4c0-6 3-9 5-13 1 4 3 5 4 6C-6-10-3-17 2-22z"/><path transform="translate(640 74) scale(.75)" fill="#ffbd4c" d="M2-22C4-12 14-8 14 4 14 13 8 18 0 18S-14 13-14 4c0-6 3-9 5-13 1 4 3 5 4 6C-6-10-3-17 2-22z"/>'
R, gapa = 96, 24
a1, a2 = math.radians(-90 + gapa), math.radians(270 - gapa)
ring = f'<path fill="none" stroke="#77ffed" stroke-width="10" stroke-linecap="round" d="M{640+R*math.cos(a1):.1f} {158+R*math.sin(a1):.1f}A{R} {R} 0 1 1 {640+R*math.cos(a2):.1f} {158+R*math.sin(a2):.1f}"/>'
b = (c(224, 190, "n o", f"{total:,}") + c(224, 262, "t", "contributions") + c(224, 304, "m", f"since {f(first)}") + ring + flame + c(640, 190, "n", now) + c(640, 304, "t", "days in a row now") + (c(640, 344, "m", f"{f(cur[0], False)} to {f(cur[1], False)}") if live else "")
     + c(1056, 190, "n", ln(best)) + c(1056, 262, "t", "days, longest streak") + c(1056, 304, "m", f"{f(best[0])} to {f(best[1])}"))
open("out/streak.svg", "w").write(page(1280, 384, f"{total:,} contributions since {f(first)}. {now} days in a row now. Longest streak {ln(best)} days.", b))
# languages: the main language of every project
hide = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Blade", "Shell", "Dockerfile", "Batchfile", "Makefile", "Assembly", "Vue", "Svelte", "Astro", "MDX", "PLpgSQL", "GLSL", "EJS"}
n = collections.Counter()
for r in json.load(open("data/repos.json")):
    if r["name"].endswith("-unsaved") or r["name"] == "pokeemerald-first-person": continue  # copies, and a game that is mostly the work of others
    l = [e["node"]["name"] for e in r["languages"]["edges"] if e["node"]["name"] not in hide]
    if l: n[l[0]] += 1
top = n.most_common(8); s = sum(n.values())
col = ["#ff8739", "#6f7cff", "#ffbd4c", "#77ffed", "#a86bff", "#ff6250", "#c2fff4", "#dde0fa"]
x, bar, leg = 72, "", ""
W = 1136; tot = sum(v for _, v in top)
for i, (k, v) in enumerate(top):
    w = W * v / tot
    bar += f'<rect x="{x:.1f}" y="66" width="{w + .5:.1f}" height="34" fill="{col[i]}"/>'; x += w
    lx, ly = 72 + (i % 4) * 290, 172 + (i // 4) * 84
    leg += f'<circle cx="{lx + 11}" cy="{ly - 10}" r="11" fill="{col[i]}"/><text class="t" x="{lx + 36}" y="{ly}">{k}</text><text class="m" x="{lx + 36}" y="{ly + 32}">{v} project{"s" if v > 1 else ""}</text>'
open("out/languages.svg", "w").write(page(1280, 336, "Main language by number of projects: " + ", ".join(f"{k} {v}" for k, v in top), f'<clipPath id="c"><rect x="72" y="66" width="{W}" height="34" rx="17"/></clipPath><g clip-path="url(#c)">{bar}</g>{leg}'))
# snake
last = D(TODAY); sun = last - dt.timedelta((last.weekday() + 1) % 7); begin = sun - dt.timedelta(7 * 52)
year = [d for d in days if D(d["date"]) >= begin]
P, S, OX, OY = 22, 17, 57, 62
lv = {"NONE": "#1a2158", "FIRST_QUARTILE": "#3a47c9", "SECOND_QUARTILE": "#7d88ff", "THIRD_QUARTILE": "#ff8739", "FOURTH_QUARTILE": "#ffc65c"}
cells = {divmod((D(d["date"]) - begin).days, 7): d["contributionLevel"] for d in year}
path = [(-7, 0)] + [(w, r if w % 2 == 0 else 6 - r) for w in range(53) for r in range(7)] + [(60, 6)]
dist, L = {}, 0
pts = [(path[0], 0)]
for p, q in zip(path, path[1:]):
    L += abs(p[0] - q[0]) + abs(p[1] - q[1]); dist[q] = L; pts.append((q, L))
SEC, RUN = 48, .95
corner = [pts[0]] + [b_ for a_, b_, c_ in zip(pts, pts[1:], pts[2:]) if (b_[0][0] - a_[0][0] != 0) != (c_[0][0] - b_[0][0] != 0)] + [pts[-1]]
pc = lambda l: l / L * RUN * 100
kf = "@keyframes s{" + "".join(f"{pc(l):.2f}%{{transform:translate({OX + p[0] * P}px,{OY + p[1] * P}px)}}" for p, l in corner) + f"100%{{transform:translate({OX + 60 * P}px,{OY + 6 * P}px)}}}}"
css, grid = kf, ""
for i, ((w, r), k) in enumerate(sorted(cells.items())):
    cls = ""
    if k != "NONE":
        a = pc(dist[(w, r)])
        css += f"@keyframes c{i}{{0%,{a:.2f}%{{fill:{lv[k]}}}{a + .1:.2f}%,98%{{fill:#1a2158}}}}#c{i}{{animation:c{i} {SEC}s linear infinite}}"
        cls = f' id="c{i}"'
    grid += f'<rect{cls} x="{OX + w * P}" y="{OY + r * P}" width="{S}" height="{S}" rx="4" fill="{lv[k]}"/>'
step = SEC * RUN / L
sn = ""
for i in range(6, -1, -1):
    z = S + 3 - i * 1.3
    o = (S - z) / 2
    face = f'<circle cx="5.5" cy="7" r="2.3" fill="#06081b"/><circle cx="11.5" cy="7" r="2.3" fill="#06081b"/>' if i == 0 else ""
    sn += f'<g class="s" style="animation-delay:{i * step * .8:.3f}s"><rect x="{o:.1f}" y="{o:.1f}" width="{z:.1f}" height="{z:.1f}" rx="6" fill="{"#77ffed" if i == 0 else "#4fd6cf"}"/>{face}</g>'
css += f".s{{transform:translate(-200px,0);animation:s {SEC}s linear infinite}}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"
open("out/snake.svg", "w").write(page(1280, 272, "A snake eats my GitHub contributions of the past year.", grid + sn, css, font=False))
print(total, now, ln(best), top)
