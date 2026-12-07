"""Blog build checks. Run: python3 -E -m unittest tests.test_blog_build

The public build runs in the repo (same as `python3 build.py`). Draft and
"published" scenarios run in a throwaway copy so the committed HTML never
contains a draft.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.khomeriki.design"


def build(cwd, **env):
    # -E: a stray PYTHONPATH can shadow Pillow and silently change case-study covers
    subprocess.run([sys.executable, "-E", "build.py"], cwd=cwd, check=True, capture_output=True,
                   text=True, env={**os.environ, **env})


def scratch_copy(publish=False):
    """Copy the generator into a temp dir (assets symlinked, not copied)."""
    tmp = Path(tempfile.mkdtemp(prefix="blogtest-"))
    for py in ROOT.glob("*.py"):
        shutil.copy(py, tmp / py.name)
    (tmp / "assets").symlink_to(ROOT / "assets")
    if publish:
        src = (tmp / "blog.py").read_text(encoding="utf-8")
        (tmp / "blog.py").write_text(src.replace('"draft": True', '"draft": False'), encoding="utf-8")
    return tmp


def ld_blocks(page):
    return [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]


class PublicBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build(ROOT)

    def read(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_index_shows_empty_state_and_is_not_indexed_yet(self):
        page = self.read("blog/index.html")
        self.assertIn("The reasoning,", page)
        self.assertIn("Nothing published yet", page)
        self.assertIn(f'rel="canonical" href="{SITE}/blog/"', page)
        self.assertIn('name="robots" content="noindex"', page)
        self.assertNotIn('class="blist"', page)
        self.assertIn('href="/blog/" aria-current="page"', page)

    def test_draft_is_not_built(self):
        from blog import POSTS
        drafts = [p for p in POSTS if p.get("draft")]
        self.assertTrue(drafts)
        sitemap = self.read("sitemap.xml")
        for p in drafts:
            self.assertFalse((ROOT / "blog" / p["slug"]).exists())
            self.assertNotIn(f"/blog/{p['slug']}/", sitemap)
        self.assertNotIn("/blog/", sitemap)  # empty index stays out too

    def test_feed_is_valid_and_empty(self):
        root = ET.parse(ROOT / "blog" / "feed.xml").getroot()
        self.assertEqual(root.tag, "rss")
        self.assertEqual(root.find("channel/link").text, f"{SITE}/blog/")
        self.assertEqual(root.findall("channel/item"), [])

    def test_nav_and_footer_link_on_every_page(self):
        for rel in ["index.html", "work/index.html", "lab/index.html", "experience/index.html",
                    "contact/index.html", "404.html", "work/syniotec-ds/index.html"]:
            page = self.read(rel)
            self.assertIn('<a href="/blog/" class="nav-hide" data-trans="Blog">', page, rel)
            self.assertIn('<li><a href="/blog/">Blog</a></li>', page, rel)


class DraftPreviewBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = scratch_copy()
        build(cls.tmp, BLOG_DRAFTS="1")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_draft_page_is_built_but_noindex_and_out_of_sitemap_and_feed(self):
        page = (self.tmp / "blog/draft-placeholder/index.html").read_text(encoding="utf-8")
        self.assertIn('name="robots" content="noindex"', page)
        self.assertIn("Draft preview", page)
        self.assertNotIn("/blog/draft-placeholder/", (self.tmp / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertEqual(ET.parse(self.tmp / "blog/feed.xml").getroot().findall("channel/item"), [])

    def test_article_markup(self):
        page = (self.tmp / "blog/draft-placeholder/index.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("<h1"), 1)
        self.assertIn('<article class="barticle" lang="en">', page)
        self.assertIn('<time datetime="2026-12-07">Dec 7, 2026</time>', page)
        self.assertIn('<pre tabindex="0">', page)
        self.assertIn('class="btable" role="region" tabindex="0"', page)
        self.assertIn('href="/work/syniotec-ds/"', page)       # related case study card
        self.assertIn('property="og:type" content="article"', page)
        self.assertIn(f'rel="canonical" href="{SITE}/blog/draft-placeholder/"', page)
        posting = [n for b in ld_blocks(page) for n in b.get("@graph", []) if n.get("@type") == "BlogPosting"]
        self.assertEqual(len(posting), 1)
        self.assertEqual(posting[0]["author"]["name"], "Nodari Khomeriki")
        self.assertEqual(posting[0]["datePublished"], "2026-12-07")

    def test_index_lists_draft_with_label(self):
        page = (self.tmp / "blog/index.html").read_text(encoding="utf-8")
        self.assertIn('class="blist"', page)
        self.assertIn('<span class="bdraft">Draft</span>', page)

    def test_plain_build_after_preview_removes_draft(self):
        build(self.tmp)
        self.assertFalse((self.tmp / "blog/draft-placeholder").exists())


class PublishedBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = scratch_copy(publish=True)
        build(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_published_post_in_sitemap_feed_and_index(self):
        sitemap = (self.tmp / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn(f"{SITE}/blog/</loc>", sitemap)
        self.assertIn(f"{SITE}/blog/draft-placeholder/</loc>", sitemap)
        items = ET.parse(self.tmp / "blog/feed.xml").getroot().findall("channel/item")
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].find("link").text, f"{SITE}/blog/draft-placeholder/")
        index = (self.tmp / "blog/index.html").read_text(encoding="utf-8")
        self.assertNotIn('content="noindex"', index)
        self.assertIn('type="application/rss+xml"', index)
        post = (self.tmp / "blog/draft-placeholder/index.html").read_text(encoding="utf-8")
        self.assertNotIn('content="noindex"', post)
        self.assertNotIn("Draft preview", post)


if __name__ == "__main__":
    unittest.main()
