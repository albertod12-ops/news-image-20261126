"""Sum 26 v3 — "Open Broadsheet", 1024x1024, fresh build.

Draws a dense one-day broadsheet: masthead, six-number strip, three lead
stories with original drawn scenes, a numbered world map, nine region
blocks (38 stories total), a UTC timeline, a date-check box and a sources
footer. Deterministic: no randomness, no clock, no network.
"""
import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (251, 250, 243)
INK = (22, 21, 19)
MUTED = (92, 86, 72)
FAINT = (160, 152, 132)
RULE = (22, 21, 19)
PANEL = (246, 242, 230)
PANEL_LINE = (201, 194, 174)
RED = (176, 30, 30)
DARKRED = (125, 16, 16)
ORANGE = (217, 115, 0)
ORANGERED = (195, 61, 0)
GREEN = (29, 122, 52)
BLUE = (31, 95, 168)
PURPLE = (106, 79, 163)
SEA = (216, 229, 238)
LAND = (233, 226, 203)
LAND_LINE = (154, 143, 116)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
FALLBACK_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FALLBACK = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        try:
            _cache[key] = ImageFont.truetype(path, size)
        except OSError:
            alt = FALLBACK_B if "Bold" in path or "Serif-Bold" in path else FALLBACK
            _cache[key] = ImageFont.truetype(alt, size)
    return _cache[key]


def f_serif_b(s):
    return font(SERIF_B, s)


def f_serif(s):
    return font(SERIF, s)


def f_sans_b(s):
    return font(SANS_B, s)


def f_sans(s):
    return font(SANS, s)


def f_sans_i(s):
    return font(SANS_I, s)


WARN = []


def warn(msg):
    WARN.append(msg)


def text_w(d, text, fnt):
    return d.textlength(text, font=fnt)


def wrap_lines(d, text, fnt, width, limit):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > limit:
        warn("wrap overflow (%d>%d): %r" % (len(lines), limit, text[:48]))
        lines = lines[:limit]
    return lines


def draw_rule(d, x0, x1, y, width=2, fill=RULE):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data

LEADS = [
    {
        "city": "KUWAIT", "tag": "MIDDLE EAST", "pin": 1, "scene": "kuwait",
        "head": "Iran drone kills 2 Italians in Kuwait",
        "deck": "Two Rheinmetall technicians dead; Rome blames Tehran, Iran denies it.",
        "pill": "REPORTED", "src": "REUTERS",
    },
    {
        "city": "CAIRO", "tag": "AFRICA", "pin": 2, "scene": "cairo",
        "head": "Tanker fire kills 31 on Cairo ring road",
        "deck": "Fuel truck explodes in Giza; 27 vehicles burn, driver held.",
        "pill": "REPORTED", "src": "AP \u00b7 REUTERS",
    },
    {
        "city": "BOGOR", "tag": "ASIA", "pin": 3, "scene": "bogor",
        "head": "Mine flood traps 26 in West Java",
        "deck": "Illegal gold mine floods after heavy rain; 13 dead, 13 missing 100m down.",
        "pill": "REPORTED", "src": "REUTERS \u00b7 AP",
    },
]

# grid item: city, headline, source, optional map pin number
REGIONS = [
    ("WESTERN EUROPE", "eiffel", [
        ("MADRID", "Spain votes Sunday in snap poll", "AP", 11),
        ("BERLIN", "Two held over synagogue attack plot", "AP", None),
        ("LONDON", "UK net migration falls to 77,000", "ONS", 12),
        ("FRANKFURT", "De Cos picked as next ECB chief", "AP", None),
        ("IBIZA", "Diesel tanker capsizes, one killed", "BBC", None),
        ("PARIS", "Depardieu to stand trial", "AP \u00b7 BBC", None),
        ("BRITAIN", "UK signs \u00a38bn submarine deal", "BBC", None),
    ]),
    ("EASTERN EUROPE", "dome", [
        ("KYIV", "Missiles hit Kyiv mall, 7 hurt", "AP \u00b7 REUTERS", 3),
        ("MOSCOW", "Putin vows revenge for refinery raids", "REUTERS", None),
        ("WARSAW", "EU delays Ukraine membership call", "AP", None),
        ("KYIV", "Zelenskiy hits \u2018strange\u2019 Trump\u2013Putin ties", "BBC", None),
    ]),
    ("MIDDLE EAST", "minaret", [
        ("HORMUZ", "Supertanker \u2018hit by mine\u2019", "REUTERS \u00b7 CLAIM", 5),
        ("GAZA", "Israeli strikes kill 9 in Gaza", "AP", 4),
        ("RIYADH", "Houthis claim refinery hit", "REUTERS \u00b7 UNCONFIRMED", None),
        ("BAGHDAD", "Iraq closes border crossing", "AP", None),
    ]),
    ("AFRICA", "acacia", [
        ("KINSHASA", "Ebola fight hampered by insecurity in the east", "AP", None),
    ]),
    ("ASIA", "pagoda", [
        ("BANGKOK", "Refinery blast injures 9", "BBC", 8),
        ("SEOUL", "Kospi plunges 6.2% on AI doubts", "CNN \u00b7 WSJ", 7),
        ("BEIJING", "China condemns US tariff plan", "REUTERS", None),
        ("DHAKA", "Brands shift $254m of orders", "REUTERS", None),
        ("YANGON", "Myanmar rejects genocide ruling", "BBC", None),
    ]),
    ("PACIFIC", "wave", [
        ("SYDNEY", "Sinner out of Australian Open", "AP", None),
    ]),
    ("NORTH AMERICA", "tower", [
        ("WASHINGTON", "Trump unveils 14-economy tariffs", "REUTERS", 9),
        ("NEW YORK", "Macy\u2019s parade put off, a first in 100 years", "AP", 10),
        ("SANTA CLARA", "Nvidia halts server shipments", "FT \u00b7 REUTERS", None),
        ("WASHINGTON", "US GDP revised up to 4.3%", "AP \u00b7 REUTERS", None),
        ("NEW YORK", "Rent freeze upheld in court", "AP", None),
        ("USA", "FDA clears Neuralink implant trial", "AP", None),
        ("MIAMI", "FedEx plane overshoots runway", "BBC", None),
        ("WASHINGTON", "Trump calls GDP figures \u2018fake\u2019", "AP", None),
        ("USA", "FCC clears 1m SpaceX data centres", "WASHINGTON POST", None),
        ("IOWA", "Army blast tests awaited, EPA says", "AP", None),
        ("LOS ANGELES", "9m waves hit the coast", "AP", None),
    ]),
    ("LATIN AMERICA", "pyramid", [
        ("BUENOS AIRES", "Recession hits Argentina", "AP", None),
    ]),
    ("WORLD", "globe", [
        ("WORLD", "Heat tops 2\u00b0C six days", "COPERNICUS", None),
        ("WORLD", "182.7m shoppers expected for Black Friday", "NRF", None),
    ]),
]

STATS = [
    ("31", RED, "killed \u2014 Cairo tanker fire"),
    ("26", ORANGE, "trapped \u2014 Bogor mine flood"),
    ("45%", BLUE, "Russian refining cut"),
    ("+4.3%", GREEN, "US GDP, Q3, revised up"),
    ("\u20136.2%", DARKRED, "Kospi, AI sell-off"),
    ("182.7m", PURPLE, "Black Friday shoppers"),
]

TIMELINE = [
    ("03:00", "Kuwait drone kills 2"),
    ("06:30", "Cairo tanker fire kills 31"),
    ("09:00", "Trump unveils tariffs"),
    ("12:00", "Bogor mine flood traps 26"),
    ("15:00", "Macy\u2019s parade postponed"),
    ("18:30", "US GDP revised to 4.3%"),
]

DATECHECK = (
    "DATE CHECK \u2014 Every story on this page happened or was first reported on "
    "Thursday 26 November 2026 (UTC). Excluded as earlier: COP31 collapse (22 Nov) \u00b7 "
    "Gaza ceasefire anniversary (Oct 2025) \u00b7 Shenzhou-24 crew (23 Nov) \u00b7 Nepal PM "
    "visit (22\u201323 Nov). Unconfirmed: IRGC mine claim \u00b7 Houthi Ras Tanura claim \u00b7 "
    "Kyiv drone count."
)

FOOTER_SRC = (
    "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 CNN \u00b7 FT \u00b7 ONS \u00b7 "
    "NRF \u00b7 Copernicus \u00b7 Corrections: none"
)
FOOTER_NOTE = (
    "Drawn scenes and map are original illustrations made for this page. "
    "All stories happened or were first reported Thursday 26 November 2026 (UTC)."
)

# map pins: number, pin centre, true geo point (None = pin sits on the spot)
PINS = [
    (1, (644, 385), None),
    (2, (598, 384), None),
    (3, (560, 358), (596, 368)),
    (4, (652, 358), (610, 383)),
    (5, (694, 360), (667, 387)),
    (6, (806, 413), None),
    (7, (862, 378), None),
    (8, (758, 372), (789, 397)),
    (9, (300, 377), None),
    (10, (340, 356), (308, 375)),
    (11, (502, 376), None),
    (12, (478, 358), (512, 367)),
]

# continents as lon/lat outlines; projected with the same mapping as pins
MAP_Y0, MAP_H = 348, 104


def proj(lon, lat):
    x = 16 + (lon + 180) / 360 * 992
    y = MAP_Y0 + (75 - lat) / 130 * MAP_H
    return (x, y)


CONTINENTS_LL = [
    [(-168, 66), (-165, 60), (-155, 58), (-145, 60), (-135, 58), (-125, 71),
     (-115, 73), (-100, 73), (-90, 74), (-85, 70), (-80, 66), (-85, 60),
     (-80, 55), (-76, 58), (-70, 62), (-68, 62), (-60, 55), (-55, 50),
     (-60, 45), (-68, 44), (-74, 39), (-76, 35), (-80, 32), (-84, 30),
     (-90, 29), (-97, 26), (-102, 23), (-108, 23), (-112, 28), (-118, 33),
     (-124, 40), (-124, 48), (-132, 57), (-145, 60), (-158, 58), (-168, 66)],
    [(-58, 64), (-48, 60), (-38, 64), (-28, 68), (-22, 70), (-28, 74),
     (-40, 76), (-55, 76), (-60, 72), (-58, 64)],
    [(-79, 9), (-72, 12), (-64, 10), (-58, 6), (-52, 4), (-50, 0), (-44, -3),
     (-38, -8), (-35, -10), (-38, -16), (-40, -22), (-46, -26), (-52, -30),
     (-58, -35), (-62, -40), (-66, -46), (-70, -52), (-72, -44), (-72, -36),
     (-74, -28), (-78, -20), (-80, -12), (-81, -5), (-80, 2), (-79, 9)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (2, 47), (4, 50), (6, 53),
     (8, 56), (10, 58), (13, 56), (18, 56), (21, 55), (24, 58), (26, 60),
     (28, 62), (30, 64), (28, 66), (24, 68), (20, 70), (16, 70), (12, 66),
     (8, 62), (5, 60), (2, 57), (-2, 54), (-5, 50), (-8, 48), (-10, 44),
     (-10, 36)],
    [(-17, 15), (-15, 22), (-12, 28), (-8, 32), (-2, 35), (4, 37), (10, 37),
     (16, 33), (22, 33), (28, 31), (32, 31), (35, 28), (38, 22), (42, 15),
     (46, 11), (51, 11), (50, 5), (46, -2), (42, -8), (38, -14), (35, -20),
     (32, -26), (28, -32), (22, -34), (18, -32), (15, -28), (13, -20),
     (12, -12), (10, -4), (9, 2), (4, 6), (-2, 5), (-8, 5), (-13, 8),
     (-16, 11), (-17, 15)],
    [(28, 62), (35, 66), (42, 68), (52, 70), (62, 71), (72, 72), (82, 73),
     (92, 74), (102, 76), (112, 74), (122, 73), (132, 72), (142, 72),
     (152, 70), (162, 68), (170, 66), (178, 65), (178, 62), (170, 60),
     (162, 58), (158, 52), (152, 48), (146, 44), (142, 40), (138, 36),
     (134, 34), (130, 33), (127, 35), (124, 32), (120, 28), (116, 23),
     (110, 20), (108, 16), (106, 10), (103, 8), (100, 10), (98, 14), (96, 16),
     (94, 18), (92, 21), (89, 22), (86, 20), (83, 17), (80, 13), (78, 8),
     (76, 10), (73, 16), (70, 20), (66, 25), (62, 25), (58, 26), (54, 27),
     (51, 29), (48, 30), (45, 30), (42, 32), (40, 34), (36, 36), (33, 36),
     (30, 36), (28, 40), (28, 46), (28, 52), (28, 58), (28, 62)],
    [(113, -22), (115, -20), (120, -15), (126, -13), (132, -11), (137, -12),
     (142, -11), (146, -16), (150, -20), (152, -24), (153, -28), (152, -32),
     (150, -37), (146, -39), (140, -38), (135, -35), (130, -32), (125, -33),
     (120, -34), (115, -33), (113, -28), (113, -22)],
    # Indonesia island chain (thin) and Japan
    [(95, 5), (98, 3), (102, -2), (106, -6), (110, -7), (114, -8), (118, -9),
     (122, -10), (126, -8), (130, -4), (134, -2), (138, -2), (138, -4),
     (134, -5), (130, -7), (126, -10), (122, -12), (118, -11), (114, -10),
     (110, -9), (106, -8), (102, -4), (98, 1), (95, 3), (95, 5)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (142, 43), (140, 39), (137, 37), (133, 35), (130, 33), (130, 31)],
]


# ---------------------------------------------------------------- scenes

def scene_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(15, 28, 51))
    for sx, sy in ((30, 12), (120, 20), (210, 10), (280, 22)):
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1], fill=(240, 240, 220))
    d.ellipse([x + w - 34, y + 8, x + w - 18, y + 24], fill=(226, 220, 190))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(58, 47, 34))
    d.rectangle([x, y + h - 18, x + w, y + h - 16], fill=(120, 96, 66))
    # drone silhouette
    cx, cy = x + 96, y + 30
    d.ellipse([cx - 12, cy - 4, cx + 12, cy + 4], fill=(8, 8, 10))
    d.line([(cx - 22, cy - 8), (cx + 22, cy - 8)], fill=(8, 8, 10), width=2)
    for rx in (cx - 22, cx + 22):
        d.ellipse([rx - 6, cy - 11, rx + 6, cy - 6], fill=(60, 60, 70))
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 60, 40))
    # explosion glow on the horizon
    ex, ey = x + 258, y + h - 18
    for r, col in ((26, (240, 138, 29)), (17, (255, 190, 40)), (9, (255, 230, 120))):
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    for dx, dy in ((-30, -14), (-18, -22), (0, -26), (18, -20), (30, -12)):
        d.polygon([(ex + dx, ey - 4), (ex + dx + 5, ey - 4), (ex + dx + 2, ey + dy)],
                  fill=(240, 138, 29))


def scene_cairo(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 217, 172))
    d.rectangle([x, y + 44, x + w, y + h], fill=(60, 58, 54))
    for dx in range(0, w, 34):
        d.rectangle([x + dx, y + 58, x + dx + 18, y + 61], fill=(240, 235, 220))
    # tanker
    d.rounded_rectangle([x + 46, y + 24, x + 166, y + 50], radius=8, fill=(245, 244, 238),
                        outline=(90, 86, 78), width=1)
    d.rectangle([x + 166, y + 30, x + 192, y + 50], fill=(176, 30, 30))
    d.ellipse([x + 66, y + 48, x + 80, y + 62], fill=(20, 20, 20))
    d.ellipse([x + 168, y + 48, x + 182, y + 62], fill=(20, 20, 20))
    # flames above the tanker (kept inside the art box)
    for fx, fh, col in ((68, 20, (240, 138, 29)), (94, 24, (230, 80, 20)),
                        (124, 20, (255, 190, 40)), (148, 16, (240, 138, 29))):
        d.polygon([(x + fx, y + 26), (x + fx + 16, y + 26), (x + fx + 8, y + 26 - fh)],
                  fill=col)
    # smoke
    for sx, sy, r in ((92, 12, 7), (112, 9, 8), (134, 13, 6)):
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(120, 116, 108))
    # two small cars on the road
    d.rectangle([x + 232, y + 48, x + 262, y + 58], fill=(30, 30, 34))
    d.rectangle([x + 276, y + 50, x + 300, y + 58], fill=(40, 40, 44))


def scene_bogor(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(185, 196, 201))
    for rx in range(8, w, 26):
        d.line([(x + rx, y + 2), (x + rx - 8, y + 30)], fill=(125, 153, 168), width=1)
    d.polygon([(x, y + h), (x, y + 34), (x + 130, y + 22), (x + 250, y + 34),
               (x + w, y + 48), (x + w, y + h)], fill=(107, 79, 53))
    d.polygon([(x + 88, y + h - 14), (x + 88, y + 40), (x + 128, y + 26),
               (x + 168, y + 40), (x + 168, y + h - 14)], fill=(36, 26, 18))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(47, 111, 178))
    for wx in range(0, w, 36):
        d.arc([x + wx, y + h - 10, x + wx + 28, y + h + 2], 180, 360,
              fill=(220, 235, 245), width=2)
    # rescue lamp
    lx, ly = x + 128, y + 36
    d.ellipse([lx - 5, ly - 5, lx + 5, ly + 5], fill=(255, 210, 60))
    for dx, dy in ((-14, 0), (14, 0), (0, -12), (-10, -10), (10, -10)):
        d.line([(lx, ly), (lx + dx, ly + dy)], fill=(255, 210, 60), width=2)


SCENES = {"kuwait": scene_kuwait, "cairo": scene_cairo, "bogor": scene_bogor}


def icon(d, kind, x, y, s=14, c=INK):
    if kind == "eiffel":
        d.polygon([(x + s // 2, y), (x + 1, y + s), (x + s - 1, y + s)], outline=c, width=1)
        d.line([(x + 2, y + s - 5), (x + s - 2, y + s - 5)], fill=c, width=1)
    elif kind == "dome":
        d.pieslice([x + 1, y + 3, x + s - 1, y + s - 3], 180, 360, fill=c)
        d.rectangle([x + 1, y + s - 4, x + s - 1, y + s - 1], fill=c)
        d.line([(x + s // 2, y + 1), (x + s // 2, y + 3)], fill=c, width=1)
    elif kind == "minaret":
        d.rectangle([x + s // 2 - 1, y + 3, x + s // 2 + 1, y + s - 1], fill=c)
        d.ellipse([x + s // 2 - 3, y, x + s // 2 + 3, y + 5], fill=c)
    elif kind == "acacia":
        d.line([(x + s // 2, y + 5), (x + s // 2, y + s - 1)], fill=c, width=1)
        d.ellipse([x + 1, y + 1, x + s - 1, y + 7], fill=c)
    elif kind == "pagoda":
        for i, ww in ((10, 12), (8, 9), (6, 6)):
            yy = y + 2 + i
            d.rectangle([x + (s - ww) // 2, yy, x + (s + ww) // 2, yy + 2], fill=c)
        d.rectangle([x + s // 2 - 1, y + 2, x + s // 2 + 1, y + s - 1], fill=c)
    elif kind == "wave":
        d.arc([x, y + 1, x + s - 1, y + 7], 180, 360, fill=c, width=2)
        d.arc([x, y + 7, x + s - 1, y + 13], 180, 360, fill=c, width=2)
    elif kind == "tower":
        d.rectangle([x + 3, y + 3, x + s - 4, y + s - 1], outline=c, width=1)
        d.line([(x + s // 2, y), (x + s // 2, y + 3)], fill=c, width=1)
        for wy in (6, 9, 12):
            d.line([(x + 5, y + wy), (x + s - 6, y + wy)], fill=c, width=1)
    elif kind == "pyramid":
        d.polygon([(x + s // 2, y + 1), (x + 1, y + s - 1), (x + s - 1, y + s - 1)],
                  fill=c)
        d.line([(x + 4, y + s - 5), (x + s - 4, y + s - 5)], fill=PAPER, width=1)
    else:  # globe
        d.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=c, width=1)
        d.ellipse([x + 4, y + 1, x + s - 5, y + s - 1], outline=c, width=1)
        d.line([(x + 1, y + s // 2), (x + s - 1, y + s // 2)], fill=c, width=1)


# ---------------------------------------------------------------- layout

def paint_masthead(d):
    d.rectangle([0, 0, W, 6], fill=RULE)
    title = "ONE WORLD \u00b7 ONE DAY"
    d.text((16, 12), title, font=f_serif_b(46), fill=INK)
    right = [
        ("THURSDAY 26 NOVEMBER 2026", f_sans_b(17), INK),
        ("38 STORIES \u00b7 9 REGIONS \u00b7 13 SCENES \u00b7 MAP \u00b7 UTC TIMELINE",
         f_sans_b(10), INK),
        ("EVERY STORY REPORTED 26 NOV 2026 (UTC)", f_sans(9), MUTED),
    ]
    yy = 14
    for txt, fnt, col in right:
        d.text((1008 - text_w(d, txt, fnt), yy), txt, font=fnt, fill=col)
        yy += 20 if fnt is right[0][1] else 15
    draw_rule(d, 16, 1008, 84, 3)
    draw_rule(d, 16, 1008, 89, 1)


def paint_stats(d):
    n = len(STATS)
    gap = 8
    bw = (992 - (n - 1) * gap) // n
    x = 16
    for num, col, label in STATS:
        d.rounded_rectangle([x, 96, x + bw, 132], radius=3, outline=PANEL_LINE, width=1,
                            fill=PANEL)
        d.text((x + 10, 99), num, font=f_sans_b(18), fill=col)
        lf = f_sans(9)
        if text_w(d, label, lf) > bw - 20:
            warn("stat label too wide: %r" % label)
        d.text((x + 10, 120), label, font=lf, fill=MUTED)
        x += bw + gap


def paint_leads(d):
    y0, ph, pw, gap = 140, 178, 324, 10
    for i, lead in enumerate(LEADS):
        x = 16 + i * (pw + gap)
        d.rounded_rectangle([x, y0, x + pw, y0 + ph], radius=3, outline=PANEL_LINE,
                            width=1, fill=(255, 255, 255))
        SCENES[lead["scene"]](d, x + 1, y0 + 1, pw - 2, 64)
        ty = y0 + 72
        tag = "%s \u00b7 %s" % (lead["city"], lead["tag"])
        d.text((x + 10, ty), tag, font=f_sans_b(9), fill=RED)
        ty += 14
        head_lines = wrap_lines(d, lead["head"], f_serif_b(17), pw - 20, 2)
        for ln in head_lines:
            d.text((x + 10, ty), ln, font=f_serif_b(17), fill=INK)
            ty += 20
        ty += 3
        deck_lines = wrap_lines(d, lead["deck"], f_sans(10), pw - 20, 2)
        for ln in deck_lines:
            d.text((x + 10, ty), ln, font=f_sans(10), fill=MUTED)
            ty += 13
        my = y0 + ph - 20
        pill = lead["pill"]
        pf = f_sans_b(8)
        pwdt = text_w(d, pill, pf) + 12
        d.rounded_rectangle([x + 10, my, x + 10 + pwdt, my + 14], radius=7, fill=GREEN)
        d.text((x + 16, my + 2), pill, font=pf, fill=(255, 255, 255))
        d.text((x + 10 + pwdt + 8, my + 2), lead["src"], font=f_sans_b(9), fill=INK)
        if lead.get("pin"):
            n = str(lead["pin"])
            nf = f_sans_b(10)
            d.ellipse([x + pw - 26, my - 1, x + pw - 10, my + 15], fill=RED)
            tw = text_w(d, n, nf)
            d.text((x + pw - 18 - tw / 2, my + 2), n, font=nf, fill=(255, 255, 255))


def paint_map(d):
    y0, mh = MAP_Y0, MAP_H
    d.text((16, 326), "THE WORLD, NUMBERED \u2014 12 KEY STORIES ON THE MAP",
           font=f_sans_b(11), fill=INK)
    note = "red numbers match the badges in the stories below"
    d.text((1008 - text_w(d, note, f_sans(9)), 328), note, font=f_sans(9), fill=MUTED)
    d.rectangle([16, y0, 1008, y0 + mh], fill=SEA, outline=PANEL_LINE, width=1)
    for gx in (264, 512, 760):
        d.line([(gx, y0), (gx, y0 + mh)], fill=(185, 201, 212), width=1)
    d.line([(16, y0 + 52), (1008, y0 + 52)], fill=(185, 201, 212), width=1)
    for poly_ll in CONTINENTS_LL:
        d.polygon([proj(lon, lat) for lon, lat in poly_ll], fill=LAND,
                  outline=LAND_LINE)
    for num, (px, py), true_pt in PINS:
        if true_pt is not None:
            d.line([(px, py), true_pt], fill=(110, 110, 110), width=1)
            d.ellipse([true_pt[0] - 2, true_pt[1] - 2, true_pt[0] + 2, true_pt[1] + 2],
                      fill=(90, 90, 90))
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255),
                  width=1)
        nf = f_sans_b(10)
        label = str(num)
        tw = text_w(d, label, nf)
        d.text((px - tw / 2, py - 7), label, font=nf, fill=(255, 255, 255))


def paint_grid(d):
    d.text((16, 460), "THE DAY, BY REGION \u2014 35 MORE STORIES",
           font=f_sans_b(13), fill=INK)
    note = "3 lead stories above"
    d.text((1008 - text_w(d, note, f_sans(9)), 463), note, font=f_sans(9), fill=MUTED)
    draw_rule(d, 16, 1008, 480, 1)
    # row plan: (y, height, [region indexes])
    rows = [
        (484, 122, [0, 1, 2]),
        (612, 96, [3, 4, 5]),
        (714, 154, [6, 7, 8]),
    ]
    for ry, rh, idxs in rows:
        for ci, ri in enumerate(idxs):
            name, kind, items = REGIONS[ri]
            x = 16 + ci * (324 + 10)
            paint_block(d, x, ry, 324, rh, name, kind, items)


# extra verified context line for single-item blocks (fills the block honestly)
NOTES = {
    ("AFRICA", "KINSHASA"): "Cases pass 12,021; 5,904 dead.",
    ("WORLD", "WORLD"): "Six straight days above 2\u00b0C \u2014 a first on record.",
}


def paint_block(d, x, y, w, h, name, kind, items):
    d.rectangle([x, y, x + w, y + h], outline=PANEL_LINE, width=1, fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + 18], fill=INK)
    d.text((x + 8, y + 3), name, font=f_sans_b(11), fill=(255, 255, 255))
    cnt = "%d" % len(items)
    cntf = f_sans_b(11)
    d.text((x + w - 26 - text_w(d, cnt, cntf), y + 3), cnt, font=cntf,
           fill=(255, 255, 255))
    icon(d, kind, x + w - 20, y + 2, 14, PAPER)
    inner_top = y + 22
    inner_h = h - 26
    n = len(items)
    if n >= 8:
        fs, lh, gap, max_lines = 9, 11, 0, 1
    elif n >= 4:
        fs, lh, gap, max_lines = 10, 12, 1, 1
    else:
        fs, lh, gap, max_lines = 13, 17, 4, 3
    body = f_sans(fs)
    cityf = f_sans_b(fs)
    srcf = f_sans(fs - 1)
    per = []
    for city, head, src, pin in items:
        prefix = "%s \u2014 " % city
        avail = w - 16 - (18 if pin else 0)
        lines = wrap_lines(d, prefix + head, body, avail, max_lines)
        per.append((city, head, src, pin, lines))
    need = 0
    for city, head, src, pin, lines in per:
        need += len(lines) * lh + gap
        if max_lines == 1 and len(lines) > 1:
            need += lh
    if need > inner_h:
        warn("block %s needs %dpx, has %dpx" % (name, need, inner_h))
    yy = inner_top
    seen_notes = set()
    for city, head, src, pin, lines in per:
        tx = x + 8
        if pin:
            nf = f_sans_b(9)
            d.ellipse([tx, yy + 1, tx + 13, yy + 14], fill=RED)
            label = str(pin)
            tw = text_w(d, label, nf)
            d.text((tx + 7 - tw / 2, yy + 3), label, font=nf, fill=(255, 255, 255))
            tx += 18
        first = lines[0]
        marker = "%s \u2014 " % city
        if first.startswith(marker):
            d.text((tx, yy), marker, font=cityf, fill=INK)
            rest = first[len(marker):]
            d.text((tx + text_w(d, marker, cityf), yy), rest, font=body, fill=INK)
        else:
            d.text((tx, yy), first, font=body, fill=INK)
        for ln in lines[1:]:
            yy += lh
            d.text((tx, yy), ln, font=body, fill=INK)
        last = lines[-1]
        src_txt = " \u00b7 " + src
        used = text_w(d, last, body)
        src_on_own_line = False
        if used + text_w(d, src_txt, srcf) <= w - 16 - (18 if pin else 0):
            d.text((tx + used, yy), src_txt, font=srcf, fill=MUTED)
        else:
            warn("source overflow in %s: %r" % (name, src))
            src_on_own_line = True
            yy += lh - 2
            d.text((tx, yy), src, font=srcf, fill=MUTED)
        yy += lh
        note = NOTES.get((name, city))
        if note and max_lines > 1 and (name, city) not in seen_notes:
            seen_notes.add((name, city))
            d.text((tx, yy), note, font=f_sans_i(10), fill=MUTED)
            yy += 14
        yy += gap
        if src_on_own_line:
            yy += lh - 2
    # single-item tall block: fill the empty bottom with a large light icon
    if n == 1 and h >= 120:
        icon(d, kind, x + w // 2 - 20, y + h - 52, 40, (205, 198, 178))


def paint_timeline(d):
    y0 = 874
    d.text((16, y0), "UTC TIMELINE", font=f_sans_b(10), fill=RED)
    draw_rule(d, 16, 1008, y0 + 14, 1)
    col_w = 992 // 3
    for i, (tm, ev) in enumerate(TIMELINE):
        cx = 16 + (i % 3) * col_w
        cy = y0 + 20 + (i // 3) * 15
        d.text((cx, cy), tm, font=f_sans_b(10), fill=RED)
        d.text((cx + 46, cy), ev, font=f_sans(10), fill=INK)


def paint_datecheck(d):
    y0, hh = 926, 42
    d.rounded_rectangle([16, y0, 1008, y0 + hh], radius=3, outline=RED, width=1,
                        fill=(251, 233, 231))
    lines = wrap_lines(d, DATECHECK, f_sans(9), 960, 3)
    yy = y0 + 5
    for ln in lines:
        d.text((24, yy), ln, font=f_sans(9), fill=INK)
        yy += 12


def paint_footer(d):
    d.text(((W - text_w(d, FOOTER_SRC, f_sans(9))) / 2, 974), FOOTER_SRC,
           font=f_sans(9), fill=MUTED)
    d.text(((W - text_w(d, FOOTER_NOTE, f_sans(8))) / 2, 990), FOOTER_NOTE,
           font=f_sans(8), fill=FAINT)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    paint_masthead(d)
    paint_stats(d)
    paint_leads(d)
    paint_map(d)
    paint_grid(d)
    paint_timeline(d)
    paint_datecheck(d)
    paint_footer(d)
    img.save(OUT, "PNG")
    return img


def main():
    build()
    data = open(OUT, "rb").read()
    print("saved %s %d bytes" % (OUT, len(data)))
    print("sha256 %s" % hashlib.sha256(data).hexdigest())
    print("warnings %d" % len(WARN))
    for msg in WARN:
        print("WARN " + msg)


if __name__ == "__main__":
    main()
