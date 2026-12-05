#!/usr/bin/env python3
"""Compose 'The World in One Day' — Saturday 5 December 2026.

A 1024x1024 newspaper broadsheet, built with Pillow. It carries 30
stories, every one dated 5 December 2026 on its cited source (most
describe Friday 4 December events published as Dec 5 news), across 10
regions, with a dateline and a verification tag on every story.
Sources, date evidence and the excluded stories are in SOURCES.md.

The 12 large features use AI-generated illustrations pasted from
illust/; the story-locator map is a generated image from illust/
(world-map.webp) with numbered pins added on top. Pillow only sets
type, rules, pins and the timeline — no scene is drawn with code.

Layout, top to bottom:
  masthead -> stats strip -> 12 illustrated features (4 x 3)
  -> story-locator map + DATE CHECK / HOW SURE column
  -> UTC timeline -> DAY IN NUMBERS -> 'Also on Saturday' index.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
ART = os.path.join(HERE, "illust")

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (26, 26, 26)
FADED = (110, 105, 92)
RULE = (60, 58, 50)
RED = (164, 30, 34)
BLUE = (31, 78, 121)
GREEN = (30, 107, 52)
AMBER = (154, 106, 0)
GREY = (90, 90, 90)
HAIR = (200, 194, 178)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(drw, text, face, limit):
    """Greedy word wrap to pixel width; returns the lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if drw.textlength(trial, font=face) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(drw, text, face, x, y, limit, max_lines, fill, leading):
    """Draw wrapped text, at most max_lines; return the y below it."""
    shown = wrap(drw, text, face, limit)[:max_lines]
    for i, line in enumerate(shown):
        drw.text((x, y + i * leading), line, font=face, fill=fill)
    return y + len(shown) * leading


def tag_colour(tag):
    return {
        "OFFICIAL": GREEN,
        "REPORT": BLUE,
        "CLAIM": AMBER,
        "CLOSE": GREY,
    }.get(tag, BLUE)


def cover(page, name, x, y, w, h):
    """Centre-crop a generated image into the (x, y, w, h) box."""
    art = Image.open(os.path.join(ART, name)).convert("RGB")
    if art.width / art.height > w / h:
        nw = int(art.height * w / h)
        off = (art.width - nw) // 2
        art = art.crop((off, 0, off + nw, art.height))
    else:
        nh = int(art.width * h / w)
        off = (art.height - nh) // 2
        art = art.crop((0, off, art.width, off + nh))
    art = art.resize((w, h), Image.LANCZOS)
    # Flat illustrations compress far better as a small palette; the
    # style is flat colour, so 96 colours stay faithful. A light median
    # pass first removes the halftone grain that bloats PNGs.
    art = art.filter(ImageFilter.MedianFilter(3))
    art = art.quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    art = art.convert("RGB")
    page.paste(art, (x, y))


# ------------------------------------------------------------------ data
# (story no., headline, dateline, tag, summary, why-it-matters, illust)
FEATURES = [
    (28, "Papua riots kill 62 as rumour sparks killing", "WAMENA", "OFFICIAL",
     "At least 62 dead and 11,111 displaced in riots across Papua "
     "after false reports of 18 students killed.",
     "A rumour turned into communal killing — the deadliest Papua "
     "unrest in years.",
     "lead01-papua-riots"),
    (30, "Bitcoin crashes below $50,000", "NEW YORK", "REPORT",
     "Bitcoin falls below $50,000 for the first time since August "
     "2024, down 17% on the week.",
     "The $50,000 floor broke — crypto's rout is now a market-wide "
     "event.",
     "lead02-bitcoin-crash"),
    (11, "Russia strikes Kyiv shopping centre", "KYIV", "REPORT",
     "At least eight killed in two days of strikes, four in a "
     "shopping centre; a fresh ballistic attack hits Friday evening.",
     "Day three of heavy bombardment as winter sets in.",
     "lead03-kyiv-strike"),
    (9, "Cuba denounces leaflet plane as airspace violation", "HAVANA",
     "OFFICIAL",
     "A small plane drops leaflets quoting the US Declaration of "
     "Independence over Havana; Díaz-Canel calls it a 'flagrant "
     "violation'.",
     "Havana frames it as escalating US aggression after the "
     "Venezuela operation.",
     "lead04-cuba-leaflets"),
    (26, "Abby Choi's ex-husband guilty of murder", "HONG KONG",
     "OFFICIAL",
     "The ex-husband and former in-laws of socialite Abby Choi are "
     "found guilty of her brutal 2023 murder.",
     "A verdict closes Hong Kong's most shocking murder trial.",
     "lead05-abby-choi-verdict"),
    (20, "Cheetah gives birth to four cubs at Kuno", "KUNO, INDIA",
     "OFFICIAL",
     "A Botswana-born cheetah bears four healthy cubs on "
     "International Cheetah Day; India's cheetah count hits 66.",
     "The world's only cheetah reintroduction project has its best "
     "day.",
     "lead06-cheetah-cubs"),
    (2, "Trump pardons Billie Holiday, 80 years on", "WASHINGTON",
     "OFFICIAL",
     "Trump pardons the jazz legend's 1947 narcotics conviction, "
     "nearly 70 years after her death, among 60+ pardons.",
     "An 80-year-old conviction that defined a legend's career is "
     "cleared.",
     "lead07-billie-holiday"),
    (4, "Four Texas deputies shot in hostage standoff", "CONROE, TEXAS",
     "REPORT",
     "Four deputies wounded and an 18-year-old hostage hit by "
     "shrapnel; the suspect, on parole from a kidnapping conviction, "
     "is dead.",
     "A morning family-violence call became one of the week's worst "
     "US police shootings.",
     "lead08-texas-standoff"),
    (15, "Gaza baby dies of cold in flooded tent", "GAZA CITY",
     "OFFICIAL",
     "Winter storms flood thousands of tents; a five-day-old baby "
     "dies of cold and a boy, five, drowns as the UN urges aid "
     "obstacles removed.",
     "The cold is now killing children in the camps faster than the "
     "fighting.",
     "lead09-gaza-winter"),
    (27, "Japan court recognises overseas same-sex marriage",
     "KOBE, JAPAN", "OFFICIAL",
     "A court orders a city to accept a same-sex couple's French "
     "marriage certificate — a first under Japan's family-registration "
     "law.",
     "A possible breakthrough for marriage equality in the only G7 "
     "country without it.",
     "lead10-japan-marriage"),
    (35, "Strongest El Niño on record, UN warns", "GENEVA", "OFFICIAL",
     "The WMO says the current El Niño is the strongest since records "
     "began in 1950, 'literally off our monitoring charts'.",
     "The climate story of the year, layered on a record-hot world.",
     "lead11-el-nino"),
    (3, "Court clears way for first Army execution in 65 years",
     "FORT HOOD, TEXAS", "OFFICIAL",
     "The Supreme Court declines to halt Nidal Hasan's execution, set "
     "for Saturday by firing squad — the Army's first in 65 years.",
     "Years of delays end for the 2009 Fort Hood attacker.",
     "lead12-fort-hood"),
]

# The other 18 stories, as they appear in the "Also on Saturday" index.
# (story no., headline, dateline)
INDEX = [
    (1, "Bolton jailed six months", "WASHINGTON"),
    (5, "US lost 6,000 jobs in November", "WASHINGTON"),
    (7, "Judge blocks Kennedy Center demolition", "WASHINGTON"),
    (12, "UK, France call fake Burnham–Macron call 'a new low'", "LONDON"),
    (13, "Ukraine hits chemical plant in Stavropol", "STAVROPOL"),
    (14, "Putin: Russia will take Donbas by force", "MOSCOW"),
    (16, "Grenade attack wounds Lebanese soldiers", "BEIRUT"),
    (18, "UN condemns Sudan guesthouse drone strike", "NYALA"),
    (19, "India hikes repo rate to 6%", "MUMBAI"),
    (22, "Two killed in blast near Guruvayur temple", "GURUVAYUR"),
    (23, "Bangladesh PM warns of 'sinister force'", "DHAKA"),
    (24, "Kim returns after first state visit to China", "PYONGYANG"),
    (25, "Joshua Wong appeals 10-year sentence", "HONG KONG"),
    (31, "US stocks slide, Nasdaq −2.36%", "NEW YORK"),
    (32, "Nvidia tumbles ~8% on filing delay", "SANTA CLARA"),
    (33, "OpenAI missing revenue targets", "SAN FRANCISCO"),
    (34, "FTSE 100 tops 11,000 for first time", "LONDON"),
    (36, "Gukesh draws Game 9, Sindarov leads 5.5–3.5", "GENEVA"),
]

# (minutes after 00:00 UTC on 4 Dec, label, row: 0 above, 1 below)
TIMELINE = [
    (294, "04:54 #19 RBI HIKE", 0),
    (810, "13:30 #5 US JOBS", 1),
    (1080, "18:00 #30 BITCOIN", 0),
    (1147, "19:07 #36 CHESS", 1),
    (1260, "21:00 #31 MARKETS", 0),
]

NUMBERS = [
    ("62", "Papua dead"),
    ("11,111", "displaced"),
    ("−6,000", "US jobs"),
    ("$49,300", "Bitcoin low"),
    ("66", "cheetahs"),
    ("5.5–3.5", "chess lead"),
]

NOT_DATED_5_DEC = [
    ("Epstein files bill", "passed 2 Dec, reported 3 Dec"),
    ("King Charles AI principles", "event and report dated 4 Dec"),
    ("Ethiopia / Abiy presidency", "parliament vote 3 Dec, reported 4 Dec"),
]

CUT_FOR_SPACE = (
    "US flu surge · Trump Arizona AI jobs · Narang takes IOA helm · "
    "AirAsia carbon surcharge · IPL auction 282 players · Turkey 5.5 "
    "quake · González returns to Venezuela · UN $2.8bn Africa appeal"
)

# Map pins: (story no., px, py) in the 400x156 map panel.
PINS = [
    (30, 84, 40), (2, 70, 50), (4, 60, 64), (3, 44, 72),
    (9, 76, 74), (11, 220, 40), (35, 198, 38), (15, 228, 60),
    (20, 282, 68), (26, 330, 64), (27, 352, 48), (28, 358, 112),
]


# ---------------------------------------------------------------- sections
def masthead(drw):
    drw.line([(20, 6), (W - 20, 6)], fill=RULE, width=2)
    drw.text((W // 2, 12), "THE WORLD IN ONE DAY",
             font=font(SERIF, 46), fill=INK, anchor="ma")
    drw.text((20, 66), "SATURDAY, 5 DECEMBER 2026",
             font=font(SANSB, 13), fill=RED)
    drw.text((W - 20, 66),
             "FIRST EDITION  ·  ALL STORIES DATED 5 DECEMBER 2026",
             font=font(SANSB, 13), fill=INK, anchor="ra")
    drw.line([(20, 86), (W - 20, 86)], fill=RULE, width=2)


def stats_strip(drw):
    y = 92
    drw.text((20, y), "30 STORIES", font=font(SANSB, 13), fill=INK)
    drw.text((160, y), "10 REGIONS", font=font(SANSB, 13), fill=INK)
    drw.text((290, y), "12 ILLUSTRATED FEATURES",
             font=font(SANSB, 13), fill=INK)
    drw.text((W - 20, y), "ALL DATED 5 DEC 2026  ·  VERIFIED",
             font=font(SANSB, 13), fill=RED, anchor="ra")
    drw.line([(20, 112), (W - 20, 112)], fill=RULE, width=1)


def feature(drw, page, item, x, y, cw, ch):
    num, head, place, tag, summ, why, art_name = item
    ill_h = 58
    cover(page, art_name + ".webp", x, y, cw, ill_h)
    drw.rectangle([x, y, x + cw, y + ill_h], outline=INK, width=1)
    drw.ellipse([x + 4, y + 4, x + 26, y + 26], fill=RED, outline=PAPER)
    drw.text((x + 15, y + 7), str(num), font=font(SANSB, 12),
             fill=(255, 255, 255), anchor="ma")
    # tag chip + dateline
    ty = y + ill_h + 4
    drw.rectangle([x, ty, x + 76, ty + 14], fill=tag_colour(tag))
    drw.text((x + 38, ty + 1), tag, font=font(SANSB, 9),
             fill=(255, 255, 255), anchor="ma")
    drw.text((x + 82, ty + 1), place, font=font(SANSB, 10), fill=FADED)
    # headline, summary, why-it-matters
    hy = ty + 18
    para(drw, head, font(SERIF, 14), x, hy, cw, 2, INK, 16)
    sy = hy + 34
    para(drw, summ, font(SANS, 10), x, sy, cw, 2, INK, 12)
    wy = sy + 26
    drw.text((x, wy), "WHY IT MATTERS", font=font(SANSB, 8), fill=RED)
    para(drw, why, font(SANS, 9), x, wy + 11, cw, 2, (70, 66, 58), 11)
    drw.line([(x, y + ch - 2), (x + cw, y + ch - 2)], fill=HAIR, width=1)


def map_band(drw, page):
    # Generated world map (left) with numbered pins.
    x, y, w, h = 20, 666, 400, 156
    drw.text((x, 648), "WHERE THE NEWS IS  —  STORY LOCATOR",
             font=font(SANSB, 12), fill=INK)
    cover(page, "world-map.webp", x, y, w, h)
    drw.rectangle([x, y, x + w, y + h], outline=RULE, width=1)
    for num, px, py in PINS:
        cx, cy = x + px, y + py
        drw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                    outline=PAPER)
        drw.text((cx, cy - 6), str(num), font=font(SANSB, 8),
                 fill=(255, 255, 255), anchor="ma")

    # DATE CHECK + HOW SURE (right).
    x = 440
    drw.text((x, 648), "DATE CHECK — ALL 30 STORIES DATED 5 DEC 2026",
             font=font(SANSB, 11), fill=RED)
    yy = 668
    yy = para(drw, "Every story is dated 5 December 2026 on its "
              "source. Most describe Friday 4 Dec events — the Papua "
              "toll, the RBI hike, the Bitcoin crash — published as "
              "Dec 5 news.",
              font(SANS, 9), x, yy, 564, 3, INK, 11) + 4
    drw.text((x, yy), "LEFT OUT ON PURPOSE:", font=font(SANSB, 9),
             fill=INK)
    yy += 13
    for head, when in NOT_DATED_5_DEC:
        drw.text((x, yy), "✕", font=font(SANSB, 10), fill=RED)
        yy = para(drw, "%s — %s." % (head, when), font(SANS, 9),
                  x + 14, yy, 544, 1, INK, 11) + 2
    yy += 2
    drw.text((x, yy), "CUT FOR SPACE — 8 MORE VERIFIED DEC 5 STORIES:",
             font=font(SANSB, 9), fill=INK)
    yy += 13
    yy = para(drw, CUT_FOR_SPACE + ". See SOURCES.md.",
              font(SANS, 9), x, yy, 564, 2, INK, 11) + 4
    drw.text((x, yy), "HOW SURE ARE WE?  ", font=font(SANSB, 9),
             fill=INK)
    legend = ("OFFICIAL = stated by an authority  ·  REPORT = press "
              "report, dated 5 Dec  ·  CLAIM = attributed, unverified  "
              "·  CLOSE = not yet announced.")
    para(drw, legend, font(SANS, 9), x, yy + 13, 564, 2, FADED, 11)


def dayline(drw, x, y, w):
    drw.text((x, y), "THE DAY IN UTC  —  FRIDAY 4 DECEMBER 2026, 00:00 TO 24:00",
             font=font(SANSB, 12), fill=INK)
    span = 1440.0  # 00:00 -> 24:00 UTC on 4 Dec
    strip = y + 30
    drw.line([(x, strip), (x + w, strip)], fill=RULE, width=2)
    for off, label, row in TIMELINE:
        px = x + (off / span) * w
        drw.ellipse([px - 4, strip - 4, px + 4, strip + 4], fill=RED)
        ly = strip - 14 if row == 0 else strip + 8
        # Keep labels inside the page: clamp the anchor point.
        cx = min(max(px, x + 55), x + w - 55)
        drw.text((cx, ly), label, font=font(SANSB, 8), fill=INK,
                 anchor="ma")


def numbers_strip(drw, x, y):
    drw.text((x, y), "DAY IN NUMBERS",
             font=font(SANSB, 11), fill=RED)
    parts = ["%s %s" % (value, what) for value, what in NUMBERS]
    line = "  ·  ".join(parts)
    face = font(SANSB, 10)
    while drw.textlength(line, font=face) > W - 20 - (x + 128) \
            and face.size > 7:
        face = font(SANSB, face.size - 1)
    drw.text((x + 128, y), line, font=face, fill=INK)


def index_block(drw, y):
    x = 20
    drw.text((x, y), "ALSO ON SATURDAY — THE OTHER 18 STORIES, ALL DATED 5 DEC 2026",
             font=font(SANSB, 11), fill=INK)
    col_w = 320
    per_col = 6
    for i, (num, head, place) in enumerate(INDEX):
        col, row = i // per_col, i % per_col
        ix = x + col * (col_w + 8)
        iy = y + 16 + row * 14
        drw.text((ix, iy), "%d." % num, font=font(SANSB, 8), fill=RED)
        drw.text((ix + 20, iy), "%s — %s · 5 DEC" % (head, place),
                 font=font(SANS, 8), fill=INK)


def build():
    page = Image.new("RGB", (W, H), PAPER)
    drw = ImageDraw.Draw(page)

    masthead(drw)
    stats_strip(drw)

    cw, ch = 237, 174
    xs = [20, 269, 518, 767]
    ys = [118, 292, 466]
    for i, item in enumerate(FEATURES):
        col, row = i % 4, i // 4
        feature(drw, page, item, xs[col], ys[row], cw, ch)

    map_band(drw, page)
    dayline(drw, 20, 832, 984)
    numbers_strip(drw, 20, 886)
    index_block(drw, 910)

    drw.line([(20, 1014), (W - 20, 1014)], fill=RULE, width=1)

    page.save(OUT, "PNG", optimize=True)
    size = os.path.getsize(OUT)
    digest = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    print("wrote %s: %d bytes, sha256 %s" % (OUT, size, digest))
    return size, digest


if __name__ == "__main__":
    build()
