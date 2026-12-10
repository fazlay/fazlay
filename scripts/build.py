# Entry point. `python scripts/build.py` fetches the public data, draws every SVG into assets/
# and writes README.md. `--offline` uses scripts/fixtures/data.json (no network).
#
# A source that fails falls back to the value saved in scripts/state.json, so a bad night never
# publishes a blank card. Exit code 1 means "something was stale" - the workflow surfaces that.
import argparse, json, os, sys

import cards
from svgkit import TOK

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPTS)
ASSETS = os.path.join(ROOT, "assets")
KB_LIMIT_WARN = 150


def load(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf8") as f:
        return json.load(f)


def make_assets(data, P):
    """name -> svg string, for both themes."""
    out = {}
    for t in cards.THEMES:
        out[f"hero-{t}.svg"] = cards.hero(t, data, P)
        out[f"hero-phone-{t}.svg"] = cards.hero_phone(t, data, P)
        out[f"board-{t}.svg"] = cards.board(t, data, P)
        out[f"board-phone-{t}.svg"] = cards.board_phone(t, data, P)
        out[f"langs-{t}.svg"] = cards.languages(t, data, P)
        out[f"langs-phone-{t}.svg"] = cards.languages_phone(t, data, P)
        out[f"toolbox-{t}.svg"] = cards.toolbox(t, P)
        out[f"toolbox-phone-{t}.svg"] = cards.toolbox(t, P, phone=True)
        out[f"whoami-{t}.svg"] = cards.whoami(t, data, P)
        out[f"whoami-phone-{t}.svg"] = cards.whoami(t, data, P, phone=True)
        out[f"label-ship-{t}.svg"] = cards.label(t, "What I build", f"{len(P['apps'])} projects")
        out[f"label-ship-phone-{t}.svg"] = cards.label_phone(t, "What I build", f"{len(P['apps'])} projects")
        out[f"label-tools-{t}.svg"] = cards.label(t, "Toolbox", f"{len(P['toolbox'])} tools")
        out[f"label-tools-phone-{t}.svg"] = cards.label_phone(t, "Toolbox", f"{len(P['toolbox'])} tools")
        for key, L in P["links"].items():
            out[f"badge-{key}-{t}.svg"] = cards.badge(t, L["label"], L.get("tone", "primary"))[0]
        for a in P["apps"]:
            out[f"app-{a['id']}-{t}.svg"] = cards.app(t, a, data, P)
            out[f"app-{a['id']}-phone-{t}.svg"] = cards.app(t, a, data, P, phone=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="use scripts/fixtures/data.json, never the network")
    args = ap.parse_args()

    P = load(os.path.join(ROOT, "profile.json"))
    if P is None:
        sys.exit("profile.json is missing")

    import fetch
    if args.offline:
        data, ok = fetch.load_fixtures()
    else:
        data, ok = fetch.fetch()

    assets = make_assets(data, P)

    os.makedirs(ASSETS, exist_ok=True)
    written = 0
    for name, svg in assets.items():
        path = os.path.join(ASSETS, name)
        old = open(path, encoding="utf8").read() if os.path.exists(path) else None
        if old != svg:
            open(path, "w", encoding="utf8").write(svg)
            written += 1

    import readme
    md = readme.render(data, P)
    readme_path = os.path.join(ROOT, "README.md")
    old = open(readme_path, encoding="utf8").read() if os.path.exists(readme_path) else None
    if old != md:
        open(readme_path, "w", encoding="utf8").write(md)
        written += 1

    # prune assets that no longer exist in the build (renamed app ids, dropped cards)
    for f in os.listdir(ASSETS):
        if f.endswith(".svg") and f not in assets:
            os.remove(os.path.join(ASSETS, f))
            written += 1

    biggest = max((len(s.encode()) for s in assets.values()), default=0)
    print(f"{len(assets)} cards, {written} files changed, biggest {biggest / 1024:.0f} KB")
    if biggest > KB_LIMIT_WARN * 1024:
        print("warning: a card is bigger than 150 KB; GitHub may be slow to render it", file=sys.stderr)

    if not ok:
        print("warning: a source was stale - README was built from scripts/state.json", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
