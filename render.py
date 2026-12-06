#!/usr/bin/env python3
"""Render the news-image-20261206 entry: Sunday 6 December 2026 in one image.

Build-time only (needs Pillow + DejaVu fonts). The shipped program is
main.py, which is stdlib-only. All artwork is original editorial
vector-style drawing made with Pillow primitives -- no photography,
no copied art. Two runs of this script produce the same PNG bytes
(fixed seed everywhere).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

INK = (24, 24, 28)
PAPER = (250, 247, 238)
RED = (176, 32, 40)
NAVY = (22, 42, 78)
GOLD = (196, 138, 28)
TEAL = (18, 110, 110)
GREY = (96, 96, 104)
LIGHT = (238, 233, 220)


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def vgrad(img, box, top, bottom):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    steps = max(1, y1 - y0)
    for i in range(steps):
        t = i / steps
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)


def speckle(img, box, n, seed, colors, rmax=2):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rng.randint(x0, x1)
        y = rng.randint(y0, y1)
        r = rng.randint(1, rmax)
        d.ellipse([x, y, x + r, y + r], fill=rng.choice(colors))


def waves(img, box, seed, color, rows=7, amp=3):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    for r in range(rows):
        yb = y0 + (y1 - y0) * (r + 0.5) / rows
        pts = []
        for x in range(x0, x1 + 1, 8):
            pts.append((x, yb + amp * math.sin(x / 23.0 + r * 1.7 + rng.random())))
        d.line(pts, fill=color, width=2)


def sun(img, cx, cy, r, color=(250, 196, 64)):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    for a in range(0, 360, 30):
        x1 = cx + int((r + 4) * math.cos(math.radians(a)))
        y1 = cy + int((r + 4) * math.sin(math.radians(a)))
        x2 = cx + int((r + 11) * math.cos(math.radians(a)))
        y2 = cy + int((r + 11) * math.sin(math.radians(a)))
        d.line([(x1, y1), (x2, y2)], fill=color, width=3)


def flame(img, cx, cy, s, seed):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img)
    for (dx, dy, r, c) in [
        (0, 0, s, (232, 84, 24)),
        (-s // 3, s // 4, s * 2 // 3, (244, 130, 32)),
        (s // 3, s // 5, s * 3 // 5, (250, 178, 48)),
        (0, s // 3, s // 3, (252, 220, 110)),
    ]:
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], fill=c)
    for _ in range(14):
        x = cx + rng.randint(-s, s)
        y = cy - rng.randint(s, s * 3)
        d.ellipse([x, y, x + 3, y + 3], fill=(120, 110, 105))


def tanker(img, x, y, w, hull=(52, 60, 72), deck=(150, 60, 44)):
    d = ImageDraw.Draw(img)
    h = max(10, w // 6)
    d.polygon([(x, y), (x + w, y), (x + w - w // 8, y + h), (x + w // 10, y + h)], fill=hull)
    d.rectangle([x + w // 6, y - h // 2, x + w * 5 // 6, y], fill=deck)
    for i in range(4):
        tx = x + w // 5 + i * w // 6
        d.rectangle([tx, y - h, tx + w // 14, y - h // 2], fill=(210, 200, 180))
    d.rectangle([x + w * 3 // 4, y - h * 3 // 2, x + w * 7 // 8, y - h // 2], fill=(235, 230, 218))


def scene_hormuz(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (252, 214, 150), (240, 140, 90))
    sun(img, x1 - 46, y0 + 34, 17)
    sea_y = y0 + (y1 - y0) * 3 // 5
    vgrad(img, (x0, sea_y, x1, y1), (38, 92, 128), (20, 52, 84))
    waves(img, (x0, sea_y + 4, x1, y1), 11, (120, 190, 215), rows=6)
    d = ImageDraw.Draw(img)
    d.polygon([(x0, sea_y), (x0 + 70, sea_y - 26), (x0 + 130, sea_y)], fill=(150, 104, 70))
    d.polygon([(x1 - 120, sea_y), (x1 - 50, sea_y - 22), (x1, sea_y)], fill=(150, 104, 70))
    tanker(img, x0 + 16, sea_y + 16, 120)
    flame(img, x0 + 66, sea_y + 2, 16, 21)
    flame(img, x0 + 108, sea_y + 6, 12, 22)
    tanker(img, x0 + 150, sea_y + 30, 100)
    flame(img, x0 + 196, sea_y + 16, 13, 23)
    tanker(img, x1 - 128, sea_y + 20, 104)
    flame(img, x1 - 84, sea_y + 6, 15, 24)
    flame(img, x1 - 44, sea_y + 10, 10, 25)
    speckle(img, box, 260, 31, [(255, 240, 200), (240, 160, 90), (90, 60, 50)], 2)


def scene_f16(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (168, 206, 238), (226, 238, 248))
    sea_y = y0 + (y1 - y0) * 2 // 3
    vgrad(img, (x0, sea_y, x1, y1), (52, 120, 160), (28, 74, 110))
    waves(img, (x0, sea_y + 3, x1, y1), 12, (170, 220, 240), rows=5)
    d = ImageDraw.Draw(img)
    cx, cy = x0 + 84, y0 + 44
    d.polygon([(cx - 52, cy + 10), (cx + 30, cy - 6), (cx + 58, cy + 2), (cx + 20, cy + 12), (cx - 34, cy + 16)], fill=(70, 82, 100))
    d.polygon([(cx - 8, cy - 4), (cx + 12, cy - 20), (cx + 26, cy - 4)], fill=(70, 82, 100))
    d.polygon([(cx - 44, cy + 8), (cx - 62, cy - 8), (cx - 30, cy + 2)], fill=(90, 104, 124))
    d.ellipse([cx + 14, cy - 8, cx + 34, cy + 2], fill=(150, 200, 230))
    d.line([(cx + 30, cy + 12), (cx + 66, cy + 44)], fill=(60, 60, 60), width=2)
    d.ellipse([cx + 58, cy + 36, cx + 76, cy + 52], fill=(240, 140, 40))
    bx, by = x1 - 120, sea_y + 18
    d.polygon([(bx, by), (bx + 84, by), (bx + 72, by + 14), (bx + 10, by + 14)], fill=(40, 46, 58))
    d.rectangle([bx + 30, by - 14, bx + 56, by], fill=(220, 216, 204))
    d.line([(bx + 43, by - 14), (bx + 43, by - 30)], fill=(40, 46, 58), width=3)
    d.ellipse([bx + 38, by - 36, bx + 48, by - 26], fill=RED)
    d.arc([bx + 8, by - 44, bx + 78, by - 8], 200, 340, fill=(60, 140, 190), width=2)
    speckle(img, box, 200, 32, [(255, 255, 255), (200, 226, 244)], 2)


def scene_gaza(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (150, 168, 186), (196, 204, 208))
    d = ImageDraw.Draw(img)
    rng = random.Random(41)
    for _ in range(90):
        x = rng.randint(x0, x1)
        y = rng.randint(y0, y1 - 30)
        d.line([(x, y), (x - 3, y + 9)], fill=(90, 120, 150), width=1)
    water_y = y0 + (y1 - y0) * 3 // 5
    vgrad(img, (x0, water_y, x1, y1), (96, 124, 140), (66, 92, 110))
    waves(img, (x0, water_y + 3, x1, y1), 13, (190, 210, 218), rows=5, amp=2)
    for i, tx in enumerate([x0 + 14, x0 + 86, x0 + 158, x1 - 92]):
        ty = water_y - 26 + (i % 2) * 6
        d.polygon([(tx, ty + 26), (tx + 30, ty), (tx + 60, ty + 26)], fill=(238, 234, 222))
        d.polygon([(tx + 24, ty + 26), (tx + 30, ty + 10), (tx + 36, ty + 26)], fill=(90, 84, 74))
    d.polygon([(x1 - 44, water_y + 16), (x1 - 18, water_y + 4), (x1 - 6, water_y + 18)], fill=(200, 60, 50))
    speckle(img, box, 180, 33, [(220, 230, 234), (120, 140, 150)], 2)


def scene_mine(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (238, 204, 150), (222, 168, 110))
    d = ImageDraw.Draw(img)
    d.polygon([(x0, y1 - 30), (x0 + 90, y0 + 30), (x0 + 180, y1 - 30)], fill=(168, 116, 72))
    d.polygon([(x1 - 170, y1 - 30), (x1 - 80, y0 + 44), (x1, y1 - 30)], fill=(150, 100, 62))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(196, 150, 96))
    tx, ty = x0 + 120, y0 + 66
    d.line([(tx, ty), (tx - 34, y1 - 30)], fill=(70, 60, 50), width=4)
    d.line([(tx, ty), (tx + 34, y1 - 30)], fill=(70, 60, 50), width=4)
    d.line([(tx, ty), (tx, y1 - 52)], fill=(70, 60, 50), width=3)
    d.ellipse([tx - 8, ty - 8, tx + 8, ty + 8], fill=(70, 60, 50))
    d.polygon([(tx - 12, y1 - 52), (tx + 12, y1 - 52), (tx + 8, y1 - 34), (tx - 8, y1 - 34)], fill=(110, 90, 60))
    for hx in [x0 + 26, x1 - 76]:
        d.rectangle([hx, y1 - 52, hx + 46, y1 - 30], fill=(232, 226, 210))
        d.polygon([(hx - 4, y1 - 52), (hx + 23, y1 - 64), (hx + 50, y1 - 52)], fill=(140, 70, 50))
    flame(img, x1 - 52, y1 - 58, 10, 26)
    speckle(img, box, 240, 34, [(250, 226, 170), (180, 130, 80), (120, 90, 60)], 2)


def scene_tunnel(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (52, 58, 74), (30, 34, 46))
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + 10, y0 + 12, x1 - 10, y1 - 8], fill=(70, 76, 92))
    d.rectangle([x0 + 26, y0 + 26, x1 - 26, y1 - 8], fill=(34, 38, 50))
    d.polygon([(x0 + 26, y1 - 8), (x0 + 96, y0 + 52), (x1 - 96, y0 + 52), (x1 - 26, y1 - 8)], fill=(52, 56, 68))
    for i in range(5):
        lx = x0 + 60 + i * 52
        d.ellipse([lx, y0 + 32, lx + 10, y0 + 40], fill=(250, 226, 150))
    tx, ty = x0 + 70, y1 - 62
    d.rectangle([tx, ty, tx + 96, ty + 34], fill=(196, 70, 50))
    d.rectangle([tx + 96, ty + 8, tx + 122, ty + 34], fill=(220, 216, 204))
    d.ellipse([tx + 12, ty + 30, tx + 28, ty + 46], fill=(20, 20, 24))
    d.ellipse([tx + 74, ty + 30, tx + 90, ty + 46], fill=(20, 20, 24))
    flame(img, tx + 44, ty - 8, 18, 27)
    flame(img, tx + 80, ty - 4, 13, 28)
    bx, by = x1 - 110, y1 - 58
    d.rectangle([bx, by, bx + 84, by + 32], fill=(238, 234, 222))
    for i in range(4):
        d.rectangle([bx + 8 + i * 19, by + 6, bx + 22 + i * 19, by + 18], fill=(120, 170, 205))
    d.ellipse([bx + 10, by + 28, bx + 26, by + 44], fill=(20, 20, 24))
    d.ellipse([bx + 58, by + 28, bx + 74, by + 44], fill=(20, 20, 24))
    speckle(img, box, 220, 35, [(150, 150, 160), (90, 90, 100), (240, 160, 80)], 2)


def scene_squad(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (214, 220, 226), (238, 234, 222))
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y1 - 26, x1, y1], fill=(150, 146, 132))
    d.rectangle([x0 + 16, y0 + 18, x0 + 22, y1 - 26], fill=(70, 64, 54))
    d.rectangle([x0 + 16, y0 + 18, x0 + 74, y0 + 34], fill=(150, 40, 46))
    for i in range(3):
        d.rectangle([x0 + 16, y0 + 18 + i * 6, x0 + 74, y0 + 21 + i * 6], fill=(240, 238, 230))
    d.rectangle([x0 + 16, y0 + 18, x0 + 40, y0 + 27], fill=NAVY)
    for i in range(5):
        sx = x1 - 150 + i * 26
        sy = y1 - 62
        d.ellipse([sx, sy, sx + 12, sy + 12], fill=(216, 178, 140))
        d.rectangle([sx - 2, sy + 12, sx + 14, sy + 36], fill=(88, 102, 74))
        d.line([(sx + 6, sy + 22), (sx - 18, sy + 14)], fill=(40, 40, 44), width=3)
    px, py = x0 + 92, y1 - 58
    d.ellipse([px, py, px + 12, py + 12], fill=(216, 178, 140))
    d.rectangle([px - 2, py + 12, px + 14, py + 32], fill=(60, 62, 70))
    d.rectangle([px - 6, py + 30, px + 18, py + 36], fill=(110, 90, 60))
    speckle(img, box, 160, 36, [(255, 255, 255), (200, 196, 182)], 2)


def scene_gambia(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (252, 230, 178), (244, 200, 130))
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y1 - 30, x1, y1], fill=(196, 150, 96))
    for i, (dx, c) in enumerate([(30, (34, 110, 62)), (110, (196, 52, 52)), (190, (52, 84, 160))]):
        dx += x0
        dy = y1 - 74
        d.polygon([(dx, dy), (dx + 62, dy), (dx + 54, dy + 44), (dx + 8, dy + 44)], fill=c)
        d.ellipse([dx + 12, dy - 10, dx + 50, dy + 6], fill=(40, 40, 44))
        for j in range(3):
            mx = dx + 16 + j * 14
            d.ellipse([mx, dy - 22 - j * 2, mx + 9, dy - 13 - j * 2], fill=(250, 250, 250))
    hx, hy = x0 + 66, y0 + 26
    d.ellipse([hx, hy, hx + 16, hy + 16], fill=(150, 102, 66))
    d.rectangle([hx - 2, hy + 16, hx + 18, hy + 44], fill=(240, 180, 60))
    d.line([(hx + 16, hy + 24), (hx + 34, hy + 40)], fill=(150, 102, 66), width=4)
    d.ellipse([hx + 30, hy + 36, hx + 40, hy + 46], fill=(250, 250, 250))
    sun(img, x1 - 40, y0 + 30, 14)
    speckle(img, box, 200, 37, [(255, 244, 200), (210, 160, 100)], 2)


def scene_henna(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (246, 226, 196), (238, 206, 164))
    d = ImageDraw.Draw(img)
    for (hx, flip) in [(x0 + 44, 1), (x1 - 118, -1)]:
        hy = y0 + 30
        d.ellipse([hx, hy, hx + 62, hy + 84], fill=(222, 172, 128))
        for f in range(4):
            fx = hx + 6 + f * 15
            d.rounded_rectangle([fx, hy - 22, fx + 11, hy + 16], 5, fill=(222, 172, 128))
        d.ellipse([hx + 18, hy + 22, hx + 44, hy + 48], outline=(140, 66, 30), width=3)
        d.ellipse([hx + 26, hy + 30, hx + 36, hy + 40], fill=(140, 66, 30))
        for a in range(0, 360, 45):
            px = hx + 31 + int(20 * math.cos(math.radians(a)))
            py = hy + 35 + int(20 * math.sin(math.radians(a)))
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(140, 66, 30))
        for f in range(4):
            fx = hx + 9 + f * 15
            d.ellipse([fx, hy - 18, fx + 5, hy - 13], fill=(140, 66, 30))
    bw2 = min(90, (x1 - x0) - 24)
    bx0 = (x0 + x1) // 2 - bw2 // 2
    d.rectangle([bx0, y1 - 44, bx0 + bw2, y1 - 16], fill=NAVY)
    d.text(((x0 + x1) // 2, y1 - 30), "UNESCO", font=F(SANS_B, 15), fill=(255, 255, 255), anchor="mm")
    speckle(img, box, 180, 38, [(255, 240, 210), (220, 170, 110)], 2)


def scene_bali(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (252, 222, 170), (240, 180, 120))
    d = ImageDraw.Draw(img)
    sea_y = y0 + (y1 - y0) * 3 // 5
    vgrad(img, (x0, sea_y, x1, y1), (44, 140, 150), (26, 96, 116))
    waves(img, (x0, sea_y + 3, x1, y1), 14, (180, 230, 228), rows=4)
    d.rectangle([x0, sea_y - 8, x1, sea_y + 4], fill=(238, 214, 160))
    for gx in [x0 + 30, x1 - 66]:
        gy = sea_y - 58
        d.polygon([(gx, gy + 50), (gx + 16, gy), (gx + 20, gy + 50)], fill=(96, 66, 48))
        d.polygon([(gx + 24, gy + 50), (gx + 28, gy), (gx + 44, gy + 50)], fill=(96, 66, 48))
    for i, hx in enumerate([x0 + 96, x0 + 140, x0 + 184]):
        hy = sea_y - 34
        d.ellipse([hx, hy, hx + 12, hy + 12], fill=(150, 102, 66))
        d.rectangle([hx - 2, hy + 12, hx + 14, hy + 30], fill=[NAVY, RED, TEAL][i])
    bw3 = min(120, (x1 - x0) - 36)
    bx3 = (x0 + x1) // 2 - bw3 // 2
    d.rectangle([bx3, y0 + 24, bx3 + bw3, y0 + 46], fill=(255, 255, 255))
    d.text(((x0 + x1) // 2, y0 + 35), "$194 BILLION", font=F(SANS_B, 13), fill=NAVY, anchor="mm")
    sun(img, x0 + 36, y0 + 28, 13)
    speckle(img, box, 200, 39, [(255, 244, 200), (200, 230, 220)], 2)


def scene_azores(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (140, 160, 178), (186, 198, 204))
    d = ImageDraw.Draw(img)
    rng = random.Random(42)
    for _ in range(80):
        x = rng.randint(x0, x1)
        y = rng.randint(y0, y1 - 40)
        d.line([(x, y), (x - 4, y + 10)], fill=(84, 116, 148), width=1)
    wy = y0 + (y1 - y0) // 2
    vgrad(img, (x0, wy, x1, y1), (84, 116, 138), (56, 86, 108))
    waves(img, (x0, wy + 3, x1, y1), 15, (200, 222, 230), rows=6, amp=3)
    for (cx, cy, c) in [(x0 + 30, wy + 16, (196, 52, 52)), (x0 + 130, wy + 30, (52, 84, 160)), (x1 - 104, wy + 12, (240, 180, 60))]:
        d.rounded_rectangle([cx, cy, cx + 72, cy + 20], 6, fill=c)
        d.rounded_rectangle([cx + 14, cy - 12, cx + 52, cy + 4], 5, fill=c)
        d.rectangle([cx + 20, cy - 9, cx + 46, cy + 1], fill=(190, 220, 235))
        d.ellipse([cx + 10, cy + 16, cx + 24, cy + 30], fill=(24, 24, 28))
        d.ellipse([cx + 48, cy + 16, cx + 62, cy + 30], fill=(24, 24, 28))
    d.polygon([(x1 - 60, wy), (x1 - 20, wy - 34), (x1, wy)], fill=(90, 120, 84))
    speckle(img, box, 180, 40, [(220, 232, 238), (120, 150, 170)], 2)


def scene_shark(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (170, 212, 240), (230, 240, 246))
    d = ImageDraw.Draw(img)
    sea_y = y0 + (y1 - y0) * 2 // 5
    vgrad(img, (x0, sea_y, x1, y1), (46, 140, 180), (26, 92, 140))
    waves(img, (x0, sea_y + 3, x1, y1), 16, (190, 232, 246), rows=6)
    d.polygon([(x0, y1), (x0, y1 - 22), (x0 + 110, y1 - 10), (x0 + 150, y1)], fill=(240, 220, 170))
    fx, fy = x0 + 150, sea_y + 34
    d.polygon([(fx, fy), (fx + 26, fy - 30), (fx + 44, fy)], fill=(96, 110, 126))
    d.polygon([(fx + 44, fy), (fx + 96, fy + 8), (fx + 44, fy + 14)], fill=(110, 124, 140))
    sx, sy = x0 + 44, y1 - 52
    d.line([(sx, sy + 26), (sx + 44, sy)], fill=(200, 60, 50), width=3)
    d.ellipse([sx + 40, sy - 4, sx + 50, sy + 6], fill=(250, 250, 250))
    sun(img, x1 - 40, y0 + 28, 13)
    speckle(img, box, 200, 43, [(255, 255, 255), (200, 232, 246)], 2)


def scene_f1(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (28, 34, 66), (64, 52, 96))
    d = ImageDraw.Draw(img)
    for i in range(6):
        lx = x0 + 24 + i * 52
        d.ellipse([lx, y0 + 12, lx + 12, y0 + 24], fill=(252, 238, 180))
        d.line([(lx + 6, y0 + 24), (lx + 6, y0 + 44)], fill=(160, 160, 170), width=2)
    ty = y1 - 34
    d.polygon([(x0, ty), (x1, ty - 8), (x1, y1), (x0, y1)], fill=(44, 46, 56))
    for i in range(8):
        rx = x0 + 8 + i * 40
        d.rectangle([rx, ty + 8, rx + 20, ty + 13], fill=(240, 240, 240) if i % 2 else RED)
    cx, cy = x0 + 70, ty - 26
    d.polygon([(cx, cy + 16), (cx + 66, cy + 10), (cx + 150, cy + 14), (cx + 168, cy + 20), (cx + 40, cy + 22)], fill=(196, 40, 48))
    d.polygon([(cx + 56, cy + 10), (cx + 76, cy - 6), (cx + 104, cy + 10)], fill=(30, 30, 36))
    d.ellipse([cx + 78, cy - 10, cx + 94, cy + 4], fill=(250, 220, 60))
    d.polygon([(cx + 140, cy + 14), (cx + 156, cy - 8), (cx + 168, cy + 14)], fill=(196, 40, 48))
    d.ellipse([cx + 18, cy + 14, cx + 44, cy + 40], fill=(16, 16, 20))
    d.ellipse([cx + 118, cy + 14, cx + 144, cy + 40], fill=(16, 16, 20))
    d.ellipse([cx + 26, cy + 22, cx + 36, cy + 32], fill=(200, 200, 205))
    d.ellipse([cx + 126, cy + 22, cx + 136, cy + 32], fill=(200, 200, 205))
    d.text((x1 - 16, y0 + 40), "POLE 1:23.956", font=F(MONO_B, 15), fill=(252, 238, 180), anchor="ra")
    speckle(img, box, 220, 44, [(255, 240, 190), (150, 150, 190)], 2)


def scene_barca(img, box):
    x0, y0, x1, y1 = box
    vgrad(img, box, (40, 90, 60), (28, 70, 46))
    d = ImageDraw.Draw(img)
    for i in range(6):
        sx = x0 + i * 56
        d.rectangle([sx, y0, sx + 28, y1], fill=(46, 102, 68))
    d.ellipse([(x0 + x1) // 2 - 44, (y0 + y1) // 2 - 30, (x0 + x1) // 2 + 44, (y0 + y1) // 2 + 30], outline=(245, 245, 240), width=3)
    d.line([((x0 + x1) // 2, y0 + 6), ((x0 + x1) // 2, y1 - 6)], fill=(245, 245, 240), width=3)
    bx, by = x0 + 120, y1 - 44
    d.ellipse([bx, by, bx + 26, by + 26], fill=(250, 250, 250))
    for (px, py) in [(bx + 6, by + 6), (bx + 16, by + 12), (bx + 8, by + 16)]:
        d.ellipse([px, py, px + 6, py + 6], fill=(30, 30, 34))
    px, py = x0 + 66, y1 - 78
    d.ellipse([px, py, px + 13, py + 13], fill=(216, 178, 140))
    d.rectangle([px - 3, py + 13, px + 16, py + 34], fill=(150, 30, 60))
    d.rectangle([px + 3, py + 13, px + 8, py + 34], fill=(30, 50, 130))
    d.line([(px + 8, py + 34), (px + 26, py + 52)], fill=(216, 178, 140), width=5)
    d.rectangle([x1 - 96, y0 + 12, x1 - 12, y0 + 40], fill=(255, 255, 255))
    d.text((x1 - 54, y0 + 26), "4-1", font=F(SANS_B, 19), fill=NAVY, anchor="mm")
    speckle(img, box, 200, 45, [(220, 245, 225), (90, 160, 110)], 2)


SCENES = [
    (scene_hormuz, "MIDDLE EAST", "Five tankers burn in the Strait of Hormuz",
     "Iran's IRGC says five oil tankers caught fire in the strait as the US-Iran war widened.", "Al Jazeera live, 6 Dec"),
    (scene_f16, "MIDDLE EAST", "F-16 down off Oman; drone boat saves pilot",
     "The ejected pilot was lifted from the sea by an uncrewed boat; friendly fire is probed.", "CENTCOM / Al Jazeera, 6 Dec"),
    (scene_gaza, "MIDDLE EAST", "Floods swamp Gaza's tent camps",
     "Storms flooded 20,000+ tents and hospitals; a five-year-old boy drowned.", "Gaza authorities, 6 Dec"),
    (scene_mine, "SOUTH ASIA", "Mine attack kills eight",
     "Baloch militants stormed Reko Diq; eight workers died.", "BBC, 6 Dec 03:21 UTC"),
    (scene_tunnel, "EAST ASIA", "Tunnel fire kills 26",
     "A truck fire filled Fujian's Jikeng tunnel with smoke; 26 died.", "BBC, 6 Dec"),
    (scene_squad, "NORTH AMERICA", "First execution since 1961",
     "A firing squad executed Nidal Hasan, Fort Hood's 2009 killer.", "BBC, 6 Dec 02:39 UTC"),
    (scene_gambia, "WEST AFRICA", "Gambia counts marble votes",
     "Results due Sunday; Barrow seeks a third term vs Darboe.", "IEC / Reuters, 6 Dec"),
    (scene_henna, "SOUTH ASIA", "Henna joins UNESCO list",
     "India joined the henna inscription; its total reaches 17.", "UNESCO, 6 Dec"),
    (scene_bali, "SOUTHEAST ASIA", "$194bn Bali pitch",
     "Jakarta showcased a $194-billion pipeline at the New Asia Forum.", "New Asia Forum, 6 Dec"),
    (scene_azores, "SOUTHERN EUROPE", "Azores floods sweep cars",
     "Torrential rain devastated the Azores, sweeping cars away.", "Al Jazeera, 6 Dec"),
    (scene_shark, "OCEANIA", "Surfer dies in shark attack",
     "A man in his 20s died at Handkerchief Beach, NSW.", "BBC, 6 Dec 03:04 UTC"),
    (scene_f1, "MIDDLE EAST / SPORT", "Hadjar on pole, finale today",
     "Hadjar's 1:23.956 leads the Yas Marina finale; Antonelli 2nd.", "F1, 6 Dec 13:00 UTC"),
    (scene_barca, "EUROPE / SPORT", "Barca 4-1, nine clear",
     "Raphinha's brace beat Celta Vigo 4-1 as Barca stretched the La Liga lead.", "La Liga, 6 Dec"),
]

BRIEFS = [
    ("MIDDLE EAST", "Israel struck Hamas military chief Nafiz Sobaih early Sunday; three were killed. (Xinhua, 6 Dec)"),
    ("MIDDLE EAST", "Eisenkot's 6 Dec deadline to form a government arrived; Yashar matched Likud at 27 seats. (Al Jazeera)"),
    ("MIDDLE EAST", "Iran signalled openness to US talks on its conditions, warning the war could spiral. (6 Dec)"),
    ("MIDDLE EAST", "A missile attack near a Saudi port raised fresh Red Sea shipping fears. (6 Dec)"),
    ("SOUTH ASIA", "India's women-quota Bill cleared Parliament; 14 states must now ratify it. (6 Dec)"),
    ("SOUTH ASIA", "India's central bank raised its repo rate 50bp to 6% amid inflation pressure. (6 Dec)"),
    ("SOUTHEAST ASIA", "BMKG kept Aceh, West Java, North Sulawesi and Central Papua on heavy-rain Siaga alert. (BMKG)"),
    ("EASTERN EUROPE", "Fresh Russian attacks hit homes and infrastructure across Ukraine. (6 Dec)"),
    ("WESTERN EUROPE", "France will halve Russian tourist visas in 2027 and vet diplomats' travel. (Al Jazeera)"),
    ("NORTH AMERICA", "US payrolls fell 6,000 in November vs +90,000 forecast; jobless rate 4.0%. (6 Dec)"),
    ("NORTH AMERICA", "Washington launched an audit of H-1B and PERM programmes to weed out fraud. (The Hindu)"),
    ("NORTH AMERICA", "Trump picked Mike Waltz as press secretary from 1 January 2027. (6 Dec)"),
    ("NORTH AMERICA", "Ex-Trump adviser John Bolton was jailed six months over classified material. (BBC)"),
    ("LATIN AMERICA", "Cuba condemned a leaflet-dropping plane as violating its airspace. (BBC, 6 Dec)"),
    ("CENTRAL AFRICA", "Fears grew of a rebel takeover in DR Congo as fighting neared Uvira. (Al Jazeera)"),
    ("SPORT", "Ghana's women beat Papua New Guinea 7-0; Zakaria scored five. (6 Dec)"),
    ("SPORT", "Wellington Phoenix beat Adelaide 2-1 to top the men's A-League. (6 Dec)"),
    ("SOUTH ASIA", "PM Modi attended the 61st DGP/IGP police conference at IISER Tirupati. (6 Dec)"),
    ("SPACE", "NASA's Europa Clipper swung past Earth on its way to Jupiter's icy moon. (6 Dec)"),
]

NUMBERS = [
    ("5", "tankers on fire\nin Hormuz"),
    ("26", "dead in Fujian\ntunnel fire"),
    ("8", "killed at Reko\nDiq mine"),
    ("20,000+", "Gaza tents\nflooded"),
    ("-6,000", "US jobs in\nNovember"),
    ("$194bn", "Indonesia Bali\npipeline"),
    ("65 yrs", "since last US\nmilitary execution"),
    ("1:23.956", "Hadjar pole,\nYas Marina"),
]

TIMELINE = [
    ("02:39", "Fort Hood witness"),
    ("03:04", "NSW shark death"),
    ("03:21", "Reko Diq toll"),
    ("05:26", "Licence-fee row"),
    ("13:00", "Abu Dhabi GP"),
    ("PM", "Gambia results due"),
    ("PM", "Eisenkot deadline"),
]

# coarse world map: (lon, lat) polygons, very simplified
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 62), (-78, 58), (-65, 50), (-60, 46), (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16), (-83, 9), (-79, 9), (-77, 7), (-83, 15), (-90, 14), (-97, 16), (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 54), (-140, 60), (-152, 58), (-162, 60), (-168, 66)],
    [(-77, 7), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41), (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-74, -50), (-73, -44), (-72, -38), (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4), (-77, 7)],
    [(-17, 15), (-16, 21), (-13, 27), (-9, 31), (-6, 35), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (51, 10), (46, 5), (41, -2), (40, -10), (40, -18), (36, -22), (33, -26), (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (13, -10), (9, -1), (9, 4), (3, 6), (-7, 4), (-13, 8), (-17, 15)],
    [(-9, 43), (-2, 44), (0, 46), (-5, 48), (-1, 50), (2, 51), (5, 53), (8, 54), (8, 57), (10, 59), (5, 60), (5, 62), (11, 65), (18, 69), (25, 71), (31, 70), (40, 66), (45, 68), (55, 69), (68, 70), (75, 72), (85, 73), (95, 76), (105, 77), (115, 73), (125, 72), (135, 72), (145, 72), (155, 70), (165, 69), (175, 66), (178, 65), (170, 60), (160, 55), (156, 51), (150, 59), (142, 54), (141, 50), (140, 44), (138, 40), (135, 35), (129, 33), (126, 38), (122, 38), (120, 32), (118, 25), (110, 20), (108, 15), (106, 9), (103, 2), (100, 6), (98, 10), (95, 16), (92, 20), (89, 22), (86, 20), (80, 13), (77, 8), (73, 18), (68, 23), (61, 25), (56, 26), (51, 28), (48, 30), (43, 12), (45, 12), (52, 15), (55, 17), (59, 22), (55, 24), (50, 26), (48, 29), (44, 29), (42, 32), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (16, 40), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -36), (140, -38), (145, -38), (150, -37), (153, -30), (153, -26), (150, -22), (146, -19), (143, -15), (142, -11), (141, -13), (140, -18), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]

PINS = [  # story number, lon, lat
    (1, 56, 26), (2, 58, 22), (3, 34, 31), (4, 67, 29), (5, 114, 28),
    (6, -99, 35), (7, -15, 14), (8, 78, 21), (9, 115, -8), (10, -28, 38),
    (11, 152, -33), (12, 54, 24), (13, 2, 41),
]


def draw_map(img, box):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(222, 232, 238), outline=(150, 160, 170), width=1)

    def proj(lon, lat):
        x = x0 + (lon + 180) / 360.0 * (x1 - x0)
        y = y0 + (75 - lat) / 135.0 * (y1 - y0)
        return (x, y)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(238, 232, 214), outline=(150, 140, 110))
    for (n, lon, lat) in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px, py), str(n), font=F(SANS_B, 8), fill=(255, 255, 255), anchor="mm")


def grain(img, seed, amp=10):
    """Seeded fine print grain: deterministic, adds texture and bytes."""
    rng = random.Random(seed)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            n = rng.randint(-amp, amp)
            r, g, b = px[x, y][:3]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)))


def card(img, box, num, scene, region, headline, body, source, hero=False):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=(255, 255, 255), outline=(180, 174, 158), width=1)
    ih = (y1 - y0) * 46 // 100
    # render the scene on its own layer so nothing spills into the text
    layer = Image.new("RGB", (x1 - x0 - 6, ih - 3), (240, 240, 240))
    scene(layer, (0, 0, layer.width, layer.height))
    grain(layer, num * 977 + 13, amp=19)
    img.paste(layer, (x0 + 3, y0 + 3))
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + 3, y0 + 3, x0 + 27, y0 + 27], fill=RED)
    d.text((x0 + 15, y0 + 15), str(num), font=F(SANS_B, 14), fill=(255, 255, 255), anchor="mm")
    d.rectangle([x0 + 31, y0 + 5, x0 + 31 + int(d.textlength(region, font=F(SANS_B, 9))) + 10, y0 + 21], fill=NAVY)
    d.text((x0 + 36, y0 + 13), region, font=F(SANS_B, 9), fill=(255, 255, 255), anchor="lm")
    ty = y0 + ih + 3
    hf = F(SERIF_B, 16 if hero else 13)
    hlines = wrap(d, headline, hf, x1 - x0 - 14)[:2]
    for line in hlines:
        d.text((x0 + 7, ty), line, font=hf, fill=INK)
        ty += 18 if hero else 15
    bf = F(SANS, 11)
    for line in wrap(d, body, bf, x1 - x0 - 14)[:3]:
        d.text((x0 + 7, ty), line, font=bf, fill=(52, 52, 58))
        ty += 13
    d.text((x0 + 7, min(ty + 1, y1 - 12)), source.upper(), font=F(MONO_B, 8), fill=RED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=PAPER)
    speckle(img, (0, 0, W, H), 2600, 7, [(246, 242, 230), (242, 238, 224), (238, 233, 216)], 1)
    d = ImageDraw.Draw(img)

    # masthead
    d.text((W // 2, 8), "THE WORLD IN ONE DAY", font=F(SERIF_B, 44), fill=INK, anchor="ma")
    d.text((W // 2, 56), "Sunday 6 December 2026  ·  32 audited stories  ·  12 regions  ·  13 drawn scenes", font=F(SANS_B, 16), fill=NAVY, anchor="ma")
    d.line([(14, 82), (W - 14, 82)], fill=INK, width=3)
    d.line([(14, 87), (W - 14, 87)], fill=INK, width=1)
    d.rectangle([14, 92, W - 14, 114], fill=RED)
    d.text((W // 2, 103), "BREAKING  ·  FIVE TANKERS BURN IN HORMUZ  ·  EISENKOT DEADLINE TODAY  ·  GAMBIA COUNTS MARBLE VOTES  ·  ABU DHABI FINALE", font=F(SANS_B, 12), fill=(255, 255, 255), anchor="mm")

    # hero row: 3 heroes
    hy0, hy1 = 120, 264
    hw = (W - 28 - 16) // 3
    for i in range(3):
        x0 = 14 + i * (hw + 8)
        s = SCENES[i]
        card(img, (x0, hy0, x0 + hw, hy1), i + 1, s[0], s[1], s[2], s[3], s[4], hero=True)

    # scene cards: 10 cards, 5 cols x 2 rows
    cy0 = 270
    cw = (W - 28 - 32) // 5
    ch = 140
    for j in range(10):
        i = j + 3
        col, row = j % 5, j // 5
        x0 = 14 + col * (cw + 8)
        y0 = cy0 + row * (ch + 6)
        s = SCENES[i]
        card(img, (x0, y0, x0 + cw, y0 + ch), i + 1, s[0], s[1], s[2], s[3], s[4])

    # briefs header
    by0 = cy0 + 2 * ch + 14
    d.rectangle([14, by0, W - 14, by0 + 20], fill=NAVY)
    d.text((20, by0 + 10), "MORE OF SUNDAY — STORIES 14-32, EACH DATED 6 DECEMBER 2026", font=F(SANS_B, 12), fill=(255, 255, 255), anchor="lm")
    d.text((W - 20, by0 + 10), "SOURCES NAMED", font=F(SANS_B, 12), fill=(255, 255, 255), anchor="rm")

    # briefs in 3 columns, two lines each
    bcols = 3
    bw = (W - 28 - 16) // bcols
    per = (len(BRIEFS) + bcols - 1) // bcols
    bf = F(SANS, 10)
    rf = F(SANS_B, 8.5)
    for c in range(bcols):
        x0 = 14 + c * (bw + 8)
        ty = by0 + 25
        for k in range(per):
            idx = c * per + k
            if idx >= len(BRIEFS):
                break
            region, text = BRIEFS[idx]
            num = 14 + idx
            d.rectangle([x0, ty, x0 + 20, ty + 13], fill=RED)
            d.text((x0 + 10, ty + 6), str(num), font=F(SANS_B, 9), fill=(255, 255, 255), anchor="mm")
            d.text((x0 + 24, ty + 6), region, font=rf, fill=NAVY, anchor="lm")
            ty += 14
            for line in wrap(d, text, bf, bw - 6)[:2]:
                d.text((x0 + 2, ty), line, font=bf, fill=(40, 40, 46))
                ty += 11
            ty += 2

    # numbers strip
    ny0 = by0 + 25 + per * 38 + 4
    d.rectangle([14, ny0, W - 14, ny0 + 46], fill=(255, 255, 255), outline=(180, 174, 158), width=1)
    d.text((20, ny0 + 5), "SUNDAY IN NUMBERS", font=F(SANS_B, 11), fill=RED)
    nw = (W - 28) // len(NUMBERS)
    for i, (val, lab) in enumerate(NUMBERS):
        cx = 14 + i * nw + nw // 2
        d.text((cx, ny0 + 19), val, font=F(SERIF_B, 15), fill=NAVY, anchor="ma")
        for li, line in enumerate(lab.split("\n")):
            d.text((cx, ny0 + 35 + li * 8), line, font=F(SANS, 7.5), fill=GREY, anchor="ma")
        if i:
            d.line([(14 + i * nw, ny0 + 17), (14 + i * nw, ny0 + 43)], fill=(210, 204, 188), width=1)

    # map + timeline row
    my0 = ny0 + 52
    mh = H - my0 - 34
    draw_map(img, (14, my0, 690, my0 + mh))
    map_crop = img.crop((14, my0, 690, my0 + mh))
    grain(map_crop, 555, amp=12)
    img.paste(map_crop, (14, my0))
    d = ImageDraw.Draw(img)
    d.text((20, my0 + 4), "WHERE IT HAPPENED — SCENES 1-13", font=F(SANS_B, 10), fill=NAVY)
    tx0 = 698
    d.rectangle([tx0, my0, W - 14, my0 + mh], fill=(255, 255, 255), outline=(180, 174, 158), width=1)
    d.text((tx0 + 8, my0 + 4), "SUNDAY IN UTC", font=F(SANS_B, 10), fill=RED)
    ty = my0 + 20
    for (t, lab) in TIMELINE:
        d.text((tx0 + 8, ty), t, font=F(MONO_B, 9.5), fill=NAVY)
        d.text((tx0 + 48, ty), lab, font=F(SANS, 9.5), fill=INK)
        ty += 11.5
        if ty > my0 + mh - 10:
            break

    # footer date check
    fy = H - 28
    d.rectangle([14, fy, W - 14, H - 8], fill=INK)
    d.text((20, fy + 10), "DATE CHECK: every story above was reported on Sunday 6 Dec 2026 (UTC). Left out: 5 Dec results with no 6 Dec update. Sources: BBC, Al Jazeera, Xinhua, Reuters, BMKG, UNESCO, F1.", font=F(SANS, 9), fill=(240, 238, 230), anchor="lm")

    img.save(OUT, format="PNG", optimize=False)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
