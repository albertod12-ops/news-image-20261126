"""Front page for Thursday 26 November 2026.

Renders a 1024x1024 newspaper cover, "globe-at-a-glance" layout:
masthead, big date, kicker, large globe with three numbered pins,
a numbers box, three hero stories with hand-drawn art, five small
stories, a 16-item also-list, a UTC timeline, a date-check box and
a sources footer. All art is drawn with Pillow primitives; all
continents are small hand-typed lon/lat polygons, no GeoJSON.
Only the Python standard library plus Pillow are used.
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 20
CW = W - 2 * MARGIN

SERIF_BOLD = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF_BLACK = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF_REG = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF_SBOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

NAVY = (10, 46, 78)
NAVY2 = (18, 50, 90)
INK = (18, 18, 18)
RED = (178, 34, 24)
DARKRED = (140, 20, 16)
ORANGE = (214, 110, 20)
LIGHTORANGE = (230, 126, 34)
GREEN = (30, 140, 70)
LIGHTBLUE = (70, 130, 180)
PURPLE = (150, 100, 190)
SEA = (23, 94, 140)
SEA_DARK = (16, 74, 112)
LAND = (216, 196, 154)
LAND_LINE = (170, 145, 100)
PAPER = (255, 255, 255)
CREAM = (250, 247, 240)
GREY_BG = (242, 242, 240)
GREY_LINE = (200, 200, 196)
MUTED = (90, 90, 88)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(drw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if drw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(drw, text, fnt, max_w):
    """Shorten text with an ellipsis until it fits max_w."""
    if drw.textlength(text, font=fnt) <= max_w:
        return text
    while len(text) > 4 and drw.textlength(text + "...", font=fnt) > max_w:
        text = text[:-1]
    return text + "..."


def centre(drw, x0, y, x1, text, fnt, fill):
    tw = drw.textlength(text, font=fnt)
    drw.text(((x0 + x1 - tw) / 2, y), text, font=fnt, fill=fill)


def draw_globe(drw, cx, cy, r):
    """Ocean disc, graticule, hand-typed continent blobs, numbered pins."""
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SEA)
    for k in range(-2, 3):
        off = k * r / 3.0
        wdt = int(r * math.sqrt(max(0.0, 1 - (off / r) ** 2)))
        ld.ellipse([cx - wdt, cy - r, cx + wdt, cy + r],
                   outline=(120, 180, 210), width=1)
    for k in range(-2, 3):
        off = k * r / 3.0
        wdt = int(r * math.sqrt(max(0.0, 1 - (off / r) ** 2)))
        ld.line([cx - wdt, cy + off, cx + wdt, cy + off],
                fill=(120, 180, 210), width=1)
    scale = (2 * r) / 160.0

    def pt(lon, lat):
        return (cx + (lon - 55.0) * scale, cy - lat * scale)

    def blob(lonlat):
        ld.polygon([pt(a, b) for a, b in lonlat], fill=LAND,
                   outline=LAND_LINE)

    blob([(-9, 36), (-2, 43), (8, 44), (18, 45), (28, 41), (30, 36),
          (23, 36), (18, 40), (8, 38), (0, 36), (-6, 38)])
    blob([(-17, 15), (-12, 27), (-6, 33), (10, 37), (22, 33), (32, 31),
          (35, 28), (43, 12), (51, 11), (48, 2), (40, -12), (35, -26),
          (27, -33), (19, -35), (15, -27), (12, -18), (9, 4), (-8, 4),
          (-16, 10)])
    blob([(32, 36), (42, 38), (52, 42), (62, 44), (72, 55), (85, 62),
          (100, 60), (115, 55), (130, 52), (140, 44), (135, 36),
          (127, 33), (120, 28), (110, 20), (105, 8), (100, 6), (97, 16),
          (88, 21), (80, 13), (76, 8), (72, 20), (66, 25), (58, 26),
          (50, 29), (42, 36)])
    blob([(113, -22), (124, -14), (132, -12), (142, -11), (146, -19),
          (150, -23), (153, -28), (150, -37), (140, -38), (132, -32),
          (124, -33), (115, -32), (113, -26)])
    blob([(-118, 48), (-105, 48), (-95, 44), (-85, 38), (-76, 35),
          (-75, 30), (-82, 26), (-90, 21), (-97, 16), (-105, 20),
          (-112, 28), (-117, 34), (-122, 42)])
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    base = Image.new("RGB", (W, H), PAPER)
    base.paste(layer, (0, 0), mask)
    return base


def pin(drw, x, y, num):
    drw.ellipse([x - 11, y - 11, x + 11, y + 11], fill=RED,
                outline=(255, 255, 255), width=2)
    t = str(num)
    fnt = font(SANS_BOLD, 13)
    tw = drw.textlength(t, font=fnt)
    drw.text((x - tw / 2, y - 9), t, font=fnt, fill=(255, 255, 255))


def art_gulf(drw, x, y, w, h):
    drw.rectangle([x, y, x + w, y + h], fill=(178, 214, 235))
    drw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(28, 110, 165))
    drw.rectangle([x, y + h * 0.55, x + w, y + h * 0.55 + 3],
                  fill=(255, 255, 255))
    drw.polygon([(x + 30, y + h * 0.62), (x + 210, y + h * 0.62),
                 (x + 195, y + h * 0.82), (x + 45, y + h * 0.82)],
                fill=(40, 40, 44))
    drw.rectangle([x + 120, y + h * 0.42, x + 165, y + h * 0.62],
                  fill=(230, 230, 225))
    drw.rectangle([x + 128, y + h * 0.48, x + 138, y + h * 0.56],
                  fill=(20, 60, 90))
    ex, ey = x + w - 55, y + 22
    for dx, dy, rr, col in [(0, 0, 16, (255, 200, 40)),
                            (-12, 6, 10, (255, 140, 20)),
                            (12, 8, 9, (255, 170, 30)),
                            (0, -10, 8, (255, 220, 90))]:
        drw.ellipse([ex + dx - rr, ey + dy - rr, ex + dx + rr,
                     ey + dy + rr], fill=col)
    drw.text((x + 8, y + 4), "GULF WATERS", font=font(SANS_BOLD, 10),
             fill=(20, 60, 90))


def art_tanker(drw, x, y, w, h):
    drw.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    drw.rectangle([x, y + h * 0.58, x + w, y + h], fill=(110, 110, 112))
    drw.line([x, y + h * 0.58, x + w, y + h * 0.58], fill=(255, 255, 255),
             width=2)
    drw.rounded_rectangle([x + 45, y + h * 0.30, x + 235, y + h * 0.62],
                          radius=14, fill=(200, 200, 198),
                          outline=(90, 90, 90), width=2)
    drw.ellipse([x + 45, y + h * 0.30, x + 75, y + h * 0.62],
                outline=(90, 90, 90), width=2)
    drw.rectangle([x + 235, y + h * 0.38, x + 268, y + h * 0.62],
                  fill=(178, 34, 24))
    for fx, fh, col in [(150, 22, (255, 140, 20)), (185, 28, (255, 90, 10)),
                        (218, 20, (255, 170, 40))]:
        drw.polygon([(x + fx - 12, y + h * 0.32), (x + fx, y + h * 0.32 - fh),
                     (x + fx + 12, y + h * 0.32)], fill=col)
    drw.text((x + 8, y + 4), "RING ROAD, GIZA", font=font(SANS_BOLD, 10),
             fill=(90, 40, 20))


def art_mine(drw, x, y, w, h):
    drw.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    for rx in range(140, w, 26):
        drw.line([x + rx, y + 6, x + rx - 5, y + 22], fill=(90, 140, 180),
                 width=2)
    drw.polygon([(x, y + h), (x + 60, y + h * 0.18), (x + 200, y + h * 0.10),
                 (x + w, y + h * 0.55), (x + w, y + h)],
                fill=(122, 84, 52))
    drw.polygon([(x, y + h), (x + 60, y + h * 0.18), (x + 130, y + h * 0.30),
                 (x + 90, y + h)], fill=(96, 64, 38))
    drw.ellipse([x + 118, y + h * 0.48, x + 182, y + h * 0.92], fill=(12, 12, 12))
    drw.rectangle([x + 118, y + h * 0.70, x + 182, y + h * 0.92],
                  fill=(12, 12, 12))
    drw.rectangle([x, y + h * 0.86, x + w, y + h], fill=(40, 120, 180))
    drw.line([x + 10, y + h * 0.91, x + w - 10, y + h * 0.91],
             fill=(180, 220, 245), width=2)
    drw.text((x + 8, y + 4), "WEST JAVA HILLS", font=font(SANS_BOLD, 10),
             fill=(40, 60, 80))


def mini_art(drw, x, y, w, h, kind):
    if kind == "bars":
        drw.rectangle([x, y, x + w, y + h], fill=(232, 238, 245))
        for i, bh in enumerate([10, 18, 14, 26, 20]):
            bx = x + 14 + i * 32
            drw.rectangle([bx, y + h - 6 - bh, bx + 20, y + h - 6],
                          fill=(178, 34, 24) if i == 3 else NAVY)
    elif kind == "night":
        drw.rectangle([x, y, x + w, y + h], fill=(30, 34, 52))
        for dx, dy in [(30, 12), (70, 8), (120, 14), (155, 9)]:
            drw.ellipse([x + dx, y + dy, x + dx + 5, y + dy + 5],
                        fill=(255, 170, 60))
        drw.rectangle([x + 40, y + h - 14, x + 150, y + h - 6],
                      fill=(70, 74, 96))
    elif kind == "sea":
        drw.rectangle([x, y, x + w, y + h], fill=(178, 214, 235))
        drw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(28, 110, 165))
        drw.rectangle([x + 55, y + h * 0.30, x + 135, y + h * 0.55],
                      fill=(40, 40, 44))
    elif kind == "city":
        drw.rectangle([x, y, x + w, y + h], fill=(220, 220, 216))
        for i, bh in enumerate([16, 24, 18, 28, 20]):
            bx = x + 10 + i * 35
            drw.rectangle([bx, y + h - 4 - bh, bx + 26, y + h - 4],
                          fill=(120, 120, 116))
        drw.ellipse([x + 150, y + 4, x + 168, y + 22], fill=(150, 150, 146))
    else:
        drw.rectangle([x, y, x + w, y + h], fill=(214, 232, 245))
        for cx, col in [(40, (214, 60, 60)), (95, (60, 120, 200)),
                        (150, (240, 180, 40))]:
            drw.ellipse([x + cx - 14, y + 4, x + cx + 14, y + 30], fill=col)
            drw.line([x + cx, y + 30, x + cx - 4, y + h - 4], fill=(90, 90, 90))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    drw = ImageDraw.Draw(img)

    # --- masthead ---
    drw.rectangle([0, 0, W, 42], fill=NAVY)
    centre(drw, 0, 7, W, "THE WORLD IN ONE DAY", font(SERIF_BOLD, 26),
           (255, 255, 255))
    drw.text((MARGIN, 13), "THURSDAY EDITION", font=font(SANS_BOLD, 10),
             fill=(170, 200, 225))
    right = "No. 26  ·  FREE"
    drw.text((W - MARGIN - drw.textlength(right, font=font(SANS_BOLD, 10)), 13),
             right, font=font(SANS_BOLD, 10), fill=(170, 200, 225))

    # --- date title + kicker ---
    centre(drw, 0, 48, W, "Thursday 26 November 2026",
           font(SERIF_BLACK, 52), INK)
    centre(drw, 0, 102, W,
           "Drone kills 2 Italians in Kuwait  ·  Tanker fire kills 31 in Cairo"
           "  ·  Mine flood traps 26 in West Java",
           font(SANS_BOLD, 15), RED)
    drw.line([MARGIN, 124, W - MARGIN, 124], fill=INK, width=2)

    # --- globe ---
    cx, cy, r = 138, 232, 108
    globe = draw_globe(drw, cx, cy, r)
    gmask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(gmask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    img.paste(globe, (0, 0), gmask)
    drw = ImageDraw.Draw(img)
    drw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=3)
    scale = (2 * r) / 160.0

    def gpt(lon, lat):
        return (cx + (lon - 55.0) * scale, cy - lat * scale)

    kx, ky = gpt(48, 29)
    ax, ay = gpt(31, 30)
    bx, by = gpt(107, -6.6)
    pin(drw, kx, ky, 1)
    pin(drw, ax, ay, 2)
    pin(drw, bx, by, 3)
    f_lab = font(SANS_BOLD, 11)
    drw.text((kx + 14, ky - 20), "1 KUWAIT", font=f_lab, fill=DARKRED)
    drw.text((ax - 62, ay + 12), "2 CAIRO", font=f_lab, fill=DARKRED)
    drw.text((bx - 8, by + 14), "3 BOGOR", font=f_lab, fill=DARKRED)

    # --- numbers box ---
    nx, ny, nw, nh = 272, 130, 732, 212
    drw.rectangle([nx, ny, nx + nw, ny + 26], fill=NAVY)
    centre(drw, nx, ny + 5, nx + nw, "THE DAY IN NUMBERS",
           font(SANS_BOLD, 13), (255, 255, 255))
    stats = [
        ("31", "dead in Cairo tanker fire", RED, PAPER),
        ("26", "trapped in West Java mine", LIGHTORANGE, PAPER),
        ("45%", "Russian refining cut", LIGHTBLUE, PAPER),
        ("+4.3%", "US Q3 GDP growth", GREEN, PAPER),
        ("182.7M", "Black Friday shoppers expected", PURPLE, PAPER),
        ("6", "days over 2°C — a first", (255, 255, 255), (18, 50, 90)),
    ]
    cell_w, cell_h = nw // 3, (nh - 26) // 2
    for i, (num, label, col, bg) in enumerate(stats):
        gx = nx + (i % 3) * cell_w
        gy = ny + 26 + (i // 3) * cell_h
        drw.rectangle([gx, gy, gx + cell_w - 1, gy + cell_h - 1], fill=bg,
                      outline=GREY_LINE)
        centre(drw, gx, gy + 12, gx + cell_w, num, font(SERIF_BLACK, 34), col)
        lab_col = (255, 255, 255) if bg != PAPER else INK
        for li, line in enumerate(wrap(drw, label, font(SANS, 11), cell_w - 20)):
            centre(drw, gx, gy + 56 + li * 14, gx + cell_w, line,
                   font(SANS, 11), lab_col)

    # --- region bar ---
    regions = [("EUROPE", 7, (46, 94, 140)), ("MIDDLE EAST", 5, (139, 30, 30)),
               ("AFRICA", 2, (183, 121, 31)), ("ASIA-PACIFIC", 6, (46, 125, 91)),
               ("AMERICAS", 7, (91, 74, 138)), ("OCEANIA", 1, (31, 122, 140)),
               ("WORLD", 1, (85, 85, 85))]
    rw = (CW - 6 * 4) // 7
    for i, (name, count, col) in enumerate(regions):
        rx = MARGIN + i * (rw + 4)
        drw.rectangle([rx, 350, rx + rw, 370], fill=col)
        centre(drw, rx, 355, rx + rw, f"{name} {count}",
               font(SANS_BOLD, 11), (255, 255, 255))

    # --- heroes ---
    heroes = [
        ("1 · KUWAIT — MIDDLE EAST", (139, 30, 30),
         "Iran drone kills 2 Italians in Kuwait",
         "Two Rheinmetall technicians dead; Italy blames Iran, Tehran denies it.",
         "REUTERS", art_gulf),
        ("2 · CAIRO — AFRICA", (31, 78, 121),
         "Tanker fire kills 31 on Cairo ring road",
         "Fuel truck overturns and explodes in Giza; 27 vehicles burn, driver held.",
         "AP · REUTERS", art_tanker),
        ("3 · BOGOR — ASIA", (91, 58, 30),
         "Mine flood traps 26 in West Java",
         "Illegal gold mine floods after torrential rain; 13 dead, 13 missing 100m down.",
         "REUTERS · AP", art_mine),
    ]
    hy = 378
    col_w = 320
    for i, (place, pcol, head, deck, src, art) in enumerate(heroes):
        hx = MARGIN + i * (col_w + 12)
        drw.rectangle([hx, hy, hx + col_w, hy + 22], fill=pcol)
        drw.text((hx + 8, hy + 4), place, font=font(SANS_BOLD, 12),
                 fill=(255, 255, 255))
        lines = wrap(drw, head, font(SERIF_BOLD, 17), col_w - 4)
        for li, line in enumerate(lines[:2]):
            drw.text((hx + 2, hy + 26 + li * 20), line,
                     font=font(SERIF_BOLD, 17), fill=INK)
        art(drw, hx, hy + 68, col_w, 84)
        dlines = wrap(drw, deck, font(SANS, 12), col_w - 4)
        for li, line in enumerate(dlines[:2]):
            drw.text((hx + 2, hy + 156 + li * 15), line, font=font(SANS, 12),
                     fill=(40, 40, 40))
        drw.rounded_rectangle([hx, hy + 190, hx + 92, hy + 208], radius=9,
                              fill=GREEN)
        drw.text((hx + 10, hy + 192), "● REPORTED", font=font(SANS_BOLD, 10),
                 fill=(255, 255, 255))
        sw = drw.textlength(src, font=font(SANS_BOLD, 10))
        drw.text((hx + col_w - sw, hy + 192), src, font=font(SANS_BOLD, 10),
                 fill=MUTED)
    drw.line([MARGIN, 594, W - MARGIN, 594], fill=GREY_LINE, width=1)

    # --- smalls ---
    centre(drw, 0, 600, W, "—  MORE OF THE DAY  —", font(SANS_BOLD, 11), MUTED)
    smalls = [
        ("WASHINGTON", "Trump unveils tariffs on 14 economies",
         "China 20%, India 25%, Vietnam 35%; Jan. 25 hearing.",
         "REUTERS · REPORTED", "bars"),
        ("KYIV", "Russian missiles hit Kyiv mall, 7 hurt",
         "113 drones overnight; grain ships hit near Odesa; 2 killed.",
         "AP · REUTERS · REPORTED", "night"),
        ("STRAIT OF HORMUZ", "Supertanker 'hit by mine' off Khasab",
         "IRGC claims 2m-barrel tanker hit; blast off Dubai; unconfirmed.",
         "REUTERS · CLAIM", "sea"),
        ("GAZA", "Israeli strikes kill 9 in Gaza",
         "Third straight night of attacks despite the year-old ceasefire.",
         "AP · REPORTED", "city"),
        ("NEW YORK", "Macy's parade put off, 100-year first",
         "Storm delays parade to Saturday; 800,000 lose power.",
         "AP · REUTERS · REPORTED", "parade"),
    ]
    sw_, gap = 188, 11
    for i, (place, head, deck, meta, kind) in enumerate(smalls):
        sx = MARGIN + i * (sw_ + gap)
        mini_art(drw, sx, 618, sw_, 34, kind)
        drw.text((sx, 656), place, font=font(SANS_BOLD, 10), fill=RED)
        hlines = wrap(drw, head, font(SERIF_BOLD, 13), sw_)
        for li, line in enumerate(hlines[:2]):
            drw.text((sx, 670 + li * 16), line, font=font(SERIF_BOLD, 13),
                     fill=INK)
        dlines = wrap(drw, deck, font(SANS, 11), sw_)
        for li, line in enumerate(dlines[:2]):
            drw.text((sx, 704 + li * 13), line, font=font(SANS, 11),
                     fill=(60, 60, 60))
        drw.text((sx, 732), fit(drw, meta, font(SANS_BOLD, 9), sw_),
                 font=font(SANS_BOLD, 9), fill=MUTED)

    # --- also list ---
    ay = 748
    drw.rectangle([MARGIN, ay, W - MARGIN, ay + 20], fill=NAVY)
    drw.text((MARGIN + 8, ay + 4), "ALSO ON 26 NOVEMBER",
             font=font(SANS_BOLD, 12), fill=(255, 255, 255))
    rt = "16 MORE STORIES"
    drw.text((W - MARGIN - 8 - drw.textlength(rt, font=font(SANS_BOLD, 12)),
              ay + 4), rt, font=font(SANS_BOLD, 12), fill=(200, 220, 240))
    also = [
        ("Seoul", "Stocks slide", "Kospi leads Asia lower on tariff fears", "REUTERS"),
        ("Riyadh", "Houthi refinery claim", "Coalition says 4 drones destroyed", "CNN"),
        ("Moscow", "Putin vows retaliation", "Refining cut 45% since late October", "REUTERS"),
        ("Madrid", "Spain votes on Sunday", "PP leads; Vox may enter government", "REUTERS"),
        ("Berlin", "2 held over plot", "Raids in Cologne and Heidelberg", "AP"),
        ("London", "UK migration 77,000", "Lowest since 1997, ONS says", "BBC"),
        ("New York", "Rent freeze upheld", "Court backs New York mayor", "REUTERS"),
        ("Beijing", "China slams tariffs", "Japan protests 15% rate", "REUTERS"),
        ("Dhaka", "Brands shift $254m", "Orders move to India amid unrest", "REUTERS"),
        ("Sydney", "Sinner out of Open", "Knee injury rules him out of April", "BBC"),
        ("Kinshasa", "Ebola fight hampered", "12,021 cases; Uganda envoy summoned", "AP"),
        ("Baghdad", "Crossings shut", "Two crossings with Syria and Iran closed", "REUTERS"),
        ("Warsaw", "EU delays Ukraine call", "€45bn loan on the table", "AP"),
        ("Yangon", "Myanmar rejects ruling", "Rohingya genocide case rejected", "BBC"),
        ("Buenos Aires", "Recession hits", "Technical recession despite Milei reforms", "AP"),
        ("Los Angeles", "9m waves batter", "Pacifica pier damaged", "AP"),
    ]
    col2_w = (CW - 12) // 2
    f_also = font(SANS, 11)
    for i, (city, title, sub, src) in enumerate(also):
        r = i // 2
        c = i % 2
        rx = MARGIN + c * (col2_w + 12)
        ry = ay + 20 + r * 18
        if r % 2 == 0:
            drw.rectangle([rx, ry, rx + col2_w, ry + 18], fill=GREY_BG)
        line = f"{city}: {title} — {sub} · {src}"
        drw.text((rx + 6, ry + 3), fit(drw, line, f_also, col2_w - 12),
                 font=f_also, fill=INK)
    also_end = ay + 20 + 8 * 18

    # --- timeline ---
    ty = also_end + 6
    drw.rectangle([MARGIN, ty, W - MARGIN, ty + 24], fill=(26, 26, 46))
    tl = ("TIMELINE UTC  03:00 Drone kills 2, Kuwait  ·  06:30 Cairo fire"
          " kills 31  ·  09:00 Trump tariffs  ·  12:00 Mine traps 26  ·  15:00"
          " Macy's parade off  ·  18:30 US GDP 4.3%")
    centre(drw, MARGIN, ty + 5, W - MARGIN,
           fit(drw, tl, font(SANS, 11), CW - 8), font(SANS, 11),
           (255, 255, 255))

    # --- date check ---
    dy = ty + 30
    drw.rectangle([MARGIN, dy, W - MARGIN, dy + 42], outline=RED, width=2)
    dc = ("DATE CHECK — Every story here happened or was first reported on"
          " Thursday 26 November 2026 (UTC). Left out because they happened"
          " on an earlier day: COP31 collapse — Sun 22 Nov · Gaza ceasefire,"
          " a year old — Oct 2025 · Shenzhou-24 crew — Mon 23 Nov · Nepal PM"
          " visit — 22–23 Nov. Not yet confirmed: IRGC mine claim · Houthi"
          " Ras Tanura hit · Kyiv drone count.")
    for li, line in enumerate(wrap(drw, dc, font(SANS, 10), CW - 16)[:4]):
        drw.text((MARGIN + 8, dy + 3 + li * 11), line, font=font(SANS, 10),
                 fill=(60, 20, 20))

    # --- footer ---
    fy = dy + 48
    centre(drw, 0, fy, W,
           "Sources: Reuters · AP · AFP · BBC · CNN · FT · ONS · NRF ·"
           " Copernicus · Corrections: none", font(SANS_BOLD, 10), INK)
    hs = ("HOW SURE: REPORTED = carried by the day's wires or officials ·"
          " CLAIM = one side's account, labelled as such · ONGOING = still"
          " unfolding · Scenes are drawn illustrations, not photographs.")
    centre(drw, 0, fy + 15, W, fit(drw, hs, font(SANS, 9), CW),
           font(SANS, 9), MUTED)
    return img


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "entry.png"
    img = render()
    img.save(out)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
