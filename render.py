#!/usr/bin/env python3
"""Deterministic offline renderer for the 27 November 2026 world-news page."""
from functools import lru_cache
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "render-data.json").read_text(encoding="utf-8"))
STORIES = DATA["stories"]
BY_ID = {story["id"]: story for story in STORIES}
SCALE = 2
W = H = 1024
PAPER = "#F4EEDF"
NAVY = "#142B3A"
MUTED = "#5C686A"
RED = "#AE4638"
TEAL = "#167978"
GOLD = "#C39743"
PALE = "#E7DFCE"
WHITE = "#FBF7EC"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
FONT_FILES = {
    "sans": FONT_DIR / "DejaVuSans.ttf",
    "bold": FONT_DIR / "DejaVuSans-Bold.ttf",
    "serif": FONT_DIR / "DejaVuSerif-Bold.ttf",
}

assert len(STORIES) == 40
assert [s["id"] for s in STORIES] == list(range(1, 41))
assert sum(bool(s["main"]) for s in STORIES) == 13
assert len({s["region"] for s in STORIES}) == 11
assert len({s["field"] for s in STORIES}) == 25
assert len({s["url"] for s in STORIES}) == 40
assert all(s["evidence"] for s in STORIES)


@lru_cache(maxsize=None)
def get_font(kind, pixels):
    return ImageFont.truetype(str(FONT_FILES[kind]), pixels)


class Canvas:
    def __init__(self):
        self.image = Image.new("RGB", (W * SCALE, H * SCALE), PAPER)
        self.draw = ImageDraw.Draw(self.image)

    @staticmethod
    def q(value):
        return int(round(value * SCALE))

    def box(self, values):
        return tuple(self.q(v) for v in values)

    def rect(self, xy, fill=None, outline=None, width=1, radius=0):
        if radius:
            self.draw.rounded_rectangle(self.box(xy), radius=self.q(radius),
                                        fill=fill, outline=outline, width=self.q(width))
        else:
            self.draw.rectangle(self.box(xy), fill=fill, outline=outline,
                                width=self.q(width))

    def line(self, points, fill=NAVY, width=1):
        self.draw.line([(self.q(x), self.q(y)) for x, y in points],
                       fill=fill, width=max(1, self.q(width)), joint="curve")

    def polygon(self, points, fill):
        self.draw.polygon([(self.q(x), self.q(y)) for x, y in points], fill=fill)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        self.draw.ellipse(self.box(xy), fill=fill, outline=outline, width=self.q(width))

    def text(self, x, y, value, size=12, fill=NAVY, kind="sans", right=False):
        self.draw.text((self.q(x), self.q(y)), value, font=get_font(kind, self.q(size)),
                       fill=fill, anchor="rt" if right else "lt")

    def width(self, value, size, kind="sans"):
        return self.draw.textlength(value, font=get_font(kind, self.q(size))) / SCALE

    def wrap(self, value, size, max_width, kind="sans"):
        lines, current = [], ""
        for word in value.split():
            trial = word if not current else current + " " + word
            if self.width(trial, size, kind) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def wrapped(self, x, y, value, size, max_width, kind="sans", fill=NAVY,
                max_lines=3, leading=1.17, min_size=8):
        chosen = size
        while chosen > min_size:
            lines = self.wrap(value, chosen, max_width, kind)
            if len(lines) <= max_lines:
                break
            chosen -= 0.25
        lines = self.wrap(value, chosen, max_width, kind)
        assert len(lines) <= max_lines, (value, lines)
        for i, line in enumerate(lines):
            self.text(x, y + i * chosen * leading, line, chosen, fill, kind)
        return y + len(lines) * chosen * leading

    def fitted(self, x, y, value, size, max_width, kind="sans", fill=NAVY,
               min_size=7, right=False):
        chosen = size
        while chosen > min_size and self.width(value, chosen, kind) > max_width:
            chosen -= 0.25
        assert self.width(value, chosen, kind) <= max_width, value
        self.text(x, y, value, chosen, fill, kind, right)


def status_color(status):
    return {
        "OFFICIAL": TEAL,
        "CONFIRMED": TEAL,
        "REPORTED": GOLD,
        "ON RECORD": NAVY,
        "CLAIM": RED,
    }[status]


def tag(c, story, x, y, max_width):
    label = f'{story["place"]} / {story["field"]}'.upper()
    c.fitted(x, y, label, 8.2, max_width - 76, "bold", MUTED, 6.7)
    c.fitted(x + max_width, y, story["status"], 7.5, 72, "bold",
             status_color(story["status"]), 6.2, right=True)


def source_line(c, story, x, y, max_width):
    c.fitted(x, y, f'SOURCE  {story["source"]}', 7.7, max_width, "sans", MUTED, 6.4)


# --- original vector illustrations ---
import math


def ship_scene(c, x, y, w, h):
    c.rect((x, y, x + w, y + h), fill="#DCE6DF", radius=5)
    for i in range(5):
        yy = y + h - 19 + i * 4
        c.line([(x + 8 + i * 9, yy), (x + 54 + i * 9, yy),
                (x + 67 + i * 9, yy - 3), (x + 105 + i * 9, yy - 3)], TEAL, 1.4)
    c.polygon([(x + 27, y + 62), (x + w - 24, y + 62),
               (x + w - 47, y + 89), (x + 52, y + 89)], NAVY)
    c.rect((x + 43, y + 50, x + w - 48, y + 63), fill=WHITE)
    c.rect((x + 68, y + 29, x + 129, y + 51), fill=WHITE)
    c.rect((x + 79, y + 20, x + 119, y + 30), fill=WHITE)
    c.rect((x + 92, y + 9, x + 104, y + 21), fill=RED)
    c.line([(x + 111, y + 21), (x + 111, y + 3), (x + 145, y + 14)], NAVY, 1.5)
    c.polygon([(x + 112, y + 3), (x + 134, y + 8), (x + 112, y + 12)], GOLD)
    for xx in (x + 78, x + 91, x + 104, x + 117):
        c.rect((xx, y + 36, xx + 7, y + 42), fill=TEAL)
    for row in range(2):
        for col in range(5):
            color = RED if (row + col) % 3 == 0 else GOLD if col % 2 else TEAL
            c.rect((x + 148 + col * 22, y + 34 + row * 14,
                    x + 168 + col * 22, y + 46 + row * 14), fill=color)
    c.text(x + 74, y + 70, "PACIFIC ARCHER", 7.2, WHITE, "bold")
    c.text(x + 10, y + h - 12, "ORIGINAL VECTOR SCENE / NOT A PHOTO", 6.6, MUTED, "sans")


def market_scene(c, x, y, w, h):
    c.line([(x, y + h), (x + w, y + h)], MUTED, 0.8)
    for i, height in enumerate((9, 14, 12, 22, 29, 39)):
        c.rect((x + 4 + i * 18, y + h - height, x + 14 + i * 18, y + h), fill=TEAL)
    c.line([(x + 3, y + 34), (x + 23, y + 29), (x + 42, y + 31),
            (x + 61, y + 18), (x + 81, y + 12), (x + 103, y + 2)], RED, 1.8)
    c.polygon([(x + 103, y + 2), (x + 95, y + 4), (x + 101, y + 10)], RED)


def parliament_scene(c, x, y, w, h, full=False):
    if full:
        seats = []
        for row, count in enumerate((18, 22, 28, 30, 32)):
            radius = 17 + row * 6.5
            for i in range(count):
                angle = math.pi + (i + 0.5) * math.pi / count
                xx = x + w / 2 + math.cos(angle) * radius
                yy = y + h - 2 + math.sin(angle) * radius * 0.52
                seats.append(((i + 0.5) / count, xx, yy))
        assert len(seats) == 130
        seats.sort(key=lambda seat: (seat[0], seat[2]))
        for rank, (_, xx, yy) in enumerate(seats):
            color = GOLD if rank < 65 else RED if rank < 72 else TEAL
            dot = 1.9 if color == RED else 1.05
            c.ellipse((xx - dot, yy - dot, xx + dot, yy + dot), fill=color)
        c.line([(x + 4, y + h), (x + w - 4, y + h)], NAVY, 1.2)
        return
    for row, count in enumerate((8, 10, 12)):
        radius = 20 + row * 12
        for i in range(count):
            angle = math.pi + (i + 0.5) * math.pi / count
            xx = x + w / 2 + math.cos(angle) * radius
            yy = y + h - 2 + math.sin(angle) * radius * 0.65
            color = GOLD if i < count // 2 else TEAL
            c.ellipse((xx - 2.2, yy - 2.2, xx + 2.2, yy + 2.2), fill=color)
    c.line([(x + 4, y + h), (x + w - 4, y + h)], NAVY, 1.2)


def draw_icon(c, key, x, y, color=NAVY):
    if key == "ukraine":
        c.line([(x + 3, y + 6), (x + 25, y + 18)], color, 1.7)
        c.line([(x + 3, y + 18), (x + 25, y + 6)], color, 1.7)
        c.rect((x + 11, y + 9, x + 17, y + 15), fill=color)
        for xx, yy in ((2, 4), (24, 4), (2, 18), (24, 18)):
            c.ellipse((x + xx - 2, y + yy - 2, x + xx + 4, y + yy + 4), outline=color, width=1)
    elif key == "hunger":
        c.polygon([(x + 3, y + 10), (x + 25, y + 10), (x + 21, y + 23), (x + 7, y + 23)], GOLD)
        c.line([(x + 2, y + 10), (x + 26, y + 10)], color, 1.5)
        c.line([(x + 8, y + 7), (x + 10, y + 2)], RED, 1.4)
        c.line([(x + 16, y + 7), (x + 19, y + 2)], RED, 1.4)
    elif key == "kenya":
        c.line([(x + 14, y + 2), (x + 14, y + 24)], color, 1.6)
        c.line([(x + 4, y + 7), (x + 24, y + 7)], color, 1.6)
        c.line([(x + 7, y + 7), (x + 3, y + 17), (x + 11, y + 17), (x + 7, y + 7)], GOLD, 1.3)
        c.line([(x + 21, y + 7), (x + 17, y + 17), (x + 25, y + 17), (x + 21, y + 7)], GOLD, 1.3)
    elif key == "canada":
        c.polygon([(x + 2, y + 8), (x + 14, y + 2), (x + 26, y + 8)], RED)
        for xx in (5, 11, 17, 23):
            c.line([(x + xx, y + 10), (x + xx, y + 21)], color, 1.6)
        c.line([(x + 2, y + 23), (x + 26, y + 23)], color, 2)
    elif key == "germany":
        c.rect((x + 5, y + 2, x + 23, y + 25), outline=color, width=1)
        c.text(x + 9, y + 5, "€", 15, RED, "bold")
        c.line([(x + 9, y + 22), (x + 20, y + 22)], color, 1)
    elif key == "india":
        parliament_scene(c, x + 1, y + 1, 27, 23)
    elif key == "dwp":
        c.ellipse((x + 2, y + 8, x + 17, y + 20), fill=TEAL)
        c.ellipse((x + 10, y + 3, x + 25, y + 20), fill=TEAL)
        c.line([(x + 3, y + 24), (x + 25, y + 1)], RED, 2)
    elif key == "gaza":
        c.rect((x + 10, y + 2, x + 18, y + 26), fill=RED)
        c.rect((x + 2, y + 10, x + 26, y + 18), fill=RED)
    elif key == "miners":
        c.polygon([(x + 1, y + 23), (x + 10, y + 5), (x + 16, y + 14),
                   (x + 21, y + 7), (x + 28, y + 23)], GOLD)
        c.ellipse((x + 9, y + 15, x + 20, y + 26), fill=NAVY)
    elif key == "malinin":
        c.line([(x + 3, y + 17), (x + 20, y + 17), (x + 25, y + 12)], color, 2)
        c.line([(x + 7, y + 21), (x + 23, y + 21)], TEAL, 1.4)
        c.line([(x + 15, y + 2), (x + 17, y + 7), (x + 23, y + 7),
                (x + 18, y + 10), (x + 20, y + 15), (x + 15, y + 12),
                (x + 10, y + 15), (x + 12, y + 10), (x + 7, y + 7),
                (x + 13, y + 7), (x + 15, y + 2)], GOLD, 1.2)
    else:
        c.ellipse((x + 3, y + 3, x + 25, y + 25), outline=color, width=1)


# --- page sections ---
def masthead(c):
    c.text(36, 18, "WORLD DESK  /  ONE DAY  /  40 REPORTS  /  11 REGIONS  /  25 FIELDS",
           9.2, MUTED, "bold")
    c.text(36, 46, "FRIDAY", 27, NAVY, "bold")
    c.text(183, 35, "27", 57, RED, "serif")
    c.text(278, 49, "NOVEMBER 2026", 31, NAVY, "serif")
    c.text(790, 39, "WORLD", 24, NAVY, "serif")
    c.text(790, 69, "NEWS / 27", 15, TEAL, "bold")
    c.text(988, 22, "N° 001", 8.5, MUTED, "bold", right=True)
    cutoff = DATA["research_cutoff_utc"]
    c.text(36, 98, f"RESEARCH CUTOFF  {cutoff} (fixed)  •  EVENTS OR FIRST REPORTS ON FRIDAY, ANY TIMEZONE",
           8.4, MUTED, "sans")
    c.line([(36, 115), (988, 115)], NAVY, 2)
    c.line([(36, 119), (988, 119)], GOLD, 0.8)


def leads(c):
    pacific, china, nz = BY_ID[1], BY_ID[2], BY_ID[3]
    c.rect((36, 128, 604, 390), fill=WHITE, outline=PALE, width=1, radius=5)
    c.rect((36, 128, 41, 390), fill=RED)
    tag(c, pacific, 50, 139, 540)
    c.wrapped(50, 160, "US says it disabled the Pacific Archer", 30, 530,
              "serif", NAVY, max_lines=2, leading=1.12, min_size=27)
    c.text(50, 230, "STRIKE THURSDAY  •  ANNOUNCED FRIDAY", 10.7, RED, "bold")
    ship_scene(c, 50, 252, 290, 93)
    c.text(357, 254, "PROPULSION", 10.2, MUTED, "bold")
    c.text(357, 269, "DISABLED", 21, RED, "bold")
    c.wrapped(357, 298, "CENTCOM: crew unharmed after the ship left Bandar Abbas.",
              10.7, 222, "sans", NAVY, max_lines=3, leading=1.2, min_size=9.5)
    c.text(357, 337, "GULF OF OMAN", 8, TEAL, "bold")
    source_line(c, pacific, 50, 373, 540)

    c.rect((616, 128, 988, 255), fill=WHITE, outline=PALE, width=1, radius=5)
    c.rect((616, 128, 988, 132), fill=TEAL)
    tag(c, china, 628, 138, 348)
    c.wrapped(628, 157, "CSI 300 jumps 4.17% as Beijing backs markets", 20.5, 336,
              "serif", NAVY, max_lines=2, leading=1.12, min_size=18.5)
    c.wrapped(628, 205,
              "State Council urges state funds, dividends and buybacks; strongest since Oct. 2024.",
              8.9, 196, "sans", NAVY, max_lines=3, leading=1.17, min_size=8)
    market_scene(c, 842, 194, 122, 38)
    source_line(c, china, 628, 241, 348)

    c.rect((616, 263, 988, 390), fill=WHITE, outline=PALE, width=1, radius=5)
    c.rect((616, 263, 988, 267), fill=GOLD)
    tag(c, nz, 628, 273, 348)
    c.wrapped(628, 292, "Luxon coalition one seat short", 20.5, 210,
              "serif", NAVY, max_lines=2, leading=1.12, min_size=18)
    c.text(850, 292, "65/130", 25, RED, "serif")
    c.text(852, 321, "65 COALITION • 130 TOTAL", 6.5, MUTED, "bold")
    c.wrapped(628, 341, "Final vote: Opportunity Party’s seven MPs become pivotal.",
              9.2, 207, "sans", NAVY, max_lines=2, leading=1.15, min_size=8.4)
    parliament_scene(c, 850, 333, 112, 28, full=True)
    c.text(850, 363, "7 RED = OPPORTUNITY", 6.4, RED, "bold")
    source_line(c, nz, 628, 376, 348)


# --- secondary cards and index ---
CARD_COPY = {
    4: ("Russia launches 155 drones", "110 downed or suppressed; six oblasts lose power. Six killed, 25 hurt."),
    5: ("UN: 16 hunger hotspots", "Dec–May outlook: worse hunger ahead; Sudan, South Sudan and Yemen of highest concern."),
    6: ("Mackenzie guilty over 123 deaths", "High Court: manslaughter; acquitted on 115 other counts."),
    7: ("Canada court upholds most of Bill 21", "Religious-symbol limits stay; democratic-rights scrutiny remains."),
    8: ("Bundestag passes €556bn budget", "Vote 317–260; new borrowing planned at €210.4bn."),
    9: ("India backs 50% more seats", "Cabinet clears Lok Sabha expansion bill; passage still needs two-thirds."),
    10: ("Cyber incident halts UK benefits", "Universal Credit + PIP services hit; payments continue."),
    11: ("MSF: Gaza clinic strike kills two", "The victims were staff watchmen; MSF describes a direct hit."),
}


def secondary_cards(c):
    c.text(36, 403, "8 SECONDARY REPORTS  /  04—11", 10, NAVY, "bold")
    c.text(988, 403, "IDS 12—40 CONTINUE IN THE WORLD INDEX", 7.8, MUTED, "sans", right=True)
    for offset, story_id in enumerate(range(4, 12)):
        story = BY_ID[story_id]
        col, row = offset % 4, offset // 4
        x, y, w, h = 36 + col * 242, 420 + row * 128, 226, 120
        c.rect((x, y, x + w, y + h), fill=WHITE, outline=PALE, width=1, radius=4)
        c.rect((x, y, x + w, y + 3), fill=status_color(story["status"]))
        label = f'{story["place"]} / {story["field"]}'.upper()
        c.fitted(x + 8, y + 8, label, 7.5, w - 16, "bold", MUTED, 6.1)
        c.text(x + 8, y + 19, story["status"], 7.1, status_color(story["status"]), "bold")
        draw_icon(c, story["key"], x + w - 37, y + 20)
        title, body = CARD_COPY[story_id]
        c.wrapped(x + 8, y + 32, title, 16, w - 48, "bold", NAVY,
                  max_lines=2, leading=1.12, min_size=14)
        c.wrapped(x + 8, y + 73, body, 9, w - 16, "sans", NAVY,
                  max_lines=2, leading=1.16, min_size=8)
        source_line(c, story, x + 8, y + 108, w - 16)


INDEX_TITLES = {
    12: "Search ends for 14 Pongkor miners",
    13: "Malinin sets 114.81 world record",
    14: "Putin commissions nuclear submarine Perm",
    15: "S&P +1.6%; Nasdaq +2.3% in short session",
    16: "France revises Q3 GDP down to −0.2%",
    17: "US online spending hits $9.7bn by 6:30pm",
    18: "Brazil jobless rate ties record-low 5.1%",
    19: "China industrial profits grow 20.1% in Oct.",
    20: "Norse Atlantic unit files for bankruptcy",
    21: "OpenAI countersues Apple over trade secrets",
    22: "Hackers breach US Air Force Cloud One",
    23: "Iran CLAIM: tanker hit mine in Hormuz",
    24: "Kuwait summons Iran envoy over Thursday strike",
    25: "Kyiv offers Black Sea grain-shipping truce",
    26: "Pakistan, Saudi Arabia, Türkiye hold defence talks",
    27: "Rights group: 14 killed in RSF attacks",
    28: "Niger: Thursday raid killed 13 soldiers",
    29: "Students pick Saičić for 27 Dec vote",
    30: "Lebanon seeks UN peacekeepers into 2027",
    31: "Seoul returns six rescued fishermen north",
    32: "Spain inflation slows to 4.1% in November",
    33: "20 injured in Narayanganj brick-kiln clash",
    34: "Rocks suggest eruption 6,500m under sea",
    35: "North Melbourne seals first AFLW three-peat",
    36: "Gukesh–Sindarov Game 3 drawn; 1.5–1.5",
    37: "Marquez says he’ll retire after 2026 season",
    38: "Tokyo core inflation accelerates to 2.9%",
    39: "El Niño floods kill 34 in Ecuador; Piura swamped",
    40: "Albanese held second night at San José airport",
}


REGION_CODES = {
    "Africa": "AFR",
    "East Asia": "E-AS",
    "Eastern Europe": "E-EU",
    "Europe": "EU",
    "Global": "GLB",
    "Latin America": "L-AM",
    "Middle East": "M-E",
    "North America": "N-AM",
    "Oceania": "OCE",
    "South Asia": "S-AS",
    "Southeast Asia": "SE-AS",
}


def story_index(c):
    c.text(36, 681, "WORLD INDEX  /  12—40", 10, NAVY, "bold")
    c.text(988, 681, "40 TOTAL = 3 LEADS + 8 SECONDARY + 29 INDEX", 7.8, MUTED, "bold", right=True)
    c.line([(36, 696), (988, 696)], NAVY, 1)
    c.line([(500, 704), (500, 950)], PALE, 1)
    for story_id in range(12, 41):
        story = BY_ID[story_id]
        col = 0 if story_id <= 26 else 1
        row = story_id - 12 if col == 0 else story_id - 27
        x, y = 36 + col * 482, 704 + row * 16.4
        color = RED if story["status"] == "CLAIM" else NAVY
        c.text(x, y + 1, f"{story_id:02d}", 10.2, GOLD, "serif")
        c.fitted(x + 24, y + 3.4, REGION_CODES[story["region"]], 6.9, 34,
                 "bold", MUTED, 5.8)
        c.fitted(x + 62, y + 1.4, INDEX_TITLES[story_id], 11, 400,
                 "bold", color, 9.4)
        if (col == 0 and row < 14) or (col == 1 and row < 13):
            c.line([(x, y + 15.9), (x + 462, y + 15.9)], PALE, 0.5)


# --- checks, legend, and output ---
def footer(c):
    c.rect((28, 956, 996, 1010), fill="#EAE2D1", radius=4)
    c.line([(648, 963), (648, 1003)], "#C9BEA7", 1)
    c.text(36, 963, "DATE CHECK", 8.8, RED, "bold")
    c.fitted(36, 977,
             "Included: happened or first reported Fri 27 Nov 2026, any timezone; earlier reports + future events excluded.",
             8, 596, "sans", NAVY, 7.2)
    c.fitted(36, 991,
             "Thursday events dated; Serbia vote + India bill pending • Original vectors, not photos.",
             8, 596, "sans", NAVY, 7.2)
    c.text(666, 963, "HOW SURE", 8.8, NAVY, "bold")
    c.fitted(666, 977, "OFFICIAL authority • CONFIRMED result • REPORTED attributed",
             7.2, 314, "sans", NAVY, 6.6)
    c.fitted(666, 991, "ON RECORD named actor • CLAIM one-sided / unverified",
             7.2, 314, "sans", NAVY, 6.6)


def main():
    assert set(CARD_COPY) == set(range(4, 12))
    assert set(INDEX_TITLES) == set(range(12, 41))
    assert set(REGION_CODES) == {story["region"] for story in STORIES}
    assert set(range(1, 4)) | set(CARD_COPY) | set(INDEX_TITLES) == set(BY_ID)
    c = Canvas()
    masthead(c)
    leads(c)
    secondary_cards(c)
    story_index(c)
    footer(c)
    output = c.image.resize((W, H), Image.Resampling.LANCZOS)
    target = ROOT / "entry.png"
    output.save(target, format="PNG", optimize=True)
    target.chmod(0o644)
    with Image.open(target) as check:
        assert check.format == "PNG" and check.size == (1024, 1024)
        check.verify()
    size = target.stat().st_size
    assert size <= 1024 * 1024, size
    print(f"wrote {target} | 1024x1024 | {size} bytes")
    print("reconciled: 40 stories | 3 leads + 8 secondary + 29 index | 11 regions | 25 fields")


if __name__ == "__main__":
    main()
