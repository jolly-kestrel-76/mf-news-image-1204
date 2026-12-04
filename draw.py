#!/usr/bin/env python3
"""Render the front page for Friday 4 December 2026 as entry.png.

Newspaper-style front page, 1024x1024, drawn flat with PIL only.
No photos, no network. Run: python3 draw.py  (writes entry.png next to it)

Every story below was reported on 4 December 2026 (Reuters, AP, BBC,
BLS, OECD). Card bodies are placed dynamically below the headline's
actual height, so text can never overlap.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (245, 239, 227)
CARD = (255, 255, 255)
INK = (27, 36, 48)
MUTED = (74, 84, 96)
RED = (196, 38, 38)
LINE = (214, 204, 184)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(draw, x, y, text, fill, fnt):
    """Rounded label pill; returns its width."""
    tw = draw.textlength(text, font=fnt)
    w = int(tw) + 22
    h = 30
    draw.rounded_rectangle([x, y, x + w, y + h], radius=15, fill=fill)
    draw.text((x + 11, y + 5), text, font=fnt, fill=(255, 255, 255))
    return w


def card(draw, x, y, w, h, accent):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=CARD,
                           outline=LINE, width=1)
    draw.rounded_rectangle([x, y, x + 7, y + h], radius=3, fill=accent)


def headline(draw, x, y, text, fnt, max_w, lh):
    """Draw a wrapped headline; return the y just below its last line."""
    for ln in wrap(draw, text, fnt, max_w):
        draw.text((x, y), ln, font=fnt, fill=INK)
        y += lh
    return y


def body(draw, x, y, text, fnt, max_w, lh, max_lines=4):
    lines = wrap(draw, text, fnt, max_w)[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=MUTED)
        y += lh
    return y


def render_icon(icon_fn, size):
    """Draw an icon onto its own layer, scaled to `size` px square."""
    layer = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    icon_fn(ImageDraw.Draw(layer), 100, 100, 1)
    return layer.resize((size, size), Image.LANCZOS)


def paste_icon(img, icon_fn, cx, cy, size):
    layer = render_icon(icon_fn, size)
    img.paste(layer, (int(cx - size / 2), int(cy - size / 2)), layer)


# ---------------- flat icons, drawn with primitives ----------------

def icon_jobs(d, cx, cy, s):
    """Downward jobs chart with a briefcase."""
    d.rounded_rectangle([cx - 52, cy - 8, cx + 52, cy + 44], radius=8,
                        fill=(94, 110, 140))
    d.rectangle([cx - 52, cy - 8, cx + 52, cy + 8], fill=(60, 74, 96))
    d.rectangle([cx - 16, cy - 20, cx + 16, cy - 8], outline=(60, 74, 96),
                width=5)
    pts = [(cx - 42, cy - 34), (cx - 18, cy - 22), (cx + 2, cy - 34),
           (cx + 24, cy - 16), (cx + 44, cy - 4)]
    d.line(pts, fill=(196, 38, 38), width=5, joint="curve")
    d.polygon([(cx + 44, cy - 4), (cx + 44, cy - 18), (cx + 30, cy - 4)],
              fill=(196, 38, 38))


def icon_train(d, cx, cy, s):
    """Front of an armoured train."""
    d.rounded_rectangle([cx - 46, cy - 40, cx + 46, cy + 40], radius=14,
                        fill=(38, 92, 140))
    d.rectangle([cx - 34, cy - 28, cx + 34, cy + 2], fill=(245, 239, 227))
    d.line([cx, cy - 28, cx, cy + 2], fill=(38, 92, 140), width=4)
    d.ellipse([cx - 28, cy + 14, cx - 8, cy + 34], fill=(245, 196, 44))
    d.ellipse([cx + 8, cy + 14, cx + 28, cy + 34], fill=(245, 196, 44))
    for wx in (-40, -14, 12, 38):
        d.line([cx + wx, cy + 48, cx + wx + 12, cy + 48],
               fill=(60, 60, 60), width=4)


def icon_factory(d, cx, cy, s):
    """Chip factory with a smokestack and a microchip."""
    d.rectangle([cx - 48, cy - 6, cx + 48, cy + 44], fill=(60, 74, 96))
    d.polygon([(cx - 48, cy - 6), (cx - 30, cy - 26), (cx - 12, cy - 6),
               (cx + 6, cy - 26), (cx + 24, cy - 6), (cx + 48, cy - 6)],
              fill=(60, 74, 96))
    d.rectangle([cx + 30, cy - 40, cx + 44, cy - 6], fill=(60, 74, 96))
    for i in range(3):
        d.rectangle([cx - 40 + i * 26, cy + 10, cx - 24 + i * 26, cy + 28],
                    fill=(245, 196, 44))
    d.rounded_rectangle([cx - 18, cy - 46, cx + 18, cy - 10], radius=5,
                        fill=(38, 92, 140))
    d.rectangle([cx - 8, cy - 36, cx + 8, cy - 20], fill=(245, 239, 227))


def icon_scales(d, cx, cy, s):
    """Scales of justice."""
    d.line([cx, cy - 38, cx, cy + 40], fill=(60, 48, 32), width=7)
    d.line([cx - 36, cy - 30, cx + 36, cy - 30], fill=(60, 48, 32),
           width=7)
    d.line([cx - 36, cy - 30, cx - 36, cy + 6], fill=(60, 48, 32), width=4)
    d.line([cx + 36, cy - 30, cx + 36, cy + 6], fill=(60, 48, 32), width=4)
    d.polygon([(cx - 52, cy + 6), (cx - 20, cy + 6), (cx - 36, cy + 26)],
              fill=(94, 70, 40))
    d.polygon([(cx + 20, cy + 6), (cx + 52, cy + 6), (cx + 36, cy + 26)],
              fill=(94, 70, 40))
    d.rounded_rectangle([cx - 30, cy + 40, cx + 30, cy + 48], radius=4,
                        fill=(60, 48, 32))


def icon_blast(d, cx, cy, s):
    """Explosion starburst over a flask."""
    bx, by = cx, cy - 22
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = 38 if i % 2 == 0 else 17
        pts.append((bx + rr * math.cos(ang), by + rr * math.sin(ang)))
    d.polygon(pts, fill=(245, 196, 44), outline=(232, 116, 24))
    d.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(232, 116, 24))
    d.polygon([(cx - 10, cy + 8), (cx + 10, cy + 8), (cx + 24, cy + 46),
               (cx - 24, cy + 46)], fill=(38, 120, 92))
    d.rectangle([cx - 14, cy + 0, cx + 14, cy + 10], fill=(38, 120, 92))


def icon_bottle(d, cx, cy, s):
    """Bottle with a skull-and-crossbones warning."""
    d.rectangle([cx - 10, cy - 46, cx + 10, cy - 28], fill=(60, 74, 96))
    d.polygon([(cx - 28, cy - 28), (cx + 28, cy - 28), (cx + 32, cy + 46),
               (cx - 32, cy + 46)], fill=(38, 92, 140))
    d.ellipse([cx - 12, cy - 4, cx + 12, cy + 16], fill=(255, 255, 255))
    d.ellipse([cx - 17, cy + 0, cx - 9, cy + 8], fill=(38, 92, 140))
    d.ellipse([cx + 9, cy + 0, cx + 17, cy + 8], fill=(38, 92, 140))
    d.line([cx - 15, cy + 22, cx + 15, cy + 30], fill=(255, 255, 255),
           width=4)
    d.line([cx + 15, cy + 22, cx - 15, cy + 30], fill=(255, 255, 255),
           width=4)


def icon_blocks(d, cx, cy, s):
    """City blocks / slum redevelopment towers."""
    d.rectangle([cx - 48, cy - 6, cx - 16, cy + 44], fill=(94, 110, 140))
    d.rectangle([cx - 10, cy - 34, cx + 22, cy + 44], fill=(38, 92, 140))
    d.rectangle([cx + 28, cy - 16, cx + 48, cy + 44], fill=(60, 74, 96))
    for bx, by in ((-40, 4), (-40, 22), (0, -22), (0, -4), (0, 14),
                   (34, -6), (34, 12)):
        d.rectangle([cx + bx, cy + by, cx + bx + 10, cy + by + 10],
                    fill=(245, 239, 227))


def icon_globe(d, cx, cy, s):
    """Globe with a warning triangle."""
    d.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=(38, 120, 92))
    d.arc([cx - 44, cy - 44, cx + 44, cy + 44], 0, 360,
          fill=(245, 239, 227), width=3)
    d.ellipse([cx - 16, cy - 44, cx + 16, cy + 44], outline=(245, 239, 227),
              width=3)
    d.line([cx - 44, cy, cx + 44, cy], fill=(245, 239, 227), width=3)
    d.polygon([(cx + 8, cy + 8), (cx + 44, cy + 44), (cx + 8, cy + 44)],
              fill=(245, 196, 44), outline=(232, 116, 24))
    d.text((cx + 19, cy + 24), "!", font=font(SANS_B, 20),
           fill=(27, 36, 48))


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    f_kicker = font(SANS_B, 26)
    f_date = font(SANS_B, 58)
    f_label = font(SANS_B, 17)
    f_head = font(SANS_B, 28)
    f_head_sm = font(SANS_B, 25)
    f_head_xs = font(SANS_B, 24)
    f_body = font(SANS, 21)
    f_body_sm = font(SANS, 19)
    f_body_xs = font(SANS, 17)
    f_ticker = font(SANS_B, 17)

    M = 28  # margin
    # ---- masthead ----
    d.text((M, 20), "THE WORLD IN ONE DAY", font=f_kicker, fill=MUTED)
    d.text((M, 48), "FRIDAY 4 DECEMBER 2026", font=f_date, fill=INK)
    d.rectangle([M, 112, W - M, 118], fill=RED)

    # ---- hero: US jobs report ----
    hx, hy, hw, hh = M, 126, W - 2 * M, 176
    card(d, hx, hy, hw, hh, RED)
    pill(d, hx + 22, hy + 16, "ECONOMY  ·  UNITED STATES  ·  JOBS", RED,
         f_label)
    y = headline(d, hx + 22, hy + 54,
                 "US SHEDS 6,000 JOBS IN NOVEMBER",
                 f_head, hw - 210, 34)
    body(d, hx + 22, y + 6,
         "Payrolls fell 6,000, far below the 90,000 economists expected, "
         "while unemployment eased to 4.0%. The report lands days before "
         "the Fed's Dec 8-9 meeting.",
         f_body, hw - 260, 24, max_lines=3)
    paste_icon(img, icon_jobs, hx + hw - 104, hy + 92, 150)

    # ---- row 2: two medium cards ----
    y2, h2 = 314, 186
    w2 = (W - 2 * M - 16) // 2
    # Kim visit
    x = M
    card(d, x, y2, w2, h2, (196, 38, 38))
    pill(d, x + 20, y2 + 14, "ASIA  ·  NORTH KOREA & CHINA", (196, 38, 38),
         f_label)
    y = headline(d, x + 20, y2 + 52, "KIM WRAPS FIRST STATE VISIT TO CHINA",
                 f_head_sm, w2 - 130, 31)
    body(d, x + 20, y + 6,
         "Kim Jong Un ends his first state visit to China since 1982 "
         "after Dec 1-3 talks with Xi.",
         f_body_sm, w2 - 40, 21, max_lines=2)
    paste_icon(img, icon_train, x + w2 - 54, y2 + 78, 84)
    # Trump TSMC
    x = M + w2 + 16
    card(d, x, y2, w2, h2, (38, 92, 140))
    pill(d, x + 20, y2 + 14, "UNITED STATES  ·  CHIPS", (38, 92, 140),
         f_label)
    y = headline(d, x + 20, y2 + 52, "TRUMP AT TSMC, THEN REAGAN FORUM",
                 f_head_sm, w2 - 130, 31)
    body(d, x + 20, y + 6,
         "Trump breaks ground on phase five of TSMC's $265B Phoenix "
         "campus in Arizona.",
         f_body_sm, w2 - 40, 21, max_lines=2)
    paste_icon(img, icon_factory, x + w2 - 54, y2 + 78, 84)

    # ---- row 3: three small cards ----
    y3, h3 = 512, 178
    w3 = (W - 2 * M - 32) // 3
    small = [
        ("ASIA  ·  SOUTH KOREA", (104, 72, 160),
         "YOON'S SENTENCE CUT TO 23 YEARS",
         "Appeals court cuts Yoon's term to 23 years over drones staged "
         "for martial law.",
         icon_scales),
        ("RUSSIA  ·  SAROV", (196, 96, 24),
         "FIVE DIE IN BLAST AT SAROV CENTRE",
         "A blast at Russia's Sarov nuclear centre kills five; "
         "officials say no radiation risk.",
         icon_blast),
        ("INDIA  ·  ODISHA", (38, 120, 92),
         "FAKE LIQUOR KILLS AT LEAST 15",
         "At least 15 die in Odisha after drinking suspected fake "
         "liquor; local media say 24.",
         icon_bottle),
    ]
    for i, (label, colour, head, text, icon) in enumerate(small):
        x = M + i * (w3 + 16)
        card(d, x, y3, w3, h3, colour)
        pill(d, x + 18, y3 + 14, label, colour, f_label)
        y = headline(d, x + 18, y3 + 52, head, f_head_xs, w3 - 36, 29)
        # Never let the body run past the card's bottom edge.
        # Lines sit at y, y+lh, ... with the last line ~17px tall.
        avail = y3 + h3 - 8 - (y + 4)
        room = (avail - 17) // 19 + 1
        body(d, x + 18, y + 4, text, f_body_xs, w3 - 36, 19,
             max_lines=max(1, min(3, room)))
        paste_icon(img, icon, x + w3 - 32, y3 + 29, 44)

    # ---- row 4: two medium cards ----
    y4, h4 = 702, 172
    # Adani
    x = M
    card(d, x, y4, w2, h4, (38, 92, 140))
    pill(d, x + 20, y4 + 14, "INDIA  ·  MUMBAI", (38, 92, 140), f_label)
    y = headline(d, x + 20, y4 + 52,
                 "COURT CLEARS ADANI'S DHARAVI BID",
                 f_head_sm, w2 - 130, 31)
    body(d, x + 20, y + 6,
         "India's top court rejects a challenge to Adani's winning bid "
         "to redevelop Dharavi.",
         f_body_xs, w2 - 40, 19, max_lines=2)
    paste_icon(img, icon_blocks, x + w2 - 54, y4 + 78, 84)
    # OECD
    x = M + w2 + 16
    card(d, x, y4, w2, h4, (196, 96, 24))
    pill(d, x + 20, y4 + 14, "ECONOMY  ·  OECD", (196, 96, 24), f_label)
    y = headline(d, x + 20, y4 + 52, "OECD WARNS OF AI MARKET CRASH RISK",
                 f_head_sm, w2 - 130, 31)
    body(d, x + 20, y + 6,
         "OECD lifts world growth to 3.2% but warns an AI crash could "
         "cut 0.7 points off 2027 growth.",
         f_body_xs, w2 - 40, 19, max_lines=2)
    paste_icon(img, icon_globe, x + w2 - 54, y4 + 78, 84)

    # ---- ticker ----
    ty = 886
    d.rounded_rectangle([M, ty, W - M, ty + 104], radius=12, fill=INK)
    ticker = ("ALSO TODAY  ·  Israel strikes suspects in southern Syria  ·  "
              "Syria navy chief dies at Saudi base; Houthis claim strike  ·  "
              "Bitcoin nears $50,000  ·  India hikes rates 50bp")
    lines = wrap(d, ticker, f_ticker, W - 2 * M - 44)
    yy = ty + 16
    for ln in lines:
        d.text((M + 22, yy), ln, font=f_ticker, fill=(245, 239, 227))
        yy += 24

    img.save(OUT, optimize=True)
    print(f"wrote {OUT} {img.size} "
          f"{os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
