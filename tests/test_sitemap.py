"""sitemap.xml <lastmod> checks. Run: python3 -E -m unittest tests.test_sitemap

The repo build must be stable (same sitemap and manifest twice in a row). The
"content changed" scenario runs in a throwaway copy so the committed manifest
is never re-dated by a test.
"""
import datetime
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.khomeriki.design"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
sys.path.insert(0, str(ROOT))


def build(cwd):
    # -E: a stray PYTHONPATH can shadow Pillow and silently change case-study covers
    subprocess.run([sys.executable, "-E", "build.py"], cwd=cwd, check=True, capture_output=True, text=True)


def lastmods(root):
    tree = ET.parse(Path(root) / "sitemap.xml")
    return {u.findtext("s:loc", "", NS): u.findtext("s:lastmod", "", NS) for u in tree.getroot()}


class RepoSitemap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build(ROOT)
        cls.first = (ROOT / "sitemap.xml").read_bytes(), (ROOT / "sitemap-dates.json").read_bytes()
        build(ROOT)

    def test_rebuild_is_identical(self):
        self.assertEqual((ROOT / "sitemap.xml").read_bytes(), self.first[0])
        self.assertEqual((ROOT / "sitemap-dates.json").read_bytes(), self.first[1])

    def test_every_url_has_an_iso_lastmod(self):
        dates = lastmods(ROOT)
        self.assertTrue(dates)
        for loc, day in dates.items():
            self.assertRegex(day, r"^\d{4}-\d{2}-\d{2}$", loc)
            datetime.date.fromisoformat(day)

    def test_blog_dates_come_from_blog_py(self):
        from blog import published_posts
        posts = [p for p in published_posts() if not p.get("draft")]
        dates = lastmods(ROOT)
        for p in posts:
            self.assertEqual(dates[f"{SITE}/blog/{p['slug']}/"], p.get("updated") or p["date"])
        if posts:
            self.assertEqual(dates[f"{SITE}/blog/"], max(p["date"] for p in posts))

    def test_manifest_covers_the_other_pages(self):
        manifest = json.loads((ROOT / "sitemap-dates.json").read_text(encoding="utf-8"))
        for loc, day in lastmods(ROOT).items():
            path = loc[len(SITE) + 1:] + "index.html"
            if not path.startswith("blog/"):
                self.assertEqual(manifest[path]["date"], day, path)


class ContentHash(unittest.TestCase):
    def setUp(self):
        import build as b
        self.h = b.content_hash
        self.page = ('<html><head><title>T</title><meta name="description" content="D">'
                     '<link href="/a.css?v=1"></head><body><nav>N</nav>'
                     '<main><img src="/x.jpg?v=1"> body</main><footer>F</footer></body></html>')

    def test_ignores_cache_buster_and_chrome(self):
        other = self.page.replace("?v=1", "?v=2").replace("<nav>N", "<nav>N2").replace(">F<", ">F2<")
        self.assertEqual(self.h(self.page), self.h(other))

    def test_sees_main_title_and_description(self):
        for a, b in (("body</main>", "body!</main>"), ("<title>T", "<title>T2"), ('content="D"', 'content="D2"')):
            self.assertNotEqual(self.h(self.page), self.h(self.page.replace(a, b)), b)


class ChangedPage(unittest.TestCase):
    """A page whose stored hash no longer matches is re-dated to today; the rest keep their dates."""
    def test_changed_hash_moves_to_today(self):
        tmp = Path(tempfile.mkdtemp(prefix="sitemaptest-"))
        try:
            for py in ROOT.glob("*.py"):
                shutil.copy(py, tmp / py.name)
            (tmp / "assets").symlink_to(ROOT / "assets")
            manifest = json.loads((ROOT / "sitemap-dates.json").read_text(encoding="utf-8"))
            for entry in manifest.values():
                entry["date"] = "2000-01-01"
            manifest["work/index.html"]["hash"] = "stale"
            (tmp / "sitemap-dates.json").write_text(json.dumps(manifest), encoding="utf-8")
            build(tmp)
            dates = lastmods(tmp)
            today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
            self.assertEqual(dates[f"{SITE}/work/"], today)
            self.assertEqual(dates[f"{SITE}/"], "2000-01-01")
            self.assertEqual(dates[f"{SITE}/contact/"], "2000-01-01")
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
