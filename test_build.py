"""Offline tests: python -m unittest. No API key or network needed."""
import contextlib
import datetime as dt
import io
import os
import shutil
import tempfile
import unittest
from unittest import mock

import build as B
import curated as C

REAL_DATA = B.DATA
KW = {"nature documentary": 1, "true crime": 2, "anthology": 3, "twist ending": 4}


class Day(dt.date):
    now = dt.date(2027, 1, 1)

    @classmethod
    def today(cls):
        return cls.now


def title(tid, kind, genres, votes=2000, avg=8.0, year=1975, country="GB", words=tuple(KW)):
    date = f"{year}-05-01"
    return {"id": tid, "title": f"T{tid}", "name": f"T{tid}", "genres": [{"id": g, "name": str(g)} for g in genres],
            "keywords": {"keywords": [{"id": KW.get(w, 9), "name": w} for w in words]}, "credits": {},
            "origin_country": [country], "vote_average": avg, "vote_count": votes, "release_date": date,
            "first_air_date": date, "external_ids": {"imdb_id": f"tt9{tid:07d}"}, "overview": "", "poster_path": None}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        data = os.path.join(self.tmp, "data")
        os.makedirs(data)
        for f in ("profile.json", "curated.json", "fresh.json"):
            shutil.copy(os.path.join(REAL_DATA, f), data)
        for name, value in {"DATA": data, "DOCS": os.path.join(self.tmp, "docs"), "CACHE": os.path.join(self.tmp, "cache"),
                            "FINDS_PATH": os.path.join(data, "finds.json"),
                            "ROTATION_PATH": os.path.join(data, "rotation.json")}.items():
            p = mock.patch.object(B, name, value)
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.object(B.dt, "date", Day)
        p.start()
        self.addCleanup(p.stop)
        Day.now = dt.date(2027, 1, 1)

    def quiet(self, f):
        with contextlib.redirect_stdout(io.StringIO()):
            return f()

    def site(self):
        self.quiet(B.step_site)
        rows = {}
        for c in B.read_json(os.path.join(B.DOCS, "manifest.json"), {})["catalogs"]:
            path = os.path.join(B.DOCS, "catalog", c["type"], c["id"] + ".json")
            rows[c["type"], c["id"]] = [m["id"] for m in B.read_json(path, {})["metas"]]
        return rows

    def reserve(self, n=60):
        B.write_json(B.FINDS_PATH, {ch: {k: [{"imdb": f"tt8{a}{b}{i:04d}", "tmdb": i, "name": "x", "rank": -i} for i in range(n)]
                                         for b, k in enumerate(r)} for a, (ch, r) in enumerate(C.FINDS.items())})


class Site(Base):
    def test_every_row_has_a_new_front_every_day(self):
        size = {}  # titles per row before any extra finds
        for reserve in (0, 60):
            self.reserve(reserve)
            before = self.site()
            size = size or {row: len(ids) for row, ids in before.items()}
            self.assertEqual(len(before), 21)
            for _ in range(30):
                Day.now += dt.timedelta(days=1)
                after = self.site()
                self.assertEqual(before.keys(), after.keys())
                for row in after:
                    n = 5 if size[row] >= 20 else 3 if size[row] >= 10 else 1  # short rows can change less
                    self.assertFalse(set(before[row][:n]) & set(after[row][:n]), (row, Day.now))
                before = after

    def test_no_pick_is_lost_or_repeated(self):
        self.reserve()
        cur = B.read_json(os.path.join(B.DATA, "curated.json"), {})
        disliked = {r["imdb"] for r in B.read_json(os.path.join(B.DATA, "profile.json"), {})["rated"] if r["rating"] == "dislike"}
        rows = self.site()
        for (t, cid), ids in rows.items():
            self.assertEqual(len(ids), len(set(ids)), cid)
            own = {i["imdb"] for i in cur.get(cid, {}).get("movie" if t == "movie" else "tv", [])} - disliked
            self.assertLessEqual(own, set(ids), cid)

    def test_every_new_for_you_title_gets_a_turn(self):
        want = {p["imdb"] for p in B.read_json(os.path.join(B.DATA, "fresh.json"), {})["movie"]}
        led = set()
        for _ in range(-(-len(want) // 10)):  # 10 lead each day
            led |= set(self.site()["movie", "new-for-you"][:10])
            Day.now += dt.timedelta(days=1)
        self.assertEqual(led, want)

    def test_running_twice_in_a_day_changes_nothing(self):
        self.reserve()
        self.site()
        Day.now += dt.timedelta(days=1)
        self.assertEqual(self.site(), self.site())


class Finds(Base):
    def run_finds(self, titles, linked=()):
        def fake(path, **params):
            if path.endswith("/recommendations"):
                return {"results": [{"id": i} for i in linked]}
            if path.startswith("/discover/"):
                return {"results": [{"id": i} for i in titles] if params["page"] == 1 else []}
            return titles[int(path.rsplit("/", 1)[1])]
        with mock.patch.object(B, "tmdb", fake):
            self.quiet(B.step_finds)
        return B.read_json(B.FINDS_PATH, {})

    def test_titles_go_only_to_rows_they_fit(self):
        out = self.run_finds({1: title(1, "movie", [80]), 2: title(2, "movie", [878], words=()), 3: title(3, "movie", [99]),
                              4: title(4, "movie", [80], avg=4.0), 5: title(5, "movie", [80], year=2026),
                              6: title(6, "movie", [80, 16])})
        where = {i: {f"{ch}/{k}" for ch, r in out.items() for k, p in r.items() if i in [x["tmdb"] for x in p]} for i in range(1, 7)}
        self.assertEqual(where[1], {"britcrime/tv", "britcrime/movie"})
        self.assertEqual(where[2], set())  # smart sci-fi needs a recommendation link
        self.assertEqual(where[3], {"nhu/tv", "nhu/movie", "casefiles/tv", "casefiles/movie"})
        self.assertEqual(where[4], set())
        self.assertNotIn("newhollywood/movie", where[5])
        self.assertEqual(where[6], set())

    def test_linked_titles_are_allowed(self):
        out = self.run_finds({2: title(2, "movie", [878], words=())}, linked=[2])
        self.assertEqual([i["tmdb"] for i in out["smartscifi"]["movie"]], [2])

    def test_failed_lookup_keeps_yesterdays_reserve(self):
        self.reserve()
        before = B.read_json(B.FINDS_PATH, {})
        with mock.patch.object(B, "tmdb", lambda *a, **k: None):
            self.quiet(B.step_finds)
        self.assertEqual(B.read_json(B.FINDS_PATH, {}), before)

    def test_every_rule_has_a_row_and_known_keywords(self):
        rows = {(c["id"], k) for c in C.CHANNELS for k in ("movie", "tv") if c.get(k)}
        self.assertEqual(rows, {(c, k) for c, r in C.FINDS.items() for k in r})
        known = set(B.read_json(os.path.join(B.DATA, "profile.json"), {})["boost_keywords"].values())
        for r in C.FINDS.values():
            for rule in r.values():
                self.assertLessEqual(set(rule.get("any_keywords", ())), known)


if __name__ == "__main__":
    unittest.main()
