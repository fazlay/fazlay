# Tiny SVG kit: design tokens, base64-embedded font subsets, text measuring, and the
# sticker shapes every card is built from. An SVG shown through <img> cannot load
# external fonts, so fonts MUST be embedded - that is what embed() is for.
#
# Keep any change here in sync with the design: this file is the whole "design system".
import base64, io, json, os, re
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools import subset

HERE = os.path.dirname(os.path.abspath(__file__))
TOK = json.load(open(os.path.join(HERE, "tokens.json"), encoding="utf8"))

# key: (family name in the SVG, weight, file)
FONTS = {
    "p400": ("FP", 400, "Poppins-Regular.ttf"),
    "p500": ("FP", 500, "Poppins-Medium.ttf"),
    "p600": ("FP", 600, "Poppins-SemiBold.ttf"),
    "p700": ("FP", 700, "Poppins-Bold.ttf"),
    "m400": ("FM", 400, "DMMono-Regular.ttf"),
    "m500": ("FM", 500, "DMMono-Medium.ttf"),
}
_tt = {k: TTFont(os.path.join(HERE, "fonts", f)) for k, (_, _, f) in FONTS.items()}
_face_cache = {}


def esc(s):
    return escape(s)


def text_width(s, font, size):
    """Rendered advance width of s, without a shaping engine. Good enough for layout."""
    tt = _tt[font]
    cmap, hmtx, upm = tt.getBestCmap(), tt["hmtx"], tt["head"].unitsPerEm
    w = 0
    for ch in s:
        g = cmap.get(ord(ch))
        w += hmtx[g][0] if g else upm * 0.55
    return w * size / upm


def wrap(s, font, size, maxw):
    words, lines, cur = s.split(" "), [], ""
    for word in words:
        t = (cur + " " + word).strip()
        if not cur or text_width(t, font, size) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(s, font, size, maxw):
    """Largest size <= size at which s fits in maxw."""
    while size > 8 and text_width(s, font, size) > maxw:
        size -= 1
    return size


def _subset_b64(key, chars):
    path = os.path.join(HERE, "fonts", FONTS[key][2])
    f = TTFont(path, recalcTimestamp=False)  # stable bytes for stable diffs
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(set(chars))) + " ")
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def embed(text, keys=("p400", "p500", "p600", "p700", "m400", "m500")):
    """<style> block with exactly the characters in `text`, one face per weight."""
    cache_key = (text, tuple(keys))
    if cache_key in _face_cache:
        return _face_cache[cache_key]
    css = []
    for k in keys:
        fam, weight, _ = FONTS[k]
        b64 = _subset_b64(k, text)
        css.append(
            f"@font-face{{font-family:{fam};font-weight:{weight};font-display:swap;"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}"
        )
    out = "<style>" + "".join(css) + "</style>"
    _face_cache[cache_key] = out
    return out


def mix(a, b, t):
    """t of colour a over colour b, like CSS color-mix."""
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02x}" for x, y in zip(a, b))


def rgba(hex_color, alpha):
    return "rgba(%d,%d,%d,%.3f)" % (
        int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16), alpha
    )


# ---------------------------------------------------------------- shapes

def card(x, y, w, h, t, fill=None, stroke=None, r=18, shadow=True, dash=None):
    """A sticker card: offset shadow block behind a rounded rect."""
    out = ""
    if shadow:
        out += f'<rect x="{x + 6}" y="{y + 7}" width="{w}" height="{h}" rx="{r}" fill="{t["shadow"]}"/>'
    s = stroke or t["line"]
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or t["card"]}" '
            f'stroke="{s}" stroke-width="2"{d}/>')
    return out


def text(x, y, s, size, fill, font="p500", anchor="start", opacity=1.0, tracking=None):
    ls = f' letter-spacing="{tracking}"' if tracking is not None else ""
    op = f' opacity="{opacity}"' if opacity != 1.0 else ""
    # xml:space keeps the indentation of code lines and runs of spaces in prose
    return (f'<text x="{x}" y="{y}" font-family="{FONTS[font][0]}" font-size="{size}" '
            f'font-weight="{FONTS[font][1]}" fill="{fill}" text-anchor="{anchor}" xml:space="preserve"{op}{ls}>'
            f'{esc(s)}</text>')


def chip_width(label, size=13, padx=10):
    return text_width(label, "m500", size) + padx * 2



def chip(x, y, label, t, tone="primary", size=13, padx=10, h=26):
    fill, fg = {
        "primary": (t["primarySoft"], t["primary"]),
        "accent": (t["accentSoft"], t["accent"]),
        "warm": (t["warmSoft"], t["warm"]),
        "line": (t["card"], t["muted"]),
    }[tone]
    w = chip_width(label, size, padx)
    out = (f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" '
           f'fill="{fill}" stroke="{t["line"]}" stroke-width="1.5"/>')
    out += text(x + w / 2, y + h / 2 + size * 0.36, label, size, fg, "m500", "middle")
    return out, w


def chips_row(x, y, labels, t, gap=8, tones=None, size=13, h=26, padx=10):
    out, cur = "", x
    for i, lab in enumerate(labels):
        tone = (tones or ["primary"] * len(labels))[i % len(tones or [1])]
        s, w = chip(cur, y, lab, t, tone, size, h=h, padx=padx)
        out += s
        cur += w + gap
    return out, cur


def pill(x, y, label, t, fill, fg, size=12, padx=12, h=24):
    w = text_width(label, "m500", size) + padx * 2
    out = f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}"/>'
    out += text(x + w / 2, y + h / 2 + size * 0.36, label, size, fg, "m500", "middle")
    return out, w


def dot(x, y, r, fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'


def bar(x, y, w, h, frac, fill, track):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{track}"/>'
    out += f'<rect x="{x}" y="{y}" width="{max(h, w * frac):.1f}" height="{h}" rx="{h / 2}" fill="{fill}"/>'
    return out


def document(w, h, body, t, text_for_fonts=None):
    """Full SVG. Fonts are subset to exactly the characters and weights drawn in `body`."""
    if text_for_fonts is None:
        text_for_fonts = "".join(re.findall(r">([^<]*)</text>", body))
    used = {(fam, int(wt)) for fam, wt in re.findall(r'font-family="(F[PM])"[^>]*font-weight="(\d+)"', body)}
    keys = [k for k, (fam, wt, _) in FONTS.items() if (fam, wt) in used] or ["p400"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img">'
        f'{embed(text_for_fonts, keys)}'
        f'<rect width="{w}" height="{h}" fill="{t["bg"]}" fill-opacity="0"/>'
        f'{body}</svg>'
    )
