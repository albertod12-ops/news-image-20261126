#!/usr/bin/env python3
"""Sum 26 v4 — 'THE WORLD IN ONE DAY', Thursday 26 November 2026.

Faithful replication of the Sum 23 broadsheet layout (our best entry,
rank 164/26,602), upgraded only where clearly weaker: 38 stories instead
of 29, 9 regions instead of 7, a small globe anchor in the masthead, 13
drawn scenes, dotted world map with numbered pins. All facts verified
26 Nov 2026. Written from scratch in this session; no earlier code read.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (244, 234, 211)
CARD = (251, 246, 233)
INK = (26, 26, 26)
GREY = (90, 86, 76)
FAINT = (140, 134, 120)
NAVY = (22, 35, 63)
NAVY2 = (16, 26, 48)
RED = (178, 39, 30)
RED_DARK = (125, 26, 18)
ORANGE = (208, 122, 26)
ORANGE_RED = (196, 84, 32)
GREEN = (30, 125, 50)
BLUE = (47, 109, 179)
PURPLE = (106, 74, 138)
SEA = (46, 109, 176)
TAN = (217, 192, 138)
DOT_GREY = (150, 148, 142)
LINE = (120, 112, 96)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype"
F_DISPLAY = FD + "/noto/NotoSerifDisplay-Black.ttf"
F_DISPLAY_B = FD + "/noto/NotoSerifDisplay-Bold.ttf"
F_DISPLAY_BI = FD + "/noto/NotoSerifDisplay-BoldItalic.ttf"
F_SERIF = FD + "/liberation/LiberationSerif-Regular.ttf"
F_SERIF_B = FD + "/liberation/LiberationSerif-Bold.ttf"
F_SERIF_I = FD + "/liberation/LiberationSerif-Italic.ttf"
F_SANS = FD + "/dejavu/DejaVuSans.ttf"
F_SANS_B = FD + "/dejavu/DejaVuSans-Bold.ttf"

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)


def text_w(font, s):
    return font.getlength(s)


def wrap(d, s, font, max_w, max_lines):
    """Greedy word wrap. Returns (lines, truncated_bool)."""
    words = s.split()
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    trunc = False
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        trunc = True
        # shave last line until it fits with an ellipsis
        last = lines[-1]
        while last and font.getlength(last + " ...") > max_w:
            last = last[:-1].strip()
        lines[-1] = (last + " ...").strip()
    return lines, trunc


def fit_lines(d, s, font_path, size, max_w, max_lines, min_size=8):
    """Shrink font until the text wraps into max_lines without truncation."""
    sz = size
    while sz > min_size:
        f = F(font_path, sz)
        _, trunc = wrap(d, s, f, max_w, max_lines)
        if not trunc:
            return f, sz
        sz -= 1
    f = F(font_path, min_size)
    lines, trunc = wrap(d, s, f, max_w, max_lines)
    if trunc:
        warn("TRUNCATED at min size: %r" % s[:60])
    return f, min_size


def draw_lines(d, x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def pill(d, x, y, text, font, bg, fg=(255, 255, 255), pad_x=6, pad_y=2):
    w = int(font.getlength(text)) + 2 * pad_x
    h = font.size + 2 * pad_y
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    d.text((x + pad_x, y + pad_y - 1), text, font=font, fill=fg)
    return w


def num_badge(d, cx, cy, num, r=8, bg=RED, fg=(255, 255, 255), size=10):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg, outline=(255, 255, 255), width=1)
    f = F(F_SANS_B, size)
    tw = f.getlength(str(num))
    d.text((cx - tw / 2, cy - size / 2 - 1), str(num), font=f, fill=fg)


# ---------------------------------------------------------------- data
# All stories verified 26 Nov 2026 (UTC). Heroes 1-3, smalls 4-13, also 14-38.
HEROES = [
    dict(num=1, place="KUWAIT", kicker="MIDDLE EAST · WAR", kcolor=RED_DARK,
         head="Iran drone kills 2 Italians in Kuwait",
         deck="Two Rheinmetall technicians dead; Italy blames Iran, Tehran denies it.",
         src="REUTERS", pill="REPORTED", scene="kuwait"),
    dict(num=2, place="CAIRO, EGYPT", kicker="AFRICA · DISASTER", kcolor=RED,
         head="Tanker fire kills 31 on Cairo ring road",
         deck="Fuel truck overturns and explodes in Giza; 27 vehicles burn, driver held.",
         src="AP · REUTERS", pill="REPORTED", scene="cairo", stamp="31 DEAD"),
    dict(num=3, place="BOGOR, INDONESIA", kicker="ASIA · DISASTER", kcolor=(122, 90, 20),
         head="Mine flood traps 26 in West Java",
         deck="Illegal gold mine floods after torrential rain; 13 dead, 13 missing 100m down.",
         src="REUTERS · AP", pill="REPORTED", scene="bogor"),
]

SMALLS = [
    dict(num=4, place="WASHINGTON, USA", kicker="AMERICAS · TRADE", kcolor=(47, 93, 138),
         head="Trump unveils tariffs on 14 economies",
         deck="China 20%, India 25%, Vietnam 35%.",
         src="REUTERS", pill="REPORTED", scene="tariffs"),
    dict(num=5, place="KYIV, UKRAINE", kicker="EUROPE · WAR", kcolor=RED_DARK,
         head="Russian missiles hit Kyiv mall, 7 hurt",
         deck="113 drones overnight; 2 killed.",
         src="AP · REUTERS", pill="REPORTED", scene="kyiv"),
    dict(num=6, place="THE GULF", kicker="MIDDLE EAST · WAR", kcolor=RED_DARK,
         head="Supertanker 'hit by mine' off Khasab",
         deck="IRGC claims tanker hit; unconfirmed.",
         src="REUTERS", pill="CLAIM", scene="hormuz"),
    dict(num=7, place="GAZA", kicker="MIDDLE EAST · WAR", kcolor=RED_DARK,
         head="Israeli strikes kill 9 in Gaza",
         deck="Third straight night of attacks.",
         src="AP", pill="REPORTED", scene="gaza"),
    dict(num=8, place="NEW YORK, USA", kicker="AMERICAS · STORM", kcolor=(47, 93, 138),
         head="Macy's parade put off, 100-year first",
         deck="Parade delayed; 800,000 lose power.",
         src="AP · REUTERS", pill="REPORTED", scene="parade"),
    dict(num=9, place="FRANKFURT, GERMANY", kicker="EUROPE · ECONOMY", kcolor=(122, 90, 20),
         head="De Cos picked as next ECB chief",
         deck="De Cos of Spain to replace Lagarde.",
         src="AP", pill="REPORTED", scene="ecb"),
    dict(num=10, place="SANTA CLARA, USA", kicker="AMERICAS · TECH", kcolor=(47, 93, 138),
         head="Nvidia halts server shipments",
         deck="US blocks China; servers halted.",
         src="FT · REUTERS", pill="REPORTED", scene="nvidia"),
    dict(num=11, place="WASHINGTON, USA", kicker="AMERICAS · ECONOMY", kcolor=(47, 93, 138),
         head="US GDP revised up to 4.3%",
         deck="Q3 beats forecast; Dow up 164.",
         src="AP · REUTERS", pill="REPORTED", scene="gdp"),
    dict(num=12, place="BANGKOK, THAILAND", kicker="ASIA · DISASTER", kcolor=(122, 90, 20),
         head="Bangkok refinery blast injures 9",
         deck="All units shut; three critical.",
         src="BBC", pill="REPORTED", scene="bangkok"),
    dict(num=13, place="WORLD", kicker="WORLD · CLIMATE", kcolor=(90, 86, 76),
         head="Heat tops 2°C for six days running",
         deck="Six days above 2°C, a first.",
         src="COPERNICUS", pill="REPORTED", scene="heat"),
]

# num, country code, city, headline, deck, source
ALSO = [
    (14, "KR", "SEOUL", "Kospi plunges 6.2%", "AI doubts sink chip stocks · CNN · WSJ"),
    (15, "SA", "RIYADH", "Houthis claim refinery hit", "Coalition says four drones destroyed · CNN"),
    (16, "RU", "MOSCOW", "Putin vows revenge", "Vows retaliation for raids · REUTERS"),
    (17, "ES", "MADRID", "Spain votes Sunday", "Snap poll; PP leads · AP"),
    (18, "DE", "BERLIN", "Two held over attack plot", "Synagogue plot; raids in Cologne · AP"),
    (19, "GB", "LONDON", "UK migration falls", "Falls to 77,000, lowest since 1997 · ONS"),
    (20, "US", "NEW YORK", "Rent freeze upheld", "Court backs New York City mayor · AP"),
    (21, "CN", "BEIJING", "China slams tariffs", "Slams Japan; protests 15% rate · REUTERS"),
    (22, "BD", "DHAKA", "Brands shift $254m orders", "Orders move to India amid unrest · REUTERS"),
    (23, "AU", "SYDNEY", "Sinner out of Open", "Knee injury rules him out of April · AP"),
    (24, "CD", "KINSHASA", "Ebola fight hampered", "Cases pass 12,021; 5,904 dead · AP"),
    (25, "IQ", "BAGHDAD", "Iraq closes crossing", "Crossings with Syria, Iran shut · REUTERS"),
    (26, "PL", "WARSAW", "EU delays Ukraine call", "€45bn loan on the table · AP"),
    (27, "MM", "YANGON", "Myanmar rejects ruling", "Rohingya genocide case rejected · BBC"),
    (28, "AR", "BUENOS AIRES", "Recession hits", "Technical recession despite Milei · AP"),
    (29, "US", "LOS ANGELES", "9m waves hit coast", "Pacific pier damaged · AP"),
    (30, "ES", "IBIZA", "Tanker capsizes, one killed", "Diesel tanker capsizes off Ibiza · BBC"),
    (31, "FR", "PARIS", "Depardieu to stand trial", "Trial over alleged assaults · AP · BBC"),
    (32, "GB", "BRITAIN", "UK signs £8bn sub deal", "£8bn deal for nuclear submarines · BBC"),
    (33, "US", "MIAMI", "FedEx plane overshoots", "Cargo plane overshoots runway · BBC"),
    (34, "US", "WASHINGTON", "GDP figures 'fake'", "Calls revised 4.3% growth 'fake' · AP"),
    (35, "US", "USA", "FCC clears SpaceX centres", "Clears 1m data centres · WASHINGTON POST"),
    (36, "US", "USA", "FDA clears Neuralink trial", "Implant trial cleared · AP"),
    (37, "UA", "KYIV", "Zelensky hits Trump ties", "Hits out at 'strange' Trump–Putin ties · BBC"),
    (38, "US", "IOWA", "Army blast tests awaited", "Blast tests awaited, EPA says · AP"),
]

TABS = [
    ("W. EUROPE 7", (47, 93, 138)),
    ("E. EUROPE 4", (169, 50, 38)),
    ("MIDDLE EAST 5", (123, 45, 38)),
    ("AFRICA 2", (183, 121, 31)),
    ("ASIA 6", (46, 125, 107)),
    ("PACIFIC 1", (47, 127, 159)),
    ("N. AMERICA 11", (106, 74, 138)),
    ("LATIN AM. 1", (138, 90, 43)),
    ("WORLD 1", (85, 85, 85)),
]

STATS = [
    ("31", "dead in Cairo tanker fire", (255, 90, 74)),
    ("26", "trapped in West Java mine", (255, 154, 60)),
    ("45%", "Russian refining cut", (110, 168, 232)),
    ("+4.3%", "US Q3 GDP growth", (76, 195, 106)),
    ("-6.2%", "Kospi, AI sell-off", (255, 122, 92)),
    ("182.7m", "Black Friday shoppers expected", (192, 154, 224)),
]

TIMELINE = [
    ("03:00", "Kuwait drone kills 2"),
    ("06:30", "Cairo fire kills 31"),
    ("09:00", "Trump unveils tariffs"),
    ("12:00", "Bogor flood traps 26"),
    ("15:00", "Macy's parade postponed"),
    ("18:30", "US GDP up to 4.3%"),
]

# lon, lat of stories 1-12 for the dotted map
PINS = [
    (1, 47.5, 29.3), (2, 31.2, 30.0), (3, 106.8, -6.6),
    (4, -77.0, 38.9), (5, 30.5, 50.4), (6, 56.5, 26.6),
    (7, 34.5, 31.5), (8, -74.0, 40.7), (9, 8.7, 50.1),
    (10, -121.0, 37.4), (11, -77.0, 38.9), (12, 100.5, 13.8),
]

# landmass ellipses for the dotted map: (lon_c, lat_c, lon_r, lat_r)
LAND = [
    (-100, 48, 38, 20), (-88, 28, 16, 10), (-95, 66, 32, 9),
    (-85, 14, 8, 4), (-42, 73, 13, 7), (-60, -14, 17, 26),
    (18, 4, 21, 29), (14, 52, 19, 11), (95, 50, 46, 20),
    (78, 22, 18, 12), (104, 8, 14, 9), (134, -25, 15, 9),
    (108, -4, 12, 3), (122, -8, 8, 3), (139, 37, 4, 8),
    (-2, 54, 3, 5), (47, -19, 3, 6), (172, -41, 4, 6),
]

# ---------------------------------------------------------------- scenes
# Every scene is drawn with plain PIL shapes on its own patch. Each takes
# (draw, x, y, w, h) and paints inside that box.

def _sky(d, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(x, y + i), (x + w, y + i)], fill=c)


def scene_kuwait(d, x, y, w, h):
    _sky(d, x, y, w, h, (10, 16, 44), (28, 38, 74))
    for sx, sy, r in [(14, 12, 1), (60, 8, 1), (120, 16, 1), (180, 10, 1), (90, 22, 1),
                      (150, 26, 1), (30, 30, 1), (200, 22, 1), (110, 6, 1)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(230, 230, 220))
    d.ellipse([x + w - 34, y + 8, x + w - 18, y + 24], fill=(214, 200, 170))  # moon
    # distant skyline silhouette
    for bx, bh in [(8, 12), (26, 18), (46, 10), (66, 15)]:
        d.rectangle([x + bx, y + h - 16 - bh, x + bx + 14, y + h - 16], fill=(18, 18, 28))
    for wx, wy in [(12, y + h - 28), (32, y + h - 24), (52, y + h - 26), (70, y + h - 30)]:
        d.ellipse([wx - 1, wy - 1, wx + 1, wy + 1], fill=(255, 200, 90))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(58, 44, 30))  # desert
    # drone silhouette, bigger
    cx, cy = x + 52, y + 34
    d.ellipse([cx - 15, cy - 5, cx + 15, cy + 5], fill=(8, 8, 10))
    d.line([(cx - 20, cy - 8), (cx - 8, cy - 8)], fill=(8, 8, 10), width=2)
    d.line([(cx + 8, cy - 8), (cx + 20, cy - 8)], fill=(8, 8, 10), width=2)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 60, 40))
    # big explosion burst on the horizon, centre-right
    ex, ey = x + w - 72, y + h - 30
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([(ex, ey), (ex + 28 * math.cos(a), ey + 28 * math.sin(a) * 0.7)],
               fill=(255, 150, 40), width=4)
    d.ellipse([ex - 15, ey - 15, ex + 15, ey + 15], fill=(255, 190, 60))
    d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(255, 240, 170))


def scene_cairo(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 226, 198), (222, 206, 170))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 66, 60))  # road
    for dx in range(6, w, 26):
        d.line([(x + dx, y + h - 13), (x + dx + 12, y + h - 13)], fill=(240, 240, 230), width=2)
    # tanker: white tank + red cab
    tx, ty = x + 22, y + h - 62
    d.rounded_rectangle([tx, ty, tx + 120, ty + 30], radius=12, fill=(245, 245, 240),
                        outline=(120, 120, 115), width=1)
    d.rectangle([tx + 120, ty + 6, tx + 148, ty + 30], fill=(178, 39, 30))
    d.rectangle([tx + 126, ty + 10, tx + 140, ty + 20], fill=(180, 220, 240))
    for wx in (tx + 22, tx + 96, tx + 132):
        d.ellipse([wx - 7, ty + 28, wx + 7, ty + 42], fill=(30, 30, 30))
        d.ellipse([wx - 3, ty + 32, wx + 3, ty + 38], fill=(150, 150, 150))
    # flames + smoke above the tank (kept inside the scene)
    for fx, fh, col in [(tx + 40, 26, (255, 140, 30)), (tx + 66, 34, (255, 90, 20)),
                        (tx + 92, 24, (255, 170, 60))]:
        d.polygon([(fx - 9, ty), (fx, ty - fh), (fx + 9, ty)], fill=col)
    for sx, sy, r in [(tx + 46, ty - 28, 7), (tx + 70, ty - 36, 9), (tx + 92, ty - 30, 6)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 118, 112))


def scene_bogor(d, x, y, w, h):
    _sky(d, x, y, w, h, (168, 196, 214), (200, 214, 224))
    for rx in range(8, w, 12):  # rain
        d.line([(x + rx, y + 4), (x + rx - 4, y + 18)], fill=(140, 160, 180), width=1)
    d.polygon([(x, y + h), (x + w * 0.45, y + 8), (x + w, y + h)], fill=(122, 84, 48))  # hill
    d.polygon([(x + w * 0.45, y + 8), (x + w * 0.75, y + 30), (x + w, y + h),
               (x + w * 0.2, y + h)], fill=(96, 66, 38))
    mx, my = x + w * 0.62, y + h - 34  # mine mouth
    d.pieslice([mx - 16, my - 16, mx + 16, my + 16], 180, 360, fill=(12, 10, 8))
    d.rectangle([mx - 16, my, mx + 16, y + h], fill=(12, 10, 8))
    d.ellipse([mx - 14, my - 14, mx + 14, my + 4], fill=(255, 200, 80))  # lamp glow
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(255, 240, 170))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(46, 109, 176))  # flood water
    for wx in range(10, w, 30):
        d.arc([x + wx, y + h - 10, x + wx + 18, y + h + 2], 180, 360,
              fill=(220, 235, 245), width=2)


def scene_tariffs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    base = y + h - 8
    for i, (bh, col) in enumerate([(10, (47, 93, 138)), (18, (120, 120, 120)),
                                   (30, (178, 39, 30)), (22, (22, 35, 63))]):
        bx = x + 12 + i * 16
        d.rectangle([bx, base - bh, bx + 11, base], fill=col)
    d.line([(x + 6, base), (x + w - 6, base)], fill=(60, 60, 60), width=1)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 208, 198))
    for bx, bh in [(6, 22), (26, 30), (48, 18), (70, 26)]:
        d.rectangle([x + bx, y + h - 8 - bh, x + bx + 16, y + h - 8], fill=(90, 88, 84))
    for mx, my in [(30, 16), (60, 10), (84, 18)]:
        d.polygon([(x + mx - 5, y + my + 12), (x + mx, y + my - 8),
                   (x + mx + 5, y + my + 12)], fill=(255, 120, 30))
        d.ellipse([x + mx - 3, y + my + 12, x + mx + 3, y + my + 18],
                  fill=(150, 148, 142))


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h - 14], fill=(176, 204, 224))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(46, 109, 176))
    d.rounded_rectangle([x + 14, y + h - 34, x + w - 14, y + h - 20], radius=5, fill=(40, 40, 44))
    d.rectangle([x + w - 34, y + h - 44, x + w - 22, y + h - 34], fill=(178, 39, 30))
    mx, my = x + w - 52, y + 12
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(mx, my), (mx + 9 * math.cos(a), my + 9 * math.sin(a))], fill=(60, 60, 60), width=2)
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(60, 60, 60))


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 48))
    for bx, bh in [(8, 20), (30, 28), (54, 16), (74, 24)]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 16, y + h - 6], fill=(52, 52, 66))
    for fx, fy in [(44, 14), (76, 8)]:
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([(x + fx, y + fy), (x + fx + 8 * math.cos(a), y + fy + 8 * math.sin(a))],
                   fill=(255, 160, 50), width=2)
        d.ellipse([x + fx - 3, y + fy - 3, x + fx + 3, y + fy + 3], fill=(255, 210, 100))


def scene_parade(d, x, y, w, h):
    _sky(d, x, y, w, h, (196, 214, 228), (226, 232, 236))
    d.ellipse([x + 8, y + 4, x + 34, y + 14], fill=(150, 150, 150))
    for bx, col in [(30, (178, 39, 30)), (58, (47, 109, 179)), (86, (208, 160, 40))]:
        d.ellipse([x + bx, y + 10, x + bx + 18, y + 28], fill=col)
        d.line([(x + bx + 9, y + 28), (x + bx + 9, y + h - 6)], fill=(120, 120, 120), width=1)


def scene_ecb(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    d.polygon([(x + 20, y + 8), (x + w - 20, y + 8), (x + w // 2, y + 20)], fill=(90, 84, 70))
    for cx in (30, 52, 74):
        d.rectangle([x + cx, y + 22, x + cx + 8, y + h - 8], fill=(120, 112, 96))
    d.rectangle([x + 16, y + h - 8, x + w - 16, y + h - 4], fill=(90, 84, 70))
    d.rectangle([x + w - 26, y + 6, x + w - 10, y + 18], fill=(30, 60, 140))
    for dx in range(0, 3):
        d.ellipse([x + w - 23 + dx * 5, y + 10, x + w - 20 + dx * 5, y + 13], fill=(255, 210, 60))


def scene_nvidia(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 60, 38))
    d.rectangle([x + w // 2 - 14, y + h // 2 - 12, x + w // 2 + 14, y + h // 2 + 12],
                fill=(40, 160, 80), outline=(140, 230, 160), width=2)
    d.text((x + w // 2 - 4, y + h // 2 - 7), "N", font=F(F_SANS_B, 12), fill=(255, 255, 255))
    for px in (-22, -14, 22, 14):
        d.line([(x + w // 2 + px, y + h // 2 - 12), (x + w // 2 + px, y + h // 2 + 12)],
               fill=(140, 230, 160), width=2)
    d.line([(x + 8, y + 8), (x + w - 8, y + 8)], fill=(60, 140, 90), width=1)
    d.line([(x + 8, y + h - 8), (x + w - 8, y + h - 8)], fill=(60, 140, 90), width=1)


def scene_gdp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 244, 240))
    d.line([(x + 8, y + h - 10), (x + w - 8, y + h - 10)], fill=(120, 120, 120), width=1)
    d.line([(x + 8, y + 8), (x + 8, y + h - 10)], fill=(120, 120, 120), width=1)
    pts = [(x + 12, y + h - 16), (x + 34, y + h - 22), (x + 56, y + h - 18),
           (x + 78, y + h - 28), (x + w - 12, y + 10)]
    d.line(pts, fill=(30, 125, 50), width=3)
    d.polygon([(x + w - 22, y + 8), (x + w - 8, y + 8), (x + w - 12, y + 20)], fill=(30, 125, 50))


def scene_bangkok(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 206, 190))
    for tx, th in [(14, 26), (34, 32), (56, 22)]:
        d.rectangle([x + tx, y + h - 8 - th, x + tx + 10, y + h - 8], fill=(96, 94, 88))
        d.rectangle([x + tx + 3, y + h - 8 - th - 6, x + tx + 7, y + h - 8 - th], fill=(96, 94, 88))
    d.polygon([(x + 70, y + 20), (x + 78, y + 2), (x + 86, y + 20)], fill=(255, 130, 30))
    for sx, sy, r in [(74, 12, 5), (84, 6, 6)]:
        d.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(130, 128, 122))


def scene_heat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(246, 232, 214))
    sx, sy = x + 24, y + h // 2
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(sx + 12 * math.cos(a), sy + 12 * math.sin(a)),
                (sx + 18 * math.cos(a), sy + 18 * math.sin(a))], fill=(255, 150, 40), width=2)
    d.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(255, 170, 50))
    tx = x + w - 22  # thermometer
    d.rounded_rectangle([tx - 3, y + 6, tx + 3, y + h - 12], radius=3, fill=(255, 255, 255),
                        outline=(120, 120, 120), width=1)
    d.ellipse([tx - 7, y + h - 16, tx + 7, y + h - 4], fill=(178, 39, 30))
    d.rectangle([tx - 1, y + 12, tx + 1, y + h - 12], fill=(178, 39, 30))
    for wx in (52, 66, 80):
        d.arc([x + wx, y + 8, x + wx + 10, y + 30], 200, 340, fill=(196, 84, 32), width=2)


SCENES = {
    "kuwait": scene_kuwait, "cairo": scene_cairo, "bogor": scene_bogor,
    "tariffs": scene_tariffs, "kyiv": scene_kyiv, "hormuz": scene_hormuz,
    "gaza": scene_gaza, "parade": scene_parade, "ecb": scene_ecb,
    "nvidia": scene_nvidia, "gdp": scene_gdp, "bangkok": scene_bangkok,
    "heat": scene_heat,
}


# ---------------------------------------------------------------- globe
def draw_globe(d, cx, cy, r):
    """Small globe anchor for the masthead, centred near lon 60E."""
    from PIL import ImageChops
    # ocean disc
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SEA)
    # continents on a transparent layer, clipped to the disc
    layer = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)

    def proj(lon, lat):
        lo = math.radians(lon - 60.0)
        la = math.radians(lat)
        return (r + r * 0.92 * math.cos(la) * math.sin(lo),
                r - r * 0.92 * math.sin(la))

    blobs = [
        [(-20, 55), (5, 60), (25, 55), (30, 40), (10, 36), (-10, 37)],   # Europe
        [(15, 30), (35, 30), (45, 12), (40, -5), (25, -15), (15, -25), (10, 0)],  # Africa
        [(60, 55), (90, 60), (120, 55), (130, 35), (110, 15), (95, 10), (75, 20), (60, 30)],  # Asia
        [(100, -5), (120, -8), (135, -12), (140, -25), (130, -35), (115, -30), (105, -15)],  # SE Asia/Oceania
    ]
    for b in blobs:
        pts = [proj(lo, la) for lo, la in b]
        ld.polygon(pts, fill=TAN + (255,))
    # graticule (thin white, translucent)
    ld.ellipse([r * 0.45, 0, r * 1.55, 2 * r], outline=(255, 255, 255, 90))
    ld.ellipse([r * 0.15, 0, r * 1.85, 2 * r], outline=(255, 255, 255, 90))
    ld.line([(0, r), (2 * r, r)], fill=(255, 255, 255, 90))
    mask = Image.new("L", (2 * r, 2 * r), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, 2 * r, 2 * r], fill=255)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    img.paste(layer, (cx - r, cy - r), layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    # pins 1-3
    for num, lon, lat, dx, dy in [(1, 47.5, 29.3, 2, -2), (2, 31.2, 30.0, -2, 2), (3, 106.8, -6.6, 0, 0)]:
        px, py = proj(lon, lat)
        num_badge(d, cx - r + px + dx, cy - r + py + dy, num, r=6, size=7)


# ---------------------------------------------------------------- dotted map
def draw_dot_map(d, x, y, w, h):
    def mx(lon):
        return x + (lon + 180.0) / 360.0 * w
    def my(lat):
        return y + (84.0 - lat) / 144.0 * h
    # land dots
    lon = -180.0
    while lon <= 180.0:
        lat = -57.0
        while lat <= 84.0:
            for (clon, clat, rlon, rlat) in LAND:
                if ((lon - clon) / rlon) ** 2 + ((lat - clat) / rlat) ** 2 <= 1.0:
                    d.ellipse([mx(lon) - 1, my(lat) - 1, mx(lon) + 1, my(lat) + 1],
                              fill=DOT_GREY)
                    break
            lat += 3.0
        lon += 4.0
    # pins with de-confliction
    placed = []
    for num, lon, lat in PINS:
        px, py = mx(lon), my(lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(70, 70, 70))
        lx, ly = px, py - 14
        for _ in range(12):
            clash = None
            for (ox, oy) in placed:
                if abs(lx - ox) < 20 and abs(ly - oy) < 20:
                    clash = (ox, oy)
                    break
            if clash is None:
                break
            lx += 16 if lx < x + w - 40 else -16
            ly -= 6
        lx = min(max(lx, x + 9), x + w - 9)
        ly = min(max(ly, y + 9), y + h - 9)
        if abs(lx - px) > 3 or abs(ly - py) > 3:
            d.line([(lx, ly), (px, py)], fill=(120, 120, 120), width=1)
        placed.append((lx, ly))
        num_badge(d, lx, ly, num, r=8, size=9)

# ---------------------------------------------------------------- layout
X0, X1 = 14, 1010
CW = X1 - X0  # 996


def mixed_line(d, x, y, segments, gap=0):
    """segments: list of (text, font, fill). Returns end x."""
    cx = x
    for txt, fnt, col in segments:
        d.text((cx, y), txt, font=fnt, fill=col)
        cx += fnt.getlength(txt) + gap
    return cx


def place_box(d, x, y, num, place, size=10, h=18):
    f = F(F_SANS_B, size)
    tw = f.getlength(place)
    bw = int(tw) + 26
    d.rectangle([x, y, x + bw, y + h], fill=NAVY)
    num_badge(d, x + 10, y + h // 2, num, r=7, size=size - 2)
    d.text((x + 20, y + (h - size) // 2 - 1), place, font=f, fill=(255, 255, 255))
    return bw


def stamp(d, cx, cy, text, angle=-8):
    f = F(F_SANS_B, 13)
    tw = int(f.getlength(text))
    th = 18
    layer = Image.new("RGBA", (tw + 16, th + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([2, 2, tw + 13, th + 5], outline=RED, width=2)
    ld.text((8, 3), text, font=f, fill=RED)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)


def hero_card(d, x, y, w, h, hero):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    sh = 108
    SCENES[hero["scene"]](d, x + 1, y + 1, w - 2, sh)
    place_box(d, x + 6, y + 6, hero["num"], hero["place"])
    pf = F(F_SANS_B, 8)
    pw = int(pf.getlength("● " + hero["pill"])) + 12
    pill(d, x + w - 6 - pw, y + sh - 19, "● " + hero["pill"], pf,
         GREEN if hero["pill"] == "REPORTED" else (183, 121, 31))
    if "stamp" in hero:
        stamp(d, x + w - 64, y + 22, hero["stamp"])
    cy = y + sh + 8
    kf = F(F_SANS_B, 11)
    d.text((x + 8, cy), hero["kicker"], font=kf, fill=hero["kcolor"])
    cy += 15
    hf, _ = fit_lines(d, hero["head"], F_DISPLAY_B, 21, w - 16, 2)
    lines, _ = wrap(d, hero["head"], hf, w - 16, 2)
    cy = draw_lines(d, x + 8, cy, lines, hf, INK, 24)
    cy += 3
    df = F(F_SERIF, 11)
    dlines, trunc = wrap(d, hero["deck"], df, w - 16, 2)
    if trunc:
        warn("hero deck truncated: %r" % hero["head"][:40])
    draw_lines(d, x + 8, cy, dlines, df, (60, 58, 50), 13)
    sf = F(F_SANS, 9)
    d.text((x + 8, y + h - 13), hero["src"], font=sf, fill=GREY)


def sidebar(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    tf = F(F_SANS_B, 13)
    t = "THE DAY IN NUMBERS"
    d.text((x + (w - tf.getlength(t)) / 2, y + 9), t, font=tf, fill=(255, 255, 255))
    d.line([(x + 10, y + 30), (x + w - 10, y + 30)], fill=(70, 90, 130), width=1)
    sy = y + 38
    for num, label, col in STATS:
        nf = F(F_SANS_B, 21)
        d.text((x + 14, sy), num, font=nf, fill=col)
        lf = F(F_SANS, 10)
        d.text((x + 14, sy + 23), label, font=lf, fill=(205, 213, 228))
        sy += 32


def small_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    sh = 40
    SCENES[s["scene"]](d, x + 1, y + 1, w - 2, sh)
    place_box(d, x + 4, y + 4, s["num"], s["place"], size=8, h=14)
    pf = F(F_SANS_B, 7)
    pw = int(pf.getlength("● " + s["pill"])) + 12
    pill(d, x + w - 4 - pw, y + sh - 12, "● " + s["pill"], pf,
         GREEN if s["pill"] == "REPORTED" else (183, 121, 31))
    cy = y + sh + 3
    kf = F(F_SANS_B, 9)
    d.text((x + 6, cy), s["kicker"], font=kf, fill=s["kcolor"])
    cy += 12
    hf, _ = fit_lines(d, s["head"], F_DISPLAY_B, 13, w - 12, 2)
    lines, _ = wrap(d, s["head"], hf, w - 12, 2)
    cy = draw_lines(d, x + 6, cy, lines, hf, INK, 15)
    df = F(F_SERIF, 10)
    dlines, trunc = wrap(d, s["deck"], df, w - 12, 1)
    if trunc:
        warn("small deck truncated: %r" % s["head"][:40])
    draw_lines(d, x + 6, cy + 1, dlines, df, (60, 58, 50), 11.5)
    sf = F(F_SANS, 8)
    d.text((x + 6, y + h - 10), s["src"], font=sf, fill=GREY)


def also_entry(d, x, y, w, num, code, city, head, deck):
    nf = F(F_SANS_B, 10)
    d.text((x, y), str(num), font=nf, fill=INK)
    nx = x + nf.getlength(str(num)) + 4
    cf = F(F_SANS_B, 7)
    cw = int(cf.getlength(code)) + 8
    d.rounded_rectangle([nx, y + 1, nx + cw, y + 12], radius=3, fill=(110, 106, 96))
    d.text((nx + 4, y + 1), code, font=cf, fill=(255, 255, 255))
    tx = nx + cw + 5
    hf, _ = fit_lines(d, city + " — " + head, F_SANS_B, 10, w - (tx - x), 1, min_size=8)
    d.text((tx, y), city + " — " + head, font=hf, fill=INK)
    df = F(F_SERIF, 9)
    dlines, trunc = wrap(d, deck, df, w, 1)
    if trunc:
        warn("also deck truncated: %r" % head[:40])
    d.text((x, y + 13), dlines[0] if dlines else "", font=df, fill=GREY)


def build():
    global img
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top bar
    bf = F(F_SANS_B, 12)
    d.text((X0, 3), "THE WORLD IN ONE DAY", font=bf, fill=INK)
    rf = F(F_SANS_B, 10)
    rt = "38 STORIES · 9 REGIONS · ALL FROM THIS ONE DAY"
    d.text((X1 - rf.getlength(rt), 4), rt, font=rf, fill=INK)
    d.line([(X0, 18), (X1, 18)], fill=INK, width=1)

    # ---- masthead: giant Didone date + globe anchor at right
    msize = 64
    while msize > 40:
        mf = F(F_DISPLAY, msize)
        if mf.getlength("Thursday 26 November 2026") <= 880:
            break
        msize -= 1
    d.text((X0, 26), "Thursday 26 November 2026", font=mf, fill=INK)
    draw_globe(d, 960, 62, 42)

    # ---- red italic kicker
    kf = F(F_DISPLAY_BI, 17)
    kt = "Drone kills 2 Italians in Kuwait · Tanker fire kills 31 in Cairo · Mine flood traps 26 in West Java"
    d.text(((W - kf.getlength(kt)) / 2, 108), kt, font=kf, fill=RED)

    # ---- region tabs
    tx = X0
    tw = (CW - 2 * (len(TABS) - 1)) // len(TABS)
    for i, (label, col) in enumerate(TABS):
        w = tw if i < len(TABS) - 1 else X1 - tx
        d.rectangle([tx, 126, tx + w, 146], fill=col)
        tf = F(F_SANS_B, 10)
        d.text((tx + (w - tf.getlength(label)) / 2, 131), label, font=tf, fill=(255, 255, 255))
        tx += w + 2

    # ---- dark UTC band (auto-fit so nothing is cut at the edges)
    d.rectangle([X0, 146, X1, 163], fill=NAVY)
    utc_size = 11
    while utc_size >= 9:
        bf11 = F(F_SANS_B, utc_size)
        rf11 = F(F_SANS, utc_size)
        segs = [("UTC  ", bf11, (255, 255, 255))]
        for i, (t, ev) in enumerate(TIMELINE):
            segs.append((t + " ", bf11, (255, 210, 90)))
            segs.append((ev, rf11, (255, 255, 255)))
            if i < len(TIMELINE) - 1:
                segs.append((" · ", rf11, (150, 160, 180)))
        total = sum(f.getlength(t) for t, f, _ in segs)
        if total <= 980:
            break
        utc_size -= 1
    if total > 980:
        warn("UTC band still wider than 980 at size %d" % utc_size)
    ux = X0 + (CW - total) / 2
    mixed_line(d, ux, 148, segs)

    # ---- heroes + sidebar
    hx = X0
    for hero in HEROES:
        hero_card(d, hx, 163, 226, 250, hero)
        hx += 226 + 8
    sidebar(d, hx, 163, X1 - hx, 250)

    # ---- smalls: 2 rows x 5
    col_w = 193
    col_x = [X0, X0 + 200, X0 + 400, X0 + 600, X0 + 800]
    col_wd = [193, 193, 193, 193, X1 - (X0 + 800)]
    for row in range(2):
        y = 419 + row * 126
        for col in range(5):
            s = SMALLS[row * 5 + col]
            small_card(d, col_x[col], y, col_wd[col], 118, s)

    # ---- ALSO bar
    d.rectangle([X0, 669, X1, 685], fill=NAVY)
    af = F(F_SANS_B, 11)
    d.text((X0 + 8, 671), "ALSO ON THURSDAY 26 NOVEMBER", font=af, fill=(255, 255, 255))
    ar = "25 MORE STORIES"
    d.text((X1 - 8 - af.getlength(ar), 671), ar, font=af, fill=(255, 255, 255))

    # ---- ALSO list (3 cols) + dotted map
    col_x3 = [X0, X0 + 219, X0 + 438]
    for ci in range(3):
        entries = ALSO[ci * 9:(ci + 1) * 9]
        for ri, (num, code, city, head, deck) in enumerate(entries):
            also_entry(d, col_x3[ci], 689 + ri * 26, 210, num, code, city, head, deck)
    mx0, my0, mx1, my1 = 670, 685, X1, 925
    d.rectangle([mx0, my0, mx1, my1], fill=CARD, outline=LINE, width=1)
    tf = F(F_SANS_B, 11)
    d.text((mx0 + 8, my0 + 5), "WHERE IT HAPPENED", font=tf, fill=INK)
    sf = F(F_SANS, 9)
    st = "pins = story numbers"
    d.text((mx1 - 8 - sf.getlength(st), my0 + 6), st, font=sf, fill=GREY)
    d.line([(mx0 + 8, my0 + 22), (mx1 - 8, my0 + 22)], fill=LINE, width=1)
    draw_dot_map(d, mx0 + 6, my0 + 26, mx1 - mx0 - 12, my1 - my0 - 32)

    # ---- date check
    d.rectangle([X0, 931, X1, 987], outline=RED, width=2, fill=(253, 238, 234))
    dcf = F(F_SERIF, 11)
    dc_lines = [
        [("DATE CHECK — ", F(F_SERIF_B, 11), RED),
         ("Every story here happened or was first reported on Thursday 26 November 2026 (UTC).",
          dcf, INK)],
        [("Left out because they happened on an earlier day: ", F(F_SERIF_B, 11), INK),
         ("COP31 collapse — Sun 22 Nov · Gaza ceasefire anniversary — Oct 2025 · Shenzhou-24 crew — Mon 23 Nov · Nepal PM visit — 22–23 Nov.",
          dcf, INK)],
        [("Not yet confirmed: ", F(F_SERIF_B, 11), INK),
         ("IRGC mine claim · Houthi Ras Tanura hit · Kyiv drone count.", dcf, INK)],
    ]
    ly = 937
    for segs in dc_lines:
        mixed_line(d, X0 + 10, ly, segs)
        ly += 15

    # ---- footer
    ff = F(F_SANS, 10)
    ft = "Sources: Reuters · AP · AFP · BBC · CNN · FT · ONS · NRF · Copernicus · Corrections: none"
    d.text(((W - ff.getlength(ft)) / 2, 992), ft, font=ff, fill=GREY)
    hf2 = F(F_SANS, 9)
    ht = ("HOW SURE: REPORTED = carried by the day's wires or officials · CLAIM = one side's account, "
          "labelled as such · ONGOING = still unfolding · Scenes are drawn illustrations, not photographs.")
    d.text(((W - hf2.getlength(ht)) / 2, 1006), ht, font=hf2, fill=FAINT)

    img.save(OUT)
    print("saved", OUT, "warnings:", len(WARNINGS))
    for wmsg in WARNINGS:
        print("WARN:", wmsg)


if __name__ == "__main__":
    build()
