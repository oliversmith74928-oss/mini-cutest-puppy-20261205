#!/usr/bin/env python3
"""Draw the Cutest Puppy -- make.fun entry.

Original artwork drawn entirely with code (Python standard library only):
shapes, pixels and procedural drawing. No Pillow, no third-party imports,
no network. Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png,
1024x1024, deterministic (two runs are byte-identical).

Rendering: draw at 2x (2048x2048) into an RGB buffer, then downsample
2x2 for smooth edges. PNG is hand-encoded with struct + zlib.
"""
import math
import os
import struct
import zlib

W = 1024          # final image size
S = 2             # supersampling factor
RW = W * S        # render width

# ---- palette -------------------------------------------------------------
CREAM_BG_TOP = (255, 233, 201)
CREAM_BG_BOT = (255, 214, 163)
GLOW = (255, 244, 214)
GRASS = (143, 203, 122)
GRASS_DARK = (120, 186, 100)
TAN = (246, 200, 133)        # head / body fur
TAN_DARK = (232, 178, 105)
EAR_BROWN = (176, 122, 69)
EAR_INNER = (214, 158, 104)
CREAM = (255, 243, 220)      # muzzle / belly / paws
DARK = (46, 31, 20)          # eyes / nose
NOSE = (74, 47, 29)
PINK = (249, 168, 184)       # blush
TONGUE = (247, 143, 168)
BANDANA = (228, 87, 46)
WHITE = (255, 255, 255)
SHADOW = (232, 201, 160)
FLOWER_YELLOW = (255, 205, 92)
FLOWER_PINK = (255, 158, 178)
FLOWER_WHITE = (255, 250, 240)


class Canvas:
    def __init__(self):
        self.buf = bytearray(RW * RW * 3)

    def set(self, x, y, color):
        if 0 <= x < RW and 0 <= y < RW:
            i = (y * RW + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def hline(self, x0, x1, y, color):
        if y < 0 or y >= RW:
            return
        x0 = max(0, x0)
        x1 = min(RW - 1, x1)
        if x1 < x0:
            return
        i = (y * RW + x0) * 3
        r, g, b = color
        for x in range(x0, x1 + 1):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b
            i += 3

    def fill_ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = int(cx * S), int(cy * S), int(rx * S), int(ry * S)
        if rx <= 0 or ry <= 0:
            return
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.hline(cx - dx, cx + dx, cy + dy, color)

    def fill_circle(self, cx, cy, r, color):
        self.fill_ellipse(cx, cy, r, r, color)

    def fill_polygon(self, points, color):
        pts = [(int(x * S), int(y * S)) for x, y in points]
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(RW - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(math.ceil(xs[k])), int(math.floor(xs[k + 1])), y, color)

    def fill_rotated_ellipse(self, cx, cy, rx, ry, angle_deg, color, steps=72):
        a = math.radians(angle_deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(steps):
            t = 2.0 * math.pi * i / steps
            x = rx * math.cos(t)
            y = ry * math.sin(t)
            pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        self.fill_polygon(pts, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist * 2) + 1)
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            self.fill_circle(x, y, width / 2.0, color)

    def arc_points(self, cx, cy, r, a0, a1, steps=24):
        pts = []
        for i in range(steps + 1):
            t = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        return pts


def lerp(c0, c1, t):
    return tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3))


def draw_heart(cv, cx, cy, size, color):
    cv.fill_circle(cx - size * 0.32, cy - size * 0.18, size * 0.36, color)
    cv.fill_circle(cx + size * 0.32, cy - size * 0.18, size * 0.36, color)
    cv.fill_polygon([
        (cx - size * 0.62, cy - size * 0.05),
        (cx + size * 0.62, cy - size * 0.05),
        (cx, cy + size * 0.75),
    ], color)


def draw_flower(cv, cx, cy, petal, center, petal_color):
    for k in range(5):
        a = math.radians(-90 + k * 72)
        cv.fill_circle(cx + petal * 0.62 * math.cos(a),
                       cy + petal * 0.62 * math.sin(a),
                       petal * 0.55, petal_color)
    cv.fill_circle(cx, cy, petal * 0.45, center)


def draw_puppy(cv):
    # ---- warm sky background: vertical gradient -------------------------
    for y in range(RW):
        t = y / float(RW - 1)
        cv.hline(0, RW - 1, y, lerp(CREAM_BG_TOP, CREAM_BG_BOT, t))

    # soft glow behind the puppy
    for r in range(560, 0, -8):
        t = 1.0 - r / 560.0
        col = lerp(CREAM_BG_BOT, GLOW, t * 0.85)
        cv.fill_circle(512, 500, r, col)

    # ---- grass ----------------------------------------------------------
    cv.fill_ellipse(512, 1080, 760, 150, GRASS)
    cv.fill_ellipse(512, 1030, 700, 120, GRASS_DARK)
    # grass tufts
    for gx, gy, h in [(120, 985, 26), (250, 1000, 20), (900, 990, 24),
                      (700, 1005, 18), (180, 1010, 18)]:
        cv.fill_polygon([(gx - 14, gy), (gx - 4, gy - h),
                         (gx + 2, gy - h * 0.5), (gx + 8, gy - h),
                         (gx + 14, gy)], GRASS_DARK)

    # ---- floating hearts -------------------------------------------------
    draw_heart(cv, 165, 300, 42, FLOWER_PINK)
    draw_heart(cv, 880, 215, 30, FLOWER_PINK)
    draw_heart(cv, 905, 420, 22, (255, 190, 200))
    # tiny sparkles near the puppy's head
    for sx, sy, sr in [(300, 180, 8), (730, 160, 6), (760, 300, 7)]:
        cv.fill_circle(sx, sy, sr, WHITE)
        cv.fill_circle(sx, sy, sr // 2, FLOWER_YELLOW)

    # ---- ground shadow ---------------------------------------------------
    cv.fill_ellipse(512, 872, 330, 42, SHADOW)

    # ---- tail (wagging, right side) --------------------------------------
    cv.fill_rotated_ellipse(790, 760, 150, 62, -38, TAN)
    cv.fill_rotated_ellipse(838, 712, 62, 48, -38, CREAM)

    # ---- floppy ears (behind head) ---------------------------------------
    cv.fill_rotated_ellipse(215, 480, 92, 205, 24, EAR_BROWN)
    cv.fill_rotated_ellipse(215, 500, 58, 150, 24, EAR_INNER)
    cv.fill_rotated_ellipse(809, 480, 92, 205, -24, EAR_BROWN)
    cv.fill_rotated_ellipse(809, 500, 58, 150, -24, EAR_INNER)

    # ---- body ------------------------------------------------------------
    cv.fill_ellipse(512, 700, 235, 215, TAN)
    cv.fill_ellipse(512, 760, 150, 150, CREAM)          # belly
    # back paw hints
    cv.fill_ellipse(330, 845, 82, 52, TAN_DARK)
    cv.fill_ellipse(694, 845, 82, 52, TAN_DARK)

    # ---- head -------------------------------------------------------------
    cv.fill_circle(512, 415, 265, TAN)
    # forehead tuft
    cv.fill_polygon([(470, 165), (492, 120), (512, 162)], TAN_DARK)
    cv.fill_polygon([(512, 162), (534, 118), (556, 164)], TAN_DARK)

    # ---- red bandana (tied below the chin, over the chest) ------------------
    cv.fill_polygon([(340, 645), (684, 645), (512, 790)], BANDANA)
    cv.fill_circle(512, 650, 28, (200, 60, 30))
    cv.fill_circle(512, 650, 17, BANDANA)
    # white dots on the bandana
    for dx, dy in [(-60, 45), (60, 45), (0, 85), (-30, 90), (30, 90)]:
        cv.fill_circle(512 + dx, 660 + dy, 8, WHITE)

    # ---- muzzle ------------------------------------------------------------
    cv.fill_ellipse(512, 505, 155, 105, CREAM)
    # nose
    cv.fill_ellipse(512, 470, 62, 42, NOSE)
    cv.fill_ellipse(492, 458, 18, 11, WHITE)
    # mouth: two curves meeting under the nose
    pts = cv.arc_points(470, 480, 46, 15, 165)
    for i in range(len(pts) - 1):
        cv.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 9, NOSE)
    pts = cv.arc_points(554, 480, 46, 15, 165)
    for i in range(len(pts) - 1):
        cv.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 9, NOSE)
    # tongue peeking out
    cv.fill_ellipse(512, 585, 46, 52, TONGUE)
    cv.thick_line(512, 560, 512, 625, 6, (214, 90, 120))

    # ---- big round eyes ----------------------------------------------------
    for ex in (400, 624):
        cv.fill_circle(ex, 380, 58, DARK)
        cv.fill_circle(ex - 18, 362, 20, WHITE)
        cv.fill_circle(ex + 16, 392, 9, WHITE)
        # lashes
        cv.thick_line(ex - 34, 330, ex - 48, 312, 7, DARK)
        cv.thick_line(ex + 6, 324, ex + 2, 304, 7, DARK)
    # eyebrows
    cv.thick_line(362, 300, 432, 288, 10, TAN_DARK)
    cv.thick_line(592, 288, 662, 300, 10, TAN_DARK)

    # ---- blush --------------------------------------------------------------
    cv.fill_ellipse(330, 480, 48, 30, PINK)
    cv.fill_ellipse(694, 480, 48, 30, PINK)

    # ---- front paws ----------------------------------------------------------
    cv.fill_ellipse(428, 830, 78, 92, CREAM)
    cv.fill_ellipse(596, 830, 78, 92, CREAM)
    # toe lines
    for px in (428, 596):
        cv.thick_line(px - 26, 880, px - 26, 905, 5, TAN_DARK)
        cv.thick_line(px + 26, 880, px + 26, 905, 5, TAN_DARK)
    # paw pads
    cv.fill_ellipse(428, 905, 30, 14, PINK)
    cv.fill_ellipse(596, 905, 30, 14, PINK)

    # ---- toys on the grass ----------------------------------------------------
    # red ball with a white stripe
    cv.fill_circle(170, 905, 62, (228, 87, 46))
    cv.fill_ellipse(170, 905, 62, 14, WHITE)
    cv.fill_circle(152, 888, 12, WHITE)  # glossy highlight
    # bone
    cv.fill_circle(852, 918, 26, CREAM)
    cv.fill_circle(884, 918, 26, CREAM)
    cv.fill_circle(852, 950, 26, CREAM)
    cv.fill_circle(884, 950, 26, CREAM)
    cv.fill_polygon([(852, 918), (884, 918), (884, 950), (852, 950)], CREAM)

    # ---- flowers on the grass --------------------------------------------------
    draw_flower(cv, 90, 950, 22, FLOWER_YELLOW, FLOWER_WHITE)
    draw_flower(cv, 950, 960, 20, FLOWER_YELLOW, FLOWER_PINK)
    draw_flower(cv, 790, 985, 16, FLOWER_YELLOW, FLOWER_WHITE)
    draw_flower(cv, 250, 985, 16, FLOWER_YELLOW, FLOWER_PINK)


def downsample(cv):
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * RW + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += cv.buf[i]
                    g += cv.buf[i + 1]
                    b += cv.buf[i + 2]
            o = (y * W + x) * 3
            out[o] = r // 4
            out[o + 1] = g // 4
            out[o + 2] = b // 4
    return bytes(out)


def png_bytes(rgb):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ["MAKEFUN_OUTPUT_DIR"]
    cv = Canvas()
    draw_puppy(cv)
    rgb = downsample(cv)
    data = png_bytes(rgb)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
