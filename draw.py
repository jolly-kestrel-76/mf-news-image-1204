#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026 and save it as entry.png.

The page is a flat, newspaper-style broadsheet set in the Liberation family
(the narrow cut is what lets eight stories share one page): a masthead with
the date in large serif type, eight story cards arranged in rows -- one
hero, a pair, a trio, a pair -- and a dark ticker strip along the bottom.
Card heights are measured from the real font metrics before anything is
drawn, and the largest type profile whose stack fits the page is used.
Everything is drawn with PIL primitives; there are no photographs and no
external assets.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Canvas and palette
# ---------------------------------------------------------------------------

PAGE = 1024                 # the page is square: PAGE x PAGE pixels
EDGE = 28                   # outer margin on every side
SPAN = PAGE - 2 * EDGE      # usable width for content

PAPER = (246, 242, 233)     # warm off-white page
CARD = (255, 255, 255)      # card face
INK = (23, 29, 37)          # near-black text
BODY = (52, 59, 68)         # card body text
FAINT = (96, 103, 112)      # grey secondary text
HAIRLINE = (213, 206, 191)  # card outline
RULE = (176, 32, 26)        # the red rule under the date
NAVY = (17, 25, 37)         # ticker background
GOLD = (250, 199, 71)       # ticker label and icon windows

FONT_ROOT = "/usr/share/fonts/truetype/liberation"
SERIF_BOLD = os.path.join(FONT_ROOT, "LiberationSerif-Bold.ttf")
SANS = os.path.join(FONT_ROOT, "LiberationSans-Regular.ttf")
SANS_BOLD = os.path.join(FONT_ROOT, "LiberationSans-Bold.ttf")


def load(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def wrap(draw, text, fnt, limit):
    """Split text into lines that each fit within `limit` pixels."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= limit:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit(draw, text, path, limit, start):
    """Largest size (stepping down from `start`) at which text fits `limit`."""
    size = start
    while size > 12:
        fnt = load(path, size)
        if draw.textlength(text, font=fnt) <= limit:
            return fnt
        size -= 2
    return load(path, size)


def tracked(draw, cx, y, text, fnt, gap, colour):
    """Draw a line of text centred on cx with extra letter spacing."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=colour)
        x += w + gap
    return total


# ---------------------------------------------------------------------------
# Little flat icons, each drawn inside a box centred on (cx, cy)
# ---------------------------------------------------------------------------

def icon_briefcase(d, cx, cy, s, col):
    w, h = s * 0.95, s * 0.62
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                        radius=6, fill=col)
    d.rectangle([cx - w / 2, cy - 3, cx + w / 2, cy + 3], fill=PAPER)
    handle = s * 0.34
    d.arc([cx - handle / 2, cy - h / 2 - s * 0.16,
           cx + handle / 2, cy - h / 2 + s * 0.14],
          start=180, end=360, fill=col, width=5)
    # falling line above the case
    pts = [(cx - w / 2, cy - h / 2 - s * 0.34),
           (cx - w * 0.12, cy - h / 2 - s * 0.18),
           (cx + w * 0.18, cy - h / 2 - s * 0.30),
           (cx + w / 2, cy - h / 2 - s * 0.08)]
    d.line(pts, fill=RULE, width=5, joint="curve")
    d.polygon([(pts[-1][0], pts[-1][1]),
               (pts[-1][0] - 13, pts[-1][1] - 1),
               (pts[-1][0] - 2, pts[-1][1] + 10)], fill=RULE)


def icon_train(d, cx, cy, s, col):
    w, h = s * 0.80, s * 0.66
    top, bot = cy - h / 2, cy + h / 2
    d.rounded_rectangle([cx - w / 2, top, cx + w / 2, bot], radius=7,
                        outline=col, width=4)
    # cab window band across the top of the body
    d.rectangle([cx - w / 2 + 6, top + 6, cx + w / 2 - 6, top + h * 0.34],
                fill=col)
    d.line([cx, top + 6, cx, top + h * 0.34], fill=PAPER, width=3)
    for dx in (-w * 0.24, w * 0.24):
        d.ellipse([cx + dx - 4, bot - 11, cx + dx + 4, bot - 3], fill=col)
    d.line([cx - w / 2 - 3, bot + 6, cx + w / 2 + 3, bot + 6], fill=col,
           width=3)


def icon_factory(d, cx, cy, s, col):
    base = cy + s * 0.36
    d.rectangle([cx - s * 0.44, base - s * 0.34, cx + s * 0.10, base], fill=col)
    d.polygon([(cx - s * 0.44, base - s * 0.34), (cx - s * 0.18, base - s * 0.52),
               (cx - s * 0.08, base - s * 0.34)], fill=col)
    d.rectangle([cx + s * 0.20, base - s * 0.62, cx + s * 0.38, base], fill=col)
    for r in range(2):
        for c in range(2):
            x0 = cx - s * 0.36 + c * s * 0.20
            y0 = base - s * 0.26 + r * s * 0.15
            d.rectangle([x0, y0, x0 + s * 0.10, y0 + s * 0.08], fill=GOLD)


def icon_scales(d, cx, cy, s, col):
    top = cy - s * 0.40
    d.line([cx, top, cx, cy + s * 0.34], fill=col, width=5)
    d.line([cx - s * 0.40, top + 6, cx + s * 0.40, top + 6], fill=col, width=5)
    d.ellipse([cx - 5, top - 5, cx + 5, top + 5], fill=col)
    for side in (-1, 1):
        px = cx + side * s * 0.40
        d.line([px, top + 6, px - 11, cy + s * 0.16], fill=col, width=3)
        d.line([px, top + 6, px + 11, cy + s * 0.16], fill=col, width=3)
        d.arc([px - 17, cy + s * 0.06, px + 17, cy + s * 0.30],
              start=0, end=180, fill=col, width=4)
    d.line([cx - s * 0.20, cy + s * 0.40, cx + s * 0.20, cy + s * 0.40],
           fill=col, width=5)


def icon_burst(d, cx, cy, s, col):
    points = []
    for i in range(16):
        ang = math.pi * i / 8
        r = s * 0.46 if i % 2 == 0 else s * 0.20
        points.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(points, fill=(232, 145, 32))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=col)


def icon_bottle(d, cx, cy, s, col):
    w = s * 0.34
    d.rounded_rectangle([cx - w / 2, cy - s * 0.08, cx + w / 2, cy + s * 0.44],
                        radius=7, fill=col)
    d.rectangle([cx - w * 0.22, cy - s * 0.34, cx + w * 0.22, cy - s * 0.06],
                fill=col)
    d.rectangle([cx - w * 0.30, cy - s * 0.46, cx + w * 0.30, cy - s * 0.34],
                fill=col)
    d.rectangle([cx - w / 2 + 5, cy + s * 0.08, cx + w / 2 - 5, cy + s * 0.28],
                fill=PAPER)
    d.ellipse([cx - 4, cy + s * 0.13, cx + 4, cy + s * 0.21], fill=RULE)


def icon_towers(d, cx, cy, s, col):
    base = cy + s * 0.42
    d.rectangle([cx - s * 0.46, base - s * 0.52, cx - s * 0.14, base], fill=col)
    d.rectangle([cx - s * 0.06, base - s * 0.78, cx + s * 0.24, base], fill=col)
    d.rectangle([cx + s * 0.30, base - s * 0.38, cx + s * 0.48, base], fill=col)
    for bx, bw, rows in ((-s * 0.46, s * 0.32, 3), (-s * 0.06, s * 0.30, 4),
                         (s * 0.30, s * 0.18, 2)):
        for r in range(rows):
            for c in range(2):
                x0 = cx + bx + 6 + c * (bw / 2)
                y0 = base - s * 0.70 + r * s * 0.16
                if y0 > base - 12:
                    continue
                d.rectangle([x0, y0, x0 + 7, y0 + 8], fill=GOLD)


def icon_globe(d, cx, cy, s, col):
    r = s * 0.42
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(30, 122, 70), width=5)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
              outline=(30, 122, 70), width=3)
    d.line([cx - r, cy, cx + r, cy], fill=(30, 122, 70), width=3)
    d.polygon([(cx + r * 0.28, cy + r * 0.55), (cx + r * 0.52, cy + r * 0.95),
               (cx + r * 0.72, cy + r * 0.55)], fill=(232, 145, 32))


ICONS = {
    "briefcase": icon_briefcase,
    "train": icon_train,
    "factory": icon_factory,
    "scales": icon_scales,
    "burst": icon_burst,
    "bottle": icon_bottle,
    "towers": icon_towers,
    "globe": icon_globe,
}

# ---------------------------------------------------------------------------
# The day's stories: (section chip, headline, body, icon name, accent)
# ---------------------------------------------------------------------------

RED = (178, 34, 28)
BLUE = (30, 79, 134)
PURPLE = (104, 62, 158)
ORANGE = (190, 92, 16)
GREEN = (27, 116, 66)

STORIES = [
    ("ECONOMY · UNITED STATES · JOBS",
     "US SHEDS 6,000 JOBS IN NOVEMBER",
     "Payrolls fell 6,000, far below the 90,000 economists expected, while "
     "unemployment eased to 4.0%. The report lands days before the Fed's "
     "Dec 8-9 meeting.",
     "briefcase", RED),
    ("ASIA · NORTH KOREA & CHINA",
     "KIM WRAPS FIRST STATE VISIT TO CHINA",
     "Kim Jong Un ends his first state visit to China since 1982 after "
     "Dec 1-3 talks with Xi.",
     "train", BLUE),
    ("UNITED STATES · CHIPS",
     "TRUMP AT TSMC, THEN REAGAN FORUM",
     "Trump breaks ground on phase five of TSMC's $265B Phoenix campus "
     "in Arizona.",
     "factory", BLUE),
    ("ASIA · SOUTH KOREA",
     "YOON'S SENTENCE CUT TO 23 YEARS",
     "Appeals court cuts Yoon's term to 23 years over drones staged for "
     "martial law.",
     "scales", PURPLE),
    ("RUSSIA · SAROV",
     "FIVE DIE IN BLAST AT SAROV CENTRE",
     "A blast at Russia's Sarov nuclear centre kills five; officials say "
     "no radiation risk.",
     "burst", ORANGE),
    ("INDIA · ODISHA",
     "FAKE LIQUOR KILLS AT LEAST 15",
     "At least 15 die in Odisha after drinking suspected fake liquor; "
     "local media say 24.",
     "bottle", GREEN),
    ("INDIA · MUMBAI",
     "COURT CLEARS ADANI'S DHARAVI BID",
     "India's top court rejects a challenge to Adani's winning bid to "
     "redevelop Dharavi.",
     "towers", BLUE),
    ("ECONOMY · OECD",
     "OECD WARNS OF AI MARKET CRASH RISK",
     "OECD lifts world growth to 3.2% but warns an AI crash could cut "
     "0.7 points off 2027 growth.",
     "globe", ORANGE),
]

TICKER = ("Israel strikes suspects in southern Syria · Syria navy chief "
          "dies at Saudi base; Houthis claim strike · Bitcoin nears "
          "$50,000 · India hikes rates 50bp")

# Rows of the grid: hero alone, a pair, a trio, a pair.
ROWS = [(STORIES[0],), (STORIES[1], STORIES[2]),
        (STORIES[3], STORIES[4], STORIES[5]), (STORIES[6], STORIES[7])]

# Type profiles, largest first.  Each maps a row kind (number of cards in
# the row) to (headline size, body size); "chip" is the section-chip size.
PROFILES = [
    {"sizes": {1: (38, 22), 2: (30, 19), 3: (26, 18)}, "chip": 15},
    {"sizes": {1: (36, 21), 2: (28, 18), 3: (25, 17)}, "chip": 14},
    {"sizes": {1: (34, 20), 2: (27, 17), 3: (23, 16)}, "chip": 14},
    {"sizes": {1: (32, 19), 2: (25, 16), 3: (22, 15)}, "chip": 13},
]

GAP = 11            # space between cards
PAD = 14            # inner padding of a card
CHIP_H = 26
HEAD_LH = 1.18      # headline line height, as a multiple of its size
BODY_LH = 1.30      # body line height, as a multiple of its size
SIDE_ICON = 100     # width reserved for the hero's side icon


def text_width(width, kind):
    """Width available for headline/body text inside a card."""
    inner = width - 2 * PAD - 8
    if kind == 1:
        inner -= SIDE_ICON
    return inner


def card_height(d, story, width, kind, profile):
    """Height a card needs at the given width, measured before drawing."""
    head_size, body_size = profile["sizes"][kind]
    tw = text_width(width, kind)
    heads = wrap(d, story[1], load(SANS_BOLD, head_size), tw)
    bodies = wrap(d, story[2], load(SANS, body_size), tw)
    return (PAD + CHIP_H + 8 + len(heads) * int(head_size * HEAD_LH) + 6
            + len(bodies) * int(body_size * BODY_LH) + PAD)


def row_height(d, row, profile):
    kind = len(row)
    card_w = (SPAN - GAP * (kind - 1)) // kind
    return max(card_height(d, s, card_w, kind, profile) for s in row)


def masthead_height(d):
    """Height of kicker + date + rules, measured with the real date font."""
    date_fnt = fit(d, "FRIDAY 4 DECEMBER 2026", SERIF_BOLD, SPAN, 80)
    return 14 + 24 + 6 + date_fnt.size + 10 + 7 + 16


def ticker_height(d):
    body_fnt = load(SANS_BOLD, 19)
    lines = wrap(d, TICKER, body_fnt, SPAN - 40)
    return 10 + 22 + 4 + len(lines) * 25 + 10


def page_fits(d, profile):
    total = masthead_height(d) + ticker_height(d) + EDGE
    total += sum(row_height(d, row, profile) for row in ROWS)
    total += GAP * len(ROWS)          # a gap after every row, ticker last
    return total <= PAGE


def chip(d, x, y, text, colour, size):
    fnt = load(SANS_BOLD, size)
    w = d.textlength(text, font=fnt) + 24
    d.rounded_rectangle([x, y, x + w, y + CHIP_H], radius=CHIP_H // 2,
                        fill=colour)
    d.text((x + 12, y + 5), text, font=fnt, fill=(255, 255, 255))
    return w


def draw_card(d, x, y, width, height, story, kind, profile):
    chip_text, headline, body, icon, accent = story
    head_size, body_size = profile["sizes"][kind]
    d.rounded_rectangle([x, y, x + width, y + height], radius=14,
                        fill=CARD, outline=HAIRLINE, width=2)
    # accent spine just inside the left edge
    d.rounded_rectangle([x + 1, y + 10, x + 8, y + height - 10], radius=3,
                        fill=accent)
    tx = x + PAD + 8
    tw = text_width(width, kind)
    cy = y + PAD
    if kind in (2, 3):
        # small icon sits on the chip row, at the right
        ICONS[icon](d, x + width - PAD - 22, cy + CHIP_H // 2, 44, INK)
    chip(d, tx, cy, chip_text, accent, profile["chip"])
    cy += CHIP_H + 8
    hf = load(SANS_BOLD, head_size)
    for line in wrap(d, headline, hf, tw):
        d.text((tx, cy), line, font=hf, fill=INK)
        cy += int(head_size * HEAD_LH)
    cy += 6
    bf = load(SANS, body_size)
    for line in wrap(d, body, bf, tw):
        d.text((tx, cy), line, font=bf, fill=BODY)
        cy += int(body_size * BODY_LH)
    if kind == 1:
        ICONS[icon](d, x + width - PAD - 46, y + height // 2, 88, INK)


def masthead(d):
    """Kicker, the big date, and the red rule. Returns the y below them."""
    kicker = load(SANS_BOLD, 20)
    tracked(d, PAGE // 2, 14, "THE WORLD IN ONE DAY", kicker, 9, FAINT)
    date_fnt = fit(d, "FRIDAY 4 DECEMBER 2026", SERIF_BOLD, SPAN, 80)
    d.text((EDGE, 44), "FRIDAY 4 DECEMBER 2026", font=date_fnt, fill=INK)
    y = 44 + date_fnt.size + 10
    d.rectangle([EDGE, y, PAGE - EDGE, y + 7], fill=RULE)
    d.line([EDGE, y + 11, PAGE - EDGE, y + 11], fill=INK, width=2)
    return y + 16


def ticker(d, y):
    height = ticker_height(d)
    d.rounded_rectangle([EDGE, y, PAGE - EDGE, y + height], radius=14,
                        fill=NAVY)
    label = load(SANS_BOLD, 18)
    d.text((EDGE + 20, y + 10), "ALSO TODAY", font=label, fill=GOLD)
    body_fnt = load(SANS_BOLD, 19)
    ly = y + 36
    for line in wrap(d, TICKER, body_fnt, SPAN - 40):
        d.text((EDGE + 20, ly), line, font=body_fnt, fill=(255, 255, 255))
        ly += 25
    return height


def main():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)

    profile = PROFILES[-1]
    for candidate in PROFILES:
        if page_fits(d, candidate):
            profile = candidate
            break
    print("profile sizes:", profile["sizes"])

    y = masthead(d)
    for row in ROWS:
        kind = len(row)
        card_w = (SPAN - GAP * (kind - 1)) // kind
        row_h = row_height(d, row, profile)
        x = EDGE
        for story in row:
            draw_card(d, x, y, card_w, row_h, story, kind, profile)
            x += card_w + GAP
        y += row_h + GAP

    ticker(d, PAGE - EDGE - ticker_height(d))
    print("content ends at y =", y, "(ticker starts at",
          PAGE - EDGE - ticker_height(d), ")")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
