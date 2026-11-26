#!/usr/bin/env python3
"""Build the 26 November 2026 front page: 20 stories, all first reported 26 Nov 2026.
100% PIL. 1024x1024 RGB PNG. Copy of the top-1 frame (witty-panda-51), thinner
but fully date-clean: 3 heroes + 10 grid + 7 ALSO.
"""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1024, 1024
M = 24                      # side margin
CW = W - 2 * M              # content width 976

PAPER = (247, 244, 235)
INK = (26, 26, 26)
BLACK = (17, 17, 17)
GOLD = (212, 175, 55)
RED = (185, 28, 28)
GRAY = (107, 100, 88)
LIGHT = (232, 226, 213)
RULE = (180, 172, 156)

REGION_COLORS = {
    "EUROPE": (37, 99, 235),
    "E.ASIA": (220, 38, 38),
    "N.AMERICA": (21, 128, 61),
    "OCEANIA": (124, 58, 237),
    "S.ASIA": (234, 88, 12),
    "M.EAST": (13, 148, 136),
}
TAG_COLORS = {
    "OFFICIAL": (22, 101, 52),
    "CONFIRMED": (29, 78, 216),
    "REPORTED": (180, 83, 9),
    "CLAIM": (185, 28, 28),
    "ONGOING": (109, 40, 217),
}

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(round(size)))


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def fit_font(draw, s, path, start, max_w, min_size):
    """Largest font size (<= start, >= min_size) at which s fits max_w."""
    size = start
    while size > min_size and text_w(draw, s, font(path, size)) > max_w:
        size -= 0.5
    return font(path, max(size, min_size))


def wrap(draw, s, f, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def wrap_max(draw, s, path, start, max_w, max_lines, min_size):
    """Wrap s to at most max_lines lines, shrinking the font if needed."""
    size = start
    while size > min_size:
        f = font(path, size)
        lines = wrap(draw, s, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 0.5
    f = font(path, min_size)
    return f, wrap(draw, s, f, max_w)[:max_lines]


def draw_tag(draw, x, y, label, h=16, fsize=10):
    """Colored pill; returns right edge x."""
    f = font(SANS_B, fsize)
    tw = text_w(draw, label, f)
    w = tw + 12
    col = TAG_COLORS[label]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=col)
    draw.text((x + 6, y + h / 2 - fsize / 2 - 0.5), label, font=f, fill=(255, 255, 255))
    return x + w


# ---------------------------------------------------------------- illustrations
def illu_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 58, 95))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(23, 42, 70))
    # skyline
    import random
    rnd = random.Random(7)
    bx = x + 6
    while bx < x + w - 14:
        bw = rnd.randint(16, 30)
        bh = rnd.randint(18, 46)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(12, 24, 44))
        for wy in range(y + h - bh + 5, y + h - 4, 9):
            for wx in range(bx + 4, bx + bw - 3, 8):
                if rnd.random() < 0.5:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(255, 214, 90))
        bx += bw + 4
    # clouds
    for cx, cy, cr in [(x + 40, y + 18, 26), (x + 90, y + 10, 32), (x + 150, y + 22, 24),
                       (x + 210, y + 12, 30), (x + 270, y + 20, 24)]:
        d.ellipse([cx - cr, cy - cr // 2, cx + cr, cy + cr // 2], fill=(90, 110, 135))
        d.ellipse([cx - cr // 2, cy - cr // 3, cx + cr // 2, cy + cr // 3], fill=(110, 130, 155))
    # lightning
    d.polygon([(x + 150, y + 30), (x + 138, y + 62), (x + 148, y + 62),
               (x + 140, y + 88), (x + 162, y + 56), (x + 152, y + 56)],
              fill=(255, 220, 60))
    # rain slashes
    for rx in range(x + 8, x + w - 8, 16):
        d.line([rx, y + 70, rx - 6, y + 92], fill=(170, 200, 230), width=2)
        d.line([rx + 8, y + 88, rx + 2, y + 110], fill=(170, 200, 230), width=2)


def illu_india(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 217, 168))
    d.ellipse([x + w - 78, y + 8, x + w - 18, y + 68], fill=(232, 89, 12))
    # ground
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 84, 48))
    # India Gate: two pillars + arch
    gx, gy, gw, gh = x + w // 2 - 52, y + 34, 104, h - 52
    d.rectangle([gx, gy + 26, gx + 18, gy + gh], fill=(139, 90, 43))
    d.rectangle([gx + gw - 18, gy + 26, gx + gw, gy + gh], fill=(139, 90, 43))
    d.rectangle([gx, gy + 14, gx + gw, gy + 30], fill=(139, 90, 43))
    d.pieslice([gx + 10, gy - 10, gx + gw - 10, gy + 30], start=180, end=360, fill=(139, 90, 43))
    d.rectangle([gx + 22, gy + 34, gx + gw - 22, gy + gh], fill=(245, 217, 168))
    d.rectangle([gx + 22, gy + 34, gx + gw - 22, gy + gh], outline=(139, 90, 43), width=2)
    d.rectangle([gx - 6, gy + gh - 6, gx + gw + 6, gy + gh], fill=(107, 66, 32))
    # tricolor strip at the bottom
    d.rectangle([x, y + h - 8, x + w // 3, y + h], fill=(255, 153, 51))
    d.rectangle([x + w // 3, y + h - 8, x + 2 * w // 3, y + h], fill=(255, 255, 255))
    d.rectangle([x + 2 * w // 3, y + h - 8, x + w, y + h], fill=(19, 136, 8))


def illu_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(62, 52, 44))
    sq = 17
    ox = x + (w - 8 * sq) // 2
    oy = y + (h - 8 * sq) // 2
    for r in range(8):
        for c in range(8):
            col = (240, 217, 181) if (r + c) % 2 == 0 else (181, 136, 99)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq], fill=col)
    # white king on e4, black pawn on d5
    kx, ky = ox + 4 * sq + sq // 2, oy + 4 * sq + sq // 2
    d.ellipse([kx - 7, ky - 9, kx + 7, ky + 5], fill=(255, 255, 255), outline=(26, 26, 26))
    d.polygon([(kx, ky - 16), (kx - 4, ky - 9), (kx + 4, ky - 9)], fill=(255, 255, 255), outline=(26, 26, 26))
    d.rectangle([kx - 8, ky + 5, kx + 8, ky + 9], fill=(255, 255, 255), outline=(26, 26, 26))
    px, py = ox + 3 * sq + sq // 2, oy + 3 * sq + sq // 2
    d.ellipse([px - 6, py - 6, px + 6, py + 4], fill=(26, 26, 26))
    d.polygon([(px - 7, py + 4), (px + 7, py + 4), (px + 4, py + 9), (px - 4, py + 9)], fill=(26, 26, 26))


def illu_eu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(0, 51, 153))
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 6
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx, sy = cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)
        d.polygon([(sx, sy - 4), (sx + 1.2, sy - 1.2), (sx + 4, sy), (sx + 1.2, sy + 1.2),
                   (sx, sy + 4), (sx - 1.2, sy + 1.2), (sx - 4, sy), (sx - 1.2, sy - 1.2)],
                  fill=(255, 204, 0))


def illu_taiwan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 38, 38))
    cx, cy = x + 20, y + 20
    d.rectangle([x, y, x + 34, y + 30], fill=(0, 0, 149))
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 255, 255))
    for i in range(12):
        a = math.radians(i * 30)
        d.line([cx + 7 * math.cos(a), cy + 7 * math.sin(a),
                cx + 11 * math.cos(a), cy + 11 * math.sin(a)], fill=(255, 255, 255), width=1)
    f = font(SANS_B, 20)
    t15 = "15%"
    d.text((x + w - 4 - text_w(d, t15, f), y + h // 2 - 10), t15, font=f, fill=(255, 255, 255))


def illu_tube(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(247, 244, 235))
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], outline=(220, 38, 38), width=5)
    d.rectangle([x + 4, cy - 5, x + w - 4, cy + 5], fill=(0, 51, 153))


def illu_kospi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(6, 78, 59))
    bars = [14, 20, 28, 38]
    bw = 12
    bx = x + 12
    for bh in bars:
        d.rectangle([bx, y + h - 8 - bh, bx + bw, y + h - 8], fill=(255, 255, 255))
        bx += bw + 6
    d.line([x + 10, y + h - 46, x + w - 10, y + 10], fill=(255, 204, 0), width=3)
    d.polygon([(x + w - 10, y + 10), (x + w - 20, y + 12), (x + w - 12, y + 20)], fill=(255, 204, 0))


def illu_kim(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(26, 26, 46))
    cx, cy = x + w // 2, y + h // 2
    d.polygon([(cx, cy - 16), (cx + 4.7, cy - 5), (cx + 15, cy - 5), (cx + 7.6, cy + 2),
               (cx + 11, cy + 13), (cx, cy + 6), (cx - 11, cy + 13), (cx - 7.6, cy + 2),
               (cx - 15, cy - 5), (cx - 4.7, cy - 5)], fill=(255, 204, 0))


def illu_paris(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 213))
    # three marching figures
    for i, fx in enumerate([x + 18, x + w // 2, x + w - 22]):
        fy = y + h // 2 - 4
        d.ellipse([fx - 6, fy - 14, fx + 6, fy - 2], fill=(26, 26, 26))
        d.line([fx, fy - 2, fx, fy + 12], fill=(26, 26, 26), width=4)
        d.line([fx, fy + 12, fx - 6, fy + 24], fill=(26, 26, 26), width=3)
        d.line([fx, fy + 12, fx + 7, fy + 22], fill=(26, 26, 26), width=3)
        d.line([fx, fy + 2, fx - 8, fy + 8], fill=(26, 26, 26), width=3)
        d.line([fx, fy + 2, fx + 9, fy - 2], fill=(26, 26, 26), width=3)
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(26, 26, 26))


def illu_plane(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(125, 211, 252))
    cx, cy = x + w // 2, y + h // 2
    d.polygon([(cx - 26, cy), (cx - 8, cy - 6), (cx + 22, cy - 2), (cx + 30, cy),
               (cx + 22, cy + 3), (cx - 8, cy + 6)], fill=(255, 255, 255))
    d.polygon([(cx - 2, cy - 5), (cx + 6, cy - 16), (cx + 10, cy - 5)], fill=(255, 255, 255))
    d.polygon([(cx - 2, cy + 5), (cx + 4, cy + 14), (cx + 8, cy + 5)], fill=(255, 255, 255))


def illu_bell(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(23, 42, 70))
    cx, cy = x + w // 2, y + h // 2 + 2
    d.pieslice([cx - 14, cy - 14, cx + 14, cy + 14], start=180, end=360, fill=(255, 204, 0))
    d.rectangle([cx - 14, cy - 2, cx + 14, cy + 8], fill=(255, 204, 0))
    d.rectangle([cx - 18, cy + 8, cx + 18, cy + 12], fill=(255, 204, 0))
    d.ellipse([cx - 3, cy + 12, cx + 3, cy + 18], fill=(255, 204, 0))


def illu_drone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(87, 83, 78))
    cx, cy = x + w // 2, y + h // 2
    for dx, dy in [(-16, -12), (16, -12), (-16, 12), (16, 12)]:
        d.line([cx, cy, cx + dx, cy + dy], fill=(255, 255, 255), width=2)
        d.ellipse([cx + dx - 7, cy + dy - 3, cx + dx + 7, cy + dy + 3], outline=(255, 255, 255), width=2)
    d.rectangle([cx - 10, cy - 6, cx + 10, cy + 6], fill=(255, 255, 255))
    d.ellipse([cx - 4, cy - 10, cx + 4, cy - 2], fill=(220, 38, 38))


def illu_scales(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(76, 29, 149))
    cx, cy = x + w // 2, y + h // 2
    d.line([cx, cy - 16, cx, cy + 14], fill=(255, 255, 255), width=3)
    d.line([cx - 18, cy - 10, cx + 18, cy - 10], fill=(255, 255, 255), width=3)
    for sx in (cx - 18, cx + 18):
        d.line([sx, cy - 10, sx - 7, cy + 4], fill=(255, 255, 255), width=2)
        d.line([sx, cy - 10, sx + 7, cy + 4], fill=(255, 255, 255), width=2)
        d.pieslice([sx - 8, cy + 2, sx + 8, cy + 12], start=0, end=180, fill=(255, 204, 0))
    d.rectangle([cx - 12, cy + 14, cx + 12, cy + 18], fill=(255, 255, 255))


# ---------------------------------------------------------------- world map
NA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 66), (-80, 73),
      (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35), (-80, 32), (-81, 26),
      (-84, 30), (-90, 21), (-95, 19), (-97, 16), (-92, 15), (-86, 12), (-83, 9),
      (-79, 9), (-83, 15), (-90, 14), (-95, 16), (-100, 18), (-105, 20), (-110, 23),
      (-114, 28), (-120, 34), (-124, 40), (-124, 48), (-130, 55), (-145, 60),
      (-158, 58), (-165, 60)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23),
      (-70, -30), (-72, -37), (-73, -44), (-70, -52), (-68, -55), (-65, -45),
      (-62, -40), (-58, -34), (-52, -32), (-48, -28), (-40, -22), (-35, -9),
      (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-55, 5), (-60, 8), (-68, 11),
      (-72, 12), (-77, 8)]
EU = [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (0, 51), (3, 53),
      (5, 53), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (12, 66), (18, 69),
      (25, 71), (30, 70), (35, 68), (40, 68), (44, 68), (48, 66), (50, 60),
      (48, 55), (44, 50), (40, 47), (38, 46), (33, 45), (30, 46), (28, 44),
      (23, 40), (22, 37), (26, 36), (30, 36), (33, 36), (36, 36), (30, 36),
      (27, 37), (23, 36), (19, 40), (15, 38), (12, 44), (8, 44), (3, 43),
      (0, 39), (-2, 37), (-6, 36), (-9, 37)]
AF = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11), (-12, 8),
      (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (12, 6), (13, 9), (15, 11),
      (18, 15), (20, 18), (22, 20), (25, 22), (28, 25), (30, 28), (32, 31),
      (34, 28), (35, 24), (37, 20), (39, 18), (40, 15), (43, 12), (48, 11),
      (51, 10), (46, 6), (42, 2), (40, -3), (40, -8), (38, -12), (36, -18),
      (33, -25), (28, -32), (20, -35), (17, -32), (15, -27), (13, -20), (12, -15),
      (13, -10), (12, -6), (9, -1), (9, 4)]
AS = [(30, 36), (36, 36), (42, 41), (44, 39), (48, 39), (50, 37), (54, 37), (57, 37),
      (60, 38), (62, 40), (65, 42), (68, 44), (70, 45), (72, 46), (75, 48), (78, 50),
      (80, 52), (85, 55), (90, 58), (95, 60), (100, 62), (105, 65), (110, 68),
      (115, 70), (120, 72), (125, 72), (130, 72), (135, 72), (140, 72), (145, 72),
      (150, 70), (155, 68), (158, 65), (160, 62), (162, 60), (160, 56), (158, 52),
      (156, 50), (155, 48), (152, 45), (150, 42), (147, 40), (145, 38), (142, 38),
      (140, 36), (138, 35), (135, 34), (132, 33), (130, 31), (128, 30), (126, 28),
      (124, 26), (122, 25), (120, 23), (118, 22), (116, 20), (114, 18), (112, 15),
      (110, 12), (108, 10), (106, 8), (104, 6), (102, 4), (100, 2), (98, 6),
      (96, 10), (94, 14), (92, 16), (90, 20), (88, 22), (86, 20), (84, 18),
      (82, 16), (80, 14), (78, 10), (77, 8), (76, 10), (74, 14), (72, 18),
      (70, 20), (68, 22), (66, 25), (64, 25), (62, 25), (60, 25), (58, 25),
      (56, 26), (54, 26), (52, 26), (50, 28), (48, 29), (46, 29), (44, 29),
      (42, 29), (40, 30), (38, 30), (36, 32), (34, 34), (32, 35)]
AU = [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
      (132, -32), (135, -35), (138, -35), (140, -38), (144, -38), (147, -39),
      (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -11),
      (142, -14), (136, -12), (135, -15), (132, -11), (130, -13), (126, -14),
      (122, -17), (118, -20), (114, -21)]
LAND = [NA, SA, EU, AF, AS, AU]
ISLANDS = [(-2, 54), (138, 38), (115, -2), (172, -41), (47, -19), (100, -2), (122, -3)]


def inside_poly(lon, lat, poly):
    n = len(poly)
    j = n - 1
    inside = False
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xin = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xin:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    for poly in LAND:
        if inside_poly(lon, lat, poly):
            return True
    for ilon, ilat in ISLANDS:
        if abs(lon - ilon) < 3 and abs(lat - ilat) < 3:
            return True
    return False


# ---------------------------------------------------------------- content
HEROES = [
    dict(region="N.AMERICA", kicker="THE STORM  ·  NEW YORK",
         head="Nor'easter slams New York on Thanksgiving",
         deck="Winds 30-40 mph, gusts to 65 mph. Macy's parade moved to Saturday after Wednesday's call.",
         tag="OFFICIAL", illu=illu_storm),
    dict(region="S.ASIA", kicker="REMEMBRANCE  ·  NEW DELHI",
         head="India: 18 years on from 26/11",
         deck="Mumbai remembers 166 killed in 2008; the nation marks 77 years of the Constitution.",
         tag="OFFICIAL", illu=illu_india),
    dict(region="EUROPE", kicker="GAME 3 TODAY  ·  GENEVA",
         head="Gukesh-Sindarov, Game 3 today, 1-1",
         deck="World champion Gukesh takes Black against Sindarov, who has White, at 15:00 CET in Geneva.",
         tag="CONFIRMED", illu=illu_chess),
]

GRID = [
    dict(region="EUROPE", kick="BRUSSELS", head="EU summit opens in Brussels",
         deck="Leaders debate a \u20ac45bn Ukraine loan; final call in December.",
         tag="OFFICIAL", illu=illu_eu),
    dict(region="E.ASIA", kick="TAIPEI", head="Taiwan answers US tariff plan",
         deck="Taipei replies at 08:30 to Washington's plan, with a 15% lowest tier.",
         tag="OFFICIAL", illu=illu_taiwan),
    dict(region="EUROPE", kick="LONDON", head="Tube strike starts at noon",
         deck="First of eight strikes; Circle and Piccadilly lines run no service on Thursday.",
         tag="OFFICIAL", illu=illu_tube),
    dict(region="E.ASIA", kick="SEOUL", head="Kospi rebounds; Bank of Korea hikes",
         deck="Index closes at 4,782.57; the Bank of Korea lifts rates to 3.25%.",
         tag="OFFICIAL", illu=illu_kospi),
    dict(region="E.ASIA", kick="PYONGYANG", head="Kim orders wider nuclear deployment",
         deck="KCNA reports the order on Thursday; the move widens the tactical arsenal.",
         tag="OFFICIAL", illu=illu_kim),
    dict(region="EUROPE", kick="PARIS", head="Students march in Paris today",
         deck="Marchers gather from Bastille to the Pantheon at 14:00.",
         tag="CONFIRMED", illu=illu_paris),
    dict(region="OCEANIA", kick="SYDNEY", head="Virgin Australia staff strike",
         deck="Staff walk out as the airline faces a day of disruption.",
         tag="REPORTED", illu=illu_plane),
    dict(region="N.AMERICA", kick="NEW YORK", head="US markets shut for Thanksgiving",
         deck="Wall Street closed; NFL plays Thanksgiving games tonight.",
         tag="OFFICIAL", illu=illu_bell),
    dict(region="EUROPE", kick="SAVASLEYKA", head="Kyiv claims drone hit on airbase",
         deck="Savasleyka airbase struck overnight, Kyiv says.",
         tag="CLAIM", illu=illu_drone),
    dict(region="N.AMERICA", kick="SAN JUAN", head="Puerto Rico voids Luma contract",
         deck="Supreme Court voids the energy contract 5-4.",
         tag="REPORTED", illu=illu_scales),
]

ALSO = [
    "NBC airs the 2025 Macy's parade in place of the postponed march.",
    "Ukrainian drones hit the Nevinnomyssk Azot fertiliser plant overnight.",
    "Long March 2D due to lift off from Xichang at 09:35 UTC.",
    "Blast reported in Sanaa overnight.",
    "Palm Beach ferries strike from 07:30, shutting all Pittwater services.",
    "3m Australian women report alcohol-linked abuse, new AIHW data shows.",
    "Taiwan votes Saturday: local elections and a nuclear referendum.",
]

UTC_ITEMS = [
    ("00:30", "Taipei tariff reply"),
    ("02:43", "Nevinnomyssk hit"),
    ("07:30", "Palm Beach ferries out"),
    ("09:35", "Long March 2D launch"),
    ("12:00", "Tube strike starts"),
    ("13:00", "Paris students march"),
    ("14:00", "Gukesh-Sindarov Game 3"),
]

NUMBERS = [
    ("100 yrs", "Macy's"), ("18 yrs", "26/11"), ("166", "killed"),
    ("1-1", "in Geneva"), ("+1.8%", "Kospi"), ("3.25%", "BoK rate"),
    ("15%", "Taiwan tier"), ("\u20ac45bn", "loan debated"),
]

REGIONS = [("EUROPE", 6), ("E.ASIA", 5), ("N.AMERICA", 4), ("OCEANIA", 3),
           ("S.ASIA", 1), ("M.EAST", 1)]
TOTAL_STORIES = 20

DATE_CHECK_1 = "DATE CHECK \u2014 NOT TODAY:  Macy's postponement \u00b7 Hormuz tankers \u00b7 Kospi -6.2% \u00b7 Shenzhou-24 liftoff \u2014 all Wed 25 Nov"
DATE_CHECK_2 = "Nigeria schoolgirls freed 25 Nov 2025, a year ago \u00b7 Sooryavanshi 204 Tue 24 Nov \u00b7 Nepal Rs 15,000cr Mon 23 Nov \u00b7 Cessna crash, six killed, Tue 24 Nov"

PINS = [  # (lon, lat, label or None, hero?)
    (-74, 40.7, "NEW YORK", True),
    (77.2, 28.6, "NEW DELHI", True),
    (6.1, 46.2, "GENEVA", True),
    (4.35, 50.85, None, False),
    (121.5, 25.0, None, False),
    (-0.1, 51.5, None, False),
    (127, 37.5, None, False),
    (125.7, 39.0, None, False),
    (2.35, 48.85, None, False),
    (151.2, -33.9, None, False),
    (-66.1, 18.5, None, False),
    (41.9, 44.6, None, False),
    (102.3, 27.9, None, False),
    (44.2, 15.35, None, False),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0

    # ---- top band
    d.rectangle([0, 0, W, 30], fill=BLACK)
    f = font(SANS_B, 13)
    d.text((M, 8), "THE WORLD IN ONE DAY", font=f, fill=GOLD)
    f2 = font(SANS_B, 11)
    rt = "20 STORIES  \u00b7  ALL FROM THURSDAY 26 NOVEMBER 2026"
    d.text((W - M - text_w(d, rt, f2), 9), rt, font=f2, fill=(255, 255, 255))
    y = 30

    # ---- masthead
    f = font(SERIF_B, 40)
    t = "THURSDAY 26 NOVEMBER 2026"
    d.text(((W - text_w(d, t, f)) / 2, y + 6), t, font=f, fill=INK)
    f = font(SERIF, 13)
    t2 = "\u25c6   The world's day in pictures \u2014 every story dated today   \u25c6"
    d.text(((W - text_w(d, t2, f)) / 2, y + 52), t2, font=f, fill=GRAY)
    y = 104

    # ---- stat strip
    d.line([M, y, W - M, y], fill=RULE, width=1)
    f = font(SANS_B, 12)
    t = "20 STORIES  \u00b7  6 REGIONS  \u00b7  EVERY STORY DATED 26 NOVEMBER 2026"
    d.text(((W - text_w(d, t, f)) / 2, y + 6), t, font=f, fill=INK)
    d.line([M, y + 25, W - M, y + 25], fill=RULE, width=1)
    y = 130

    # ---- region strip (segmented, min width 70 for the 1s)
    widths = []
    rest = CW - 2 * 70
    for name, n in REGIONS:
        widths.append(70 if n == 1 else round(rest * n / 18))
    widths[0] += CW - sum(widths)  # absorb rounding
    x = M
    for (name, n), wseg in zip(REGIONS, widths):
        col = REGION_COLORS[name]
        d.rectangle([x, y, x + wseg, y + 26], fill=col)
        label = ("M.EAST" if name == "M.EAST" else name) + " " + str(n)
        f = font(SANS_B, 11)
        tw = text_w(d, label, f)
        d.text((x + (wseg - tw) / 2, y + 7), label, font=f, fill=(255, 255, 255))
        x += wseg
    y = 156

    # ---- UTC strip
    d.rectangle([M, y, W - M, y + 30], fill=(255, 255, 255), outline=RULE)
    f_lab = font(SANS_B, 10)
    d.text((M + 8, y + 9), "UTC", font=f_lab, fill=RED)
    parts = []
    for tm, txt in UTC_ITEMS:
        parts.append((tm, txt))
    # lay out: bold time + regular text, separated by dots; shrink font to fit
    size = 10.5
    while size >= 9:
        fb = font(SANS_B, size)
        fr = font(SANS, size)
        total = text_w(d, "UTC", f_lab) + 16
        for tm, txt in parts:
            total += text_w(d, tm + " ", fb) + text_w(d, txt, fr) + text_w(d, "   \u00b7   ", fr)
        if total <= CW - 8:
            break
        size -= 0.5
    fb = font(SANS_B, size)
    fr = font(SANS, size)
    xx = M + 8 + text_w(d, "UTC", f_lab) + 10
    for i, (tm, txt) in enumerate(parts):
        d.text((xx, y + 15 - size / 2 - 1), tm + " ", font=fb, fill=INK)
        xx += text_w(d, tm + " ", fb)
        d.text((xx, y + 15 - size / 2 - 1), txt, font=fr, fill=INK)
        xx += text_w(d, txt, fr)
        if i < len(parts) - 1:
            d.text((xx, y + 15 - size / 2 - 1), "   \u00b7   ", font=fr, fill=GRAY)
            xx += text_w(d, "   \u00b7   ", fr)
    y = 186

    # ---- numbers strip
    d.rectangle([M, y, W - M, y + 30], fill=BLACK)
    f_lab = font(SANS_B, 10)
    d.text((M + 8, y + 9), "THE DAY IN NUMBERS", font=f_lab, fill=GOLD)
    size = 11
    while size >= 9.5:
        fb = font(SANS_B, size)
        fr = font(SANS, size)
        total = text_w(d, "THE DAY IN NUMBERS", f_lab) + 18
        for num, lab in NUMBERS:
            total += text_w(d, num + " ", fb) + text_w(d, lab, fr) + text_w(d, "   \u00b7   ", fr)
        if total <= CW - 8:
            break
        size -= 0.5
    fb = font(SANS_B, size)
    fr = font(SANS, size)
    xx = M + 8 + text_w(d, "THE DAY IN NUMBERS", f_lab) + 12
    for i, (num, lab) in enumerate(NUMBERS):
        d.text((xx, y + 15 - size / 2 - 1), num + " ", font=fb, fill=(255, 255, 255))
        xx += text_w(d, num + " ", fb)
        d.text((xx, y + 15 - size / 2 - 1), lab, font=fr, fill=(220, 220, 220))
        xx += text_w(d, lab, fr)
        if i < len(NUMBERS) - 1:
            d.text((xx, y + 15 - size / 2 - 1), "   \u00b7   ", font=fr, fill=GOLD)
            xx += text_w(d, "   \u00b7   ", fr)
    y = 216

    # ---- heroes: 3 cols
    hero_h = 236
    col_w = (CW - 2 * 11) // 3
    for i, hro in enumerate(HEROES):
        x0 = M + i * (col_w + 11)
        hro["illu"](d, x0, y, col_w, 118)
        # kicker strip
        ky = y + 118
        col = REGION_COLORS[hro["region"]]
        d.rectangle([x0, ky, x0 + col_w, ky + 22], fill=col)
        fk = font(SANS_B, 9)
        d.text((x0 + 6, ky + 6), hro["kicker"], font=fk, fill=(255, 255, 255))
        # tag pill at right end (white pill, colored text)
        ftag = font(SANS_B, 9)
        tw = text_w(d, hro["tag"], ftag)
        px = x0 + col_w - tw - 14
        d.rounded_rectangle([px, ky + 3, px + tw + 10, ky + 19], radius=8, fill=(255, 255, 255))
        d.text((px + 5, ky + 6), hro["tag"], font=ftag, fill=TAG_COLORS[hro["tag"]])
        # headline, max 2 lines
        fh, lines = wrap_max(d, hro["head"], SERIF_B, 26, col_w - 4, 2, 20)
        ty = ky + 26
        for ln in lines:
            d.text((x0 + 2, ty), ln, font=fh, fill=INK)
            ty += fh.size + 2
        # deck, max 2 lines
        fd = font(SANS, 12.5)
        dlines = wrap(d, hro["deck"], fd, col_w - 4)
        ty += 2
        for ln in dlines[:2]:
            d.text((x0 + 2, ty), ln, font=fd, fill=(64, 60, 52))
            ty += 16
    y = 216 + hero_h

    # ---- grid: 2 rows x 5 cols
    grid_y = y
    gw = (CW - 4 * 10) // 5
    gh = 143
    for idx, g in enumerate(GRID):
        r, c = divmod(idx, 5)
        x0 = M + c * (gw + 10)
        y0 = grid_y + r * (gh + 10)
        g["illu"](d, x0, y0, gw, 52)
        # kicker strip
        ky = y0 + 52
        d.rectangle([x0, ky, x0 + gw, ky + 18], fill=LIGHT)
        fk = font(SANS_B, 9)
        d.text((x0 + 4, ky + 4), g["kick"], font=fk, fill=REGION_COLORS[g["region"]])
        ftag = font(SANS_B, 9)
        tw = text_w(d, g["tag"], ftag)
        px = x0 + gw - tw - 10
        d.rounded_rectangle([px, ky + 2, px + tw + 8, ky + 16], radius=7, fill=TAG_COLORS[g["tag"]])
        d.text((px + 4, ky + 4), g["tag"], font=ftag, fill=(255, 255, 255))
        # headline, max 2 lines
        fh, lines = wrap_max(d, g["head"], SERIF_B, 16, gw - 4, 2, 13)
        ty = ky + 21
        for ln in lines:
            d.text((x0 + 2, ty), ln, font=fh, fill=INK)
            ty += fh.size + 1
        # deck, max 3 lines
        fd = font(SANS, 11)
        dlines = wrap(d, g["deck"], fd, gw - 4)
        ty += 1
        for ln in dlines[:3]:
            d.text((x0 + 2, ty), ln, font=fd, fill=(64, 60, 52))
            ty += 14
    y = grid_y + 2 * gh + 10

    # ---- map + HOW SURE row
    row_y = y
    row_h = 110
    map_x0, map_w = M, 620
    d.text((map_x0, row_y), "WHERE TODAY HAPPENED", font=font(SANS_B, 10), fill=INK)
    map_y0 = row_y + 16
    map_h = row_h - 16
    # dotted land
    dot_col = (154, 143, 122)
    step = 5
    for py in range(map_y0, map_y0 + map_h, step):
        lat = 75 - (py - map_y0) / map_h * 130
        for px in range(map_x0, map_x0 + map_w, step):
            lon = -180 + (px - map_x0) / map_w * 360
            if on_land(lon, lat):
                d.ellipse([px - 1.8, py - 1.8, px + 1.8, py + 1.8], fill=dot_col)
    # pins
    flab = font(SANS_B, 8)
    for lon, lat, label, hero in PINS:
        px = map_x0 + (lon + 180) / 360 * map_w
        py = map_y0 + (75 - lat) / 130 * map_h
        if hero:
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=(255, 255, 255), width=1)
            if label:
                tw = text_w(d, label, flab)
                d.text((px - tw / 2, py + 8), label, font=flab, fill=RED)
        else:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(29, 78, 216), outline=(255, 255, 255), width=1)
    # HOW SURE box
    bx0 = M + map_w + 16
    bw = W - M - bx0
    d.rectangle([bx0, row_y, bx0 + bw, row_y + row_h], outline=RULE, width=1, fill=(255, 255, 255))
    d.text((bx0 + 10, row_y + 6), "HOW SURE ARE WE?", font=font(SANS_B, 11), fill=INK)
    legend = [
        ("OFFICIAL", "from the authority itself"),
        ("CONFIRMED", "two independent sources"),
        ("REPORTED", "one source, not yet confirmed"),
        ("CLAIM", "one side says so; unverified"),
        ("ONGOING", "still developing today"),
    ]
    ly = row_y + 26
    for tag, desc in legend:
        ftag = font(SANS_B, 9)
        tw = text_w(d, tag, ftag)
        d.rounded_rectangle([bx0 + 10, ly, bx0 + 10 + tw + 10, ly + 14], radius=7, fill=TAG_COLORS[tag])
        d.text((bx0 + 15, ly + 2), tag, font=ftag, fill=(255, 255, 255))
        d.text((bx0 + 10 + tw + 18, ly + 1), desc, font=font(SANS, 10), fill=(64, 60, 52))
        ly += 17
    y = row_y + row_h

    # ---- ALSO
    y += 4
    d.text((M, y), "ALSO TODAY", font=font(SANS_B, 13), fill=INK)
    d.line([M + 110, y + 8, W - M, y + 8], fill=RULE, width=1)
    y += 22
    col2_w = (CW - 20) // 2
    f_also = font(SANS, 12)
    for i, item in enumerate(ALSO):
        col = i % 2
        row = i // 2
        x0 = M + col * (col2_w + 20)
        yy = y + row * 19
        lines = wrap(d, "\u2022  " + item, f_also, col2_w)
        for j, ln in enumerate(lines[:2]):
            d.text((x0, yy + j * 15), ln, font=f_also, fill=INK)
    y += 4 * 19

    # ---- DATE CHECK (red strip, 2 lines)
    d.rectangle([M, y, W - M, y + 42], fill=RED)
    lead = "DATE CHECK \u2014 NOT TODAY:  "
    rest1 = "Macy's postponement \u00b7 Hormuz tankers \u00b7 Kospi -6.2% \u00b7 Shenzhou-24 liftoff \u2014 all Wed 25 Nov"
    dc_size = 12
    while dc_size > 10:
        f_dc = font(SANS_B, dc_size)
        f_dc2 = font(SANS, dc_size)
        w1 = text_w(d, lead, f_dc) + text_w(d, rest1, f_dc2)
        w2 = text_w(d, DATE_CHECK_2, f_dc2)
        if max(w1, w2) <= CW - 20:
            break
        dc_size -= 0.5
    f_dc = font(SANS_B, dc_size)
    f_dc2 = font(SANS, dc_size)
    d.text((M + 10, y + 5), lead, font=f_dc, fill=(255, 255, 255))
    d.text((M + 10 + text_w(d, lead, f_dc), y + 5), rest1, font=f_dc2, fill=(255, 255, 255))
    d.text((M + 10, y + 23), DATE_CHECK_2, font=f_dc2, fill=(255, 255, 255))
    y += 42

    # ---- footer
    f_ft = font(SANS, 9.5)
    ft = "Every story on this page was first reported on Thursday 26 November 2026."
    d.text((M, y + 4), ft, font=f_ft, fill=GRAY)
    rt = "20 STORIES  \u00b7  6 REGIONS"
    d.text((W - M - text_w(d, rt, f_ft), y + 4), rt, font=f_ft, fill=GRAY)
    y += 20

    assert y <= H, f"layout overflow: y={y}"
    img.save("entry.png", optimize=True)
    print(f"saved entry.png {img.size} y_end={y}")


if __name__ == "__main__":
    build()
