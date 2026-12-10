# Pulls the public numbers the cards show. Nothing secret: the GitHub REST API allows 60
# requests/hour anonymously, so a GITHUB_TOKEN (the workflow's built-in one) is only used to
# raise that limit.
#
# Every successful source is cached in scripts/state.json. If a source fails, build.py keeps the
# last good values instead of publishing a half-empty card.
import json, os, sys, time, urllib.request, urllib.error
from collections import Counter
from datetime import date, datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
API = "https://api.github.com"


def _get(url, token=None, accept="application/vnd.github+json", raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "fazlay-profile-readme"})
    req.add_header("Accept", accept)
    if token:
        req.add_header("Authorization", "Bearer " + token)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf8") if raw else json.loads(r.read().decode("utf8"))
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and attempt < 2:
                time.sleep(20)
                continue
            raise
    raise RuntimeError("unreachable")


def fetch_live(user, token):
    data = {}
    u = _get(f"{API}/users/{user}", token)
    data["user"] = {
        "login": u["login"],
        "name": u.get("name") or u["login"],
        "created_at": u["created_at"],
        "followers": u["followers"],
        "public_repos": u["public_repos"],
        "avatar": u["avatar_url"],
    }
    repos = _get(f"{API}/users/{user}/repos?per_page=100&sort=pushed", token)
    keep = []
    for r in repos:
        if r["fork"] or r["archived"]:
            continue
        keep.append({
            "name": r["name"],
            "description": r.get("description") or "",
            "language": r.get("language") or "",
            "stars": r["stargazers_count"],
            "url": r["html_url"],
            "pushed_at": r["pushed_at"][:10],
            "topics": r.get("topics") or [],
        })
    data["repos"] = keep
    data["total_stars"] = sum(r["stargazers_count"] for r in repos)
    data["forks"] = sum(1 for r in repos if r["fork"])
    # "what I write" = repos actually pushed in the last two years, so the mix reflects current
    # work instead of a decade of coursework. Falls back to everything if that window is thin.
    from datetime import timedelta
    cutoff = (date.today() - timedelta(days=730)).isoformat()
    recent = [r for r in keep if r["pushed_at"] >= cutoff and r["language"]]
    if len(recent) < 3:
        recent = [r for r in keep if r["language"]]
        data["langs_window"] = "all public repos"
    else:
        data["langs_window"] = "pushed in the last 2 years"
    data["langs_repos"] = len(recent)
    langs = Counter(r["language"] for r in recent)
    data["languages"] = [[k, v] for k, v in langs.most_common()]
    data["today"] = date.today().isoformat()
    return data


def fetch():
    """-> (data, ok). Falls back key-by-key to state.json, so one dead source never blanks a card."""
    user = "fazlay"
    token = os.environ.get("GITHUB_TOKEN") or None
    prev = json.load(open(STATE, encoding="utf8")) if os.path.exists(STATE) else {}
    data, ok = dict(prev), True
    try:
        live = fetch_live(user, token)
    except Exception as e:  # network, rate limit, API change
        print(f"fetch failed: {e}", file=sys.stderr)
        if not prev:
            raise
        ok = False
    else:
        for k, v in live.items():
            data[k] = v
        json.dump(data, open(STATE, "w", encoding="utf8"), ensure_ascii=False, indent=1, sort_keys=True)
    data.setdefault("today", date.today().isoformat())
    if "user" not in data:
        raise SystemExit("no data and no state.json to fall back to")
    return data, ok


def load_fixtures():
    """Offline mode for development: scripts/fixtures/data.json, never touches the network."""
    path = os.path.join(HERE, "fixtures", "data.json")
    data = json.load(open(path, encoding="utf8"))
    return data, True
