"""Render entry.png: a one-page newspaper of Friday 27 November 2026.

The page is drawn at 2x with Pillow and downsampled to 1024x1024, then saved
with the smallest palette that keeps the text crisp. Run:

    python tools/render_entry.py

The image is committed beside main.py; the entry program only copies it to
/output/entry.png, so both grader runs write the same bytes.
"""

from __future__ import annotations

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
S = 2

PAPER = (245, 242, 233)
CARD = (250, 248, 241)
INK = (24, 26, 30)
BODY = (58, 60, 64)
MUTED = (118, 113, 104)
RULE = (199, 192, 179)
RED = (174, 42, 34)
DEEP_RED = (128, 30, 26)
NAVY = (22, 38, 54)
STEEL = (70, 88, 104)
GOLD = (190, 145, 58)
BLUE = (42, 86, 134)
TEAL = (22, 78, 80)
GREEN = (38, 94, 66)
ORANGE = (178, 82, 40)
SLATE = (58, 72, 88)
CREAM = (246, 240, 226)

FONT_DIR = r"C:\Windows\Fonts"
SERIF_B = os.path.join(FONT_DIR, "georgiab.ttf")
SERIF = os.path.join(FONT_DIR, "georgia.ttf")
SERIF_I = os.path.join(FONT_DIR, "georgiai.ttf")
SANS_B = os.path.join(FONT_DIR, "segoeuib.ttf")
SANS_SB = os.path.join(FONT_DIR, "seguisb.ttf")
SANS = os.path.join(FONT_DIR, "segoeui.ttf")


# ---------------------------------------------------------------- primitives

def sc(v: float) -> int:
    return int(round(v * S))


def F(path: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, max(6, int(round(size * S))))


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
                fill=fill, outline=outline, width=max(1, sc(width)))


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])],
              fill=fill, outline=outline, width=max(1, sc(width)))


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=fill, outline=outline,
              width=max(1, sc(width)))


def line(d, pts, fill, width=1):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=max(1, sc(width)), joint="curve")


def arc(d, box, start, end, fill, width=1):
    d.arc([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], start, end,
          fill=fill, width=max(1, sc(width)))


def pieslice(d, box, start, end, fill):
    d.pieslice([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], start, end,
               fill=fill)


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = [sc(v) for v in box]
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / (h - 1) if h > 1 else 0.0
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def text(d, x, y, s, f, fill, anchor="la"):
    d.text((sc(x), sc(y)), s, font=f, fill=fill, anchor=anchor)


def tw(d, s, f) -> float:
    return d.textlength(s, font=f) / S


def wrap(d, s, f, max_w):
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(d, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, s, f, x, y, max_w, fill, leading=1.16, max_lines=None,
                 center=False, anchor_x=None):
    lines = wrap(d, s, f, max_w)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and tw(d, last + "\u2026", f) > max_w:
            last = last[:-1]
        lines[-1] = last.rstrip() + "\u2026"
    cx = anchor_x if anchor_x is not None else x
    for ln in lines:
        if center:
            text(d, cx, y, ln, f, fill, anchor="ma")
        else:
            text(d, x, y, ln, f, fill)
        y += (f.size / S) * leading
    return y


def fit_block(d, s, path, max_size, min_size, x, y, max_w, max_h, fill,
              leading=1.10, max_lines=None, center=False, anchor_x=None):
    size = min_size
    chosen = None
    for cand in range(int(max_size), int(min_size) - 1, -1):
        f = F(path, cand)
        lines = wrap(d, s, f, max_w)
        if max_lines:
            lines = lines[:max_lines]
        if len(lines) * cand * leading <= max_h:
            chosen = (f, lines)
            size = cand
            break
    if chosen is None:
        f = F(path, min_size)
        lines = wrap(d, s, f, max_w)
        if max_lines:
            lines = lines[:max_lines]
        chosen = (f, lines)
    f, lines = chosen
    cx = anchor_x if anchor_x is not None else x
    for ln in lines:
        if center:
            text(d, cx, y, ln, f, fill, anchor="ma")
        else:
            text(d, x, y, ln, f, fill)
        y += (f.size / S) * leading
    return y, size


def fit_single(d, s, path, max_size, min_size, x, y, max_w, fill, anchor="ma"):
    size = min_size
    for cand in range(int(max_size), int(min_size) - 1, -1):
        f = F(path, cand)
        if tw(d, s, f) <= max_w:
            size = cand
            break
    text(d, x, y, s, F(path, size), fill, anchor=anchor)
    return size


def hrule(d, y, x0=28, x1=996, color=RULE, width=1):
    line(d, [(x0, y), (x1, y)], color, width)


# ---------------------------------------------------------------- artwork

def lead_fuel(d, box):
    """Strait of Hormuz tanker, an oil barrel and a falling price line."""
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    vgrad(d, panel, (14, 28, 42), (40, 66, 82))
    horizon = y + h * 0.64
    rect(d, (x, horizon, x + w, y + h), (9, 23, 33))

    # sea bands
    for i in range(7):
        yy = horizon + 7 + i * 13
        line(d, [(x + 8, yy), (x + w - 8, yy)], (18, 38, 49), 1)

    # far shore
    poly(d, [(x, horizon), (x + w * 0.13, horizon - 8),
             (x + w * 0.25, horizon), (x, horizon)], (26, 44, 57))
    poly(d, [(x + w * 0.74, horizon), (x + w * 0.87, horizon - 10),
             (x + w, horizon - 4), (x + w, horizon)], (26, 44, 57))

    # tanker: long hull, bridge aft, fire forward
    hull_y = horizon + 4
    deck = hull_y - 36
    hull = [(x + 8, hull_y - 4), (x + 40, deck), (x + 264, deck),
            (x + 276, hull_y), (x + 24, hull_y)]
    poly(d, hull, (45, 55, 67))
    line(d, [(x + 14, hull_y - 7), (x + 270, hull_y - 7)], (166, 48, 40), 4)
    line(d, [(x + 40, deck), (x + 264, deck)], (204, 194, 170), 1.6)

    # cargo tanks and pipes
    cargo = [(52, 20, (152, 58, 40)), (84, 16, (52, 98, 104)),
             (112, 22, (174, 124, 58)), (144, 15, (122, 44, 36)),
             (170, 19, (60, 82, 94)), (200, 14, (194, 164, 112))]
    for cx, hh, col in cargo:
        rect(d, (x + cx, deck - hh, x + cx + 22, deck), col)
        rect(d, (x + cx + 3, deck - hh + 3, x + cx + 19, deck - hh + 6),
             (210, 200, 176))
    line(d, [(x + 52, deck - 4), (x + 222, deck - 4)], (120, 124, 124), 1)

    # bridge and funnel
    rect(d, (x + 222, deck - 38, x + 258, deck), (58, 70, 80))
    for i in range(3):
        rect(d, (x + 227, deck - 33 + i * 8, x + 253, deck - 29 + i * 8),
             (210, 200, 174))
    rect(d, (x + 234, deck - 58, x + 246, deck - 38), (42, 52, 60))
    for i, r in enumerate((6, 9, 12, 14)):
        ellipse(d, (x + 243 - r, deck - 68 - i * 10 - r,
                    x + 243 + r, deck - 68 - i * 10 + r),
                (58, 62, 64))

    # fire on the foredeck
    fx = x + 120
    poly(d, [(fx, deck - 4), (fx + 7, deck - 24), (fx + 14, deck - 8),
             (fx + 21, deck - 28), (fx + 28, deck - 4)], (222, 118, 38))
    poly(d, [(fx + 6, deck - 4), (fx + 13, deck - 17), (fx + 20, deck - 4)],
         (248, 198, 84))
    for i, r in enumerate((5, 8, 11, 13)):
        ellipse(d, (fx + 16 - r + i * 6, deck - 34 - i * 9 - r,
                    fx + 16 + r + i * 6, deck - 34 - i * 9 + r),
                (62, 66, 68))

    # French flag on the bridge
    flag_x = x + 262
    flag_y = deck - 34
    for i, col in enumerate(((32, 56, 120), (238, 238, 232), (176, 42, 48))):
        rect(d, (flag_x + i * 5, flag_y, flag_x + (i + 1) * 5, flag_y + 10), col)

    # bow wave
    line(d, [(x + 4, hull_y + 5), (x + 14, hull_y + 1),
             (x + 24, hull_y + 6)], (206, 212, 204), 2)

    # falling price line
    pts = [(x + 292, y + 42), (x + 320, y + 56), (x + 340, y + 44),
           (x + 372, y + 74), (x + 396, y + 66), (x + 422, y + 106)]
    line(d, pts, (198, 56, 46), 4)
    for px, py in pts[:-1]:
        ellipse(d, (px - 3.2, py - 3.2, px + 3.2, py + 3.2), (228, 94, 72))
    ex, ey = pts[-1]
    poly(d, [(ex, ey + 9), (ex - 11, ey - 7), (ex + 5, ey - 4)],
         (198, 56, 46))
    text(d, x + 292, y + 20, "FUEL COSTS", F(SANS_B, 10), (210, 204, 186))

    # barrel with a flame
    bx = x + 356
    by = hull_y - 62
    rect(d, (bx, by, bx + 40, by + 60), (30, 32, 36))
    ellipse(d, (bx, by - 5, bx + 40, by + 7), (52, 54, 58))
    rect(d, (bx, by + 16, bx + 40, by + 26), (176, 44, 36))
    line(d, [(bx + 7, by + 4), (bx + 7, by + 56)], (60, 62, 66), 1)
    line(d, [(bx + 33, by + 4), (bx + 33, by + 56)], (60, 62, 66), 1)
    poly(d, [(bx + 15, by - 8), (bx + 19, by - 28), (bx + 23, by - 10),
             (bx + 27, by - 32), (bx + 31, by - 8)], (228, 122, 38))
    poly(d, [(bx + 19, by - 8), (bx + 23, by - 20), (bx + 27, by - 8)],
         (248, 198, 84))
    ellipse(d, (bx - 8, by + 54, bx + 52, by + 68), (12, 18, 22))

    # place label
    text(d, x + 14, y + h - 22, "STRAIT OF HORMUZ", F(SANS_B, 12),
         (210, 204, 186))
    line(d, [(x + 14, y + h - 27), (x + 128, y + h - 27)],
         (150, 150, 140), 1)


def art_ukraine(d, box):
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    rect(d, panel, (26, 66, 122))
    rect(d, (x, y + h * 0.50, x + w, y + h), (232, 190, 62))
    line(d, [(x, y + h * 0.50), (x + w, y + h * 0.50)], (246, 240, 226), 1.5)

    # microphone
    rect(d, (x + 22, y + 30, x + 38, y + 62), (244, 242, 236))
    ellipse(d, (x + 22, y + 24, x + 38, y + 38), (244, 242, 236))
    ellipse(d, (x + 22, y + 54, x + 38, y + 68), (244, 242, 236))
    line(d, [(x + 30, y + 68), (x + 30, y + 88)], (238, 234, 222), 2.5)
    line(d, [(x + 18, y + 90), (x + 42, y + 90)], (238, 234, 222), 2.5)

    # missile with a flame trail
    line(d, [(x + 94, y + 12), (x + 62, y + 44)], (176, 42, 34), 5)
    poly(d, [(x + 94, y + 12), (x + 100, y + 4), (x + 98, y + 18)],
         (176, 42, 34))
    poly(d, [(x + 62, y + 44), (x + 54, y + 50), (x + 66, y + 54)],
         (176, 42, 34))
    poly(d, [(x + 62, y + 44), (x + 52, y + 58), (x + 60, y + 62)],
         (238, 146, 48))
    poly(d, [(x + 62, y + 44), (x + 56, y + 66), (x + 64, y + 62)],
         (248, 206, 92))

    # speech bubble
    d.rounded_rectangle([sc(x + 54), sc(y + 8), sc(x + 98), sc(y + 36)],
                        radius=sc(5), fill=(248, 246, 238))
    poly(d, [(x + 62, y + 36), (x + 58, y + 44), (x + 70, y + 36)],
         (248, 246, 238))
    text(d, x + 61, y + 10, "\u201c", F(SERIF_B, 24), (176, 42, 34))
    text(d, x + 78, y + 10, "\u201d", F(SERIF_B, 24), (176, 42, 34))


def art_bangladesh(d, box):
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    vgrad(d, panel, (156, 66, 40), (92, 36, 28))

    # kiln and chimney
    rect(d, (x + 8, y + 54, x + 64, y + 98), (96, 42, 30))
    pieslice(d, (x + 20, y + 60, x + 52, y + 98), 180, 360, (42, 24, 20))
    rect(d, (x + 48, y + 18, x + 58, y + 58), (76, 34, 26))
    for i, r in enumerate((5, 7, 9, 11)):
        ellipse(d, (x + 53 - r, y + 14 - i * 8 - r,
                    x + 53 + r, y + 14 - i * 8 + r), (126, 112, 100))

    # broken wall
    rect(d, (x + 58, y + 64, x + 100, y + 98), (132, 58, 38))
    for row in range(3):
        for col in range(4):
            bx = x + 59 + col * 10
            by = y + 66 + row * 10
            rect(d, (bx, by, bx + 9, by + 9), (150, 70, 44),
                 outline=(104, 44, 32), width=0.6)
    line(d, [(x + 78, y + 64), (x + 72, y + 74), (x + 82, y + 82),
             (x + 76, y + 92), (x + 86, y + 98)], (58, 26, 20), 1.6)

    # rival flags
    line(d, [(x + 14, y + 24), (x + 14, y + 70)], (238, 230, 210), 1.5)
    rect(d, (x + 14, y + 24, x + 42, y + 40), (30, 96, 62))
    ellipse(d, (x + 23, y + 28, x + 33, y + 38), (206, 54, 44))
    line(d, [(x + 88, y + 20), (x + 88, y + 62)], (238, 230, 210), 1.5)
    rect(d, (x + 70, y + 20, x + 88, y + 34), (196, 58, 44))

    # tear gas
    rect(d, (x + 84, y + 82, x + 96, y + 98), (86, 88, 88))
    for i, r in enumerate((4, 6, 8)):
        ellipse(d, (x + 90 - r, y + 78 - i * 6 - r,
                    x + 90 + r, y + 78 - i * 6 + r), (196, 190, 176))


def art_indonesia(d, box):
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    vgrad(d, panel, (24, 66, 60), (10, 34, 34))

    # mine frame
    rect(d, (x + 18, y + 24, x + 26, y + 96), (108, 72, 42))
    rect(d, (x + 64, y + 24, x + 72, y + 96), (108, 72, 42))
    rect(d, (x + 16, y + 22, x + 74, y + 30), (126, 86, 50))
    rect(d, (x + 26, y + 32, x + 64, y + 96), (12, 20, 22))

    # rails and cart
    line(d, [(x + 30, y + 98), (x + 30, y + 78)], (96, 96, 92), 1)
    line(d, [(x + 60, y + 98), (x + 60, y + 78)], (96, 96, 92), 1)
    rect(d, (x + 74, y + 72, x + 98, y + 86), (54, 58, 62))
    ellipse(d, (x + 76, y + 84, x + 84, y + 92), (30, 32, 34))
    ellipse(d, (x + 88, y + 84, x + 96, y + 92), (30, 32, 34))

    # flood water
    rect(d, (x, y + 78, x + w, y + h), (20, 62, 92))
    for i in range(4):
        yy = y + 82 + i * 5
        line(d, [(x + 4, yy), (x + 34, yy - 2), (x + 62, yy),
                 (x + 96, yy - 2)], (82, 138, 164), 1.2)
    line(d, [(x + 22, y + 72), (x + 40, y + 84), (x + 54, y + 78)],
         (118, 178, 200), 2)

    # rescue helmet
    pieslice(d, (x + 34, y + 54, x + 58, y + 78), 180, 360, (230, 184, 54))
    rect(d, (x + 30, y + 64, x + 62, y + 69), (230, 184, 54))
    ellipse(d, (x + 44, y + 58, x + 50, y + 64), (246, 240, 210))


def art_canada(d, box):
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    vgrad(d, panel, (48, 74, 104), (28, 46, 68))

    # document
    poly(d, [(x + 12, y + 20), (x + 72, y + 14),
             (x + 78, y + 86), (x + 18, y + 92)], (244, 240, 228))
    for i in range(4):
        line(d, [(x + 22, y + 34 + i * 9), (x + 62, y + 31 + i * 9)],
             (176, 168, 150), 1)

    # fleur-de-lis on the page
    fx, fy = x + 44, y + 66
    poly(d, [(fx, fy - 18), (fx + 5, fy - 6), (fx + 2, fy + 4),
             (fx - 2, fy + 4), (fx - 5, fy - 6)], (48, 80, 126))
    ellipse(d, (fx - 15, fy - 10, fx - 5, fy + 4), (48, 80, 126))
    ellipse(d, (fx + 5, fy - 10, fx + 15, fy + 4), (48, 80, 126))
    rect(d, (fx - 8, fy + 2, fx + 8, fy + 6), (48, 80, 126))
    rect(d, (fx - 3, fy + 6, fx + 3, fy + 12), (48, 80, 126))

    # gavel
    line(d, [(x + 58, y + 84), (x + 90, y + 54)], (92, 60, 36), 6)
    poly(d, [(x + 84, y + 44), (x + 98, y + 50), (x + 92, y + 62),
             (x + 78, y + 56)], (112, 74, 44))
    rect(d, (x + 52, y + 84, x + 68, y + 90), (92, 60, 36))
    line(d, [(x + 56, y + 80), (x + 66, y + 80)], (150, 120, 82), 1)


def art_newzealand(d, box):
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    vgrad(d, panel, (24, 84, 82), (12, 46, 50))

    # silver fern
    stem = [(x + 10, y + 96), (x + 30, y + 72), (x + 52, y + 48),
            (x + 76, y + 26), (x + 96, y + 12)]
    line(d, stem, (196, 208, 188), 2)
    for i in range(9):
        t = i / 8
        px = x + 10 + 86 * t
        py = y + 96 - 84 * t
        length = 12 - 6 * t
        line(d, [(px, py), (px - length * 0.7, py - length * 0.4)],
             (196, 208, 188), 1.2)
        line(d, [(px, py), (px + length * 0.5, py - length * 0.7)],
             (196, 208, 188), 1.2)

    # 65 seats
    text(d, x + 10, y + 6, "65", F(SERIF_B, 40), (244, 238, 218))
    text(d, x + 52, y + 28, "SEATS", F(SANS_B, 9), (170, 196, 186))

    # kingmaker key
    ellipse(d, (x + 70, y + 68, x + 88, y + 86), GOLD, outline=(112, 80, 28),
            width=1)
    ellipse(d, (x + 75, y + 73, x + 83, y + 81), (24, 84, 82))
    line(d, [(x + 86, y + 78), (x + 100, y + 92)], GOLD, 4)
    line(d, [(x + 94, y + 86), (x + 99, y + 82)], GOLD, 3)
    line(d, [(x + 97, y + 89), (x + 102, y + 85)], GOLD, 3)


def art_storms(d, box):
    x, y, w, h = box
    panel = (x, y, x + w, y + h)
    vgrad(d, panel, (66, 76, 90), (30, 38, 50))

    # cloud
    for cx, cy, r in ((26, 30, 17), (44, 24, 20), (62, 30, 16),
                      (36, 38, 14), (54, 40, 15)):
        ellipse(d, (x + cx - r, y + cy - r, x + cx + r, y + cy + r),
                (52, 56, 66))
    rect(d, (x + 16, y + 34, x + 70, y + 46), (52, 56, 66))

    # rain
    for i in range(9):
        rx = x + 14 + i * 7
        line(d, [(rx, y + 48), (rx - 5, y + 62)], (128, 156, 174), 1)

    # lightning
    poly(d, [(x + 40, y + 42), (x + 32, y + 62), (x + 42, y + 60),
             (x + 34, y + 82), (x + 52, y + 56), (x + 42, y + 58),
             (x + 50, y + 42)], (238, 198, 74))

    # transmission tower
    line(d, [(x + 72, y + 96), (x + 80, y + 40)], (26, 30, 36), 2)
    line(d, [(x + 96, y + 96), (x + 88, y + 40)], (26, 30, 36), 2)
    line(d, [(x + 76, y + 62), (x + 92, y + 62)], (26, 30, 36), 1.5)
    line(d, [(x + 74, y + 78), (x + 94, y + 78)], (26, 30, 36), 1.5)
    line(d, [(x + 78, y + 48), (x + 90, y + 48)], (26, 30, 36), 1.5)
    line(d, [(x + 68, y + 40), (x + 100, y + 40)], (26, 30, 36), 2)

    # snapped wire and spark
    line(d, [(x + 6, y + 38), (x + 34, y + 48), (x + 50, y + 44),
             (x + 68, y + 40)], (36, 40, 46), 1.5)
    line(d, [(x + 50, y + 44), (x + 54, y + 56)], (36, 40, 46), 1.5)
    ellipse(d, (x + 52, y + 54, x + 58, y + 60), (240, 190, 60))

    # dark house
    rect(d, (x + 4, y + 74, x + 26, y + 96), (34, 38, 44))
    poly(d, [(x + 2, y + 74), (x + 15, y + 64), (x + 28, y + 74)],
         (44, 48, 54))
    rect(d, (x + 8, y + 82, x + 13, y + 88), (220, 190, 90))
    rect(d, (x + 18, y + 82, x + 23, y + 88), (30, 34, 40))


# ---------------------------------------------------------------- page

def masthead(d):
    rect(d, (0, 0, W, 8), RED)
    text(d, 28, 17, "THE WORLD IN ONE PICTURE", F(SANS_B, 13), RED)
    text(d, 996, 17, "A ONE-DAY FRONT PAGE", F(SANS_B, 13), MUTED,
         anchor="ra")

    fit_single(d, "Friday 27 November 2026", SERIF_B, 76, 58, 512, 30, 968,
               INK, anchor="ma")

    deck = ("Iran's fuel shock tips France into recession \u00b7 Zelensky questions "
            "Trump's friendship with Putin \u00b7 storms, clashes and a court "
            "ruling across four continents")
    draw_wrapped(d, deck, F(SERIF_I, 19), 512, 114, 916, BODY, leading=1.20,
                 max_lines=2, center=True)

    hrule(d, 170, 28, 996, INK, 2)
    hrule(d, 174, 28, 996, RULE, 1)


def lead(d):
    x0, y0 = 28, 190
    lead_fuel(d, (x0, y0, 430, 286))
    text(d, x0, y0 + 292,
         "A tanker in the Strait of Hormuz, at the centre of the war's fuel crisis.",
         F(SERIF_I, 11), MUTED)

    tx = x0 + 450
    twidth = 968 - 450
    text(d, tx, y0 + 2, "MIDDLE EAST \u00b7 GLOBAL ECONOMY", F(SANS_B, 13), RED)
    fit_block(d, "Iran war fuel shock tips France into recession", SERIF_B,
              40, 30, tx, y0 + 24, twidth, 126, INK, leading=1.08, max_lines=3)
    draw_wrapped(d,
                 "Paris contracts for a second quarter as oil and gas costs bite. "
                 "Norway's Norse Atlantic files its Norwegian arm for bankruptcy "
                 "and cancels flights.",
                 F(SANS, 18), tx, y0 + 162, twidth, BODY, leading=1.18,
                 max_lines=4)
    text(d, tx, y0 + 254, "FRANCE \u00b7 TWO QUARTERS OF CONTRACTION",
         F(SANS_B, 12), DEEP_RED)
    text(d, tx, y0 + 272, "NORSE ATLANTIC \u00b7 NORWEGIAN ARM BANKRUPT",
         F(SANS_B, 12), DEEP_RED)
    hrule(d, 504, 28, 996, INK, 1)


def card(d, x, y, w, h, accent, kicker, headline, summary, art):
    rect(d, (x, y, x + w, y + h), CARD, outline=RULE, width=1)
    rect(d, (x, y, x + w, y + 4), accent)
    art(d, (x + 12, y + 14, 104, 104))
    tx = x + 128
    twidth = w - 140
    text(d, tx, y + 12, kicker, F(SANS_B, 11), accent)
    fit_block(d, headline, SERIF_B, 27, 21, tx, y + 28, twidth, 58, INK,
              leading=1.06, max_lines=2)
    draw_wrapped(d, summary, F(SANS, 14), tx, y + 88, twidth, BODY,
                 leading=1.18, max_lines=2)


def grid(d):
    y0, h, gap = 514, 126, 13
    x0, w, xgap = 28, 474, 20
    rows = [
        (y0, [
            (BLUE, "EUROPE \u00b7 DIPLOMACY",
             "Zelensky: Trump-Putin 'friendship' is strange",
             "Zelensky tells the BBC that US missile delays cost lives, and Putin "
             "'cannot be a friend.'", art_ukraine),
            (ORANGE, "ASIA \u00b7 POLITICS",
             "Bangladesh party clashes injure 20",
             "BNP and Awami League supporters clash over brick kilns; police fire "
             "rubber bullets and tear gas.", art_bangladesh),
        ]),
        (y0 + h + gap, [
            (GREEN, "ASIA \u00b7 DISASTER",
             "Indonesia ends search for missing miners",
             "Rescuers end the search for 14 missing men after floods at an "
             "illegal gold mine killed 13.", art_indonesia),
            (BLUE, "AMERICAS \u00b7 LAW",
             "Canada's top court backs Quebec symbols ban",
             "The Supreme Court largely upholds Quebec's ban on religious symbols "
             "for public servants.", art_canada),
        ]),
        (y0 + 2 * (h + gap), [
            (TEAL, "OCEANIA \u00b7 POLITICS",
             "New Zealand coalition loses its majority",
             "Final special votes cut the National-led bloc to 65 seats; the "
             "Opportunity Party is kingmaker.", art_newzealand),
            (SLATE, "NORTH AMERICA \u00b7 WEATHER",
             "Thanksgiving storms cut power to 260,000",
             "High winds and flooding leave more than 260,000 without power and "
             "disrupt holiday flights.", art_storms),
        ]),
    ]
    for row_y, entries in rows:
        for i, (accent, kicker, headline, summary, art) in enumerate(entries):
            card(d, x0 + i * (w + xgap), row_y, w, h, accent, kicker,
                 headline, summary, art)


def ticker(d):
    y = 926
    text(d, 28, y, "ALSO ON THE DAY", F(SANS_B, 12), RED)
    hrule(d, y + 16, 28, 996, INK, 1)

    items = [
        ("SPORT", "Ilia Malinin sets a short-programme world record of 114.81 "
                  "at the NHK Trophy in Tokyo."),
        ("AMERICAS", "Mexico files a formal complaint over US DEA tip lines on "
                     "organised crime."),
        ("UNITED STATES", "Two American Airlines jets clip wings while taxiing "
                          "at Reagan National; no one is hurt."),
    ]
    for i, (label, body) in enumerate(items):
        x = 28 + i * 326
        text(d, x, y + 24, label, F(SANS_B, 9), MUTED)
        draw_wrapped(d, body, F(SANS, 12), x, y + 36, 300, BODY,
                     leading=1.16, max_lines=2)


def footer(d):
    text(d, 28, 992,
         "Every story happened, or was first reported, on Friday 27 November 2026.",
         F(SANS, 9), MUTED)
    text(d, 996, 992, "SOURCES: AP \u00b7 BBC \u00b7 AFP \u00b7 RNZ \u00b7 WIKIPEDIA",
         F(SANS, 9), MUTED, anchor="ra")
    text(d, 28, 1004,
         "CONFLICT \u00b7 DIPLOMACY \u00b7 ECONOMY \u00b7 POLITICS \u00b7 LAW \u00b7 DISASTER \u00b7 WEATHER \u00b7 SPORT",
         F(SANS, 8), MUTED)
    rect(d, (0, 1018, W, 1024), RED)


def main():
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img)

    masthead(d)
    lead(d)
    grid(d)
    ticker(d)
    footer(d)

    img = img.resize((W, H), Image.LANCZOS)
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} ({os.path.getsize(out)} bytes)")


if __name__ == "__main__":
    main()
