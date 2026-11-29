# For You: a personal Stremio add-on

Catalog rows built from one viewer's ratings. Streams come from Torrentio (or any other stream add-on), because every title is listed by its IMDb id.

## Rows
- **New for You** (films and series). Recent releases scored against the taste profile and refreshed daily.
- **Curated rows:** Natural History Unit, Case Files, Hitchcock & the Unexpected, Comedy Greats, British Crime & Mystery, Dark & Witty Crime, Nicholson & New Hollywood, Smart Sci-Fi.

## Files
- `curated.py`: the hand-picked lists, stated favourites, exclusions and boosts. Edit it to change a row.
- `build.py`: the builder (Python standard library only).
- `data/export/ratings/`: ratings exported from the Taste Calibrator.
- `data/profile.json`: learned trait weights.
- `docs/`: the add-on itself, served by GitHub Pages.

## Commands
```
python build.py all       # after changing ratings or curated.py
python build.py daily     # refresh New for You (what the daily job runs)
python serve.py           # test locally at http://127.0.0.1:7000/manifest.json
```
API keys live in `.env` locally (never committed) and in the repository's Actions secrets `TMDB_API_KEY` and `MDBLIST_API_KEY`.
