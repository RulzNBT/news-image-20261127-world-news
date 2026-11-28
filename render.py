#!/usr/bin/env python3
"""Deterministic offline renderer for the 27 November 2026 world-news page."""
from functools import lru_cache
from io import BytesIO
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "render-data.json").read_text(encoding="utf-8"))
STORIES = DATA["stories"]
BY_ID = {story["id"]: story for story in STORIES}
SCALE = 2
W = H = 1024
CAP = 1024 * 1024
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
DISPLAY_IDS = (1, 2, 3, 4, 5, 7)
ASSETS = {
    1: "pacific-archer.png",
    2: "china-markets.png",
    3: "nz-parliament.png",
    4: "russia-drones.png",
    5: "un-hunger.png",
    7: "canada-court.png",
}
COPY = {
    1: ("US says it disabled the Pacific Archer",
        "Thursday strike, announced Friday; CENTCOM says crew unharmed."),
    2: ("CSI 300 jumps 4.17% as Beijing acts",
        "State Council urges state funds, dividends and buybacks."),
    3: ("Luxon coalition ends one seat short",
        "Final count: 65/130; Opportunity’s seven MPs pivotal."),
    4: ("Russia launches 155 drones",
        "110 downed or suppressed; six oblasts lose power."),
    5: ("UN: 16 hunger hotspots set to worsen",
        "Dec–May outlook warns of worsening hunger in fragile regions."),
    7: ("Canada court upholds most of Bill 21",
        "Religious-symbol limits stay; democratic-rights scrutiny remains."),
}

assert len(STORIES) == 40
assert [s["id"] for s in STORIES] == list(range(1, 41))
assert len({s["region"] for s in STORIES}) == 11
assert len({s["field"] for s in STORIES}) == 25
assert len({s["url"] for s in STORIES}) == 40
assert all(s["evidence"] for s in STORIES)
assert len(DISPLAY_IDS) == len(set(DISPLAY_IDS)) == 6
assert set(COPY) == set(ASSETS) == set(DISPLAY_IDS)
DISPLAYED = [BY_ID[i] for i in DISPLAY_IDS]
assert len({s["region"] for s in DISPLAYED}) == 6
assert len({s["field"] for s in DISPLAYED}) == 5


@lru_cache(maxsize=None)
def font(kind, pixels):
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
        self.draw.rounded_rectangle(self.box(xy), radius=self.q(radius),
                                    fill=fill, outline=outline, width=self.q(width))

    def line(self, points, fill=NAVY, width=1):
        self.draw.line([(self.q(x), self.q(y)) for x, y in points],
                       fill=fill, width=max(1, self.q(width)))

    def text(self, x, y, value, size=12, fill=NAVY, kind="sans", right=False):
        self.draw.text((self.q(x), self.q(y)), value,
                       font=font(kind, self.q(size)), fill=fill,
                       anchor="rt" if right else "lt")

    def width(self, value, size, kind="sans"):
        return self.draw.textlength(value, font=font(kind, self.q(size))) / SCALE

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
                max_lines=2, leading=1.12, min_size=8):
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

    def fitted(self, x, y, value, size, max_width, kind="sans", fill=NAVY,
               min_size=7, right=False):
        chosen = size
        while chosen > min_size and self.width(value, chosen, kind) > max_width:
            chosen -= 0.25
        assert self.width(value, chosen, kind) <= max_width, value
        self.text(x, y, value, chosen, fill, kind, right)


def status_color(status):
    return {"OFFICIAL": TEAL, "CONFIRMED": TEAL, "REPORTED": GOLD,
            "ON RECORD": NAVY, "CLAIM": RED}[status]


def masthead(c):
    c.text(36, 18, "WORLD DESK  /  ONE DAY  /  6 ESSENTIAL REPORTS  /  6 REGIONS  /  5 FIELDS",
           9.2, MUTED, "bold")
    c.text(36, 46, "FRIDAY", 27, NAVY, "bold")
    c.text(183, 35, "27", 57, RED, "serif")
    c.text(278, 49, "NOVEMBER 2026", 31, NAVY, "serif")
    c.text(790, 39, "WORLD", 24, NAVY, "serif")
    c.text(790, 69, "NEWS / 27", 15, TEAL, "bold")
    c.text(988, 22, "N° 001", 8.5, MUTED, "bold", right=True)
    cutoff = DATA["research_cutoff_utc"]
    c.text(36, 98, f"RESEARCH CUTOFF  {cutoff} (fixed)  •  EVENTS OR FIRST REPORTS ON FRIDAY, ANY TIMEZONE",
           8.4, MUTED)
    c.line([(36, 115), (988, 115)], NAVY, 2)
    c.line([(36, 119), (988, 119)], GOLD, 0.8)


def paste_illustration(c, story_id, x, y, w=288, h=220):
    path = ROOT / "assets" / "clean" / ASSETS[story_id]
    with Image.open(path) as source:
        source = source.convert("RGB")
        fitted = ImageOps.fit(source, (c.q(w), c.q(h)),
                              method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    mask = Image.new("L", fitted.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fitted.width - 1, fitted.height - 1),
                                           radius=c.q(5), fill=255)
    c.image.paste(fitted, (c.q(x), c.q(y)), mask)


def image_cards(c):
    for offset, story_id in enumerate(DISPLAY_IDS):
        story = BY_ID[story_id]
        x = 36 + (offset % 3) * 324
        y = 128 + (offset // 3) * 412
        w, h = 304, 400
        c.rect((x, y, x + w, y + h), fill=WHITE, outline=PALE, width=1, radius=6)
        c.rect((x, y, x + w, y + 4), fill=status_color(story["status"]), radius=4)
        paste_illustration(c, story_id, x + 8, y + 8)
        label = f'{offset + 1:02d}  {story["place"]} / {story["field"]}'.upper()
        c.fitted(x + 10, y + 239, label, 8.2, w - 20, "bold", MUTED, 7)
        title, body = COPY[story_id]
        c.wrapped(x + 10, y + 259, title, 23, w - 20, "bold", NAVY,
                  max_lines=2, leading=1.08, min_size=20)
        c.wrapped(x + 10, y + 316, body, 14.5, w - 20, "bold", NAVY,
                  max_lines=2, leading=1.12, min_size=13)
        meta = f'{story["source"]}  •  {story["status"]}'
        c.fitted(x + 10, y + 374, meta, 8.8, w - 20, "bold",
                 status_color(story["status"]), 7.5)


def footer(c):
    c.rect((28, 956, 996, 1010), fill="#EAE2D1", radius=4)
    c.line([(648, 963), (648, 1003)], "#C9BEA7", 1)
    c.text(36, 963, "DATE CHECK", 8.8, RED, "bold")
    c.fitted(36, 977,
             "Included: happened or first reported Fri 27 Nov 2026, any timezone; earlier reports + future events excluded.",
             8, 596, "sans", NAVY, 7.2)
    c.fitted(36, 991,
             "Thursday events dated; Serbia vote + India bill pending • AI-assisted original editorial illustrations, not news photographs.",
             8, 596, "sans", NAVY, 6.8)
    c.text(666, 963, "HOW SURE", 8.8, NAVY, "bold")
    c.fitted(666, 977, "OFFICIAL authority • CONFIRMED result • REPORTED attributed",
             7.2, 314, "sans", NAVY, 6.6)
    c.fitted(666, 991, "ON RECORD named actor • CLAIM one-sided / unverified",
             7.2, 314, "sans", NAVY, 6.6)


def encode_under_cap(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    if buffer.tell() <= CAP:
        return buffer.getvalue(), "RGB", None
    for colors in (256, 128, 64):
        quantized = image.quantize(colors=colors, method=Image.Quantize.MEDIANCUT,
                                   dither=Image.Dither.NONE)
        buffer = BytesIO()
        quantized.save(buffer, format="PNG", optimize=True)
        if buffer.tell() <= CAP:
            return buffer.getvalue(), "P", colors
    raise AssertionError("PNG could not fit under 1 MiB")


def main():
    c = Canvas()
    masthead(c)
    image_cards(c)
    footer(c)
    output = c.image.resize((W, H), Image.Resampling.LANCZOS)
    payload, mode, colors = encode_under_cap(output)
    target = ROOT / "entry.png"
    target.write_bytes(payload)
    target.chmod(0o644)
    with Image.open(target) as check:
        assert check.format == "PNG" and check.size == (1024, 1024)
        assert check.mode == mode
        check.verify()
    size = target.stat().st_size
    assert size <= CAP, size
    print(f"wrote {target} | 1024x1024 | {size} bytes | mode {mode} | colors {colors or 'full'}")
    print("reconciled: 6 displayed | 6 regions | 5 fields | research: 40 stories / 11 regions / 25 fields")


if __name__ == "__main__":
    main()
