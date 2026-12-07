"""Site-wide share card: assets/og.jpg (1200x630).

One creature from the hero stage (assets/home/eyes/stage.jpg) on the
#EBEBEB ground, the name in #3F3F3F, one #FF005C rule. Fonts are the site's
own (Poppins, Martian Mono); pass their folder as the first argument:

    python3 tools/build_og.py /path/to/fonts

The folder needs Poppins-SemiBold.ttf, Poppins-Regular.ttf and a Martian
Mono .ttf (all from github.com/google/fonts, OFL). Bump V in build.py after
re-making the card: the meta tags point to og.jpg?v={V}.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUND = (0xEB, 0xEB, 0xEB)
TEXT = (0x3F, 0x3F, 0x3F)
ACCENT = (0xFF, 0x00, 0x5C)
W, H = 1200, 630
# the central (hairy) creature in the 1920x1080 stage, with breathing room
CROP = (690, 115, 1230, 690)


def main(fonts):
    semi = os.path.join(fonts, "Poppins-SemiBold.ttf")
    reg = os.path.join(fonts, "Poppins-Regular.ttf")
    mono = glob.glob(os.path.join(fonts, "MartianMono*.ttf"))[0]

    card = Image.new("RGB", (W, H), GROUND)
    stage = Image.open(os.path.join(ROOT, "assets/home/eyes/stage.jpg")).convert("RGB")
    crop = stage.crop(CROP)
    # the stage ground is a hair off #EBEBEB in places: fade the crop's
    # border into the card so no rectangle shows
    s = 520 / crop.height
    crop = crop.resize((round(crop.width * s), 520), getattr(Image, "Resampling", Image).LANCZOS)
    mask = Image.new("L", crop.size, 255)
    md = ImageDraw.Draw(mask)
    f = 36
    for i in range(f):
        md.rectangle((i, i, crop.width - 1 - i, crop.height - 1 - i), outline=round(255 * i / f))
    card.paste(crop, (70, (H - crop.height) // 2), mask)

    d = ImageDraw.Draw(card)
    x = 610
    d.text((x, 178), "Nodari Khomeriki", font=ImageFont.truetype(semi, 58), fill=TEXT)
    d.text((x, 268), "Senior Product Designer", font=ImageFont.truetype(reg, 32), fill=TEXT)
    d.text((x, 314), "B2B SaaS · Fintech · Design Systems",
           font=ImageFont.truetype(reg, 24), fill=(0x6B, 0x6B, 0x6B))
    d.rectangle((x, 380, x + 96, 384), fill=ACCENT)
    mf = ImageFont.truetype(mono, 19)
    try:
        mf.set_variation_by_axes([100, 400])
    except Exception:
        pass
    d.text((x, 412), "khomeriki.design", font=mf, fill=TEXT)

    out = os.path.join(ROOT, "assets/og.jpg")
    card.save(out, quality=88, optimize=True, progressive=True)
    print(out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tools", "fonts"))
