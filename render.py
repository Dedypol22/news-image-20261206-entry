#!/usr/bin/env python3
"""
render.py — builds entry.png for news-image-20261206 v4
Deterministic 1024x1024 PNG, flat vector art, limited palette, no grain/noise.
Target size 230-300KB (max 320KB). Two runs byte-identical.
"""

from __future__ import annotations
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Palette
PAPER = (248, 246, 240)
INK = (20, 20, 26)
NAVY = (18, 38, 74)
RED = (178, 30, 38)
GOLD = (198, 140, 30)
TEAL = (16, 108, 108)
GREY = (98, 98, 106)
LIGHT = (238, 234, 222)
CARD = (255, 255, 255)
OUTLINE = (186, 180, 164)
WHITE = (255, 255, 255)
DATE_BG = (255, 244, 240)
FOOTER_TEXT = (235, 233, 225)

# Fonts
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu/")
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
SERIF = FONT_DIR / "DejaVuSerif.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
SANS = FONT_DIR / "DejaVuSans.ttf"
SANS_MONO_BOLD = FONT_DIR / "DejaVuSansMono-Bold.ttf"
SANS_MONO = FONT_DIR / "DejaVuSansMono.ttf"

W, H = 1024, 1024

# ===== STORIES: single source of truth =====
# Each story: dict with keys used by layout
# Large cards: 1-3, Small cards: 4-15, Briefs: 16-44
STORIES = [
    # 1. GAZA STRIP · CONFLICT
    {
        "num": 1,
        "region": "GAZA STRIP",
        "field": "CONFLICT",
        "headline": "Israel kills Hamas military chief at dawn",
        "body": "Nafiz Sobaih, 52, died in a pre-dawn strike on a Gaza City apartment; Hamas confirmed him and three commanders. Six dead, incl. two children.",
        "why": "Third military-wing chief killed since Sinwar (Oct 2024); tests the US-brokered ceasefire.",
        "source": "AP · Al Jazeera — 6 Dec",
        "status": "CONFIRMED",
        "scene": "gaza",
        "lon": 34, "lat": 31,
    },
    # 2. THE GAMBIA · ELECTION
    {
        "num": 2,
        "region": "THE GAMBIA",
        "field": "ELECTION",
        "headline": "Barrow wins third term as IEC declares",
        "body": "Adama Barrow 309,774 votes (39.3%) beats Ousainou Darboe 272,222 (34.5%); margin 37,552. Turnout 68.8%, all 53 constituencies in.",
        "why": "A third term to 2032 on a plurality — no runoff in a seven-candidate race.",
        "source": "IEC · Reuters — 6 Dec",
        "status": "CONFIRMED",
        "scene": "gambia",
        "lon": -15, "lat": 14,
    },
    # 3. ISRAEL · POLITICS
    {
        "num": 3,
        "region": "ISRAEL",
        "field": "POLITICS",
        "headline": "Eisenkot's midnight deadline",
        "body": "Mandate ends at midnight; his bloc holds 47 of the 61 seats needed after one defection. He will put a government to a vote next week or seek an emergency government.",
        "why": "Netanyahu's bloc has 53; Arab-led parties hold 19 — no side reaches 61.",
        "source": "AP · Reuters — 6 Dec",
        "status": "DEADLINE",
        "scene": "israel",
        "lon": 51, "lat": 26,
    },
    # 4. UAE · MOTOR RACING
    {
        "num": 4,
        "region": "UAE",
        "field": "MOTOR RACING",
        "headline": "Verstappen wins the Abu Dhabi finale",
        "body": "Penultimate-lap pass on Piastri (+1.672); Antonelli 3rd and champion — youngest ever, first Italian since Ascari 1953.",
        "why": "",
        "source": "FIA · Formula1.com — 6 Dec",
        "status": "CONFIRMED",
        "scene": "uae",
        "lon": 57, "lat": 23,
    },
    # 5. EUROPE · PORTUGAL
    {
        "num": 5,
        "region": "EUROPE",
        "field": "PORTUGAL",
        "headline": "Floods sweep cars through Azores streets",
        "body": "São Miguel flash floods: 13 injured, 23 homeless, 102 incidents; videos shared overnight.",
        "why": "",
        "source": "Al Jazeera 00:21 UTC — 6 Dec",
        "status": "REPORTED",
        "scene": "azores",
        "lon": -28, "lat": 38,
    },
    # 6. MIDDLE EAST · STRAIT OF HORMUZ
    {
        "num": 6,
        "region": "MIDDLE EAST",
        "field": "STRAIT OF HORMUZ",
        "headline": "Iran says five oil tankers are on fire",
        "body": "IRGC navy says ships ran crude on 'unauthorised routes'; Tehran also showed a seized US drone boat.",
        "why": "",
        "source": "IRNA / Al Jazeera — 6 Dec",
        "status": "CLAIM",
        "scene": "hormuz",
        "lon": 56, "lat": 26,
    },
    # 7. OCEANIA · AUSTRALIA
    {
        "num": 7,
        "region": "OCEANIA",
        "field": "AUSTRALIA",
        "headline": "Surfer, 22, killed by shark off NSW",
        "body": "Phillip Davies died Sunday morning at Handkerchief Beach, Narooma; 30 km of beaches closed.",
        "why": "",
        "source": "NSW Police / AP — 6 Dec",
        "status": "CONFIRMED",
        "scene": "shark",
        "lon": 152, "lat": -33,
    },
    # 8. VATICAN · POPE LEO
    {
        "num": 8,
        "region": "VATICAN",
        "field": "POPE LEO",
        "headline": "Pope condemns attacks on Ukraine's civilians",
        "body": "At the Sunday Angelus he urged an end to the war and aid for flooded Gaza.",
        "why": "",
        "source": "Reuters — 6 Dec",
        "status": "REPORTED",
        "scene": "vatican",
        "lon": 12, "lat": 42,
    },
    # 9. IRAN · SOCIETY
    {
        "num": 9,
        "region": "IRAN",
        "field": "SOCIETY",
        "headline": "Iran lets women ride motorbikes, licensed",
        "body": "Licences for women begin — a first for the Islamic Republic.",
        "why": "",
        "source": "Anadolu — 6 Dec",
        "status": "REPORTED",
        "scene": "iran_moto",
        "lon": 51, "lat": 35,
    },
    # 10. FINLAND · INDEPENDENCE DAY
    {
        "num": 10,
        "region": "FINLAND",
        "field": "INDEPENDENCE DAY",
        "headline": "Finland marks Independence Day",
        "body": "Blue-and-white flags fly for the national day.",
        "why": "",
        "source": "Yle — 6 Dec",
        "status": "TODAY",
        "scene": "finland",
        "lon": 25, "lat": 60,
    },
    # 11. SWITZERLAND · CHESS
    {
        "num": 11,
        "region": "SWITZERLAND",
        "field": "CHESS",
        "headline": "Game 10 drawn in Geneva",
        "body": "Sindarov survives Gukesh's attack; leads the title match 6–4 with four games left.",
        "why": "",
        "source": "Chess.com / FIDE — 6 Dec",
        "status": "CONFIRMED",
        "scene": "chess",
        "lon": 6, "lat": 46,
    },
    # 12. FRANCE · VISAS
    {
        "num": 12,
        "region": "FRANCE",
        "field": "VISAS",
        "headline": "France halves tourist visas for Russians",
        "body": "Paris tightens entry as relations with Moscow sour; diplomats need Schengen approval.",
        "why": "",
        "source": "Wire reports — 6 Dec",
        "status": "REPORTED",
        "scene": "france",
        "lon": 2, "lat": 48,
    },
    # 13. SOUTH AMERICA · ECUADOR
    {
        "num": 13,
        "region": "SOUTH AMERICA",
        "field": "ECUADOR",
        "headline": "Floods and landslides batter Ecuador",
        "body": "Torrential rain: one dead, three missing as El Niño grows.",
        "why": "",
        "source": "Wire reports — 6 Dec",
        "status": "REPORTED",
        "scene": "ecuador",
        "lon": -70, "lat": -32,
    },
    # 14. QATAR · DIPLOMACY
    {
        "num": 14,
        "region": "QATAR",
        "field": "DIPLOMACY",
        "headline": "Doha Forum closes Sunday",
        "body": "Araghchi: Gulf needs 'new collective security'; Tehran ready for a deal, trust is the obstacle.",
        "why": "",
        "source": "CCTV — 6 Dec",
        "status": "TODAY",
        "scene": "qatar",
        "lon": 51, "lat": 25,
    },
    # 15. US · COLLEGE FOOTBALL
    {
        "num": 15,
        "region": "US",
        "field": "COLLEGE FOOTBALL",
        "headline": "Georgia takes third straight SEC title",
        "body": "No. 1 Georgia beats No. 3 Texas 34–17.",
        "why": "",
        "source": "Yahoo Sports — 6 Dec",
        "status": "CONFIRMED",
        "scene": "georgia",
        "lon": -84, "lat": 33,
    },
    # Briefs 16-44
    {"num": 16, "region": "MIDDLE EAST", "text": "A Houthi missile struck Farasan port pier; Red Sea shipping fears rose again. (6 Dec)"},
    {"num": 17, "region": "SOUTH ASIA", "text": "Women's 33% quota + 850-seat expansion: 14 of 28 states must ratify; Bihar votes 7 Dec. (PTI, 6 Dec)"},
    {"num": 18, "region": "SOUTH ASIA", "text": "India's central bank raised its repo rate 50bp to 6% against inflation pressure. (6 Dec)"},
    {"num": 19, "region": "SOUTHEAST ASIA", "text": "BNPB Sunday: Aceh floods recede after 39 weather-modification sorties; BMKG warns of Sulawesi storms. (BNPB/BMKG, 6 Dec)"},
    {"num": 20, "region": "EASTERN EUROPE", "text": "Russia fired 123 drones + 25 missiles; blackouts hit Dnipropetrovsk and Kharkiv; Kyiv seeks Patriots. (Zelensky, 6 Dec)"},
    {"num": 21, "region": "NORTH AMERICA", "text": "US payrolls fell 6,000 in November vs +90,000 forecast; jobless rate 4.0%. (BLS/Reuters, 6 Dec)"},
    {"num": 22, "region": "NORTH AMERICA", "text": "Trump named UN envoy Mike Waltz White House press secretary from 1 January. (Reuters, 6 Dec)"},
    {"num": 23, "region": "NORTH AMERICA", "text": "Ex-adviser John Bolton was jailed six months over classified notes; $2.25m forfeited. (BBC, 6 Dec)"},
    {"num": 24, "region": "LATIN AMERICA", "text": "A Canadian pilot dropped 'independence' leaflets over Havana Friday; Cuba: 'cannot go unpunished'. (Reuters, 6 Dec)"},
    {"num": 25, "region": "SPORT", "text": "Alex Dunne is Ireland's first F2 champion; Ugochukwu won the Yas Marina finale after Dunne's 5s penalty. (F2, 6 Dec)"},
    {"num": 26, "region": "SPORT", "text": "Ghana's women beat Papua New Guinea 7-0 Saturday; Zakaria scored five in Rabat. (6 Dec)"},
    {"num": 27, "region": "SPORT", "text": "Wellington Phoenix beat Adelaide 2-1 Sunday to top the men's A-League. (6 Dec)"},
    {"num": 28, "region": "NORTH AMERICA", "text": "House Democrats reach 258 seats, their largest majority since 1992, as Hubbard beats Foxx. (6 Dec)"},
    {"num": 29, "region": "SPORT", "text": "Snooker: UK final in York — Trump v world champion Wu Yize. (BBC, 6 Dec)"},
    {"num": 30, "region": "NORTH AMERICA", "text": "US South faces a rare Level 3 severe-storm risk on Sunday. (Fox 5, 6 Dec)"},
    {"num": 31, "region": "EAST ASIA", "text": "Japan: M4.6 quake off the Amami islands, 05:28 JST. (USGS, 6 Dec)"},
    {"num": 32, "region": "NORTH AMERICA", "text": "Mangione apologises, asks for 25 years. (ABC AU, 6 Dec)"},
    {"num": 33, "region": "AFRICA", "text": "Sudan army vows to respect UN and aid sites after the Nyala strike. (AA, 6 Dec)"},
    {"num": 34, "region": "SOUTH ASIA", "text": "Ladakh: 72% turnout in the hill council vote. (TOI, 6 Dec)"},
    {"num": 35, "region": "AFRICA", "text": "Ethiopia: reform recasting the secession clause (Art. 39) ratified. (ENA, 6 Dec)"},
    {"num": 36, "region": "MIDDLE EAST", "text": "Gaza: Israeli fire wounds 7 Palestinians despite the truce. (AA, 6 Dec)"},
    {"num": 37, "region": "EASTERN EUROPE", "text": "Ukraine: EBRD chief launches an anti-graft drive. (FT, 6 Dec)"},
    {"num": 38, "region": "SPACE", "text": "SpaceX to fly 32 new OneWeb satellites. (Eutelsat, 6 Dec)"},
    {"num": 39, "region": "SOUTH ASIA", "text": "India–UK: Sitharaman seeks a fix for the Scotch tariff. (TOI, 6 Dec)"},
    {"num": 40, "region": "OCEANIA", "text": "Australia: Albanese to run in 2028, no early election. (ABC AU, 6 Dec)"},
    {"num": 41, "region": "SOUTHEAST ASIA", "text": "Singapore: Chartered online banking down. (CNA, 6 Dec)"},
    {"num": 42, "region": "EUROPE", "text": "UN arms forum urges human control of AI weapons. (ST, 6 Dec)"},
    {"num": 43, "region": "MIDDLE EAST", "text": "CIA chief: Iran to lose all oil revenue by year end. (ST, 6 Dec)"},
    {"num": 44, "region": "NORTH AMERICA", "text": "Pentagon puts a $58.3bn price tag on the munitions gap. (ST, 6 Dec)"},
]

# Count stories from STORIES (single source of truth)
NUM_STORIES = len([s for s in STORIES if "scene" in s])  # 15 cards
# Actually count all entries with num
NUM_STORIES = len(STORIES)  # 44 total

# ===== Helper functions =====
def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)

def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int, max_lines: int) -> list[str]:
    words = text.split()
    lines = []
    current = []
    consumed = 0
    truncated = False
    for w in words:
        test = " ".join(current + [w])
        if draw.textlength(test, font=font) <= max_width:
            current.append(w)
            consumed += 1
        else:
            if current:
                lines.append(" ".join(current))
                if len(lines) >= max_lines:
                    truncated = consumed < len(words)
                    break
            current = [w]
            consumed += 1
    if current and len(lines) < max_lines:
        lines.append(" ".join(current))
    elif consumed < len(words):
        truncated = True
    if truncated and lines:
        last = lines[-1]
        while last and draw.textlength(last + "…", font=font) > max_width:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last + "…"
    return lines[:max_lines]

def draw_rounded_rect(draw: ImageDraw.ImageDraw, xy, radius, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

# ===== Scene drawing functions (flat vector art, no grain) =====
def draw_scene_gaza(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Night sky with subtle gradient
    for yy in range(h):
        factor = yy / h
        r = int(10 + factor * 10)
        g = int(10 + factor * 10)
        b = int(30 + factor * 20)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Building silhouette
    draw.rectangle([x+10, y+h-60, x+w-10, y+h], fill=(20, 20, 40))
    # Yellow windows
    for wx in range(x+20, x+w-20, 25):
        for wy in range(y+h-55, y+h-10, 20):
            draw.rectangle([wx, wy, wx+12, wy+12], fill=(255, 220, 80))
    # Orange explosion on roof
    draw.ellipse([x+w//2-25, y+h-70, x+w//2+25, y+h-20], fill=(255, 100, 20))
    draw.ellipse([x+w//2-15, y+h-75, x+w//2+15, y+h-25], fill=(255, 160, 40))
    # Moon
    draw.ellipse([x+w-50, y+20, x+w-20, y+50], fill=(200, 200, 220))
    # Stars
    for sx, sy in [(x+30, y+30), (x+w-80, y+40), (x+50, y+60)]:
        draw.ellipse([sx, sy, sx+3, sy+3], fill=(255, 255, 255))

def draw_scene_gambia(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Sky with subtle gradient
    for yy in range(h):
        factor = yy / h
        r = int(180 - factor * 30)
        g = int(220 - factor * 40)
        b = int(255 - factor * 30)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Sun
    draw.ellipse([x+w-60, y+20, x+w-20, y+60], fill=(255, 220, 60))
    # Sun rays
    for angle in range(0, 360, 45):
        import math
        rad = math.radians(angle)
        x1 = x+w-40 + int(30 * math.cos(rad))
        y1 = y+40 + int(30 * math.sin(rad))
        x2 = x+w-40 + int(45 * math.cos(rad))
        y2 = y+40 + int(45 * math.sin(rad))
        draw.line([x1, y1, x2, y2], fill=(255, 230, 100), width=2)
    # Three drums (green, red, blue) + white marble falling
    drum_colors = [(30, 160, 60), (200, 40, 40), (40, 80, 200)]
    for i, c in enumerate(drum_colors):
        dx = x + 40 + i * 80
        dy = y + h - 70
        draw.rectangle([dx, dy, dx+50, dy+60], fill=c)
        draw.ellipse([dx, dy-10, dx+50, dy+10], fill=tuple(min(255, v+30) for v in c))
        # Drum details
        draw.line([dx+5, dy, dx+5, dy+60], fill=tuple(max(0, v-40) for v in c), width=1)
        draw.line([dx+45, dy, dx+45, dy+60], fill=tuple(max(0, v-40) for v in c), width=1)
    # White marble falling
    draw.ellipse([x+w//2-8, y+h-100, x+w//2+8, y+h-84], fill=WHITE)
    # Small flag
    flag_y = y+8 if h <= 60 else y+h-88
    draw.rectangle([x+w-80, flag_y, x+w-60, flag_y+10], fill=(200, 40, 40))
    draw.rectangle([x+w-60, flag_y, x+w-40, flag_y+10], fill=(40, 160, 40))
    draw.line([x+w-70, flag_y, x+w-70, max(y, flag_y-14)], fill=(80, 60, 40), width=2)

def draw_scene_israel(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Background with subtle texture
    for yy in range(h):
        factor = yy / h
        r = int(240 - factor * 10)
        g = int(240 - factor * 10)
        b = int(245 - factor * 10)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Knesset building (white)
    draw.rectangle([x+20, y+20, x+w-20, y+h-20], fill=WHITE, outline=NAVY, width=2)
    # Columns
    for cx in range(x+40, x+w-40, 40):
        draw.rectangle([cx, y+20, cx+10, y+h-20], fill=WHITE, outline=NAVY, width=1)
        # Column capitals
        draw.rectangle([cx-2, y+18, cx+12, y+22], fill=NAVY)
    # Bar chart: 53/48/19
    bar_h = 60
    by = y + h - 90
    # 53 (blue)
    draw.rectangle([x+40, by, x+40+100, by+bar_h], fill=(40, 80, 200))
    draw.text((x+40, by-20), "53", font=load_font(SANS_BOLD, 14), fill=NAVY)
    # 48 (red)
    draw.rectangle([x+160, by, x+160+90, by+bar_h], fill=(200, 40, 40))
    draw.text((x+160, by-20), "48", font=load_font(SANS_BOLD, 14), fill=NAVY)
    # 19 (green)
    draw.rectangle([x+270, by, x+270+50, by+bar_h], fill=(40, 160, 60))
    draw.text((x+270, by-20), "19", font=load_font(SANS_BOLD, 14), fill=NAVY)
    # Chart labels
    draw.text((x+40, by+bar_h+5), "Netanyahu", font=load_font(SANS, 9), fill=INK)
    draw.text((x+160, by+bar_h+5), "Eisenkot", font=load_font(SANS, 9), fill=INK)
    draw.text((x+270, by+bar_h+5), "Arab", font=load_font(SANS, 9), fill=INK)
    # Clock at midnight
    cx, cy = x+w-60, y+60
    draw.ellipse([cx-20, cy-20, cx+20, cy+20], fill=WHITE, outline=NAVY, width=2)
    # Clock ticks
    for tick in range(12):
        import math
        angle = math.radians(tick * 30 - 90)
        x1 = cx + int(15 * math.cos(angle))
        y1 = cy + int(15 * math.sin(angle))
        x2 = cx + int(18 * math.cos(angle))
        y2 = cy + int(18 * math.sin(angle))
        draw.line([x1, y1, x2, y2], fill=INK, width=1)
    draw.line([cx, cy, cx, cy-15], fill=INK, width=2)
    draw.line([cx, cy, cx+10, cy], fill=INK, width=2)

def draw_scene_uae(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Purple night with gradient
    for yy in range(h):
        factor = yy / h
        r = int(60 - factor * 20)
        g = int(30 - factor * 10)
        b = int(100 + factor * 30)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Track lines
    for ly in range(y+20, y+h-20, 30):
        draw.line([x+20, ly, x+w-20, ly], fill=(80, 40, 120), width=1)
    # Red F1 car
    draw.rectangle([x+30, y+h//2-10, x+w-30, y+h//2+10], fill=(200, 30, 30))
    # Car details
    draw.ellipse([x+40, y+h//2-15, x+60, y+h//2+5], fill=(40, 40, 50))  # rear tire
    draw.ellipse([x+w-60, y+h//2-15, x+w-40, y+h//2+5], fill=(40, 40, 50))  # front tire
    draw.rectangle([x+60, y+h//2-25, x+80, y+h//2-10], fill=(220, 40, 40))  # air intake
    # Checkered finish line
    for i in range(10):
        color = WHITE if i % 2 == 0 else (60, 30, 100)
        draw.rectangle([x+w//2-5, y+h//2-30+i*6, x+w//2+5, y+h//2-24+i*6], fill=color)
    # Finish line posts
    draw.rectangle([x+w//2-15, y+h//2-30, x+w//2-10, y+h//2+30], fill=(200, 200, 200))
    draw.rectangle([x+w//2+10, y+h//2-30, x+w//2+15, y+h//2+30], fill=(200, 200, 200))

def draw_scene_azores(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Rain with sky gradient
    for yy in range(h):
        factor = yy / h
        r = int(150 - factor * 30)
        g = int(160 - factor * 30)
        b = int(180 - factor * 20)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    for i in range(40):
        rx = x + 10 + (i * 31) % w
        ry = y + 10 + (i * 17) % h
        draw.line([rx, ry, rx, ry+15], fill=(80, 100, 140), width=2)
    # Flooded cars
    for cx in [x+50, x+w//2, x+w-80]:
        draw.ellipse([cx, y+h-60, cx+50, y+h-30], fill=(60, 80, 120))
        # Car windows
        draw.rectangle([cx+10, y+h-55, cx+40, y+h-35], fill=(40, 60, 100))
    # Water splashes
    for sx in [x+60, x+w//2+10, x+w-70]:
        draw.ellipse([sx, y+h-70, sx+20, y+h-50], fill=(100, 140, 200))

def draw_scene_hormuz(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Blue sea with gradient
    for yy in range(h):
        factor = yy / h
        r = int(30 - factor * 10)
        g = int(80 - factor * 20)
        b = int(140 + factor * 20)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Orange sunset
    draw.ellipse([x+w-80, y+20, x+w-20, y+80], fill=(255, 140, 30))
    # Sun reflection on water
    for yy in range(y+80, y+h, 8):
        draw.line([x+w-90, yy, x+w-10, yy], fill=(255, 160, 60, 100), width=1)
    # 3 tankers + fire
    for i, tx in enumerate([x+40, x+w//2, x+w-120]):
        draw.rectangle([tx, y+h-70, tx+60, y+h-30], fill=(60, 60, 70))
        draw.rectangle([tx+10, y+h-85, tx+30, y+h-70], fill=(60, 60, 70))
        # Tanker details
        draw.rectangle([tx+15, y+h-80, tx+25, y+h-70], fill=(80, 80, 90))  # bridge
        # Fire
        draw.ellipse([tx+15, y+h-100, tx+35, y+h-70], fill=(255, 80, 20))
        draw.ellipse([tx+20, y+h-105, tx+30, y+h-80], fill=(255, 160, 40))
        # Smoke
        draw.ellipse([tx+10, y+h-110, tx+40, y+h-90], fill=(80, 80, 90))

def draw_scene_shark(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Blue sea with gradient
    for yy in range(h):
        factor = yy / h
        r = int(30)
        g = int(100 + factor * 30)
        b = int(160 + factor * 40)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Shark fin
    draw.polygon([(x+w//2, y+30), (x+w//2+15, y+60), (x+w//2-15, y+60)], fill=(60, 60, 70))
    # Shark body suggestion
    draw.ellipse([x+w//2-30, y+50, x+w//2+30, y+90], fill=(70, 70, 80))
    # Sandy beach
    draw.rectangle([x, y+h-40, x+w, y+h], fill=(220, 200, 160))
    # Beach texture
    for bx in range(x+10, x+w-10, 20):
        draw.ellipse([bx, y+h-35, bx+5, y+h-30], fill=(200, 180, 140))
    # Red flag
    draw.rectangle([x+20, y+h-70, x+40, y+h-40], fill=(200, 30, 30))
    # Flag pole
    draw.line([x+30, y+h-70, x+30, y+h-100], fill=(80, 60, 40), width=2)
    # Warning sign
    draw.polygon([(x+w-50, y+h-80), (x+w-30, y+h-50), (x+w-10, y+h-80)], fill=(255, 220, 0), outline=(200, 30, 30), width=2)

def draw_scene_vatican(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Sky with gradient
    for yy in range(h):
        factor = yy / h
        r = int(200 - factor * 20)
        g = int(220 - factor * 20)
        b = int(255 - factor * 10)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Dome
    draw.ellipse([x+w//2-50, y+20, x+w//2+50, y+120], fill=WHITE, outline=NAVY, width=2)
    # Dome details
    for ring in range(3):
        ry = y + 30 + ring * 25
        draw.arc([x+w//2-40+ring*5, ry, x+w//2+40-ring*5, ry+20], 0, 180, fill=NAVY, width=1)
    # Columns
    for cx in [x+30, x+w-70]:
        draw.rectangle([cx, y+h-80, cx+20, y+h], fill=WHITE, outline=NAVY, width=2)
        # Column base
        draw.rectangle([cx-2, y+h-5, cx+22, y+h], fill=NAVY)
    # White doves
    for dx in [x+w//2-30, x+w//2, x+w//2+30]:
        draw.ellipse([dx, y+100, dx+20, y+110], fill=WHITE)
        # Dove wings
        draw.ellipse([dx-5, y+102, dx+5, y+108], fill=WHITE)

def draw_scene_iran_moto(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Street with gradient
    for yy in range(h):
        factor = yy / h
        r = int(100 - factor * 20)
        g = int(100 - factor * 20)
        b = int(110 - factor * 20)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Road lines
    draw.line([x, y+h//2, x+w, y+h//2], fill=(180, 180, 180), width=2)
    # Red motorbike
    draw.ellipse([x+30, y+h-60, x+60, y+h-30], fill=(60, 60, 70))
    draw.ellipse([x+w-60, y+h-60, x+w-30, y+h-30], fill=(60, 60, 70))
    draw.rectangle([x+50, y+h-70, x+w-50, y+h-40], fill=(200, 40, 40))
    # Bike details
    draw.rectangle([x+55, y+h-85, x+65, y+h-70], fill=(40, 40, 50))  # handlebar
    draw.rectangle([x+w-65, y+h-85, x+w-55, y+h-70], fill=(40, 40, 50))
    # Rider
    draw.ellipse([x+w//2-15, y+h-100, x+w//2+15, y+h-70], fill=(220, 180, 140))
    # Helmet
    draw.ellipse([x+w//2-12, y+h-102, x+w//2+12, y+h-88], fill=(200, 30, 30))

def draw_scene_finland(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Snow with subtle gradient
    for yy in range(h):
        factor = yy / h
        r = int(240 + factor * 5)
        g = int(245 + factor * 5)
        b = int(255 + factor * 0)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Snowflakes
    for sx, sy in [(x+30, y+30), (x+w-50, y+40), (x+60, y+80), (x+w-40, y+h-60)]:
        draw.line([sx-3, sy, sx+3, sy], fill=(200, 220, 255), width=1)
        draw.line([sx, sy-3, sx, sy+3], fill=(200, 220, 255), width=1)
    # Blue-white flag (simplified for small space)
    if h > 60:
        draw.rectangle([x+20, y+20, x+w-20, y+h-20], fill=WHITE, outline=(0, 50, 160), width=3)
        draw.rectangle([x+40, y+40, x+w-40, y+h-40], fill=(0, 50, 160))
        # Cross
        cx, cy = x+w//2, y+h//2
        draw.rectangle([cx-50, cy-10, cx+50, cy+10], fill=WHITE)
        draw.rectangle([cx-10, cy-60, cx+10, cy+60], fill=WHITE)
    else:
        # Mini flag
        draw.rectangle([x+5, y+5, x+w-5, y+h-5], fill=WHITE, outline=(0, 50, 160), width=1)
        draw.rectangle([x+w//3, y+5, x+2*w//3, y+h-5], fill=(0, 50, 160))

def draw_scene_chess(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Board background
    draw.rectangle([x, y, x+w, y+h], fill=(180, 160, 140))
    # Board squares
    sq = min(w, h) // 8 - 2
    for ry in range(8):
        for rx in range(8):
            color = WHITE if (rx + ry) % 2 == 0 else (180, 180, 180)
            draw.rectangle([x+rx*(sq+2)+10, y+ry*(sq+2)+10, x+rx*(sq+2)+10+sq, y+ry*(sq+2)+10+sq], fill=color)
    # King/Queen pieces
    draw.ellipse([x+w//2-15, y+h//2-30, x+w//2+15, y+h//2], fill=(40, 40, 50))
    draw.ellipse([x+w//2-10, y+h//2-40, x+w//2+10, y+h//2-30], fill=(40, 40, 50))  # king crown
    draw.ellipse([x+w//2-15, y+h//2+10, x+w//2+15, y+h//2+40], fill=(220, 220, 230))
    draw.ellipse([x+w//2-10, y+h//2+40, x+w//2+10, y+h//2+50], fill=(220, 220, 230))  # queen crown
    # Board border
    draw.rectangle([x+8, y+8, x+8+8*(sq+2), y+8+8*(sq+2)], outline=(100, 80, 60), width=2)

def draw_scene_france(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Sky gradient
    for yy in range(h):
        factor = yy / h
        r = int(200 - factor * 30)
        g = int(220 - factor * 20)
        b = int(255 - factor * 10)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Eiffel tower
    draw.polygon([(x+30, y+h-20), (x+w//2, y+20), (x+w-30, y+h-20)], fill=(100, 100, 110))
    # Tower levels
    for level in range(3):
        ly = y + h - 20 - (level + 1) * (h - 40) // 4
        lw = 30 + level * 20
        draw.line([x+w//2-lw//2, ly, x+w//2+lw//2, ly], fill=(120, 120, 130), width=3)
    # Tower crossbeams
    for bx in range(x+40, x+w-40, 15):
        by = y + h - 20 - int((bx - x - 30) * (h - 40) / (w - 60))
        draw.line([bx, by, bx+8, by], fill=(120, 120, 130), width=1)
    # Red VISA stamp
    draw.rounded_rectangle([x+w-80, y+30, x+w-20, y+80], radius=5, fill=(200, 30, 30))
    draw.text((x+w-75, y+45), "VISA", font=load_font(SANS_BOLD, 12), fill=WHITE)
    # Stamp lines
    draw.line([x+w-78, y+65, x+w-22, y+65], fill=WHITE, width=1)
    draw.line([x+w-78, y+70, x+w-22, y+70], fill=WHITE, width=1)

def draw_scene_ecuador(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Rain with sky gradient
    for yy in range(h):
        factor = yy / h
        r = int(100 - factor * 20)
        g = int(130 - factor * 20)
        b = int(160 - factor * 20)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    for i in range(25):
        rx = x + 10 + (i * 47) % w
        draw.line([rx, y+10, rx, y+h-10], fill=(60, 80, 110), width=1)
    # Landslide
    draw.polygon([(x+20, y+h-20), (x+w//2, y+h//2), (x+w-20, y+h-20)], fill=(80, 60, 40))
    # Landslide debris
    for dx in range(x+30, x+w-30, 25):
        dy = y + h - 20 - int((dx - x - 20) * (h//2 - 20) / (w - 40))
        draw.ellipse([dx, dy, dx+10, dy+10], fill=(100, 70, 50))
    # House
    draw.rectangle([x+w//2-30, y+h-80, x+w//2+30, y+h-20], fill=(200, 180, 140))
    # House roof
    draw.polygon([(x+w//2-35, y+h-80), (x+w//2, y+h-100), (x+w//2+35, y+h-80)], fill=(140, 80, 40))
    # House door
    draw.rectangle([x+w//2-8, y+h-50, x+w//2+8, y+h-20], fill=(100, 60, 30))

def draw_scene_qatar(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Sky gradient
    for yy in range(h):
        factor = yy / h
        r = int(220 - factor * 30)
        g = int(230 - factor * 30)
        b = int(245 - factor * 20)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Modern building
    draw.rectangle([x+20, y+20, x+w-20, y+h-20], fill=WHITE, outline=NAVY, width=2)
    # Building windows
    for wx in range(x+30, x+w-30, 25):
        for wy in range(y+30, y+h-30, 25):
            draw.rectangle([wx, wy, wx+15, wy+15], fill=(180, 200, 230))
    # Building entrance
    draw.rectangle([x+w//2-20, y+h-50, x+w//2+20, y+h-20], fill=NAVY)
    # Flags
    for i, fx in enumerate([x+40, x+w//2, x+w-80]):
        draw.rectangle([fx, y+h-60, fx+30, y+h-30], fill=(150, 30, 30) if i % 2 == 0 else (30, 100, 150))
        # Flag poles
        draw.line([fx+15, y+h-60, fx+15, y+h-90], fill=(80, 60, 40), width=2)

def draw_scene_georgia(draw: ImageDraw.ImageDraw, x, y, w, h):
    # Green field with gradient
    for yy in range(h):
        factor = yy / h
        r = int(30 + factor * 10)
        g = int(140 - factor * 20)
        b = int(60 + factor * 10)
        draw.line([x, y+yy, x+w, y+yy], fill=(r, g, b))
    # Yard lines
    for lx in range(x+20, x+w-20, 40):
        draw.line([lx, y+20, lx, y+h-20], fill=WHITE, width=1)
    # Hash marks
    for hy in range(y+40, y+h-40, 30):
        draw.line([x+20, hy, x+30, hy], fill=WHITE, width=1)
        draw.line([x+w-30, hy, x+w-20, hy], fill=WHITE, width=1)
    # Ball
    draw.ellipse([x+w//2-10, y+h//2-10, x+w//2+10, y+h//2+10], fill=(140, 100, 40))
    # Ball stitching
    draw.arc([x+w//2-8, y+h//2-8, x+w//2+8, y+h//2+8], 0, 180, fill=(100, 70, 20), width=1)
    draw.arc([x+w//2-8, y+h//2-8, x+w//2+8, y+h//2+8], 180, 360, fill=(100, 70, 20), width=1)
    # Scoreboard
    draw.rounded_rectangle([x+20, y+20, x+120, y+70], radius=5, fill=(20, 20, 30))
    draw.text((x+30, y+30), "34–17", font=load_font(SANS_BOLD, 18), fill=GOLD)
    # Team names
    draw.text((x+25, y+55), "UGA", font=load_font(SANS_BOLD, 10), fill=(200, 20, 20))
    draw.text((x+85, y+55), "TEX", font=load_font(SANS_BOLD, 10), fill=(20, 80, 160))

# Map scene functions to story scenes
SCENE_DRAWERS = {
    "gaza": draw_scene_gaza,
    "gambia": draw_scene_gambia,
    "israel": draw_scene_israel,
    "uae": draw_scene_uae,
    "azores": draw_scene_azores,
    "hormuz": draw_scene_hormuz,
    "shark": draw_scene_shark,
    "vatican": draw_scene_vatican,
    "iran_moto": draw_scene_iran_moto,
    "finland": draw_scene_finland,
    "chess": draw_scene_chess,
    "france": draw_scene_france,
    "ecuador": draw_scene_ecuador,
    "qatar": draw_scene_qatar,
    "georgia": draw_scene_georgia,
}

def draw_scene_clipped(draw: ImageDraw.ImageDraw, scene: str, x: int, y: int, w: int, h: int, radius: int):
    layer = Image.new("RGB", (w, h), LIGHT)
    if scene in SCENE_DRAWERS:
        SCENE_DRAWERS[scene](ImageDraw.Draw(layer), 0, 0, w, h)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w-1, h-1], radius=radius, fill=255)
    draw._image.paste(layer, (x, y), mask)
    draw.rounded_rectangle([x, y, x+w-1, y+h-1], radius=radius, outline=OUTLINE, width=1)

def draw_card_large(draw: ImageDraw.ImageDraw, fonts: dict, story: dict, x: int, y: int, w: int, h: int):
    num = story["num"]
    draw.rounded_rectangle([x, y, x+w, y+h], radius=6, fill=CARD, outline=OUTLINE, width=2)
    for py in range(y+4, y+h-4, 12):
        draw.line([x+4, py, x+w-4, py], fill=(250, 250, 250), width=1)
    sx, sy = x+3, y+3
    sw, sh = w-6, 88
    draw_scene_clipped(draw, story["scene"], sx, sy, sw, sh, 4)
    draw.rounded_rectangle([sx+4, sy+4, sx+28, sy+28], radius=4, fill=RED)
    draw.text((sx+8, sy+6), str(num), font=fonts["sans_bold_14"], fill=WHITE)
    status = story["status"]
    status_font = fonts["sans_bold_7"]
    status_w = draw.textlength(status, font=status_font)
    draw.rounded_rectangle([x+w-8-int(status_w), y+4, x+w-4, y+16], radius=2, fill=RED)
    draw.text((x+w-6-int(status_w), y+4), status, font=status_font, fill=WHITE)
    pill_y = sy + sh + 3
    region_text = f"{story['region']} · {story['field']}"
    region_font = load_font(SANS_BOLD, 7)
    while draw.textlength(region_text, font=region_font) > sw-16 and region_font.size > 5:
        region_font = load_font(SANS_BOLD, region_font.size-1)
    pill_w = draw.textlength(region_text, font=region_font)
    draw.rounded_rectangle([sx+4, pill_y, sx+8+int(pill_w), pill_y+11], radius=3, fill=NAVY)
    draw.text((sx+6, pill_y), region_text, font=region_font, fill=WHITE)
    hy = pill_y + 13
    headline_font = load_font(SERIF_BOLD, 10)
    hl_lines = wrap_text(draw, story["headline"], headline_font, w-20, 2)
    for i, line in enumerate(hl_lines):
        draw.text((sx+6, hy + i*11), line, font=headline_font, fill=INK)
    by = hy + len(hl_lines)*11 + 1
    body_font = load_font(SANS, 5)
    body_lines = wrap_text(draw, story["body"], body_font, w-20, 2)
    for i, line in enumerate(body_lines):
        draw.text((sx+6, by + i*6), line, font=body_font, fill=INK)
    if story.get("why"):
        why_text = "WHY IT MATTERS · " + story["why"]
        why_font = load_font(SANS_BOLD, 5)
        why_lines = wrap_text(draw, why_text, why_font, w-20, 1)
        draw.text((sx+6, y+h-16), why_lines[0] if why_lines else "", font=why_font, fill=RED)
    src = story["source"].upper()
    src_font = load_font(SANS_MONO_BOLD, 5)
    src_lines = wrap_text(draw, src, src_font, w-20, 1)
    draw.text((sx+6, y+h-7), src_lines[0] if src_lines else "", font=src_font, fill=RED)

def draw_card_small(draw: ImageDraw.ImageDraw, fonts: dict, story: dict, x: int, y: int, w: int, h: int):
    num = story["num"]
    draw.rounded_rectangle([x, y, x+w, y+h], radius=4, fill=CARD, outline=OUTLINE, width=1)
    sx, sy = x+2, y+2
    sw, sh = w-4, 44
    draw_scene_clipped(draw, story["scene"], sx, sy, sw, sh, 3)
    draw.rounded_rectangle([sx+3, sy+3, sx+23, sy+23], radius=3, fill=RED)
    draw.text((sx+7, sy+4), str(num), font=fonts["sans_bold_10"], fill=WHITE)
    pill_y = sy + sh + 2
    region_text = f"{story['region']} · {story['field']}"
    region_font = load_font(SANS_BOLD, 7)
    while draw.textlength(region_text, font=region_font) > sw-10 and region_font.size > 5:
        region_font = load_font(SANS_BOLD, region_font.size-1)
    pill_w = min(int(draw.textlength(region_text, font=region_font)), sw-8)
    draw.rounded_rectangle([sx+3, pill_y, sx+7+pill_w, pill_y+9], radius=2, fill=NAVY)
    draw.text((sx+4, pill_y), region_text, font=region_font, fill=WHITE)
    hy = pill_y + 10
    headline_font = fonts["serif_bold_11"]
    hl_lines = wrap_text(draw, story["headline"], headline_font, w-12, 2)
    for i, line in enumerate(hl_lines):
        draw.text((sx+4, hy + i*12), line, font=headline_font, fill=INK)
    by = hy + len(hl_lines)*12 + 1
    body_font = fonts["sans_7"]
    body_lines = wrap_text(draw, story["body"], body_font, w-12, 2)
    for i, line in enumerate(body_lines):
        draw.text((sx+4, by + i*7), line, font=body_font, fill=INK)
    src = story["source"].upper()
    src_font = load_font(SANS_MONO_BOLD, 6)
    src_lines = wrap_text(draw, src, src_font, w-12, 1)
    draw.text((sx+4, y+h-8), src_lines[0] if src_lines else "", font=src_font, fill=RED)
    status = story["status"]
    status_font = fonts["sans_bold_7"]
    status_w = draw.textlength(status, font=status_font)
    draw.rounded_rectangle([x+w-5-int(status_w), y+3, x+w-3, y+13], radius=2, fill=RED)
    draw.text((x+w-4-int(status_w), y+3), status, font=status_font, fill=WHITE)

def draw_map(draw: ImageDraw.ImageDraw, fonts: dict, x: int, y: int, w: int, h: int):
    """Draw world map with pins 1-15 and inset Levant & Gulf"""
    # Title
    draw.text((x, y), "WHERE IT HAPPENED — PINS = STORY NOS.", font=fonts["sans_bold_10"], fill=NAVY)
    my = y + 20
    map_h = h - 20
    # Map background
    draw.rectangle([x, my, x+w, my+map_h], fill=LIGHT, outline=OUTLINE, width=1)
    # Subtle grid pattern on map
    for gx in range(x, x+w, 25):
        draw.line([gx, my, gx, my+map_h], fill=(230, 226, 214), width=1)
    for gy in range(my, my+map_h, 25):
        draw.line([x, gy, x+w, gy], fill=(230, 226, 214), width=1)
    # Continent polygons (5 rough polygons)
    def project(lon, lat):
        return (x + int((lon + 180) / 360 * w), my + int((75 - lat) / 135 * map_h))
    continents = [
        [(-168, 68), (-140, 70), (-125, 58), (-115, 48), (-98, 25), (-80, 8), (-60, 12), (-82, 28), (-100, 48), (-125, 55), (-150, 60)],
        [(-80, 12), (-65, 8), (-48, -5), (-35, -18), (-50, -35), (-70, -55), (-78, -30)],
        [(-10, 72), (35, 70), (60, 55), (45, 35), (38, 15), (50, -5), (35, -35), (18, -35), (5, -5), (-15, 10), (-18, 35)],
        [(35, 70), (75, 72), (115, 60), (150, 50), (160, 35), (130, 5), (110, -10), (75, 5), (55, 25), (40, 40)],
        [(112, -12), (145, -10), (154, -25), (145, -42), (115, -35)],
    ]
    for outline in continents:
        points = [project(lon, lat) for lon, lat in outline]
        draw.polygon(points, fill=(248, 246, 240), outline=OUTLINE)
    # Projection: x=x0+(lon+180)/360×width, y=y0+(75-lat)/135×height
    pins = [
        (1, 34, 31),   # Gaza
        (2, -15, 14),  # Gambia
        (3, 51, 26),   # Knesset
        (4, 56, 26),   # Hormuz
        (5, -28, 38),  # Azores
        (6, 57, 23),   # Abu Dhabi
        (7, 152, -33), # Shark NSW
        (8, 12, 42),   # Vatican
        (9, 51, 35),   # Iran motorbikes
        (10, 25, 60),  # Finland
        (11, 6, 46),   # Geneva chess
        (12, 2, 48),   # Paris visas
        (13, -70, -32),# Ecuador
        (14, 51, 25),  # Doha
        (15, -84, 33), # Georgia SEC
    ]
    pin_offsets = {1: (-7, 4), 3: (-7, -4), 4: (1, -7), 6: (8, 0), 9: (0, -8), 14: (9, 7)}
    for num, lon, lat in pins:
        px = x + int((lon + 180) / 360 * w)
        py = my + int((75 - lat) / 135 * map_h)
        ox, oy = pin_offsets.get(num, (0, 0))
        px += ox
        py += oy
        # Pin circle
        draw.ellipse([px-8, py-8, px+8, py+8], fill=RED)
        draw.text((px-4, py-6), str(num), font=fonts["sans_bold_10"], fill=WHITE)
    # Inset Levant & Gulf (bottom-right of map)
    ix, iy = x + w - 130, my + map_h - 100
    draw.rectangle([ix, iy, ix+120, iy+90], fill=LIGHT, outline=OUTLINE, width=1)
    draw.text((ix+4, iy+2), "LEVANT & GULF", font=fonts["sans_bold_8"], fill=NAVY)
    # Pins 1,2,3,6,9,14 in inset (zoomed)
    inset_pins = [(1, 34, 31), (3, 51, 26), (4, 56, 26), (6, 57, 23), (9, 51, 35), (14, 51, 25)]
    inset_offsets = {1: (-8, 4), 3: (-5, -5), 4: (7, -5), 6: (12, 3), 9: (0, -9), 14: (12, 10)}
    for num, lon, lat in inset_pins:
        px = ix + int((lon - 30) / 30 * 120)
        py = iy + int((40 - lat) / 15 * 90)
        ox, oy = inset_offsets[num]
        px += ox
        py += oy
        if 0 <= px - ix <= 120 and 0 <= py - iy <= 90:
            draw.ellipse([px-6, py-6, px+6, py+6], fill=RED)
            draw.text((px-3, py-5), str(num), font=fonts["sans_bold_8"], fill=WHITE)
    # Legend
    draw.text((x, my+map_h+4), "Colour = region · own outline drawing", font=fonts["sans_8"], fill=GREY)

def draw_also_list(draw: ImageDraw.ImageDraw, fonts: dict, x: int, y: int, w: int, h: int):
    """Draw ALSO ON SUNDAY list (briefs 16-44)"""
    # Header bar
    draw.rectangle([x, y, x+w, y+20], fill=NAVY)
    draw.text((x+8, y+2), "ALSO ON SUNDAY 6 DECEMBER — STORIES 16–44, ALL DATED, ALL SOURCED",
              font=fonts["sans_bold_11"], fill=WHITE)
    # Two columns
    col_w = (w - 14) // 2
    briefs = [s for s in STORIES if s["num"] >= 16]
    left_briefs = briefs[:15]  # 16-30
    right_briefs = briefs[15:] # 31-44
    row_h = 20
    for col_idx, col_briefs in enumerate([left_briefs, right_briefs]):
        cx = x + col_idx * (col_w + 14)
        for row_idx, b in enumerate(col_briefs):
            ry = y + 24 + row_idx * row_h
            # Number box
            draw.rectangle([cx, ry, cx+18, ry+12], fill=RED)
            draw.text((cx+3, ry+1), str(b["num"]), font=fonts["sans_bold_8"], fill=WHITE)
            # Region + text
            tx = cx + 22
            region = b["region"]
            draw.text((tx, ry), region + ":", font=fonts["sans_bold_8"], fill=NAVY)
            rw = draw.textlength(region + ": ", font=fonts["sans_bold_8"])
            text_w = col_w - 22 - 4
            # Wrap text to max 2 lines, first line indented
            words = b["text"].split()
            lines = []
            curr = []
            brief_font = fonts["sans_9"]
            for w in words:
                test = " ".join(curr + [w])
                limit = text_w - (int(rw) if not lines else 0)
                if draw.textlength(test, font=brief_font) <= limit:
                    curr.append(w)
                else:
                    if curr:
                        lines.append(" ".join(curr))
                        if len(lines) >= 2: break
                    curr = [w]
            if curr and len(lines) < 2: lines.append(" ".join(curr))
            if len(" ".join(lines)) < len(b["text"]):
                brief_font = fonts["sans_7"]
                lines = []
                curr = []
                for w in words:
                    test = " ".join(curr + [w])
                    limit = text_w - (int(rw) if not lines else 0)
                    if draw.textlength(test, font=brief_font) <= limit:
                        curr.append(w)
                    else:
                        if curr:
                            lines.append(" ".join(curr))
                            if len(lines) >= 2: break
                        curr = [w]
                if curr and len(lines) < 2: lines.append(" ".join(curr))
            for i, line in enumerate(lines):
                ox = int(rw) if i == 0 else 0
                draw.text((tx + ox, ry + i*10), line, font=brief_font, fill=INK)

# ===== Main render function =====
def render() -> Image.Image:
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Fonts
    fonts = {
        "sans_bold_14": load_font(SANS_BOLD, 14),
        "sans_bold_13": load_font(SANS_BOLD, 13),
        "sans_bold_11": load_font(SANS_BOLD, 11),
        "sans_bold_10": load_font(SANS_BOLD, 10),
        "sans_bold_9": load_font(SANS_BOLD, 9),
        "sans_bold_8": load_font(SANS_BOLD, 8),
        "sans_bold_7": load_font(SANS_BOLD, 7),
        "sans_11": load_font(SANS, 11),
        "sans_10": load_font(SANS, 10),
        "sans_9": load_font(SANS, 9),
        "sans_8": load_font(SANS, 8),
        "sans_7": load_font(SANS, 7),
        "serif_bold_52": load_font(SERIF_BOLD, 52),
        "serif_bold_44": load_font(SERIF_BOLD, 44),
        "serif_bold_20": load_font(SERIF_BOLD, 20),
        "serif_bold_15": load_font(SERIF_BOLD, 15),
        "serif_bold_11": load_font(SERIF_BOLD, 11),
        "sans_mono_bold_10": load_font(SANS_MONO_BOLD, 10),
        "sans_mono_bold_9": load_font(SANS_MONO_BOLD, 9),
        "mono_bold_8": load_font(SANS_MONO_BOLD, 8),
        "mono_bold_7": load_font(SANS_MONO_BOLD, 7),
    }

    # ===== 1. Kicker band (y0-28) =====
    draw.rectangle([0, 0, W, 28], fill=NAVY)
    # Subtle pattern
    for px in range(0, W, 15):
        draw.line([px, 0, px, 28], fill=(16, 36, 70), width=1)
    kicker = "ONE DAY  ·  ONE WORLD  ·  EVERY STORY DATED  ·  ALL TIMES UTC"
    tw = draw.textlength(kicker, font=fonts["sans_bold_11"])
    draw.text(((W - tw)//2, 6), kicker, font=fonts["sans_bold_11"], fill=WHITE)

    # ===== 2. Masthead (y28-116) =====
    draw.rectangle([0, 28, W, 116], fill=PAPER)
    # Subtle pattern
    for px in range(0, W, 20):
        draw.line([px, 28, px, 116], fill=(240, 238, 232), width=1)
    # Title left
    draw.text((14, 40), "One Day, One World", font=fonts["serif_bold_52"], fill=INK)
    # Subtitle
    subtitle = "Sunday 6 December 2026  —  Barrow wins Gambia  ·  Hamas chief killed at dawn  ·  Eisenkot's midnight deadline  ·  Verstappen takes the finale"
    subtitle_font = load_font(SANS_BOLD, 10)
    subtitle_lines = wrap_text(draw, subtitle, subtitle_font, 800, 2)
    for i, line in enumerate(subtitle_lines):
        draw.text((14, 96 + i*12), line, font=subtitle_font, fill=NAVY)
    # Red box right
    rx, ry = 836, 36
    rw, rh = 174, 72
    draw.rounded_rectangle([rx, ry, rx+rw, ry+rh], radius=4, fill=RED)
    # Pattern in red box
    for px in range(rx+4, rx+rw-4, 10):
        draw.line([px, ry+4, px, ry+rh-4], fill=(160, 25, 33), width=1)
    label1 = "DATED STORIES"
    draw.text((rx + rw//2 - draw.textlength(label1, font=fonts["sans_bold_10"])//2, ry+6),
              label1, font=fonts["sans_bold_10"], fill=WHITE)
    # Number 44 (computed)
    num_str = str(NUM_STORIES)
    tw44 = draw.textlength(num_str, font=fonts["serif_bold_44"])
    draw.text((rx + rw//2 - tw44//2, ry+18), num_str, font=fonts["serif_bold_44"], fill=WHITE)
    # Continents/fields
    cf = "6 CONTINENTS · 13 FIELDS"
    twcf = draw.textlength(cf, font=fonts["sans_bold_9"])
    draw.text((rx + rw//2 - twcf//2, ry+58), cf, font=fonts["sans_bold_9"], fill=WHITE)

    # ===== 3. Double line =====
    draw.line([0, 120, W, 120], fill=INK, width=3)
    draw.line([0, 125, W, 125], fill=INK, width=1)

    # ===== 4. Strip UTC (y130-150) =====
    draw.rectangle([0, 130, W, 150], fill=LIGHT)
    # Subtle pattern on strip
    for px in range(0, W, 20):
        draw.line([px, 130, px, 150], fill=(230, 226, 214), width=1)
    draw.text((14, 132), "SUNDAY IN UTC", font=fonts["sans_mono_bold_10"], fill=RED)
    utc_items = [
        "00:21 Azores floods",
        "00:30 Celtics win",
        "03:00 Gambia count",
        "06:55 Sobaih strike",
        "13:00 Abu Dhabi GP",
        "17:08 Gambia 100% in",
        "22:00 Eisenkot deadline",
    ]
    utc_font = fonts["sans_mono_bold_9"]
    if sum(draw.textlength(item, font=utc_font) + draw.textlength(" · ", font=fonts["sans_9"]) for item in utc_items) > W-194:
        utc_font = load_font(SANS_MONO_BOLD, 7)
    ux = 180
    for idx, item in enumerate(utc_items):
        draw.text((ux, 135), item, font=utc_font, fill=NAVY)
        iw = draw.textlength(item, font=utc_font)
        ux += iw
        if idx < len(utc_items)-1:
            dot_w = draw.textlength(" · ", font=fonts["sans_9"])
            draw.text((ux, 135), "·", font=fonts["sans_9"], fill=INK)
            ux += dot_w

    # ===== 5. Strip 6 numbers (y156-202) =====
    numbers = [
        ("39.3%", "Barrow share\nIEC declared"),
        ("309,774", "Barrow votes\nmargin 37,552"),
        ("5", "tankers ablaze\nIran claims"),
        ("58", "laps, Abu Dhabi\nVerstappen wins"),
        ("6–4", "Sindarov leads\nGame 10 drawn"),
        ("68.8%", "Gambia turnout\n53 of 53 in"),
    ]
    cell_w = 161
    gap = 6
    start_x = 14
    for i, (val, label) in enumerate(numbers):
        cx = start_x + i * (cell_w + gap)
        draw.rounded_rectangle([cx, 156, cx+cell_w, 202], radius=4, fill=CARD, outline=OUTLINE, width=1)
        # Subtle pattern in cell
        for py in range(158, 202, 8):
            draw.line([cx+4, py, cx+cell_w-4, py], fill=(245, 243, 238), width=1)
        # Value
        tw_v = draw.textlength(val, font=fonts["serif_bold_20"])
        draw.text((cx + (cell_w - tw_v)//2, 162), val, font=fonts["serif_bold_20"], fill=NAVY)
        # Label (2 lines)
        label_lines = label.split("\n")
        for j, line in enumerate(label_lines):
            tw_l = draw.textlength(line, font=fonts["sans_8"])
            draw.text((cx + (cell_w - tw_l)//2, 184 + j*8), line, font=fonts["sans_8"], fill=GREY)

    # ===== 6. Large cards (y208-368) =====
    large_stories = [s for s in STORIES if s["num"] <= 3]
    card_w = 326
    card_h = 160
    gap_x = 16
    start_x = 14
    for i, story in enumerate(large_stories):
        cx = start_x + i * (card_w + gap_x)
        draw_card_large(draw, fonts, story, cx, 208, card_w, card_h)

    # ===== 7. Small cards (y374-606) =====
    small_stories = [s for s in STORIES if 4 <= s["num"] <= 15]
    scol_w = 159
    scol_h = 112
    gap_x = 8
    gap_y = 8
    start_x = 14
    start_y = 374
    for idx, story in enumerate(small_stories):
        col = idx % 6
        row = idx // 6
        cx = start_x + col * (scol_w + gap_x)
        cy = start_y + row * (scol_h + gap_y)
        draw_card_small(draw, fonts, story, cx, cy, scol_w, scol_h)

    # ===== 8. Map + ALSO list (y612-928) =====
    map_x, map_y = 14, 612
    map_w, map_h = 330, 316
    draw_map(draw, fonts, map_x, map_y, map_w, map_h)

    also_x, also_y = 360, 612
    also_w, also_h = 650, 316
    draw_also_list(draw, fonts, also_x, also_y, also_w, also_h)

    # ===== 9. DATE CHECK (y934-972) =====
    dc_x, dc_y = 14, 934
    dc_w, dc_h = 996, 38
    draw.rounded_rectangle([dc_x, dc_y, dc_x+dc_w, dc_y+dc_h], radius=4, fill=DATE_BG, outline=RED, width=2)
    # Subtle pattern
    for px in range(dc_x+4, dc_x+dc_w-4, 15):
        draw.line([px, dc_y+4, px, dc_y+dc_h-4], fill=(250, 238, 234), width=1)
    dc_title = "DATE CHECK — "
    dc_font = fonts["sans_9"]
    dc_title_font = fonts["sans_bold_10"]
    dc_title_w = draw.textlength(dc_title, font=dc_title_font)
    draw.text((dc_x+10, dc_y+4), dc_title, font=dc_title_font, fill=RED)
    dc_text = ("Left out as other days' news: Fort Hood execution (Sat) · Fujian tunnel fire, 26 dead (Sat) · "
               "Reko Diq mine attack (Sat) · Chelsea 3–0 Liverpool (Sat) · Waltz named press secretary (Fri) · "
               "Henna UNESCO inscription (3 Dec) · Gambia voting itself (Sat — the count is Sunday) · "
               "Hadjar's pole (Sat) · US payrolls release (Fri) · F-16 loss (Fri–Sat).")
    # Wrap to 2 lines
    dc_lines = wrap_text(draw, dc_text, dc_font, dc_w - 20 - int(dc_title_w), 2)
    draw.text((dc_x+10+int(dc_title_w), dc_y+4), dc_lines[0] if dc_lines else "", font=dc_font, fill=INK)
    draw.text((dc_x+10, dc_y+20), dc_lines[1] if len(dc_lines) > 1 else "", font=dc_font, fill=INK)

    # ===== 10. Footer (y978-1016) =====
    draw.rectangle([0, 978, W, 1016], fill=INK)
    # Subtle pattern
    for px in range(0, W, 15):
        draw.line([px, 978, px, 1016], fill=(18, 18, 24), width=1)
    footer1 = ("Every story above happened, was first reported, or was scheduled on Sunday 6 December 2026 "
               "(any time zone). Times are UTC.")
    footer2 = ("Tags: CONFIRMED = two or more outlets · OFFICIAL = authority · REPORTED = one named outlet · "
               "CLAIM = one side, unverified · SCHEDULED = set for Sunday. All drawings are original vector art "
               "made in code, not photographs. Sources: Reuters, AP, Xinhua, Al Jazeera, IEC, FIA, Chess.com, BNPB, F1.")
    f1_lines = wrap_text(draw, footer1, fonts["sans_8"], W-20, 2)
    f2_lines = wrap_text(draw, footer2, fonts["sans_8"], W-20, 2)
    fy = 982
    for line in f1_lines:
        tw_f = draw.textlength(line, font=fonts["sans_8"])
        draw.text(((W - tw_f)//2, fy), line, font=fonts["sans_8"], fill=FOOTER_TEXT)
        fy += 14
    for line in f2_lines:
        tw_f = draw.textlength(line, font=fonts["sans_8"])
        draw.text(((W - tw_f)//2, fy), line, font=fonts["sans_8"], fill=FOOTER_TEXT)
        fy += 14

    return img

def main():
    # Render
    img = render()
    # Save
    out_path = Path(__file__).parent / "entry.png"
    img.save(out_path, optimize=False, compress_level=1)
    # Verify
    print(f"Saved: {out_path}")
    print(f"Size: {img.size}")
    with open(out_path, "rb") as f:
        data = f.read()
        sha = hashlib.sha256(data).hexdigest()
        print(f"SHA256: {sha}")
        print(f"Bytes: {len(data)} ({len(data)/1024:.1f} KB)")

if __name__ == "__main__":
    main()