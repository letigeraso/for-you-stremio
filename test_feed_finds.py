"""Offline tests for feed_finds.py."""
import datetime as dt
import os
import shutil
import tempfile
import unittest
from unittest import mock

import build as B
import feed_finds as F

TODAY = dt.date.today()


def film(tid, genres=(27,), votes=2000, avg=8.0, date="1985-01-01", home=True):
    return {"id": tid, "title": f"T{tid}", "genres": [{"id": g, "name": f"g{g}"} for g in genres], "vote_count": votes,
            "vote_average": avg, "release_date": date, "poster_path": "/p.jpg", "external_ids": {"imdb_id": f"tt{tid}"},
            "release_dates": {"results": [{"release_dates": [{"type": 4 if home else 3, "release_date": date}]}]}}


class Test(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        self.out = os.path.join(tmp, "f.json")
        recent = (TODAY - dt.timedelta(days=60)).isoformat()
        self.films = {1: film(1), 2: film(2), 3: film(3), 4: film(4, avg=3.0), 5: film(5, genres=(35,)), 6: film(6, date=recent),
                      7: film(7, date=recent, home=False), 8: film(8), 9: film(9, genres=(27, 16))}
        rows = ["movie/ryan-horror", "movie/ryan-fresh", "movie/ryan-foryou", "movie/ryan-because", "all/ryan-unfinished"]
        self.web = {"manifest.json": {"catalogs": [dict(zip(("type", "id"), r.split("/"))) for r in rows]},
                    "added.json": {"rows": {"movie/ryan-horror": {"tt8": "2026-01-01"}}}}
        for r in rows:
            self.web[f"catalog/{r}.json"] = {"metas": [{"id": "tt1", "type": "movie", "name": "Seed"}]}
        self.web["catalog/all/ryan-unfinished.json"]["metas"].append({"id": "tt3", "type": "movie", "name": "Started"})
        for obj, name, val in ((F, "OUT", self.out), (B, "CACHE", tmp), (B, "TMDB_KEY", "x"), (B, "tmdb", self.tmdb),
                               (B, "http_json", lambda u: self.web.get(u[len(F.FEED) + 1:])), (F, "print", lambda *a: None)):
            p = mock.patch.object(obj, name, val, create=name == "print")
            p.start()
            self.addCleanup(p.stop)

    def tmdb(self, path, **params):
        if path.startswith("/find/"):
            return {"movie_results": [{"id": int(path[8:])}]}
        if path.endswith("/recommendations"):
            return {"results": [{"id": i} for i in self.films if i not in (1, 6, 7)]}
        if path.startswith("/discover/"):
            return {"results": [{"id": i} for i in (6, 7)]}
        if path.startswith("/search/"):
            return {"results": []}
        return self.films[int(path.rsplit("/", 1)[1])]

    def test_only_new_fitting_titles(self):
        F.main()
        rows = B.read_json(self.out, {})["rows"]
        # not 1 (in row), 3 (in another row), 4 (poor), 5 (not horror), 8 (shown before), 9 (animation)
        self.assertEqual([m["id"] for m in rows["movie/ryan-horror"]], ["tt2"])
        self.assertIn("Fans of Seed like this", rows["movie/ryan-horror"][0]["description"])
        self.assertEqual([m["id"] for m in rows["movie/ryan-fresh"]], ["tt6"])  # 7 is only in cinemas
        self.assertNotIn("all/ryan-unfinished", rows)

    def test_unreadable_feed_changes_nothing(self):
        B.write_json(self.out, {"rows": {"keep": []}})
        del self.web["catalog/movie/ryan-fresh.json"]
        with self.assertRaises(SystemExit):
            F.main()
        self.assertEqual(B.read_json(self.out, {}), {"rows": {"keep": []}})

    def test_database_down_changes_nothing(self):
        with mock.patch.object(B, "tmdb", lambda *a, **k: None), self.assertRaises(SystemExit):
            F.main()
        self.assertFalse(os.path.exists(self.out))


if __name__ == "__main__":
    unittest.main()
