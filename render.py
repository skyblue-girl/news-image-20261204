#!/usr/bin/env python3
"""Render the entry image for make.fun news-image-20261204.

Draws a 1024x1024 newspaper front page summing up Friday 4 December 2026
with PIL (build-time only; the submitted program, main.ts, only copies the
finished PNG). Deterministic: no time, no randomness, no network.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (20, 32, 43)
NAVY = (16, 42, 67)
GOLD = (201, 162, 39)
RED = (192, 57, 43)
CARD = (255, 255, 255)
BORDER = (216, 208, 188)
MUTED = (90, 96, 104)
TEAL = (14, 124, 123)
GREEN = (30, 123, 52)
PURPLE = (91, 44, 111)
ORANGE = (211, 84, 0)

BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
BLACK = "/usr/share/fonts/truetype/noto/NotoSans-Black.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap, returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill, spacing=8):
    """Draw wrapped paragraph, return y after the last line."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def starburst(draw, cx, cy, r_out, r_in, points, fill):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def flag_ven(draw, box):
    x0, y0, x1, y1 = box
    h3 = (y1 - y0) / 3
    draw.rectangle([x0, y0, x1, y0 + h3], fill=(252, 209, 22))
    draw.rectangle([x0, y0 + h3, x1, y0 + 2 * h3], fill=(0, 56, 147))
    draw.rectangle([x0, y0 + 2 * h3, x1, y1], fill=(206, 17, 38))


def chip(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=GREEN)
    draw.rounded_rectangle([x0 + 18, y0 + 18, x1 - 18, y1 - 18],
                           radius=6, fill=(16, 92, 36))
    for i in range(3):
        px = x0 + 14 + i * 22
        draw.line([(px, y0 - 8), (px, y0)], fill=GREEN, width=5)
        draw.line([(px, y1), (px, y1 + 8)], fill=GREEN, width=5)
        py = y0 + 14 + i * 22
        draw.line([(x0 - 8, py), (x0, py)], fill=GREEN, width=5)
        draw.line([(x1, py), (x1 + 8, py)], fill=GREEN, width=5)


def trefoil(draw, cx, cy, r):
    for k in range(3):
        a0 = -90 + k * 120 - 28
        a1 = -90 + k * 120 + 28
        draw.pieslice([cx - r, cy - r, cx + r, cy + r], a0, a1, fill=(252, 209, 22))
    draw.ellipse([cx - r * 0.22, cy - r * 0.22, cx + r * 0.22, cy + r * 0.22],
                 fill=(252, 209, 22))


def pagoda(draw, x0, y0, x1, y1):
    mid = (x0 + x1) / 2
    draw.polygon([(mid, y0), (x1, y0 + 30), (x0, y0 + 30)], fill=ORANGE)
    draw.rectangle([x0 + 8, y0 + 30, x1 - 8, y1 - 14], fill=ORANGE)
    draw.rectangle([x0, y0 + 30, x1, y0 + 36], fill=(160, 60, 0))
    draw.rectangle([x0 - 4, y1 - 14, x1 + 4, y1], fill=(160, 60, 0))
    draw.line([(mid, y0), (mid, y0 - 12)], fill=ORANGE, width=4)


def card(draw, box, accent):
    draw.rounded_rectangle(box, radius=10, fill=CARD, outline=BORDER, width=2)
    x0, y0, x1, _ = box
    draw.rounded_rectangle([x0, y0, x1, y0 + 8], radius=4, fill=accent)
    draw.rectangle([x0 + 4, y0 + 4, x1 - 4, y0 + 8], fill=accent)


def story_card(draw, box, accent, kicker, headline, body, icon):
    card(draw, box, accent)
    x0, y0, x1, y1 = box
    ix, iy = x0 + 22, y0 + 24
    icon(draw, ix, iy)
    tx = x0 + 128
    draw.text((tx, y0 + 24), kicker, font=font(BOLD, 21), fill=accent)
    hy = y0 + 52
    for line in wrap(draw, headline, font(BOLD, 30), x1 - tx - 22)[:2]:
        draw.text((tx, hy), line, font=font(BOLD, 30), fill=INK)
        hy += 37
    para(draw, (x0 + 22, y0 + 134), body, font(REG, 23), x1 - x0 - 44,
         MUTED, spacing=6)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.text((W / 2, 22), "T H E   W O R L D   I N   O N E   D A Y",
           font=font(BOLD, 26), fill=(200, 210, 220), anchor="ma")
    d.text((W / 2, 58), "FRIDAY, 4 DECEMBER 2026",
           font=font(BLACK, 58), fill=(255, 255, 255), anchor="ma")
    d.rectangle([0, 148, W, 154], fill=GOLD)

    # ---- lead story: Kyiv ----
    lead = (36, 172, 988, 420)
    d.rounded_rectangle(lead, radius=10, fill=CARD, outline=BORDER, width=2)
    d.rectangle([36, 172, 48, 420], fill=RED)
    d.text((72, 192), "UKRAINE  •  WAR IN EUROPE", font=font(BOLD, 24), fill=RED)
    d.text((72, 224), "KYIV UNDER FIRE", font=font(BLACK, 62), fill=INK)
    para(d, (72, 300),
         "Russian strikes hit a shopping centre and power sites across the "
         "capital. Eight people were killed — four of them at the mall — as "
         "the bombardment intensified.",
         font(REG, 27), 780, MUTED, spacing=7)
    starburst(d, 905, 245, 52, 24, 12, (211, 84, 0))
    d.ellipse([905 - 22, 245 - 22, 905 + 22, 245 + 22], fill=(255, 255, 255))
    d.text((905, 229), "8", font=font(BLACK, 30), fill=RED, anchor="ma")

    # ---- grid: four stories ----
    cols = [(36, 500), (524, 988)]
    rows = [(444, 648), (672, 876)]
    grid = [
        (GOLD, "VENEZUELA", "GONZÁLEZ RETURNS HOME",
         "Exiled leader returns after Maduro's removal, greeted by Machado.",
         lambda dr, x, y: flag_ven(dr, (x, y, x + 84, y + 62))),
        (GREEN, "UNITED STATES  •  TECH", "CHIPS ON TRIAL",
         "Nvidia chief Jensen Huang: AI chips were smuggled into China.",
         lambda dr, x, y: chip(dr, (x, y, x + 84, y + 84))),
        (TEAL, "MIDDLE EAST", "500 FOR GAZA",
         "About 500 international troops to deploy to Gaza within two "
         "months.",
         lambda dr, x, y: (dr.rounded_rectangle((x, y, x + 84, y + 84),
                                                radius=12, fill=TEAL),
                            dr.text((x + 42, y + 20), "500",
                                    font=font(BLACK, 34), fill=(255, 255, 255),
                                    anchor="ma"))),
        (PURPLE, "RUSSIA", "BLAST AT SAROV",
         "Five dead after an incident at Russia's main nuclear research "
         "centre.",
         lambda dr, x, y: (dr.ellipse((x, y, x + 84, y + 84), fill=PURPLE),
                            trefoil(dr, x + 42, y + 42, 30))),
    ]
    for (box, (accent, kicker, headline, body, icon)) in zip(
            [(x0, y0, x1, y1) for (y0, y1) in rows for (x0, x1) in cols], grid):
        story_card(d, box, accent, kicker, headline, body, icon)

    # ---- bottom strip: Myanmar ----
    d.rounded_rectangle([36, 900, 988, 976], radius=10, fill=INK)
    pagoda(d, 62, 916, 118, 968)
    d.text((140, 930), "MYANMAR — Air strike kills 23 civilians at a wedding.",
           font=font(BOLD, 27), fill=(255, 255, 255))

    # ---- footer ----
    d.text((W / 2, 992), "WORLD NEWS  •  4 DECEMBER 2026",
           font=font(BOLD, 20), fill=MUTED, anchor="ma")

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
