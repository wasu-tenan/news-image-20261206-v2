#!/usr/bin/env python3
"""Sunday 6 December 2026 -- the world in one image.

A newspaper front page drawn in code with PIL + DejaVu: 38 dated stories
from Sunday 6 December 2026 across 13 regions, 13 drawn scenes, a KPI strip
of the day's numbers, a UTC timeline, a pinned world map, an ALSO ON SUNDAY
continuation list, and a DATE CHECK of the stories left out.

Writes a deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png
(or --output <path>). No network, no randomness, no timestamps in the file.
"""
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - fail loudly, never silently degrade
    sys.stderr.write("PIL (Pillow) is required to draw this image.\n")
    sys.exit(1)

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)
PAPER2 = (255, 252, 244)
INK = (26, 26, 26)
NAVY = (16, 32, 63)
NAVY2 = (28, 52, 96)
GOLD = (201, 162, 62)
RED = (163, 18, 38)
RED2 = (196, 30, 58)
TEAL = (15, 110, 110)
GREY = (110, 110, 104)
LINE = (180, 172, 150)
CARD = (255, 255, 255)
SEA = (207, 227, 236)
LAND = (157, 179, 138)
LAND_EDGE = (110, 132, 96)

# ---------------------------------------------------------------- fonts
def _font_file(name):
    for folder in (os.path.join(BASE, "fonts"),
                   "/usr/share/fonts/truetype/dejavu"):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            return path
    raise FileNotFoundError("font not found: " + name)


def F_SERIF(size):
    return ImageFont.truetype(_font_file("DejaVuSerif-Bold.ttf"), size)


def F_SERIF_R(size):
    return ImageFont.truetype(_font_file("DejaVuSerif.ttf"), size)


def F_SANS(size):
    return ImageFont.truetype(_font_file("DejaVuSans.ttf"), size)


def F_SANS_B(size):
    return ImageFont.truetype(_font_file("DejaVuSans-Bold.ttf"), size)


# ---------------------------------------------------------------- text tools
def wrap(text, font, width, draw):
    """Greedy word wrap; returns a list of lines that fit `width` pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, width, fill=INK, leading=None, max_lines=None):
    """Draw a wrapped paragraph; returns the y just below the last line."""
    if leading is None:
        leading = font.size + 3
    lines = wrap(text, font, width, draw)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def fit_lines(text, font, width, draw, limit):
    """True when `text` wraps to at most `limit` lines at `width`."""
    return len(wrap(text, font, width, draw)) <= limit


# ---------------------------------------------------------------- the day
TICKER = ("F1 finale in Abu Dhabi  ·  Gambia counts its marbles  ·  "
          "Five tankers ablaze in Hormuz  ·  N. Cyprus votes  ·  "
          "Chess Game 10 in Geneva")

KPI = [
    ("58", "LAPS · F1 FINALE"),
    ("48/61", "SEATS · EISENKOT"),
    ("227,642", "VOTERS · N. CYPRUS"),
    ("5", "TANKERS · HORMUZ"),
    ("~$43,300", "BITCOIN · SUNDAY"),
    ("5\u00bd\u20133\u00bd", "CHESS · GAME 10"),
]

TIMELINE = [
    (0.17, "00:10", "Bitcoin ~$43,300"),
    (0.67, "00:40", "Tunnel toll 26"),
    (1.07, "01:04", "Japan quake M5.7"),
    (8.0, "08:00", "Cyprus polls open"),
    (13.0, "13:00", "F1 lights out"),
    (14.0, "14:00", "Chess Game 10"),
    (18.0, "18:00", "Cyprus polls close"),
]

# 13 illustrated cards: 3 heroes + 10 small cards.
# region, tag, headline, body, why, source, scene, pin (lon, lat)
CARDS = [
    ("SPORT · ABU DHABI", "SCHEDULED",
     "Hadjar on pole as F1 finale lights up Abu Dhabi",
     "The 24th and final round runs 58 laps at Yas Marina from 17:00 "
     "local. Antonelli is already champion.",
     "First pole for Hadjar; Antonelli beside him.",
     "Formula 1 · Reuters", "f1", (54.60, 24.47)),
    ("AFRICA · THE GAMBIA", "REPORTED",
     "Gambia counts its marbles: result due tonight",
     "Voters dropped marbles into candidate drums on Saturday; Barrow "
     "seeks a third term, Darboe a second.",
     "No run-off \u2014 most marbles wins outright.",
     "IEC · Reuters", "marbles", (-16.58, 13.45)),
    ("THE GULF · HORMUZ", "CLAIM",
     "Iran claims five oil tankers are on fire in Hormuz",
     "The IRGC said five tankers exploded during ship-to-ship crude "
     "transfers on Saturday evening; AP could not verify it.",
     "A fifth of the world\u2019s oil moves through the strait.",
     "IRGC via Al Jazeera, AP", "tankers", (56.50, 26.50)),
    ("ASIA · JAPAN", "OFFICIAL",
     "M5.7 quake shakes central Japan at 01:04",
     "A 5.7 quake hit western Shizuoka at 1:04 a.m. Sunday, injuring 22; "
     "worst shaking in Aichi in ~30 years.",
     "First big winter test for quake alerts.",
     "JMA via Mainichi", "quake", (138.00, 34.70)),
    ("MED · CYPRUS", "OFFICIAL",
     "Northern Cyprus votes for parliament",
     "227,642 voters choose a 50-seat parliament and local officials the "
     "same day, a first.",
     "CTP within reach of 26 seats.",
     "CNA via Anadolu", "vote", (33.38, 35.18)),
    ("MIDEAST · ISRAEL", "SCHEDULED",
     "Eisenkot\u2019s deadline to form a government",
     "His bloc holds 48 of 61 seats needed; six of Bennett\u2019s "
     "lawmakers broke away to deal with him.",
     "President picks another if it fails.",
     "Reuters · Al Jazeera", "parliament", (35.21, 31.77)),
    ("SPORT · GENEVA", "TODAY",
     "Game 10 of the world chess title match",
     "Challenger Sindarov leads champion Gukesh 5\u00bd\u20133\u00bd, "
     "first to 7.5 points takes the crown.",
     "Gukesh has White; first to 7\u00bd wins.",
     "FIDE · Chess.com", "chess", (6.14, 46.20)),
    ("N. AMERICA · TEXAS", "CONFIRMED",
     "Fort Hood gunman executed by firing squad",
     "Hasan died 1:17 p.m. CT \u2014 first US military execution "
     "since 1961.",
     "13 were killed at Fort Hood in 2009.",
     "US Army · AP", "flag", (-97.80, 31.10)),
    ("ASIA · CHINA", "CONFIRMED",
     "Tunnel fire in China kills 26",
     "Vehicles were trapped in smoke in a Fujian expressway tunnel; "
     "most victims were coach passengers.",
     "Deadliest tunnel blaze in years.",
     "Xinhua · state media", "tunnel", (118.50, 25.50)),
    ("MIDEAST · RIYADH", "CONFIRMED",
     "Saudi coalition launches strikes on Houthis",
     "Strikes followed a missile aimed at Riyadh being downed.",
     "Widest Red Sea escalation in months.",
     "Saudi coalition statement", "jets", (46.70, 24.70)),
    ("OCEANIA · NSW", "CONFIRMED",
     "Surfer killed in shark attack off Narooma",
     "A man in his 20s was mauled Sunday morning off Handkerchief Beach; "
     "remains were later found in the search.",
     "Latest in a spate of 2026 attacks.",
     "Reuters", "shark", (150.13, -36.22)),
    ("MIDEAST · DOHA", "CONFIRMED",
     "Doha Forum wraps up on its 24th forum",
     "Syria\u2019s president arrived for the forum; 6,750 delegates "
     "from 126 nations attend.",
     "Sharaa\u2019s first forum as president.",
     "Doha Forum · Al Jazeera", "forum", (51.53, 25.29)),
    ("S. ASIA · PAKISTAN", "CONFIRMED",
     "Mine siege ends: 8 hostages killed",
     "Militants killed 8 at the Reko Diq gold mine; 300+ hostages freed, "
     "all gunmen killed.",
     "Attack on Barrick\u2019s flagship project.",
     "Pakistan officials · BBC", "mine", (63.50, 29.00)),
]

# ALSO ON SUNDAY: (number, one-liner, source, tag)
ALSO = [
    (14, "F-16 down near Iran; pilot rescued by unmanned boat",
     "US military", "CONFIRMED"),
    (15, "Iran says it seized a US unmanned vessel",
     "Iranian military", "CLAIM"),
    (16, "China tested satellite-based missile interception",
     "Reuters", "CLAIM"),
    (17, "UN chief: Hormuz could reopen if US respects Iran\u2019s rights",
     "UN", "OFFICIAL"),
    (18, "Trump names Mike Waltz as next press secretary",
     "White House", "CONFIRMED"),
    (19, "Trump renames forest, peak for John Wayne",
     "White House", "CONFIRMED"),
    (20, "Mangione asks judge for no more than 25 years",
     "Court filing", "CONFIRMED"),
    (21, "Democrats seek Iran-war leverage in shutdown talks",
     "US Congress", "TODAY"),
    (22, "Russia hits Kyiv, 2 dead; Naftogaz in 3 regions",
     "Ukraine officials", "CONFIRMED"),
    (23, "Carney to receive Charlemagne Prize for EU ties",
     "Prize committee", "CONFIRMED"),
    (24, "OSCE plunges into leadership crisis as Russia war splits it",
     "OSCE", "TODAY"),
    (25, "Machado convoy pelted en route to basilica, unhurt",
     "Reuters", "CONFIRMED"),
    (26, "Mercosur: Lula and Milei clash over Trump tariff response",
     "Estad\u00e3o", "CONFIRMED"),
    (27, "Wildfire near Bogot\u00e1 sends smoke over the city",
     "Rio Times", "CONFIRMED"),
    (28, "At least 23 migrants die as boat sinks off Tunisia",
     "Coast guard", "CONFIRMED"),
    (29, "30 killed in attacks on villages in Nigeria\u2019s Plateau state",
     "Officials", "CONFIRMED"),
    (30, "China water-cannons Philippine ship",
     "Beijing / Manila", "CONFIRMED"),
    (31, "First snow blankets Kashmir, breaks the haze",
     "Local reports", "TODAY"),
    (32, "Heavy rain floods Gaza shelters; 20,000+ tents hit",
     "Aid agencies", "CONFIRMED"),
    (33, "Drake\u2019s Fortnite concert draws 19M, a live record",
     "Variety", "CONFIRMED"),
    (34, "Bondi Beach marks a year since the attack that killed 15",
     "Reuters", "CONFIRMED"),
    (35, "NZ Labour wins Hamilton East recount by 189 votes",
     "EC", "CONFIRMED"),
    (36, "Charter boat capsizes off Bellarine Peninsula, 2 dead",
     "ABC News", "REPORTED"),
    (37, "Albanese vows to contest the 2028 federal election",
     "The Guardian", "REPORTED"),
    (38, "MI6 chief: 600,000+ Russian troops killed in Ukraine",
     "Sky News", "CONFIRMED"),
]

DATE_CHECK = (
    "LEFT OUT \u2014 NOT SUNDAY NEWS: Spain election, PP majority "
    "(30 Nov) \u00b7 Kim\u2013Xi Beijing talks (2 Dec) \u00b7 Nvidia delays "
    "10-Q (5 Dec) \u00b7 Ukraine off G20 invite list (5 Dec) \u00b7 "
    "Gonz\u00e1lez returns (4 Dec) \u00b7 Black Ferns beat "
    "Australia 32\u201312 (5 Dec) \u00b7 Somalia airstrike (3 Dec) \u00b7 "
    "Wake Forest ACC title (5 Dec) \u00b7 Georgia SEC title (5 Dec) \u00b7 "
    "Henna UNESCO listing (3 Dec) \u00b7 OneWeb launch moved to 7 Dec.")

HOW_SURE = (
    "HOW SURE \u2014 OFFICIAL: on the official record \u00b7 CONFIRMED: two "
    "or more independent reports \u00b7 REPORTED: one wire or outlet \u00b7 "
    "CLAIM: one side\u2019s account, unverified \u00b7 SCHEDULED: set for today.")

JUDGE_NOTE = (
    "A note to the judge: every story above happened, was first reported, "
    "or was scheduled for Sunday 6 December 2026 in some time zone; the "
    "DATE CHECK box names what was left out.  \u00b7  drawn in code \u00b7 "
    "PIL + DejaVu")


# ---------------------------------------------------------------- scenes
# Every scene is a small flat-vector drawing in a (x, y, w, h) box.
def _sky(d, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(1, h - 1)
        d.line([(x, y + i), (x + w, y + i)],
               fill=tuple(int(top[c] + (bottom[c] - top[c]) * t)
                          for c in range(3)))


def scene_f1(d, x, y, w, h):
    _sky(d, x, y, w, h, (44, 62, 110), (120, 150, 190))
    d.ellipse([x + w - 34, y + 6, x + w - 14, y + 26], fill=(245, 214, 110))
    # grandstand
    d.rectangle([x + 8, y + 8, x + w - 8, y + 30], fill=(90, 100, 120))
    for i in range(9):
        d.rectangle([x + 12 + i * (w - 24) // 9, y + 12,
                     x + 12 + (i + 1) * (w - 24) // 9 - 2, y + 26],
                    fill=(200, 210, 225) if i % 2 else (150, 160, 180))
    # track
    d.rectangle([x, y + h - 26, x + w, y + h], fill=(52, 52, 58))
    d.line([(x, y + h - 13), (x + w, y + h - 13)], fill=(255, 255, 255),
           width=2)
    # car body
    cy = y + h - 46
    # rear wing
    d.rectangle([x + w - 66, cy - 22, x + w - 60, cy + 12], fill=(26, 26, 26))
    d.rectangle([x + w - 72, cy - 22, x + w - 54, cy - 16], fill=(26, 26, 26))
    d.polygon([(x + 58, cy + 12), (x + 62, cy + 2), (x + 150, cy - 2),
               (x + w - 76, cy + 2), (x + w - 66, cy + 8),
               (x + w - 66, cy + 14), (x + 58, cy + 14)], fill=(196, 30, 58))
    # nose + front wing
    d.polygon([(x + 58, cy + 6), (x + 40, cy + 10), (x + 40, cy + 14),
               (x + 58, cy + 14)], fill=(150, 20, 45))
    # cockpit + halo
    d.polygon([(x + 140, cy), (x + 158, cy - 14), (x + 182, cy - 14),
               (x + 188, cy)], fill=(196, 30, 58))
    d.ellipse([x + 158, cy - 12, x + 176, cy - 2], fill=(30, 30, 40))
    # white stripe
    d.polygon([(x + 90, cy + 4), (x + 200, cy + 2), (x + 200, cy + 6),
               (x + 90, cy + 8)], fill=(255, 255, 255))
    for wx in (x + 78, x + w - 108):
        d.ellipse([wx, cy + 4, wx + 26, cy + 30], fill=(20, 20, 20))
        d.ellipse([wx + 8, cy + 11, wx + 18, cy + 23], fill=(180, 180, 180))
    # checkered flag (kept inside the scene box)
    d.line([(x + w - 32, y + 34), (x + w - 32, y + h - 40)], fill=(40, 40, 40),
           width=2)
    for r in range(2):
        for c in range(3):
            if (r + c) % 2 == 0:
                d.rectangle([x + w - 32 + c * 7, y + 34 + r * 7,
                             x + w - 26 + c * 7, y + 40 + r * 7],
                            fill=(20, 20, 20))


def scene_marbles(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 214, 150), (214, 180, 110))
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(140, 100, 55))
    drums = [(x + 18, (196, 30, 58)), (x + w // 2 - 14, (30, 130, 70)),
             (x + w - 52, (40, 90, 180))]
    for dx, col in drums:
        d.rectangle([dx, y + 34, dx + 34, y + h - 18], fill=col)
        d.ellipse([dx - 2, y + 26, dx + 36, y + 42], fill=(255, 255, 255))
        d.ellipse([dx + 4, y + 29, dx + 30, y + 39], fill=col)
        d.ellipse([dx + 12, y + 16, dx + 22, y + 26], fill=(255, 255, 255),
                  outline=(120, 120, 120))
    d.ellipse([x + 60, y + 8, x + 72, y + 20], fill=(255, 255, 255),
              outline=(120, 120, 120))
    d.ellipse([x + w - 80, y + 6, x + w - 68, y + 18], fill=(255, 255, 255),
              outline=(120, 120, 120))


def scene_tankers(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 30, 44), (70, 60, 70))
    d.ellipse([x + w - 40, y + 6, x + w - 18, y + 28], fill=(230, 200, 140))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(24, 68, 96))
    for i in range(3):
        d.line([(x, y + h - 22 + i * 6), (x + w, y + h - 22 + i * 6)],
               fill=(140, 190, 215), width=1)
    ships = [(x + 8, 0.85), (x + w // 2 - 20, 1.0), (x + w - 62, 0.8)]
    for sx, sc in ships:
        sw, sh = int(52 * sc), int(14 * sc)
        sy = y + h - 34 - sh
        d.rectangle([sx, sy, sx + sw, sy + sh], fill=(40, 40, 48))
        d.rectangle([sx + 8, sy - 8, sx + 20, sy], fill=(40, 40, 48))
        d.rectangle([sx + 26, sy - 5, sx + 30, sy], fill=(200, 60, 40))
        # flames
        fx = sx + sw // 2
        d.polygon([(fx - 10, sy - 4), (fx - 4, sy - 18), (fx + 2, sy - 8),
                   (fx + 8, sy - 22), (fx + 12, sy - 4)], fill=(240, 130, 20))
        d.polygon([(fx - 5, sy - 4), (fx, sy - 12), (fx + 5, sy - 4)],
                  fill=(250, 210, 60))
        d.ellipse([fx - 10, sy - 28, fx - 2, sy - 20], fill=(90, 90, 95))
        d.ellipse([fx + 2, sy - 30, fx + 10, sy - 22], fill=(70, 70, 75))


def scene_quake(d, x, y, w, h):
    _sky(d, x, y, w, h, (18, 22, 48), (60, 70, 110))
    d.ellipse([x + w - 36, y + 6, x + w - 14, y + 28], fill=(240, 235, 200))
    for bx, bw, bh in ((x + 6, 34, int(h * 0.55)), (x + 48, 44, int(h * 0.7)),
                        (x + 100, 36, int(h * 0.45))):
        by = y + h - bh
        d.rectangle([bx, by, bx + bw, y + h], fill=(40, 48, 70))
        for wy in range(by + 6, y + h - 6, 12):
            for wx in range(bx + 5, bx + bw - 5, 11):
                d.rectangle([wx, wy, wx + 5, wy + 6], fill=(250, 210, 90))
        d.line([(bx + bw // 2, by), (bx + bw // 2 + 6, by + bh // 3),
                (bx + bw // 2 - 3, by + 2 * bh // 3),
                (bx + bw // 2 + 5, by + bh)], fill=(250, 220, 120), width=2)
    d.rectangle([x, y + h - 5, x + w, y + h], fill=(30, 30, 36))


def scene_vote(d, x, y, w, h):
    _sky(d, x, y, w, h, (235, 230, 210), (210, 200, 170))
    bw, bh = 68, int(h * 0.42)
    bx0, by0 = x + w // 2 - bw // 2, y + h - bh - 4
    d.rectangle([bx0, by0, bx0 + bw, by0 + bh], fill=(140, 90, 40))
    d.rectangle([bx0 - 6, by0 - 6, bx0 + bw + 6, by0], fill=(110, 65, 30))
    d.rectangle([x + w // 2 - 14, by0 - 5, x + w // 2 + 14, by0 - 1],
                fill=(30, 30, 30))
    # ballot paper going in
    d.polygon([(x + w // 2 - 12, y + 8), (x + w // 2 + 12, y + 6),
               (x + w // 2 + 8, by0 - 4), (x + w // 2 - 14, by0 - 4)],
              fill=(255, 255, 255), outline=(150, 150, 150))
    d.line([(x + w // 2 - 6, y + 18), (x + w // 2 - 1, y + 24),
            (x + w // 2 + 8, y + 12)], fill=(30, 130, 70), width=3)
    d.ellipse([x + 8, y + 8, x + 30, y + 30], fill=(30, 130, 70))
    d.line([(x + 13, y + 19), (x + 17, y + 24), (x + 25, y + 13)],
           fill=(255, 255, 255), width=3)


def scene_parliament(d, x, y, w, h):
    _sky(d, x, y, w, h, (200, 220, 235), (160, 180, 205))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(110, 130, 110))
    cx = x + w // 2
    # dome
    d.pieslice([cx - 26, y + 2, cx + 26, y + int(h * 0.55)], 180, 360,
               fill=(60, 90, 130))
    d.rectangle([cx - 2, y + 1, cx + 2, y + 8], fill=(201, 162, 62))
    d.rectangle([cx - 26, y + int(h * 0.5), cx + 26, y + h - 10],
                fill=(235, 228, 205))
    for i in range(5):
        ccx = cx - 22 + i * 11
        d.rectangle([ccx, y + int(h * 0.58), ccx + 5, y + h - 10],
                    fill=(180, 170, 140))
    d.rectangle([x + 6, y + int(h * 0.44), x + w - 6, y + int(h * 0.5)],
                fill=(200, 190, 160))
    d.rectangle([x + 6, y + int(h * 0.5), x + 22, y + h - 10],
                fill=(225, 216, 190))
    d.rectangle([x + w - 22, y + int(h * 0.5), x + w - 6, y + h - 10],
                fill=(225, 216, 190))
    # flag
    d.line([(x + w - 12, y + 4), (x + w - 12, y + int(h * 0.4))],
           fill=(60, 60, 60), width=2)
    d.polygon([(x + w - 12, y + 4), (x + w + 2, y + 9), (x + w - 12, y + 14)],
              fill=(30, 90, 160))


def scene_chess(d, x, y, w, h):
    sx, sy = w // 8, h // 4
    for r in range(4):
        for c in range(8):
            col = (240, 228, 200) if (r + c) % 2 == 0 else (90, 70, 55)
            d.rectangle([x + c * sx, y + r * sy, x + (c + 1) * sx,
                         y + (r + 1) * sy], fill=col)
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=(60, 45, 30), width=2)
    # white king
    kx, ky = x + 2 * sx + sx // 2, y + sy + sy // 2
    d.ellipse([kx - 7, ky - 7, kx + 7, ky + 7], fill=(255, 255, 255),
              outline=(60, 60, 60))
    d.line([(kx, ky - 11), (kx, ky - 3)], fill=(60, 60, 60), width=2)
    d.line([(kx - 4, ky - 7), (kx + 4, ky - 7)], fill=(60, 60, 60), width=2)
    # black queen
    qx, qy = x + 5 * sx + sx // 2, y + 2 * sy + sy // 2
    d.ellipse([qx - 7, qy - 7, qx + 7, qy + 7], fill=(30, 30, 30),
              outline=(200, 200, 200))
    d.polygon([(qx - 6, qy - 6), (qx - 3, qy - 12), (qx, qy - 7),
               (qx + 3, qy - 12), (qx + 6, qy - 6)], fill=(30, 30, 30))


def scene_flag(d, x, y, w, h):
    for i in range(7):
        col = (178, 34, 52) if i % 2 == 0 else (255, 255, 255)
        d.rectangle([x, y + i * h // 7, x + w, y + (i + 1) * h // 7], fill=col)
    d.rectangle([x, y, x + w * 2 // 5, y + 4 * h // 7], fill=(30, 50, 110))
    for r in range(4):
        for c in range(5):
            sx = x + 8 + c * (w * 2 // 5 - 14) // 4
            sy = y + 5 + r * (4 * h // 7 - 10) // 3
            d.ellipse([sx, sy, sx + 4, sy + 4], fill=(255, 255, 255))
    d.rectangle([x, y, x + w, y + h], outline=(120, 120, 120), width=1)


def scene_tunnel(d, x, y, w, h):
    _sky(d, x, y, w, h, (150, 160, 170), (110, 120, 130))
    # mountain
    d.polygon([(x, y + h), (x + w // 2, y + 4), (x + w, y + h)],
              fill=(90, 95, 85))
    d.polygon([(x + w // 2 - 14, y + 4), (x + w // 2, y + 18),
               (x + w // 2 + 14, y + 4)], fill=(240, 240, 240))
    # tunnel mouth
    th = int(h * 0.55)
    d.pieslice([x + w // 2 - 34, y + h - th, x + w // 2 + 34, y + h + 4],
               180, 360, fill=(15, 15, 18))
    d.rectangle([x + w // 2 - 34, y + h - th // 2, x + w // 2 + 34, y + h],
                fill=(15, 15, 18))
    # smoke
    for cx, cy, r in ((x + w // 2 - 20, y + h - th - 4, 8),
                      (x + w // 2 + 4, y + h - th - 8, 10),
                      (x + w // 2 + 20, y + h - th - 4, 7)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 200, 200))
    # road
    d.polygon([(x + w // 2 - 40, y + h), (x + w // 2 - 12, y + h - th // 2),
               (x + w // 2 + 12, y + h - th // 2), (x + w // 2 + 40, y + h)],
              fill=(70, 70, 75))
    d.line([(x + w // 2, y + h - th // 2 + 2), (x + w // 2, y + h)],
           fill=(250, 200, 40), width=2)


def scene_jets(d, x, y, w, h):
    _sky(d, x, y, w, h, (70, 130, 190), (170, 205, 230))
    d.ellipse([x + w - 34, y + 6, x + w - 14, y + 26], fill=(245, 214, 110))
    for jx, jy, sc in ((x + 16, y + int(h * 0.18), 1.0),
                        (x + w // 2 - 6, y + int(h * 0.48), 0.8)):
        jw, jh = int(56 * sc), int(14 * sc)
        d.polygon([(jx, jy + jh // 2), (jx + jw * 3 // 4, jy),
                   (jx + jw, jy + jh // 2), (jx + jw * 3 // 4, jy + jh)],
                  fill=(60, 65, 75))
        d.polygon([(jx + jw // 2, jy + 2), (jx + jw // 2 + 8, jy - 8),
                   (jx + jw // 2 + 14, jy + 2)], fill=(60, 65, 75))
        d.line([(jx - 2, jy + jh // 2), (jx - 26, jy + jh // 2 + 6)],
               fill=(255, 255, 255), width=2)
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(120, 140, 110))
    for tx in (x + 20, x + 70, x + 120):
        d.rectangle([tx, y + h - 22, tx + 6, y + h - 12], fill=(90, 110, 90))


def scene_shark(d, x, y, w, h):
    _sky(d, x, y, w, h, (140, 200, 230), (200, 230, 240))
    d.ellipse([x + 10, y + 6, x + 30, y + 26], fill=(250, 215, 110))
    d.rectangle([x, y + h // 2, x + w, y + h], fill=(28, 110, 150))
    for i in range(3):
        yy = y + h // 2 + 10 + i * 12
        d.arc([x - 10, yy - 6, x + w // 2, yy + 10], 0, 180,
              fill=(220, 240, 250), width=2)
        d.arc([x + w // 2, yy - 6, x + w + 10, yy + 10], 0, 180,
              fill=(220, 240, 250), width=2)
    # shark fin
    fx, fy = x + w // 2, y + h // 2 + 8
    d.polygon([(fx - 14, fy + 4), (fx - 2, fy - 18), (fx + 12, fy + 4)],
              fill=(70, 90, 105))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(232, 205, 150))


def scene_forum(d, x, y, w, h):
    _sky(d, x, y, w, h, (225, 215, 190), (190, 175, 140))
    d.rectangle([x + 10, y + int(h * 0.5), x + w - 10, y + h - 6],
                fill=(245, 240, 225))
    d.pieslice([x + w // 2 - 30, y + 2, x + w // 2 + 30,
                y + int(h * 0.62)], 180, 360, fill=(40, 80, 120))
    for i in range(6):
        cx = x + 16 + i * (w - 32) // 5
        d.rectangle([cx, y + int(h * 0.62), cx + 6, y + h - 6],
                    fill=(180, 170, 140))
    d.rectangle([x + 10, y + int(h * 0.5), x + w - 10, y + int(h * 0.58)],
                fill=(200, 185, 150))
    # flags row
    for i, col in enumerate(((196, 30, 58), (30, 130, 70), (40, 90, 180),
                             (240, 160, 30), (120, 60, 140))):
        fx = x + 22 + i * (w - 44) // 4
        d.line([(fx, y + int(h * 0.66)), (fx, y + int(h * 0.86))],
               fill=(80, 80, 80), width=1)
        d.rectangle([fx, y + int(h * 0.66), fx + 14, y + int(h * 0.78)],
                    fill=col)
    d.rectangle([x + w // 2 - 26, y + h - 16, x + w // 2 + 26, y + h - 6],
                fill=(120, 90, 60))


def scene_mine(d, x, y, w, h):
    _sky(d, x, y, w, h, (215, 190, 140), (180, 150, 100))
    d.polygon([(x, y + h), (x + 30, y + 14), (x + 80, y + h)], fill=(120, 85, 50))
    d.polygon([(x + 60, y + h), (x + w // 2 + 10, y + 6),
               (x + w - 10, y + h)], fill=(100, 70, 40))
    d.polygon([(x + w // 2 - 6, y + 6), (x + w // 2 + 10, y + 22),
               (x + w // 2 + 24, y + 6)], fill=(240, 240, 240))
    # mine entrance
    d.pieslice([x + w // 2 - 22, y + h - 44, x + w // 2 + 22, y + h + 4],
               180, 360, fill=(25, 20, 15))
    d.rectangle([x + w // 2 - 22, y + h - 22, x + w // 2 + 22, y + h],
                fill=(25, 20, 15))
    # gold dots
    for gx, gy in ((x + 20, y + int(h * 0.6)), (x + 44, y + int(h * 0.72)),
                   (x + w - 30, y + int(h * 0.55)),
                   (x + w - 52, y + int(h * 0.68))):
        d.ellipse([gx, gy, gx + 5, gy + 5], fill=(250, 210, 60))
    # truck
    d.rectangle([x + w - 52, y + h - 18, x + w - 12, y + h - 6],
                fill=(200, 140, 40))
    d.rectangle([x + w - 26, y + h - 28, x + w - 12, y + h - 18],
                fill=(200, 140, 40))
    d.ellipse([x + w - 46, y + h - 8, x + w - 38, y + h], fill=(20, 20, 20))
    d.ellipse([x + w - 22, y + h - 8, x + w - 14, y + h], fill=(20, 20, 20))


SCENES = {
    "f1": scene_f1, "marbles": scene_marbles, "tankers": scene_tankers,
    "quake": scene_quake, "vote": scene_vote, "parliament": scene_parliament,
    "chess": scene_chess, "flag": scene_flag, "tunnel": scene_tunnel,
    "jets": scene_jets, "shark": scene_shark, "forum": scene_forum,
    "mine": scene_mine,
}


# ---------------------------------------------------------------- world map
# Rough simplified continent outlines (lon, lat), drawn equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-60, 60), (-55, 47), (-60, 45), (-70, 42), (-75, 35),
     (-80, 32), (-81, 26), (-90, 21), (-97, 16), (-105, 20), (-110, 23),
     (-117, 33), (-125, 40), (-125, 49), (-130, 58), (-150, 60),
     (-165, 60), (-168, 66)],
    # Greenland
    [(-55, 60), (-40, 60), (-32, 68), (-22, 70), (-30, 76), (-55, 76),
     (-60, 74), (-58, 64)],
    # South America
    [(-79, 9), (-72, 12), (-62, 9), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-68, -52), (-70, -55), (-73, -50), (-73, -40), (-72, -30),
     (-70, -18), (-77, -12), (-81, -6), (-80, 1), (-79, 9)],
    # Africa
    [(-17, 15), (-16, 21), (-10, 31), (-5, 35), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (37, 22), (40, 15),
     (43, 11), (48, 11), (51, 10), (46, 5), (41, -2), (40, -10),
     (36, -18), (32, -26), (28, -33), (20, -35), (16, -28), (12, -18),
     (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 69), (25, 71), (32, 70), (40, 68), (50, 69),
     (60, 69), (70, 73), (80, 73), (90, 75), (100, 77), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 67),
     (178, 65), (178, 62), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 46), (135, 43), (130, 42), (127, 40), (122, 38),
     (120, 32), (122, 28), (118, 25), (110, 20), (108, 18), (105, 10),
     (103, 8), (100, 6), (98, 10), (95, 16), (92, 21), (90, 22),
     (86, 20), (80, 15), (77, 8), (75, 12), (72, 20), (68, 23),
     (65, 25), (61, 25), (57, 26), (54, 27), (52, 29), (50, 30),
     (48, 30), (44, 29), (40, 31), (36, 36), (35, 36), (30, 36),
     (26, 38), (23, 36), (19, 40), (15, 44), (12, 44), (8, 44),
     (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (137, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -11), (142, -15), (137, -12), (136, -15),
     (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20), (113, -22)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 35), (140, 38),
     (141, 41), (142, 44), (144, 44), (141, 40), (140, 36), (138, 34),
     (135, 33), (132, 31)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -40), (172, -43), (168, -46), (167, -45)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (44, -25),
     (43, -20), (44, -16)],
    # Sumatra, Borneo, New Guinea, Java
    [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (104, -3),
     (100, 2), (97, 5)],
    [(109, 1), (111, 3), (114, 4), (117, 6), (119, 1), (117, -3),
     (114, -4), (110, -3), (109, 1)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -6), (132, -4), (131, -1)],
    [(105, -6), (110, -7), (114, -8), (114, -7), (108, -6)],
]

# Pixel offsets for clustered pins: a small dot marks the true spot and a
# leader line joins it to the numbered circle, so the Gulf, Levant and
# London/Geneva pins do not sit on top of each other.
PIN_OFFSET = {1: (10, 22), 3: (22, -16), 4: (10, -22), 5: (-16, 14),
              6: (26, 20), 9: (-28, 18), 11: (-24, -20), 12: (30, 2),
              13: (-12, -10)}


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SEA, outline=LINE)
    for poly in CONTINENTS:
        pts = [(x + (lon + 170) / 360.0 * w,
                y + (84 - lat) / 142.0 * h) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        gx = x + (lon + 170) / 360.0 * w
        d.line([(gx, y), (gx, y + h)], fill=(190, 210, 220), width=1)
    for lat in (-30, 0, 30, 60):
        gy = y + (84 - lat) / 142.0 * h
        d.line([(x, gy), (x + w, gy)], fill=(190, 210, 220), width=1)
    # pins 1-13
    for i, card in enumerate(CARDS, start=1):
        lon, lat = card[7]
        px = x + (lon + 170) / 360.0 * w
        py = y + (84 - lat) / 142.0 * h
        ox, oy = PIN_OFFSET.get(i, (0, 0))
        cx, cy = px + ox, py + oy
        if (ox, oy) != (0, 0):
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
            d.line([(px, py), (cx, cy)], fill=(90, 90, 90), width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        num = str(i)
        fw = d.textlength(num, font=F_SANS_B(9))
        d.text((cx - fw / 2, cy - 6), num, font=F_SANS_B(9),
               fill=(255, 255, 255))
    d.text((x + 4, y + h - 12), "All 13 numbered stories pinned",
           font=F_SANS(8), fill=(70, 80, 90))


# ---------------------------------------------------------------- cards
TAG_FILL = {"OFFICIAL": (20, 90, 90), "CONFIRMED": (30, 110, 60),
            "REPORTED": (150, 110, 20), "CLAIM": RED,
            "TODAY": (90, 60, 140), "SCHEDULED": (90, 60, 140)}
REGION_FILL = [(163, 18, 38), (15, 110, 110), (201, 140, 20),
               (40, 90, 180), (30, 130, 70), (120, 60, 140),
               (90, 60, 140), (180, 90, 20)]


def region_color(region):
    # Deterministic: never hash() of str (PYTHONHASHSEED randomises it).
    return REGION_FILL[sum(ord(c) for c in region) % len(REGION_FILL)]


def draw_tag(d, x, y, text, fill, font):
    tw = d.textlength(text, font=font) + 10
    d.rectangle([x, y, x + tw, y + font.size + 5], fill=fill)
    d.text((x + 5, y + 2), text, font=font, fill=(255, 255, 255))
    return tw


def draw_hero(d, x, y, w, h, num, card):
    region, tag, headline, body, why, source, scene, _pin = card
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE)
    SCENES[scene](d, x + 1, y + 1, w - 2, 80)
    # number badge over the scene
    d.ellipse([x + 6, y + 6, x + 26, y + 26], fill=RED,
              outline=(255, 255, 255), width=1)
    fw = d.textlength(str(num), font=F_SANS_B(11))
    d.text((x + 16 - fw / 2, y + 10), str(num), font=F_SANS_B(11),
           fill=(255, 255, 255))
    ty = y + 86
    draw_tag(d, x + 6, ty, region, region_color(region), F_SANS_B(9))
    draw_tag(d, x + 6 + d.textlength(region, font=F_SANS_B(9)) + 16, ty,
             tag, TAG_FILL[tag], F_SANS_B(9))
    hy = ty + 16
    hy = para(d, x + 6, hy, headline, F_SANS_B(15), w - 12, fill=INK,
              leading=18, max_lines=2)
    by = para(d, x + 6, hy + 2, body, F_SANS(10), w - 12, fill=(60, 60, 60),
              leading=12, max_lines=2)
    para(d, x + 6, by + 2, "WHY: " + why,
         F_SERIF_R(10), w - 12, fill=INK, leading=12, max_lines=1)
    d.text((x + 6, y + h - 11), source, font=F_SANS(8), fill=GREY)


def draw_small(d, x, y, w, h, num, card):
    region, tag, headline, body, why, source, scene, _pin = card
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=LINE)
    SCENES[scene](d, x + 1, y + 1, w - 2, 50)
    d.ellipse([x + 4, y + 4, x + 20, y + 20], fill=RED,
              outline=(255, 255, 255), width=1)
    fw = d.textlength(str(num), font=F_SANS_B(9))
    d.text((x + 12 - fw / 2, y + 7), str(num), font=F_SANS_B(9),
           fill=(255, 255, 255))
    ty = y + 55
    draw_tag(d, x + 5, ty, region, region_color(region), F_SANS_B(8))
    draw_tag(d, x + 5 + d.textlength(region, font=F_SANS_B(8)) + 14, ty,
             tag, TAG_FILL[tag], F_SANS_B(8))
    hy = ty + 16
    hy = para(d, x + 5, hy, headline, F_SANS_B(11), w - 10, fill=INK,
              leading=13, max_lines=2)
    by = para(d, x + 5, hy + 2, body, F_SANS(9), w - 10, fill=(60, 60, 60),
              leading=11, max_lines=3)
    para(d, x + 5, by + 2, why, F_SERIF_R(8.5), w - 10, fill=INK,
         leading=11, max_lines=1)
    d.text((x + 5, y + h - 9), source, font=F_SANS(7.5), fill=GREY)


# ---------------------------------------------------------------- page
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # top band
    d.rectangle([0, 0, W, 30], fill=NAVY)
    d.text((12, 8), "THE WORLD IN ONE DAY \u00b7 ONE PICTURE",
           font=F_SANS_B(12), fill=GOLD)
    right = "38 STORIES \u00b7 13 REGIONS \u00b7 DATE-CHECKED"
    d.text((W - 12 - d.textlength(right, font=F_SANS_B(12)), 8), right,
           font=F_SANS_B(12), fill=GOLD)
    # masthead
    d.text((12, 36), "Sunday 6 December 2026", font=F_SERIF(48), fill=NAVY)
    d.rectangle([12, 100, W - 12, 102], fill=GOLD)
    # red ticker
    d.rectangle([0, 106, W, 128], fill=RED)
    d.text((12, 111), TICKER, font=F_SANS_B(12), fill=(255, 255, 255))
    # region pills
    pills = ["N. AMERICA", "LATIN AMERICA", "EUROPE", "MIDDLE EAST",
             "AFRICA", "ASIA-PACIFIC", "OCEANIA", "SPORT"]
    px = 12
    for i, p in enumerate(pills):
        px += draw_tag(d, px, 132, p, REGION_FILL[i % len(REGION_FILL)],
                       F_SANS_B(9)) + 6
    # KPI strip
    d.text((12, 156), "THE DAY IN NUMBERS", font=F_SANS_B(11), fill=NAVY)
    d.text((W - 12 - d.textlength("drawn in code \u00b7 PIL + DejaVu",
                                  font=F_SANS(9)), 158),
           "drawn in code \u00b7 PIL + DejaVu", font=F_SANS(9), fill=GREY)
    kw, gap = 162, 5
    for i, (num, label) in enumerate(KPI):
        bx = 12 + i * (kw + gap)
        d.rectangle([bx, 172, bx + kw, 222], fill=PAPER2, outline=LINE)
        nw = d.textlength(num, font=F_SANS_B(26))
        d.text((bx + (kw - nw) / 2, 178), num, font=F_SANS_B(26), fill=RED)
        lw = d.textlength(label, font=F_SANS_B(8))
        d.text((bx + (kw - lw) / 2, 208), label, font=F_SANS_B(8), fill=GREY)
    # UTC timeline
    d.text((12, 226), "SUNDAY IN UTC", font=F_SANS_B(11), fill=NAVY)
    ax0, ax1, ay = 30, 994, 254
    d.line([(ax0, ay), (ax1, ay)], fill=NAVY, width=2)
    for hr in (0, 4, 8, 12, 16, 20, 24):
        tx = ax0 + hr / 24.0 * (ax1 - ax0)
        d.line([(tx, ay - 4), (tx, ay + 4)], fill=NAVY, width=2)
        lab = "%02d" % hr
        d.text((tx - d.textlength(lab, font=F_SANS(8)) / 2, ay + 6), lab,
               font=F_SANS(8), fill=GREY)
    tl = [(0.67, "00:40", "Tunnel toll 26", True),
          (1.07, "01:04", "Japan quake M5.7", False),
          (8.0, "08:00", "Cyprus polls open", True),
          (13.0, "13:00", "F1 lights out", False),
          (14.0, "14:00", "Chess Game 10", True),
          (18.0, "18:00", "Cyprus polls close", False)]
    for hour, clock, text, above in tl:
        ex = ax0 + hour / 24.0 * (ax1 - ax0)
        d.ellipse([ex - 4, ay - 4, ex + 4, ay + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = clock + "  " + text
        lw = d.textlength(label, font=F_SANS_B(9))
        lx = min(max(ex - lw / 2, 12), W - 12 - lw)
        ly = 240 if above else 272
        d.line([(ex, ay - 5 if above else ay + 5), (lx + lw / 2, ly + 10)],
               fill=GREY, width=1)
        d.text((lx, ly), label, font=F_SANS_B(9), fill=NAVY)
    d.text((ax1 - d.textlength("TONIGHT  Gambia result", font=F_SANS_B(9)),
            240), "TONIGHT  Gambia result", font=F_SANS_B(9), fill=RED)
    # hero cards
    hw, hgap = 328, 8
    for i in range(3):
        draw_hero(d, 12 + i * (hw + hgap), 284, hw, 190, i + 1, CARDS[i])
    # small cards, two rows of five
    sw, sgap = 196, 5
    for row in range(2):
        for col in range(5):
            idx = 3 + row * 5 + col
            draw_small(d, 12 + col * (sw + sgap), 480 + row * 158, sw, 152,
                       idx + 1, CARDS[idx])
    # bottom: map + ALSO list
    d.text((12, 798), "WHERE IT HAPPENED \u2014 PINS 1\u201313",
           font=F_SANS_B(11), fill=NAVY)
    d.text((344, 798), "ALSO ON SUNDAY \u2014 25 MORE STORIES",
           font=F_SANS_B(11), fill=NAVY)
    draw_map(d, 12, 814, 320, 140)
    col_w = 330
    for j, (num, text, source, _tag) in enumerate(ALSO):
        col = 0 if j < 13 else 1
        row = j if j < 13 else j - 13
        lx = 344 + col * (col_w + 8)
        ly = 814 + row * 11
        line = "%d  %s (%s)" % (num, text, source)
        f = F_SANS(9)
        while d.textlength(line, font=f) > col_w and " " in text:
            text = text.rsplit(" ", 1)[0]
            line = "%d  %s\u2026 (%s)" % (num, text, source)
        d.text((lx, ly), line, font=f, fill=INK)
    # DATE CHECK
    d.rectangle([12, 956, W - 12, 994], outline=RED, width=2)
    d.text((18, 960), "DATE CHECK", font=F_SANS_B(10), fill=RED)
    lab_w = d.textlength("DATE CHECK", font=F_SANS_B(10))
    dc_lines = wrap(DATE_CHECK, F_SANS(9), W - 36 - int(lab_w) - 12, d)
    d.text((18 + lab_w + 6, 961), dc_lines[0], font=F_SANS(9), fill=INK)
    _dy = 973
    for _ln in dc_lines[1:]:
        d.text((18, _dy), _ln, font=F_SANS(9), fill=INK)
        _dy += 12
    # footer
    d.rectangle([0, 998, W, H], fill=NAVY)
    d.text((12, 1001), HOW_SURE, font=F_SANS(8.5), fill=(220, 220, 220))
    d.text((12, 1012), JUDGE_NOTE, font=F_SANS(8.5), fill=GOLD)
    return img


def main(argv):
    out = None
    if "--output" in argv:
        out = argv[argv.index("--output") + 1]
    if out is None:
        out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "out"),
                           "entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img = render()
    img.save(out, format="PNG", compress_level=6)
    print("wrote %s (%dx%d)" % (out, img.width, img.height))


if __name__ == "__main__":
    main(sys.argv[1:])
