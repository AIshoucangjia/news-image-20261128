#!/usr/bin/env python3
"""Build entry.png (1024x640) for make.fun news-image-20261128.

Pure PIL composition: flat newspaper front page, six stories, every word of
text rendered from real fonts (DejaVu). No generated imagery, so nothing
can come out garbled. Run: python3 build-image.py  ->  writes entry.png
next to this file.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 640
PAPER = (247, 243, 232)
INK = (26, 26, 26)
GRAY = (85, 85, 85)
RED = (176, 58, 46)
CARD = (255, 255, 255)
CARD_BORDER = (216, 208, 188)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

f_kicker = ImageFont.truetype(FONT_BOLD, 15)
f_date = ImageFont.truetype(FONT_SERIF_BOLD, 40)
f_sub = ImageFont.truetype(FONT_REG, 18)
f_head = ImageFont.truetype(FONT_BOLD, 25)
f_body = ImageFont.truetype(FONT_REG, 16)
f_label = ImageFont.truetype(FONT_BOLD, 13)

# (kicker, accent rgb, headline, sub-line, icon)
STORIES = [
    ("AI", (31, 97, 141), "CLAUDE DID NOT SABOTAGE WORK",
     "Anthropic denies the claim, blames 'overcaution'", "robot"),
    ("TAIWAN", (30, 132, 73), "TAIWAN VOTES UNDER PRESSURE",
     "Local polls and nuclear vote as China sends 33 jets", "ballot"),
    ("MARKETS", (202, 111, 30), "BLACK FRIDAY: $13.1BN RECORD",
     "US online spending jumps 11% in a single day", "bag"),
    ("WAR IN UKRAINE", (146, 43, 33), "RECORD DRONE NIGHT OVER RUSSIA",
     "Moscow claims 1,246 downed; Kyiv offers ceasefire", "drone"),
    ("AUSTRALIA", (108, 52, 131), "VICTORIA SWINGS RIGHT",
     "Conservatives end 12 years of Labor rule", "parliament"),
    ("MIDDLE EAST", (17, 122, 101), "MISSILE DOWNED OVER RIYADH",
     "Saudi defences stop a Houthi cruise missile", "shield"),
]


def wrap(draw, text, font, max_w):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def icon_robot(d, x, y, c):
    d.rounded_rectangle([x + 14, y + 18, x + 62, y + 58], radius=8, outline=c, width=3)
    d.line([x + 38, y + 18, x + 38, y + 8], fill=c, width=3)
    d.ellipse([x + 34, y + 4, x + 42, y + 12], fill=c)
    d.ellipse([x + 24, y + 32, x + 32, y + 40], fill=c)
    d.ellipse([x + 44, y + 32, x + 52, y + 40], fill=c)
    d.line([x + 30, y + 48, x + 46, y + 48], fill=c, width=3)


def icon_ballot(d, x, y, c):
    d.line([(x + 22, y + 20), (x + 32, y + 30), (x + 54, y + 6)], fill=c, width=4, joint="curve")
    d.rectangle([x + 12, y + 32, x + 64, y + 64], outline=c, width=3)
    d.line([x + 26, y + 32, x + 50, y + 32], fill=c, width=4)


def icon_bag(d, x, y, c):
    d.arc([x + 28, y + 10, x + 50, y + 34], start=180, end=360, fill=c, width=3)
    d.polygon([(x + 18, y + 30), (x + 60, y + 30), (x + 66, y + 64), (x + 12, y + 64)], outline=c, width=3)
    d.text((x + 38, y + 44), "$", font=ImageFont.truetype(FONT_BOLD, 24), fill=c, anchor="mm")


def icon_drone(d, x, y, c):
    cx, cy = x + 38, y + 38
    for px, py in ((x + 14, y + 14), (x + 62, y + 14), (x + 14, y + 62), (x + 62, y + 62)):
        d.line([cx, cy, px, py], fill=c, width=3)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], outline=c, width=3)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=c)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))


def icon_parliament(d, x, y, c):
    d.polygon([(x + 10, y + 28), (x + 38, y + 12), (x + 66, y + 28)], outline=c, width=3)
    for px in (x + 20, x + 35, x + 50):
        d.line([px, y + 34, px, y + 56], fill=c, width=4)
    d.line([x + 10, y + 62, x + 66, y + 62], fill=c, width=4)


def icon_shield(d, x, y, c):
    d.polygon([(x + 38, y + 8), (x + 62, y + 17), (x + 62, y + 40),
               (x + 38, y + 66), (x + 14, y + 40), (x + 14, y + 17)],
              outline=c, width=3)
    d.line([(x + 26, y + 38), (x + 34, y + 46), (x + 52, y + 26)], fill=c, width=4, joint="curve")


ICONS = {"robot": icon_robot, "ballot": icon_ballot, "bag": icon_bag,
         "drone": icon_drone, "parliament": icon_parliament, "shield": icon_shield}


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=(60, 50, 35), width=3)

    # ---- masthead ----
    d.rectangle([0, 8, W, 14], fill=RED)
    d.text((W // 2, 34), "THE WORLD IN ONE PICTURE", font=f_kicker, fill=RED, anchor="mm")
    d.text((W // 2, 70), "SATURDAY, 28 NOVEMBER 2026", font=f_date, fill=INK, anchor="mm")
    d.text((W // 2, 100), "Six stories that defined the day", font=f_sub, fill=GRAY, anchor="mm")
    d.rectangle([24, 116, W - 24, 119], fill=RED)

    # ---- grid: 2 cols x 3 rows ----
    mx, gap_x, gap_y = 24, 16, 12
    top, bottom = 132, 628
    pw = (W - 2 * mx - gap_x) // 2
    ph = (bottom - top - 2 * gap_y) // 3
    for i, (kicker, accent, head, sub, icon) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x0 = mx + col * (pw + gap_x)
        y0 = top + row * (ph + gap_y)
        d.rectangle([x0, y0, x0 + pw - 1, y0 + ph - 1], fill=CARD, outline=CARD_BORDER, width=1)
        d.rectangle([x0, y0, x0 + 5, y0 + ph - 1], fill=accent)
        # icon
        ICONS[icon](d, x0 + 20, y0 + (ph - 76) // 2, accent)
        # text
        tx = x0 + 112
        tw = pw - 112 - 16
        d.text((tx, y0 + 22), kicker, font=f_label, fill=accent)
        lines = wrap(d, head, f_head, tw)[:2]
        ly = y0 + 46
        for ln in lines:
            d.text((tx, ly), ln, font=f_head, fill=INK)
            ly += 30
        slines = wrap(d, sub, f_body, tw)[:2]
        ly = y0 + 46 + 2 * 30 + 4
        for ln in slines:
            d.text((tx, ly), ln, font=f_body, fill=GRAY)
            ly += 20

    img.save(OUT, "PNG")
    print("wrote", OUT, os.path.getsize(OUT), "bytes,", img.size)


if __name__ == "__main__":
    main()
