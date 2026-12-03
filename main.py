#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - news-image-20261203.

A single 1024x1024 newspaper front page summing up world news of
Thursday 3 December 2026, drawn entirely by this program.

Pure standard library only: no Pillow, no external fonts, no network,
no randomness, no clock. The PNG encoder, the drawing primitives and
the bitmap font are all implemented in this file, so running it twice
produces a byte-identical image.

Usage:
    python3 main.py            # writes /output/entry.png

Stories (verified against Reuters / BBC / AP / Indian press, 3 Dec 2026):
  LEAD  Kim Jong Un in Beijing - first state visit to China in 15 years
  1     Warren Buffett dies aged 96; global tributes
  2     India: Lok Sabha passes Delimitation Bill, 363 votes; parliament
        grows 790 -> 850 seats, 33% women's quota
  3     Migrant boat capsizes off Mauritania: at least 50 dead,
        hundreds feared dead
  4     Powerful winter storm threatens Southern California with
        life-threatening flash floods
  5     Russian attacks on Kyiv damage the residence of the British
        ambassador
  6     Brent crude above $96 a barrel amid Strait of Hormuz shipping
        concerns
"""

import binascii
import hashlib
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024
OUT_PATH = "/output/entry.png"

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------
PAPER = (245, 240, 230)
INK = (20, 20, 20)
GREY = (110, 110, 105)
RULE = (40, 40, 40)
RED = (178, 34, 34)
DARKRED = (140, 24, 24)
GOLD = (212, 160, 23)
SKY = (174, 198, 216)
PLAZA = (216, 205, 180)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# ---------------------------------------------------------------------------
# 5x7 bitmap font (glyphs are 7 rows of 5 bits, '1' = filled pixel).
# Covers A-Z, 0-9 and common punctuation. Text is upper-cased on render.
# ---------------------------------------------------------------------------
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
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "•": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def _norm(text):
    """Normalise text to what the embedded font can render."""
    return (
        text.upper()
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2192", ">")
    )


# ---------------------------------------------------------------------------
# Canvas: RGB pixel buffer + drawing primitives
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.buf = bytearray(width * height * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.buf[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x, y, w, h, color, t=2):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def hline(self, x0, x1, y, color, t=1):
        self.rect(min(x0, x1), y, abs(x1 - x0) + 1, t, color)

    def vline(self, x, y0, y1, color, t=1):
        self.rect(x, min(y0, y1), t, abs(y1 - y0) + 1, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, t=3):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            d2 = r * r - dy * dy
            if d2 < 0:
                continue
            dx = int(d2 ** 0.5)
            ri = max(0, r - t)
            dxi = int(max(0, ri * ri - dy * dy) ** 0.5) if ri * ri - dy * dy >= 0 else 0
            self.rect(cx - dx, yy, dx - dxi, 1, color)
            self.rect(cx + dxi + 1, yy, dx - dxi, 1, color)

    def polygon(self, points, color):
        """Scanline fill of a simple polygon (points in order)."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys)) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)

    def star(self, cx, cy, r, color):
        """Five-point star (10 vertices, alternating outer/inner radius)."""
        pts = []
        import math
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.42
            pts.append((int(cx + rr * math.cos(ang)), int(cy + rr * math.sin(ang))))
        self.polygon(pts, color)

    # -- text ---------------------------------------------------------------
    def text_width(self, text, scale):
        return len(_norm(text)) * 6 * scale

    def text(self, x, y, text, scale, color, align="left"):
        s = _norm(text)
        w = len(s) * 6 * scale
        if align == "center":
            x -= w // 2
        elif align == "right":
            x -= w
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, BLANK)
            gx = x + ci * 6 * scale
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(gx + col * scale, y + row * scale, scale, scale, color)

    def wrap(self, text, scale, maxw):
        """Greedy word wrap; returns a list of lines (already upper-cased)."""
        words = _norm(text).split(" ")
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def text_block(self, x, y, text, scale, color, maxw, max_lines=None,
                   leading=None):
        lines = self.wrap(text, scale, maxw)
        if max_lines is not None:
            lines = lines[:max_lines]
        step = leading if leading is not None else 7 * scale + 3
        for i, line in enumerate(lines):
            self.text(x, y + i * step, line, scale, color)
        return y + len(lines) * step


# ---------------------------------------------------------------------------
# Pure-stdlib PNG encoder (RGB8, no filtering, zlib level 9)
# ---------------------------------------------------------------------------
def _chunk(tag, data):
    return (
        struct.pack(">I", len(data))
        + tag
        + data
        + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)
    )


def save_png(canvas, path):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.buf[y * stride:(y + 1) * stride]
    png = (
        b"\x89PNG\r\n\x1a\n"
        + _chunk(b"IHDR", ihdr)
        + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + _chunk(b"IEND", b"")
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# Illustrations (flat, hand-drawn with the primitives above)
# ---------------------------------------------------------------------------

def draw_china_flag(cv, x, y, w, h):
    cv.rect(x, y, w, h, (222, 41, 16))
    cv.star(x + 9, y + 9, 6, (255, 222, 89))
    for sx, sy in ((x + 20, y + 5), (x + 23, y + 10), (x + 23, y + 16),
                   (x + 20, y + 21)):
        cv.rect(sx, sy, 3, 3, (255, 222, 89))


def draw_nk_flag(cv, x, y, w, h):
    # blue / white / red / white / blue horizontal stripes
    cv.rect(x, y, w, 7, (36, 64, 142))
    cv.rect(x, y + 7, w, 4, WHITE)
    cv.rect(x, y + 11, w, 14, (238, 39, 55))
    cv.rect(x, y + 25, w, 4, WHITE)
    cv.rect(x, y + 29, w, 7, (36, 64, 142))
    cv.circle(x + w // 2, y + h // 2, 9, WHITE)
    cv.star(x + w // 2, y + h // 2, 5, (238, 39, 55))


def draw_figure(cv, x, y, color):
    """Tiny standing figure (head + shoulders) on the red carpet."""
    cv.circle(x, y, 5, color)
    cv.polygon([(x - 8, y + 22), (x + 8, y + 22), (x + 5, y + 6),
                (x - 5, y + 6)], color)


def draw_hero(cv, x, y, w, h):
    """Lead panel: red-carpet welcome in Beijing."""
    # sky and plaza
    cv.rect(x, y, w, 150, SKY)
    cv.rect(x, y + 150, w, h - 150, PLAZA)
    # Great Hall silhouette behind the gate
    cv.rect(x + 80, y + 92, w - 160, 58, (120, 42, 42))
    cv.polygon([(x + 60, y + 92), (x + w - 60, y + 92),
                (x + w - 84, y + 74), (x + 84, y + 74)], (94, 30, 30))
    for cx in range(x + 96, x + w - 96, 28):
        cv.rect(cx, y + 98, 6, 46, (245, 233, 200))
    # Tiananmen-style gate, centre
    gx = x + w // 2 - 60
    cv.polygon([(gx - 12, y + 108), (gx + 132, y + 108),
                (gx + 114, y + 90), (gx + 6, y + 90)], (232, 185, 35))
    cv.rect(gx, y + 108, 120, 42, (200, 16, 46))
    cv.rect(gx + 50, y + 126, 20, 24, (90, 14, 14))
    for wx in (gx + 12, gx + 30, gx + 78, gx + 96):
        cv.rect(wx, y + 118, 10, 12, (245, 233, 200))
    # flag poles with the two flags
    cv.vline(x + 140, y + 42, y + 150, INK, 3)
    cv.vline(x + w - 140, y + 42, y + 150, INK, 3)
    draw_china_flag(cv, x + 143, y + 42, 54, 36)
    draw_nk_flag(cv, x + w - 197, y + 42, 54, 36)
    # red carpet rolling out from the gate
    cv.polygon([(gx + 20, y + 150), (gx + 100, y + 150),
                (gx + 148, y + h), (gx - 28, y + h)], (176, 16, 48))
    cv.line(gx + 20, y + 150, gx - 28, y + h, GOLD, 3)
    cv.line(gx + 100, y + 150, gx + 148, y + h, GOLD, 3)
    # two small figures walking the carpet
    draw_figure(cv, x + w // 2 - 26, y + h - 52, (26, 26, 26))
    draw_figure(cv, x + w // 2 + 14, y + h - 48, (60, 60, 60))


def draw_buffett(cv, x, y, w, h):
    cv.rect(x, y, w, h, (242, 227, 182))
    cv.circle(x + 62, y + h // 2, 26, (212, 160, 23))
    cv.circle(x + 62, y + h // 2, 20, (232, 195, 58))
    cv.text(x + 62, y + h // 2 - 10, "$", 3, (120, 84, 10), align="center")
    cv.line(x + 108, y + h - 18, x + 150, y + 34, (178, 34, 34), 3)
    cv.line(x + 150, y + 34, x + 190, y + 18, (178, 34, 34), 3)
    cv.line(x + 190, y + 18, x + 232, y + 12, (178, 34, 34), 3)
    cv.polygon([(x + 232, y + 12), (x + 216, y + 8), (x + 228, y + 26)],
               (178, 34, 34))
    cv.text(x + 248, y + h - 26, "96", 3, INK)


def draw_india(cv, x, y, w, h):
    cv.rect(x, y, w, h, (234, 240, 247))
    # parliament building with dome
    cv.rect(x + 30, y + 34, w - 60, h - 34, (150, 120, 80))
    cv.circle(x + w // 2, y + 34, 26, (201, 138, 61))
    cv.rect(x + w // 2 - 3, y + 4, 6, 8, (201, 138, 61))
    for cx in range(x + 42, x + w - 42, 22):
        cv.rect(cx, y + 42, 6, h - 42, (245, 233, 200))
    # Indian tricolour on a pole
    cv.vline(x + w - 40, y + 8, y + 34, INK, 2)
    cv.rect(x + w - 38, y + 8, 26, 6, (255, 153, 51))
    cv.rect(x + w - 38, y + 14, 26, 6, WHITE)
    cv.rect(x + w - 38, y + 20, 26, 6, (19, 136, 8))


def draw_mauritania(cv, x, y, w, h):
    cv.rect(x, y, w, h, (191, 217, 232))
    # capsized boat (hull up, keel in the air)
    cv.polygon([(x + 78, y + 26), (x + 132, y + 26), (x + 150, y + 44),
                (x + 60, y + 44)], (107, 58, 31))
    cv.rect(x + 96, y + 44, 18, 8, (60, 40, 22))
    # waves
    for wy in (y + 50, y + 58):
        for wx in range(x + 8, x + w - 8, 16):
            cv.line(wx, wy, wx + 8, wy - 4, (40, 90, 130), 2)
            cv.line(wx + 8, wy - 4, wx + 16, wy, (40, 90, 130), 2)
    # life ring
    cv.circle(x + w - 52, y + h - 24, 16, (230, 90, 30))
    cv.circle(x + w - 52, y + h - 24, 8, (191, 217, 232))
    cv.rect(x + w - 54, y + h - 42, 4, 8, WHITE)
    cv.rect(x + w - 54, y + h - 14, 4, 8, WHITE)
    cv.rect(x + w - 70, y + h - 26, 8, 4, WHITE)
    cv.rect(x + w - 38, y + h - 26, 8, 4, WHITE)


def draw_california(cv, x, y, w, h):
    cv.rect(x, y, w, h, (90, 107, 122))
    # storm cloud
    cv.circle(x + 70, y + 22, 18, (58, 71, 83))
    cv.circle(x + 100, y + 16, 22, (58, 71, 83))
    cv.circle(x + 132, y + 22, 18, (58, 71, 83))
    cv.rect(x + 52, y + 22, 98, 12, (58, 71, 83))
    # lightning bolt
    cv.polygon([(x + 108, y + 34), (x + 92, y + 56), (x + 104, y + 56),
                (x + 94, y + 74), (x + 118, y + 48), (x + 104, y + 48)],
               (245, 200, 40))
    # rain
    for rx in range(x + 180, x + w - 12, 18):
        cv.line(rx, y + 14, rx - 6, y + 34, (159, 195, 224), 2)
        cv.line(rx, y + 40, rx - 6, y + 60, (159, 195, 224), 2)


def draw_kyiv(cv, x, y, w, h):
    cv.rect(x, y, w, h, (46, 52, 64))
    # dark building silhouette
    cv.rect(x + 40, y + 30, 90, h - 30, (26, 30, 40))
    cv.rect(x + 150, y + 40, 70, h - 40, (26, 30, 40))
    for wy in (y + 38, y + 50):
        for wx in (x + 50, x + 70, x + 90, x + 110):
            cv.rect(wx, wy, 8, 8, (245, 200, 40))
    # explosion starburst above the building
    cv.star(x + 96, y + 18, 20, (245, 166, 35))
    cv.star(x + 96, y + 18, 11, (228, 87, 46))
    # Ukrainian flag
    cv.vline(x + w - 40, y + 12, y + 34, INK, 2)
    cv.rect(x + w - 38, y + 12, 26, 11, (0, 91, 187))
    cv.rect(x + w - 38, y + 23, 26, 11, (255, 213, 0))


def draw_oil(cv, x, y, w, h):
    cv.rect(x, y, w, h, (239, 230, 210))
    # oil barrel
    cv.rect(x + 56, y + 12, 64, h - 22, (47, 47, 47))
    cv.rect(x + 56, y + 12, 64, 8, (80, 80, 80))
    cv.rect(x + 56, y + 24, 64, 5, (90, 90, 90))
    cv.rect(x + 56, y + h - 28, 64, 5, (90, 90, 90))
    cv.text(x + 88, y + h // 2 - 8, "OIL", 2, (245, 240, 230),
            align="center")
    # flame
    cv.polygon([(x + 150, y + 22), (x + 138, y + 40), (x + 148, y + 40),
                (x + 142, y + 52), (x + 162, y + 40), (x + 156, y + 30)],
               (228, 87, 46))
    cv.text(x + 178, y + h // 2 - 14, "$96", 4, (178, 34, 34))


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------
MARGIN = 40
CONTENT_W = WIDTH - 2 * MARGIN  # 944

STORIES = [
    {
        "tag": "WALL STREET", "color": (30, 60, 110),
        "headline": "BUFFETT DIES AT 96",
        "deck": "Tributes pour in for the investing legend.",
        "art": draw_buffett,
    },
    {
        "tag": "INDIA", "color": (200, 100, 20),
        "headline": "PARLIAMENT GROWS TO 850 SEATS",
        "deck": "Delimitation Bill passes with 363 votes; 33% women's quota.",
        "art": draw_india,
    },
    {
        "tag": "MAURITANIA", "color": (40, 90, 130),
        "headline": "BOAT CAPSIZES OFF MAURITANIA",
        "deck": "At least 50 dead; hundreds feared lost at sea.",
        "art": draw_mauritania,
    },
    {
        "tag": "CALIFORNIA", "color": (70, 90, 110),
        "headline": "STORM THREATENS LOS ANGELES",
        "deck": "Life-threatening flash floods feared in the south.",
        "art": draw_california,
    },
    {
        "tag": "KYIV", "color": (120, 40, 40),
        "headline": "KYIV STRIKE HITS UK ENVOY HOME",
        "deck": "Russian attack damages the British ambassador's residence.",
        "art": draw_kyiv,
    },
    {
        "tag": "OIL", "color": (60, 60, 60),
        "headline": "BRENT ABOVE $96 A BARREL",
        "deck": "Hormuz shipping fears lift crude prices.",
        "art": draw_oil,
    },
]


def draw_panel(cv, x, y, w, h, story):
    cv.frame(x, y, w, h, INK, 2)
    cv.rect(x + 12, y + 12, w - 24, 24, story["color"])
    cv.text(x + 20, y + 17, story["tag"], 2, WHITE)
    cv.text_block(x + 14, y + 46, story["headline"], 2, INK, w - 28,
                  max_lines=2)
    cv.text_block(x + 14, y + 90, story["deck"], 2, (70, 70, 70), w - 28,
                  max_lines=3)
    story["art"](cv, x + 12, y + 150, w - 24, 66)


def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead
    cv.text(WIDTH // 2, 28, "THE WORLD IN ONE DAY", 6, INK, align="center")
    cv.hline(MARGIN, WIDTH - MARGIN, 82, RULE, 3)
    cv.hline(MARGIN, WIDTH - MARGIN, 88, RULE, 1)
    cv.text(WIDTH // 2, 98, "THURSDAY, 3 DECEMBER 2026", 2, INK,
            align="center")
    cv.hline(MARGIN, WIDTH - MARGIN, 122, RULE, 2)

    # Lead story
    hx, hy, hw, hh = MARGIN, 132, CONTENT_W, 330
    cv.frame(hx, hy, hw, hh, INK, 2)
    cv.text(hx + 16, hy + 14, "LEAD STORY - BEIJING", 2, RED)
    cv.text(hx + 16, hy + 36, "KIM IN BEIJING", 4, INK)
    cv.text(hx + 16, hy + 72,
            "First state visit to China in 15 years. Xi Jinping welcomes "
            "Kim Jong Un.", 2, (70, 70, 70))
    draw_hero(cv, hx, hy + 108, hw, hh - 108)

    # Grid of six stories: 3 columns x 2 rows
    pw, ph, gap = 304, 228, 16
    for i, story in enumerate(STORIES):
        col, row = i % 3, i // 3
        px = MARGIN + col * (pw + gap)
        py = 478 + row * (ph + gap)
        draw_panel(cv, px, py, pw, ph, story)

    # Footer
    cv.hline(MARGIN, WIDTH - MARGIN, 960, RULE, 2)
    cv.text(WIDTH // 2, 970,
            "Sources: Reuters - BBC - AP  |  One day, one front page.",
            1, GREY, align="center")
    return cv


def main():
    cv = build()
    size = save_png(cv, OUT_PATH)
    with open(OUT_PATH, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print("Wrote %s: %d bytes, sha256=%s" % (OUT_PATH, size, digest))


if __name__ == "__main__":
    main()
