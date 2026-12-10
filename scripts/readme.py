# Builds README.md out of the generated assets. The README holds no prose: every pixel is an
# SVG, so the whole page follows the two themes and the two widths. Mobile sources come first
# because the browser takes the first <source> that matches.
from datetime import date

from svgkit import esc


def _pic(name, width, alt, phone=True):
    b = '<picture>'
    if phone:
        b += (f'<source media="(prefers-color-scheme: dark) and (max-width: 620px)" srcset="assets/{name}-phone-dark.svg">'
              f'<source media="(max-width: 620px)" srcset="assets/{name}-phone-light.svg">')
    b += (f'<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
          f'<img src="assets/{name}-light.svg" width="{width}" alt="{esc(alt)}"></picture>')
    return b


def _link_pic(name, href, width, alt):
    return f'<a href="{href}">{_pic(name, width, alt)}</a>'


def render(data, P):
    u = data["user"]
    today = date.fromisoformat(data["today"])
    created = date.fromisoformat(u["created_at"][:10])
    years = max(0, today.year - created.year - ((today.month, today.day) < (created.month, created.day)))
    langs = ", ".join(f"{n} {c}" for n, c in data["languages"][:3])
    stars = data["total_stars"]

    out = []
    out.append(_pic("hero", "100%", f"Hi, I'm {P['name']}. {P['tagline']}"))
    out.append("")

    badges = []
    for key in ("linkedin", "github", "email"):
        L = P["links"][key]
        badges.append(f'<a href="{L["url"]}">'
                      f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-{key}-dark.svg">'
                      f'<img src="assets/badge-{key}-light.svg" height="44" alt="{esc(L["label"])}"></picture></a>')
    out.append('<p align="center">')
    out.append("\n".join(badges))
    out.append("</p>")
    out.append("")

    out.append(_pic("board", "100%",
                    f"On GitHub: {u['public_repos']} public repos, {stars} stars earned, "
                    f"main language {data['languages'][0][0] if data['languages'] else 'n/a'}, "
                    f"coding since {u['created_at'][:4]}."))
    out.append("")
    out.append(_pic("langs", "100%",
                    f"Repos pushed in the last two years, by main language: {langs}."))
    out.append("")

    out.append(_pic("label-ship", "100%", "What I build", phone=False))
    out.append("")
    apps = P["apps"]
    for i in range(0, len(apps), 2):
        row = apps[i:i + 2]
        cells = []
        for a in row:
            alt = f"{a['name']}: {a['line']}"
            cells.append(f'<a href="{a["url"] if a.get("url") else "https://github.com/fazlay/" + a["repo"]}">'
                         f'{_pic("app-" + a["id"], "49%", alt)}</a>')
        out.append('<p align="center">')
        out.append("\n".join(cells))
        out.append("</p>")
        out.append("")

    more = [a["name"] for a in apps]
    out.append(f'<p align="center"><sub>Projects: {" · ".join(more)} · full list on '
               f'<a href="https://github.com/fazlay?tab=repositories">GitHub</a></sub></p>')
    out.append("")

    out.append(_pic("label-tools", "100%", "Toolbox", phone=False))
    out.append("")
    out.append(_pic("toolbox", "100%", "Toolbox: " + ", ".join(P["toolbox"])))
    out.append("")
    out.append(_pic("whoami", "100%", P["about"]))
    out.append("")
    out.append('<p align="center"><sub>Drawn as SVG by <code>scripts/build.py</code> · numbers refreshed '
               'every night by a GitHub Action · this file is generated, edit <code>profile.json</code> instead</sub></p>')
    out.append("")
    return "\n".join(out)
