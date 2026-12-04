#!/usr/bin/env python3
"""Render the Dec 4 2026 broadsheet (news-image-20261204).

Draws the whole page with PIL from stories.json: masthead, date headline,
UTC strip, lead story with visit timeline, world map with pins, 12 story
cards with flat drawn scenes, dense also-list, date check and legend.
Output is a JPEG (written to entry.png, as the bounty allows JPEG bytes
under that name) so the file stays near the winners' ~160 KB size.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "stories.json")))

W, H = 1024, 1024
NAVY = (20, 38, 74)
NAVY_D = (13, 26, 52)
PAPER = (247, 242, 231)
CARD = (255, 253, 246)
RED = (176, 30, 36)
GOLD = (201, 162, 39)
INK = (24, 24, 24)
GREY = (90, 90, 86)
LINE = (60, 60, 60)
SEA = (214, 230, 241)
LAND = (232, 220, 195)
LAND_LN = (150, 135, 100)
TAGC = {"OFFICIAL": (29, 78, 216), "CONFIRMED": (21, 128, 61),
        "REPORTED": (180, 83, 9), "CLAIM": (185, 28, 28)}

FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"

def font(name, size):
    return ImageFont.truetype(os.path.join(FL, name), size)

F_SERIF = lambda s: font("LiberationSerif-Bold.ttf", s)
F_SANS = lambda s: font("LiberationSans-Regular.ttf", s)
F_SANSB = lambda s: font("LiberationSans-Bold.ttf", s)
F_SERIF_R = lambda s: font("LiberationSerif-Regular.ttf", s)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
WARN = []

def text_w(s, f):
    return d.textlength(s, font=f)

def wrap(s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(t, f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def draw_text(x, y, s, f, fill=INK, anchor="la"):
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

def pill(x_right, y, label, color, f):
    tw = text_w(label, f)
    w = int(tw) + 12
    x = x_right - w
    d.rounded_rectangle([x, y, x_right, y + 16], radius=3, fill=color)
    draw_text(x + 6, y + 3, label, f, fill=(255, 255, 255))
    return x

def num_badge(x, y, n, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=NAVY, outline=(255, 255, 255), width=2)
    draw_text(x + r, y + r, str(n), F_SANSB(12), fill=(255, 255, 255), anchor="mm")

# ---------------------------------------------------------------- scenes
def scene(kind, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(191, 217, 234))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 140, 110))
    cx = x + w // 2
    if kind == "capitol":
        d.ellipse([x + w - 34, y + 4, x + w - 14, y + 24], fill=(255, 230, 130))
        d.rectangle([cx - 52, y + 22, cx + 52, y + h - 12], fill=(245, 244, 238))
        d.pieslice([cx - 22, y + 2, cx + 22, y + 30], 180, 360, fill=(245, 244, 238))
        d.rectangle([cx - 2, y - 2, cx + 2, y + 6], fill=(120, 30, 30))
        for i in range(-2, 3):
            d.rectangle([cx + i * 18 - 3, y + 26, cx + i * 18 + 3, y + h - 12], fill=(200, 198, 188))
        d.rectangle([cx - 58, y + h - 16, cx + 58, y + h - 12], fill=(200, 198, 188))
    elif kind == "fab":
        d.rectangle([x + 14, y + 16, x + w - 14, y + h - 12], fill=(190, 196, 205))
        d.rectangle([x + 22, y + 6, x + 30, y + 18], fill=(120, 126, 135))
        d.rectangle([x + 38, y + 6, x + 46, y + 18], fill=(120, 126, 135))
        for i in range(5):
            d.rectangle([x + 22 + i * 20, y + 24, x + 36 + i * 20, y + 32], fill=(70, 90, 130))
        d.rectangle([x + w - 46, y + h - 30, x + w - 22, y + h - 12], fill=(30, 45, 80))
        d.text((x + w - 34, y + h - 22), "Si", font=F_SANSB(10), fill=(255, 255, 255), anchor="mm")
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(16, 32, 64))
        for i, bh in enumerate([8, 12, 10, 18, 15, 24, 30]):
            bx = x + 14 + i * 30
            d.rectangle([bx, y + h - 8 - bh, bx + 18, y + h - 8], fill=(46, 160, 90))
        d.line([(x + 10, y + h - 14), (x + 70, y + 26), (x + 130, y + 30),
                (x + 200, y + 10), (x + w - 10, y + 6)], fill=(120, 220, 130), width=3)
        d.text((x + 36, y + 4), "$880m", font=F_SANSB(13), fill=(255, 255, 255))
    elif kind == "hospital":
        d.rectangle([x + 30, y + 10, x + w - 30, y + h - 12], fill=(245, 245, 240))
        d.rectangle([x + w // 2 - 14, y + 2, x + w // 2 + 14, y + 16], fill=(255, 255, 255),
                    outline=(176, 30, 36), width=1)
        d.rectangle([x + w // 2 - 3, y + 4, x + w // 2 + 3, y + 14], fill=(176, 30, 36))
        d.rectangle([x + w // 2 - 10, y + 7, x + w // 2 + 10, y + 11], fill=(176, 30, 36))
        for i in range(4):
            d.rectangle([x + 40 + i * 42, y + 20, x + 56 + i * 42, y + 30], fill=(120, 170, 210))
        d.rectangle([x + w // 2 - 10, y + h - 24, x + w // 2 + 10, y + h - 12], fill=(90, 90, 90))
    elif kind == "board":
        d.rectangle([x, y, x + w, y + h], fill=(16, 32, 64))
        d.text((x + 36, y + 4), "61,663", font=F_SANSB(20), fill=(255, 255, 255))
        d.text((x + 36, y + 26), "+0.1%  Nikkei", font=F_SANSB(12), fill=(120, 220, 130))
        d.text((x + w - 12, y + 26), "TOPIX -0.2%", font=F_SANSB(11), fill=(255, 170, 120), anchor="ra")
    elif kind == "court":
        d.rectangle([cx - 56, y + 18, cx + 56, y + h - 12], fill=(235, 230, 218))
        d.polygon([(cx - 64, y + 18), (cx + 64, y + 18), (cx, y + 2)], fill=(180, 40, 40))
        for i in range(-2, 3):
            d.rectangle([cx + i * 22 - 3, y + 22, cx + i * 22 + 3, y + h - 12], fill=(200, 192, 172))
        d.rectangle([cx - 62, y + h - 16, cx + 62, y + h - 12], fill=(180, 172, 150))
    elif kind == "fibre":
        d.rectangle([x + 30, y + 8, x + 60, y + h - 12], fill=(245, 245, 240))
        for i in range(2):
            d.rectangle([x + 36 + i * 10, y + 14, x + 42 + i * 10, y + 22], fill=(120, 170, 210))
        d.line([(x + 60, y + 10), (x + w - 20, y + 6)], fill=(60, 60, 60), width=2)
        d.line([(x + 60, y + 16), (x + w - 20, y + 12)], fill=(60, 60, 60), width=2)
        d.rectangle([x + w - 26, y + 4, x + w - 14, y + h - 12], fill=(120, 90, 60))
        d.line([(x + w - 20, y + 4), (x + w - 20, y - 2)], fill=(60, 60, 60), width=2)
        d.text((x + 10, y + h - 11), "A$690m", font=F_SANSB(11), fill=(20, 38, 74))
    elif kind == "embassy":
        d.rectangle([x + 26, y + 14, x + w - 26, y + h - 12], fill=(238, 236, 228))
        for i in range(4):
            d.rectangle([x + 36 + i * 44, y + 20, x + 52 + i * 44, y + 30], fill=(110, 150, 190))
        d.rectangle([cx - 3, y + 2, cx + 3, y + 14], fill=(90, 90, 90))
        for i in range(4):
            d.rectangle([cx + 3, y + 2 + i * 3, cx + 24, y + 4 + i * 3],
                        fill=(176, 30, 36) if i % 2 == 0 else (255, 255, 255))
        d.rectangle([cx + 3, y + 2, cx + 12, y + 8], fill=(30, 50, 110))
    elif kind == "ev":
        d.rectangle([x + 14, y + 20, x + w - 70, y + h - 14], fill=(46, 160, 90))
        d.polygon([(x + 40, y + 20), (x + 70, y + 8), (x + 120, y + 8),
                   (x + 140, y + 20)], fill=(46, 160, 90))
        d.rectangle([x + 48, y + 12, x + 66, y + 20], fill=(191, 217, 234))
        d.rectangle([x + 74, y + 12, x + 116, y + 20], fill=(191, 217, 234))
        d.ellipse([x + 30, y + h - 18, x + 48, y + h - 2], fill=(30, 30, 30))
        d.ellipse([x + w - 108, y + h - 18, x + w - 90, y + h - 2], fill=(30, 30, 30))
        d.polygon([(x + w - 58, y + 14), (x + w - 48, y + 14), (x + w - 54, y + 26),
                   (x + w - 44, y + 26), (x + w - 62, y + 42), (x + w - 52, y + 28),
                   (x + w - 62, y + 28)], fill=(255, 200, 40))
    elif kind == "chess":
        sq = 20
        ox, oy = x + 18, y + 2
        for r in range(2):
            for c in range(8):
                col = (245, 240, 225) if (r + c) % 2 == 0 else (90, 60, 40)
                d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq, oy + (r + 1) * sq], fill=col)
        d.ellipse([ox + 2 * sq + 4, oy + 3, ox + 3 * sq - 4, oy + sq - 3], fill=(245, 240, 225),
                  outline=(60, 40, 20), width=1)
        d.ellipse([ox + 5 * sq + 4, oy + sq + 3, ox + 6 * sq - 4, oy + 2 * sq - 3], fill=(30, 30, 30))
        d.text((x + w - 12, y + 6), "5–3", font=F_SANSB(16), fill=(20, 38, 74), anchor="ra")
        d.text((x + w - 12, y + 26), "Sindarov leads", font=F_SANS(10), fill=(20, 38, 74), anchor="ra")
    elif kind == "train":
        d.rectangle([x + 20, y + 4, x + w - 20, y + h - 12], fill=(176, 30, 36))
        d.rectangle([x + 30, y + 9, x + w - 30, y + 17], fill=(191, 217, 234))
        d.rectangle([x + 30, y + 20, x + w - 30, y + h - 14], fill=(255, 255, 255))
        for i in range(4):
            d.rectangle([x + 38 + i * 44, y + 22, x + 60 + i * 44, y + h - 16], fill=(120, 170, 210))
        d.line([(x + 10, y + h - 8), (x + w - 10, y + h - 8)], fill=(60, 60, 60), width=3)
    elif kind == "stadium":
        d.rectangle([x, y, x + w, y + h], fill=(30, 90, 50))
        d.ellipse([x + 12, y + 4, x + 24, y + 16], fill=(255, 240, 180))
        d.ellipse([x + w - 24, y + 4, x + w - 12, y + 16], fill=(255, 240, 180))
        d.rectangle([x + 16, y + 18, x + w - 16, y + 30], fill=(220, 220, 210))
        for i in range(8):
            d.rectangle([x + 22 + i * 24, y + 20, x + 38 + i * 24, y + 28], fill=(176, 30, 36))
        d.ellipse([cx - 8, y + h - 18, cx + 8, y + h - 2], fill=(255, 255, 255), outline=(30, 30, 30), width=1)
        d.text((x + 10, y + h - 12), "120 YEARS", font=F_SANSB(11), fill=(255, 255, 255))

# ---------------------------------------------------------------- map
CONTINENTS = [
    [[-168, 66], [-140, 70], [-125, 72], [-110, 73], [-95, 80], [-85, 76], [-80, 73], [-70, 62], [-55, 52], [-60, 46], [-70, 42], [-75, 35], [-80, 32], [-85, 30], [-90, 21], [-95, 19], [-100, 16], [-105, 20], [-110, 23], [-115, 29], [-120, 34], [-125, 40], [-125, 49], [-135, 58], [-155, 58], [-165, 60]],
    [[-80, 10], [-75, 12], [-62, 10], [-52, 5], [-50, 0], [-40, -5], [-35, -8], [-40, -20], [-48, -28], [-55, -35], [-65, -40], [-70, -50], [-73, -53], [-70, -40], [-72, -20], [-80, -5]],
    [[-17, 15], [-10, 30], [-5, 35], [10, 37], [20, 32], [30, 31], [35, 28], [40, 15], [48, 11], [51, 12], [44, 0], [40, -10], [35, -20], [30, -30], [20, -35], [15, -30], [12, -18], [8, -2], [9, 4], [-8, 5], [-15, 10]],
    [[-10, 36], [-9, 43], [-2, 48], [0, 50], [5, 53], [8, 57], [10, 59], [18, 56], [21, 55], [24, 58], [28, 60], [30, 62], [25, 65], [20, 70], [15, 68], [10, 64], [5, 60], [0, 55], [-5, 50], [-10, 44]],
    [[30, 62], [40, 68], [55, 70], [70, 72], [90, 75], [110, 76], [130, 72], [150, 70], [170, 66], [178, 65], [170, 60], [160, 55], [155, 50], [142, 45], [140, 40], [135, 35], [130, 33], [127, 35], [122, 38], [120, 32], [115, 23], [110, 20], [105, 10], [100, 8], [95, 15], [90, 22], [85, 20], [80, 13], [75, 10], [72, 20], [68, 23], [62, 25], [55, 26], [50, 29], [48, 30], [44, 29], [40, 32], [35, 36], [30, 36]],
    [[113, -22], [114, -30], [115, -35], [120, -34], [125, -32], [130, -32], [135, -35], [140, -38], [145, -38], [150, -37], [153, -30], [150, -22], [146, -19], [142, -15], [140, -12], [136, -12], [132, -11], [130, -13], [126, -14], [122, -17], [118, -20]],
    [[130, 31], [133, 34], [137, 35], [140, 38], [141, 42], [143, 44], [141, 45]],
    [[95, 5], [100, 0], [105, -5], [110, -7], [115, -8], [120, -10], [125, -9], [130, -4], [135, -4], [140, -8], [141, -5], [135, 0], [130, 2], [125, 5], [120, 0], [115, 2], [110, 0], [105, 0]],
    [[120, 18], [122, 18], [122, 14], [121, 10], [123, 10], [124, 13], [126, 17]],
    [[-45, 60], [-40, 65], [-30, 68], [-22, 70], [-25, 75], [-35, 78], [-50, 76], [-58, 70], [-55, 64]],
]

def draw_map(mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=SEA, outline=LINE, width=1)
    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw, my + (85 - lat) / 145 * mh)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LN)
    for lon, lat, num, _name in DATA["map_pins"]:
        px, py = proj(lon, lat)
        r = 5
        d.ellipse([px - r, py - r, px + r, py + r], fill=NAVY, outline=(255, 255, 255), width=1)
        d.text((px, py), num, font=F_SANSB(8 if len(num) == 1 else 7),
               fill=(255, 255, 255), anchor="mm")

# ---------------------------------------------------------------- layout
y = 0
d.rectangle([0, 0, W, H], outline=NAVY, width=3)

# counts computed from the data so the masthead can never disagree
regions, fields = set(), set()
regions.add(DATA["lead"]["region"]); fields.add(DATA["lead"]["field"])
for c in DATA["cards"]:
    regions.add(c["region"]); fields.add(c["field"])
for r, f in DATA["also_regions_fields"]:
    regions.add(r); fields.add(f)
n_stories = 1 + len(DATA["cards"]) + len(DATA["also"])
counts = (f"{n_stories} DATED STORIES · {len(regions)} REGIONS · {len(fields)} FIELDS · "
          "EVERY ONE FROM FRIDAY 4 DECEMBER 2026, UTC")

# masthead
d.rectangle([0, 0, W, 34], fill=NAVY)
draw_text(12, 9, "THE WORLD ON ONE PAGE", F_SANSB(17), fill=(255, 255, 255))
cw = text_w(counts, F_SANSB(13))
if cw > W - 260:
    WARN.append(f"masthead counts too wide: {cw:.0f}px")
draw_text(W - 12, 10, counts, F_SANSB(13), fill=GOLD, anchor="ra")

# date headline
y = 34
draw_text(W // 2, y + 6, DATA["date_line"], F_SERIF(58), fill=NAVY, anchor="ma")
y += 72
draw_text(W // 2, y + 2, DATA["subhead"], F_SANSB(18), fill=RED, anchor="ma")
y += 26

# UTC strip
d.rectangle([0, y, W, y + 26], fill=NAVY)
x = 12
draw_text(x, y + 6, "FRIDAY IN UTC", F_SANSB(13), fill=GOLD)
x += text_w("FRIDAY IN UTC", F_SANSB(13)) + 14
for t, ev in DATA["utc_strip"]:
    draw_text(x, y + 6, t, F_SANSB(12), fill=GOLD)
    x += text_w(t, F_SANSB(12)) + 5
    draw_text(x, y + 6, ev, F_SANS(12), fill=(255, 255, 255))
    x += text_w(ev, F_SANS(12)) + 10
if x > W - 8:
    WARN.append(f"UTC strip overflow at {t} {ev}")
y += 26 + 8

# main row: lead + map
ROW_Y, ROW_H = y, 212
LX, LW = 8, 628
MX, MW = 644, 372
d.rectangle([LX, ROW_Y, LX + LW, ROW_Y + ROW_H], fill=CARD, outline=LINE, width=1)
d.rectangle([MX, ROW_Y, MX + MW, ROW_Y + ROW_H], fill=CARD, outline=LINE, width=1)

lead = DATA["lead"]
ly = ROW_Y + 8
draw_text(LX + 12, ly, lead["kicker"], F_SANSB(12), fill=RED)
pill(LX + LW - 8, ly - 1, lead["tag"], TAGC[lead["tag"]], F_SANSB(10))
ly += 20
for ln in wrap(lead["headline"], F_SANSB(24), LW - 24):
    draw_text(LX + 12, ly, ln, F_SANSB(24), fill=INK)
    ly += 28
ly += 2
for ln in wrap(lead["summary"], F_SANS(12), LW - 24):
    draw_text(LX + 12, ly, ln, F_SANS(12), fill=INK)
    ly += 15
ly += 6
# timeline visual
tl_x, tl_w = LX + 12, LW - 24
seg = tl_w // 4
d.line([(tl_x + 8, ly + 8), (tl_x + tl_w - 8, ly + 8)], fill=NAVY, width=2)
for i, (day, what) in enumerate(lead["timeline"]):
    sx = tl_x + i * seg
    d.ellipse([sx + 2, ly + 2, sx + 14, ly + 14], fill=RED, outline=(255, 255, 255), width=1)
    draw_text(sx + 20, ly, day, F_SANSB(11), fill=NAVY)
    for j, ln in enumerate(wrap(what, F_SANS(10), seg - 24)):
        draw_text(sx + 20, ly + 14 + j * 12, ln, F_SANS(10), fill=INK)
ly += 46
draw_text(LX + 12, ly, "WHY IT MATTERS  ", F_SANSB(11), fill=RED)
wx = LX + 12 + text_w("WHY IT MATTERS  ", F_SANSB(11))
why_lines = wrap(lead["why"], F_SANS(11), LW - 24 - (wx - LX - 12))
for j, ln in enumerate(why_lines):
    draw_text(wx if j == 0 else LX + 12, ly + j * 13, ln, F_SANS(11), fill=INK)
ly += 13 * max(1, len(why_lines)) + 4
draw_text(LX + 12, ly, f"{lead['date']} · {lead['source']}", F_SANS(10), fill=GREY)

# map box
my = ROW_Y + 6
draw_text(MX + 10, my, "WHERE IT HAPPENED", F_SANSB(13), fill=RED)
draw_text(MX + MW - 10, my + 2, "pins = story numbers", F_SANS(10), fill=GREY, anchor="ra")
draw_map(MX + 10, ROW_Y + 26, MW - 20, 118)
leg_y = ROW_Y + 148
cols = [DATA["map_pins"][i:i + 5] for i in range(0, 13, 5)]
for ci, col in enumerate(cols):
    lx = MX + 10 + ci * 122
    for j, (_lon, _lat, num, name) in enumerate(col):
        draw_text(lx, leg_y + j * 12, f"{num} {name}", F_SANS(10), fill=INK)
y = ROW_Y + ROW_H + 8

# cards grid: 4 cols x 3 rows
CW, CH, GAP = 246, 134, 8
for idx, c in enumerate(DATA["cards"]):
    r, col = divmod(idx, 4)
    cx = 8 + col * (CW + GAP)
    cy = y + r * (CH + GAP)
    d.rectangle([cx, cy, cx + CW, cy + CH], fill=CARD, outline=LINE, width=1)
    scene(c["scene"], cx + 1, cy + 1, CW - 2, 44)
    num_badge(cx + 5, cy + 5, c["n"])
    pill(cx + CW - 6, cy + 5, c["tag"], TAGC[c["tag"]], F_SANSB(10))
    ky = cy + 50
    draw_text(cx + 8, ky, c["kicker"], F_SANSB(10), fill=RED)
    hy = ky + 13
    hl = wrap(c["headline"], F_SANSB(14), CW - 16)
    if len(hl) > 2:
        WARN.append(f"card {c['n']} headline 3 lines: {c['headline']}")
    for j, ln in enumerate(hl[:2]):
        draw_text(cx + 8, hy + j * 16, ln, F_SANSB(14), fill=INK)
    sy = hy + 33
    sl = wrap(c["summary"], F_SANS(11), CW - 16)
    if len(sl) > 2:
        WARN.append(f"card {c['n']} summary {len(sl)} lines: {c['summary']}")
    for j, ln in enumerate(sl[:2]):
        draw_text(cx + 8, sy + j * 12, ln, F_SANS(11), fill=INK)
    draw_text(cx + 8, cy + CH - 13, f"{c['date']} · {c['source']}", F_SANS(10), fill=GREY)
y += 3 * CH + 2 * GAP + 8

# also list
draw_text(8, y, "ALSO ON FRIDAY 4 DECEMBER", F_SANSB(13), fill=NAVY)
draw_text(W - 8, y + 2, f"{len(DATA['also'])} more dated stories, each with its source",
          F_SANS(10), fill=GREY, anchor="ra")
y += 18
cols3 = [DATA["also"][i:i + 12] for i in range(0, len(DATA["also"]), 12)]
col_w = 336
for ci, col in enumerate(cols3):
    ax = 8 + ci * (col_w + 6)
    for j, (txt, src) in enumerate(col):
        n = 14 + ci * 12 + j
        line = f"{n} {txt}  ({src})"
        if text_w(line, F_SANS(10)) > col_w:
            WARN.append(f"also #{n} too wide ({text_w(line, F_SANS(10)):.0f}px): {line}")
        draw_text(ax, y + j * 10.5, f"{n} ", F_SANSB(10), fill=NAVY)
        draw_text(ax + text_w(f"{n} ", F_SANSB(10)), y + j * 10.5,
                  f"{txt}  ({src})", F_SANS(10), fill=INK)
y += 12 * 10.5 + 4

# date check
d.rectangle([8, y, W - 8, y + 30], outline=RED, width=1)
d.rectangle([14, y + 4, 14 + text_w("DATE CHECK", F_SANSB(11)) + 10, y + 19], fill=RED)
draw_text(19, y + 4, "DATE CHECK", F_SANSB(11), fill=(255, 255, 255))
dc_x = 14 + text_w("DATE CHECK", F_SANSB(11)) + 18
dc_lines = wrap(DATA["datecheck"], F_SANS(11), W - 16 - dc_x)
for j, ln in enumerate(dc_lines[:2]):
    draw_text(dc_x, y + 3 + j * 13, ln, F_SANS(11), fill=INK)
if len(dc_lines) > 2:
    WARN.append(f"datecheck {len(dc_lines)} lines")
y += 30 + 4

# footer legend
fx = 8
for tag, expl in [("OFFICIAL", "an authority's own word or count"),
                  ("CONFIRMED", "two or more outlets"),
                  ("REPORTED", "one outlet or monitor"),
                  ("CLAIM", "one side's word, unverified")]:
    w = int(text_w(tag, F_SANSB(10))) + 12
    d.rounded_rectangle([fx, y, fx + w, y + 13], radius=2, fill=TAGC[tag])
    draw_text(fx + 6, y + 2, tag, F_SANSB(10), fill=(255, 255, 255))
    fx += w + 5
    draw_text(fx, y + 2, expl, F_SANS(10), fill=GREY)
    fx += text_w(expl, F_SANS(10)) + 14
draw_text(W - 8, y + 2, "Times are UTC · Scenes are drawings, not photos",
          F_SANS(10), fill=GREY, anchor="ra")
y += 18

print(f"final y={y} (limit {H})  stories={n_stories} regions={len(regions)} fields={len(fields)}")
if y > H:
    print("OVERFLOW"); sys.exit(1)
for w_ in WARN:
    print("WARN:", w_)

out = os.path.join(HERE, "entry.png")
img.save(out, "JPEG", quality=82, optimize=True)
print("wrote", out, os.path.getsize(out), "bytes")
