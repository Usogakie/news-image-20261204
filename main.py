#!/usr/bin/env python3
"""THE WORLD - front page for 4 December 2026. Pure stdlib PNG renderer.

Draws a 1024x1024 newspaper front page summarising the day's world news.
No third-party code, no network, no clock, no randomness: the same input
always produces the same bytes.
"""
import os
import struct
import zlib

W = 1024
H = 1024
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (30, 30, 30)
GREY = (110, 110, 110)
LIGHT = (225, 225, 225)
RED = (178, 34, 34)
ORANGE = (232, 120, 20)
YELLOW = (245, 200, 40)
BLUE = (28, 68, 140)
TEAL = (0, 110, 110)
NAVY = (18, 38, 78)

# 5x7 bitmap font, drawn from scratch. Each glyph is 7 rows of 5 bits,
# written as strings so the shapes are readable in the source.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "%": ("10001", "10010", "00010", "00100", "01000", "01001", "10001"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, scale, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    per = max(1, max_w // (6 * scale))
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= per:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # A single very long word is hard-split.
            while len(word) > per:
                lines.append(word[:per])
                word = word[per:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray([255]) * (w * h * 3)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def rect(self, x, y, w, h, colour):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, colour)

    def hline(self, x, y, w, colour, thick=1):
        self.rect(x, y, w, thick, colour)

    def vline(self, x, y, h, colour, thick=1):
        self.rect(x, y, thick, h, colour)

    def border(self, x, y, w, h, colour, thick=2):
        self.rect(x, y, w, thick, colour)
        self.rect(x, y + h - thick, w, thick, colour)
        self.rect(x, y, thick, h, colour)
        self.rect(x + w - thick, y, thick, h, colour)

    def circle(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, colour)

    def triangle(self, x1, y1, x2, y2, x3, y3, colour):
        minx, maxx = min(x1, x2, x3), max(x1, x2, x3)
        miny, maxy = min(y1, y2, y3), max(y1, y2, y3)
        den = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if den == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y2 - y3) * (xx - x3) + (x3 - x2) * (yy - y3)) / den
                b = ((y3 - y1) * (xx - x3) + (x1 - x3) * (yy - y3)) / den
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, colour)

    def draw_char(self, ch, x, y, scale, colour):
        glyph = FONT.get(ch.upper(), FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    self.rect(x + col * scale, y + row * scale, scale, scale, colour)

    def draw_text(self, text, x, y, scale, colour):
        cx = x
        for ch in text:
            if ch == " ":
                cx += 6 * scale
                continue
            self.draw_char(ch, cx, y, scale, colour)
            cx += 6 * scale
        return cx

    def draw_text_centred(self, text, cx, y, scale, colour):
        self.draw_text(text, cx - text_width(text, scale) // 2, y, scale, colour)

    def paragraph(self, text, x, y, scale, colour, max_w, max_lines=None, leading=None):
        lines = wrap(text, scale, max_w)
        if max_lines is not None:
            lines = lines[:max_lines]
        step = leading if leading is not None else 7 * scale + 4
        for i, line in enumerate(lines):
            self.draw_text(line, x, y + i * step, scale, colour)
        return y + len(lines) * step


def draw_lead_art(c, x, y, w, h):
    """Kyiv skyline under attack: dark sky, grey towers, smoke, fire."""
    c.rect(x, y, w, h, NAVY)
    # Stars / distant lights.
    for sx, sy in [(18, 14), (70, 30), (150, 12), (230, 26), (290, 16)]:
        c.rect(x + sx, y + sy, 4, 4, WHITE)
    # Buildings.
    towers = [(0, 150, 62, 120), (66, 110, 56, 160), (126, 170, 60, 100),
              (190, 130, 58, 140), (252, 160, 60, 110)]
    for tx, ty, tw, th in towers:
        c.rect(x + tx, y + ty, tw, th, DARK)
        for wy in range(y + ty + 12, y + ty + th - 8, 24):
            for wx in range(x + tx + 8, x + tx + tw - 8, 18):
                c.rect(wx, wy, 7, 9, YELLOW)
    # Smoke columns rising from two towers.
    c.circle(x + 95, y + 78, 26, GREY)
    c.circle(x + 108, y + 52, 32, GREY)
    c.circle(x + 88, y + 30, 20, LIGHT)
    c.circle(x + 222, y + 96, 20, GREY)
    c.circle(x + 234, y + 72, 24, GREY)
    # Fire burst on the left tower.
    cx, cy = x + 40, y + 138
    c.triangle(cx, cy - 34, cx - 26, cy + 16, cx + 26, cy + 16, ORANGE)
    c.triangle(cx, cy - 20, cx - 16, cy + 12, cx + 16, cy + 12, YELLOW)
    c.circle(cx, cy, 12, YELLOW)
    # Ground line and caption bar.
    c.rect(x, y + h - 26, w, 26, BLACK)
    c.draw_text("KYIV, UKRAINE - 3-4 DECEMBER 2026", x + 10, y + h - 20, 1, WHITE)


def draw_icon(c, kind, x, y, s, colour):
    """Small geometric icon, s is the box size in pixels."""
    if kind == "chip":
        c.rect(x + 4, y + 4, s - 8, s - 8, colour)
        c.rect(x + 12, y + 12, s - 24, s - 24, WHITE)
        for i in range(3):
            c.rect(x + 10 + i * 14, y, 4, 6, colour)
            c.rect(x + 10 + i * 14, y + s - 6, 4, 6, colour)
    elif kind == "train":
        c.rect(x + 6, y + 10, s - 12, s - 26, colour)
        c.rect(x + 12, y + 16, s - 24, 12, WHITE)
        c.rect(x + 12, y + 32, s - 24, 8, WHITE)
        c.circle(x + 16, y + s - 8, 5, BLACK)
        c.circle(x + s - 16, y + s - 8, 5, BLACK)
    elif kind == "sun":
        c.circle(x + s // 2, y + s // 2, 14, colour)
        for dx, dy in [(0, -24), (0, 24), (-24, 0), (24, 0),
                       (-17, -17), (17, -17), (-17, 17), (17, 17)]:
            c.rect(x + s // 2 + dx - 2, y + s // 2 + dy - 2, 4, 4, colour)
    elif kind == "ship":
        c.triangle(x + 6, y + s - 12, x + s - 6, y + s - 12, x + s // 2, y + 18, colour)
        c.rect(x + s // 2 - 3, y + 4, 6, 18, BLACK)
        c.rect(x + s // 2, y + 4, 16, 10, RED)
    elif kind == "boat":
        c.triangle(x + 4, y + s - 16, x + s - 4, y + s - 16, x + s // 2, y + s - 30, colour)
        c.rect(x + 8, y + s - 16, s - 16, 8, BLACK)
        c.circle(x + s // 2, y + 16, 10, BLUE)
    elif kind == "vote":
        c.rect(x + 6, y + 6, s - 12, s - 12, WHITE)
        c.border(x + 6, y + 6, s - 12, s - 12, colour, 3)
        c.rect(x + 14, y + s // 2, 6, 14, colour)
        c.rect(x + 20, y + s // 2 - 12, 6, 26, colour)
        c.rect(x + 26, y + s // 2 - 20, 6, 34, colour)


def build():
    c = Canvas(W, H)
    c.rect(0, 0, W, H, WHITE)
    c.border(0, 0, W, H, BLACK, 5)

    # ---- Masthead ----
    c.rect(14, 14, 996, 104, BLACK)
    c.draw_text_centred("THE WORLD", 512, 26, 11, WHITE)
    c.draw_text_centred("FRIDAY 4 DECEMBER 2026", 512, 128, 4, BLACK)
    c.hline(60, 164, 904, BLACK, 3)
    c.hline(60, 170, 904, BLACK, 1)

    # ---- Lead story ----
    lx, ly, lw = 30, 184, 600
    c.draw_text("LEAD STORY - UKRAINE", lx, ly, 2, RED)
    c.draw_text("KYIV UNDER FIRE", lx, ly + 22, 6, BLACK)
    c.hline(lx, ly + 70, lw, RED, 4)
    lead = ("Russian strikes hit a Kyiv shopping centre and the German "
            "embassy area. At least 25 killed across Ukraine, more than "
            "90 injured. Kyiv's mayor confirmed 4 killed on 3 December; "
            "attacks continued into 4 December. US Secretary of State "
            "Marco Rubio warned the war risks spreading.")
    c.paragraph(lead, lx, ly + 86, 3, BLACK, lw, leading=23)
    draw_lead_art(c, 652, ly + 4, 342, 268)

    # ---- Six panels, 2 columns x 3 rows ----
    panels = [
        ("TECH - USA", "HUANG GRILLED IN THE SENATE",
         "Nvidia CEO Jensen Huang was grilled in a US Senate hearing on "
         "3 December over chips diverted to China and links to Alice "
         "Huang.", "chip", BLUE),
        ("ASIA", "KIM IN BEIJING",
         "North Korea's Kim Jong Un arrived in Beijing by armoured train "
         "for his first state visit to China, pledging closer ties.",
         "train", RED),
        ("CLIMATE", "STRONGEST EL NINO ON RECORD",
         "The UN declared the current El Nino the strongest since records "
         "began. It is set to peak in December-January and push global "
         "temperatures higher.", "sun", ORANGE),
        ("MIDDLE EAST", "TANKER HITS MINE IN HORMUZ",
         "An oil tanker exploded and caught fire after hitting a sea mine "
         "while leaving the Strait of Hormuz on 3 December.", "ship", TEAL),
        ("AFRICA", "100+ DEAD IN BOAT TRAGEDY",
         "More than 100 people are feared dead after an overcrowded migrant "
         "boat ran aground off Mauritania; families in Senegal mourn.",
         "boat", BLUE),
        ("ASIA - POLITICS", "INDIA PASSES WOMEN'S RESERVATION BILLS",
         "India's Parliament passed three bills linked to women's "
         "reservation and delimitation on 4 December.", "vote", RED),
    ]
    px0, py0 = 24, 482
    pw, ph, gx, gy = 480, 136, 16, 10
    for idx, (kicker, head, body, icon, colour) in enumerate(panels):
        x = px0 + (idx % 2) * (pw + gx)
        y = py0 + (idx // 2) * (ph + gy)
        c.border(x, y, pw, ph, BLACK, 2)
        c.rect(x, y, 6, ph, colour)
        tx = x + 16
        c.draw_text(kicker, tx, y + 8, 2, colour)
        draw_icon(c, icon, x + pw - 62, y + 8, 52, colour)
        head_w = pw - 16 - 70
        c.paragraph(head, tx, y + 26, 3, BLACK, head_w, max_lines=2, leading=22)
        c.paragraph(body, tx, y + 72, 2, DARK, pw - 32, max_lines=4, leading=15)

    # ---- Also today strip ----
    ay = 918
    c.hline(24, ay, 976, BLACK, 2)
    also = ("ALSO TODAY: Norway ousts Nobel Peace Prize chair - US Supreme "
            "Court split over assault-rifle bans - Fort Hood attacker faces "
            "execution on Saturday")
    c.paragraph(also, 30, ay + 8, 2, BLACK, 964, max_lines=2, leading=17)

    # ---- Footer ----
    c.rect(14, 970, 996, 40, BLACK)
    c.draw_text_centred(
        "Sources: BBC News - Reuters - AFP - Just Security - 4 December 2026",
        512, 974, 2, WHITE)
    c.draw_text_centred("THE WORLD - Friday 4 December 2026", 512, 992, 2, WHITE)
    return c


def png_bytes(canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        start = y * canvas.w * 3
        raw.extend(canvas.px[start:start + canvas.w * 3])

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
