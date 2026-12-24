"""Finds new titles for the separate "feed" add-on, using this repository's TMDB key.

Reads the feed's live rows, looks for similar titles it has never shown, and writes
docs/feed-finds.json. The feed's own daily job picks a few from there for each row.
"Pick Back Up" is left out: it can only come from watch history.
"""
import datetime as dt
import html
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import build as B

FEED = "https://letigeraso.github.io/feed"
OUT = os.path.join(B.DOCS, "feed-finds.json")
POOL = 60

KIDS = [16, 10751, 10762]
CHAT = [10763, 10767]                 # news, talk
# Same rule format as FINDS in curated.py, plus: max_votes, within (days since release),
# by_genre (also search each of these genres), digital (films already out to watch at home), learn_from (rows whose taste to follow).
RULES = {
    "all/ryan-docs": {"all_genres": [99], "votes": 40, "min": 7.0, "not_genres": CHAT, "linked": True},
    "movie/ryan-foryou": {"votes": 500, "min": 6.9, "linked": True},
    "movie/ryan-because": {"votes": 300, "min": 6.7, "linked": True},
    "movie/ryan-fresh": {"votes": 25, "min": 6.6, "within": 365, "by_genre": [18, 53, 27, 80, 99, 9648, 35, 878], "digital": True, "settle": 0,
                         "learn_from": ["movie/ryan-fresh", "movie/ryan-foryou", "movie/ryan-because"]},
    "movie/ryan-gems": {"votes": 100, "max_votes": 2500, "min": 7.0, "linked": True},
    "movie/ryan-romps": {"all_genres": [35], "from": 1980, "to": 1999, "votes": 200, "min": 6.4, "linked": True},
    "movie/ryan-horror": {"all_genres": [27], "votes": 400, "min": 6.6, "linked": True},
    "movie/ryan-offbeat": {"from": 1986, "votes": 200, "min": 6.8, "by_genre": [18, 35, 80, 53],
                           "any_keywords": ["dark comedy", "satire", "absurdism", "deadpan", "surrealism"]},
    "movie/ryan-mystery": {"all_genres": [9648], "votes": 300, "min": 6.7, "linked": True},
    "series/ryan-foryou": {"votes": 150, "min": 7.2, "not_genres": KIDS + CHAT, "linked": True},
    "series/ryan-because": {"votes": 60, "min": 6.8, "not_genres": KIDS + CHAT, "linked": True},
    "series/ryan-fresh": {"votes": 8, "min": 6.75, "within": 400, "by_genre": [18, 80, 99, 9648, 35, 10765], "settle": 0, "not_genres": KIDS + CHAT + [10764, 10766],
                          "learn_from": ["series/ryan-fresh", "series/ryan-foryou", "series/ryan-because"]},
    "series/ryan-gems": {"votes": 20, "max_votes": 600, "min": 7.0, "not_genres": KIDS + CHAT, "linked": True},
    "series/ryan-mystery": {"all_genres": [9648], "votes": 50, "min": 6.8, "linked": True},
    "series/ryan-britcom": {"all_genres": [35], "country": "GB", "votes": 8, "min": 6.7, "linked": True},
    "series/ryan-sitcoms": {"all_genres": [35], "country": "US", "from": 1970, "to": 2009, "votes": 30, "min": 6.7,
                            "any_keywords": ["sitcom"], "linked": True},
    "series/ryan-brainrot": {"all_genres": [10764], "votes": 3, "min": 6.6, "not_genres": KIDS + CHAT, "linked": True},
}


def cached(name, days, load):
    """Look something up at most once every `days` days. Failed lookups are not remembered."""
    p = os.path.join(B.CACHE, "feed", name + ".json")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < days * 86400:
        return B.read_json(p, None)
    value = load()
    if value is not None:
        B.write_json(p, value, pretty=False)
    return value


def tmdb_id(imdb, kind):
    found = cached(f"find-{imdb}", 60, lambda: B.tmdb(f"/find/{imdb}", external_source="imdb_id")) or {}
    hits = found.get("movie_results" if kind == "movie" else "tv_results") or []
    return hits[0]["id"] if hits else None


def recommended(kind, tid):
    def load():
        res = B.tmdb(f"/{kind}/{tid}/recommendations")
        return None if res is None else [r["id"] for r in res.get("results", [])]
    return cached(f"rec-{kind}-{tid}", 4, load) or []


def allowed(d, kind, rule, linked):
    if not B.fits(d, kind, rule, linked) or (d.get("vote_count") or 0) > rule.get("max_votes", 1e9):
        return False
    date = d.get("release_date" if kind == "movie" else "first_air_date") or ""
    if rule.get("within") and date < (dt.date.today() - dt.timedelta(days=rule["within"])).isoformat():
        return False
    if rule.get("digital"):
        now = dt.date.today().isoformat()
        return any(x.get("type") in (4, 5) and (x.get("release_date") or "9")[:10] <= now
                   for c in (d.get("release_dates") or {}).get("results", []) for x in c.get("release_dates", []))
    return True


def learn(dets):
    """How common each trait is among a row's titles."""
    share = {}
    for d in dets:
        for f in B.features(d)[0]:
            share[f] = share.get(f, 0) + 1 / len(dets)
    return share


def likeness(d, share):
    return sum(B.PW[f.split(":")[0]] * share.get(f, 0) for f in B.features(d)[0])


def card(d, kind, because):
    imdb = d["external_ids"]["imdb_id"]
    art = "https://images.metahub.space"
    genres = [g["name"] for g in d.get("genres", [])]
    why = f"Fans of {because} like this" if because else "Picked to match this row"
    return {"id": imdb, "type": "movie" if kind == "movie" else "series", "name": d.get("title") or d.get("name"),
            "poster": B.IMG + d["poster_path"], "posterShape": "poster",
            "background": f"{art}/background/medium/{imdb}/img", "logo": f"{art}/logo/medium/{imdb}/img",
            "description": "🎯 " + " · ".join([why] + genres[:2]) + "\n\n" + d.get("overview", ""),
            "releaseInfo": (d.get("release_date") or d.get("first_air_date") or "")[:4], "genres": genres}


def find(row, rule, rows, known, keyword_ids, pmap):
    out = []
    kinds = ["movie", "tv"] if row.startswith("all/") else ["movie" if row.startswith("movie/") else "tv"]
    for kind in kinds:
        t = "movie" if kind == "movie" else "series"
        own = {m["id"]: m["name"] for r in rule.get("learn_from", [row]) for m in rows[r] if m["type"] == t}
        seeds = [(i, n) for i, n in zip(pmap(lambda i: tmdb_id(i, kind), own), own.values()) if i]
        links = {}
        for (_, name), recs in zip(seeds, pmap(lambda s: recommended(kind, s[0]), seeds)):
            for r in recs:
                links.setdefault(r, []).append(name)
        cands = sorted(links, key=lambda i: -len(links[i]))
        if not rule.get("linked"):
            base = dict(rule, **({"from": dt.date.today().year - 1} if rule.get("within") else {}))
            searches = B.discover_params(kind, base, keyword_ids)
            for g in rule.get("by_genre", []):
                searches += B.discover_params(kind, dict(base, all_genres=[g]), keyword_ids)
            pages = pmap(lambda p: (B.tmdb(f"/discover/{kind}", **p) or {}).get("results", []), searches)
            cands += [r["id"] for page in pages for r in page if r["id"] not in links]
        mine = {i for i, _ in seeds}
        cands = [i for i in dict.fromkeys(cands) if i not in mine][:400 if rule.get("linked") else 1500]
        share = learn([d for d in pmap(lambda s: B.details(kind, s[0], max_age_days=30), seeds) if d])
        age = 4 if rule.get("within") else 30
        good = []
        for tid, d in zip(cands, pmap(lambda i: B.details(kind, i, max_age_days=age), cands)):
            imdb = ((d or {}).get("external_ids") or {}).get("imdb_id")
            if not imdb or imdb in known or not d.get("poster_path") or not allowed(d, kind, rule, tid in links):
                continue
            names = links.get(tid, [])
            score = likeness(d, share) + min(1.5, 0.3 * len(names)) + 0.6 * (B.acclaim(d) - 6.8)
            good.append((score, card(d, kind, html.unescape(names[0]) if names else None)))
        good.sort(key=lambda g: -g[0])
        out += good[:POOL // len(kinds)]
    return [c for _, c in sorted(out, key=lambda g: -g[0])]


def main():
    if not B.TMDB_KEY:
        sys.exit("TMDB_API_KEY is not set.")
    manifest = B.http_json(FEED + "/manifest.json")
    if not manifest:
        sys.exit("Could not read the feed add-on, so its finds were left as they were.")
    rows = {}
    for c in manifest["catalogs"]:
        row = f"{c['type']}/{c['id']}"
        got = B.http_json(f"{FEED}/catalog/{row}.json")
        if not got:
            sys.exit(f"Could not read the feed row {row}, so its finds were left as they were.")
        rows[row] = got["metas"]
    # Never suggest what the feed shows now or has shown lately.
    known = {m["id"] for metas in rows.values() for m in metas}
    known |= {i for ids in ((B.http_json(FEED + "/added.json") or {}).get("rows") or {}).values() for i in ids}
    words = {w for r in RULES.values() for w in r.get("any_keywords", [])}
    previous = B.read_json(OUT, {}).get("rows", {})
    out = {}
    with ThreadPoolExecutor(8) as ex:
        def pmap(f, items):
            return list(ex.map(f, items))
        ids = {}
        for w in words:
            res = (B.tmdb("/search/keyword", query=w) or {}).get("results", [])
            ids.update({w: str(k["id"]) for k in res if k["name"].lower() == w})
        for row, rule in RULES.items():
            if row not in rows:
                print(f"  ! The feed no longer has {row}.")
                continue
            out[row] = find(row, rule, rows, known, ids, pmap)
            if not out[row] and previous.get(row):
                out[row] = [m for m in previous[row] if m["id"] not in known]
            print(f"  {row}: {len(out[row])} new. " + "; ".join(f"{m['name']} {m['releaseInfo']}" for m in out[row][:6]))
    if not any(out.values()):
        sys.exit("Nothing was found for any row, so the finds were left as they were.")
    B.write_json(OUT, {"built": dt.date.today().isoformat(), "rows": out}, pretty=False)


if __name__ == "__main__":
    main()
