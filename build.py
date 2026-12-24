"""Builds a static Stremio add-on tuned to one viewer's taste.

  python build.py all      learn profile, resolve channels, find titles, write site
  python build.py daily    find titles for every row and rewrite the site (what the scheduled job runs)
  python build.py profile | curated | fresh | finds | site

Needs TMDB_API_KEY (and optionally MDBLIST_API_KEY) in the environment or in .env.
Standard library only.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import curated as C

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
CACHE = os.path.join(ROOT, ".cache")
IMG = "https://image.tmdb.org/t/p/w342"
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def load_env():
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if "=" in line and not line.startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ.setdefault(k, v)


load_env()
TMDB_KEY = os.environ.get("TMDB_API_KEY", "")
MDB_KEY = os.environ.get("MDBLIST_API_KEY", "")


# ---------------------------------------------------------------- http + cache
def http_json(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "personal-stremio-catalog/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (i + 1))
                continue
            print(f"  ! HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}")  # never print the URL: it holds the key
            return None
        except Exception:
            time.sleep(1.5 * (i + 1))
    return None


def tmdb(path, **params):
    params["api_key"] = TMDB_KEY
    return http_json("https://api.themoviedb.org/3" + path + "?" + urllib.parse.urlencode(params))


def read_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(path, obj, pretty=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1 if pretty else None, separators=None if pretty else (",", ":"))


RESOLVE_PATH = os.path.join(DATA, "resolved.json")
RC = read_json(RESOLVE_PATH, {})


def details(kind, tid, max_age_days=5):
    p = os.path.join(CACHE, "details", f"{kind}-{tid}.json")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < max_age_days * 86400:
        return read_json(p, None)
    app = "keywords,credits,external_ids" + (",release_dates" if kind == "movie" else "")
    d = tmdb(f"/{kind}/{tid}", append_to_response=app)
    if d:
        write_json(p, d, pretty=False)
    return d


# ---------------------------------------------------------------- resolving titles
def norm(s):
    s = (s or "").lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", s)


def year_of(r):
    d = (r.get("release_date") or r.get("first_air_date") or "")[:4]
    return int(d) if d.isdigit() else None


def resolve(title, year, kinds):
    key = f"{'/'.join(kinds)}|{title}|{year}"
    if key in RC:
        return RC[key]
    best, bs = None, -1e9
    for k in kinds:
        for yr in (year, None):
            p = {"query": title}
            if yr:
                p["year" if k == "movie" else "first_air_date_year"] = yr
            res = (tmdb("/search/" + k, **p) or {}).get("results", [])[:8]
            for r in res:
                name = r.get("title") or r.get("name")
                orig = r.get("original_title") or r.get("original_name")
                y = year_of(r)
                s = 0.0
                if norm(name) == norm(title) or norm(orig) == norm(title):
                    s += 3
                elif norm(title) in norm(name) or norm(name) in norm(title):
                    s += 1
                if y and year:
                    s += 2 if y == year else 1 if abs(y - year) <= 1 else -0.15 * abs(y - year)
                s += min(r.get("popularity", 0), 100) / 200
                if s > bs:
                    bs, best = s, (k, r)
            if res and yr:
                break
    if not best or bs < 2.5:
        RC[key] = None
        return None
    k, r = best
    ext = tmdb(f"/{k}/{r['id']}/external_ids") or {}
    item = {"kind": k, "tmdb": r["id"], "imdb": ext.get("imdb_id"), "name": r.get("title") or r.get("name"),
            "year": year_of(r), "poster": r.get("poster_path"), "overview": r.get("overview", "")}
    RC[key] = item
    return item


def save_resolved():
    write_json(RESOLVE_PATH, RC)


# ---------------------------------------------------------------- features
PW = {"g": 0.5, "k": 1.0, "p": 1.3, "c": 0.5, "l": 0.5, "n": 0.7, "co": 0.9}
WEIGHT = {"fave": 3.0, "love": 2.0, "like": 1.0, "dislike": -1.5}


def features(d):
    f, names = set(), {}

    def add(key, name):
        f.add(key)
        if name:
            names[key] = name
    for g in d.get("genres", []):
        add(f"g:{g['id']}", g["name"])
    kw = d.get("keywords") or {}
    for k in (kw.get("keywords") or kw.get("results") or []):
        add(f"k:{k['id']}", k["name"])
    cr = d.get("credits") or {}
    for c in cr.get("cast", [])[:6]:
        add(f"p:{c['id']}", "with " + c["name"])
    for c in cr.get("crew", []):
        if c.get("job") in ("Director", "Screenplay", "Writer", "Creator"):
            add(f"p:{c['id']}", "from " + c["name"])
    for c in d.get("created_by", []):
        add(f"p:{c['id']}", "from " + c["name"])
    countries = d.get("origin_country") or [x["iso_3166_1"] for x in d.get("production_countries", [])]
    for c in countries:
        add("c:" + c, None)
    if d.get("original_language"):
        add("l:" + d["original_language"], None)
    for n in d.get("networks", []):
        add(f"n:{n['id']}", n["name"])
    for co in d.get("production_companies", [])[:4]:
        add(f"co:{co['id']}", co["name"])
    return f, names


def taste(d, W):
    """How well a title fits the learned profile (roughly -2 to +3)."""
    fs, _ = features(d)
    tot = sum(PW[f.split(":")[0]] * W[f] for f in fs if f in W)
    return tot / math.sqrt(max(4, len(fs)))


def acclaim(d):
    """TMDB rating pulled toward 6.8 until it has plenty of votes."""
    v, n = d.get("vote_average") or 0, d.get("vote_count") or 0
    return (v * n + 6.8 * 300) / (n + 300)


def excluded(d, kind):
    if kind == "tv" and any(g["id"] in C.EXCLUDE_TV_GENRES for g in d.get("genres", [])):
        return True
    if any(c["id"] in C.EXCLUDE_COMPANIES for c in d.get("production_companies", [])):
        return True
    kw = d.get("keywords") or {}
    if any(k["name"].lower() in C.EXCLUDE_KEYWORD_NAMES for k in (kw.get("keywords") or kw.get("results") or [])):
        return True
    title = (d.get("title") or d.get("name") or "").lower()
    coll = ((d.get("belongs_to_collection") or {}).get("name") or "").lower()
    return any(w in title or w in coll for w in C.EXCLUDE_TITLE_WORDS)


# ---------------------------------------------------------------- step: profile
def step_profile():
    print("Learning taste profile…")
    rows = []
    for p in glob.glob(os.path.join(DATA, "export", "ratings", "*.json")):
        r = read_json(p, {})
        if r.get("rating") not in WEIGHT:
            continue
        title = C.ALIASES.get(r["title"], r["title"])
        kinds = [C.FORCE_KIND[title]] if title in C.FORCE_KIND else {"m": ["movie"], "t": ["tv"], "d": ["movie", "tv"]}[r["type"]]
        rows.append((title, r["year"], kinds, r["rating"]))
    for kind, title, year, rating in C.STATED:
        rows.append((title, year, [kind], rating))

    # One rating per title: a stated rating overrides the calibrator's (stated rows come last).
    chosen = {}
    missing = []
    for title, year, kinds, rating in rows:
        it = resolve(title, year, kinds)
        if not it:
            missing.append(f"{title} ({year})")
            continue
        chosen[(it["kind"], it["tmdb"])] = (it, rating)

    sums, counts, names, rated = {}, {}, {}, []
    for it, rating in chosen.values():
        d = details(it["kind"], it["tmdb"], max_age_days=60)
        if not d:
            missing.append(it["name"])
            continue
        fs, nm = features(d)
        names.update(nm)
        for f in fs:
            sums[f] = sums.get(f, 0) + WEIGHT[rating]
            counts[f] = counts.get(f, 0) + 1
        rated.append({"kind": it["kind"], "tmdb": it["tmdb"], "imdb": it["imdb"], "name": it["name"], "rating": rating,
                      "year": it.get("year"), "poster": it.get("poster"), "overview": it.get("overview", ""),
                      "rank": round(acclaim(d), 2)})
    weights = {f: round(sums[f] / (counts[f] + 2), 3) for f in sums}
    # Resolve stated affinities to TMDB ids.
    boost_people = {}
    for n in C.BOOST_PEOPLE:
        res = (tmdb("/search/person", query=n) or {}).get("results", [])
        if res:
            boost_people[str(res[0]["id"])] = n
    boost_kw = {}
    for n in C.BOOST_KEYWORDS:
        res = (tmdb("/search/keyword", query=n) or {}).get("results", [])
        hit = next((k for k in res if k["name"].lower() == n), None)
        if hit:
            boost_kw[str(hit["id"])] = n
    save_resolved()
    write_json(os.path.join(DATA, "profile.json"), {
        "built": dt.date.today().isoformat(), "weights": weights,
        "names": {f: names[f] for f in weights if f in names}, "rated": rated,
        "boost_people": boost_people, "boost_keywords": boost_kw})
    print(f"  {len(rated)} rated titles learned, {len(weights)} traits weighted.")
    if missing:
        print("  Could not match:", "; ".join(missing))
    top = sorted(weights.items(), key=lambda x: -x[1])[:15]
    print("  Strongest pulls:", ", ".join(names.get(f, f) for f, _ in top))
    bot = sorted(weights.items(), key=lambda x: x[1])[:10]
    print("  Strongest pushes away:", ", ".join(names.get(f, f) for f, _ in bot))


# ---------------------------------------------------------------- step: curated
def step_curated():
    print("Resolving channels…")
    W = read_json(os.path.join(DATA, "profile.json"), {}).get("weights", {})
    out, missing = {}, []
    for ch in C.CHANNELS:
        out[ch["id"]] = {}
        for kind in ("movie", "tv"):
            items = []
            for title, year in ch.get(kind, []):
                it = resolve(title, year, [kind])
                if it and it.get("imdb"):
                    d = details(kind, it["tmdb"], max_age_days=60)
                    rank = round(taste(d, W) + 1.2 * (acclaim(d) - 6.8), 3) if d else 0
                    items.append(dict(it, rank=rank))
                else:
                    missing.append(f"{ch['name']}: {title} ({year})")
            out[ch["id"]][kind] = items
        print(f"  {ch['name']}: {len(out[ch['id']]['movie'])} films, {len(out[ch['id']]['tv'])} series")
    save_resolved()
    write_json(os.path.join(DATA, "curated.json"), out)
    if missing:
        print("  Not matched:\n   - " + "\n   - ".join(missing))


# ---------------------------------------------------------------- step: fresh
def mdblist(kind, imdb):
    if not MDB_KEY or not imdb:
        return None
    p = os.path.join(CACHE, "mdb", f"{imdb}.json")
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 3 * 86400:
        return read_json(p, None)
    m = http_json(f"https://api.mdblist.com/imdb/{'movie' if kind == 'movie' else 'show'}/{imdb}?apikey={MDB_KEY}")
    if m:
        write_json(p, m, pretty=False)
    return m


def quality(d, m):
    vals, line = [], []
    by = {r.get("source"): r.get("value") for r in (m or {}).get("ratings", []) if r.get("value") not in (None, 0)}
    if by.get("imdb"):
        vals.append(by["imdb"] / 10); line.append(f"IMDb {by['imdb']}")
    if by.get("tomatoes"):
        vals.append(by["tomatoes"] / 100); line.append(f"RT {by['tomatoes']}%")
    if by.get("metacritic"):
        vals.append(by["metacritic"] / 100); line.append(f"MC {by['metacritic']}")
    if by.get("letterboxd"):
        vals.append(by["letterboxd"] / 5)
    if not vals and d.get("vote_count", 0) >= 30:
        vals.append(d["vote_average"] / 10); line.append(f"TMDB {d['vote_average']:.1f}")
    return (sum(vals) / len(vals) if vals else None), " · ".join(line), by.get("imdb")


def step_fresh():
    prof = read_json(os.path.join(DATA, "profile.json"), None)
    if not prof:
        sys.exit("Run `python build.py profile` first.")
    if not tmdb("/configuration"):
        sys.exit("TMDB refused the API key, so nothing was changed. Check the TMDB_API_KEY secret.")
    previous = read_json(os.path.join(DATA, "fresh.json"), {})
    W, NAMES = prof["weights"], prof["names"]
    rated_ids = {(r["kind"], r["tmdb"]) for r in prof["rated"]}
    today = dt.date.today()
    windows = {"movie": today - dt.timedelta(days=365), "tv": today - dt.timedelta(days=183)}
    kw_pipe = "|".join(prof["boost_keywords"].keys())
    result = {}
    for kind in ("movie", "tv"):
        since = windows[kind]
        print(f"Finding new {'films' if kind == 'movie' else 'series'} since {since}…")
        cands = {}

        def note(tid, src=None):
            c = cands.setdefault(tid, set())
            if src:
                c.add(src)
        # 1) Recommendations from what they loved or liked.
        seeds = [r for r in prof["rated"] if r["kind"] == kind and r["rating"] in ("fave", "love", "like")]

        def recs(seed):
            return seed, (tmdb(f"/{kind}/{seed['tmdb']}/recommendations") or {}).get("results", [])
        with ThreadPoolExecutor(8) as ex:
            for seed, res in ex.map(recs, seeds):
                for r in res[:12]:
                    y = r.get("release_date") or r.get("first_air_date") or ""
                    if kind == "movie" and y < since.isoformat():
                        continue
                    note(r["id"], (seed["rating"], seed["name"]))
        # 2) Themed discovery.
        if kind == "movie":
            base = {"release_date.gte": since.isoformat(), "release_date.lte": today.isoformat(),
                    "with_release_type": "4|5", "vote_count.gte": 25, "sort_by": "popularity.desc"}
            themes = [{}, {"with_genres": "80"}, {"with_genres": "9648"}, {"with_genres": "99"}, {"with_genres": "878"},
                      {"with_genres": "35", "without_genres": "10751,16"}, {"with_genres": "53"}, {"with_genres": "27"},
                      {"with_origin_country": "GB"}]
        else:
            base = {"air_date.gte": since.isoformat(), "air_date.lte": today.isoformat(), "vote_count.gte": 8,
                    "sort_by": "popularity.desc", "without_genres": "10764,10766,10767,10763,10762"}
            themes = [{}, {"with_genres": "80"}, {"with_genres": "9648"}, {"with_genres": "99"}, {"with_genres": "10765"},
                      {"with_genres": "35"}, {"with_origin_country": "GB"}]
        if kw_pipe:
            themes.append({"with_keywords": kw_pipe})
        jobs = [dict(base, **t, page=pg) for t in themes for pg in (1, 2, 3)]
        with ThreadPoolExecutor(8) as ex:
            for res in ex.map(lambda p: (tmdb(f"/discover/{kind}", **p) or {}).get("results", []), jobs):
                for r in res:
                    note(r["id"])
        cands = {t: s for t, s in cands.items() if (kind, t) not in rated_ids}
        print(f"  {len(cands)} candidates; scoring…")
        with ThreadPoolExecutor(8) as ex:
            dets = dict(zip(cands, ex.map(lambda t: details(kind, t), list(cands))))

        scored = []
        for tid, srcs in cands.items():
            d = dets.get(tid)
            if not d or excluded(d, kind):
                continue
            imdb = (d.get("external_ids") or {}).get("imdb_id")
            if not imdb:
                continue
            if kind == "movie":
                if (d.get("release_date") or "") < since.isoformat():
                    continue
                digital = any(x.get("type") in (4, 5) for c in (d.get("release_dates") or {}).get("results", []) for x in c.get("release_dates", []))
                if not digital:
                    continue
            else:
                if (d.get("last_air_date") or "") < since.isoformat():
                    continue
                eps = d.get("number_of_episodes") or 0
                # Drop news, talk and reality formats, and endless magazine shows.
                if d.get("type") in ("News", "Talk Show", "Reality", "Video") or eps > 160:
                    continue
                if d.get("type") == "Documentary" and eps > 40:
                    continue
            fs, nm = features(d)
            hits, tot = [], 0.0
            for f in fs:
                w = W.get(f)
                if w:
                    c = PW[f.split(":")[0]] * w
                    tot += c
                    hits.append((c, f))
            s = tot / math.sqrt(max(4, len(fs)))
            gids = {g["id"] for g in d.get("genres", [])}
            if 16 in gids:
                s -= 2.0 if (10751 in gids or 10762 in gids) else 1.2  # animation rarely lands in this profile
            why = None
            people = [f for f in fs if f.startswith("p:") and f[2:] in prof["boost_people"]]
            if people:
                s += 1.2
                who = nm.get(people[0], "")
                why = (who[:1].upper() + who[1:]) or None
            kwb = [f for f in fs if f.startswith("k:") and f[2:] in prof["boost_keywords"]]
            s += min(1.2, 0.4 * len(kwb))
            if "c:GB" in fs:
                s += 0.3
            loved = [n for r, n in srcs if r in ("love", "fave")]
            liked = [n for r, n in srcs if r == "like"]
            if loved:
                s += 1.0
                why = f"Because you loved {loved[0]}"
            elif liked:
                s += 0.5
                why = why or f"Because you liked {liked[0]}"
            if not why:
                # Name only readable traits: the viewer's stated themes first, then genres they rate well.
                tops = [prof["boost_keywords"][f[2:]] for f in kwb]
                tops += [nm.get(f) for c, f in sorted(hits, reverse=True) if c > 0 and f.startswith("g:")]
                uniq = []
                for t in (t.lower() for t in tops if t):
                    if not any(t in u or u in t for u in uniq):
                        uniq.append(t)
                why = ("For your taste in " + " and ".join(uniq[:2])) if uniq else "A good fit for your profile"
            if kind == "tv" and (d.get("first_air_date") or "") < since.isoformat():
                why = "New episodes. " + why
            scored.append({"d": d, "imdb": imdb, "s": s, "why": why})
        scored.sort(key=lambda x: -x["s"])
        top = scored[:90]
        with ThreadPoolExecutor(6) as ex:
            mdbs = list(ex.map(lambda x: mdblist(kind, x["imdb"]), top))
        picks = []
        for x, m in zip(top, mdbs):
            q, line, imdb_rating = quality(x["d"], m)
            if q is None or q < 0.62:
                continue
            final = x["s"] + 3 * (q - 0.65)
            d = x["d"]
            picks.append({"imdb": x["imdb"], "tmdb": d["id"], "name": d.get("title") or d.get("name"),
                          "year": (d.get("release_date") or d.get("first_air_date") or "")[:4],
                          "poster": d.get("poster_path"), "overview": d.get("overview", ""), "why": x["why"],
                          "ratings": line, "imdbRating": imdb_rating, "score": round(final, 2)})
        picks.sort(key=lambda p: -p["score"])
        picks = [p for p in picks if p["score"] > 1.2][:FRESH_POOL]
        if len(picks) < 8 and len(previous.get(kind, [])) >= 8:
            print(f"  Only {len(picks)} picks today; keeping the previous {len(previous[kind])} instead.")
            picks = previous[kind]
        result[kind] = picks
        print(f"  {len(picks)} picks. Top: " + "; ".join(f"{p['name']} ({p['score']})" for p in picks[:12]))
    write_json(os.path.join(DATA, "fresh.json"), {"built": today.isoformat(), **result})


# ---------------------------------------------------------------- step: finds
FRESH_POOL = 60     # New for You keeps this many candidates...
FRESH_SHOWN = 35    # ...and shows this many a day
FINDS_POOL = 60     # extra titles kept in reserve for each hand-picked row
FINDS_SHOWN = 6     # extra titles added to each hand-picked row a day
LEAD = 10           # titles at the front of a row that change every day
FINDS_PATH = os.path.join(DATA, "finds.json")
ROTATION_PATH = os.path.join(DATA, "rotation.json")


def fits(d, kind, rule, linked):
    """Does a title belong in a row? `linked` means TMDB recommends it from one of the row's own picks."""
    genres = {g["id"] for g in d.get("genres", [])}
    kw = d.get("keywords") or {}
    words = {k["name"].lower() for k in (kw.get("keywords") or kw.get("results") or [])}
    if not set(rule.get("all_genres", ())) <= genres:
        return False
    if rule.get("any_genres") and not genres & set(rule["any_genres"]):
        return False
    if genres & set(rule.get("not_genres", (16, 10751, 10762))):
        return False
    if rule.get("any_keywords") and not words & set(rule["any_keywords"]):
        return False
    if rule.get("linked") and not linked:
        return False
    countries = d.get("origin_country") or [c["iso_3166_1"] for c in d.get("production_countries", [])]
    if rule.get("country") and rule["country"] not in countries:
        return False
    date = d.get("release_date" if kind == "movie" else "first_air_date") or ""
    if not date[:4].isdigit() or not rule.get("from", 0) <= int(date[:4]) <= rule.get("to", 9999):
        return False
    if date > (dt.date.today() - dt.timedelta(days=rule.get("settle", 120))).isoformat():
        return False  # New for You covers the newest releases
    return (d.get("vote_count") or 0) >= rule.get("votes", 300) and acclaim(d) >= rule.get("min", 7.0)


def discover_params(kind, rule, keyword_ids):
    """TMDB discover queries for a row's rule; fits() then checks every result."""
    base = {"vote_count.gte": rule.get("votes", 300)}
    if rule.get("not_genres", True):
        base["without_genres"] = ",".join(map(str, rule.get("not_genres", (16, 10751, 10762))))
    if rule.get("all_genres"):
        base["with_genres"] = ",".join(map(str, rule["all_genres"]))
    elif rule.get("any_genres"):
        base["with_genres"] = "|".join(map(str, rule["any_genres"]))
    if rule.get("country"):
        base["with_origin_country"] = rule["country"]
    field = "primary_release_date" if kind == "movie" else "first_air_date"
    if rule.get("from"):
        base[field + ".gte"] = f"{rule['from']}-01-01"
    if rule.get("to"):
        base[field + ".lte"] = f"{rule['to']}-12-31"
    ids = [keyword_ids[w] for w in rule.get("any_keywords", ()) if w in keyword_ids]
    if ids:
        base["with_keywords"] = "|".join(ids)
    return [dict(base, sort_by=order, page=pg) for order in ("vote_average.desc", "popularity.desc") for pg in (1, 2, 3)]


def step_finds():
    """Look for extra titles that fit each hand-picked row's theme and the viewer's taste."""
    prof = read_json(os.path.join(DATA, "profile.json"), {"weights": {}, "rated": [], "boost_keywords": {}})
    cur = read_json(os.path.join(DATA, "curated.json"), {})
    previous = read_json(FINDS_PATH, {})
    W = prof["weights"]
    keyword_ids = {name: i for i, name in prof["boost_keywords"].items()}
    rated = {(r["kind"], r["tmdb"]) for r in prof["rated"]}
    out = {}
    print("Finding titles for the hand-picked rows…")
    for ch in C.CHANNELS:
        out[ch["id"]] = {}
        for kind, rule in C.FINDS.get(ch["id"], {}).items():
            own = cur.get(ch["id"], {}).get(kind, [])
            skip = {i["tmdb"] for i in own}
            links = {}

            def recs(item):
                return item, (tmdb(f"/{kind}/{item['tmdb']}/recommendations") or {}).get("results", [])
            with ThreadPoolExecutor(8) as ex:
                for item, res in ex.map(recs, own):
                    for r in res:
                        links.setdefault(r["id"], []).append(item["name"])
                found = ex.map(lambda p: (tmdb(f"/discover/{kind}", **p) or {}).get("results", []),
                               discover_params(kind, rule, keyword_ids))
                ids = list(dict.fromkeys(r["id"] for res in found for r in res))
            # Most-recommended first, then discovery order; capped to keep the daily job quick.
            order = sorted(links, key=lambda t: -len(links[t]))[:150] + [t for t in ids if t not in links]
            order = [t for t in order if t not in skip and (kind, t) not in rated]
            with ThreadPoolExecutor(8) as ex:
                dets = list(ex.map(lambda t: details(kind, t, max_age_days=30), order))
            pool = []
            for tid, d in zip(order, dets):
                imdb = ((d or {}).get("external_ids") or {}).get("imdb_id")
                if not imdb or excluded(d, kind) or not fits(d, kind, rule, tid in links):
                    continue
                pool.append({"imdb": imdb, "tmdb": tid, "name": d.get("title") or d.get("name"),
                             "year": (d.get("release_date") or d.get("first_air_date") or "")[:4],
                             "poster": d.get("poster_path"), "overview": d.get("overview", ""),
                             "rank": round(taste(d, W) + 1.2 * (acclaim(d) - 6.8) + min(1.0, 0.25 * len(links.get(tid, []))), 3)})
            pool.sort(key=lambda i: -i["rank"])
            pool = pool[:FINDS_POOL]
            old = previous.get(ch["id"], {}).get(kind, [])
            if len(pool) < len(old) / 2:
                print(f"  ! {ch['name']} ({kind}): only {len(pool)} found; keeping the previous {len(old)}.")
                pool = old
            out[ch["id"]][kind] = pool
            print(f"  {ch['name']} ({kind}): {len(pool)} in reserve")
    write_json(FINDS_PATH, out)


# ---------------------------------------------------------------- daily rotation
class Rotation:
    """Remembers when each title last had a turn, so rows change daily and every title gets one."""

    def __init__(self, saved, today):
        self.today = today
        # Forget turns taken today, so running twice in one day gives the same rows.
        self.past = {row: {i: [d for d in ds if d < today] for i, ds in turns.items()} for row, turns in saved.items()}
        self.now = {}

    def pick(self, row, items, n):
        """The n items that have waited longest; ties go to the best ranked (items arrive best first)."""
        turns = self.past.get(row, {})
        chosen = sorted(items, key=lambda i: (turns.get(i["imdb"]) or [""])[-1])[:n]
        self.now[row] = [i["imdb"] for i in chosen]
        return chosen

    def lead(self, row, items):
        """Put today's leaders first. Short rows swap half at a time so the front still changes."""
        front = self.pick(row, items, min(LEAD, max(1, len(items) // 2)))
        ids = {i["imdb"] for i in front}
        return front + [i for i in items if i["imdb"] not in ids]

    def saved(self):
        cutoff = (dt.date.fromisoformat(self.today) - dt.timedelta(days=120)).isoformat()
        out = {}
        for row in sorted(set(self.past) | set(self.now)):
            turns = {i: list(ds) for i, ds in self.past.get(row, {}).items()}
            for i in self.now.get(row, []):
                turns.setdefault(i, []).append(self.today)
            turns = {i: ds[-2:] for i, ds in turns.items() if ds and ds[-1] >= cutoff}
            out[row] = dict(sorted(turns.items()))
        return out


def mix(items, extras):
    """Slot extras in at every third place, so new finds are visible from the start of the row."""
    out, extras = [], list(extras)
    for i in items:
        out.append(i)
        if extras and len(out) % 3 == 2:
            out.append(extras.pop(0))
    return out + extras


# ---------------------------------------------------------------- step: site
def meta(it, kind, desc=None):
    m = {"id": it["imdb"], "type": "movie" if kind == "movie" else "series", "name": it["name"]}
    if it.get("poster"):
        m["poster"] = IMG + it["poster"]
    if it.get("year"):
        m["releaseInfo"] = str(it["year"])
    m["description"] = desc if desc is not None else (it.get("overview") or "")
    if it.get("imdbRating"):
        m["imdbRating"] = str(it["imdbRating"])
    return m


def step_site():
    prof = read_json(os.path.join(DATA, "profile.json"), {"rated": []})
    cur = read_json(os.path.join(DATA, "curated.json"), {})
    fresh = read_json(os.path.join(DATA, "fresh.json"), {})
    finds = read_json(FINDS_PATH, {})
    rating_of = {r["imdb"]: r["rating"] for r in prof["rated"] if r.get("imdb")}
    turn = Rotation(read_json(ROTATION_PATH, {}), dt.date.today().isoformat())
    used = set()  # extra titles already placed in a row today
    catalogs = []

    def emit(cid, kind, name, metas):
        t = "movie" if kind == "movie" else "series"
        write_json(os.path.join(DOCS, "catalog", t, cid + ".json"), {"metas": metas}, pretty=False)
        catalogs.append({"type": t, "id": cid, "name": name})
    for kind in ("movie", "tv"):
        picks = turn.lead(f"new-for-you/{kind}", fresh.get(kind, []))[:FRESH_SHOWN]
        used.update(p["imdb"] for p in picks)
        if picks:
            emit("new-for-you", kind, "New for You",
                 [meta(p, kind, f"{p['why']}." + (f"  {p['ratings']}" if p["ratings"] else "") + "\n\n" + p["overview"]) for p in picks])
    # Your Favourites: everything rated love or favourite, for rewatching. Same titles, new leaders daily.
    for kind in ("movie", "tv"):
        favs = [r for r in prof["rated"] if r["kind"] == kind and r["rating"] in ("fave", "love") and r.get("imdb")]
        favs.sort(key=lambda r: (r["rating"] != "fave", -r.get("rank", 0)))
        if favs:
            emit("favourites", kind, "Your Favourites", [meta(r, kind) for r in turn.lead(f"favourites/{kind}", favs)])
    for ch in C.CHANNELS:
        for kind in ("movie", "tv"):
            items = [i for i in cur.get(ch["id"], {}).get(kind, []) if rating_of.get(i["imdb"]) != "dislike"]
            if not items:
                continue
            # Unseen titles take turns at the front, best fit first; ones already rated follow.
            items.sort(key=lambda i: -i.get("rank", 0))
            row = f"{ch['id']}/{kind}"
            unseen = turn.lead(row, [i for i in items if i["imdb"] not in rating_of])
            seen = [i for i in items if i["imdb"] in rating_of]
            own = {i["imdb"] for i in items}
            spare = [i for i in finds.get(ch["id"], {}).get(kind, [])
                     if i["imdb"] not in own and i["imdb"] not in used and i["imdb"] not in rating_of]
            extras = turn.pick(row + "/finds", spare, FINDS_SHOWN)
            used.update(i["imdb"] for i in extras)
            emit(ch["id"], kind, ch["name"], [meta(i, kind) for i in mix(unseen + seen, extras)])
    manifest = {
        "id": "personal.taste.catalogs",
        "version": "1.0." + dt.date.today().strftime("%Y%m%d"),
        "name": "For You",
        "description": "Personal channels built from your own ratings: new releases picked for your taste, plus curated rows. Streams come from your other add-ons, such as Torrentio.",
        "resources": ["catalog"],
        "types": ["movie", "series"],
        "idPrefixes": ["tt"],
        "catalogs": catalogs,
        "behaviorHints": {"configurable": False},
    }
    write_json(os.path.join(DOCS, "manifest.json"), manifest)
    write_json(ROTATION_PATH, turn.saved())
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    print(f"Site written: {len(catalogs)} rows in {DOCS}")


if __name__ == "__main__":
    if not TMDB_KEY and (len(sys.argv) < 2 or sys.argv[1] != "site"):
        sys.exit("TMDB_API_KEY is not set.")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "daily"
    steps = {"profile": [step_profile], "curated": [step_curated], "fresh": [step_fresh],
             "finds": [step_finds], "site": [step_site], "daily": [step_fresh, step_finds, step_site],
             "all": [step_profile, step_curated, step_fresh, step_finds, step_site]}[cmd]
    for s in steps:
        s()
