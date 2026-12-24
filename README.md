# For You: a personal Stremio add-on

Catalog rows built from one viewer's ratings. Streams come from Torrentio (or any other stream add-on), because every title is listed by its IMDb id.

## Rows
Every row refreshes daily. Up to 10 titles take a turn at the front, and the ones that have waited longest go next.

- **New for You** (films and series). Recent releases scored against the taste profile.
- **Your Favourites:** titles rated love or favourite. The order changes daily; the titles change only when the ratings do.
- **Curated rows** (hand-picked titles plus up to 6 matching finds a day): Modern Greats, Twists & Turns, Natural History Unit, Case Files, Hitchcock & the Unexpected, Comedy Greats, British Crime & Mystery, Dark & Witty Crime, Nicholson & New Hollywood, Smart Sci-Fi.

## Files
- `curated.py`: the hand-picked lists, stated favourites, exclusions and boosts. Edit it to change a row. `FINDS` sets what the daily job may add to each one.
- `build.py`: the builder (Python standard library only).
- `data/export/ratings/`: ratings exported from the Taste Calibrator.
- `data/profile.json`: learned trait weights.
- `feed_finds.py`: finds new titles for the separate `feed` add-on and writes `docs/feed-finds.json`.
- `data/finds.json`, `data/rotation.json`: reserve titles for each row, and when each title last had a turn.
- `docs/`: the add-on itself, served by GitHub Pages.

## Commands
```
python build.py all       # after changing ratings or curated.py
python build.py daily     # refresh every row (what the daily job runs)
python -m unittest        # run the tests (no API key needed)
python serve.py           # test locally at http://127.0.0.1:7000/manifest.json
```
API keys live in `.env` locally (never committed) and in the repository's Actions secrets `TMDB_API_KEY` and `MDBLIST_API_KEY`.
