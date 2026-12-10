# Every card the README shows. Pure functions: (theme, data, profile) -> SVG string.
# No network, no files written here - build.py handles that.
import math
from datetime import date

from svgkit import (TOK, card, chip, chip_width, chips_row, dot, document, fit, mix, pill, text,
                    text_width, wrap, esc)

THEMES = ("light", "dark")


def pal(t):
    return TOK[t]


def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def _years_since(iso, today):
    d = date.fromisoformat(iso[:10])
    return max(0, today.year - d.year - ((today.month, today.day) < (d.month, d.day)))


def _stars(data, repo_name):
    for r in data["repos"]:
        if r["name"].lower() == repo_name.lower():
            return r["stars"]
    return 0


def _lang_of(data, repo_name):
    for r in data["repos"]:
        if r["name"].lower() == repo_name.lower():
            return r["language"]
    return ""


# ------------------------------------------------------------------ hero

CODE = [
    [("kw", "class "), ("id", "Developer"), ("p", "(models.Model):")],
    [("p", '    _name = '), ("str", '"fazlay.rabbi"')],
    [("p", '    stack = '), ("str", '["odoo", "python", "js"]')],
    [],
    [("p", "    def "), ("id", "ship"), ("p", "(self, feature):")],
    [("p", "        "), ("kw", "return"), ("p", " feature"), ("cm", "  # in production")],
]
CODE_COLOR = {"kw": "primary", "id": "ink", "str": "accent", "cm": "muted", "p": "ink"}


def _code_panel(t, x, y, w, h, size=12.5, step=23):
    p = pal(t)
    out = card(x, y, w, h, p, fill=p["bg"], r=14, shadow=False)
    out += text(x + 18, y + 26, "developer.py", 12, p["muted"], "m400")
    out += f'<line x1="{x}" y1="{y + 38}" x2="{x + w}" y2="{y + 38}" stroke="{p["line"]}" stroke-width="1.5"/>'
    cy = y + 60
    for line in CODE:
        cx = x + 18
        for kind, chunk in line:
            out += text(cx, cy, chunk, size, p[CODE_COLOR[kind]], "m400")
            cx += text_width(chunk, "m400", size)
        cy += step
    return out


def hero(t, data, P):
    p = pal(t)
    today = date.fromisoformat(data["today"])
    w, h = 1000, 300
    b = card(0, 0, 988, 286, p, r=22)
    b += text(40, 70, P["kicker"], 13, p["muted"], "m500", tracking=2.4)
    name_size = fit(P["name"], "p700", 74, 540)
    b += text(36, 148, P["name"], name_size, p["ink"], "p700", tracking=-1.5)
    ty = 190
    for line in wrap(P["tagline"], "p400", 18, 540)[:2]:
        b += text(40, ty, line, 18, p["muted"], "p400")
        ty += 26
    px = 40
    for lab, tone in (("since 2016", "primary"),
                      (_plural(data["user"]["public_repos"], "public repo"), "accent"),
                      (f"{_years_since(data['user']['created_at'], today)} yrs shipping", "warm")):
        s, pw = pill(px, 232, lab, p, p[f"{tone}Soft"], p[tone], size=13, h=30, padx=14)
        b += s
        px += pw + 10
    b += _code_panel(t, 616, 44, 344, 198)
    return document(w, h, b, p)


def hero_phone(t, data, P):
    # 440 px wide on purpose: GitHub serves this at ~343 CSS px on a phone, so the type stays
    # readable instead of shrinking to 8 px the way a 640 px canvas would.
    p = pal(t)
    today = date.fromisoformat(data["today"])
    w, h = 440, 240
    b = card(0, 0, 428, 226, p, r=18)
    b += text(22, 40, P["kicker"], 9, p["muted"], "m500", tracking=1.8)
    b += text(20, 90, P["name"], fit(P["name"], "p700", 38, 392), p["ink"], "p700", tracking=-1)
    ty = 118
    for line in wrap(P["tagline"], "p400", 13, 392)[:3]:
        b += text(22, ty, line, 13, p["muted"], "p400")
        ty += 19
    px = 22
    for lab, tone in (("since 2016", "primary"),
                      (_plural(data["user"]["public_repos"], "repo"), "accent"),
                      (f"{_years_since(data['user']['created_at'], today)} yrs", "warm")):
        s, pw = pill(px, ty + 8, lab, p, p[f"{tone}Soft"], p[tone], size=10.5, h=25, padx=11)
        b += s
        px += pw + 7
    return document(w, h, b, p)


# ------------------------------------------------------------------ github board

def _stat(x, y, value, label, p, size=42):
    return (text(x, y, str(value), fit(str(value), "p700", size, 220), p["ink"], "p700", tracking=-1)
            + text(x, y + 30, label, 12, p["muted"], "m500", tracking=1.2))


def board(t, data, P):
    p = pal(t)
    today = date.fromisoformat(data["today"])
    u = data["user"]
    w, h = 1000, 210
    b = card(0, 0, 988, 196, p, r=20)
    b += text(34, 50, "on github", 13, p["muted"], "m500", tracking=2.4)
    b += text(954, 50, "since " + u["created_at"][:7], 12, p["muted"], "m400", anchor="end")
    top_lang = data["languages"][0][0] if data["languages"] else "-"
    cols = [
        (u["public_repos"], "public repos"),
        (data["total_stars"], "stars earned"),
        (top_lang, "main language"),
        (_years_since(u["created_at"], today), "years coding"),
    ]
    for i, (v, lab) in enumerate(cols):
        b += _stat(34 + i * 238, 116, v, lab, p, size=36 if isinstance(v, str) else 44)
    b += f'<line x1="34" y1="158" x2="954" y2="158" stroke="{p["line"]}" stroke-width="1.5"/>'
    b += text(34, 180, "Most of the day-to-day work lives in private repos — the public side is in the cards below.",
              12, p["muted"], "m400")
    return document(w, h, b, p)


def board_phone(t, data, P):
    p = pal(t)
    today = date.fromisoformat(data["today"])
    u = data["user"]
    w, h = 440, 228
    b = card(0, 0, 428, 214, p, r=18)
    b += text(22, 36, "on github", 10, p["muted"], "m500", tracking=1.8)
    b += text(418, 36, "since " + u["created_at"][:7], 9, p["muted"], "m400", anchor="end")
    top_lang = data["languages"][0][0] if data["languages"] else "-"
    cols = [(u["public_repos"], "public repos"), (data["total_stars"], "stars earned"),
            (top_lang, "main language"), (_years_since(u["created_at"], today), "years coding")]
    for i, (v, lab) in enumerate(cols):
        x = 22 + (i % 2) * 198
        y = 86 + (i // 2) * 78
        size = 26 if isinstance(v, str) else 30
        b += text(x, y, str(v), fit(str(v), "p700", size, 176), p["ink"], "p700", tracking=-1)
        b += text(x, y + 20, lab, 9.5, p["muted"], "m500", tracking=1)
    return document(w, h, b, p)


# ------------------------------------------------------------------ languages

def _lang_rows(data, limit=5):
    rows = data["languages"][:limit]
    rest = sum(c for _, c in data["languages"][limit:])
    total = sum(c for _, c in data["languages"]) or 1
    out = [(n, c) for n, c in rows]
    if rest:
        out.append(("other", rest))
    return out, total


def languages(t, data, P):
    p = pal(t)
    w, h = 1000, 168
    rows, total = _lang_rows(data)
    colors = [p["primary"], p["accent"], p["warm"], mix(p["primary"], p["ink"], 0.45),
              mix(p["accent"], p["warm"], 0.5), p["muted"]]
    b = card(0, 0, 988, 154, p, r=20)
    b += text(34, 44, "what I write", 13, p["muted"], "m500", tracking=2.4)
    b += text(954, 44, f"{data.get('langs_repos', 0)} repos, {data.get('langs_window', '')}", 12,
              p["muted"], "m400", anchor="end")
    x, y, bw, bh, gap = 34, 62, 920, 20, 3
    for i, (_, c) in enumerate(rows):
        seg = bw * c / total - gap
        b += f'<rect x="{x:.1f}" y="{y}" width="{max(seg, 3):.1f}" height="{bh}" rx="6" fill="{colors[i]}"/>'
        x += seg + gap
    lx, ly = 34, 116
    for i, (name, c) in enumerate(rows):
        b += dot(lx + 5, ly - 4, 5, colors[i])
        b += text(lx + 18, ly, name, 12, p["ink"], "m500")
        pct = f"{round(100 * c / total)}%"
        lx += 18 + text_width(name, "m500", 12) + 8
        b += text(lx, ly, pct, 12, p["muted"], "m400")
        lx += text_width(pct, "m400", 12) + 30
    return document(w, h, b, p)


def languages_phone(t, data, P):
    p = pal(t)
    rows, total = _lang_rows(data, 4)
    colors = [p["primary"], p["accent"], p["warm"], mix(p["primary"], p["ink"], 0.45),
              mix(p["accent"], p["warm"], 0.5), p["muted"]]
    w, h = 440, 186
    b = card(0, 0, 428, 172, p, r=18)
    b += text(22, 34, "what I write", 10, p["muted"], "m500", tracking=1.8)
    b += text(418, 34, f"{data.get('langs_repos', 0)} repos · 2 yrs", 9, p["muted"], "m400", anchor="end")
    x, y, bw, bh, gap = 22, 46, 396, 14, 3
    for i, (_, c) in enumerate(rows):
        seg = bw * c / total - gap
        b += f'<rect x="{x:.1f}" y="{y}" width="{max(seg, 3):.1f}" height="{bh}" rx="5" fill="{colors[i]}"/>'
        x += seg + gap
    lx, ly = 22, 92
    for i, (name, c) in enumerate(rows):
        item_w = 18 + text_width(name, "m500", 10.5) + 8 + text_width("100%", "m400", 10.5) + 18
        if lx + item_w > 412:
            lx, ly = 22, ly + 24
        b += dot(lx + 4, ly - 3.5, 4, colors[i])
        b += text(lx + 14, ly, name, 10.5, p["ink"], "m500")
        lx += 14 + text_width(name, "m500", 10.5) + 6
        pct = f"{round(100 * c / total)}%"
        b += text(lx, ly, pct, 10.5, p["muted"], "m400")
        lx += text_width(pct, "m400", 10.5) + 16
    return document(w, h, b, p)


# ------------------------------------------------------------------ label

def label(t, title, meta):
    p = pal(t)
    w, h = 1000, 56
    tw = text_width(title, "m500", 14)
    x0, x1 = 34, 954
    b = text(x0, 26, title, 14, p["ink"], "m500", tracking=2.6)
    b += (f'<line x1="{x0 + tw + 18}" y1="21" x2="{x1 - text_width(meta, "m400", 12) - 14}" y2="21" '
          f'stroke="{p["line"]}" stroke-width="1.5"/>')
    b += text(x1, 26, meta, 12, p["muted"], "m400", anchor="end")
    return document(w, h, b, p)


def label_phone(t, title, meta):
    p = pal(t)
    w, h = 440, 46
    tw = text_width(title, "m500", 10.5)
    x0, x1 = 22, 418
    b = text(x0, 24, title, 10.5, p["ink"], "m500", tracking=1.8)
    b += (f'<line x1="{x0 + tw + 12}" y1="20" x2="{x1 - text_width(meta, "m400", 9) - 10}" y2="20" '
          f'stroke="{p["line"]}" stroke-width="1.5"/>')
    b += text(x1, 24, meta, 9, p["muted"], "m400", anchor="end")
    return document(w, h, b, p)


# ------------------------------------------------------------------ app card

def _star_icon(x, y, r, fill):
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{x + rr * math.cos(ang) * -1:.2f},{y - rr * math.sin(ang):.2f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def app(t, a, data, P, phone=False):
    p = pal(t)
    stars = _stars(data, a["repo"]) if a.get("repo") else None
    lang = _lang_of(data, a["repo"]) if a.get("repo") else ""
    tone = a.get("tone", "primary")
    mono = (a["name"][0] if a["name"] else "?").upper()

    if phone:
        # Narrow on purpose: GitHub keeps width="49%" on mobile, so a 440 px card would shrink to
        # ~7 px type. At 240 px the same 49% still lands around 9-11 px.
        w, h = 240, 140
        b = card(0, 0, 232, 126, p, r=14)
        b += text(14, 27, a["name"], fit(a["name"], "p600", 15, 204), p["ink"], "p600")
        ty = 48
        for line in wrap(a["line"], "p400", 11.5, 204)[:3]:
            b += text(14, ty, line, 11.5, p["muted"], "p400")
            ty += 14
        tags = [lang] if lang else []
        tags += a.get("chips", [])
        s, _ = chips_row(14, 84, [x for x in tags if x], p, gap=4, size=9, h=19, padx=8,
                         tones=[tone, "accent", "warm", "line"])
        b += s
        return document(w, h, b, p)

    w, h = 484, 174
    b = card(0, 0, 472, 160, p, r=18)
    b += f'<rect x="22" y="22" width="34" height="34" rx="10" fill="{p[tone + "Soft"]}" stroke="{p[tone]}" stroke-opacity="0.35" stroke-width="1.5"/>'
    b += text(39, 45, mono, 16, p[tone], "p600", anchor="middle")
    name_size = fit(a["name"], "p600", 20, 300)
    b += text(68, 45, a["name"], name_size, p["ink"], "p600")
    if stars is not None:
        lab = f"{stars}"
        pw = 24 + text_width(lab, "m500", 11)
        b += f'<rect x="{450 - pw}" y="27" width="{pw}" height="24" rx="12" fill="{p["line"]}"/>'
        b += _star_icon(450 - pw + 13, 39, 5.5, p["muted"])
        b += text(450 - pw + 23, 43, lab, 11, p["muted"], "m500")
    ty = 84
    for line in wrap(a["line"], "p400", 13.5, 424)[:2]:
        b += text(22, ty, line, 13.5, p["muted"], "p400")
        ty += 20
    tags = [lang] if lang else []
    tags += a.get("chips", [])
    s, _ = chips_row(22, 120, [x for x in tags if x], p, gap=6, size=11, h=24,
                     tones=[tone, "accent", "warm", "line"])
    b += s
    return document(w, h, b, p)


# ------------------------------------------------------------------ toolbox

def _chip_rows(items, maxw, size=13, padx=10, gap=8):
    rows, cur, used = [], [], 0
    for it in items:
        cw = chip_width(it, size, padx)
        if cur and used + gap + cw > maxw:
            rows.append(cur)
            cur, used = [], 0
        cur.append(it)
        used += (gap if used else 0) + cw
    if cur:
        rows.append(cur)
    return rows


def toolbox(t, P, phone=False):
    p = pal(t)
    items = P["toolbox"]
    tones = ["primary", "accent", "warm", "line"]
    if phone:
        rows = _chip_rows(items, 396, size=10.5, padx=9, gap=6)
        w, h = 440, 44 + len(rows) * 32 + 14
        b = card(0, 0, 428, h - 14, p, r=18)
        b += text(22, 32, "toolbox", 9.5, p["muted"], "m500", tracking=1.8)
        y = 44
        for row in rows:
            x = 22
            for it in row:
                i = items.index(it)
                s, cw = chip(x, y, it, p, tones[i % 4], size=10.5, h=25, padx=9)
                b += s
                x += cw + 6
            y += 32
        return document(w, h, b, p)

    rows = _chip_rows(items, 920)
    w, h = 1000, 132 + len(rows[1:]) * 38
    b = card(0, 0, 988, h - 14, p, r=20)
    b += text(34, 44, "toolbox", 13, p["muted"], "m500", tracking=2.4)
    y = 58
    for row in rows:
        x = 34
        for it in row:
            i = items.index(it)
            s, cw = chip(x, y, it, p, tones[i % 4], size=13, h=30)
            b += s
            x += cw + 8
        y += 38
    return document(w, h, b, p)


# ------------------------------------------------------------------ whoami

def whoami(t, data, P, phone=False):
    p = pal(t)
    if phone:
        lines = wrap(P["about"], "p400", 12.5, 396)[:8]
        w = 440
        h = 52 + len(lines) * 19 + 20
        b = card(0, 0, 428, h - 14, p, r=18)
        b += text(22, 32, "$ whoami", 10.5, p["accent"], "m500")
        ty = 60
        for line in lines:
            b += text(22, ty, line, 12.5, p["ink"], "p400")
            ty += 19
        return document(w, h, b, p)
    w, h = 1000, 150
    b = card(0, 0, 988, 136, p, r=20)
    b += text(34, 44, "$ whoami", 14, p["accent"], "m500")
    ty = 78
    for line in wrap(P["about"], "p400", 17, 900)[:3]:
        b += text(34, ty, line, 17, p["ink"], "p400")
        ty += 26
    return document(w, h, b, p)


# ------------------------------------------------------------------ badges

def badge(t, lbl, tone="primary", size=44):
    p = pal(t)
    pad = 20
    tw = text_width(lbl, "m500", 14)
    w = tw + pad * 2 + 10
    fg = p[tone] if tone in p else p["ink"]
    soft = p.get(tone + "Soft", p["bg"])
    b = (f'<rect x="1" y="1" width="{w - 2}" height="{size - 2}" rx="{(size - 2) / 2}" '
         f'fill="{soft}" stroke="{p["line"]}" stroke-width="1.5"/>')
    b += dot(pad, size / 2, 4, fg)
    b += text(pad + 12, size / 2 + 5, lbl, 14, fg, "m500")
    return document(w, size, b, p), w
