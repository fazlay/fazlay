# Profile README, drawn as SVG.
#
# `assets/` and `README.md` are generated - do not edit them by hand.
# Edit `profile.json` for text, `scripts/cards.py` for layout, `scripts/tokens.json` for colour,
# then run:
#
#     pip install -r scripts/requirements.txt
#     python scripts/build.py            # fetch fresh numbers, redraw, rewrite README.md
#     python scripts/build.py --offline  # same, using scripts/fixtures/data.json (no network)
#     python scripts/test_build.py       # check every asset is valid SVG under the size budget
#
# A GitHub Action runs the build every night and commits the result.

# How it fits together

- `scripts/fetch.py` - GitHub REST API -> `scripts/state.json` (last good values, used if a fetch fails)
- `scripts/svgkit.py` - tokens, embedded font subsets, text measuring, the sticker shapes
- `scripts/cards.py` - one function per card: hero, github board, languages, apps, toolbox, whoami
- `scripts/readme.py` - assembles README.md out of `<picture>` tags (dark mode + mobile variants)
- `scripts/build.py` - entry point, prunes stale assets, reports oversized cards

## Why SVG and not Markdown

Markdown on GitHub cannot do custom typography, exact colours, or dark-mode art. An SVG shown
through `<img>` is sandboxed: no external fonts, no scripts. So every font is subset with
fontTools and embedded as base64 WOFF2 inside the file, and every card ships as a light/dark pair.

## Adding a project

Add an entry to `apps` in `profile.json`:

```json
{ "id": "my-app", "name": "My App", "repo": "repo-name",
  "line": "One sentence about what it does.", "chips": ["Odoo"], "tone": "accent" }
```

`repo` is optional - it pulls the language and star count from the GitHub API. `tone` is one of
`primary`, `accent`, `warm`. Card ids must stay unique; the build deletes assets that no longer exist.
