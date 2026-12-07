"""Blog posts for khomeriki.design (/blog/ and /blog/<slug>/).

Same idea as lab.py: one dict per post, `build.py` turns them into pages.

Fields
  slug         URL part, lowercase-with-dashes: /blog/<slug>/
  title        plain text, no HTML
  date         publication date, ISO "YYYY-MM-DD" (sort key, newest first)
  updated      optional ISO date, used as dateModified in JSON-LD
  description  one sentence: list dek, meta description, RSS summary
  tags         list of topic labels; the first one is the article kicker
  cover        optional image path under /assets/blog/ (1600x900 jpg); None = no cover
  cover_alt    alt text for the cover (required when cover is set)
  caption      optional caption under the cover
  body         simple HTML: <p>, <h2>, <h3>, <ul>/<ol>, <blockquote>, <figure>,
               <pre><code>, <table>, <hr>. <pre> blocks and tables are made
               keyboard-scrollable by the build, nothing to add by hand.
  related      case-study slugs from PROJECTS (max 3, shown in this order)
  draft        True = never built into the public site, sitemap or RSS.

Preview drafts locally / on the preview server with
    BLOG_DRAFTS=1 python3 build.py
Draft pages then carry noindex and a "Draft" label. Never commit a build made
with BLOG_DRAFTS=1: run plain `python3 build.py` before committing.

Facts only: no invented metrics, clients or results (same rule as cases.py).
"""

import os

POSTS = [
    # Placeholder so the build has something to render in draft preview.
    # Not an article: replace it with an approved post (and drop this entry)
    # before publishing.
    {
        "slug": "draft-placeholder",
        "title": "Draft placeholder — not an article",
        "date": "2026-12-07",
        "description": "Placeholder entry that shows how an article page is laid out. It is a draft and is never published.",
        "tags": ["Placeholder", "Draft"],
        "cover": None,
        "cover_alt": "",
        "body": """
<p>This is placeholder text. It only exists so the article layout can be checked in the draft preview: body copy, headings, lists, a quote, a code block and a table. Replace the whole entry with a real, fact-checked article before anything is published.</p>
<h2>Placeholder heading, level two</h2>
<p>Placeholder paragraph with an <a href="/work/">inline link to the work page</a> and a piece of <code>inline code</code>. The reading column is capped near 680px so lines stay readable.</p>
<ul>
  <li>Placeholder list item one.</li>
  <li>Placeholder list item two, a little longer so it wraps onto a second line on narrow screens.</li>
  <li>Placeholder list item three.</li>
</ul>
<h3>Placeholder heading, level three</h3>
<ol>
  <li>First placeholder step.</li>
  <li>Second placeholder step.</li>
</ol>
<blockquote><p>Placeholder quotation used only to check the quote style.</p><footer>Placeholder attribution</footer></blockquote>
<pre><code>// placeholder code block
const placeholder = true;</code></pre>
<table>
  <thead><tr><th>Column</th><th>Placeholder</th></tr></thead>
  <tbody><tr><td>Row one</td><td>Placeholder value</td></tr><tr><td>Row two</td><td>Placeholder value</td></tr></tbody>
</table>
<hr>
<p>End of placeholder text.</p>
""",
        "related": ["syniotec-ds", "syniotec-sam"],
        "draft": True,
    },
]


def show_drafts():
    """True only for preview builds (BLOG_DRAFTS=1)."""
    return os.environ.get("BLOG_DRAFTS") == "1"


def published_posts(include_drafts=False):
    """Posts newest first. Drafts and undated entries stay out unless
    include_drafts is set (preview builds only)."""
    return sorted(
        (p for p in POSTS
         if p.get("date") and (include_drafts or not p.get("draft"))),
        key=lambda p: p["date"],
        reverse=True,
    )
