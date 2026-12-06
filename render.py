#!/usr/bin/env python3
"""Deterministic 1024x1024 news broadsheet renderer (news-image-20261206 v3)."""
import os
import random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 247, 238)
INK = (24, 24, 28)
RED = (176, 32, 40)
NAVY = (22, 42, 78)
GOLD = (196, 138, 28)
TEAL = (18, 110, 110)
GREY = (96, 96, 104)
LIGHT = (238, 233, 220)
WHITE = (255, 255, 255)
CARD_OUTLINE = (180, 174, 158)
FOOT_FG = (240, 238, 230)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(BASE_DIR, "entry.png")

_FONT_CACHE = {}


def font(name, size):
    key = (name, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(FONT_DIR + name, int(size))
    return _FONT_CACHE[key]


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"
MONO_B = "DejaVuSansMono-Bold.ttf"
MONO = "DejaVuSansMono.ttf"


def wrap_text(text, fnt, maxw):
    words = text.split()
    lines = []
    cur = ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if fnt.getlength(trial) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def wrap_limit(text, fnt, maxw, maxlines):
    lines = wrap_text(text, fnt, maxw)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        last = lines[-1]
        while len(last) > 1 and fnt.getlength(last + "\u2026") > maxw:
            last = last[:-1]
        lines[-1] = last.rstrip() + "\u2026"
    return lines


def fit_lines(text, maxw, maxlines, sizes):
    best = None
    for sz in sizes:
        fnt = font(SANS, sz)
        lines = wrap_text(text, fnt, maxw)
        if len(lines) <= maxlines:
            return fnt, lines
        best = (fnt, lines)
    fnt = best[0]
    return fnt, wrap_limit(text, fnt, maxw, maxlines)


def draw_lines(d, x, y, lines, fnt, fill, lh):
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=fnt, fill=fill, anchor="la")


def vgrad(d, x0, y0, x1, y1, c0, c1):
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / max(1, n - 1)
        c = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
        d.line([x0, y0 + i, x1, y0 + i], fill=c)


def add_grain(img, seed, amp=17, step=2):
    rnd = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            r = min(255, max(0, r + rnd.randint(-amp, amp)))
            g = min(255, max(0, g + rnd.randint(-amp, amp)))
            b = min(255, max(0, b + rnd.randint(-amp, amp)))
            px[x, y] = ((r // step) * step, (g // step) * step, (b // step) * step)
    return img


def new_scene(w, h, base):
    img = Image.new("RGB", (w, h), base)
    return img, ImageDraw.Draw(img)


def speckle(d, n=2600, seed=7):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.randint(0, W - 1)
        y = rnd.randint(0, H - 1)
        if rnd.random() < 0.55:
            c = (rnd.randint(228, 238), rnd.randint(225, 235), rnd.randint(214, 226))
        else:
            c = (rnd.randint(250, 253), rnd.randint(247, 250), rnd.randint(238, 243))
        d.point((x, y), fill=c)


def scene_1(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.58), (250, 160, 80), (250, 205, 130))
    r = int(h * 0.13)
    d.ellipse([int(w * 0.46) - r, int(h * 0.30) - r, int(w * 0.46) + r, int(h * 0.30) + r], fill=(255, 215, 110))
    d.rectangle([0, int(h * 0.58), w, h], fill=(45, 90, 135))
    for i in range(4):
        y = int(h * (0.64 + 0.08 * i))
        d.line([0, y, w, y], fill=(70, 120, 165), width=1)
    d.polygon([(0, int(h * 0.72)), (0, 0), (int(w * 0.18), 0), (int(w * 0.10), int(h * 0.66))], fill=(205, 165, 95))
    d.polygon([(w, int(h * 0.70)), (w, 0), (int(w * 0.84), 0), (int(w * 0.91), int(h * 0.64))], fill=(190, 150, 85))
    for fx, fy, s in [(0.24, 0.66, 1.0), (0.5, 0.72, 1.15), (0.74, 0.67, 0.95)]:
        bx = int(w * fx); by = int(h * fy); bw = int(w * 0.16 * s); bh = int(h * 0.10)
        d.polygon([(bx - bw // 2, by), (bx + bw // 2, by), (bx + bw // 3, by + bh), (bx - bw // 3, by + bh)], fill=(55, 55, 65))
        d.rectangle([bx - int(bw * 0.12), by - int(h * 0.06), bx + int(bw * 0.12), by], fill=(75, 75, 85))
        d.polygon([(bx - int(bw * 0.1), by - int(h * 0.05)), (bx, by - int(h * 0.20)), (bx + int(bw * 0.1), by - int(h * 0.05))], fill=(255, 170, 40))
        d.polygon([(bx - int(bw * 0.05), by - int(h * 0.05)), (bx, by - int(h * 0.13)), (bx + int(bw * 0.05), by - int(h * 0.05))], fill=(255, 235, 120))
        for k in range(3):
            d.ellipse([bx - int(bw * 0.15) + k * int(bw * 0.08), by - int(h * 0.24) - k * int(h * 0.03),
                       bx + int(bw * 0.05) + k * int(bw * 0.08), by - int(h * 0.17) - k * int(h * 0.03)], fill=(90, 85, 85))


def scene_2(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.7), (120, 170, 215), (185, 215, 235))
    for cx, cy, rr in [(0.2, 0.2, 0.10), (0.5, 0.15, 0.08), (0.8, 0.22, 0.11)]:
        rr2 = int(h * rr); x = int(w * cx); y = int(h * cy)
        d.ellipse([x - rr2, y - rr2 // 2, x + rr2, y + rr2 // 2], fill=(235, 240, 245))
    d.rectangle([0, int(h * 0.7), w, h], fill=(35, 95, 150))
    for i in range(3):
        y = int(h * (0.75 + 0.07 * i)); d.line([0, y, w, y], fill=(70, 130, 180))
    jx, jy = int(w * 0.38), int(h * 0.30)
    d.polygon([(jx, jy), (jx + int(w * 0.24), jy - int(h * 0.05)), (jx + int(w * 0.30), jy), (jx + int(w * 0.10), jy + int(h * 0.06))], fill=(150, 155, 160))
    d.polygon([(jx + int(w * 0.12), jy), (jx + int(w * 0.06), jy + int(h * 0.16)), (jx + int(w * 0.16), jy + int(h * 0.02))], fill=(130, 135, 140))
    d.polygon([(jx + int(w * 0.22), jy - int(h * 0.04)), (jx + int(w * 0.20), jy - int(h * 0.15)), (jx + int(w * 0.26), jy - int(h * 0.05))], fill=(130, 135, 140))
    d.ellipse([jx - int(w * 0.02), jy - int(h * 0.02), jx + int(w * 0.02), jy + int(h * 0.02)], fill=(90, 95, 105))
    px, py = int(w * 0.72), int(h * 0.22); pr = int(h * 0.11)
    d.pieslice([px - pr, py - pr, px + pr, py + pr], 180, 360, fill=(235, 120, 40))
    d.arc([px - pr, py - pr, px + pr, py + pr], 180, 360, fill=(180, 80, 20), width=1)
    d.line([px - pr + 2, py, px - int(w * 0.02), py + int(h * 0.12)], fill=(120, 90, 60))
    d.line([px + pr - 2, py, px + int(w * 0.02), py + int(h * 0.12)], fill=(120, 90, 60))
    d.ellipse([px - int(w * 0.02), py + int(h * 0.12), px + int(w * 0.02), py + int(h * 0.17)], fill=(60, 50, 45))
    bx, by = int(w * 0.74), int(h * 0.80)
    d.polygon([(bx - int(w * 0.09), by), (bx + int(w * 0.09), by), (bx + int(w * 0.06), by + int(h * 0.08)), (bx - int(w * 0.06), by + int(h * 0.08))], fill=(60, 60, 70))
    d.rectangle([bx - int(w * 0.03), by - int(h * 0.05), bx + int(w * 0.03), by], fill=(90, 90, 100))
    d.arc([bx - int(w * 0.10), by - int(h * 0.14), bx + int(w * 0.10), by + int(h * 0.02)], 200, 340, fill=(210, 40, 40), width=2)
    d.line([bx, by - int(h * 0.02), bx + int(w * 0.08), by - int(h * 0.12)], fill=(210, 40, 40))


def scene_3(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.62), (150, 150, 155), (110, 112, 118))
    for i in range(18):
        x = int((i * 37) % w); y = int((i * 13) % int(h * 0.6))
        d.line([x, y, x - int(w * 0.01), y + int(h * 0.08)], fill=(180, 185, 190))
    d.rectangle([0, int(h * 0.58), w, h], fill=(95, 120, 140))
    for i in range(3):
        y = int(h * (0.66 + 0.10 * i)); d.line([0, y, w, y], fill=(130, 155, 170))
    for fx in [0.16, 0.38, 0.60, 0.82]:
        bx = int(w * fx); by = int(h * 0.52); bw = int(w * 0.16); th = int(h * 0.20)
        d.polygon([(bx - bw // 2, by + th), (bx, by), (bx + bw // 2, by + th)], fill=(235, 235, 230))
        d.polygon([(bx - bw // 4, by + th), (bx, by + int(th * 0.35)), (bx + bw // 4, by + th)], fill=(60, 60, 65))
        d.rectangle([bx - bw // 2, by + th - int(h * 0.02), bx + bw // 2, by + th], fill=(170, 175, 180))
    d.rectangle([0, int(h * 0.68), w, h], fill=(80, 105, 130))
    for i in range(3):
        y = int(h * (0.74 + 0.08 * i)); d.line([0, y, w, y], fill=(110, 135, 155))
    cx, cy = int(w * 0.5), int(h * 0.80); r = int(h * 0.07)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(210, 50, 45), width=3)
    d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], fill=(80, 105, 130))
    d.line([int(w * 0.1), int(h * 0.86), int(w * 0.22), int(h * 0.83)], fill=(120, 90, 70), width=2)


def scene_4(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.5), (205, 195, 175), (225, 215, 195))
    d.rectangle([0, int(h * 0.75), w, h], fill=(150, 115, 70))
    d.polygon([(0, int(h * 0.75)), (0, int(h * 0.5)), (int(w * 0.4), int(h * 0.42)), (int(w * 0.7), int(h * 0.7))], fill=(150, 110, 65))
    d.polygon([(w, int(h * 0.75)), (w, int(h * 0.45)), (int(w * 0.65), int(h * 0.5)), (int(w * 0.85), int(h * 0.72))], fill=(130, 95, 55))
    bx, by = int(w * 0.28), int(h * 0.78); top = int(h * 0.30)
    d.line([bx - int(w * 0.10), by, bx, top], fill=(55, 45, 35), width=3)
    d.line([bx + int(w * 0.10), by, bx, top], fill=(55, 45, 35), width=3)
    d.line([bx - int(w * 0.07), int(h * 0.50), bx + int(w * 0.07), int(h * 0.50)], fill=(55, 45, 35), width=2)
    d.ellipse([bx - int(w * 0.05), top - int(h * 0.05), bx + int(w * 0.05), top + int(h * 0.05)], outline=(55, 45, 35), width=3)
    d.rectangle([bx - int(w * 0.04), int(h * 0.55), bx + int(w * 0.04), int(h * 0.70)], outline=(60, 60, 65), width=2)
    d.line([bx, int(h * 0.50), bx, int(h * 0.55)], fill=(60, 60, 65), width=2)
    for fx in [0.62, 0.78]:
        hx = int(w * fx); hy = int(h * 0.70)
        d.rectangle([hx - int(w * 0.05), hy - int(h * 0.12), hx + int(w * 0.05), hy], fill=(200, 190, 170))
        d.polygon([(hx - int(w * 0.07), hy - int(h * 0.12)), (hx, hy - int(h * 0.22)), (hx + int(w * 0.07), hy - int(h * 0.12))], fill=(140, 70, 50))
    fx = int(w * 0.5); fy = int(h * 0.80)
    d.polygon([(fx - int(w * 0.03), fy), (fx, fy - int(h * 0.14)), (fx + int(w * 0.03), fy)], fill=(230, 110, 40))
    d.polygon([(fx - int(w * 0.015), fy), (fx, fy - int(h * 0.08)), (fx + int(w * 0.015), fy)], fill=(255, 210, 90))


def scene_5(d, w, h):
    d.rectangle([0, 0, w, h], fill=(30, 30, 33))
    d.pieslice([int(w * 0.05), int(h * 0.08), int(w * 0.95), int(h * 0.95)], 180, 360, fill=(55, 55, 60))
    d.rectangle([int(w * 0.05), int(h * 0.5), int(w * 0.95), h], fill=(50, 50, 55))
    d.pieslice([int(w * 0.12), int(h * 0.18), int(w * 0.88), int(h * 0.95)], 180, 360, fill=(35, 35, 40))
    d.rectangle([int(w * 0.12), int(h * 0.55), int(w * 0.88), h], fill=(35, 35, 40))
    d.polygon([(int(w * 0.2), h), (int(w * 0.45), int(h * 0.6)), (int(w * 0.55), int(h * 0.6)), (int(w * 0.8), h)], fill=(45, 45, 48))
    for i in range(4):
        lx = int(w * (0.25 + 0.16 * i)); ly = int(h * (0.22 + 0.03 * i))
        d.ellipse([lx - 3, ly - 3, lx + 3, ly + 3], fill=(255, 230, 150))
        d.line([lx, ly, lx, ly + int(h * 0.05)], fill=(255, 210, 120))
    d.rectangle([int(w * 0.58), int(h * 0.5), int(w * 0.82), int(h * 0.72)], fill=(225, 225, 220))
    for i in range(3):
        d.rectangle([int(w * (0.61 + 0.06 * i)), int(h * 0.54), int(w * (0.64 + 0.06 * i)), int(h * 0.60)], fill=(120, 150, 170))
    d.rectangle([int(w * 0.16), int(h * 0.58), int(w * 0.42), int(h * 0.78)], fill=(170, 40, 35))
    d.rectangle([int(w * 0.16), int(h * 0.66), int(w * 0.24), int(h * 0.80)], fill=(140, 35, 30))
    d.polygon([(int(w * 0.2), int(h * 0.58)), (int(w * 0.28), int(h * 0.38)), (int(w * 0.36), int(h * 0.58))], fill=(240, 140, 40))
    d.polygon([(int(w * 0.25), int(h * 0.58)), (int(w * 0.31), int(h * 0.44)), (int(w * 0.36), int(h * 0.58))], fill=(255, 220, 110))
    for k in range(3):
        d.ellipse([int(w * (0.2 + 0.03 * k)), int(h * (0.30 - 0.02 * k)), int(w * (0.32 + 0.03 * k)), int(h * (0.40 - 0.02 * k))], fill=(70, 65, 70))
    for wx in [0.22, 0.36]:
        cx = int(w * wx); cy = int(h * 0.80); r = int(h * 0.05)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 22))


def scene_6(d, w, h):
    vgrad(d, 0, 0, w, h, (175, 175, 175), (140, 140, 140))
    d.rectangle([0, int(h * 0.78), w, h], fill=(110, 105, 95))
    px, py = int(w * 0.07), int(h * 0.12); fw = int(w * 0.16); fh = int(h * 0.30)
    d.line([px, py, px, py + fh + int(h * 0.2)], fill=(90, 80, 70), width=2)
    for i in range(7):
        col = (190, 40, 45) if i % 2 == 0 else (235, 235, 235)
        d.rectangle([px, py + i * (fh / 7), px + fw, py + (i + 1) * (fh / 7)], fill=col)
    d.rectangle([px, py, px + int(fw * 0.45), py + int(fh * 0.45)], fill=(40, 55, 120))
    for i in range(3):
        for j in range(3):
            d.ellipse([px + 4 + i * 6, py + 4 + j * 6, px + 6 + i * 6, py + 6 + j * 6], fill=(235, 235, 235))
    cx, cy = int(w * 0.80), int(h * 0.62)
    d.rectangle([cx - int(w * 0.05), cy - int(h * 0.04), cx + int(w * 0.05), cy + int(h * 0.16)], fill=(80, 60, 45))
    d.line([cx - int(w * 0.04), cy + int(h * 0.16), cx - int(w * 0.05), cy + int(h * 0.24)], fill=(80, 60, 45), width=2)
    d.line([cx + int(w * 0.04), cy + int(h * 0.16), cx + int(w * 0.05), cy + int(h * 0.24)], fill=(80, 60, 45), width=2)
    d.ellipse([cx - int(w * 0.03), cy - int(h * 0.10), cx + int(w * 0.03), cy - int(h * 0.04)], fill=(190, 150, 120))
    d.rectangle([cx - int(w * 0.04), cy - int(h * 0.05), cx + int(w * 0.04), cy + int(h * 0.12)], fill=(160, 120, 95))
    d.line([cx - int(w * 0.06), cy - int(h * 0.01), cx + int(w * 0.06), cy + int(h * 0.02)], fill=(60, 50, 40), width=2)
    for i in range(5):
        sx = int(w * (0.20 + 0.11 * i)); sy = int(h * 0.58)
        d.ellipse([sx - int(w * 0.018), sy - int(h * 0.20), sx + int(w * 0.018), sy - int(h * 0.14)], fill=(70, 95, 55))
        d.rectangle([sx - int(w * 0.022), sy - int(h * 0.15), sx + int(w * 0.022), sy + int(h * 0.05)], fill=(60, 85, 50))
        d.line([sx - int(w * 0.02), sy + int(h * 0.05), sx - int(w * 0.03), sy + int(h * 0.16)], fill=(45, 60, 40), width=2)
        d.line([sx + int(w * 0.02), sy + int(h * 0.05), sx + int(w * 0.03), sy + int(h * 0.16)], fill=(45, 60, 40), width=2)
        d.line([sx + int(w * 0.01), sy - int(h * 0.10), sx + int(w * 0.08), sy - int(h * 0.10)], fill=(30, 30, 30), width=2)


def scene_7(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.62), (250, 190, 120), (250, 225, 170))
    r = int(h * 0.09); sx = int(w * 0.82); sy = int(h * 0.20)
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 220, 120))
    d.rectangle([0, int(h * 0.62), w, h], fill=(120, 150, 80))
    d.rectangle([0, int(h * 0.62), w, int(h * 0.66)], fill=(100, 130, 65))
    for fx, col in [(0.18, (40, 140, 70)), (0.42, (190, 45, 45)), (0.66, (40, 70, 160))]:
        bx = int(w * fx); by = int(h * 0.42); bw = int(w * 0.16); bh = int(h * 0.34)
        d.rectangle([bx - bw // 2, by, bx + bw // 2, by + bh], fill=col)
        d.ellipse([bx - bw // 2, by - int(h * 0.03), bx + bw // 2, by + int(h * 0.03)], fill=(230, 230, 220))
        d.ellipse([bx - bw // 2, by + bh - int(h * 0.02), bx + bw // 2, by + bh + int(h * 0.02)], fill=(30, 30, 30))
        for k in range(3):
            mx = bx - int(bw * 0.3) + k * int(bw * 0.3); my = by - int(h * 0.03)
            d.ellipse([mx - 2, my - 2, mx + 2, my + 2], fill=(255, 255, 255))
            d.line([mx, my - int(h * 0.12), mx, my - 2], fill=(210, 210, 210))
    vx, vy = int(w * 0.86), int(h * 0.50)
    d.ellipse([vx - int(w * 0.025), vy - int(h * 0.14), vx + int(w * 0.025), vy - int(h * 0.08)], fill=(90, 60, 40))
    d.rectangle([vx - int(w * 0.03), vy - int(h * 0.09), vx + int(w * 0.03), vy + int(h * 0.10)], fill=(60, 90, 140))
    d.line([vx - int(w * 0.02), vy + int(h * 0.10), vx - int(w * 0.025), vy + int(h * 0.20)], fill=(40, 40, 45), width=2)
    d.line([vx + int(w * 0.02), vy + int(h * 0.10), vx + int(w * 0.025), vy + int(h * 0.20)], fill=(40, 40, 45), width=2)
    d.line([vx - int(w * 0.03), vy - int(h * 0.05), vx - int(w * 0.10), vy - int(h * 0.02)], fill=(90, 60, 40), width=2)
    d.ellipse([vx - int(w * 0.12), vy - int(h * 0.04), vx - int(w * 0.10), vy - int(h * 0.02)], fill=(255, 255, 255))


def scene_8(d, w, h):
    d.rectangle([0, 0, w, h], fill=(242, 222, 196))
    d.rectangle([int(w * 0.12), int(h * 0.06), int(w * 0.88), int(h * 0.24)], fill=(22, 42, 78))
    f = font(SANS_B, max(7, int(h * 0.11)))
    d.text((w // 2, int(h * 0.15)), "UNESCO", font=f, fill=(255, 255, 255), anchor="mm")
    for hx in (0.32, 0.68):
        cx = int(w * hx); palm_y = int(h * 0.48)
        pw = int(w * 0.18); ph = int(h * 0.26)
        d.rounded_rectangle([cx - pw // 2, palm_y, cx + pw // 2, palm_y + ph], radius=max(3, int(w * 0.03)), fill=(188, 138, 98))
        for k in range(4):
            fx = cx - int(pw * 0.42) + k * int(pw * 0.28)
            d.rounded_rectangle([fx, palm_y - int(h * 0.18), fx + int(pw * 0.16), palm_y + int(h * 0.02)], radius=max(2, int(w * 0.015)), fill=(188, 138, 98))
        d.rounded_rectangle([cx + int(pw * 0.35), palm_y + int(h * 0.02), cx + int(pw * 0.55), palm_y + int(h * 0.16)], radius=max(2, int(w * 0.02)), fill=(188, 138, 98))
        for k in range(3):
            for j in range(2):
                ex = cx - int(pw * 0.25) + k * int(pw * 0.25)
                ey = palm_y + int(ph * 0.28) + j * int(ph * 0.34)
                er = max(3, int(w * 0.03))
                d.ellipse([ex - er, ey - er, ex + er, ey + er], outline=(120, 65, 30), width=2)
                d.ellipse([ex - 1, ey - 1, ex + 1, ey + 1], fill=(120, 65, 30))
        for k in range(5):
            dx = cx - int(pw * 0.35) + k * int(pw * 0.17)
            d.ellipse([dx - 1, palm_y + int(ph * 0.12) - 1, dx + 1, palm_y + int(ph * 0.12) + 1], fill=(120, 65, 30))


def scene_9(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.55), (150, 205, 235), (205, 235, 245))
    d.rectangle([0, int(h * 0.55), w, h], fill=(25, 150, 150))
    for i in range(3):
        y = int(h * (0.62 + 0.10 * i)); d.line([0, y, w, y], fill=(60, 180, 180))
    for side in (0, 1):
        gx = int(w * (0.30 if side == 0 else 0.70)); base = int(h * 0.92)
        gw = int(w * 0.10); gh = int(h * 0.55)
        d.polygon([(gx - gw, base), (gx - gw, base - gh), (gx - gw // 2, base - gh - int(h * 0.06)), (gx, base - gh), (gx, base), (gx - gw, base)], fill=(70, 65, 60))
        for k in range(3):
            d.rectangle([gx - gw - k * 2, base - k * int(h * 0.02), gx + k * 2, base - k * int(h * 0.02) + 2], fill=(50, 45, 42))
    for i, fx in enumerate([0.46, 0.5, 0.54]):
        px = int(w * fx); py = int(h * 0.70) + i * int(h * 0.02)
        d.ellipse([px - 3, py - int(h * 0.14), px + 3, py - int(h * 0.08)], fill=(40, 35, 45))
        d.rectangle([px - 3, py - int(h * 0.08), px + 3, py + int(h * 0.10)], fill=(45, 40, 55))
    d.rectangle([int(w * 0.04), int(h * 0.64), int(w * 0.30), int(h * 0.80)], fill=(250, 245, 225), outline=(60, 50, 40), width=2)
    f = font(SANS_B, max(6, int(h * 0.09)))
    d.text((int(w * 0.17), int(h * 0.72)), "$194 BILLION", font=f, fill=(22, 42, 78), anchor="mm")
    d.line([int(w * 0.9), int(h * 0.95), int(w * 0.88), int(h * 0.55)], fill=(90, 70, 45), width=3)
    tx, ty = int(w * 0.88), int(h * 0.55)
    for ang in range(0, 360, 60):
        import math
        ex = tx + int(w * 0.08 * math.cos(math.radians(ang)))
        ey = ty + int(h * 0.06 * math.sin(math.radians(ang)))
        d.line([tx, ty, ex, ey], fill=(70, 120, 60), width=2)


def scene_10(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.5), (120, 125, 135), (170, 175, 180))
    d.polygon([(0, int(h * 0.55)), (0, int(h * 0.35)), (int(w * 0.35), int(h * 0.28)), (int(w * 0.6), int(h * 0.45)), (w, int(h * 0.5)), (w, int(h * 0.6))], fill=(60, 120, 75))
    d.polygon([(0, int(h * 0.55)), (int(w * 0.3), int(h * 0.42)), (int(w * 0.6), int(h * 0.55)), (0, int(h * 0.62))], fill=(50, 100, 65))
    d.rectangle([0, int(h * 0.55), w, h], fill=(85, 115, 150))
    for i in range(4):
        y = int(h * (0.62 + 0.09 * i)); d.line([0, y, w, y], fill=(115, 145, 175))
    for i in range(30):
        x = int((i * 41) % w); y = int((i * 17) % int(h * 0.55))
        d.line([x, y, x - int(w * 0.012), y + int(h * 0.07)], fill=(200, 205, 215))
    for i, (fx, col) in enumerate([(0.2, (200, 60, 50)), (0.48, (220, 180, 50)), (0.76, (60, 110, 200))]):
        cx = int(w * fx); cy = int(h * (0.72 + 0.04 * (i % 2))); cw = int(w * 0.20); ch = int(h * 0.11)
        d.rounded_rectangle([cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2], radius=max(2, int(h * 0.02)), fill=col)
        d.rectangle([cx - cw // 4, cy - ch // 2 - int(h * 0.05), cx + cw // 4, cy - ch // 2 + 2], fill=col)
        d.rectangle([cx - cw // 4 + 2, cy - ch // 2 - int(h * 0.045), cx + cw // 4 - 2, cy - ch // 2 - int(h * 0.01)], fill=(180, 210, 230))
        for wx in (-cw // 3, cw // 3):
            d.ellipse([cx + wx - int(h * 0.03), cy + ch // 2 - int(h * 0.03), cx + wx + int(h * 0.03), cy + ch // 2 + int(h * 0.03)], fill=(30, 30, 35))
        d.arc([cx - cw // 2 - 4, cy + ch // 2 - 2, cx + cw // 2 + 4, cy + ch // 2 + int(h * 0.06)], 0, 180, fill=(200, 215, 230), width=1)


def scene_11(d, w, h):
    vgrad(d, 0, 0, w, int(h * 0.55), (140, 200, 230), (200, 230, 245))
    r = int(h * 0.10); sx = int(w * 0.15); sy = int(h * 0.18)
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 225, 130))
    d.rectangle([0, int(h * 0.55), w, h], fill=(30, 100, 160))
    for i in range(3):
        y = int(h * (0.62 + 0.10 * i)); d.line([0, y, w, y], fill=(60, 135, 190))
    d.polygon([(0, h), (0, int(h * 0.72)), (int(w * 0.35), int(h * 0.80)), (int(w * 0.55), h)], fill=(232, 212, 160))
    fx, fy = int(w * 0.55), int(h * 0.58)
    d.polygon([(fx - int(w * 0.07), fy), (fx, fy - int(h * 0.22)), (fx + int(w * 0.06), fy)], fill=(110, 115, 125))
    d.polygon([(fx - int(w * 0.02), fy), (fx, fy - int(h * 0.15)), (fx + int(w * 0.03), fy)], fill=(140, 145, 155))
    d.arc([fx - int(w * 0.25), fy - int(h * 0.04), fx + int(w * 0.20), fy + int(h * 0.10)], 0, 180, fill=(200, 225, 240), width=2)
    px, py = int(w * 0.14), int(h * 0.55)
    d.line([px, py, px, py - int(h * 0.30)], fill=(70, 60, 50), width=2)
    d.polygon([(px, py - int(h * 0.30)), (px + int(w * 0.10), py - int(h * 0.26)), (px, py - int(h * 0.20))], fill=(200, 40, 40))


def scene_12(d, w, h):
    vgrad(d, 0, 0, w, h, (45, 32, 90), (18, 18, 48))
    for i in range(6):
        lx = int(w * (0.12 + 0.15 * i)); ly = int(h * 0.16)
        d.ellipse([lx - 4, ly - 4, lx + 4, ly + 4], fill=(255, 245, 200))
        d.ellipse([lx - 7, ly - 7, lx + 7, ly + 7], outline=(120, 110, 160))
        d.line([lx, ly + 5, lx, ly + int(h * 0.12)], fill=(140, 130, 180))
    d.polygon([(0, h), (int(w * 0.22), int(h * 0.55)), (int(w * 0.55), int(h * 0.55)), (int(w * 0.85), h)], fill=(55, 52, 62))
    d.line([int(w * 0.10), h, int(w * 0.32), int(h * 0.58)], fill=(220, 220, 230), width=2)
    d.line([int(w * 0.72), h, int(w * 0.52), int(h * 0.58)], fill=(220, 220, 230), width=2)
    cx, cy = int(w * 0.5), int(h * 0.66)
    d.rounded_rectangle([cx - int(w * 0.26), cy - int(h * 0.05), cx + int(w * 0.26), cy + int(h * 0.05)], radius=max(2, int(h * 0.02)), fill=(200, 35, 40))
    d.rectangle([cx - int(w * 0.06), cy - int(h * 0.11), cx + int(w * 0.06), cy + int(h * 0.02)], fill=(170, 25, 30))
    d.rectangle([cx - int(w * 0.05), cy - int(h * 0.10), cx + int(w * 0.03), cy - int(h * 0.05)], fill=(40, 40, 55))
    d.polygon([(cx + int(w * 0.20), cy - int(h * 0.05)), (cx + int(w * 0.28), cy - int(h * 0.09)), (cx + int(w * 0.28), cy - int(h * 0.04)), (cx + int(w * 0.20), cy - int(h * 0.02))], fill=(220, 50, 50))
    for wx in (-0.16, 0.16):
        d.ellipse([cx + int(w * wx) - int(w * 0.05), cy + int(h * 0.02), cx + int(w * wx) + int(w * 0.05), cy + int(h * 0.12)], fill=(20, 20, 24))
    for i in range(4):
        d.rectangle([int(w * (0.18 + 0.04 * i)), int(h * 0.80), int(w * (0.20 + 0.04 * i)), int(h * 0.84)], fill=(245, 245, 245))
        d.rectangle([int(w * (0.18 + 0.04 * i)), int(h * 0.84), int(w * (0.20 + 0.04 * i)), int(h * 0.88)], fill=(20, 20, 24))
    f = font(SANS_B, max(6, int(h * 0.10)))
    d.text((w // 2, int(h * 0.28)), "WINNER: VERSTAPPEN", font=f, fill=(255, 215, 60), anchor="mm")
    f2 = font(SANS_B, max(5, int(h * 0.065)))
    d.text((w // 2, int(h * 0.38)), "YAS MARINA", font=f2, fill=(220, 220, 240), anchor="mm")


def scene_13(d, w, h):
    d.rectangle([0, 0, w, h], fill=(45, 140, 60))
    stripe_w = max(4, w // 8)
    for i in range(0, w, stripe_w * 2):
        d.rectangle([i, 0, min(w, i + stripe_w), h], fill=(55, 160, 75))
    for y in range(0, h, max(6, h // 6)):
        d.line([0, y, w, y], fill=(210, 235, 210))
    d.line([w // 2, 0, w // 2, h], fill=(220, 240, 220), width=2)
    d.ellipse([w // 2 - int(w * 0.10), h // 2 - int(h * 0.10), w // 2 + int(w * 0.10), h // 2 + int(h * 0.10)], outline=(235, 245, 235), width=2)
    bx, by = int(w * 0.30), int(h * 0.62)
    br = max(3, int(h * 0.08))
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=(250, 250, 250), outline=(30, 30, 30))
    for ang in range(0, 360, 72):
        import math
        px = bx + int(br * 0.55 * math.cos(math.radians(ang)))
        py = by + int(br * 0.55 * math.sin(math.radians(ang)))
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(25, 25, 25))
    for i, fx in enumerate([0.58, 0.72]):
        px = int(w * fx); py = int(h * (0.55 + 0.08 * i))
        d.ellipse([px - int(w * 0.03), py - int(h * 0.16), px + int(w * 0.03), py - int(h * 0.09)], fill=(200, 160, 130))
        d.rectangle([px - int(w * 0.035), py - int(h * 0.09), px + int(w * 0.035), py + int(h * 0.06)], fill=(120, 30, 45))
        d.rectangle([px - int(w * 0.035), py - int(h * 0.02), px + int(w * 0.035), py + int(h * 0.10)], fill=(25, 55, 130))
        d.line([px - int(w * 0.02), py + int(h * 0.10), px - int(w * 0.025), py + int(h * 0.20)], fill=(30, 30, 35), width=2)
        d.line([px + int(w * 0.02), py + int(h * 0.10), px + int(w * 0.025), py + int(h * 0.20)], fill=(30, 30, 35), width=2)
    d.rectangle([int(w * 0.06), int(h * 0.06), int(w * 0.30), int(h * 0.24)], fill=(20, 20, 25), outline=(220, 220, 220), width=1)
    f = font(SANS_B, max(8, int(h * 0.14)))
    d.text((int(w * 0.18), int(h * 0.15)), "4-1", font=f, fill=(255, 255, 255), anchor="mm")

SCENES = [
    {"region": "MIDDLE EAST", "headline": "Iran shows seized US drone boat",
     "body": "Tehran released Sunday video of the Corsair boat that reached the F-16 pilot; five tankers burned Saturday.",
     "source": "IRNA / Al Jazeera, 6 Dec", "fn": scene_1},
    {"region": "MIDDLE EAST", "headline": "F-16 loss: friendly fire probed",
     "body": "The pilot ejected Friday off Oman and was lifted by an uncrewed boat; the Pentagon probes its own aircraft.",
     "source": "CENTCOM / press reports, 6 Dec", "fn": scene_2},
    {"region": "MIDDLE EAST", "headline": "Floods swamp 67 Gaza camps",
     "body": "22,500 tents flooded and Nasser Hospital's emergency tent swamped; a boy of five drowned Wednesday.",
     "source": "Gaza authorities / UN, 6 Dec", "fn": scene_3},
    {"region": "SOUTH ASIA", "headline": "Mine attack kills eight",
     "body": "Saturday's hostage attack at Reko Diq killed eight, incl. three foreigners; Barrick halted all work Sunday.",
     "source": "AP / Xinhua, 6 Dec", "fn": scene_4},
    {"region": "EAST ASIA", "headline": "Tunnel fire kills 26",
     "body": "A truck tyre fire trapped a bus in Fujian's Jikeng tunnel early Saturday; ten injured are improving.",
     "source": "Xinhua / CCTV, 6 Dec", "fn": scene_5},
    {"region": "NORTH AMERICA", "headline": "First execution since 1961",
     "body": "A firing squad executed Nidal Hasan at Fort Hood on Saturday; witnesses recounted it Sunday.",
     "source": "AP / CNN, 6 Dec", "fn": scene_6},
    {"region": "WEST AFRICA", "headline": "Barrow leads marble count",
     "body": "39.8% to Darboe's 34.3% with 72.5% counted; the IEC declaration is due tonight.",
     "source": "IEC / Alkamba Times, 6 Dec", "fn": scene_7},
    {"region": "SOUTH ASIA", "headline": "Henna joins UNESCO list",
     "body": "India joined the 17-nation henna inscription adopted 3 Dec in Xiamen; its tally reaches 17.",
     "source": "PIB / UNESCO, 6 Dec", "fn": scene_8},
    {"region": "SOUTHEAST ASIA", "headline": "$194bn Bali pipeline",
     "body": "The New Asia Forum closed with a $194bn pipeline and 30+ MoUs; $124bn is energy, incl. 100GW solar.",
     "source": "New Asia Forum, 6 Dec", "fn": scene_9},
    {"region": "SOUTHERN EUROPE", "headline": "Azores floods sweep cars",
     "body": "S\u00e3o Miguel flash floods Saturday: 13 injured, 23 homeless, 102 incidents, \u20ac2m+ damage.",
     "source": "Al Jazeera / Lusa, 6 Dec", "fn": scene_10},
    {"region": "OCEANIA", "headline": "Surfer, 22, dies in shark attack",
     "body": "Phillip Davies was killed Sunday morning at Handkerchief Beach; 30km of beaches closed.",
     "source": "NSW Police / AP, 6 Dec", "fn": scene_11},
    {"region": "MIDDLE EAST / SPORT", "headline": "Verstappen steals finale at the death",
     "body": "He passed Piastri on the penultimate lap; champion Antonelli 3rd, Norris 4th, Hadjar 8th.",
     "source": "F1, 6 Dec", "fn": scene_12},
    {"region": "EUROPE / SPORT", "headline": "Raphinha's 100th seals 4-1",
     "body": "His brace beat Celta Vigo Saturday as Barca went nine clear; Real Madrid chase tonight.",
     "source": "Reuters, 6 Dec", "fn": scene_13},
]

BRIEFS = [
    (14, "MIDDLE EAST", "Israel killed Hamas military chief Nafiz Sobaih in a pre-dawn Gaza City strike; six dead incl. two children. (Reuters/AP, 6 Dec)"),
    (15, "MIDDLE EAST", "Eisenkot's midnight deadline: Yashar gains six lawmakers to draw level with Likud 27-27; his bloc holds 47 of 61 needed. (Reuters, 6 Dec)"),
    (16, "MIDDLE EAST", "Araghchi at Doha: Tehran ready for a deal, trust is the obstacle; Trump: 'we don't need an agreement'. (6 Dec)"),
    (17, "MIDDLE EAST", "A Houthi missile struck Farasan port pier; Red Sea shipping fears rose again. (6 Dec)"),
    (18, "SOUTH ASIA", "Women's 33% quota + 850-seat expansion: 14 of 28 states must ratify; Bihar votes 7 Dec. (PTI, 6 Dec)"),
    (19, "SOUTH ASIA", "India's central bank raised its repo rate 50bp to 6% against inflation pressure. (6 Dec)"),
    (20, "SOUTHEAST ASIA", "BNPB Sunday: Aceh floods recede after 39 weather-modification sorties; BMKG warns of Sulawesi storms. (BNPB/BMKG, 6 Dec)"),
    (21, "EASTERN EUROPE", "Russia fired 123 drones + 25 missiles; blackouts hit Dnipropetrovsk and Kharkiv; Kyiv seeks Patriots. (Zelensky, 6 Dec)"),
    (22, "WESTERN EUROPE", "France will halve Russian tourist visas by 2027; Russian diplomats need Schengen approval. (Barrot, Narva, 6 Dec)"),
    (23, "NORTH AMERICA", "US payrolls fell 6,000 in November vs +90,000 forecast; jobless rate 4.0%; a Fed hike is still seen. (BLS/Reuters)"),
    (24, "NORTH AMERICA", "Trump named UN envoy Mike Waltz White House press secretary from 1 January. (Reuters, 6 Dec)"),
    (25, "NORTH AMERICA", "Ex-adviser John Bolton was jailed six months over classified notes; $2.25m forfeited. (BBC, 6 Dec)"),
    (26, "LATIN AMERICA", "A Canadian pilot dropped 'independence' leaflets and mash potato over Havana Friday; Cuba: 'cannot go unpunished'. (Reuters)"),
    (27, "SPORT", "Alex Dunne is Ireland's first F2 champion; Ugochukwu won the Yas Marina finale after Dunne's 5s penalty. (F2, 6 Dec)"),
    (28, "SPORT", "Ghana's women beat Papua New Guinea 7-0 Saturday; Zakaria scored five in Rabat. (6 Dec)"),
    (29, "SPORT", "Wellington Phoenix beat Adelaide 2-1 Sunday to top the men's A-League. (6 Dec)"),
    (30, "NORTH AMERICA", "House Democrats reach 258 seats, their largest majority since 1992, as Hubbard beats Foxx. (6 Dec)"),
]

NUMBERS = [
    ("39.8%", "Barrow share\n72.5% counted"),
    ("26", "dead in Fujian\ntunnel fire"),
    ("8", "killed at Reko\nDiq mine"),
    ("22,500", "Gaza tents\nflooded"),
    ("-6,000", "US jobs in\nNovember"),
    ("$194bn", "Indonesia Bali\npipeline"),
    ("65 yrs", "since last US\nmilitary execution"),
    ("27-27", "Yashar draws\nlevel with Likud"),
]

TIMELINE = [
    ("pre-dawn", "Sobaih strike"),
    ("03:00", "Gambia count 19%"),
    ("10:00", "Gambia 64% in"),
    ("13:00", "Abu Dhabi GP start"),
    ("14:03", "Gambia 72.5% in"),
    ("14:31", "Verstappen wins GP"),
    ("22:00", "Eisenkot deadline"),
]

CONTINENTS = [
    [(-168, 65), (-140, 70), (-100, 72), (-60, 60), (-55, 47), (-70, 25), (-97, 18), (-115, 30), (-125, 48), (-150, 60)],
    [(-80, 10), (-60, 10), (-35, -5), (-40, -25), (-55, -55), (-72, -52), (-75, -20), (-82, 0)],
    [(-17, 15), (-10, 35), (10, 37), (35, 32), (43, 12), (51, 12), (40, -10), (35, -30), (20, -35), (10, -25), (-5, 5), (-17, 15)],
    [(-10, 36), (0, 50), (10, 58), (30, 70), (90, 72), (140, 60), (160, 60), (145, 45), (140, 35), (120, 22), (105, 10), (95, 20), (80, 8), (72, 20), (60, 25), (45, 37), (28, 36), (10, 44), (-10, 36)],
    [(113, -22), (130, -12), (145, -15), (153, -28), (145, -38), (125, -33), (113, -22)],
]

PINS = [
    (1, 56, 26), (2, 58, 22), (3, 34, 31), (4, 67, 29), (5, 114, 28),
    (6, -99, 35), (7, -15, 14), (8, 78, 21), (9, 115, -8), (10, -28, 38),
    (11, 152, -33), (12, 54, 24), (13, 2, 41),
]


def make_scene_img(fn, w, h, seed):
    img, dd = new_scene(w, h, PAPER)
    fn(dd, w, h)
    add_grain(img, seed, 17)
    return img


def badge_num(d, x, y, num, size=24, fsz=14):
    d.rectangle([x, y, x + size, y + size], fill=RED)
    d.text((x + size / 2, y + size / 2 + 1), str(num), font=font(SANS_B, fsz), fill=WHITE, anchor="mm")


def region_pill(d, x, y, text, fnt, h=12):
    tw = fnt.getlength(text)
    pw = int(tw) + 12
    d.rectangle([x, y, x + pw, y + h], fill=NAVY)
    d.text((x + pw / 2, y + h / 2 + 1), text, font=fnt, fill=WHITE, anchor="mm")
    return pw


def draw_grid_card(canvas, d, sc, x, y, idx):
    w, h = 192, 148
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE, outline=CARD_OUTLINE)
    iw, ih = w - 6, int(h * 0.40) - 3
    canvas.paste(make_scene_img(sc["fn"], iw, ih, idx * 977 + 13), (x + 3, y + 3))
    badge_num(d, x + 3, y + 3, idx, 24, 14)
    region_pill(d, x + 8, y + 62, sc["region"], font(SANS_B, 8), 12)
    hf = font(SERIF_B, 14)
    hl = wrap_limit(sc["headline"], hf, w - 16, 2)
    draw_lines(d, x + 8, y + 76, hl, hf, INK, 14)
    bf, bl = fit_lines(sc["body"], w - 16, 3, [10, 9, 8])
    bsz = bf.size
    blh = bsz * 1.05
    by = y + 76 + len(hl) * 14 + 1
    draw_lines(d, x + 8, by, bl, bf, GREY, blh)
    d.text((x + 8, y + h - 4), sc["source"].upper(), font=font(MONO_B, 8), fill=RED, anchor="ls")


def draw_hero_card(canvas, d, sc, x, y, idx):
    w, h = 326, 150
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=WHITE, outline=CARD_OUTLINE)
    iw, ih = w - 6, 68
    canvas.paste(make_scene_img(sc["fn"], iw, ih, idx * 977 + 13), (x + 3, y + 3))
    badge_num(d, x + 3, y + 3, idx, 24, 14)
    region_pill(d, x + 10, y + 76, sc["region"], font(SANS_B, 9), 13)
    hf = font(SERIF_B, 16)
    hl = wrap_limit(sc["headline"], hf, w - 20, 2)
    draw_lines(d, x + 10, y + 92, hl, hf, INK, 19)
    by = y + 92 + len(hl) * 19 + 1
    avail = (y + h - 16) - by
    maxb = max(0, min(2, int(avail / 10)))
    if maxb > 0:
        bf, bl = fit_lines(sc["body"], w - 20, maxb, [9, 8])
        draw_lines(d, x + 10, by, bl, bf, GREY, bf.size * 1.08)
    d.text((x + 10, y + h - 4), sc["source"].upper(), font=font(MONO_B, 8), fill=RED, anchor="ls")


def draw_brief(d, num, region, text, x, y, colw=326):
    d.rectangle([x, y, x + 20, y + 13], fill=RED)
    d.text((x + 10, y + 7), str(num), font=font(SANS_B, 9), fill=WHITE, anchor="mm")
    d.text((x + 25, y + 6.5), region, font=font(SANS_B, 8), fill=NAVY, anchor="lm")
    bf, bl = fit_lines(text, colw - 4, 2, [10, 9, 8])
    draw_lines(d, x, y + 15, bl, bf, INK, bf.size * 1.06)


def draw_numbers(canvas, d):
    d.rectangle([14, 855, 1010, 901], fill=WHITE, outline=CARD_OUTLINE)
    d.text((18, 857), "SUNDAY IN NUMBERS", font=font(SANS_B, 10), fill=RED, anchor="la")
    x0, cw = 16, 124
    for i in range(8):
        cx = x0 + i * cw + cw // 2
        if i > 0:
            sx = x0 + i * cw
            d.line([sx, 868, sx, 900], fill=(210, 205, 192))
        val, lab = NUMBERS[i]
        d.text((cx, 868), val, font=font(SERIF_B, 14), fill=NAVY, anchor="ma")
        for k, line in enumerate(lab.split("\n")):
            d.text((cx, 884 + k * 8), line, font=font(SANS, 7), fill=GREY, anchor="ma")


def draw_map(canvas, d):
    x0, y0, x1, y1 = 14, 907, 690, 990
    layer, md = new_scene(676, 83, (234, 230, 218))
    mx0, my0, mx1, my1 = 6, 12, 670, 79
    mw, mh = mx1 - mx0, my1 - my0

    def proj(lon, lat):
        return (mx0 + (lon + 180) / 360 * mw, my0 + (75 - lat) / 135 * mh)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        md.polygon(pts, fill=(208, 202, 186), outline=(150, 145, 130))
    add_grain(layer, 555, 12)
    canvas.paste(layer, (x0, y0))
    d.rectangle([x0, y0, x1, y1], outline=CARD_OUTLINE)
    d.text((x0 + 8, y0 + 4), "WHERE IT HAPPENED \u2014 SCENES 1-13", font=font(SANS_B, 10), fill=NAVY, anchor="la")
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        px += x0
        py += y0
        r = 5
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=WHITE)
        d.text((px, py + 0.5), str(num), font=font(SANS_B, 6), fill=WHITE, anchor="mm")


def draw_timeline(canvas, d):
    x0, y0, x1, y1 = 698, 907, 1010, 990
    d.rectangle([x0, y0, x1, y1], fill=WHITE, outline=CARD_OUTLINE)
    d.text((x0 + 8, y0 + 3), "SUNDAY IN UTC", font=font(SANS_B, 9), fill=RED, anchor="la")
    ty = y0 + 17
    for i, (tm, label) in enumerate(TIMELINE):
        y = ty + i * 10.3
        d.text((x0 + 8, y), tm, font=font(MONO_B, 9), fill=NAVY, anchor="lm")
        d.text((x0 + 62, y), label, font=font(SANS, 9), fill=INK, anchor="lm")


def compose():
    canvas = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(canvas)
    speckle(d, 2600, 7)

    d.text((W // 2, 8), "THE WORLD IN ONE DAY", font=font(SERIF_B, 44), fill=INK, anchor="mt")
    d.text((W // 2, 56), "Sunday 6 December 2026  \u00b7  30 audited stories  \u00b7  12 regions  \u00b7  13 drawn scenes",
           font=font(SANS_B, 16), fill=NAVY, anchor="mt")
    d.rectangle([14, 82, 1010, 84], fill=INK)
    d.line([14, 87, 1010, 87], fill=INK)

    d.rectangle([0, 92, 1024, 114], fill=RED)
    ticker = ("BREAKING  \u00b7  HAMAS CHIEF KILLED AT DAWN  \u00b7  IRAN SHOWS SEIZED DRONE BOAT  "
              "\u00b7  GAMBIA COUNT 39.8-34.3  \u00b7  EISENKOT DEADLINE TONIGHT")
    d.text((W // 2, 103), ticker, font=font(SANS_B, 12), fill=WHITE, anchor="mm")

    for i in range(3):
        draw_hero_card(canvas, d, SCENES[i], 14 + i * 334, 120, i + 1)

    for j in range(10):
        sc = SCENES[3 + j]
        col, row = j % 5, j // 5
        draw_grid_card(canvas, d, sc, 14 + col * 200, 276 + row * 154, 4 + j)

    d.rectangle([14, 586, 1010, 606], fill=NAVY)
    d.text((22, 596), "MORE OF SUNDAY \u2014 STORIES 14-30, DATED BY DAY, SOURCED",
           font=font(SANS_B, 12), fill=WHITE, anchor="lm")
    d.text((1004, 596), "SOURCES NAMED", font=font(SANS_B, 12), fill=WHITE, anchor="rm")

    cols = [BRIEFS[0:6], BRIEFS[6:12], BRIEFS[12:17]]
    for ci, items in enumerate(cols):
        cx = 14 + ci * 334
        for bi, (num, region, text) in enumerate(items):
            draw_brief(d, num, region, text, cx, 610 + bi * 39)

    draw_numbers(canvas, d)
    draw_map(canvas, d)
    draw_timeline(canvas, d)

    d.rectangle([0, 996, 1024, 1016], fill=INK)
    footer = ("DATE CHECK: Sunday 6 Dec 2026 edition \u2014 stories dated by day as reported; "
              "Saturday events labelled Saturday. Sources: Reuters, AP, Xinhua, Al Jazeera, IEC, BNPB, F1.")
    d.text((W // 2, 1006), footer, font=font(SANS, 9), fill=FOOT_FG, anchor="mm")

    return canvas


if __name__ == "__main__":
    compose().save(OUT_PATH, "PNG", optimize=False, compress_level=9)
    print("wrote", OUT_PATH)
