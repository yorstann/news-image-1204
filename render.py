"""Render the Friday 4 December 2026 broadsheet news image.

Reads stories.json (same directory) and draws a 1024x1024 JPEG:
navy masthead, giant serif date headline, red sub-headline, UTC strip,
lead story with timeline, world map with numbered pins, 12 numbered
story cards with flat drawn scenes and status tags, a dense ALSO ON
list, a DATE CHECK strip and a status-tag legend. Deterministic:
same input always produces byte-identical output.
"""

import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
CREAM = (246, 241, 229)
NAVY = (18, 40, 75)
RED = (176, 30, 36)
GOLD = (232, 185, 60)
INK = (28, 28, 28)
GREY = (105, 105, 105)
LIGHT = (253, 252, 248)
SEA = (207, 224, 234)
LAND = (232, 221, 192)

TAG_FILL = {
    "OFFICIAL": (31, 95, 208),
    "CONFIRMED": (30, 125, 50),
    "REPORTED": (194, 87, 11),
    "CLAIM": (176, 30, 36),
}

SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F = {
    "mast": font(SANSB, 21),
    "counts": font(SANSB, 13),
    "head": font(SERIFB, 60),
    "sub": font(SANSB, 21),
    "utc_lab": font(SANSB, 14),
    "utc": font(SANS, 13),
    "utc_t": font(SANSB, 13),
    "kick": font(SANSB, 12),
    "leadhead": font(SERIFB, 27),
    "body": font(SANS, 13),
    "tl_day": font(SANSB, 11),
    "tl_txt": font(SANS, 11),
    "why": font(SANSB, 12),
    "whybody": font(SANS, 13),
    "src": font(SANS, 10),
    "maptitle": font(SANSB, 13),
    "mapnote": font(SANS, 10),
    "mapleg": font(SANS, 10),
    "cardkick": font(SANSB, 11),
    "cardhead": font(SERIFB, 14),
    "cardbody": font(SANS, 11),
    "cardsrc": font(SANS, 10),
    "tag": font(SANSB, 10),
    "alsohead": font(SERIFB, 15),
    "also": font(SANS, 10),
    "alsonum": font(SANSB, 10),
    "dctag": font(SANSB, 11),
    "dc": font(SANS, 11),
    "leg": font(SANSB, 10),
    "legtxt": font(SANS, 10),
    "big": font(SANSB, 24),
    "mid": font(SANSB, 16),
    "sm": font(SANSB, 11),
}


def wrap(text, fnt, max_w):
    lines = []
    cur = ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def pill(d, right, y, text):
    """Status pill right-aligned so its right edge is at x=right."""
    fnt = F["tag"]
    w = int(fnt.getlength(text)) + 12
    x = right - w
    d.rounded_rectangle([x, y, x + w, y + 16], radius=8, fill=TAG_FILL[text])
    d.text((x + 6, y + 2), text, font=fnt, fill="white")
    return x


def draw_masthead(d, data):
    d.rectangle([4, 4, 1020, 40], fill=NAVY)
    d.text((14, 10), "THE WORLD ON ONE PAGE", font=F["mast"], fill="white")
    counts = data["counts"]
    w = F["counts"].getlength(counts)
    d.text((1010 - w, 13), counts, font=F["counts"], fill=GOLD)


def draw_title(d, data):
    d.text((W // 2, 46), data["date"], font=F["head"], fill=NAVY, anchor="ma")
    # the sub-headline must never run off the page: shrink it until the
    # whole line fits inside the margins, so no word is ever cut off
    sub = data["subhead"]
    size = 21
    fnt = F["sub"]
    while fnt.getlength(sub) > 1000 and size > 14:
        size -= 1
        fnt = font(SANSB, size)
    d.text((W // 2, 112), sub, font=fnt, fill=RED, anchor="ma")


def draw_utc(d, data):
    d.rectangle([4, 138, 1020, 160], fill=NAVY)
    d.text((12, 143), "FRIDAY IN UTC", font=F["utc_lab"], fill=GOLD)
    # measure all items first, then spread the gap so the strip ends
    # exactly at the right edge instead of running off the page
    items = data["utc"]
    widths = []
    for t, label in items:
        widths.append(int(F["utc_t"].getlength(t)) + 5 +
                      int(F["utc"].getlength(label)))
    total = sum(widths)
    start = 140
    gap = max(10, (1016 - start - total) // max(1, len(items) - 1))
    x = start
    for (t, label), w in zip(items, widths):
        d.text((x, 144), t, font=F["utc_t"], fill=GOLD)
        x += int(F["utc_t"].getlength(t)) + 5
        d.text((x, 144), label, font=F["utc"], fill="white")
        x += int(F["utc"].getlength(label)) + gap


def draw_lead(d, data):
    lead = data["lead"]
    x0, y0, x1, y1 = 8, 166, 640, 388
    d.rectangle([x0, y0, x1, y1], outline=(150, 150, 150), width=1)
    d.text((x0 + 10, y0 + 8), lead["kicker"], font=F["kick"], fill=RED)
    pill(d, x1 - 8, y0 + 6, lead["tag"])
    lines = wrap(lead["headline"], F["leadhead"], x1 - x0 - 20)
    y = y0 + 24
    for ln in lines[:2]:
        d.text((x0 + 10, y), ln, font=F["leadhead"], fill=INK)
        y += 30
    y += 2
    for ln in wrap(lead["body"], F["body"], x1 - x0 - 20)[:2]:
        d.text((x0 + 10, y), ln, font=F["body"], fill=INK)
        y += 17
    # timeline: Tue -> Fri
    ty = y0 + 142
    d.line([(x0 + 24, ty), (x1 - 24, ty)], fill=NAVY, width=2)
    stops = lead["timeline"]
    span = (x1 - 24) - (x0 + 24)
    for i, (day, desc) in enumerate(stops):
        cx = x0 + 24 + int(span * i / (len(stops) - 1))
        d.ellipse([cx - 5, ty - 5, cx + 5, ty + 5], fill=RED)
        d.text((cx, ty - 20), day, font=F["tl_day"], fill=NAVY, anchor="ma")
        # first caption left-aligned, last right-aligned, middle centred,
        # so no caption is ever clipped by the lead box edges
        if i == 0:
            anchor, ax = "la", x0 + 10
        elif i == len(stops) - 1:
            anchor, ax = "ra", x1 - 10
        else:
            anchor, ax = "ma", cx
        for j, ln in enumerate(wrap(desc, F["tl_txt"], 180)):
            d.text((ax, ty + 10 + j * 13), ln, font=F["tl_txt"], fill=INK,
                   anchor=anchor)
    y = y0 + 170
    why = "WHY IT MATTERS  " + lead["why"]
    for ln in wrap(why, F["whybody"], x1 - x0 - 20)[:2]:
        d.text((x0 + 10, y), ln, font=F["whybody"], fill=INK)
        y += 17
    d.text((x0 + 10, y1 - 16), lead["source"], font=F["src"], fill=GREY)

def draw_map(d, data):
    x0, y0, x1, y1 = 648, 166, 1016, 388
    d.rectangle([x0, y0, x1, y1], outline=(150, 150, 150), width=1)
    d.text((x0 + 8, y0 + 6), data["map_title"], font=F["maptitle"], fill=RED)
    note = data["map_note"]
    d.text((x1 - 8 - F["mapnote"].getlength(note), y0 + 8), note,
           font=F["mapnote"], fill=GREY)
    mx0, my0, mx1, my1 = x0 + 8, y0 + 24, x1 - 8, y0 + 158
    d.rectangle([mx0, my0, mx1, my1], fill=SEA)
    # rough flat continents, drawn as simple polygons
    continents = [
        [(mx0 + 8, my0 + 24), (mx0 + 44, my0 + 10), (mx0 + 86, my0 + 16),
         (mx0 + 82, my0 + 42), (mx0 + 56, my0 + 58), (mx0 + 22, my0 + 54),
         (mx0 + 6, my0 + 38)],
        [(mx0 + 56, my0 + 62), (mx0 + 80, my0 + 62), (mx0 + 76, my0 + 96),
         (mx0 + 62, my0 + 102), (mx0 + 54, my0 + 82)],
        [(mx0 + 142, my0 + 12), (mx0 + 166, my0 + 6), (mx0 + 178, my0 + 18),
         (mx0 + 164, my0 + 30), (mx0 + 144, my0 + 26)],
        [(mx0 + 144, my0 + 34), (mx0 + 172, my0 + 32), (mx0 + 178, my0 + 62),
         (mx0 + 164, my0 + 88), (mx0 + 146, my0 + 72), (mx0 + 140, my0 + 50)],
        [(mx0 + 182, my0 + 10), (mx0 + 274, my0 + 2), (mx0 + 306, my0 + 16),
         (mx0 + 294, my0 + 46), (mx0 + 254, my0 + 60), (mx0 + 212, my0 + 58),
         (mx0 + 188, my0 + 36)],
        [(mx0 + 274, my0 + 82), (mx0 + 306, my0 + 82), (mx0 + 306, my0 + 100),
         (mx0 + 278, my0 + 102)],
        # small islands so the UK, Japan and Indonesia pins sit on land
        [(mx0 + 140, my0 + 6), (mx0 + 150, my0 + 4), (mx0 + 152, my0 + 14),
         (mx0 + 142, my0 + 16)],
        [(mx0 + 288, my0 + 18), (mx0 + 300, my0 + 16), (mx0 + 302, my0 + 26),
         (mx0 + 290, my0 + 28)],
        [(mx0 + 228, my0 + 68), (mx0 + 248, my0 + 66), (mx0 + 252, my0 + 76),
         (mx0 + 234, my0 + 78)],
    ]
    for poly in continents:
        d.polygon(poly, fill=LAND)
    for pin in data["map_pins"]:
        px, py = pin["x"], pin["y"]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=NAVY)
        d.text((px, py), str(pin["n"]), font=F["mapleg"], fill="white",
               anchor="mm")
    # legend in three columns under the map
    cols = [data["map_legend"][0:5], data["map_legend"][5:10],
            data["map_legend"][10:13]]
    for ci, col in enumerate(cols):
        lx = x0 + 8 + ci * 128
        for ri, item in enumerate(col):
            d.text((lx, y0 + 164 + ri * 11), item, font=F["mapleg"], fill=INK)


# ---- flat drawn scenes, one per card (52 px tall, card width) ----

def scene_capitol(d, x, y, w):
    # US Capitol, widened to fill the card: central dome with a flag,
    # side wings with windows, steps and small figures on the lawn, so
    # no empty sky is left on the flanks.
    d.rectangle([x, y, x + w, y + 52], fill=(223, 232, 238))
    d.rectangle([x, y + 42, x + w, y + 52], fill=(120, 150, 110))
    # flag on the dome
    d.line([(x + w // 2, y + 1), (x + w // 2, y + 7)], fill=(80, 80, 80),
           width=1)
    d.polygon([(x + w // 2, y + 1), (x + w // 2 + 10, y + 3),
               (x + w // 2, y + 6)], fill=RED)
    # dome + lantern
    d.rectangle([x + w // 2 - 6, y + 5, x + w // 2 + 6, y + 10], fill="white")
    d.ellipse([x + w // 2 - 26, y + 8, x + w // 2 + 26, y + 28], fill="white")
    # side wings with windows
    for wx0 in (x + 16, x + w - 62):
        d.rectangle([wx0, y + 31, wx0 + 46, y + 42], fill=(208, 214, 220))
        for wx in (wx0 + 8, wx0 + 26):
            d.rectangle([wx, y + 34, wx + 10, y + 39], fill=(120, 130, 140))
    # main block + colonnade
    d.rectangle([x + 62, y + 26, x + w - 62, y + 42], fill="white")
    d.rectangle([x + 62, y + 26, x + w - 62, y + 30], fill=(200, 205, 210))
    for cx in (x + 72, x + 96, x + 120, x + 144, x + 168):
        d.rectangle([cx, y + 30, cx + 4, y + 42], fill=(170, 175, 180))
    # steps across the lawn
    d.rectangle([x + 48, y + 42, x + w - 48, y + 45], fill=(180, 180, 180))
    d.rectangle([x + 40, y + 45, x + w - 40, y + 48], fill=(160, 160, 160))
    # small figures on the lawn
    for fx in (x + 26, x + w - 30):
        d.ellipse([fx, y + 44, fx + 4, y + 48], fill=NAVY)
        d.rectangle([fx + 1, y + 48, fx + 3, y + 52], fill=NAVY)


def scene_fab(d, x, y, w):
    # TSMC fab building. Deliberately NO chip/label box under the tag pill.
    d.rectangle([x, y, x + w, y + 52], fill=(214, 226, 235))
    d.rectangle([x + 20, y + 18, x + 150, y + 52], fill=(150, 160, 170))
    d.rectangle([x + 150, y + 28, x + 215, y + 52], fill=(170, 180, 190))
    d.rectangle([x + 30, y + 8, x + 38, y + 18], fill=(120, 130, 140))
    d.rectangle([x + 60, y + 8, x + 68, y + 18], fill=(120, 130, 140))
    for wy in (26, 36, 46):
        for wx in range(x + 28, x + 142, 14):
            d.rectangle([wx, y + wy, wx + 8, y + wy + 5], fill=(90, 100, 112))
    d.rectangle([x + 158, y + 34, x + 207, y + 52], fill=(200, 208, 216))


def scene_bars(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=NAVY)
    d.text((x + 30, y + 6), "$880m", font=F["big"], fill="white")
    bars = [14, 22, 18, 30, 26, 38]
    bx = x + 130
    for i, bh in enumerate(bars):
        d.rectangle([bx + i * 18, y + 48 - bh, bx + i * 18 + 12, y + 48],
                    fill=(46, 160, 90))


def scene_hospital(d, x, y, w):
    # Hospital: white ward block with a red-cross tower, now with a
    # ground-floor band, a navy entrance canopy and door, and a tree
    # filling the empty strip at the left.
    d.rectangle([x, y, x + w, y + 52], fill=(220, 230, 236))
    d.rectangle([x + 30, y + 14, x + 180, y + 52], fill="white")
    d.rectangle([x + 30, y + 14, x + 180, y + 20], fill=(180, 190, 200))
    for wy in (26, 38):
        for wx in range(x + 40, x + 170, 18):
            d.rectangle([wx, y + wy, wx + 10, y + wy + 7], fill=(140, 165, 190))
    # ground-floor band with entrance canopy and door
    d.rectangle([x + 30, y + 46, x + 180, y + 52], fill=(198, 206, 214))
    d.rectangle([x + 90, y + 40, x + 126, y + 44], fill=NAVY)
    d.rectangle([x + 98, y + 44, x + 118, y + 52], fill=(70, 90, 110))
    d.line([(x + 94, y + 50), (x + 122, y + 50)], fill="white", width=1)
    # red-cross tower runs to the ground now
    d.rectangle([x + 196, y + 8, x + 232, y + 52], fill="white")
    d.rectangle([x + 210, y + 14, x + 218, y + 38], fill=RED)
    d.rectangle([x + 200, y + 24, x + 228, y + 32], fill=RED)
    # tree in the empty strip at the left
    d.ellipse([x + 8, y + 28, x + 26, y + 46], fill=(90, 140, 90))
    d.rectangle([x + 15, y + 46, x + 19, y + 52], fill=(120, 85, 60))


def scene_nikkei(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=NAVY)
    d.text((x + 30, y + 4), "61,663", font=F["big"], fill="white")
    d.text((x + 10, y + 32), "+0.1% Nikkei", font=F["sm"], fill=(90, 200, 120))
    d.text((x + w - 8, y + 32), "TOPIX -0.2%", font=F["sm"], fill=GOLD,
           anchor="ra")


def scene_temple(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(235, 228, 210))
    d.polygon([(x + 60, y + 20), (x + 187, y + 20), (x + 172, y + 8),
               (x + 75, y + 8)], fill=(176, 30, 36))
    d.rectangle([x + 70, y + 20, x + 177, y + 52], fill=(240, 232, 214))
    for cx in (x + 82, x + 118, x + 154):
        d.rectangle([cx, y + 26, cx + 8, y + 52], fill=(150, 120, 90))
    d.rectangle([x + 60, y + 48, x + 187, y + 52], fill=(120, 100, 80))


def scene_cables(d, x, y, w):
    # NBN fibre upgrade: three poles with two sagging cable runs, a
    # junction box on the middle pole and a small lattice mast at the
    # right, plus a ground strip, so the lower half is no longer
    # empty pale sky.
    d.rectangle([x, y, x + w, y + 52], fill=(200, 220, 235))
    d.text((x + 30, y + 4), "A$690m", font=F["mid"], fill=NAVY)
    for px in (x + 40, x + 120, x + 200):
        d.line([(px, y + 14), (px, y + 52)], fill=(80, 80, 80), width=3)
    d.arc([x + 40, y + 10, x + 120, y + 42], 20, 160, fill=(80, 80, 80),
          width=2)
    d.arc([x + 120, y + 10, x + 200, y + 42], 20, 160, fill=(80, 80, 80),
          width=2)
    # second, lower fibre run between the same poles
    d.arc([x + 40, y + 26, x + 120, y + 52], 20, 160, fill=(50, 90, 140),
          width=2)
    d.arc([x + 120, y + 26, x + 200, y + 52], 20, 160, fill=(50, 90, 140),
          width=2)
    # junction box on the middle pole
    d.rectangle([x + 112, y + 30, x + 128, y + 42], fill=(60, 60, 60))
    d.rectangle([x + 116, y + 34, x + 124, y + 38], fill=(232, 185, 60))
    # small lattice mast at the right edge, below the status pill
    d.line([(x + 224, y + 52), (x + 230, y + 24)], fill=(80, 80, 80),
           width=2)
    d.line([(x + 236, y + 52), (x + 230, y + 24)], fill=(80, 80, 80),
           width=2)
    d.line([(x + 226, y + 40), (x + 234, y + 40)], fill=(80, 80, 80),
           width=1)
    d.line([(x + 228, y + 31), (x + 232, y + 31)], fill=(80, 80, 80),
           width=1)
    d.ellipse([x + 228, y + 21, x + 232, y + 25], fill=RED)
    # ground strip so the poles stand on something
    d.rectangle([x, y + 49, x + w, y + 52], fill=(140, 160, 130))


def scene_embassy(d, x, y, w):
    # US Embassy Manila: main chancery block, the Philippine flag on
    # its pole, a lower annex under the flag and a hedge along the
    # bottom, so the right-hand half is no longer empty sky.
    d.rectangle([x, y, x + w, y + 52], fill=(214, 226, 235))
    d.rectangle([x + 24, y + 18, x + 160, y + 52], fill=(238, 230, 210))
    for wy in (26, 38):
        for wx in range(x + 34, x + 150, 18):
            d.rectangle([wx, y + wy, wx + 10, y + wy + 7], fill=(120, 130, 140))
    d.line([(x + 190, y + 6), (x + 190, y + 52)], fill=(80, 80, 80), width=2)
    d.rectangle([x + 190, y + 8, x + 228, y + 18], fill=(0, 56, 168))
    d.rectangle([x + 190, y + 18, x + 228, y + 28], fill=(206, 17, 38))
    d.polygon([(x + 190, y + 8), (x + 190, y + 28), (x + 208, y + 18)],
              fill="white")
    d.ellipse([x + 194, y + 14, x + 200, y + 20], fill=(252, 209, 22))
    # lower annex under the flag, with roof band, windows and a door
    d.rectangle([x + 164, y + 30, x + 236, y + 52], fill=(222, 214, 196))
    d.rectangle([x + 164, y + 30, x + 236, y + 34], fill=(180, 170, 150))
    for wx in (x + 172, x + 196):
        d.rectangle([wx, y + 38, wx + 10, y + 45], fill=(120, 130, 140))
    d.rectangle([x + 214, y + 40, x + 224, y + 52], fill=(90, 90, 90))
    # hedge along the bottom so the scene is grounded
    d.rectangle([x, y + 48, x + w, y + 52], fill=(110, 140, 110))


def scene_evcar(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(210, 228, 220))
    d.rectangle([x, y + 42, x + w, y + 52], fill=(120, 120, 120))
    d.rounded_rectangle([x + 30, y + 20, x + 210, y + 42], radius=8,
                        fill=(30, 140, 80))
    d.polygon([(x + 70, y + 20), (x + 95, y + 8), (x + 150, y + 8),
               (x + 170, y + 20)], fill=(30, 140, 80))
    d.polygon([(x + 100, y + 10), (x + 145, y + 10), (x + 160, y + 20),
               (x + 78, y + 20)], fill=(180, 220, 235))
    for wx in (x + 60, x + 165):
        d.ellipse([wx, y + 36, wx + 16, y + 52], fill=(30, 30, 30))
        d.ellipse([wx + 5, y + 41, wx + 11, y + 47], fill=(180, 180, 180))
    d.polygon([(x + 215, y + 26), (x + 228, y + 20), (x + 228, y + 34),
               (x + 215, y + 34)], fill=(252, 209, 22))


def scene_chess(d, x, y, w):
    # sky band on top, board strip at the bottom. The caption sits fully
    # inside the sky band with clear space above and below it. The 5-3
    # score rides in its own navy chip left of the caption, clear of the
    # number badge and the status pill, so it is never hidden.
    d.rectangle([x, y, x + w, y + 34], fill=(198, 220, 235))
    d.rounded_rectangle([x + 30, y + 6, x + 70, y + 22], radius=8, fill=NAVY)
    d.text((x + 50, y + 14), "5–3", font=F["sm"], fill="white", anchor="mm")
    d.text((x + w // 2, y + 21), "Sindarov leads", font=F["sm"], fill=NAVY,
           anchor="mm")
    for i in range(8):
        cx0 = x + i * (w // 8)
        fill = (120, 85, 60) if i % 2 == 0 else (240, 222, 190)
        d.rectangle([cx0, y + 34, cx0 + w // 8, y + 52], fill=fill)
    d.ellipse([x + 52, y + 30, x + 66, y + 44], fill=(30, 30, 30))
    d.ellipse([x + 150, y + 32, x + 162, y + 44], fill="white",
              outline=(60, 60, 60))
    d.ellipse([x + 196, y + 30, x + 208, y + 42], fill=(30, 30, 30))


def scene_train(d, x, y, w):
    d.rectangle([x, y, x + w, y + 52], fill=(210, 224, 235))
    d.rectangle([x, y + 44, x + w, y + 52], fill=(140, 140, 140))
    d.line([(x, y + 46), (x + w, y + 46)], fill=(60, 60, 60), width=2)
    d.rounded_rectangle([x + 26, y + 14, x + 220, y + 44], radius=6,
                        fill=(206, 17, 38))
    d.rectangle([x + 26, y + 30, x + 220, y + 44], fill="white")
    for wx in range(x + 40, x + 205, 24):
        d.rectangle([wx, y + 20, wx + 14, y + 28], fill=(180, 220, 235))
    for wx in range(x + 40, x + 205, 24):
        d.rectangle([wx, y + 33, wx + 14, y + 41], fill=(90, 110, 130))


def scene_torino(d, x, y, w):
    # Football stadium: dark-red stands with a crowd above a green pitch,
    # white markings, a goal and a proper football — the anniversary
    # banner stays, but the ball no longer floats alone in the dark.
    d.rectangle([x, y, x + w, y + 52], fill=(120, 20, 28))
    # anniversary banner, top-left in gold on the stands, clear of the
    # number badge
    d.text((x + 30, y + 2), "120 YEARS", font=F["mid"], fill=GOLD)
    # crowd: rows of tiny light dots in the stands, right of the banner
    for ry in (6, 13, 20):
        for cx in range(x + 134, x + w - 6, 9):
            d.ellipse([cx, y + ry, cx + 3, y + ry + 3], fill=(235, 220, 200))
    # pitch with touchline and centre circle
    d.rectangle([x, y + 26, x + w, y + 52], fill=(40, 140, 70))
    d.rectangle([x, y + 26, x + w, y + 28], fill="white")
    d.ellipse([x + w // 2 - 14, y + 28, x + w // 2 + 14, y + 48],
              outline="white", width=1)
    # goal, left edge of the pitch
    d.rectangle([x + 8, y + 32, x + 10, y + 48], fill="white")
    d.rectangle([x + 34, y + 32, x + 36, y + 48], fill="white")
    d.rectangle([x + 8, y + 32, x + 36, y + 34], fill="white")
    # football, right of the centre circle, with a black pentagon
    bx, by = x + w - 52, y + 40
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill="white",
              outline=(60, 60, 60))
    d.polygon([(bx, by - 4), (bx + 4, by - 1), (bx + 2, by + 4),
               (bx - 2, by + 4), (bx - 4, by - 1)], fill=(30, 30, 30))
    d.ellipse([bx - 7, by - 7, bx - 5, by - 5], fill=(30, 30, 30))
    d.ellipse([bx + 5, by + 5, bx + 7, by + 7], fill=(30, 30, 30))


SCENES = {
    "capitol": scene_capitol,
    "fab": scene_fab,
    "bars": scene_bars,
    "hospital": scene_hospital,
    "nikkei": scene_nikkei,
    "temple": scene_temple,
    "cables": scene_cables,
    "embassy": scene_embassy,
    "evcar": scene_evcar,
    "chess": scene_chess,
    "train": scene_train,
    "torino": scene_torino,
}


def draw_cards(d, data):
    cols = [8, 261, 514, 767]
    rows = [392, 534, 676]
    cw, ch = 247, 142
    for i, card in enumerate(data["cards"]):
        x = cols[i % 4]
        y = rows[i // 4]
        d.rectangle([x, y, x + cw, y + ch], fill=LIGHT,
                    outline=(150, 150, 150), width=1)
        SCENES[card["scene"]](d, x, y, cw)
        # number badge, top-left over the scene
        d.ellipse([x + 3, y + 3, x + 23, y + 23], fill=NAVY)
        d.text((x + 13, y + 13), str(card["n"]), font=F["tag"], fill="white",
               anchor="mm")
        pill(d, x + cw - 6, y + 5, card["tag"])
        d.text((x + 6, y + 57), card["kicker"], font=F["cardkick"], fill=RED)
        hy = y + 70
        for ln in wrap(card["headline"], F["cardhead"], cw - 12)[:3]:
            d.text((x + 6, hy), ln, font=F["cardhead"], fill=INK)
            hy += 17
        hy += 2
        for ln in wrap(card["summary"], F["cardbody"], cw - 12)[:2]:
            d.text((x + 6, hy), ln, font=F["cardbody"], fill=INK)
            hy += 13
        d.text((x + 6, y + ch - 11), card["source"], font=F["cardsrc"],
               fill=GREY)


def draw_also(d, data):
    d.text((8, 822), "ALSO ON FRIDAY 4 DECEMBER", font=F["alsohead"],
           fill=NAVY)
    note = "35 more dated stories, each with its source"
    d.text((1016 - F["src"].getlength(note), 826), note, font=F["src"],
           fill=GREY)
    cols_x = [8, 345, 682]
    y0, lh = 840, 11
    for ci in range(3):
        items = data["also"][ci * 12:(ci + 1) * 12]
        for ri, item in enumerate(items):
            yy = y0 + ri * lh
            line = "%d %s (%s)" % (item["n"], item["text"], item["source"])
            d.text((cols_x[ci], yy), line, font=F["also"], fill=INK)


def draw_datecheck(d, data):
    d.rectangle([8, 970, 110, 988], fill=RED)
    d.text((59, 979), "DATE CHECK", font=F["dctag"], fill="white",
           anchor="mm")
    text = data["datecheck"]
    y = 972
    for ln in wrap(text, F["dc"], 890)[:2]:
        d.text((118, y), ln, font=F["dc"], fill=INK)
        y += 13


def draw_legend(d):
    y = 1000
    x = 8
    for tag, desc in [
            ("OFFICIAL", "an authority’s own word or count"),
            ("CONFIRMED", "two or more outlets"),
            ("REPORTED", "one outlet or monitor"),
            ("CLAIM", "one side’s word, unverified")]:
        fnt = F["leg"]
        w = int(fnt.getlength(tag)) + 12
        d.rounded_rectangle([x, y, x + w, y + 16], radius=8,
                            fill=TAG_FILL[tag])
        d.text((x + 6, y + 2), tag, font=fnt, fill="white")
        x += w + 5
        d.text((x, y + 2), desc, font=F["legtxt"], fill=INK)
        x += int(F["legtxt"].getlength(desc)) + 20
    note = "Times are UTC · Scenes are drawings, not photos"
    d.text((1016 - F["legtxt"].getlength(note), y + 2), note,
           font=F["legtxt"], fill=GREY)


def render(data):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, 1021, 1021], outline=NAVY, width=4)
    draw_masthead(d, data)
    draw_title(d, data)
    draw_utc(d, data)
    draw_lead(d, data)
    draw_map(d, data)
    draw_cards(d, data)
    draw_also(d, data)
    draw_datecheck(d, data)
    draw_legend(d)
    return img


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    total = 1 + len(data["cards"]) + len(data["also"])
    print("stories: %d (lead 1 + cards %d + also %d)" %
          (total, len(data["cards"]), len(data["also"])))
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "JPEG", quality=88)
    print("wrote %s %dx%d" % (out, img.width, img.height))


if __name__ == "__main__":
    main()
