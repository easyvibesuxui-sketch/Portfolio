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
    """Copy the generator into a temp dir (assets symlinked, not copied).
    The copy keeps only the draft placeholder, so these scenarios do not
    depend on which real articles are published."""
    tmp = Path(tempfile.mkdtemp(prefix="blogtest-"))
    for py in ROOT.glob("*.py"):
        shutil.copy(py, tmp / py.name)
    (tmp / "assets").symlink_to(ROOT / "assets")
    src = (tmp / "blog.py").read_text(encoding="utf-8")
    src += '\nPOSTS = [p for p in POSTS if p["slug"] == "draft-placeholder"]\n'
    if publish:
        src = src.replace('"draft": True', '"draft": False')
    (tmp / "blog.py").write_text(src, encoding="utf-8")
    return tmp


def ld_blocks(page):
    return [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]


class PublicBuild(unittest.TestCase):
    """The real repo build: every published post is live, drafts are not."""
    @classmethod
    def setUpClass(cls):
        build(ROOT)
        from blog import published_posts
        cls.posts = published_posts()

    def read(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_draft_is_not_built(self):
        from blog import POSTS
        drafts = [p for p in POSTS if p.get("draft")]
        sitemap = self.read("sitemap.xml")
        for p in drafts:
            self.assertFalse((ROOT / "blog" / p["slug"]).exists())
            self.assertNotIn(f"/blog/{p['slug']}/", sitemap)

    def test_published_posts_in_index_sitemap_and_feed(self):
        index = self.read("blog/index.html")
        sitemap = self.read("sitemap.xml")
        links = [i.find("link").text for i in
                 ET.parse(ROOT / "blog" / "feed.xml").getroot().findall("channel/item")]
        self.assertEqual(links, [f"{SITE}/blog/{p['slug']}/" for p in self.posts])
        if self.posts:
            self.assertIn(f"{SITE}/blog/</loc>", sitemap)
            self.assertNotIn('content="noindex"', index)
        for p in self.posts:
            self.assertIn(f'href="/blog/{p["slug"]}/"', index)
            self.assertIn(f"{SITE}/blog/{p['slug']}/</loc>", sitemap)
            page = self.read(f"blog/{p['slug']}/index.html")
            self.assertEqual(page.count("<h1"), 1)
            self.assertNotIn('content="noindex"', page)
            for slug in p.get("related", []):
                self.assertTrue((ROOT / "work" / slug / "index.html").exists(), slug)

    def test_nav_and_footer_link_on_every_page(self):
        for rel in ["index.html", "work/index.html", "lab/index.html", "experience/index.html",
                    "contact/index.html", "404.html", "work/syniotec-ds/index.html"]:
            page = self.read(rel)
            self.assertIn('<a href="/blog/" class="nav-hide" data-trans="Blog">', page, rel)
            self.assertIn('<li><a href="/blog/">Blog</a></li>', page, rel)

    def test_case_pages_link_the_posts_that_name_them(self):
        """Reverse lookup of post["related"]: every case a post names links
        back to it, cases no post names have no Writing block."""
        expected = {}
        for p in self.posts:
            for slug in p.get("related", []):
                expected.setdefault(slug, []).append(p["slug"])
        self.assertTrue(expected)
        for case in (ROOT / "work").glob("*/index.html"):
            slug = case.parent.name
            page = case.read_text(encoding="utf-8")
            linked = re.findall(r'<section class="case-writing.*?</section>', page, re.S)
            if slug not in expected:
                self.assertEqual(linked, [], slug)
                continue
            self.assertEqual(len(linked), 1, slug)
            hrefs = re.findall(r'href="/blog/([^"/]+)/"', linked[0])
            self.assertEqual(hrefs, expected[slug], slug)

    def test_case_pages_expected_today(self):
        # the pairs AIL-237 asked for, so a broken lookup cannot pass silently
        pairs = {
            "syniotec-sam": ["construction-software-ux", "b2b-saas-design-system"],
            "syniotec-sam-mobile": ["construction-software-ux", "b2b-saas-design-system"],
            "syniotec-ds": ["construction-software-ux", "b2b-saas-design-system"],
            "syniotec-ram": ["equipment-rental-software-ux"],
            "syniotec-ram-mobile": ["equipment-rental-software-ux"],
            "halyk-open-banking": ["open-banking-consent-ux"],
            "halyk-onboarding": ["open-banking-consent-ux"],
            "halyk-bank": ["open-banking-consent-ux"],
        }
        for case, posts in pairs.items():
            page = self.read(f"work/{case}/index.html")
            for post in posts:
                self.assertIn(f'href="/blog/{post}/"', page, case)
            self.assertNotIn("/blog/draft-placeholder/", page, case)

    def test_home_links_the_three_newest_posts(self):
        page = self.read("index.html")
        block = re.search(r'<section class="s-writing.*?</section>', page, re.S)
        self.assertIsNotNone(block)
        hrefs = re.findall(r'href="/blog/([^"/]+)/"', block.group(0))
        self.assertEqual(hrefs, [p["slug"] for p in self.posts[:3]])
        for p in self.posts[:3]:
            self.assertIn(f'<time datetime="{p["date"]}">', block.group(0))
        self.assertNotIn("/blog/draft-placeholder/", page)


class EmptyBuild(unittest.TestCase):
    """No published posts yet: empty state, noindex, out of sitemap."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = scratch_copy()
        build(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_index_shows_empty_state_and_is_not_indexed_yet(self):
        page = (self.tmp / "blog/index.html").read_text(encoding="utf-8")
        self.assertIn("The reasoning,", page)
        self.assertIn("Nothing published yet", page)
        self.assertIn(f'rel="canonical" href="{SITE}/blog/"', page)
        self.assertIn('name="robots" content="noindex"', page)
        self.assertNotIn('class="blist"', page)
        self.assertIn('href="/blog/" aria-current="page"', page)
        self.assertNotIn("/blog/", (self.tmp / "sitemap.xml").read_text(encoding="utf-8"))

    def test_feed_is_valid_and_empty(self):
        root = ET.parse(self.tmp / "blog" / "feed.xml").getroot()
        self.assertEqual(root.tag, "rss")
        self.assertEqual(root.find("channel/link").text, f"{SITE}/blog/")
        self.assertEqual(root.findall("channel/item"), [])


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

    def test_draft_never_linked_from_cases_or_home(self):
        # draft-placeholder names syniotec-ds and syniotec-sam as related
        for rel in ["index.html", "work/syniotec-ds/index.html", "work/syniotec-sam/index.html"]:
            page = (self.tmp / rel).read_text(encoding="utf-8")
            self.assertNotIn("/blog/draft-placeholder/", page, rel)
            self.assertNotIn('class="case-writing', page, rel)
            self.assertNotIn('class="s-writing', page, rel)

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
