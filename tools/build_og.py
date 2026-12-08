"""Share cards (1200x630 JPG) in the brand style.

    python3 tools/build_og.py            # site card   -> assets/og.jpg
    python3 tools/build_og.py --cases    # every case  -> assets/og/<slug>.jpg
    python3 tools/build_og.py [--cases] /path/to/fonts

One creature from the hero stage (assets/home/eyes/stage.jpg) on the
#EBEBEB ground, text in #3F3F3F, one #FF005C rule. Fonts are the site's own
(Poppins-SemiBold, Poppins-Regular and a Martian Mono .ttf, all OFL from
github.com/google/fonts) and live in tools/fonts/.

A case card shows the case title (PROJECTS in build.py), "Nodari Khomeriki —
case study", the project's tags and khomeriki.design. build.py draws a card
itself (case_card_file) only when a case has none yet; after renaming a
project re-run --cases. Bump V in build.py after re-making cards: the meta
tags point to og.jpg?v={V} and og/<slug>.jpg?v={V}.
"""
import glob
import html
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "tools", "fonts")
GROUND = (0xEB, 0xEB, 0xEB)
TEXT = (0x3F, 0x3F, 0x3F)
MUTED = (0x6B, 0x6B, 0x6B)
ACCENT = (0xFF, 0x00, 0x5C)
W, H = 1200, 630
X = 610                 # left edge of the text column
MAXW = W - X - 56       # text column width
MAX_BYTES = 200 * 1024
# the central (hairy) creature in the 1920x1080 stage, with breathing room
CROP = (690, 115, 1230, 690)
LANCZOS = getattr(Image, "Resampling", Image).LANCZOS


def _fonts(folder):
    mono = sorted(glob.glob(os.path.join(folder, "MartianMono*.ttf")))
    return {
        "semi": os.path.join(folder, "Poppins-SemiBold.ttf"),
        "reg": os.path.join(folder, "Poppins-Regular.ttf"),
        "mono": mono[0],
    }


def _mono(path, size):
    f = ImageFont.truetype(path, size)
    try:                                   # variable font: normal width, 400
        f.set_variation_by_axes([100, 400])
    except Exception:
        pass
    return f


def _ground():
    """#EBEBEB card with the creature on the left half."""
    card = Image.new("RGB", (W, H), GROUND)
    stage = Image.open(os.path.join(ROOT, "assets/home/eyes/stage.jpg")).convert("RGB")
    crop = stage.crop(CROP)
    s = 520 / crop.height
    crop = crop.resize((round(crop.width * s), 520), LANCZOS)
    # the stage ground is a hair off #EBEBEB in places: fade the crop's
    # border into the card so no rectangle shows
    mask = Image.new("L", crop.size, 255)
    md = ImageDraw.Draw(mask)
    f = 36
    for i in range(f):
        md.rectangle((i, i, crop.width - 1 - i, crop.height - 1 - i), outline=round(255 * i / f))
    card.paste(crop, (70, (H - crop.height) // 2), mask)
    return card


def _wrap(d, text, font, width):
    if d.textlength(text, font=font) <= width:
        return [text]
    # "Client · Project" breaks after the separator, not inside a name
    head, sep, tail = text.partition(" · ")
    if sep and all(d.textlength(s, font=font) <= width for s in (head + " ·", tail)):
        return [head + " ·", tail]
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if not cur or d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def _save(card, out):
    for q in (88, 84, 80, 76, 72):
        card.save(out, quality=q, optimize=True, progressive=True)
        if os.path.getsize(out) < MAX_BYTES:
            break
    return os.path.getsize(out)


def site_card(fonts=FONTS):
    f = _fonts(fonts)
    card = _ground()
    d = ImageDraw.Draw(card)
    d.text((X, 178), "Nodari Khomeriki", font=ImageFont.truetype(f["semi"], 58), fill=TEXT)
    d.text((X, 268), "Senior Product Designer", font=ImageFont.truetype(f["reg"], 32), fill=TEXT)
    d.text((X, 314), "B2B SaaS · Fintech · Design Systems",
           font=ImageFont.truetype(f["reg"], 24), fill=MUTED)
    d.rectangle((X, 380, X + 96, 384), fill=ACCENT)
    d.text((X, 412), "khomeriki.design", font=_mono(f["mono"], 19), fill=TEXT)
    return card


def case_card(title, tags, fonts=FONTS):
    """title: plain text; tags: list of plain strings (PROJECTS tags)."""
    f = _fonts(fonts)
    card = _ground()
    d = ImageDraw.Draw(card)

    # the title takes at most two lines; long names step the size down
    for size in (58, 54, 50, 46, 42):
        tf = ImageFont.truetype(f["semi"], size)
        lines = _wrap(d, title, tf, MAXW)
        if len(lines) <= 2 and all(d.textlength(l, font=tf) <= MAXW for l in lines):
            break
    lh = round(size * 1.18)
    by = ImageFont.truetype(f["reg"], 30)
    tg = ImageFont.truetype(f["reg"], 24)
    mf = _mono(f["mono"], 19)
    tag_line = " · ".join(tags)

    # the whole text block is centred on the card, like the site card
    block = len(lines) * lh + 18 + 42 + (36 if tag_line else 0) + 34 + 4 + 28 + 24
    y = (H - block) // 2 - 6
    for line in lines:
        d.text((X, y), line, font=tf, fill=TEXT)
        y += lh
    y += 18
    d.text((X, y), "Nodari Khomeriki — case study", font=by, fill=TEXT)
    y += 42
    if tag_line:
        d.text((X, y), tag_line, font=tg, fill=MUTED)
        y += 36
    y += 34
    d.rectangle((X, y, X + 96, y + 4), fill=ACCENT)
    y += 4 + 28
    d.text((X, y), "khomeriki.design", font=mf, fill=TEXT)
    return card


def case_card_file(slug, title, tags, fonts=FONTS):
    """Write assets/og/<slug>.jpg. title and tags as in PROJECTS (HTML
    entities and the "|"-separated tag string are fine)."""
    out = os.path.join(ROOT, "assets", "og", f"{slug}.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    card = case_card(html.unescape(title),
                     [html.unescape(t).strip() for t in tags.split("|") if t.strip()], fonts)
    return out, _save(card, out)


def main(argv):
    rest = [a for a in argv if not a.startswith("--")]
    fonts = rest[0] if rest else FONTS
    if "--cases" in argv:
        sys.path.insert(0, ROOT)
        from build import PROJECTS, CASES
        for slug, title, _badge, tags, _note in PROJECTS:
            if slug in CASES:
                out, size = case_card_file(slug, title, tags, fonts)
                print(f"  {os.path.relpath(out, ROOT):34} {size:>7,} bytes")
        return
    out = os.path.join(ROOT, "assets/og.jpg")
    print(out, _save(site_card(fonts), out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
