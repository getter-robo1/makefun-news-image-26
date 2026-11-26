#!/usr/bin/env python3
"""Sum up Thursday 26 November 2026 world news in one 1024x1024 image.

Pure Python standard library only: the program draws the whole front page
itself (own bitmap font, own PNG encoder) and needs no network, no fonts
and no third-party packages at run time, so it runs in the grader's
stdlib-only python:3.13-slim container.

Run:  python3 main.py [output-path]     (default: /output/entry.png)
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (250, 248, 240)
INK = (24, 24, 24)
NAVY = (18, 33, 61)
NAVY2 = (28, 52, 92)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
BLUE = (31, 78, 121)
TEAL = (15, 118, 110)
ORANGE = (214, 110, 44)
FLAME = (226, 88, 34)
GREEN = (46, 125, 50)
GREY = (110, 110, 105)
LGREY = (228, 226, 220)
WHITE = (255, 255, 255)
CREAM = (255, 253, 245)
DARKRED = (140, 26, 26)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 pixels, '#' = on, '.' = off. Uppercase only:
# headlines and labels are set in caps, which also reads best at small sizes.
FONT = {
    'A': ("#####", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '&': (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(-(t // 2), t // 2 + 1):
                for b in range(-(t // 2), t // 2 + 1):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=True):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if filled:
                self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy * dy) / float(ry * ry))))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def triangle(self, p1, p2, p3, c):
        pts = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = pts
        if y1 == y3:
            return
        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / float(yb - ya)
        for y in range(y1, y3 + 1):
            if y < y2:
                xa = edge(x1, y1, x2, y2, y)
                xb = edge(x1, y1, x3, y3, y)
            else:
                xa = edge(x2, y2, x3, y3, y)
                xb = edge(x1, y1, x3, y3, y)
            if xa > xb:
                xa, xb = xb, xa
            self.fill_rect(int(xa), y, int(xb) - int(xa) + 1, 1, c)


# ---------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return cx


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    max_chars = max(1, max_w // (6 * scale))
    words = s.split(' ')
    lines = []
    cur = ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # a single over-long word is hard-split
            while len(wd) > max_chars:
                lines.append(wd[:max_chars])
                wd = wd[max_chars:]
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, x, y, lines, scale, color, leading=None):
    if leading is None:
        leading = 7 * scale + 2
    for ln in lines:
        draw_text(cv, x, y, ln, scale, color)
        y += leading
    return y


# ---------------------------------------------------------------- PNG out
def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr) +
            _chunk(b'IDAT', zlib.compress(bytes(raw), 6)) +
            _chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(data)


# ---------------------------------------------------------------- icons
def draw_trefoil(cv, cx, cy, r):
    cv.circle(cx, cy, r, NAVY)
    cv.circle(cx, cy, r - 4, WHITE)
    for ang in (-90, 30, 150):
        a1 = math.radians(ang - 26)
        a2 = math.radians(ang + 26)
        x1 = cx + int(0.82 * r * math.cos(a1))
        y1 = cy + int(0.82 * r * math.sin(a1))
        x2 = cx + int(0.82 * r * math.cos(a2))
        y2 = cy + int(0.82 * r * math.sin(a2))
        cv.triangle((cx, cy), (x1, y1), (x2, y2), GOLD)
    cv.circle(cx, cy, max(4, r // 4), NAVY)


def draw_missile(cv, cx, top, h):
    body_w = 34
    nose_h = 34
    body_h = h - nose_h - 46
    # flame
    cv.triangle((cx - 12, top + nose_h + body_h + 8),
                (cx + 12, top + nose_h + body_h + 8),
                (cx, top + nose_h + body_h + 44), ORANGE)
    cv.triangle((cx - 6, top + nose_h + body_h + 8),
                (cx + 6, top + nose_h + body_h + 8),
                (cx, top + nose_h + body_h + 30), GOLD)
    # fins
    cv.triangle((cx - body_w // 2, top + nose_h + body_h - 26),
                (cx - body_w // 2, top + nose_h + body_h + 6),
                (cx - body_w // 2 - 20, top + nose_h + body_h + 6), RED)
    cv.triangle((cx + body_w // 2, top + nose_h + body_h - 26),
                (cx + body_w // 2, top + nose_h + body_h + 6),
                (cx + body_w // 2 + 20, top + nose_h + body_h + 6), RED)
    # body + nose
    cv.fill_rect(cx - body_w // 2, top + nose_h, body_w, body_h, (176, 176, 170))
    cv.rect(cx - body_w // 2, top + nose_h, body_w, body_h, INK)
    cv.triangle((cx - body_w // 2, top + nose_h),
                (cx + body_w // 2, top + nose_h),
                (cx, top), RED)
    cv.fill_rect(cx - body_w // 2, top + nose_h + 18, body_w, 6, NAVY)
    # motion lines
    for i, yy in enumerate((top + 60, top + 110, top + 160)):
        cv.fill_rect(cx - body_w // 2 - 34 - (i % 2) * 8, yy, 22, 4, GREY)


def draw_balloon(cv, x0, y0, x1, y1):
    cx = (x0 + x1) // 2
    cy = y0 + (y1 - y0) // 3
    rx = (x1 - x0) // 2 - 6
    ry = (y1 - y0) // 3
    cv.ellipse(cx, cy, rx, ry, (196, 58, 58))
    cv.ellipse(cx, cy, rx - 16, ry - 4, (226, 120, 110))
    cv.ellipse(cx, cy, rx - 32, ry - 8, (240, 190, 170))
    # basket + strings
    cv.line(cx - 14, cy + ry - 4, cx - 8, y1 - 18, INK, 3)
    cv.line(cx + 14, cy + ry - 4, cx + 8, y1 - 18, INK, 3)
    cv.fill_rect(cx - 12, y1 - 18, 24, 16, (146, 96, 44))


def draw_ship(cv, x0, y0, x1, y1):
    # smoke
    for (sx, sy, sr) in ((x0 + 30, y0 + 10, 10), (x0 + 48, y0 + 2, 13),
                         (x0 + 68, y0 + 12, 9)):
        cv.circle(sx, sy, sr, GREY)
    # containers
    base = y0 + (y1 - y0) // 2
    cv.fill_rect(x0 + 8, base - 34, 34, 34, BLUE)
    cv.fill_rect(x0 + 46, base - 34, 34, 34, RED)
    cv.fill_rect(x0 + 84, base - 34, 34, 34, GOLD)
    cv.fill_rect(x0 + 26, base - 68, 34, 34, TEAL)
    cv.fill_rect(x0 + 64, base - 68, 34, 34, ORANGE)
    # hull
    cv.fill_rect(x0, base, x1 - x0, 26, (60, 60, 60))
    cv.triangle((x1, base), (x1, base + 26), (x1 + 2, base + 26), (60, 60, 60))
    cv.fill_rect(x0, base + 26, x1 - x0, 4, NAVY)
    # water
    cv.fill_rect(x0, y1 - 12, x1 - x0, 3, BLUE)
    cv.fill_rect(x0 + 20, y1 - 4, x1 - x0 - 40, 3, BLUE)


def draw_flame(cv, x0, y0, x1, y1):
    cx = (x0 + x1) // 2
    # truck body
    cv.fill_rect(x0 + 6, y1 - 34, 66, 22, (90, 90, 88))
    cv.fill_rect(x0 + 72, y1 - 28, 26, 16, (120, 120, 118))
    cv.circle(x0 + 22, y1 - 10, 7, INK)
    cv.circle(x0 + 82, y1 - 10, 7, INK)
    # flame: three nested teardrops (triangle + circle)
    cv.triangle((cx - 34, y1 - 40), (cx + 34, y1 - 40), (cx, y0 + 6), FLAME)
    cv.circle(cx, y1 - 52, 24, FLAME)
    cv.triangle((cx - 22, y1 - 44), (cx + 22, y1 - 44), (cx, y0 + 26), ORANGE)
    cv.circle(cx, y1 - 52, 14, ORANGE)
    cv.triangle((cx - 11, y1 - 46), (cx + 11, y1 - 46), (cx, y0 + 44), GOLD)
    cv.circle(cx, y1 - 52, 7, GOLD)


def draw_bank(cv, x0, y0, x1, y1):
    w = x1 - x0
    # pediment
    cv.triangle((x0 + 4, y0 + 30), (x1 - 4, y0 + 30), ((x0 + x1) // 2, y0 + 2),
                NAVY2)
    cv.circle((x0 + x1) // 2, y0 + 20, 6, GOLD)
    # columns
    for i in range(3):
        cx = x0 + 18 + i * (w - 36) // 2
        cv.fill_rect(cx - 7, y0 + 38, 14, y1 - y0 - 62, NAVY2)
    # base + steps
    cv.fill_rect(x0 + 2, y1 - 26, w - 4, 8, NAVY2)
    cv.fill_rect(x0, y1 - 16, w, 6, INK)
    cv.fill_rect(x0 - 2, y1 - 8, w + 4, 6, GREY)


def draw_guitar(cv, x0, y0, x1, y1):
    cx = x0 + 34
    cy = (y0 + y1) // 2 + 6
    # neck + head
    cv.fill_rect(cx + 8, cy - 26, 74, 10, (96, 58, 28))
    cv.fill_rect(cx + 82, cy - 30, 16, 18, (70, 42, 20))
    # body: two overlapping circles
    cv.circle(cx, cy + 8, 26, (146, 84, 32))
    cv.circle(cx - 6, cy - 16, 17, (146, 84, 32))
    cv.circle(cx, cy + 8, 9, INK)
    cv.circle(cx, cy + 8, 5, (40, 40, 40))
    # strings
    cv.line(cx - 20, cy - 18, cx + 96, cy - 24, (220, 220, 210), 1)
    cv.line(cx - 20, cy - 12, cx + 96, cy - 18, (220, 220, 210), 1)


# ---------------------------------------------------------------- layout
def story_panel(cv, x, y, w, h, accent, tag, headline, sub, icon_fn):
    cv.fill_rect(x, y, w, h, CREAM)
    cv.rect(x, y, w, h, (200, 198, 190))
    cv.fill_rect(x, y, w, 8, accent)
    draw_text(cv, x + 20, y + 18, tag, 2, accent)
    hl = wrap_text(headline, w - 40 - 140, 3)
    draw_block(cv, x + 20, y + 44, hl, 3, INK)
    sl = wrap_text(sub, w - 40 - 140, 2)
    draw_block(cv, x + 20, y + 100, sl, 2, (60, 60, 58))
    icon_fn(cv, x + w - 150, y + 34, x + w - 16, y + h - 16)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    cv = Canvas(W, H, PAPER)

    # ---- header
    cv.fill_rect(0, 0, W, 104, NAVY)
    draw_text(cv, 36, 20, "MAKE.FUN - WORLD NEWS IN ONE IMAGE", 2, GOLD)
    draw_text(cv, 36, 50, "THURSDAY 26 NOVEMBER 2026", 4, WHITE)
    cv.fill_rect(0, 104, W, 4, GOLD)

    # ---- lead: North Korea
    cv.fill_rect(16, 116, 992, 256, CREAM)
    cv.rect(16, 116, 992, 256, (200, 198, 190))
    cv.fill_rect(16, 116, 10, 256, RED)
    draw_text(cv, 44, 132, "LEAD - NORTH KOREA", 2, RED)
    draw_block(cv, 44, 160, ["KIM ORDERS WIDER", "NUCLEAR DEPLOYMENT"],
               4, INK)
    lead_sub = ("NORTH KOREA TO DEPLOY TACTICAL NUCLEAR WEAPONS ACROSS "
                "MULTIPLE DOMAINS, KCNA SAYS. KIM INSPECTS WEAPONS SITES "
                "AND CALLS STATUS 'ABSOLUTELY INVIOLABLE'.")
    draw_block(cv, 44, 232, wrap_text(lead_sub, 600, 2), 2, (60, 60, 58))
    draw_text(cv, 44, 336, "SOURCES: REUTERS, CNN", 2, GREY)
    draw_missile(cv, 830, 148, 200)
    draw_trefoil(cv, 936, 176, 36)

    # ---- story grid
    story_panel(cv, 16, 384, 488, 176, BLUE, "USA - NEW YORK",
                "MACY'S PARADE POSTPONED",
                "100TH PARADE MOVED TO SATURDAY AS A NOR'EASTER HITS "
                "NEW YORK. FIRST POSTPONEMENT EVER.",
                draw_balloon)
    story_panel(cv, 520, 384, 488, 176, RED, "MIDDLE EAST",
                "HOUTHIS HIT SAUDI PORTS",
                "JEDDAH AND JAZAN ATTACKED AFTER COALITION STRUCK "
                "HODEIDAH. RAS TANURA REFINERY ALSO HIT.",
                draw_ship)
    story_panel(cv, 16, 572, 488, 176, ORANGE, "EGYPT",
                "CAIRO TANKER FIRE KILLS 31",
                "FUEL TANKER CRASH ON RING ROAD ENGULFS 27 VEHICLES. "
                "21 INJURED.",
                draw_flame)
    story_panel(cv, 520, 572, 488, 176, TEAL, "EUROPE",
                "EU LEADERS MEET ON ECB SUCCESSOR",
                "SUMMIT TO PICK LAGARDE'S REPLACEMENT AS HER TERM "
                "ENDS IN FEBRUARY.",
                draw_bank)

    # ---- wide strip: Andy Taylor
    cv.fill_rect(16, 760, 992, 124, CREAM)
    cv.rect(16, 760, 992, 124, (200, 198, 190))
    cv.fill_rect(16, 760, 992, 8, GREEN)
    draw_text(cv, 176, 782, "MUSIC", 2, GREEN)
    draw_block(cv, 176, 806,
               ["DURAN DURAN GUITARIST", "ANDY TAYLOR DIES AT 65"],
               3, INK)
    draw_text(cv, 176, 858, "'RIO' RIFF-MAKER DIES AFTER LONG CANCER BATTLE",
              2, (60, 60, 58))
    draw_guitar(cv, 28, 776, 160, 872)

    # ---- footer: also today
    cv.fill_rect(0, 896, W, 112, LGREY)
    cv.fill_rect(0, 896, W, 4, RED)
    draw_text(cv, 36, 908, "ALSO TODAY", 2, RED)
    footer_items = [
        ("N. KOREA EXPELS SWISS DIPLOMAT", 36, 938),
        ("KENYA'S LAST EBOLA PATIENT GOES HOME", 520, 938),
        ("LUKOIL TO SELL FOREIGN ASSETS", 36, 966),
        ("US CLEARS $622M F-16 KIT FOR KYIV", 520, 966),
    ]
    for text, fx, fy in footer_items:
        cv.fill_rect(fx, fy + 3, 8, 8, RED)
        draw_text(cv, fx + 16, fy, text, 2, INK)

    d = os.path.dirname(out)
    if d:
        os.makedirs(d, exist_ok=True)
    write_png(out, cv)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
