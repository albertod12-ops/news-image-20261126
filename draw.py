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

# landmass polygons for the dotted map (lon/lat, clockwise, coarse but
# recognisable coastlines — traced to read as real continents, not blobs)
NORTH_AMERICA = [(-168,66),(-161,58),(-153,58),(-146,60),(-140,60),(-135,58),(-130,54),(-127,50),(-124,44),(-124,38),(-121,34),(-117,33),(-112,29),(-109,25),(-105,20),(-100,17),(-96,16),(-93,15),(-90,14),(-87,13),(-84,11),(-81,9),(-79,9),(-81,12),(-84,15),(-87,16),(-89,17),(-90,21),(-88,21),(-90,19),(-93,19),(-96,19),(-97,23),(-97,26),(-94,29),(-90,29),(-85,30),(-82,28),(-81,25),(-80,27),(-80,32),(-77,34),(-76,36),(-74,39),(-72,41),(-70,43),(-68,44),(-65,44),(-60,46),(-56,47),(-53,48),(-56,50),(-60,52),(-64,56),(-66,58),(-70,60),(-76,62),(-82,63),(-88,66),(-93,67),(-98,68),(-105,68),(-112,68),(-120,69),(-128,70),(-137,69),(-146,70),(-155,71),(-162,70),(-166,68),(-168,66)]
GREENLAND = [(-56,60),(-48,60),(-42,61),(-38,64),(-32,68),(-28,70),(-22,70),(-20,73),(-24,76),(-32,77),(-45,77),(-55,76),(-58,72),(-58,66),(-56,60)]
SOUTH_AMERICA = [(-79,9),(-77,5),(-79,1),(-81,-4),(-79,-8),(-76,-13),(-73,-17),(-70,-21),(-70,-26),(-71,-31),(-72,-36),(-73,-42),(-73,-47),(-72,-51),(-69,-54),(-66,-55),(-68,-52),(-66,-47),(-64,-42),(-61,-38),(-58,-34),(-54,-34),(-50,-30),(-47,-26),(-42,-23),(-40,-20),(-38,-15),(-35,-9),(-35,-6),(-38,-4),(-42,-2),(-46,-1),(-50,0),(-53,4),(-57,6),(-61,8),(-64,10),(-68,11),(-72,12),(-76,10),(-79,9)]
AFRICA = [(-6,35),(-9,32),(-13,28),(-16,24),(-17,20),(-17,15),(-16,12),(-13,8),(-9,5),(-5,5),(-1,6),(3,6),(6,4),(8,4),(9,2),(10,-1),(12,-5),(13,-10),(12,-15),(13,-20),(15,-25),(17,-29),(19,-34),(24,-34),(28,-32),(32,-29),(34,-26),(36,-22),(39,-18),(40,-13),(40,-8),(41,-3),(43,0),(46,3),(50,8),(51,11),(48,11),(44,11),(41,13),(39,16),(38,19),(37,22),(35,26),(33,29),(30,31),(26,32),(22,33),(18,33),(14,34),(11,35),(9,37),(5,37),(1,36),(-3,35),(-6,35)]
EURASIA = [(-9,37),(-9,40),(-9,43),(-4,44),(-2,44),(-1,46),(-3,48),(-1,49),(1,51),(3,52),(5,53),(7,54),(8,56),(10,58),(7,59),(5,60),(6,62),(10,64),(14,66),(18,69),(22,70),(27,71),(31,70),(34,68),(38,68),(42,68),(46,68),(50,69),(54,69),(58,69),(62,69),(66,69),(70,71),(74,72),(78,72),(82,73),(86,74),(90,75),(94,76),(98,76),(102,76),(106,77),(110,75),(114,74),(118,73),(122,72),(126,71),(130,72),(134,71),(138,71),(142,72),(146,72),(150,71),(154,70),(158,69),(160,67),(162,64),(160,60),(157,57),(154,59),(150,60),(144,60),(141,58),(140,54),(139,50),(137,46),(135,43),(132,43),(129,41),(127,40),(126,38),(124,38),(121,37),(120,34),(121,32),(120,28),(118,25),(115,23),(112,21),(109,19),(107,17),(105,13),(104,9),(102,7),(100,7),(99,9),(97,12),(95,15),(93,16),(91,18),(89,22),(87,21),(85,20),(83,18),(81,16),(80,13),(78,8),(76,9),(74,13),(72,16),(70,20),(68,22),(66,25),(63,25),(61,25),(58,26),(56,27),(54,27),(52,28),(50,29),(48,30),(47,29),(49,26),(51,25),(53,24),(55,24),(57,23),(59,22),(59,20),(57,18),(55,17),(53,16),(51,15),(49,14),(47,13),(44,12),(43,12),(41,14),(40,15),(39,18),(38,21),(38,24),(37,27),(35,28),(34,29),(35,32),(35,36),(33,36),(30,36),(28,37),(26,37),(24,36),(23,36),(22,37),(20,39),(18,40),(16,40),(14,41),(12,42),(10,44),(8,44),(6,43),(3,43),(1,41),(0,39),(-2,37),(-5,36),(-8,37),(-9,37)]
UK = [(-5,50),(-4,52),(-3,54),(-5,56),(-4,58),(-2,58),(-1,57),(0,54),(1,52),(0,51),(-2,50),(-4,50),(-5,50)]
JAPAN = [(130,31),(131,32),(133,34),(135,34),(137,35),(139,35),(140,36),(140,38),(141,40),(141,42),(142,44),(144,43),(142,41),(141,39),(140,37),(139,36),(137,35),(135,34),(133,33),(131,32),(130,31)]
SUMATRA = [(95,5),(97,3),(99,0),(101,-2),(103,-4),(105,-5),(104,-6),(102,-4),(100,-1),(98,1),(96,4),(95,5)]
JAVA = [(105,-6),(107,-7),(110,-7),(113,-7),(114,-8),(112,-8),(109,-8),(106,-7),(105,-6)]
BORNEO = [(109,1),(110,3),(112,5),(115,6),(117,5),(118,2),(117,-1),(116,-3),(114,-4),(112,-3),(110,-1),(109,1)]
NEW_GUINEA = [(131,-1),(133,-1),(136,-2),(138,-2),(141,-3),(143,-4),(145,-5),(146,-6),(147,-8),(145,-8),(142,-8),(139,-7),(136,-5),(134,-3),(132,-2),(131,-1)]
AUSTRALIA = [(113,-22),(114,-28),(115,-32),(117,-35),(121,-34),(125,-33),(129,-32),(132,-32),(134,-33),(136,-35),(139,-37),(141,-38),(145,-38),(148,-37),(150,-37),(152,-34),(153,-31),(153,-27),(151,-24),(149,-20),(146,-19),(144,-17),(142,-14),(142,-11),(139,-12),(136,-12),(134,-12),(132,-11),(130,-13),(128,-14),(125,-15),(122,-17),(119,-19),(116,-20),(113,-22)]
NEW_ZEALAND = [(167,-45),(168,-44),(170,-42),(172,-41),(174,-39),(175,-38),(176,-37),(177,-38),(175,-40),(173,-41),(171,-43),(169,-45),(167,-45)]
MADAGASCAR = [(44,-16),(46,-15),(48,-15),(50,-16),(49,-19),(48,-22),(46,-24),(45,-25),(44,-23),(44,-19),(44,-16)]
CUBA = [(-84,22),(-82,23),(-80,23),(-77,21),(-75,20),(-74,20),(-77,21),(-80,22),(-83,22),(-84,22)]
LAND_POLYS = [NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA, UK, JAPAN,
              SUMATRA, JAVA, BORNEO, NEW_GUINEA, AUSTRALIA, NEW_ZEALAND, MADAGASCAR, CUBA]
_LAND_BBOX = []
for _p in LAND_POLYS:
    _lons = [c[0] for c in _p]
    _lats = [c[1] for c in _p]
    _LAND_BBOX.append((min(_lons), max(_lons), min(_lats), max(_lats)))


def _in_poly(lon, lat, poly, bbox):
    if lon < bbox[0] or lon > bbox[1] or lat < bbox[2] or lat > bbox[3]:
        return False
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def _on_land(lon, lat):
    for poly, bbox in zip(LAND_POLYS, _LAND_BBOX):
        if _in_poly(lon, lat, poly, bbox):
            return True
    return False


# pin colour by story region (same colours as the region tabs)
PIN_COLORS = {1: (123, 45, 38), 2: (183, 121, 31), 3: (46, 125, 107),
              4: (106, 74, 138), 5: (169, 50, 38), 6: (123, 45, 38),
              7: (123, 45, 38), 8: (106, 74, 138), 9: (47, 93, 138),
              10: (106, 74, 138), 11: (106, 74, 138), 12: (46, 125, 107)}
# label offset (dx, dy) from the pin dot — hand-placed so no two leader
# lines cross and no label touches another label or line (verified by the
# segment-intersection check in draw_dot_map and at 2x zoom). The four
# Middle-East pins (1, 2, 6, 7) sit within a few px of each other: pins 2
# and 7 are only 3.6px apart and pin 6 lies on the straight line from pin
# 1 to a right-side stack, so the fan is split — labels 2 and 7 go down-
# left (label 2 below label 7, matching pin 2 below pin 7) and labels 1
# and 6 go right (label 1 above label 6, matching pin 1 above pin 6).
PIN_OFFSETS = {1: (27, 0), 2: (-14, 18), 3: (22, 20), 4: (-22, -20),
               5: (0, -30), 6: (19, 29), 7: (-30, 8), 8: (24, -16),
               9: (-28, -6), 10: (26, 6), 11: (0, -24), 12: (24, -18)}
MAP_BG = (232, 238, 242)
MAP_DOT = (118, 124, 130)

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
    # missile path from the drone to the impact point (faint dotted trail)
    ex, ey = x + w - 95, y + h - 48
    for t in range(0, 11):
        tx = cx + 18 + (ex - 30 - cx - 18) * t / 10.0
        ty = cy + 2 + (ey - 10 - cy - 2) * t / 10.0
        if t % 2 == 0:
            d.ellipse([tx - 1, ty - 1, tx + 1, ty + 1], fill=(170, 168, 160))
    # explosion: asymmetric fireball + smoke column, NOT a sun disc.
    # ground glow
    d.ellipse([ex - 34, ey + 12, ex + 34, ey + 20], fill=(120, 50, 10))
    # smoke column rising and drifting left — all puffs fully INSIDE the
    # scene: the topmost puff used to sit at ey-58 (centre y+2, r=7), so its
    # top 4px crossed the card's top edge and painted over the UTC band.
    # Moved down so the highest puff starts 5px below the scene top.
    for sx, sy, r, col in [(ex - 26, ey - 30, 9, (70, 68, 64)),
                           (ex - 18, ey - 44, 11, (90, 88, 84)),
                           (ex - 32, ey - 49, 8, (110, 108, 104)),
                           (ex - 10, ey - 48, 7, (90, 88, 84))]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)
    # jagged flame tongues, uneven lengths, orange/red — no radial symmetry
    d.polygon([(ex - 22, ey + 10), (ex - 30, ey - 22), (ex - 8, ey - 2)], fill=(230, 70, 20))
    d.polygon([(ex - 12, ey + 12), (ex - 16, ey - 30), (ex + 2, ey - 6)], fill=(255, 120, 20))
    d.polygon([(ex - 2, ey + 12), (ex + 4, ey - 26), (ex + 16, ey - 2)], fill=(255, 150, 40))
    d.polygon([(ex + 8, ey + 10), (ex + 26, ey - 14), (ex + 24, ey + 6)], fill=(230, 70, 20))
    d.polygon([(ex - 26, ey + 8), (ex - 34, ey - 6), (ex - 16, ey + 2)], fill=(200, 50, 20))
    # small bright core only (not a big yellow disc)
    d.ellipse([ex - 10, ey - 8, ex + 10, ey + 10], fill=(255, 190, 60))
    d.ellipse([ex - 5, ey - 4, ex + 5, ey + 6], fill=(255, 240, 170))
    # sparks
    for sx, sy in [(ex - 38, ey - 18), (ex + 34, ey - 22), (ex + 20, ey - 32),
                   (ex - 8, ey - 40), (ex + 40, ey + 2)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 200, 90))


def scene_cairo(d, x, y, w, h):
    _sky(d, x, y, w, h, (238, 226, 198), (222, 206, 170))
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 66, 60))  # road
    for dx in range(6, w, 26):
        d.line([(x + dx, y + h - 13), (x + dx + 12, y + h - 13)], fill=(240, 240, 230), width=2)
    # fire glow on the road under the burning tank
    d.ellipse([x + 52, y + h - 28, x + 132, y + h - 18], fill=(200, 60, 20))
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
    for fx, fh, col in [(tx + 40, 26, (255, 140, 30)), (tx + 53, 18, (255, 170, 60)),
                        (tx + 66, 34, (255, 90, 20)), (tx + 79, 16, (255, 140, 30)),
                        (tx + 92, 24, (255, 170, 60))]:
        d.polygon([(fx - 9, ty), (fx, ty - fh), (fx + 9, ty)], fill=col)
    # hazard stripe on the tank + extra smoke drifting right of the place box
    d.rectangle([tx + 8, ty + 4, tx + 16, ty + 26], fill=(255, 140, 30))
    for sx, sy, r in [(tx + 46, ty - 28, 7), (tx + 70, ty - 36, 9), (tx + 92, ty - 30, 6),
                      (tx + 100, ty - 20, 5)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 118, 112))
    # street lamp at the left kerb + debris on the road
    d.line([(x + 13, y + 30), (x + 13, y + h - 26)], fill=(60, 60, 60), width=2)
    d.line([(x + 13, y + 30), (x + 22, y + 30)], fill=(60, 60, 60), width=2)
    d.ellipse([x + 19, y + 28, x + 25, y + 34], fill=(255, 220, 120))
    for dx, dy, dw in [(150, 6, 8), (180, 12, 10), (60, 14, 8)]:
        d.rectangle([x + dx, y + h - dy - 3, x + dx + dw, y + h - dy], fill=(40, 38, 34))


def scene_bogor(d, x, y, w, h):
    _sky(d, x, y, w, h, (168, 196, 214), (200, 214, 224))
    for rx in range(6, w, 9):  # rain, denser
        d.line([(x + rx, y + 4), (x + rx - 4, y + 18)], fill=(140, 160, 180), width=1)
    d.polygon([(x, y + h), (x + w * 0.45, y + 8), (x + w, y + h)], fill=(122, 84, 48))  # hill
    d.polygon([(x + w * 0.45, y + 8), (x + w * 0.75, y + 30), (x + w, y + h),
               (x + w * 0.2, y + h)], fill=(96, 66, 38))
    mx, my = x + w * 0.62, y + h - 34  # mine mouth
    d.pieslice([mx - 16, my - 16, mx + 16, my + 16], 180, 360, fill=(12, 10, 8))
    d.rectangle([mx - 16, my, mx + 16, y + h], fill=(12, 10, 8))
    d.ellipse([mx - 14, my - 14, mx + 14, my + 4], fill=(255, 200, 80))  # lamp glow
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(255, 240, 170))
    # timber frame around the mine mouth + rail tracks out of it
    d.rectangle([mx - 20, my - 20, mx - 18, my + 8], fill=(96, 70, 44))
    d.rectangle([mx + 18, my - 20, mx + 20, my + 8], fill=(96, 70, 44))
    d.rectangle([mx - 24, my - 22, mx + 24, my - 18], fill=(96, 70, 44))
    d.line([(mx - 6, my + 8), (mx - 46, y + h - 14)], fill=(60, 50, 40), width=2)
    d.line([(mx + 6, my + 8), (mx - 34, y + h - 14)], fill=(60, 50, 40), width=2)
    # yellow warning sign beside the mouth
    d.polygon([(mx + 24, my + 14), (mx + 36, my + 14), (mx + 30, my + 2)], fill=(255, 200, 0))
    d.text((mx + 28, my + 6), "!", font=F(F_SANS_B, 8), fill=(0, 0, 0))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(46, 109, 176))  # flood water
    for wx in range(10, w, 30):
        d.arc([x + wx, y + h - 10, x + wx + 18, y + h + 2], 180, 360,
              fill=(220, 235, 245), width=2)
    # floating planks (flood debris)
    d.rectangle([x + 30, y + h - 9, x + 44, y + h - 6], fill=(96, 66, 38))
    d.rectangle([x + w - 60, y + h - 8, x + w - 46, y + h - 5], fill=(96, 66, 38))


def scene_tariffs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 232, 238))
    base = y + h - 8
    for i, (bh, col) in enumerate([(10, (47, 93, 138)), (18, (120, 120, 120)),
                                   (30, (178, 39, 30)), (22, (22, 35, 63)),
                                   (36, (178, 39, 30))]):
        bx = x + 12 + i * 16
        d.rectangle([bx, base - bh, bx + 11, base], fill=col)
    d.line([(x + 6, base), (x + w - 6, base)], fill=(60, 60, 60), width=1)
    # red up-arrow over the tariff bar (rates rising)
    ax = x + 44
    d.polygon([(ax + 5, base - 36), (ax + 11, base - 29), (ax, base - 29)],
              fill=(178, 39, 30))


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 208, 198))
    for bx, bh in [(6, 22), (26, 30), (48, 18), (70, 26)]:
        d.rectangle([x + bx, y + h - 8 - bh, x + bx + 16, y + h - 8], fill=(90, 88, 84))
    # missiles streaking DOWN on the right side — clear of the place box
    # (top-left) and of the REPORTED pill (bottom-right). Smoke trails above.
    for mx, my in [(112, 20), (125, 16), (152, 14), (168, 16)]:
        d.polygon([(x + mx - 5, y + my - 6), (x + mx, y + my + 10),
                   (x + mx + 5, y + my - 6)], fill=(255, 120, 30))
        d.ellipse([x + mx - 3, y + my - 12, x + mx + 3, y + my - 6],
                  fill=(150, 148, 142))
    # fire glow at the base of the tallest building + smoke drifting right
    d.polygon([(x + 28, y + h - 8), (x + 32, y + h - 20), (x + 36, y + h - 8)],
              fill=(255, 120, 30))
    d.polygon([(x + 30, y + h - 8), (x + 32, y + h - 15), (x + 34, y + h - 8)],
              fill=(255, 200, 90))
    d.ellipse([x + 140, y + 3, x + 150, y + 13], fill=(150, 148, 142))


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h - 14], fill=(176, 204, 224))
    d.rectangle([x, y + h - 14, x + w, y + h], fill=(46, 109, 176))
    d.rounded_rectangle([x + 14, y + h - 34, x + w - 14, y + h - 20], radius=5, fill=(40, 40, 44))
    d.rectangle([x + w - 34, y + 2, x + w - 22, y + 8], fill=(178, 39, 30))
    mx, my = x + w - 52, y + 12
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(mx, my), (mx + 9 * math.cos(a), my + 9 * math.sin(a))], fill=(60, 60, 60), width=2)
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(60, 60, 60))
    # gulls in the sky (clear of the place box) + wave arcs + wake + buoy
    for gx, gy in [(80, 5), (100, 3)]:
        d.line([(x + gx - 4, y + gy + 2), (x + gx, y + gy), (x + gx + 4, y + gy + 2)],
               fill=(60, 60, 60), width=1)
    for wx in (50, 76, 102):
        d.arc([x + wx, y + h - 19, x + wx + 16, y + h - 13], 180, 360,
              fill=(235, 242, 248), width=1)
    for wy in (y + h - 10, y + h - 6, y + h - 3):
        d.line([(x + 24, wy), (x + 92, wy)], fill=(220, 235, 245), width=1)
    d.ellipse([x + 5, y + h - 12, x + 11, y + h - 6], fill=(178, 39, 30))
    d.line([(x + 5, y + h - 9), (x + 11, y + h - 9)], fill=(255, 255, 255), width=1)


def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 48))
    for bx, bh in [(8, 20), (30, 28), (54, 16), (74, 24)]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 16, y + h - 6], fill=(52, 52, 66))
    for fx, fy in [(44, 14), (76, 16), (108, 22)]:
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([(x + fx, y + fy), (x + fx + 8 * math.cos(a), y + fy + 8 * math.sin(a))],
                   fill=(255, 160, 50), width=2)
        d.ellipse([x + fx - 3, y + fy - 3, x + fx + 3, y + fy + 3], fill=(255, 210, 100))
    # smoke drifting above the skyline + fire glow at a building base
    d.ellipse([x + 92, y + 2, x + 100, y + 10], fill=(90, 90, 104))
    d.ellipse([x + 116, y + 0, x + 124, y + 8], fill=(90, 90, 104))
    d.polygon([(x + 34, y + h - 6), (x + 38, y + h - 16), (x + 42, y + h - 6)],
              fill=(255, 140, 40))


def scene_parade(d, x, y, w, h):
    _sky(d, x, y, w, h, (196, 214, 228), (226, 232, 236))
    d.ellipse([x + 8, y + 4, x + 34, y + 14], fill=(150, 150, 150))
    for bx, col in [(30, (178, 39, 30)), (58, (47, 109, 179)), (86, (208, 160, 40)),
                    (114, (30, 125, 50))]:
        d.ellipse([x + bx, y + 10, x + bx + 18, y + 28], fill=col)
        d.line([(x + bx + 9, y + 28), (x + bx + 9, y + h - 6)], fill=(120, 120, 120), width=1)
    # second cloud top-right + skyline strip at the bottom (left side only,
    # clear of the balloon strings and the REPORTED pill)
    d.ellipse([x + 148, y + 4, x + 176, y + 12], fill=(255, 255, 255))
    for bx, bh in [(6, 8), (24, 12), (44, 9)]:
        d.rectangle([x + bx, y + h - 6 - bh, x + bx + 12, y + h - 6], fill=(110, 110, 110))


def scene_ecb(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    d.polygon([(x + 20, y + 8), (x + w - 20, y + 8), (x + w // 2, y + 20)], fill=(90, 84, 70))
    for cx in (30, 52, 74, 96, 118):
        d.rectangle([x + cx, y + 22, x + cx + 8, y + h - 8], fill=(120, 112, 96))
    d.rectangle([x + 16, y + h - 8, x + w - 16, y + h - 4], fill=(90, 84, 70))
    d.line([(x + 12, y + h - 2), (x + w - 12, y + h - 2)], fill=(90, 84, 70), width=1)
    # bigger EU flag: blue field + ring of 5 gold stars
    d.rectangle([x + w - 32, y + 4, x + w - 8, y + 20], fill=(30, 60, 140))
    for ang in (90, 162, 234, 306, 18):
        a = math.radians(ang)
        sx = x + w - 20 + 5 * math.cos(a)
        sy = y + 12 + 5 * math.sin(a)
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 210, 60))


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
    # "NVDA" label under the chip + circuit dots in the corners
    nf = F(F_SANS_B, 8)
    nt = "NVDA"
    d.text((x + (w - nf.getlength(nt)) / 2, y + h // 2 + 15), nt, font=nf,
           fill=(140, 230, 160))
    for dx, dy in [(130, 10), (w - 10, 10), (10, h - 10), (w - 10, h - 10)]:
        d.ellipse([x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2], fill=(140, 230, 160))


def scene_gdp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 244, 240))
    d.line([(x + 8, y + h - 10), (x + w - 8, y + h - 10)], fill=(120, 120, 120), width=1)
    d.line([(x + 8, y + 8), (x + 8, y + h - 10)], fill=(120, 120, 120), width=1)
    pts = [(x + 12, y + h - 16), (x + 34, y + h - 22), (x + 56, y + h - 18),
           (x + 78, y + h - 28), (x + w - 12, y + 10)]
    d.line(pts, fill=(30, 125, 50), width=3)
    d.polygon([(x + w - 22, y + 8), (x + w - 8, y + 8), (x + w - 12, y + 20)], fill=(30, 125, 50))
    # dashed red forecast line (below the actuals) + the 4.3% call-out
    fpts = [(x + 12, y + h - 12), (x + 34, y + h - 15), (x + 56, y + h - 13),
            (x + 78, y + h - 18), (x + w - 12, y + h - 22)]
    for (ax, ay), (bx, by) in zip(fpts, fpts[1:]):
        for t in range(0, 5):
            sx = ax + (bx - ax) * t / 5.0
            sy = ay + (by - ay) * t / 5.0
            ex = ax + (bx - ax) * (t + 0.5) / 5.0
            ey = ay + (by - ay) * (t + 0.5) / 5.0
            d.line([(sx, sy), (ex, ey)], fill=(178, 39, 30), width=1)
    gf = F(F_SANS_B, 9)
    # "4.3%" call-out on a clean cream chip: the green line used to run
    # straight through the digits. The chip (scene background colour) is
    # drawn after the lines so it masks the line behind the text, then the
    # text goes on top. Chip ends 4px clear of the arrowhead (x+w-22).
    d.rectangle([x + w - 56, y + 4, x + w - 26, y + 17], fill=(244, 244, 240))
    d.text((x + w - 54, y + 6), "4.3%", font=gf, fill=(30, 125, 50))


def scene_bangkok(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 206, 190))
    for tx, th in [(14, 26), (34, 32), (56, 22), (96, 18)]:
        d.rectangle([x + tx, y + h - 8 - th, x + tx + 10, y + h - 8], fill=(96, 94, 88))
        d.rectangle([x + tx + 3, y + h - 8 - th - 6, x + tx + 7, y + h - 8 - th], fill=(96, 94, 88))
    # horizontal pipe linking the towers + fire glow at the second tower base
    d.line([(x + 14, y + h - 16), (x + 106, y + h - 16)], fill=(70, 68, 64), width=2)
    d.ellipse([x + 32, y + h - 12, x + 46, y + h - 6], fill=(255, 140, 40))
    # flame + smoke moved right of the place box (they were hidden behind it)
    d.polygon([(x + 126, y + 22), (x + 134, y + 4), (x + 142, y + 22)], fill=(255, 130, 30))
    for sx, sy, r in [(128, 14, 5), (140, 10, 5)]:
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
    for wx in (92, 106, 120, 134, 148):
        d.arc([x + wx, y + 8, x + wx + 10, y + 30], 200, 340, fill=(196, 84, 32), width=2)
    hf = F(F_SANS_B, 10)
    # "2°C" call-out sits BELOW the place-box band (was at y+4, ~2px from
    # the "13 WORLD" box — read as attached). At y+24 it clears the box,
    # the sun rays (end x+42) and the heat waves (start x+92).
    d.text((x + 64, y + 24), "2°C", font=hf, fill=(178, 39, 30))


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
def draw_globe(d, cx, cy, r):
    """Small plain globe anchor for the masthead, centred near lon 60E.
    Plain globe only — no numbers, no pins (user 22:06 WIB 27 Nov)."""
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


# ---------------------------------------------------------------- dotted map
def _seg_cross(p1, p2, p3, p4):
    def _ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])
    return _ccw(p1, p3, p4) != _ccw(p2, p3, p4) and _ccw(p1, p2, p3) != _ccw(p1, p2, p4)


def draw_dot_map(d, x, y, w, h):
    def mx(lon):
        return x + (lon + 180.0) / 360.0 * w
    def my(lat):
        return y + (84.0 - lat) / 140.0 * h
    # land dots: fine grid so coastlines read as real continents
    lon = -180.0
    while lon <= 180.0:
        lat = -57.0
        while lat <= 84.0:
            if _on_land(lon, lat):
                d.ellipse([mx(lon) - 1, my(lat) - 1, mx(lon) + 1, my(lat) + 1],
                          fill=MAP_DOT)
            lat += 2.0
        lon += 2.5
    # pins: region-coloured badges on hand-placed offsets, leader line to
    # the true location dot. Offsets were chosen so no two leader lines
    # cross — verified here at runtime.
    segs = []
    for num, lon, lat in PINS:
        px, py = mx(lon), my(lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(70, 70, 70))
        dx, dy = PIN_OFFSETS[num]
        lx, ly = px + dx, py + dy
        lx = min(max(lx, x + 9), x + w - 9)
        ly = min(max(ly, y + 9), y + h - 9)
        segs.append(((lx, ly), (px, py)))
        d.line([(lx, ly), (px, py)], fill=(120, 120, 120), width=1)
        num_badge(d, lx, ly, num, r=8, size=9, bg=PIN_COLORS[num])
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            if _seg_cross(segs[i][0], segs[i][1], segs[j][0], segs[j][1]):
                warn("map leader lines cross: %d vs %d" % (i + 1, j + 1))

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
    bw = int(tw) + 28
    d.rectangle([x, y, x + bw, y + h], fill=NAVY)
    num_badge(d, x + 12, y + h // 2, num, r=7, size=size - 2)
    d.text((x + 22, y + (h - size) // 2 - 1), place, font=f, fill=(255, 255, 255))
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
        stamp(d, x + w - 52, y + 22, hero["stamp"])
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
        sy += 35


def small_card(d, x, y, w, h, s):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE, width=1)
    sh = 45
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
    df = F(F_SERIF, 10)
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

    # ---- masthead: giant Didone date + small plain globe at right.
    # Globe diameter 42px (r=20, outline included) — measured digit "2"
    # ink height in "2026" is 44px (rows 44..88), so the globe is NOT
    # taller than the "2". Globe centred on the digit band (centre y=66).
    msize = 70
    while msize > 40:
        mf = F(F_DISPLAY, msize)
        if mf.getlength("Thursday 26 November 2026") <= 936:
            break
        msize -= 1
    d.text((X0, 16), "Thursday 26 November 2026", font=mf, fill=INK)
    draw_globe(d, 990, 62, 20)

    # ---- red italic kicker (16px, y=99: 6px clear of the masthead
    # descenders, 5px clear of the tabs — v4's gaps were 4px and 1px)
    kf = F(F_DISPLAY_BI, 16)
    kt = "Drone kills 2 Italians in Kuwait · Tanker fire kills 31 in Cairo · Mine flood traps 26 in West Java"
    d.text(((W - kf.getlength(kt)) / 2, 99), kt, font=kf, fill=RED)

    # ---- region tabs
    tx = X0
    tw = (CW - 2 * (len(TABS) - 1)) // len(TABS)
    for i, (label, col) in enumerate(TABS):
        w = tw if i < len(TABS) - 1 else X1 - tx
        d.rectangle([tx, 128, tx + w, 148], fill=col)
        tf = F(F_SANS_B, 10)
        d.text((tx + (w - tf.getlength(label)) / 2, 133), label, font=tf, fill=(255, 255, 255))
        tx += w + 2

    # ---- dark UTC band (auto-fit so nothing is cut at the edges)
    d.rectangle([X0, 148, X1, 165], fill=NAVY)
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
    mixed_line(d, ux, 150, segs)

    # ---- heroes + sidebar
    hx = X0
    for hero in HEROES:
        hero_card(d, hx, 165, 226, 250, hero)
        hx += 226 + 8
    sidebar(d, hx, 165, X1 - hx, 250)

    # ---- smalls: 2 rows x 5
    col_w = 193
    col_x = [X0, X0 + 200, X0 + 400, X0 + 600, X0 + 800]
    col_wd = [193, 193, 193, 193, X1 - (X0 + 800)]
    for row in range(2):
        y = 421 + row * 126
        for col in range(5):
            s = SMALLS[row * 5 + col]
            small_card(d, col_x[col], y, col_wd[col], 118, s)

    # ---- ALSO bar
    d.rectangle([X0, 671, X1, 687], fill=NAVY)
    af = F(F_SANS_B, 11)
    d.text((X0 + 8, 673), "ALSO ON THURSDAY 26 NOVEMBER", font=af, fill=(255, 255, 255))
    ar = "25 MORE STORIES"
    d.text((X1 - 8 - af.getlength(ar), 673), ar, font=af, fill=(255, 255, 255))

    # ---- ALSO list (3 cols) + dotted map
    col_x3 = [X0, X0 + 219, X0 + 438]
    for ci in range(3):
        entries = ALSO[ci * 9:(ci + 1) * 9]
        for ri, (num, code, city, head, deck) in enumerate(entries):
            also_entry(d, col_x3[ci], 691 + ri * 26, 210, num, code, city, head, deck)
    mx0, my0, mx1, my1 = 670, 687, X1, 927
    d.rectangle([mx0, my0, mx1, my1], fill=MAP_BG, outline=LINE, width=1)
    tf = F(F_SANS_B, 11)
    d.text((mx0 + 8, my0 + 5), "WHERE IT HAPPENED", font=tf, fill=INK)
    sf = F(F_SANS, 9)
    st = "pins = story numbers"
    d.text((mx1 - 8 - sf.getlength(st), my0 + 6), st, font=sf, fill=GREY)
    d.line([(mx0 + 8, my0 + 22), (mx1 - 8, my0 + 22)], fill=LINE, width=1)
    draw_dot_map(d, mx0 + 6, my0 + 26, mx1 - mx0 - 12, my1 - my0 - 32)

    # ---- date check
    d.rectangle([X0, 933, X1, 989], outline=RED, width=2, fill=(253, 238, 234))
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
    ly = 939
    for segs in dc_lines:
        mixed_line(d, X0 + 10, ly, segs)
        ly += 15

    # ---- footer
    ff = F(F_SANS, 10)
    ft = "Sources: Reuters · AP · AFP · BBC · CNN · FT · ONS · NRF · Copernicus · Corrections: none"
    d.text(((W - ff.getlength(ft)) / 2, 994), ft, font=ff, fill=GREY)
    hf2 = F(F_SANS, 9)
    ht = ("HOW SURE: REPORTED = carried by the day's wires or officials · CLAIM = one side's account, "
          "labelled as such · ONGOING = still unfolding · Scenes are drawn illustrations, not photographs.")
    d.text(((W - hf2.getlength(ht)) / 2, 1008), ht, font=hf2, fill=FAINT)

    img.save(OUT)
    print("saved", OUT, "warnings:", len(WARNINGS))
    for wmsg in WARNINGS:
        print("WARN:", wmsg)


if __name__ == "__main__":
    build()
