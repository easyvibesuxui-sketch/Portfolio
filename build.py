#!/usr/bin/env python3
"""
NK · Glass — static site generator.

There is no framework here on purpose: the whole site is five HTML
documents that share one shell. Editing this file and re-running it is
the only way pages should be changed, so the nav, footer and meta can
never drift apart between pages.

    python3 build.py
"""
import os, json, re, shutil, struct, sys, glob, html, hashlib
from cases import CASES
from cv import ROLES as CV_ROLES, EDUCATION, CERTS, LANGUAGES, TOOLS
from lab import LAB
from blog import published_posts as blog_published_posts, show_drafts as blog_show_drafts

ROOT = os.path.dirname(os.path.abspath(__file__))
V = "249"                       # cache-buster for css/js

SITE = "https://www.khomeriki.design"   # apex 307s to www, so www is canonical
# Self-hosted Umami visitor counter (cookieless). data-domains: only the live www host
# counts, so local and preview builds send nothing.
UMAMI_TAG = ('<script defer src="https://stats.23-88-49-185.sslip.io/script.js" '
             'data-website-id="0e5886f5-acda-412f-9df9-3fdc83607104" '
             'data-domains="www.khomeriki.design"></script>')
EMAIL = "contact@khomeriki.design"
PHONE = "+995 99 460466"
PHONE_HREF = "+99599460466"
# the ATS-friendly CV, generated from tools/resume/cv.html; /cv redirects here
CV_URL = "/assets/cv/Nodari_Khomeriki_Senior_Product_Designer_CV.pdf"
PORTFOLIO_URL = "/assets/cv/Nodari_Khomeriki_Portfolio.pdf"

NAV = [
    ("work",       "/work/",       "Work"),
    ("lab",        "/lab/",        "AI Lab"),
    ("blog",       "/blog/",       "Blog"),
    ("experience", "/experience/", "Experience"),
    ("contact",    "/contact/",    "Contact"),
]

# ---------------------------------------------------------------- projects
# (slug, title, badge, tags, note)
PROJECTS = [
 ("ioka","IOKA","Real estate","Brand &amp; Web|Data viz","Dubai property portal. Off-plan, resale and rental in one search."),
 ("seu","SEU","Education","Brand &amp; Web|SaaS","Georgian National University. Institutional site across faculties, admissions and research."),
 ("seu-student","SEU · Student","EdTech","SaaS","Student portal. Registration, credits, library and surveys behind one login."),
 ("seu-admin","SEU · Registry","EdTech","SaaS|Data viz","Staff console. One student record, thirty departments editing it."),
 ("syniotec-sam","Syniotec · SAM","SaaS","SaaS|Data viz|Design system","Platform for construction companies. Equipment and people planned as one crew."),
 ("syniotec-ram","Syniotec · RAM","SaaS","SaaS|AI","Platform for rental companies. Planning board, overuse alerts and AI-read handovers."),
 ("syniotec-sam-mobile","Syniotec · SAM Mobile","Field app","Mobile|SaaS","Smart Asset Manager on site. Shifts, transport, workshop and equipment."),
 ("syniotec-ram-mobile","Syniotec · RAM Mobile","Field app","Mobile|SaaS","Rental Asset Manager on site. Fleet, contracts, tasks and handover in four tabs."),
 ("syniotec-ds","Syniotec · Design System","Design system","Design system|SaaS","The Figma library behind SAM. 42 pages of foundations, components and page layouts."),
 ("halyk-bank","Halyk Bank Georgia","Fintech","Fintech|Brand &amp; Web","Internet bank. The deposit-opening flow, rebuilt around the choice rather than the form."),
 ("halyk-onboarding","Halyk · Onboarding","Fintech","Fintech|Mobile","Mobile app registration. Three fields, two state lookups and seven ways it can end."),
 ("halyk-open-banking","Halyk · Open Banking","Fintech","Fintech|Brand &amp; Web","Consent portal for inter-bank access. Permission by scope, account and currency."),
 ("halyk-cards","Halyk · Cards","Brand","Fintech|Brand &amp; Web","Card family for Halyk Bank Georgia. Credit, debit, gold, platinum and business."),
 ("veon","VEON","Data viz","Data viz|Brand &amp; Web","Chart and table set for a seven-market telecom group. Four themes, one geometry."),
 ("deutsche-bank","Deutsche Bank","Data viz","Fintech|Data viz","One chart grammar for analysts reading forty a day."),
 ("barclays-bank","Barclays","Data viz","Fintech|Data viz","Charting tool for bank employees. Publishable output without a designer in the loop."),
 ("neuro-pilot","Neuro Pilot","Health","Mobile|Brand &amp; Web","Georgian-language mental wellbeing app. Psychoeducation, self-assessment and guided practice."),
 ("chat-bar","Chat Bar","Social","Mobile|Brand &amp; Web","Check in to a bar, see who else is there. Location-based social, without a map of people."),
 ("opla-delivery","Opla Delivery","Mobile","Mobile","Courier app. Two piles that empty, and the day&rsquo;s pay behind them."),
 ("opla-fulfilment","Opla Fulfilment","Mobile","Mobile|SaaS","In-store picking. A list that counts down and a receipt that admits shortfalls."),
 ("tichera","Tichera","Marketplace","SaaS|Brand &amp; Web","Tutoring marketplace plus both dashboards &mdash; calendar, classroom, notifications."),
 ("meetsland","Meetsland","Social","Brand &amp; Web|Mobile","Online dating platform. Profiles, matching, in-app video and the safety layer under it."),
 ("mvb-redesign","MVB Club","Web","Brand &amp; Web","London online-coaching business. One scrolling page that ends in an application."),
   ("mvb-quiz","MVB Club Quiz","Web","Brand &amp; Web","Four-question onboarding quiz for a coaching service. Campaign, not form."),
 ("marketcolor","Marketcolor","Web","Brand &amp; Web","London content agency. A thirteen-year commission log instead of a portfolio."),
 ("miniso","Miniso Georgia","Retail","E-commerce|Brand &amp; Web","1100 results a section. Curated entrances and a basket built to grow."),
 ("home-market","Home Market","Retail","E-commerce|Mobile","Android tablet grocery app. Reorder first, and a barcode scanner for the fridge."),
 ("asorti","Assorti","Retail","E-commerce","Confectionery e-commerce. Cakes, pastries and made-to-order."),
 ("villey","Villey","Product","SaaS|Brand &amp; Web","Virtual farms mapped onto real ones in Africa. The farm asks, the owner answers."),
 ("barlepie","Barlepie","Data viz","Data viz|SaaS","Chart templates you can fill, style and embed. No designer, no developer."),
 ("11-corners","11 Corners","Travel","Brand &amp; Web|E-commerce","Georgian tour marketplace. Sells a season first, a catalogue last."),
 ("tales","Tales with Tails","Editorial","Brand &amp; Web","Georgian myth archive. Found by map, by region or by word."),
 ("mult-georgia","Mult Georgia","Retail","E-commerce|Brand &amp; Web","Georgian multi-vendor marketplace. Groceries to smartphones, one shelf."),
]

SERVICES = [
 ("Product &amp; UX design","Discovery, flows, prototypes and the research to justify them. End-to-end ownership from problem to release."),
 ("Design systems","Token architecture, component libraries and the documentation that keeps a team consistent as it grows."),
 ("Fintech &amp; data visualisation","Dashboards, reporting and trading-grade density. Making high-stakes numbers readable at a glance."),
 ("AI product interfaces","Interaction patterns for models that are probabilistic — trust, transparency, correction and graceful failure."),
 ("Mobile &amp; web apps","iOS, Android and responsive web experiences built to survive real usage, not just the case study."),
 ("Web &amp; brand","Marketing sites and the visual layer around a product — card families, campaign pages — specified so engineering builds them as designed."),
]

# (title, one-line summary, longer description)
# The summaries are written rather than derived: taking the first sentence
# gave "Explore — Wide and cheap.", which means nothing without the rest of
# the paragraph. Still one source of truth, so the two pages cannot drift.
STEPS = [
 ("Frame",
  "Who it is for, what they are trying to finish, and what failure costs them.",
  "Before anything is drawn: who is this for, what are they actually trying to finish, and what does failure cost them. Most of the value in a project is decided here."),
 ("Explore",
  "Wide and cheap — enough options that the choice is a decision, not the first idea.",
  "Wide and cheap. Flows, sketches, competing structures — enough options that the chosen one is a decision rather than the first idea that appeared."),
 ("Build the system",
  "Tokens, components and states, so screens become assemblies instead of drawings.",
  "Tokens, components, states. Once the vocabulary exists, screens stop being drawings and start being assemblies, and the team can move without me."),
 ("Ship",
  "In engineering's tooling, closing the gap between the file and the browser.",
  "Working with engineering in their tooling, reviewing the real build, fixing the gap between the file and the browser. Design that never ships isn't design."),
 ("Watch",
  "Session review, tickets and analytics — so the next pass is informed, not imagined.",
  "What people actually do with it. Session review, support tickets, analytics — then the next iteration is informed instead of imagined."),
]

CAPS = ["Figma","Design systems","Prototyping","User research","Usability testing","Information architecture",
        "Data visualisation","Design tokens","WCAG accessibility","Adobe XD","Photoshop","Illustrator","InDesign","Claude Code","Midjourney","Kling",
        "Design ops","Workshop facilitation","Design QA","AI product patterns"]


# ---------------------------------------------------------------- gradients
# (first tag -> slab gradient). Kept inside the brand's warm/plum range:
# the reference component's neon pairs (#4dff03, #00d0ff, #ff0058) would
# have put seven unrelated hues on one page.
TAG_GRADIENT = {
    "Fintech":      ("#6e6c6a", "#2a2a2c"),
    "SaaS":         ("#7a7876", "#232325"),
    "AI":           ("#8a8785", "#2e2e30"),
    "Mobile":       ("#75736f", "#1f1f21"),
    "Data viz":     ("#66645f", "#26262a"),
    "E-commerce":   ("#807d78", "#2b2b2d"),
    "Brand &amp; Web": ("#95918c", "#333336"),
}
DEFAULT_GRADIENT = ("#7a7876", "#26262a")


def image_size(path):
    """(width, height) for a JPEG or PNG, using only the stdlib.

    build.py has no dependencies and should keep it that way, so this
    reads the dimensions out of the file header rather than pulling in
    Pillow just to decide which mockup a screen belongs in.
    """
    try:
        with open(path, "rb") as f:
            head = f.read(24)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:2] != b"\xff\xd8":
                return None
            f.seek(2)
            while True:
                b = f.read(1)
                while b and b != b"\xff":
                    b = f.read(1)
                while b == b"\xff":
                    b = f.read(1)
                if not b:
                    return None
                marker = b[0]
                # SOF0..SOF15, minus the non-frame markers in that range
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    f.read(3)
                    h, w = struct.unpack(">HH", f.read(4))
                    return w, h
                seg = struct.unpack(">H", f.read(2))[0]
                f.seek(seg - 2, 1)
    except Exception:
        return None


def local_for(url):
    """The file on disk behind a /assets/... URL, version query stripped."""
    return os.path.join(ROOT, url.split("?")[0].lstrip("/"))


def flat_edge(path):
    """The colour of an image's left and right edges, if they are one flat
    colour (a presentation image on a plain ground); None otherwise."""
    try:
        from PIL import Image
        import numpy as np
        a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    except Exception:
        return None
    cols = np.concatenate([a[:, :6], a[:, -6:]], 1).reshape(-1, 3)
    if cols.std(0).max() > 6:
        return None
    r, g, b = cols.mean(0).round().astype(int)
    return f"rgb({r},{g},{b})"


def is_light(path):
    """True when an image is mostly a light ground (a presentation on
    #e2e2e2): darkening it behind a device turns it to mud, so such covers
    keep their light ground. False without Pillow."""
    try:
        from PIL import Image, ImageStat
        return ImageStat.Stat(Image.open(path).convert("L")).mean[0] > 175
    except Exception:
        return False


def widened(slug, path):
    """Pad a presentation image out to 16:9 by repeating its edge pixels
    (softened), written once next to the source. Only for images whose side
    edges are light and calm — a photo edge repeated would streak."""
    try:
        from PIL import Image, ImageFilter
        import numpy as np
        im = Image.open(path).convert("RGB"); w, h = im.size
    except Exception:
        return None
    if w / h >= 16 / 9 - 0.02:
        return None
    a = np.asarray(im).astype(np.float32)
    edges = np.concatenate([a[:, :4], a[:, -4:]], 1)
    if edges.mean() < 150 or np.abs(np.diff(edges, axis=0)).mean() > 3:
        return None
    W = round(h * 16 / 9); pl = (W - w) // 2; pr = W - w - pl
    def ground(col):
        # a running median down the edge: keeps the ground's gradient but
        # drops anything thin that touches the edge (a laptop's base)
        k = 121; padc = np.pad(col, ((k // 2, k // 2), (0, 0)), mode="edge")
        win = np.lib.stride_tricks.sliding_window_view(padc, k, axis=0)
        return np.median(win, axis=-1)[:, None, :]
    left = np.repeat(ground(a[:, 0]), pl, 1); right = np.repeat(ground(a[:, -1]), pr, 1)
    # the image's own outer strip fades into that ground, so something the
    # original crop cut through (a laptop base running off the edge) fades
    # out instead of being carried on as a stripe
    fw = max(8, round(w * 0.02))
    t = np.linspace(0, 1, fw)[None, :, None]; t = t * t * (3 - 2 * t)
    a = a.copy()
    # only a thin thing is faded (under an eighth of the height touching
    # that edge); a device cut by the edge stays as it is
    def thin(col, g):
        return (np.abs(col - g[:, 0]).max(1) > 18).mean() < 0.125
    if thin(a[:, 0], left):
        a[:, :fw] = left[:, :1] * (1 - t) + a[:, :fw] * t
    if thin(a[:, -1], right):
        a[:, -fw:] = a[:, -fw:] * (1 - t[:, ::-1]) + right[:, :1] * t[:, ::-1]
    out = np.concatenate([left, a, right], 1).clip(0, 255).astype(np.uint8)
    o = Image.fromarray(out)
    # soften only the padding so the seam has no hard column
    blur = o.filter(ImageFilter.GaussianBlur(6))
    m = Image.new("L", o.size, 255); m.paste(0, (pl + 2, 0, pl + w - 2, h))
    o.paste(blur, (0, 0), m)
    rel = f"assets/projects/{slug}-wide.jpg"
    o.save(os.path.join(ROOT, rel), quality=90)
    return f"/{rel}?v={V}"


def device_for(url):
    """Portrait screens go in a phone, landscape ones in a laptop.

    Deciding on the file rather than on the project's tags means a case
    with both an app and a marketing site frames each screen correctly.
    """
    rel = url.split("?")[0].lstrip("/")
    size = image_size(os.path.join(ROOT, rel))
    if not size:
        return "laptop"
    w, h = size
    # 1000px and wider is a desktop capture, however tall: a long chart
    # page in a phone frame claimed it was a mobile app
    if w >= 1000:
        return "laptop"
    return "phone" if h > w * 1.15 else "laptop"


def first_sentence(text):
    """Trim a long description down to its first sentence."""
    return text.split(". ")[0].rstrip(".") + "."


def card_chips(badge, tags):
    """Tag chips for a project card.

    `tags` is the filter taxonomy; `badge` is a sector label. On 17 of 24
    projects the badge just repeats a tag ("SaaS" / "SaaS|Data viz"), but on
    the other 7 it carries something the taxonomy has no word for — EdTech,
    Social, Retail. So the badge is only rendered when it is not already
    covered, which keeps the chips informative instead of repetitive and
    needs no per-project bookkeeping.
    """
    tl = [t.strip() for t in tags.split("|") if t.strip()]
    parts = [b.strip() for b in badge.split("·") if b.strip()]
    covered = all(any(pt.lower() in t.lower() for t in tl) for pt in parts)
    out = "".join(f'<span class="wtag">{t}</span>' for t in tl)
    if not covered:
        out += f'<span class="wtag is-sector">{badge}</span>'
    return out


def gradient_for(tags):
    first = tags.split("|")[0].strip()
    return TAG_GRADIENT.get(first, DEFAULT_GRADIENT)


EYES = os.path.exists(os.path.join(ROOT, "assets", "home", "eyes", "manifest.json"))
REVEAL = os.path.exists(os.path.join(ROOT, "assets", "home", "preload-eyes.mp4"))
# the small creatures that live around the site (assets/js/peek.js)
try:
    PEEK_MAN = json.load(open(os.path.join(ROOT, "assets", "eyes", "manifest.json")))
except (OSError, ValueError):
    PEEK_MAN = {}
PEEK = bool(PEEK_MAN)


def eye(cid, cls="", reach=None):
    """One of the creatures, small, looking at the visitor. Decorative:
    hidden from assistive tech, never carries content."""
    if not PEEK:
        return ""
    g = PEEK_MAN[cid]["geom"]
    r = f' data-reach="{reach}"' if reach else ""
    return (f'<span class="eye {cls}" data-eye="{cid}"{r} '
            f'style="aspect-ratio:{g["w"]}/{g["h"]}" aria-hidden="true"></span>')


def peek_row():
    """Four of them peering over the top of the dark band below."""
    if not PEEK:
        return ""
    return (f'\n<div class="peek-row" aria-hidden="true">'
            f'{eye("d", "pk pk--1", 160)}{eye("c", "pk pk--2")}{eye("p1", "pk pk--3", 260)}{eye("b", "pk pk--4")}'
            f'</div>\n')

def preload_html():
    """The home page's first beat. A Kling loop when the file exists, the
    drawn star-dust otherwise — decided here, at build time, so the page
    never references a file that is not there."""
    if REVEAL and EYES:
        return f'''<div class="preload preload--reveal" id="preload" data-mode="reveal" aria-hidden="true">
  <video class="preload-reveal" src="/assets/home/preload-eyes.mp4?v={V}"
         muted playsinline autoplay preload="auto"></video>
  <span class="preload-skip mono">Click to skip</span>
</div>
'''
    vid = os.path.exists(os.path.join(ROOT, "assets", "home", "preload.mp4"))
    media = (f'<video class="preload-vid" src="/assets/home/preload.mp4?v={V}" '
             f'muted loop playsinline autoplay preload="auto"></video>'
             if vid else '<canvas class="preload-cv" id="preloadcv"></canvas>')
    return f'''<div class="preload" id="preload" aria-hidden="true">
  {media}
  <div class="preload-in">
    <span class="preload-mark">NK</span>
    <span class="preload-num mono"><i>0</i></span>
  </div>
  <span class="preload-bar" aria-hidden="true"><i></i></span>
</div>
'''


def hero_media():
    """Hero layers. With the Kling clip present: the video at the bottom in
    graphite (CSS grayscale), and a canvas above it that copies the same
    frame in full colour and is masked to a pool under the pointer. One
    clip, drawn twice — so the colour and the graphite can never drift
    apart the way two separately generated clips would. Without the clip,
    the drawn field stands in."""
    if EYES:
        return (f'<canvas class="s1-eyes" id="s1eyes" data-base="/assets/home/eyes/" '
                f'data-v="{V}" aria-hidden="true"></canvas>')
    vid = os.path.exists(os.path.join(ROOT, "assets", "home", "hero-space.mp4"))
    if not vid:
        return '<canvas class="s1-v" id="s1space" aria-hidden="true"></canvas>'
    # With the clip present the drawn field is left out entirely — running
    # it under a video nobody can see through would just burn a frame loop.
    return (f'<video class="s1-vid" id="s1vid" src="/assets/home/hero-space.mp4?v={V}" '
            f'poster="/assets/home/hero-space-poster.jpg?v={V}" '
            f'muted loop playsinline autoplay preload="auto" aria-hidden="true"></video>'
            f'\n  <canvas class="s1-hot" id="s1hot" aria-hidden="true"></canvas>')


def person_node():
    return {
        "@type": "Person",
        "@id": SITE + "/#person",
        "name": "Nodari Khomeriki",
        "givenName": "Nodari",
        "familyName": "Khomeriki",
        "alternateName": ["ნოდარი ხომერიკი", "ნოდარ ხომერიკი", "Nodar Khomeriki"],
        "jobTitle": "Senior Product Designer",
        "description": "Senior product and UX designer in Tbilisi, Georgia: B2B SaaS, fintech and design systems.",
        "url": SITE + "/",
        "image": SITE + "/assets/og.jpg?v=" + V,
        "email": "mailto:" + EMAIL,
        "address": {"@type": "PostalAddress", "addressLocality": "Tbilisi", "addressCountry": "GE"},
        "worksFor": {"@type": "Organization", "name": "syniotec", "url": "https://syniotec.com/"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "Georgian Technical University", "url": "https://www.gtu.edu.ge/"},
        "knowsLanguage": ["ka", "en", "ru", "de"],
        "knowsAbout": ["Product design", "UX design", "UI design", "Design systems", "B2B SaaS", "Fintech", "Open banking", "Data visualisation", "Mobile app design", "Usability testing", "Figma", "AI product interfaces", "AI-assisted prototyping"],
        "sameAs": ["https://www.linkedin.com/in/nodari-khomeriki-401151b2/", "https://dribbble.com/SimpleVibes"],
    }


def person_ld():
    """Person + WebSite structured data, home page only."""
    data = {
        "@context": "https://schema.org",
        "@graph": [person_node(), {
            "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
            "name": "Nodari Khomeriki",
            "alternateName": ["khomeriki.design", "Khomeriki Design"],
            "publisher": {"@id": SITE + "/#person"}, "inLanguage": "en",
        }],
    }
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + '</script>\n')


def build_case_og(slug, title):
    """Path of the case's 1200×630 share card, assets/og/<slug>.jpg.

    The cards are made by tools/build_og.py --cases in the site og.jpg
    style. A case without a card gets one drawn here (needs Pillow and
    tools/fonts/); without them the page falls back to the site og.jpg."""
    dest = os.path.join(ROOT, "assets", "og", f"{slug}.jpg")
    if os.path.exists(dest):
        return dest
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        from build_og import case_card_file
        project = next(p for p in PROJECTS if p[0] == slug)
        case_card_file(slug, project[1], project[3])
        return dest
    except Exception:
        return None


def case_ld(slug, name, desc, has_cover):
    """CreativeWork + BreadcrumbList for one case study, tied to the Person
    defined on the home page, so each project can surface for its own name
    and for "Nodari Khomeriki <project>" searches."""
    url = f"{SITE}/work/{slug}/"
    work = {
        "@type": "CreativeWork",
        "@id": url + "#work",
        "name": name,
        "about": name,
        "description": desc,
        "url": url,
        "inLanguage": "en",
        "author": {"@type": "Person", "@id": SITE + "/#person", "name": "Nodari Khomeriki", "url": SITE + "/"},
        "creator": {"@id": SITE + "/#person"},
        "keywords": ", ".join(t.strip() for t in next((p[3] for p in PROJECTS if p[0] == slug), "").split("|") if t.strip()),
        "isPartOf": {"@id": SITE + "/#website"},
    }
    if has_cover:
        og_path = os.path.join(ROOT, "assets", "og", f"{slug}.jpg")
        work["image"] = f"{SITE}/assets/og/{slug}.jpg" if os.path.exists(og_path) else f"{SITE}/assets/projects/{slug}.jpg"
    crumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Work", "item": SITE + "/work/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }
    data = {"@context": "https://schema.org", "@graph": [work, crumbs]}
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + '</script>\n')


def listing_ld(page, title, desc, path):
    """CollectionPage (/work/ with an ItemList of the case studies, /lab/)
    or ContactPage (/contact/), tied to the Person and WebSite from the home
    page. Name and description are the page's own <title> and meta text."""
    url = SITE + path
    person = {"@type": "Person", "@id": SITE + "/#person", "name": "Nodari Khomeriki", "url": SITE + "/"}
    node = {
        "@type": "ContactPage" if page == "contact" else "CollectionPage",
        "@id": url + "#page",
        "url": url,
        "name": html.unescape(title),
        "description": html.unescape(desc),
        "inLanguage": "en",
        "isPartOf": {"@id": SITE + "/#website"},
    }
    if page == "contact":
        node["mainEntity"] = person
    else:
        node["author"] = person
    if page == "work":
        node["mainEntity"] = {
            "@type": "ItemList",
            "numberOfItems": len(PROJECTS),
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": html.unescape(title_),
                 "url": f"{SITE}/work/{slug}/"}
                for i, (slug, title_, _b, _t, _n) in enumerate(PROJECTS, 1)],
        }
    data = {"@context": "https://schema.org", **node}
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + '</script>\n')


def head(title, desc, path, page, ld="", og_image=None, og_alt=None, og_type="website", noindex=False, canonical=True):
    canon = SITE + path
    og_image = og_image or f"{SITE}/assets/og.jpg?v={V}"
    if page == "experience":
        profile = {"@context": "https://schema.org", "@type": "ProfilePage",
                    "@id": SITE + "/experience/#page", "url": SITE + "/experience/",
                    "name": "Experience & CV — Nodari Khomeriki", "mainEntity": person_node()}
        ld = '<script type="application/ld+json">' + json.dumps(profile, ensure_ascii=False, separators=(",", ":")) + '</script>\n' + ld
    elif path in ("/work/", "/lab/", "/contact/"):
        ld = listing_ld(page, title, desc, path) + ld
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>try{{if(sessionStorage.getItem('nk-seen')==='1')document.documentElement.classList.add('pre-seen')}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#EBEBEB">
{f'<meta name="robots" content="noindex">' if noindex else ''}
{f'<link rel="canonical" href="{canon}">' if canonical else ''}
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="Nodari Khomeriki">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{og_alt or 'Nodari Khomeriki — Senior Product Designer'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og_image}">
<meta name="author" content="Nodari Khomeriki">
{person_ld() if page == "home" else ""}{ld}<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon.svg?v={V}" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-96.png?v={V}" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v={V}">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="/assets/css/glass.css?v={V}">
{UMAMI_TAG}
</head>

<body data-page="{page}">

{preload_html() if page == "home" else ""}
<div class="aurora" aria-hidden="true"><canvas id="fieldbg" class="fieldcv"></canvas><canvas id="nebula"></canvas><i class="a1"></i><i class="a2"></i><i class="a3"></i><i class="a4"></i><i class="a5"></i></div>
<div class="grain" aria-hidden="true"></div>
<div class="vignette" aria-hidden="true"></div>
<div class="marks" aria-hidden="true"><i class="tl"></i><i class="tr"></i><i class="bl"></i><i class="br"></i></div>
<div id="cur" aria-hidden="true"></div>
<div id="ring" aria-hidden="true"><b></b></div>
<div id="trans" aria-hidden="true"><span></span></div>
'''


def nav(page):
    links = ""
    for key, href, lab in NAV:
        # Contact is already the pill at the end of the bar, so listing it
        # here too gave the same destination twice, one word apart. The
        # burger menu below still carries it.
        if key == "contact":
            continue
        cur = ' aria-current="page"' if key == page else ''
        links += (f'      <a href="{href}"{cur} class="nav-hide" data-trans="{lab}">'
                  f'<span class="swap"><span>{lab}</span><span>{lab}</span></span></a>\n')
    mlinks = ""
    for key, href, lab in NAV:
        cur = ' aria-current="page"' if key == page else ''
        mlinks += f'    <a href="{href}"{cur} data-trans="{lab}">{lab}</a>\n'
    return f'''
<header class="nav">
  <div class="nav-in">
    <a class="brand" href="/" data-trans="Home">{eye("d", "eye--brand", 120) or "<em></em>"}Nodari&nbsp;<span>Khomeriki</span></a>
    <nav class="nav-links mono" aria-label="Primary">
{links}      <a href="/contact/" class="nav-cta mono nav-hide" data-mag=".25" data-trans="Contact">Let's create</a>
      <button class="burger" aria-expanded="false" aria-controls="menu" aria-label="Open menu"><i></i><i></i></button>
    </nav>
  </div>
</header>

<div id="menu" aria-hidden="true" inert>
  <div class="mlinks">
    <a href="/" data-trans="Home">Home</a>
{mlinks}  </div>
  <div class="mfoot mono">
    <span>{EMAIL}</span>
    <span>Tbilisi, Georgia</span>
  </div>
</div>
'''


def footer(peek=True):
    return (peek_row() if peek else "") + f'''
<footer class="foot">
  <div class="wrap">
    <div class="fgrid">
      <div>
        <h2 class="mono">Navigate</h2>
        <ul class="mono">
          <li><a href="/">Home</a></li>
          <li><a href="/work/">Work</a></li>
          <li><a href="/lab/">AI Lab</a></li>
          <li><a href="/blog/">Blog</a></li>
          <li><a href="/experience/">Experience</a></li>
          <li><a href="/contact/">Contact</a></li>
        </ul>
      </div>
      <div>
        <h2 class="mono">Enquiry</h2>
        <ul class="mono">
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li><a href="tel:{PHONE_HREF}">{PHONE}</a></li>
        </ul>
      </div>
      <div>
        <h2 class="mono">Elsewhere</h2>
        <ul class="mono">
          <li><a href="https://www.linkedin.com/in/nodari-khomeriki-401151b2/" target="_blank" rel="me noopener">LinkedIn</a></li>
          <li><a href="https://dribbble.com/SimpleVibes" target="_blank" rel="me noopener">Dribbble</a></li>
        </ul>
      </div>
      <div>
        <h2 class="mono">Based in</h2>
        <ul class="mono"><li>Tbilisi, Georgia</li><li>Working globally</li><li>Open to work</li></ul>
      </div>
    </div>
    <div class="fmark" aria-hidden="true">NK</div>
    <div class="fbar mono">
      <span>© 2026 Nodari Khomeriki · <span lang="ka">ნოდარი ხომერიკი</span></span>
      <span>Designed &amp; built in Tbilisi</span>
    </div>
  </div>
</footer>

<script src="/assets/js/gsap.min.js"></script>
<script src="/assets/js/ScrollTrigger.min.js"></script>
<script src="/assets/js/lenis.min.js"></script>
<script src="/assets/js/glass.js?v={V}"></script>
{'<script src="/assets/js/eyes.js?v=' + V + '" defer></script>' if EYES else ''}
<script src="/assets/js/nebula.js?v={V}" defer></script>
{'<script src="/assets/js/peek.js?v=' + V + '" defer></script>' if PEEK else ''}
</body>
</html>
'''


def cta(title="Let's build<br><em>something real.</em>"):
    return f'''
<section class="pane cta">
  <div class="wrap">
    <div class="slab mono tick" style="justify-content:center">Contact</div>
    <a class="big" href="/contact/" data-cur="write" data-trans="Contact">{title}</a>
    <div style="margin-top:44px; display:flex; gap:14px; justify-content:center; flex-wrap:wrap" data-rise=".1">
      <a class="btn mono" href="/contact/" data-mag=".25" data-trans="Contact">Start a project</a>
      <a class="btn ghost mono" href="mailto:{EMAIL}">{EMAIL}</a>
    </div>
  </div>
</section>
'''


AUDIT_URL = "/design-system-audit/"


def mailto(subject):
    """mailto: link to EMAIL with the subject URL-encoded."""
    from urllib.parse import quote
    return f"mailto:{EMAIL}?subject={quote(subject, safe='')}"


def work_with_me(style=""):
    """"Work with me" block: home (above the closing band) and /contact/."""
    return f'''
<section class="pane" aria-labelledby="wwm-h"{f' style="{style}"' if style else ''}>
  <div class="wrap">
    <div class="grid">
      <div class="c5"><h2 class="h2" id="wwm-h" data-chars>Work with me</h2></div>
      <div class="c7">
        <div data-lines>
          <p class="lead">Contract: product areas redesigned end to end, and design systems with documented states.</p>
          <p class="lead" style="margin-top:18px">Roles: senior or lead product designer.</p>
        </div>
        <div style="margin-top:40px;display:flex;gap:14px 22px;align-items:center;flex-wrap:wrap" data-rise=".1">
          <a class="btn mono" href="{mailto("Project enquiry")}" data-mag=".25">Project enquiry</a>
          <a class="btn ghost mono" href="{mailto("Role enquiry")}" data-mag=".25">Role enquiry</a>
          <a class="s-writing-all mono" href="{AUDIT_URL}" style="margin-top:0">Design system audit</a>
        </div>
      </div>
    </div>
  </div>
</section>
'''


# End-of-case call to action: slug -> (line, enquiry topic, link the audit page)
CASE_CTA = {
    "syniotec-ds":        ("Need a design system that holds as the product grows?", "design system", True),
    "syniotec-ram":       ("Building rental or fleet software?", "rental software", False),
    "syniotec-sam":       ("Building construction or planning software?", "construction software", False),
    "halyk-open-banking": ("Designing consent or open banking flows?", "open banking", False),
    "halyk-bank":         ("Working on a banking or fintech product?", "fintech", False),
}


def case_cta(slug):
    """One line and an "Email me" button, between the case body and Related work."""
    if slug not in CASE_CTA:
        return ""
    line, topic, audit = CASE_CTA[slug]
    link = (f'<a class="s-writing-all mono" href="{AUDIT_URL}" style="margin-top:0">Design system audit</a>'
            if audit else "")
    return f'''
<section class="pane case-cta" aria-labelledby="case-cta-h">
  <div class="wrap">
    <h2 class="h3" id="case-cta-h">{line}</h2>
    <div style="margin-top:24px;display:flex;gap:14px 22px;align-items:center;flex-wrap:wrap">
      <a class="btn mono" href="{mailto(f"Project enquiry: {topic} (from {slug})")}" data-mag=".25">Email me</a>{link}
    </div>
  </div>
</section>'''


PHEAD_EYE = {"Work": "c", "AI Lab": "b", "Blog": "p1", "Experience": "p1", "Contact": "d"}


def phead(eyebrow, line1, line2, lead, crumb="Home"):
    second = f'\n      <span data-chars style="display:block" class="em">{line2}</span>' if line2 else ""
    return f'''
<section class="phead">
  {eye(PHEAD_EYE.get(eyebrow, "c"), "eye--phead", 320)}
  <div class="scrim" aria-hidden="true"></div>
  <div class="wrap">
    <div class="crumb mono"><a href="/" data-trans="Home" class="is-back">&larr;<span>{crumb}</span></a> <span>/</span> <span>{eyebrow}</span></div>
    <h1>
      <span data-chars style="display:block">{line1}</span>{second}
    </h1>
    <p class="lead" data-rise=".1">{lead}</p>
  </div>
</section>
'''


def cards(items, start=1, reveal=True):
    out = []
    for i, (slug, title, badge, tags, note) in enumerate(items, start=start):
        plain = re.sub("&amp;", "and", title)
        gf, gt = gradient_for(tags)
        rv = " data-glass-in" if reveal else ""
        # A project can be written up before its screens can be shown. Asking
        # for a file that is not there gives a broken-image icon; the card's
        # own gradient is a better empty state than that.
        has_shot = os.path.exists(os.path.join(ROOT, "assets", "projects", f"{slug}.jpg"))
        img = (f'<img src="/assets/projects/{slug}.jpg?v={V}" alt="{plain} — {note.split('.')[0]}"'
               f' loading="lazy" width="800" height="600">' if has_shot else '')
        out.append(f'''
        <a class="wcard glass hoverable" href="/work/{slug}/" data-cur="view" data-trans="{plain}" data-tags="{tags}" style="--gf:{gf};--gt:{gt}"{rv}>
          <i class="gslab" aria-hidden="true"></i>
          <div class="wshot"><span class="widx mono">{i:02d}</span>{img}<span class="wpeek" aria-hidden="true">{eye(("d","c","p1","b")[i % 4], "eye--card", 140)}</span></div>
          <div class="wmeta"><h2 class="h3">{title}</h2></div>
          <p class="wnote">{note}</p>
          <div class="wtags mono">{card_chips(badge, tags)}</div>
        </a>''')
    return "\n".join(out)


# ================================================================ HOME
def page_home():
    """Nine sections, in the order you specified.

    1 hero video + copy + CTA        6 what I do
    2 scroll word-colour             7 how the work happens (dark)
    3 big image, no frame            8 who I work with
    4 horizontal left-scroll         9 footer (dark)
    5 selected projects (dark)
    """
    svc_cells = "\n".join(
        f'''      <div class="scell" data-rise=".{i}">
        <span class="snum mono">{i:02d}</span>
        <h3>{t}</h3>
        <p>{first_sentence(d)}</p>
      </div>''' for i, (t, d) in enumerate(SERVICES, 1))

    step_rows = "\n".join(
        f'''      <li data-rise=".{i}"><span class="snum mono">{i:02d}</span><b>{t}</b><span class="d">{first_sentence(d)}</span></li>'''
        for i, (t, d, _full) in enumerate(STEPS, 1))

    # §4 — the strip that carries on to the left
    strip_items = ""
    for slug in FEATURED:
        project = next((p for p in PROJECTS if p[0] == slug), None)
        if not project:
            continue
        slug, title, badge, tags, note = project
        plain = re.sub("&amp;", "and", title)
        if os.path.exists(os.path.join(ROOT, "assets", "projects", f"{slug}.jpg")):
            strip_items += (f'<a class="hs-item" href="/work/{slug}/" data-cur="view" data-trans="{plain}">'
                            f'<img src="/assets/projects/{slug}.jpg?v={V}" alt="" loading="lazy">'
                            f'<span class="hs-cap mono">{title}</span></a>')

    # §5 — selected work, on dark
    sel = ""
    for i, (slug, title, badge, tags, note) in enumerate(PROJECTS[:6], 1):
        plain = re.sub("&amp;", "and", title)
        has = os.path.exists(os.path.join(ROOT, "assets", "projects", f"{slug}.jpg"))
        # the card title sits right next to the image, so the image is decorative here
        img = (f'<img src="/assets/projects/{slug}.jpg?v={V}" alt="" loading="lazy">' if has else '')
        sel += f'''
        <a class="selcard" href="/work/{slug}/" data-cur="view" data-trans="{plain}" data-rise=".{i}">
          <span class="selshot">{img}</span>
          <span class="selmeta"><span class="mono n">{i:02d}</span><span class="t">{title}</span></span>
          <span class="selnote">{note}</span>
        </a>'''

    clients = ["Deutsche Bank", "Barclays", "VEON", "Halyk Bank", "Syniotec",
               "Marketcolor", "Miniso"]
    client_cells = "\n".join(f'      <div class="ccell">{c}</div>' for c in clients)

    def wordfill(t):
        return "".join(f'<span class="w"><i>{w}</i></span> ' for w in t.split(" "))

    return head(
        "Nodari Khomeriki — Senior Product Designer | B2B SaaS, Fintech",
        "Nodari Khomeriki, senior product &amp; UX designer in Tbilisi. 8+ years in product design: B2B SaaS at syniotec, banking UX for Halyk Bank, design systems.",
        "/", "home") + f'''
''' + nav("home") + f'''

<main id="top"{' class="has-eyes"' if EYES else ''}>
{'<div class="dock-track" aria-hidden="true"><canvas class="dock-eye" id="dockeye"></canvas></div>' if EYES else ''}

<!-- 1 ────────────────────────────── hero: video, copy, CTA -->
<section class="s1">
  <!-- Space, drawn. The reference is a parallax starfield, which is an
       interactive thing: it answers the pointer. No video can do that, so
       generation was never the tool for it — and colour on hover is one
       variable here rather than a crossfade between two clips. -->
  {hero_media()}
  <div class="s1-in">
    <p class="sr-only">Interfaces for money, data and machines. Eight years of product and UX design across banking, industrial SaaS and AI products — for teams in Bremen, London, Almaty and Tbilisi.</p>
    <h1 class="mono eyebrow" data-rise>Nodari Khomeriki <span>· Senior product &amp; UX designer — Tbilisi, working globally</span></h1>
    <div class="s1-cta" data-rise=".1">
      <a class="btn btn--fill mono" href="/work/" data-mag=".28" data-trans="Work">See the work</a>
      <a class="btn mono" href="/contact/" data-mag=".28" data-trans="Contact">Start a project</a>
    </div>
  </div>
  <div class="s1-foot mono"><span>Est. 2018</span><span class="scrollcue">Scroll<i></i></span><span>{len(PROJECTS)} products shipped</span></div>
</section>

<!-- 2 ────────────────────────────── the words colour in on scroll -->
<section class="s2" id="about">
  <div class="s2-sticky">
    <p class="mono eyebrow">Senior product &amp; UX designer</p>
    <h2 class="s2-h" data-wordfill>{wordfill("Clarity first. Craft always. Built to scale.")}</h2>
  </div>
</section>

<!-- 3+4 ──────────────── one ribbon: the big image is its first frame -->
<section class="s34">
  <div class="hs-sticky">
    <div class="hs-track" data-hstrip>

      <figure class="hs-hero">
        <img src="/assets/home/atmos-2.webp?v={V}" loading="eager" width="1196" height="2030"
             alt="Three stacked CRT televisions, their screens reading: I work in the space between research and shipped code — flows, design systems, data visualisation, and the small decisions that make a complex product feel obvious.">
      </figure>

      <div class="hs-lead">
        <p class="mono eyebrow">What I do</p>
        <h2 class="s4-h">Banking platforms,<br>industrial SaaS,<br><em>AI tooling.</em>{eye("d", "eye--h")}</h2>
      </div>

{strip_items}
      <a class="hs-item hs-item--all" href="/work/" data-trans="Work">
        <span class="hs-allbox"><span class="hs-all">See all<br>{len(PROJECTS)} projects <i>&rarr;</i></span></span>
        <span class="hs-cap" aria-hidden="true">&nbsp;</span>
      </a>
    </div>
    <div class="hs-bar" aria-hidden="true"><i></i></div>
  </div>
</section>

<!-- 5 ────────────────────────────── six ways in, dark -->
<section class="s6 s6--dark">
  <div class="wrap">
    <p class="mono eyebrow">Services</p>
    <h2 class="s6-h">Six ways in.{eye("c", "eye--h")}</h2>
    <p class="lead s6-lead">Most engagements are one of these, or two of them stacked. The deeper version of each lives on the craft page.</p>
    <div class="scells" style="--n:{len(SERVICES)}">
{svc_cells}
    </div>
  </div>
</section>

<!-- 6 ────────────────────────────── how the work happens -->
<section class="s7 s7--light">
  <div class="wrap">
    <p class="mono eyebrow">How the work happens</p>
    <h2 class="s7-h">Five moves, every time.{eye("b", "eye--h")}</h2>
    <p class="lead s7-lead">Same shape on a six-week engagement and a two-year platform. Only the length of each move changes.</p>
    <ol class="ssteps">
{step_rows}
    </ol>
  </div>
</section>

<!-- 7 ────────────────────────────── who I work with -->
<section class="s8">
  <div class="wrap">
    <h2 class="s8-h" data-rise>Who I work with.{eye("p1", "eye--h")}</h2>
    <div class="ccells">
{client_cells}
    </div>
  </div>
</section>

<!-- 7b ───────────────────────────── latest writing -->
{home_writing()}

<!-- 7c ───────────────────────────── work with me -->
{work_with_me()}

<!-- 8 ────────────────────── footer, dark: they are peering over it -->
{peek_row()}
<section class="s9">
  <div class="s9-in">
    <div class="s9-top">
      <p class="mono eyebrow">Everyone's watching</p>
      <h2 class="s9-h">They decide in a glance.<br><em>Let's give them something worth seeing.</em></h2>
    </div>
    <div>
      <span class="s9-mark">NK.</span>
      <p>Interfaces for money, data and machines. Designed in Tbilisi, shipped globally.</p>
    </div>
    <div class="s9-r">
      <a class="s9-link" href="mailto:{EMAIL}">{EMAIL}</a>
      <a class="s9-link" href="tel:{PHONE_HREF}">{PHONE}</a>
      <nav class="s9-nav">
        <a href="/work/" data-trans="Work">Work</a>
        <a href="/lab/" data-trans="AI Lab">AI Lab</a>
        <a href="/blog/" data-trans="Blog">Blog</a>
        <a href="/experience/" data-trans="Experience">Experience</a>
        <a href="/contact/" data-trans="Contact">Contact</a>
      </nav>
    </div>
  </div>
</section>

</main>
''' + footer(peek=False)


# ================================================================ WORK
FEATURED = ["syniotec-sam", "syniotec-ram", "syniotec-ds", "halyk-open-banking", "ioka"]
CASE_SEO_TITLES = {
    "syniotec-sam": "Construction SaaS UX — Syniotec SAM | Nodari Khomeriki",
    "syniotec-ram": "Equipment Rental SaaS UX — Syniotec RAM | Nodari Khomeriki",
    "syniotec-ds": "B2B SaaS Design System — Syniotec | Nodari Khomeriki",
    "syniotec-sam-mobile": "Construction Field App — SAM Mobile | Nodari Khomeriki",
    "syniotec-ram-mobile": "Rental Fleet Mobile App — RAM Mobile | Nodari Khomeriki",
    "halyk-bank": "Deposit Opening UX — Halyk Bank Georgia | Nodari Khomeriki",
    "halyk-onboarding": "Mobile Banking Onboarding — Halyk Bank | Nodari Khomeriki",
    "halyk-open-banking": "Open Banking Consent UX — Halyk Bank | Nodari Khomeriki",
    "deutsche-bank": "Financial Chart System — Deutsche Bank | Nodari Khomeriki",
    "barclays-bank": "Charting Tool UX — Barclays | Nodari Khomeriki",
    "seu-student": "Student Portal UX — SEU Student | Nodari Khomeriki",
    "seu-admin": "University Registry Console — SEU | Nodari Khomeriki",
    "ioka": "Dubai Property Portal UX — IOKA | Nodari Khomeriki",
}


def meta_desc(text):
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("&", "and")
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= 155:
        return text
    return text[:155].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"


def page_work():
    tally = {}
    for _, _, _, tags, _ in PROJECTS:
        for t in tags.split("|"):
            tally[t] = tally.get(t, 0) + 1
    return head(
        "Product Design Case Studies — Nodari Khomeriki",
        f"{len(PROJECTS)} case studies by Nodari Khomeriki: construction and rental SaaS, banking and open banking, data visualisation, design systems and mobile apps.",
        "/work/", "work") + nav("work") + phead(
        "Work",
        "Products,", "not pages.",
        f"{len(PROJECTS)} shipped products across banking, industrial SaaS, AI tooling and consumer apps — for teams in Bremen, London, Almaty and Tbilisi. Filter by discipline below."
    ) + f'''
<main>
<section class="pane" style="padding-top:clamp(40px,6vh,80px)">
  <div class="wrap">
    <div class="tagbar" role="group" aria-label="Filter work by discipline" aria-controls="wgrid"
         data-order="Fintech|SaaS|Mobile|AI|Data viz|Design system|E-commerce|Brand &amp; Web"></div>
    <p class="tagbar-note mono" role="status" aria-live="polite"></p>

    <div class="wgrid" id="wgrid" data-cards>
{cards(PROJECTS)}
    </div>
  </div>
</section>
''' + cta("Something similar<br><em>in mind?</em>") + '''
</main>
''' + footer()


# ================================================================ CRAFT
# filter order on /lab/; a group shows only once an entry in lab.py uses it
LAB_CATS = ["Live business", "Landing", "Website", "Game", "SaaS", "Dashboard", "E-commerce", "Tools"]


def page_lab():
    if not LAB:
        entries = '''    <p class="lead" data-rise>First builds are in progress. Check back shortly.</p>'''
    else:
        blocks = []
        # Newest first off the `added` date, so entries can be written into
        # lab.py in any order and the page still reads as a timeline — except
        # for anything marked pin="bottom", which is an editorial decision to
        # keep the ad-funded builds out of the way of the design work.
        ordered = sorted(
            LAB,
            key=lambda x: (1 if x.get("pin") == "bottom" else 0,
                           tuple(-int(n) for n in x.get("added", "0-0-0").split("-"))))
        for e in ordered:
            # Capped so every card keeps its chips on one line. Uneven wrapping
            # was the only thing making the rows different heights, and the
            # fifth tool listed was never the reason anybody read an entry.
            chips = "".join(f'<span class="wtag">{t}</span>' for t in e["stack"][:3])
            chips += "".join(f'<span class="wtag is-sector">{t}</span>' for t in e["ai"][:2])
            notes = "".join(f"<li>{n}</li>" for n in e["notes"])
            links = ""
            if e.get("live"):
                links += (f'<a class="btn mono" href="{e["live"]}" target="_blank" rel="noopener"'
                          f' data-mag=".26">Open it &rarr;</a>')
            if e.get("repo"):
                links += (f'<a class="btn ghost mono" href="{e["repo"]}" target="_blank" rel="noopener"'
                          f' data-mag=".26">Source</a>')
            # an entry can be written before its screenshot exists; the card's
            # own gradient is a better empty state than a broken image icon
            has_shot = os.path.exists(os.path.join(ROOT, "assets", "lab", f'{e["slug"]}.jpg'))
            # ?v= like every other asset: /assets is served immutable for a
            # year, so a replaced screenshot never reached a returning visitor
            img = (f'<img src="/assets/lab/{e["slug"]}.jpg?v={V}" alt="{e["title"]} ({e["kind"]}) live site shown in a laptop"'
                   f' loading="lazy" width="1200" height="600">' if has_shot else '')
            shot = f'<div class="labshot">{img}</div>' 
            # eleven entries at full height was a page nobody reaches the end
            # of. The card carries the summary; the writing is one tap away and
            # opens in place, so nothing is lost and nothing is scrolled past.
            added = e.get("added", "")
            nsum = f'{len(e["notes"])} notes' if len(e["notes"]) != 1 else "1 note"
            # A build can be worth showing before it is finished, but only if
            # the card says so — otherwise every rough edge reads as a mistake
            # rather than a work in progress.
            wip = ('<span class="labwip mono">In progress</span>'
                   if e.get("status") == "in-progress" else '')
            # a build that earns or serves real users is worth saying so —
            # it is the difference between a concept and a product
            if e.get("business"):
                wip = '<span class="labbiz mono">Live business</span>' + wip
            # Labels used to sit inline in the h2: a long title pushed the
            # second pill onto its own line, still carrying the inline
            # margin, so it hung out of line with the title. They now ride
            # on the screenshot's corner, so the title keeps one clean line
            # and every title in a row starts at the same height.
            badges = f'<div class="labbadges">{wip}</div>' if wip else ''
            if has_shot and badges:
                shot = f'<div class="labshot">{img}{badges}</div>'
                badges = ''
            blocks.append(f'''
      <article class="labcard glass" id="{e["slug"]}" data-glass-in data-tags="{"|".join(e.get("cats", []) + (["Live business"] if e.get("business") else []))}">
        {shot}
        <div class="labbody">
          {badges}
          <div class="labtop">
            <h2 class="h3">{e["title"]}</h2>
          </div>
          <div class="labmeta mono">
            <span class="labyear">{e["kind"]}</span>
            <time datetime="{added}">{added}</time>
          </div>
          <p class="lablead">{e["blurb"]}</p>
          <div class="wtags mono">{chips}</div>
          <details class="labmore">
            <summary class="mono">{nsum}</summary>
            <ul class="labnotes">{notes}</ul>
          </details>
          <div class="lablinks">{links}</div>
        </div>
      </article>''')
        entries = "\n".join(blocks)

    n = len(LAB)
    count = "one build" if n == 1 else f"{n} builds"
    return head(
        "AI Lab: Products Built with AI — Nodari Khomeriki",
        f"{len(LAB)} sites, tools and games Nodari Khomeriki designed and shipped with AI (Claude Code), from live businesses to SaaS prototypes, and what each is made of.",
        "/lab/", "lab") + nav("lab") + phead(
        "AI Lab",
        "Built with AI.", "Shipped anyway.",
        "A designer who can prototype with AI changes what is worth proposing. These are the ones that made it to a URL — with the parts that fought back written down."
    ) + f'''
<main>

<section class="pane" style="padding-top:clamp(20px,3vh,40px)">
  <div class="wrap">
    <div class="slab mono tick">{count}</div>
    <div class="tagbar is-compact" role="group" aria-label="Filter builds by type" aria-controls="labs"
         data-order="{"|".join(LAB_CATS)}" data-noun="build" data-label="Filter builds by"></div>
    <p class="tagbar-note mono" role="status" aria-live="polite"></p>
    <div class="labs" id="labs" data-cards>
{entries}
    </div>
  </div>
</section>
''' + cta("Want one<br><em>of these built?</em>") + '''
</main>
''' + footer()


# ---------------------------------------------------------------- blog
BLOG_LEDE = ("Longer notes on enterprise product design, design systems and building "
             "with AI — what was decided, why, and what it cost.")
BLOG_FEED = "/blog/feed.xml"
# Pages that are built but must stay out of sitemap.xml (drafts, empty index).
SITEMAP_SKIP = set()


def blog_posts():
    """Posts that get pages in this build: published ones, plus drafts when
    previewing with BLOG_DRAFTS=1."""
    return blog_published_posts(include_drafts=blog_show_drafts())


def blog_tags(tags):
    return "".join(f'<span class="wtag">{html.escape(t)}</span>' for t in tags)


def reading_time(body):
    text = html.unescape(re.sub(r"<[^>]+>", " ", body or ""))
    words = len(re.findall(r"[\w’'-]+", text))
    return f"{max(1, round(words / 220))} min read"


def blog_date(post):
    import datetime
    d = datetime.date.fromisoformat(post["date"])
    return f"{d:%b} {d.day}, {d.year}"


def blog_abs(url):
    return url if url.startswith("http") else SITE + url


def blog_head_links(posts):
    """RSS autodiscovery, only once there is something in the feed."""
    if not any(not p.get("draft") for p in posts):
        return ""
    return (f'<link rel="alternate" type="application/rss+xml" '
            f'title="Nodari Khomeriki — Blog" href="{BLOG_FEED}">\n')


def blog_prose(body):
    """Author HTML → reading-column HTML. Code blocks and tables scroll on
    their own (never the page) and can be reached with the keyboard."""
    body = re.sub(r"<pre(?![^>]*tabindex)", '<pre tabindex="0"', body)
    return re.sub(r"(<table\b.*?</table>)",
                  r'<div class="btable" role="region" tabindex="0" aria-label="Table">\1</div>',
                  body, flags=re.S)


def blog_row(post):
    slug = html.escape(post["slug"], quote=True)
    cover = ""
    if post.get("cover"):
        cover = (f'<img src="{html.escape(post["cover"], quote=True)}?v={V}" '
                 f'alt="{html.escape(post.get("cover_alt", ""), quote=True)}" '
                 f'loading="lazy" width="800" height="600">')
    draft = '<span class="bdraft">Draft</span>' if post.get("draft") else ""
    return f'''      <li class="bpost">
        <a class="bpost-a" href="/blog/{slug}/" data-trans="Blog">
          <span class="bpost-meta mono">{draft}<time datetime="{post["date"]}">{blog_date(post)}</time><span>{reading_time(post["body"])}</span></span>
          <span class="bpost-copy"><span class="bpost-title">{html.escape(post["title"])}</span><span class="bpost-dek">{html.escape(post["description"])}</span><span class="wtags mono">{blog_tags(post.get("tags", []))}</span></span>
          <span class="bpost-cover">{cover}</span>
        </a>
      </li>'''


def posts_about(slug):
    """Published posts whose `related` names this case study, newest first.
    Drafts never show up here, not even in a BLOG_DRAFTS=1 preview."""
    return [p for p in blog_published_posts() if slug in p.get("related", [])]


def case_writing(slug):
    """"Writing" block on a case study: the posts written about it."""
    posts = posts_about(slug)
    if not posts:
        return ""
    return f'''
<section class="case-writing pane" aria-labelledby="case-writing-h">
  <div class="wrap">
    <h2 id="case-writing-h">Writing</h2>
    <ul class="blist" role="list">
{chr(10).join(blog_row(p) for p in posts)}
    </ul>
  </div>
</section>'''


def home_writing(limit=3):
    """Home: the newest published posts as plain title + date links."""
    posts = blog_published_posts()
    if not posts:
        return ""
    rows = "\n".join(
        f'''      <li class="bpost">
        <a class="bpost-a" href="/blog/{html.escape(p["slug"], quote=True)}/" data-trans="Blog">
          <span class="bpost-meta mono"><time datetime="{p["date"]}">{blog_date(p)}</time></span>
          <span class="bpost-copy"><span class="bpost-title">{html.escape(p["title"])}</span></span>
        </a>
      </li>''' for p in posts[:limit])
    n = len(posts)
    return f'''<section class="s-writing" aria-labelledby="s-writing-h">
  <div class="wrap">
    <p class="mono eyebrow">Writing</p>
    <h2 class="s-writing-h" id="s-writing-h">From the blog.</h2>
    <ul class="blist blist--mini" role="list">
{rows}
    </ul>
    <a class="s-writing-all mono" href="/blog/" data-trans="Blog">All {n} article{"s" if n != 1 else ""} &rarr;</a>
  </div>
</section>'''


def page_blog():
    posts = blog_posts()
    if posts:
        n = len(posts)
        body = f'''<section class="pane bindex" aria-labelledby="bindex-h">
  <div class="wrap">
    <h2 class="slab mono tick" id="bindex-h">{n} article{"s" if n != 1 else ""}</h2>
    <ul class="blist" role="list">
{chr(10).join(blog_row(p) for p in posts)}
    </ul>
  </div>
</section>'''
    else:
        body = f'''<section class="pane bindex">
  <div class="wrap">
    <div class="bempty">
      <div class="bempty-eye" aria-hidden="true">{eye("b", "eye--bempty", 200)}</div>
      <div>
        <h2>Nothing published yet</h2>
        <p class="bempty-lede">The first articles are being written.</p>
        <p>Until then, the case studies hold the detailed work: the problem, the decisions and what shipped.</p>
        <div class="bempty-actions">
          <a class="btn btn--fill mono" href="/work/" data-trans="Work">See the work</a>
          <a class="btn ghost mono" href="/lab/" data-trans="AI Lab">AI Lab</a>
        </div>
      </div>
    </div>
  </div>
</section>'''
    public = [p for p in posts if not p.get("draft")]
    if not public:
        SITEMAP_SKIP.add("blog/index.html")
    return head(
        "Blog — Nodari Khomeriki",
        meta_desc(BLOG_LEDE),
        "/blog/", "blog", blog_head_links(posts),
        noindex=not public) + nav("blog") + phead(
        "Blog", "The reasoning,", "written down.", BLOG_LEDE
    ) + f'''
<main>
{body}
''' + cta() + '''
</main>
''' + footer()


def blog_post_ld(post):
    url = f'{SITE}/blog/{post["slug"]}/'
    posting = {
        "@type": "BlogPosting",
        "@id": url + "#article",
        "mainEntityOfPage": url,
        "url": url,
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"],
        "dateModified": post.get("updated") or post["date"],
        "author": {"@type": "Person", "@id": SITE + "/#person", "name": "Nodari Khomeriki", "url": SITE + "/"},
        "publisher": {"@id": SITE + "/#person"},
        "isPartOf": {"@id": SITE + "/#website"},
        "keywords": ", ".join(post.get("tags", [])),
        "wordCount": len(re.findall(r"[\w’'-]+", html.unescape(re.sub(r"<[^>]+>", " ", post["body"])))),
        "inLanguage": "en",
    }
    if post.get("cover"):
        posting["image"] = blog_abs(post["cover"])
    crumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
            {"@type": "ListItem", "position": 3, "name": post["title"], "item": url},
        ],
    }
    data = {"@context": "https://schema.org", "@graph": [posting, crumbs]}
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            + '</script>\n')


def page_blog_post(post):
    posts = blog_posts()
    i = posts.index(post)
    title = html.escape(post["title"])
    tags = post.get("tags", [])
    kicker = html.escape(post.get("kicker") or (tags[0] if tags else "Article"))

    cover = ""
    if post.get("cover"):
        cap = (f'<figcaption>{html.escape(post["caption"])}</figcaption>'
               if post.get("caption") else "")
        cover = f'''
  <figure class="bcover">
    <img src="{html.escape(post["cover"], quote=True)}?v={V}" alt="{html.escape(post.get("cover_alt", ""), quote=True)}" width="1600" height="900" fetchpriority="high">
    {cap}
  </figure>'''

    by_slug = {p[0]: p for p in PROJECTS}
    rel = [by_slug[s] for s in post.get("related", []) if s in by_slug and s in CASES][:3]
    related = ""
    if rel:
        related = f'''
<section class="pane brel" aria-labelledby="brel-h">
  <div class="wrap">
    <h2 class="slab mono tick" id="brel-h">Related case studies</h2>
    <div class="wgrid">
{cards(rel, reveal=False)}
    </div>
  </div>
</section>'''

    def pager_link(p, cls, label):
        return (f'<a class="glass hoverable {cls}" href="/blog/{p["slug"]}/" data-trans="Blog">'
                f'<span class="k mono">{label}</span><span class="t">{html.escape(p["title"])}</span></a>')
    older = pager_link(posts[i + 1], "prev", "&larr; Older") if i + 1 < len(posts) else '<span class="pager-empty" aria-hidden="true"></span>'
    newer = pager_link(posts[i - 1], "next", "Newer &rarr;") if i > 0 else '<span class="pager-empty" aria-hidden="true"></span>'
    n = len(posts)

    draft = ('<p class="bdraft-note mono" role="note">Draft preview — not published, '
             'not in the sitemap or feed.</p>') if post.get("draft") else ""
    if post.get("draft"):
        SITEMAP_SKIP.add(f'blog/{post["slug"]}/index.html')

    og = blog_abs(post["cover"]) + f"?v={V}" if post.get("cover") else None
    return head(
        f"{title} — Nodari Khomeriki",
        html.escape(meta_desc(post["description"]), quote=True),
        f'/blog/{post["slug"]}/', "blog",
        blog_post_ld(post) + blog_head_links(posts)
        + f'<meta property="article:published_time" content="{post["date"]}">\n'
        + f'<meta property="article:author" content="{SITE}/">\n',
        og_image=og, og_alt=html.escape(post.get("cover_alt") or post["title"], quote=True),
        og_type="article", noindex=bool(post.get("draft"))) + nav("blog") + f'''
<main>
<article class="barticle" lang="en">
  <header class="bhero">
    <div class="wrap">
      <div class="crumb mono">
        <a href="/" data-trans="Home">Home</a> <span>/</span>
        <a href="/blog/" data-trans="Blog" class="is-back">&larr;<span>Blog</span></a> <span>/</span>
        <span aria-current="page">{title}</span>
      </div>
      {draft}
      <p class="bkicker mono tick">{kicker}</p>
      <h1 class="bh1">{title}</h1>
      <p class="bdek">{html.escape(post["description"])}</p>
      <p class="bmeta mono"><span class="bmeta-author">Nodari Khomeriki</span><span aria-hidden="true">·</span><time datetime="{post["date"]}">{blog_date(post)}</time><span aria-hidden="true">·</span><span>{reading_time(post["body"])}</span></p>
    </div>
  </header>{cover}
  <div class="bbody">
    <div class="wrap">
      <div class="bprose">
{blog_prose(post["body"])}
      </div>
      {f'<div class="btags wtags mono">{blog_tags(tags)}</div>' if tags else ""}
      <section class="bauthor" aria-labelledby="bauthor-h">
        <div class="bauthor-eye" aria-hidden="true">{eye("c", "eye--bauthor", 120)}</div>
        <div>
          <h2 id="bauthor-h">Nodari Khomeriki</h2>
          <p>Senior product and UX designer in Tbilisi, Georgia: B2B SaaS, fintech and design systems.</p>
          <div class="bauthor-links mono">
            <a href="/experience/" data-trans="Experience">Experience</a>
            <a href="https://www.linkedin.com/in/nodari-khomeriki-401151b2/" target="_blank" rel="me noopener">LinkedIn</a>
            <a href="/contact/" data-trans="Contact">Contact</a>
          </div>
        </div>
      </section>
    </div>
  </div>
</article>
{related}

<nav class="pager bpager" aria-label="Article navigation">
  {older}
  <a class="pager-up mono" href="/blog/" data-trans="Blog">All {n} article{"s" if n != 1 else ""}</a>
  {newer}
</nav>
''' + cta() + '''
</main>
''' + footer()


def write_blog_feed():
    """RSS 2.0 of the published posts (never drafts), newest first."""
    import datetime
    from email.utils import format_datetime
    from xml.sax.saxutils import escape
    posts = blog_published_posts()
    items = []
    for p in posts:
        when = datetime.datetime.combine(datetime.date.fromisoformat(p["date"]),
                                         datetime.time(9), tzinfo=datetime.timezone.utc)
        link = f'{SITE}/blog/{p["slug"]}/'
        cats = "".join(f"<category>{escape(t)}</category>" for t in p.get("tags", []))
        items.append(f'''    <item>
      <title>{escape(p["title"])}</title>
      <link>{link}</link>
      <guid isPermaLink="true">{link}</guid>
      <description>{escape(p["description"])}</description>
      <pubDate>{format_datetime(when)}</pubDate>
      <author>{EMAIL} (Nodari Khomeriki)</author>{cats}
    </item>''')
    last = ""
    if posts:
        when = datetime.datetime.combine(datetime.date.fromisoformat(posts[0]["date"]),
                                         datetime.time(9), tzinfo=datetime.timezone.utc)
        last = f"\n    <lastBuildDate>{format_datetime(when)}</lastBuildDate>"
    feed = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Nodari Khomeriki — Blog</title>
    <link>{SITE}/blog/</link>
    <atom:link href="{SITE}{BLOG_FEED}" rel="self" type="application/rss+xml"/>
    <description>{escape(BLOG_LEDE)}</description>
    <language>en</language>{last}
{chr(10).join(items)}
  </channel>
</rss>
'''
    path = os.path.join(ROOT, BLOG_FEED.lstrip("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(feed)
    print(f"  {BLOG_FEED.lstrip('/'):26} {len(posts):>7} items")


def prune_blog_dirs(keep):
    """Delete /blog/<slug>/ folders that no longer belong to the build
    (a post renamed, unpublished, or a draft from an earlier preview)."""
    base = os.path.join(ROOT, "blog")
    if not os.path.isdir(base):
        return
    for name in os.listdir(base):
        full = os.path.join(base, name)
        if os.path.isdir(full) and name not in keep:
            shutil.rmtree(full)
            print(f"  removed stale blog/{name}/")


# ================================================================ EXPERIENCE
def live_span(dates, span):
    """A role still running gets its length counted to the build date, the
    way LinkedIn counts it (both end months included), so the page never
    shows a figure from the day it was transcribed."""
    import datetime
    m = re.match(r"([A-Z][a-z]{2}) (\d{4}) \u2014 Present", dates)
    if not m:
        return span
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    start = int(m.group(2)) * 12 + months.index(m.group(1))
    today = datetime.date.today()
    n = today.year * 12 + today.month - 1 - start + 1
    y, mo = divmod(n, 12)
    parts = ([f"{y} yr" + ("s" if y > 1 else "")] if y else []) + ([f"{mo} mo" + ("s" if mo > 1 else "")] if mo else [])
    return " ".join(parts) or span


def page_experience():
    rows = ""
    for i, (title, kind, co, place, dates, span, bullets) in enumerate(CV_ROLES):
        det = ""
        toggle = ""
        if bullets:
            det = ('<div class="xdetail"><ul>'
                   + "".join(f"<li>{b}</li>" for b in bullets) + "</ul></div>")
            toggle = '<span class="xtoggle" aria-hidden="true">+</span>'
        case_links = {
            "syniotec": ["syniotec-sam", "syniotec-ram", "syniotec-sam-mobile", "syniotec-ram-mobile", "syniotec-ds"],
            "Halyk Bank Georgia": ["halyk-bank", "halyk-onboarding", "halyk-open-banking", "halyk-cards"],
            "LTD Marketcolor": ["marketcolor"], "LTD Mult Georgia": ["mult-georgia"],
        }.get(co, [])
        project_by_slug = {p[0]: p[1] for p in PROJECTS}
        role_cases = ''.join(f'<a href="/work/{s}/">{project_by_slug[s]}</a>' for s in case_links if s in project_by_slug)
        role_cases = (f'\n        <nav class="role-cases mono" aria-label="Case studies from {co}">{role_cases}</nav>'
                      if role_cases else "")
        cls = "xrow has-detail" if bullets else "xrow"
        rows += f'''
      <div class="{cls}"{' data-expand' if bullets else ''}>
        <div class="xhead">
          <div>
            <div class="xrole">{title}<span class="chip mono">{kind}</span></div>
            <div class="xco mono">{co}</div>
            <div class="xmeta mono"><span>{place}</span><span>·</span><span>{live_span(dates, span)}</span></div>
          </div>
          <div class="xdate mono">{dates}{toggle}</div>
        </div>{role_cases}
        {det}
      </div>'''

    edu = "".join(
        f'<div class="glass" data-glass-in><div><h3>{school}</h3><div class="d">{deg}</div></div>'
        f'<div class="y mono">{yrs}</div></div>'
        for school, deg, yrs in EDUCATION)

    groups = []
    for _, _, _, g in CERTS:
        if g not in groups:
            groups.append(g)
    bar = f'<button type="button" data-cgroup="All" aria-pressed="true">All <i>{len(CERTS)}</i></button>'
    for g in groups:
        n = sum(1 for c in CERTS if c[3] == g)
        bar += f'<button type="button" data-cgroup="{g}" aria-pressed="false">{g} <i>{n}</i></button>'

    certs = "".join(
        f'<div class="cert glass hoverable" data-cgroup="{g}"><h3>{name}</h3>'
        f'<div class="by mono">{issuer}</div><div class="on mono">{date}</div></div>'
        for name, issuer, date, g in CERTS)

    words = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
    n_lang = words.get(len(LANGUAGES), str(len(LANGUAGES)))

    langs = "".join(
        f'<div class="lang glass" data-glass-in><h3>{l}</h3><div class="lvl">{lvl}</div>'
        f'<div class="bar"><i data-fill="{pct}"></i></div></div>'
        for l, lvl, pct in LANGUAGES)

    return head(
        "Experience &amp; CV — Nodari Khomeriki, Senior Product Designer",
        f"Nodari Khomeriki's experience: senior UX designer at syniotec since 2021, UX consultant for Halyk Bank Georgia, {len(CERTS)} certifications. Download the CV as PDF.",
        "/experience/", "experience") + nav("experience") + phead(
        "Experience",
        "Eight years", "of craft.",
        "From a finance degree and an accounting qualification to leading design on banking platforms and industrial SaaS used across three continents."
    ) + f'''
<main>

<section class="pane" style="padding-top:clamp(40px,6vh,80px)">
  <div class="wrap">
    <div class="cvdl" data-rise>
      <a class="btn btn--fill mono" href="{CV_URL}" download="Nodari_Khomeriki_Senior_Product_Designer_CV.pdf">Download CV · PDF</a>
      <a class="btn mono" href="{PORTFOLIO_URL}" download="Nodari_Khomeriki_Portfolio.pdf">Download portfolio · PDF</a>
      <span class="mono">CV on one page · portfolio in 13 slides, eight case studies</span>
    </div>

    <div class="stats" style="margin-top:0">
      <div class="stat glass" data-glass-in><div class="n"><span data-count="8" data-suffix="+">0</span></div><div class="k mono">Years in design</div></div>
      <div class="stat glass" data-glass-in><div class="n"><span data-count="{len(PROJECTS)}" data-suffix="+">0</span></div><div class="k mono">Products shipped</div></div>
      <div class="stat glass" data-glass-in><div class="n"><span data-count="{len(CERTS)}">0</span></div><div class="k mono">Certifications</div></div>
      <div class="stat glass" data-glass-in><div class="n"><span data-count="{len(LANGUAGES)}">0</span></div><div class="k mono">Languages</div></div>
    </div>

    <div class="slab mono tick" style="margin-top:clamp(56px,9vh,110px)">Roles</div>
    <h2 class="h2" data-rise>Senior product designer: roles and projects</h2>
    <p class="lead" data-rise style="margin-top:20px;margin-bottom:clamp(24px,4vh,44px)">Open a role to see what the work actually involved.</p>
    <div class="xp">
{rows}
    </div>
  </div>
</section>

<section class="pane pane--lift">
  <div class="wrap">
    <div class="slab mono tick">Education</div>
    <h2 class="h2" data-chars>Finance first, design second.</h2>
    <p class="lead" style="margin-top:20px" data-rise>A background in banking and accounting is an unusual route into product design — and the reason fintech interfaces feel like familiar territory rather than a new domain.</p>
    <div class="edu">{edu}</div>
  </div>
</section>

<section class="pane">
  <div class="wrap">
    <div class="slab mono tick">Licenses &amp; certifications</div>
    <h2 class="h2" data-chars>{len(CERTS)} certifications, and counting.</h2>
    <p class="lead" style="margin-top:20px" data-rise>Interaction Design Foundation for the fundamentals, Anthropic and Google for the AI work, ACCA from an earlier life in finance.</p>
    <div class="certbar" role="group" aria-label="Filter certifications by issuer">{bar}</div>
    <p class="tagbar-note mono" role="status" aria-live="polite"></p>
    <div class="certs">{certs}</div>
  </div>
</section>

<section class="pane">
  <div class="wrap">
    <div class="slab mono tick">Tools</div>
    <h2 class="h2" data-chars>Design tools, and the AI around them.</h2>
    <div class="toolset">{"".join(f'<div class="toolgrp glass" data-glass-in><h3 class="mono">{g}</h3><div class="toolchips">' + "".join(f'<span class="wtag">{t}</span>' for t in ts) + '</div></div>' for g, ts in TOOLS)}</div>
  </div>
</section>

<section class="pane pane--lift">
  <div class="wrap">
    <div class="slab mono tick">Languages</div>
    <h2 class="h2" data-chars>Working across {n_lang}.</h2>
    <div class="langs">{langs}</div>
  </div>
</section>

<section class="pane">
  <div class="wrap">
    <div class="slab mono tick">Sectors</div>
    <div class="grid">
      <div class="c5"><h2 class="h2" data-chars>Where the work has lived.</h2></div>
      <div class="c7">
        <div data-lines>
          <p class="lead">Regulated banking — where a misread number has a cost. Industrial SaaS — where the user is on a construction site, not at a desk. AI products — where the interface has to make an uncertain answer honest.</p>
          <p class="lead" style="margin-top:18px">The common thread is density: a lot of information, a user under time pressure, and no room for a decorative interface.</p>
        </div>
        <div style="margin-top:40px" data-rise=".1">
          <a class="btn mono" href="/work/" data-mag=".25" data-trans="Work">See the work</a>
        </div>
      </div>
    </div>
  </div>
</section>
''' + cta("Let's talk about<br><em>your team.</em>") + '''
</main>
''' + footer()


# ================================================================ CONTACT
def page_contact():
    return head(
        "Contact Nodari Khomeriki — Product Designer, Tbilisi",
        f"Hire or contact Nodari Khomeriki, senior product &amp; UX designer in Tbilisi, Georgia. Email, phone, LinkedIn, plus the CV and portfolio as PDF.",
        "/contact/", "contact") + nav("contact") + phead(
        "Contact",
        "Let's build", "something real.",
        "Open to new projects and roles. Tell me what you're building and what's currently in the way — I usually reply within a day."
    ) + f'''
<main>

<section class="pane" style="padding-top:clamp(40px,6vh,80px)">
  <div class="wrap">
    <div class="ccards">
      <a class="ccard glass hoverable" href="mailto:{EMAIL}" data-glass-in>
        <img class="cico" src="/assets/contact/email.webp?v={V}" alt="" width="88" height="88" loading="lazy">
        <h2 class="mono">Email</h2>
        <div class="v">{EMAIL.replace("@", "@<wbr>")}</div>
        <div class="m mono">Best for project enquiries</div>
      </a>
      <a class="ccard glass hoverable" href="tel:{PHONE_HREF}" data-glass-in>
        <img class="cico" src="/assets/contact/phone.webp?v={V}" alt="" width="88" height="88" loading="lazy">
        <h2 class="mono">Phone</h2>
        <div class="v">{PHONE}</div>
        <div class="m mono">Tbilisi · GMT+4</div>
      </a>
      <a class="ccard glass hoverable" href="https://www.linkedin.com/in/nodari-khomeriki-401151b2/" target="_blank" rel="me noopener" data-glass-in>
        <img class="cico" src="/assets/contact/linkedin.webp?v={V}" alt="" width="88" height="88" loading="lazy">
        <h2 class="mono">LinkedIn</h2>
        <div class="v">nodari-khomeriki</div>
        <div class="m mono">Roles and referrals</div>
      </a>
      <a class="ccard glass hoverable" href="https://dribbble.com/SimpleVibes" target="_blank" rel="me noopener" data-glass-in>
        <img class="cico" src="/assets/contact/dribbble.webp?v={V}" alt="" width="88" height="88" loading="lazy">
        <h2 class="mono">Dribbble</h2>
        <div class="v">SimpleVibes</div>
        <div class="m mono">Explorations and shots</div>
      </a>
      <div class="ccard glass hoverable ccard--docs" data-glass-in>
        <img class="cico" src="/assets/contact/cv.webp?v={V}" alt="" width="88" height="88" loading="lazy">
        <h2 class="mono">CV &amp; portfolio</h2>
        <div class="v"><a href="{CV_URL}" download="Nodari_Khomeriki_Senior_Product_Designer_CV.pdf">CV · PDF</a></div>
        <div class="v"><a href="{PORTFOLIO_URL}" download="Nodari_Khomeriki_Portfolio.pdf">Portfolio · PDF</a></div>
        <div class="m mono">For recruiters and hiring teams</div>
      </div>
    </div>
  </div>
</section>
{work_with_me("padding-top:0;padding-bottom:0")}
<section class="pane pane--lift">
  <div class="wrap">
    <div class="slab mono tick">Enquiry</div>
    <div class="grid">
      <div class="c5">
        <h2 class="h2" data-chars>Start here.</h2>
        <p class="lead" style="margin-top:22px" data-rise>The more you can say about the problem, the more useful my first reply will be.</p>
      </div>
      <div class="c7">
        <form class="form" id="enquiry" novalidate>
          <div class="field">
            <label for="f-name" class="mono">Your name *</label>
            <input id="f-name" name="name" type="text" autocomplete="name" placeholder="Jane Doe" required>
            <div class="err mono" data-err="name" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="f-email" class="mono">Email *</label>
            <input id="f-email" name="email" type="email" autocomplete="email" placeholder="jane@company.com" required>
            <div class="err mono" data-err="email" aria-live="polite"></div>
          </div>
          <div class="field">
            <label for="f-company" class="mono">Company</label>
            <input id="f-company" name="company" type="text" autocomplete="organization" placeholder="Optional">
          </div>
          <div class="field">
            <label for="f-budget" class="mono">Rough budget</label>
            <select id="f-budget" name="budget">
              <option value="">Prefer not to say</option>
              <option>Under €10k</option>
              <option>€10k — €30k</option>
              <option>€30k — €75k</option>
              <option>€75k+</option>
              <option>Full-time role</option>
            </select>
          </div>
          <div class="field">
            <label for="f-message" class="mono">What are you building? *</label>
            <textarea id="f-message" name="message" placeholder="The product, the stage it's at, and what's currently in the way." required></textarea>
            <div class="err mono" data-err="message" aria-live="polite"></div>
          </div>
          <div style="display:flex;gap:14px;align-items:center;flex-wrap:wrap">
            <button class="btn mono" type="submit" data-mag=".2">Send enquiry</button>
            <span class="form-note mono">Opens your mail app with everything filled in.</span>
          </div>
        </form>
      </div>
    </div>
  </div>
</section>

</main>
''' + footer()


# ================================================================ 404
def page_404():
    return head("Page not found — Nodari Khomeriki",
                "That page doesn't exist. Head back to the portfolio.",
                "/404.html", "notfound", noindex=True, canonical=False) + nav("") + '''
<main class="nf">
  <div class="scrim" style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,8,9,.80),var(--ink))" aria-hidden="true"></div>
  <div class="inner glass">
    <div class="big" aria-label="404">4''' + (eye("d", "eye--o", 200) or "0") + '''4</div>
    <h1 class="h3" style="margin-top:16px">This page doesn't exist.</h1>
    <p class="lead" style="margin:16px auto 0">It may have moved, or the link may be wrong.</p>
    <div style="margin-top:36px;display:flex;gap:14px;justify-content:center;flex-wrap:wrap">
      <a class="btn mono" href="/" data-mag=".25" data-trans="Home">Back home</a>
      <a class="btn ghost mono" href="/work/" data-trans="Work">See the work</a>
    </div>
  </div>
</main>
''' + footer()



# ================================================================ CASE STUDY
def shots_for(slug):
    """Screens you drop into assets/projects/<slug>/ fill the image slots."""
    d = os.path.join(ROOT, "assets", "projects", slug)
    if not os.path.isdir(d):
        return []
    return [f"/assets/projects/{slug}/{f}?v={V}"
            for f in sorted(os.listdir(d))
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]


def paras(items, cls="cbody"):
    return f'<div class="{cls}">' + "".join(f"<p>{p}</p>" for p in items) + "</div>"


def shot(url, alt, i, host=None, plain=False):
    """A screen, framed as the device it was designed for.

    Portrait screens get a phone, landscape ones a browser window. Both
    frames also cap the image near its native width: a screenshot can only
    be as sharp as the display it was captured on, and stretched across a
    1440px column it reads as a bad image rather than a small one.
    """
    if not url:
        # A grey "Screen 01" box is worse than no box: it reads as a broken
        # page rather than as a case study that leads with its writing.
        return ""

    if plain:
        # Not every project is screens. Product photography and print renders
        # already have their own composition, and a browser chrome around a
        # bank card claims it is a website.
        return (f'<figure class="shot is-plain" data-glass-in>'
                f'<img src="{url}" alt="{alt}" loading="lazy"></figure>')

    # A full-page capture is still a screenshot and belongs in the same window
    # as every other one. It is simply cropped to the window rather than given
    # its own scrolling container: a scroll region nested inside a page traps
    # the wheel and breaks the one reading rhythm the case study has.
    # 1000px is the line between a phone screen exported at 2x — which is
    # still a phone and belongs in one — and a desktop page captured whole.
    dim = image_size(local_for(url))
    if dim and dim[0] >= 1000 and dim[1] > dim[0] * 1.15:
        bar = ('<span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>'
               + (f'<span class="url mono">{host}</span>' if host else ''))
        return (f'<figure class="shot is-browser is-page" data-glass-in>'
                f'<span class="chrome" aria-hidden="true">{bar}</span>'
                f'<img src="{url}" alt="{alt}" loading="lazy"></figure>')

    if device_for(url) == "phone":
        return (f'<figure class="shot is-phone" data-glass-in>'
                f'<span class="phone">'
                f'<span class="notch" aria-hidden="true"></span>'
                f'<img src="{url}" alt="{alt}" loading="lazy">'
                f'</span></figure>')

    bar = ('<span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>'
           + (f'<span class="url mono">{host}</span>' if host else ''))
    return (f'<figure class="shot is-browser" data-glass-in>'
            f'<span class="chrome" aria-hidden="true">{bar}</span>'
            f'<img src="{url}" alt="{alt}" loading="lazy"></figure>')


# Cases from one client or one product family always show each other first.
RELATED_GROUPS = [
    {"syniotec-sam", "syniotec-ram", "syniotec-sam-mobile", "syniotec-ram-mobile", "syniotec-ds"},
    {"halyk-bank", "halyk-onboarding", "halyk-open-banking", "halyk-cards"},
    {"deutsche-bank", "barclays-bank", "veon", "barlepie"},
    {"seu", "seu-student", "seu-admin"},
    {"opla-delivery", "opla-fulfilment"},
    {"mvb-redesign", "mvb-quiz"},
]
RELATED_MAX = 3


def related_cases(slug):
    """The 3 closest other case studies, for the "Related work" links.

    Ranked by: same group above, then same industry (PROJECTS badge), then
    shared tags (a rare tag like "Design system" counts for more than
    "Brand & Web", which half the projects carry), then distance in
    PROJECTS order, so ties go to the neighbouring cases."""
    import math
    order = [p[0] for p in PROJECTS if p[0] in CASES]
    info = {p[0]: (p[2], {t.strip() for t in p[3].split("|") if t.strip()}) for p in PROJECTS}
    df = {}
    for _, tags in info.values():
        for t in tags:
            df[t] = df.get(t, 0) + 1
    group = next((g for g in RELATED_GROUPS if slug in g), set())
    badge, tags = info[slug]
    me = order.index(slug)

    def score(other):
        obadge, otags = info[other]
        return ((100 if other in group else 0)
                + (20 if obadge == badge else 0)
                + sum(10 * math.log(len(info) / df[t]) for t in tags & otags),
                -abs(order.index(other) - me))
    return sorted((s for s in order if s != slug), key=score, reverse=True)[:RELATED_MAX]


def page_case(idx):
    slug, title, badge, tags, note = PROJECTS[idx]
    c = CASES.get(slug)
    if not c:
        return None
    plain = re.sub("&amp;", "and", title)
    nxt = PROJECTS[(idx + 1) % len(PROJECTS)]
    prv = PROJECTS[(idx - 1) % len(PROJECTS)]
    pics = shots_for(slug)
    pic = iter(pics)

    # a shipped project people can go and use is worth more than any
    # amount of case-study prose, so surface it right under the meta
    livebtn = ""
    # host only — the label is a brand, not a path. seu.edu.ge/ka read as
    # a broken URL; the link itself still goes to the full address.
    host = re.sub(r"^https?://(www\.)?", "", c["live"]).split("/")[0] if c.get("live") else None
    if c.get("live"):
        livebtn = (f'<div class="caselive" data-rise=".1">'
                   f'<a class="btn mono" href="{c["live"]}" target="_blank" rel="me noopener"'
                   f' data-mag=".26">Visit {host} &rarr;</a></div>')

    def nextpic():
        return next(pic, None)

    # `shots="plain"` marks a case whose images are objects rather than
    # interfaces — cards, print, packaging. They are shown as they are.
    plain_shots = c.get("shots") == "plain"

    def framed(u, alt, i):
        return shot(u, alt, i, host, plain_shots)

    # A device makes the cover honest about scale: the screenshot renders
    # near its native width inside the lid instead of being stretched over
    # the full column, and the brand photograph sits behind it.
    cover_src = os.path.join(ROOT, "assets", "projects", f"{slug}.jpg")
    cover_dim = image_size(cover_src)
    cover_ok = bool(cover_dim) and cover_dim[0] >= 800
    cover_url = f"/assets/projects/{slug}.jpg?v={V}"

    def device(src, alt):
        """The house pattern for a cover: the project's own image thrown out
        of focus behind, and the interface sitting on it inside a device.
        The frame is picked from the file's shape — portrait is a phone,
        anything wider is a laptop — and it doubles as the sharpness fix,
        since the screen area lands near the image's native width instead
        of being stretched across the whole column."""
        if device_for(src) == "phone":
            inner = (f'<span class="phone"><span class="notch" aria-hidden="true"></span>'
                     f'<img src="{src}" alt="{alt}"></span>')
            kind = "phone"
        else:
            inner = (f'<span class="laptop"><span class="lid">'
                     f'<img src="{src}" alt="{alt}"></span>'
                     f'<span class="base"><i></i></span></span>')
            kind = "laptop"
        light = " is-light" if is_light(cover_src) else ""
        return (f'<figure class="cover is-device is-{kind}{light}" data-glass-in>'
                f'<img class="cover-bg" src="{cover_url}" alt="" aria-hidden="true">'
                f'{inner}</figure>')

    if c.get("cover") == "card" and cover_ok:
        # the card image is already a composed presentation of the product;
        # a device over a blurred copy of it showed the same screens twice
        wide = widened(slug, cover_src)
        cover = (f'<figure class="cover is-fit is-flat" data-glass-in>'
                 f'<img class="cover-fg" src="{wide}" alt="{plain} — {badge}">'
                 f'</figure>') if wide else (
                 f'<figure class="cover is-fit" data-glass-in>'
                 f'<img class="cover-bg" src="{cover_url}" alt="" aria-hidden="true">'
                 f'<img class="cover-fg" src="{cover_url}" alt="{plain} — {badge}">'
                 f'</figure>')
    elif pics and plain_shots:
        # The object is the image. Show it whole on a wash of itself.
        cover = (f'<figure class="cover is-fit" data-glass-in>'
                 f'<img class="cover-bg" src="{pics[0]}" alt="" aria-hidden="true">'
                 f'<img class="cover-fg" src="{pics[0]}" alt="{plain} — {badge}">'
                 f'</figure>')
        if len(pics) > 1:
            next(pic, None)
    elif pics:
        # Gallery files are raw captures — a bare screen with nothing around
        # it — so they need a device to sit in.
        cover = device(pics[0], f"{plain} — {badge}")
        # the cover has shown this screen; the first decision starting on the
        # same picture a scroll later read as a duplicate
        if len(pics) > 1:
            next(pic, None)
    elif cover_ok:
        # Card thumbnails are presentation images that already have a laptop
        # or phone composed into them. Wrapping one in another frame put the
        # screen inside three nested bezels, so these are shown whole. When the
        # image's own edges are flat, the frame takes that colour and the image
        # simply continues into it; otherwise a blurred copy fills the frame.
        edge = flat_edge(cover_src)
        wide = widened(slug, cover_src) if not edge else None
        if wide:
            # the image carried out to 16:9 by continuing its own edge
            # pixels, so its ground and shadows run on to the frame's edge
            cover = (f'<figure class="cover is-fit is-flat" data-glass-in>'
                     f'<img class="cover-fg" src="{wide}" alt="{plain} — {badge}">'
                     f'</figure>')
        elif edge:
            cover = (f'<figure class="cover is-fit is-flat" data-glass-in style="background:{edge}">'
                     f'<img class="cover-fg" src="{cover_url}" alt="{plain} — {badge}">'
                     f'</figure>')
        else:
            cover = (f'<figure class="cover is-fit" data-glass-in>'
                     f'<img class="cover-bg" src="{cover_url}" alt="" aria-hidden="true">'
                     f'<img class="cover-fg" src="{cover_url}" alt="{plain} — {badge}">'
                     f'</figure>')
    else:
        # Under 800px there is nothing a device can rescue: a 220px file in a
        # laptop lid is still a 220px file. The thumbnail becomes an
        # out-of-focus wash and the project's name carries the space instead.
        # No thumbnail at all is a legitimate state — a project can be written
        # up before its screens can be shown. The gradient carries it alone
        # rather than requesting a file that is not there.
        gf, gt = gradient_for(tags)
        wash = (f'<img class="cover-bg" src="{cover_url}" alt="" aria-hidden="true">'
                if cover_dim else '')
        cover = (f'<figure class="cover is-plate" data-glass-in style="--gf:{gf};--gt:{gt}">'
                 f'{wash}'
                 f'<figcaption class="plate">'
                 f'<span class="mono">{badge}</span>'
                 f'<span class="pt">{title}</span>'
                 f'</figcaption></figure>')

    # ---- section nav ------------------------------------------------------
    secs = [("overview", "Case study"), ("challenge", "The challenge")]
    if c.get("discovery"): secs.append(("discovery", "Discovery &amp; research"))
    secs.append(("solution", "The solution"))
    secs.append(("outcome", "Outcome"))
    # The sticky bar was the only thing on screen for most of a long case
    # study and it had no way out of it — leaving meant scrolling to the top
    # crumb or all the way to the pager. It now starts with the way back.
    casenav = ('<a href="/work/" class="mono is-back" data-trans="Work"'
               ' aria-label="Back to all work">&larr;<span>Work</span></a>')
    casenav += "".join(f'<a href="#{i}" class="mono">{l}</a>' for i, l in secs)

    # ---- challenge --------------------------------------------------------
    ch = c["challenge"]
    callout = ""
    if ch.get("callout"):
        lab, t, txt = ch["callout"]
        callout = (f'<div class="callout glass" data-glass-in>'
                   f'<span class="pill mono">{lab}</span><h3>{t}</h3><p>{txt}</p></div>')
    challenge = f'''
<section class="csec" id="challenge">
  <div class="wrap">
    <div class="csec-label mono tick">The challenge</div>
    <h2 data-chars>{ch["lead"]}</h2>
    <div class="ctwo">
      <div class="body">{paras(ch["body"])}</div>
      <div class="side">{callout}</div>
    </div>
  </div>
</section>'''

    # ---- discovery --------------------------------------------------------
    discovery = ""
    d = c.get("discovery")
    if d:
        obs = "".join(f'<div class="glass" data-glass-in><h4>{t}</h4><p>{x}</p></div>'
                      for t, x in d.get("obs", []))
        finds = "".join(
            f'<div class="find"><div class="k mono">{k}</div>'
            f'<div class="t">{t}</div><div class="d">{x}</div></div>'
            for k, t, x in d.get("findings", []))
        discovery = f'''
<section class="csec" id="discovery">
  <div class="wrap">
    <div class="csec-label mono tick">Discovery &amp; research</div>
    <h2 data-chars>{d["lead"]}</h2>
    <div class="ctwo"><div class="body">{paras(d["body"])}</div></div>
    <div class="obs">{obs}</div>
    <div class="finds">{finds}</div>
  </div>
</section>'''

    # ---- insight ----------------------------------------------------------
    insight = ""
    ins = c.get("insight")
    if ins:
        insight = f'''
<section class="csec" style="padding-block:0">
  <div class="wrap">
    <div class="insight glass" data-glass-in>
      <div class="csec-label mono tick">Key insight</div>
      <blockquote>{ins["quote"]}</blockquote>
      <div class="after">{"".join(f"<p>{p}</p>" for p in ins["body"])}</div>
    </div>
  </div>
</section>'''

    # ---- solution ---------------------------------------------------------
    sol = c["solution"]
    decs = ""
    for i, (t, sub, body) in enumerate(sol["decisions"], 1):
        decs += (f'<div class="decision" data-rise>'
                 f'<span class="pill mono">Design decision</span>'
                 f'<h3>{t}</h3><p class="sub">{sub}</p>{paras(body)}'
                 f'{framed(nextpic(), plain + ": " + re.sub("&amp;", "and", t), i)}</div>')
    solution = f'''
<section class="csec" id="solution">
  <div class="wrap">
    <div class="csec-label mono tick">The solution</div>
    <h2 data-chars>{sol["lead"]}</h2>
    <div class="ctwo"><div class="body">{paras(sol["body"])}</div></div>
    {decs}
  </div>
</section>'''

    # ---- outcome + reflection --------------------------------------------
    out = c["outcome"]
    refl = ""
    r = c.get("reflection")
    if r:
        refl = (f'<div class="callout glass" data-glass-in style="margin-top:clamp(32px,5vh,60px)">'
                f'<span class="pill mono">Reflection</span><h3>{r["title"]}</h3>'
                + "".join(f"<p>{p}</p>" for p in r["body"]) + '</div>')
    # real figures only (see the note at the top of cases.py); each one is
    # (value, what it counts, where it comes from)
    band = ""
    if c.get("metrics"):
        cells = "".join(
            f'<div class="stat glass" data-glass-in><div class="n">{n}</div>'
            f'<div class="k mono">{k}</div><p class="src">{src}</p></div>'
            for n, k, src in c["metrics"])
        note = c.get("metrics_note")
        band = (f'<div class="stats cmetrics">{cells}</div>'
                + (f'<p class="cmetrics-note mono">{note}</p>' if note else ""))
    outcome = f'''
<section class="csec" id="outcome">
  <div class="wrap">
    <div class="csec-label mono tick">Outcome</div>
    <h2 data-chars>{out["lead"]}</h2>
    <div class="ctwo"><div class="body">{paras(out["body"])}</div></div>
    {band}
    {refl}
  </div>
</section>'''

    # ---- any remaining screens become a closing gallery -------------------
    rest = list(pic)
    gallery = ""
    if rest:
        extra = {u: f"{plain} — additional screen {n}" for n, u in enumerate(rest, 1)}
        # every leftover screen keeps its own frame, whole: phones in a row
        # of phones, desktop captures in windows two to a row. Cropping them
        # all to the same 4:3 tile cut phones in half and charts off mid-axis.
        if plain_shots:
            cells = "".join(
                f'<figure data-glass-in><img src="{u}" alt="{plain} — additional screen {n}" loading="lazy"></figure>'
                for n, u in enumerate(rest, 1))
            grid = f'<div class="gal">{cells}</div>'
        else:
            phones = [u for u in rest if device_for(u) == "phone"]
            wide = [u for u in rest if u not in phones]
            grid = ""
            if phones:
                grid += '<div class="galp">' + "".join(
                    framed(u, extra[u], 99) for u in phones) + '</div>'
            if len(wide) == 1:
                grid += framed(wide[0], extra[wide[0]], 99)
            elif wide:
                grid += '<div class="galb">' + "".join(
                    framed(u, extra[u], 99) for u in wide) + '</div>'
        gallery = f'''
<section class="csec" style="padding-top:0">
  <div class="wrap"><div class="csec-label mono tick">More screens</div>
  {grid}</div>
</section>'''

    meta = "".join(f'<div><dt class="mono">{k}</dt><dd>{v}</dd></div>' for k, v in
                   [("Role", c["role"]), ("Timeline", c["timeline"]), ("Team", c["team"])])

    related = [p for p in PROJECTS if p[0] in set(related_cases(slug))]
    related_html = ''.join(f'<a href="/work/{p[0]}/">{p[1]}</a>' for p in related)

    seo_title = CASE_SEO_TITLES.get(slug, f"{plain} — {badge} case study | Nodari Khomeriki")
    seo_name = seo_title.rsplit(" | Nodari Khomeriki", 1)[0]
    case_desc = meta_desc(c.get("seo_desc") or c["sub"])
    case_og_path = build_case_og(slug, plain)
    case_og = f"{SITE}/assets/og/{slug}.jpg?v={V}" if case_og_path else None
    return head(
        seo_title,
        case_desc,
        f"/work/{slug}/", "work",
        case_ld(slug, html.unescape(seo_name), html.unescape(case_desc), bool(cover_dim)),
        og_image=case_og, og_alt=f"{plain} case study by Nodari Khomeriki", og_type="article") + nav("work") + f'''
<main>

<section class="case-hero" id="overview">
  <canvas class="fieldcv" aria-hidden="true"></canvas>
  <div class="scrim" aria-hidden="true"></div>
  <div class="wrap">
    <div class="crumb mono">
      <a href="/" data-trans="Home">Home</a> <span>/</span>
      <a href="/work/" data-trans="Work" class="is-back">&larr;<span>Work</span></a> <span>/</span>
      <span>{plain}</span>
    </div>
    <p class="mono case-by">Case study by <a href="/experience/">Nodari Khomeriki</a> · {c["role"]}</p>
    <h1><span data-chars style="display:block">{c["headline"]}</span></h1>
    <p class="lead case-sum" data-rise=".08">{c["sub"]}</p>
    {cover}
    <dl class="meta">{meta}</dl>
    {livebtn}
  </div>
</section>

<nav class="casenav" aria-label="Case study sections">{casenav}</nav>
{challenge}
{discovery}
{insight}
{solution}
{outcome}
{gallery}{case_writing(slug)}{case_cta(slug)}
{f'<section class="related-work pane"><div class="wrap"><h2>Related work</h2><div>{related_html}</div></div></section>' if related_html else ''}

<nav class="pager" aria-label="Project navigation">
  <a class="glass hoverable prev" href="/work/{prv[0]}/" data-trans="{re.sub("&amp;", "and", prv[1])}">
    <span class="k mono">← Previous</span><span class="t">{prv[1]}</span>
  </a>
  <a class="pager-up mono" href="/work/" data-trans="Work">All {len(PROJECTS)} projects</a>
  <a class="glass hoverable next" href="/work/{nxt[0]}/" data-trans="{re.sub("&amp;", "and", nxt[1])}">
    <span class="k mono">Next →</span><span class="t">{nxt[1]}</span>
  </a>
</nav>

</main>
''' + footer()

# ================================================================ DESIGN SYSTEM AUDIT
AUDIT_TITLE = "Design system audit for B2B SaaS teams | Nodari Khomeriki"
AUDIT_DESC = ("A design system audit for B2B SaaS teams whose modules have started to drift: "
              "components and states, tokens, tables and forms, and where the built product "
              "differs from the library.")
AUDIT_LOOK = [
    "Components and their states: is every state drawn and documented?",
    "Tokens: colour, type and spacing, and where the product breaks them.",
    "Tables, forms and status: the parts B2B products use most.",
    "Figma and code: where the built product differs from the library.",
]
AUDIT_GET = [
    "A written report with the issues ranked by impact.",
    "A fix plan your team can run, or that we run together.",
    "A walkthrough call with your designers and developers.",
]


def audit_ld():
    """WebPage (about the audit Service) + BreadcrumbList for /design-system-audit/."""
    url = SITE + AUDIT_URL
    page = {
        "@type": "WebPage",
        "@id": url + "#page",
        "url": url,
        "name": AUDIT_TITLE,
        "description": AUDIT_DESC,
        "inLanguage": "en",
        "isPartOf": {"@id": SITE + "/#website"},
        "about": {
            "@type": "Service",
            "name": "Design system audit",
            "serviceType": "Design system audit",
            "description": AUDIT_DESC,
            "audience": {"@type": "BusinessAudience", "name": "B2B SaaS teams"},
            "provider": {"@type": "Person", "@id": SITE + "/#person", "name": "Nodari Khomeriki", "url": SITE + "/"},
        },
    }
    crumbs = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Design system audit", "item": url},
        ],
    }
    data = {"@context": "https://schema.org", "@graph": [page, crumbs]}
    return ('<script type="application/ld+json">'
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            + '</script>\n')


def page_design_system_audit():
    """/design-system-audit/: linked from "Work with me" and the syniotec-ds case, not in the nav."""
    def items(rows):
        return '<ul>' + "".join(f"<li>{r}</li>" for r in rows) + '</ul>'

    def block(hid, title, body, first=False):
        gap = "" if first else ' style="margin-top:clamp(56px,9vh,110px)"'
        return f'''
    <div class="grid"{gap}>
      <div class="c5"><h2 class="h3" id="{hid}">{title}</h2></div>
      <div class="c7">{body}</div>
    </div>'''

    case = next(p for p in PROJECTS if p[0] == "syniotec-ds")
    post = next((q for q in blog_published_posts() if q["slug"] == "b2b-saas-design-system"), None)
    links = f'<a class="s-writing-all mono" href="/work/syniotec-ds/" style="margin-top:0">{case[1]}</a>'
    if post:
        links += (f'<a class="s-writing-all mono" href="/blog/b2b-saas-design-system/" style="margin-top:0">'
                  f'{html.escape(post["title"])}</a>')
    origin = ('<div class="bprose"><p>I built and run the syniotec design system: a 42-page Figma library '
              'that keeps six modules of a construction SaaS reading as one product.</p></div>'
              f'<div style="display:flex;gap:6px 22px;flex-wrap:wrap">{links}</div>')

    return head(AUDIT_TITLE, AUDIT_DESC, AUDIT_URL, "audit", audit_ld()) + nav("") + phead(
        "Design system audit", "Design system audit", "",
        "A review of your design system and the product built on it, for B2B SaaS teams "
        "whose modules have started to drift."
    ) + f'''
<main>

<section class="pane" style="padding-top:clamp(40px,6vh,80px)">
  <div class="wrap">{block("audit-look", "What I look at", '<div class="bprose">' + items(AUDIT_LOOK) + '</div>', first=True)}{block("audit-get", "What you get", '<div class="bprose">' + items(AUDIT_GET) + '</div>')}{block("audit-origin", "Where the approach comes from", origin)}
    <div class="grid" style="margin-top:clamp(40px,6vh,72px)">
      <div class="c7" data-rise=".1"><a class="btn btn--fill mono" href="{mailto("Project enquiry: design system audit")}" data-mag=".25">Ask about an audit</a></div>
    </div>
  </div>
</section>

</main>
''' + footer()


# ---------------------------------------------------------------- write
PAGES = {
    "index.html":            page_home,
    "work/index.html":       page_work,
    "lab/index.html":        page_lab,
    "blog/index.html":       page_blog,
    "experience/index.html": page_experience,
    "contact/index.html":    page_contact,
    "design-system-audit/index.html": page_design_system_audit,
    "404.html":              page_404,
}

# <lastmod> for pages without a date of their own. Committed, not deployed:
# path -> {"date", "hash"}. The date moves only when the page's content hash does.
SITEMAP_DATES = "sitemap-dates.json"


def content_hash(page):
    """Hash of what a crawler would call the page's content: <title>, meta
    description and <main>. Header/footer chrome and ?v= cache-busters are left
    out, so a V bump or a nav tweak does not touch <lastmod>."""
    parts = [re.search(r"<title>.*?</title>", page, re.S),
             re.search(r'<meta name="description"[^>]*>', page),
             re.search(r"<main\b.*?</main>", page, re.S)]
    text = "\n".join(m.group(0) for m in parts if m) or page
    text = re.sub(r"\?v=[\w.-]+", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def git_content_date(path, current):
    """Seed for a page the manifest has not seen: the date of the newest commit
    that changed its content (walks the committed versions of the generated HTML
    and skips commits that only bumped ?v= or chrome). None if the page is new,
    differs from the last committed version, or git is unavailable."""
    import subprocess
    try:
        log = subprocess.run(["git", "log", "--format=%H %cs", "--", path], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout.split()
        commits = list(zip(log[0::2], log[1::2]))
        if not commits:
            return None
        cat = subprocess.Popen(["git", "cat-file", "--batch"], cwd=ROOT,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError):
        return None
    try:
        date = None
        for sha, day in commits:               # newest first
            cat.stdin.write(f"{sha}:{path}\n".encode())
            cat.stdin.flush()
            header = cat.stdout.readline().split()
            if len(header) < 3 or header[1] != b"blob":   # "<obj> missing" etc.
                break
            blob = cat.stdout.read(int(header[2]) + 1)[:-1]
            if content_hash(blob.decode("utf-8", "replace")) != current:
                break
            date = day
        return date
    finally:
        cat.stdin.close()
        cat.wait()


def page_lastmod(pages):
    """path -> YYYY-MM-DD for every sitemap page.
    Blog posts: `updated` or `date`. /blog/: the newest post's date.
    Everything else: SITEMAP_DATES, re-dated to today when the content hash changes."""
    import datetime
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    posts = {f'blog/{p["slug"]}/index.html': p for p in blog_posts() if not p.get("draft")}
    manifest_path = os.path.join(ROOT, SITEMAP_DATES)
    try:
        with open(manifest_path, encoding="utf-8") as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    new, dates = {}, {}
    for path, page in pages.items():
        if path in posts:
            dates[path] = posts[path].get("updated") or posts[path]["date"]
        elif path == "blog/index.html" and posts:
            dates[path] = max(p["date"] for p in posts.values())
        else:
            h = content_hash(page)
            prev = old.get(path)
            if prev and prev.get("hash") == h:
                date = prev["date"]
            elif prev:
                date = today
            else:
                date = git_content_date(path, h) or today
            new[path] = {"date": date, "hash": h}
            dates[path] = date
    # one entry per line, sorted: small diffs, few merge conflicts
    body = ",\n".join(f"  {json.dumps(k)}: {json.dumps(new[k], sort_keys=True)}" for k in sorted(new))
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("{\n" + body + "\n}\n")
    return dates


def write_sitemap(built):
    """sitemap.xml + robots.txt, generated so they can never miss a page.
    `built` maps each PAGES path to the HTML just written."""
    paths = [p for p in PAGES if p != "404.html" and p not in SITEMAP_SKIP]
    lastmod = page_lastmod({p: built[p] for p in paths})
    body = "".join(f"  <url><loc>{SITE}/{p[:-len('index.html')]}</loc>"
                   f"<lastmod>{lastmod[p]}</lastmod></url>\n" for p in paths)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + body + '</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print(f"  sitemap.xml                {len(paths):>7} urls")

def write_llms():
    """llms.txt (llmstxt.org): who Nodari is and what is on the site, for AI assistants."""
    clean = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(s)))).strip()
    p = person_node()
    lines = [
        "# Nodari Khomeriki — khomeriki.design", "",
        f"> {p['description']} Portfolio of case studies, an AI Lab of products he designed and built with AI, and a design blog.", "",
        f"- Name: Nodari Khomeriki (ნოდარი ხომერიკი). Role: {p['jobTitle']}, currently at syniotec.",
        f"- Based in Tbilisi, Georgia. Languages: Georgian, English, Russian, German.",
        f"- Contact: {EMAIL} · {SITE}/contact/",
        "- LinkedIn: https://www.linkedin.com/in/nodari-khomeriki-401151b2/ · Dribbble: https://dribbble.com/SimpleVibes",
        f"- CV (PDF): {SITE}/assets/cv/Nodari_Khomeriki_Senior_Product_Designer_CV.pdf", "",
        "## Services", "",
    ]
    lines += [f"- {clean(name)}: {clean(desc)}" for name, desc in SERVICES]
    lines += ["", "## Case studies", ""]
    for slug, title_, cat, _tags, blurb in PROJECTS:
        if slug in CASES:
            lines.append(f"- [{clean(title_)}]({SITE}/work/{slug}/): {clean(cat)}. {clean(blurb)}")
    lines += ["", "## AI Lab (products designed and built with AI)", "", f"- [AI Lab]({SITE}/lab/)"]
    for e in LAB:
        lines.append(f"- [{clean(e['title'])}]({e['live']}): {clean(e['kind'])}. {clean(e['blurb'])}")
    posts = [q for q in blog_posts() if not q.get("draft")]
    if posts:
        lines += ["", "## Blog", "", f"- [Blog]({SITE}/blog/)"]
        lines += [f"- [{clean(q['title'])}]({SITE}/blog/{q['slug']}/): {clean(q['description'])}" for q in posts]
    lines += ["", "## Pages", "", f"- [Work]({SITE}/work/)", f"- [Experience & CV]({SITE}/experience/)",
              f"- [Contact]({SITE}/contact/)", f"- [Design system audit]({SITE}{AUDIT_URL}): {AUDIT_DESC}", ""]
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"  llms.txt                   {len(lines):>7} lines")

def main():
    for i, (slug, *_rest) in enumerate(PROJECTS):
        if slug in CASES:
            PAGES[f"work/{slug}/index.html"] = (lambda i=i: page_case(i))
    posts = blog_posts()
    for post in posts:
        PAGES[f'blog/{post["slug"]}/index.html'] = (lambda post=post: page_blog_post(post))
    prune_blog_dirs({p["slug"] for p in posts})

    built = {}
    for path, fn in PAGES.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        html = built[path] = fn()
        with open(full, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"  {path:26} {len(html):>7,} bytes")
    write_sitemap(built)
    write_llms()
    write_blog_feed()
    print(f"\n{len(PAGES)} pages · {len(PROJECTS)} projects · {len(CASES)} case studies · assets v{V}")

if __name__ == "__main__":
    main()
