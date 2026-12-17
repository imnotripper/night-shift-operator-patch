"""Night Shift Operator: retro-futuristic mission patch.

Stdlib-only PNG renderer (the grader has no Pillow): draws the patch with
scanline/stamp primitives on a 2048x2048 supersampled canvas, box-downsamples
to 1024x1024, and encodes PNG with zlib+struct. Writes /output/entry.png
(or argv[1] if given).

Design: pale-gold crescent moon over a teal visor-eye pill on a navy disc,
dashed orbit with a gold satellite, 60-tick instrument dial in the gold rim,
and stroke-font lettering (NIGHT SHIFT / OPERATOR 03:00) drawn at 2x so it
stays crisp at patch size.
"""
import math
import os
import struct
import sys
import zlib

S = 2048            # supersample canvas (2x, for crisp edges + lettering)
OUT = 1024          # final entry size: 1024x1024, well under the 1 MiB cap
K = S / OUT         # scale factor for design coords (1024 space)

NAVY_BG = (7, 11, 30)
NAVY = (13, 22, 54)
NAVY_DEEP = (9, 15, 40)
GOLD = (245, 178, 49)
GOLD_PALE = (252, 211, 106)
TEAL = (45, 212, 191)
TEAL_DARK = (20, 140, 132)
WHITE = (245, 248, 255)

buf = bytearray(S * S * 3)


def put(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i:i + 3] = bytes(c)


def fill_rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * K), int(y0 * K), int(x1 * K), int(y1 * K)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(S, y1)):
        i = (y * S + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def fill_circle(cx, cy, r, c):
    cx, cy, r = cx * K, cy * K, r * K
    for y in range(int(cy - r), int(cy + r) + 1):
        if not 0 <= y < S:
            continue
        dy = y - cy
        dx = math.sqrt(max(0.0, r * r - dy * dy))
        x0, x1 = int(cx - dx), int(cx + dx)
        row = bytes(c) * (x1 - x0 + 1)
        i = (y * S + x0) * 3
        buf[i:i + len(row)] = row


def ring(cx, cy, r, w, c):
    cx, cy, r, w = cx * K, cy * K, r * K, w * K
    ro, ri = r + w / 2, r - w / 2
    for y in range(int(cy - ro), int(cy + ro) + 1):
        if not 0 <= y < S:
            continue
        dy = y - cy
        if abs(dy) > ro:
            continue
        dxo = math.sqrt(ro * ro - dy * dy)
        dxi = math.sqrt(max(0.0, ri * ri - dy * dy)) if abs(dy) < ri else 0.0
        for x0, x1 in ((int(cx - dxo), int(cx - dxi)), (int(cx + dxi), int(cx + dxo))):
            if x1 < x0:
                continue
            row = bytes(c) * (x1 - x0 + 1)
            i = (y * S + x0) * 3
            buf[i:i + len(row)] = row


def fill_ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * K, cy * K, rx * K, ry * K
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < S:
            continue
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        x0, x1 = int(cx - dx), int(cx + dx)
        row = bytes(c) * (x1 - x0 + 1)
        i = (y * S + x0) * 3
        buf[i:i + len(row)] = row


def stamp(cx, cy, r, c):
    fill_circle(cx, cy, r, c)


def thick_line(x0, y0, x1, y1, w, c):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * K / 2))
    for i in range(steps + 1):
        t = i / steps
        stamp(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def polyline(pts, w, c):
    for a, b in zip(pts, pts[1:]):
        thick_line(a[0], a[1], b[0], b[1], w, c)


def rounded_rect(x0, y0, x1, y1, r, c):
    fill_rect(x0 + r, y0, x1 - r, y1, c)
    fill_rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_circle(cx, cy, r, c)


def sparkle(cx, cy, r, c):
    # 4-point star: two tapered diamonds via stacked rows
    for i in range(int(-r * K), int(r * K) + 1):
        t = abs(i) / (r * K)
        half = max(1.0, (1 - t) ** 2 * r * K * 0.28)
        y = int(cy * K) + i
        if 0 <= y < S:
            x0 = int(cx * K - half)
            row = bytes(c) * int(2 * half)
            j = (y * S + x0) * 3
            buf[j:j + len(row)] = row
    for i in range(int(-r * K), int(r * K) + 1):
        t = abs(i) / (r * K)
        half = max(1.0, (1 - t) ** 2 * r * K * 0.28)
        x = int(cx * K) + i
        if 0 <= x < S:
            for y in range(int(cy * K - half), int(cy * K + half)):
                if 0 <= y < S:
                    put(x, y, c)


# --- stroke font, grid 4 wide x 6 tall -------------------------------------
def arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


GLYPHS = {
    'N': [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    'I': [[(2, 0), (2, 6)], [(0.6, 0), (3.4, 0)], [(0.6, 6), (3.4, 6)]],
    'G': [arc(2, 3, 1.9, 3, -45, -335), [(2.3, 3.3), (4, 3.3)], [(4, 3.3), (4, 5.3)]],
    'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    'T': [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    'S': [[(3.8, 1.2), (2.8, 0.2), (1.2, 0.2), (0.2, 1.4), (0.6, 2.7),
           (3.4, 3.5), (3.8, 4.8), (2.8, 5.9), (1.0, 5.9), (0.1, 4.9)]],
    'F': [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3.2, 3)]],
    'O': [arc(2, 3, 2, 3, 0, 360, 24)],
    'P': [[(0, 6), (0, 0), (2.9, 0)], arc(2.9, 1.6, 1.1, 1.6, -90, 90), [(2.9, 3.2), (0, 3.2)]],
    'E': [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3.2, 3)]],
    'R': [[(0, 6), (0, 0), (2.9, 0)], arc(2.9, 1.6, 1.1, 1.6, -90, 90),
          [(2.9, 3.2), (0, 3.2)], [(2.2, 3.2), (4, 6)]],
    'A': [[(0, 6), (2, 0), (4, 6)], [(0.9, 3.9), (3.1, 3.9)]],
    '0': [arc(2, 3, 1.8, 3, 0, 360, 24)],
    '3': [[(0.4, 0.6), (2.4, 0.1), (3.8, 1.2), (3.2, 2.7), (1.8, 3.0),
           (3.2, 3.3), (3.8, 4.8), (2.4, 5.9), (0.4, 5.4)]],
    ':': [],
    '·': [],
    ' ': [],
}


def text_width(s, size, spacing):
    return len(s) * (size * 4 / 6 + spacing) - spacing


def draw_text(s, cx, y_top, size, c, spacing=None, weight=None):
    """size = cap height in design px. Stroke font, centred on cx."""
    if spacing is None:
        spacing = size * 0.22
    if weight is None:
        weight = size * 0.16
    unit = size / 6
    x = cx - text_width(s, size, spacing) / 2
    for ch in s:
        if ch == ':':
            fill_circle(x + 2 * unit, y_top + size * 0.32, weight * 0.62, c)
            fill_circle(x + 2 * unit, y_top + size * 0.72, weight * 0.62, c)
        elif ch == '·':
            fill_circle(x + 2 * unit, y_top + size * 0.52, weight * 0.62, c)
        else:
            for stroke in GLYPHS.get(ch, []):
                polyline([(x + px * unit, y_top + py * unit) for px, py in stroke], weight, c)
        x += size * 4 / 6 + spacing


def render():
    fill_rect(0, 0, OUT, OUT, NAVY_BG)
    # faint background stars outside the patch
    for x, y, r in ((70, 90, 3), (950, 70, 3), (90, 940, 3), (960, 950, 3),
                    (150, 520, 2), (880, 500, 2), (512, 36, 2)):
        fill_circle(x, y, r, (90, 110, 170))

    cx = cy = 512
    fill_circle(cx, cy, 462, GOLD)          # outer gold rim
    fill_circle(cx, cy, 444, NAVY)          # patch field
    # dial ticks between rim and inner ring
    for i in range(60):
        a = math.radians(i * 6)
        long_tick = i % 5 == 0
        r0, r1 = (416, 438) if long_tick else (424, 438)
        thick_line(cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                   cx + r1 * math.cos(a), cy + r1 * math.sin(a),
                   5 if long_tick else 3, GOLD if long_tick else TEAL_DARK)
    ring(cx, cy, 408, 5, TEAL)

    # stars / sparkles inside
    sparkle(292, 238, 26, WHITE)
    sparkle(738, 222, 20, GOLD_PALE)
    sparkle(768, 428, 16, WHITE)
    sparkle(252, 452, 15, TEAL)
    for x, y in ((360, 180), (660, 300), (300, 350), (700, 150)):
        fill_circle(x, y, 5, WHITE)

    # crescent moon
    fill_circle(462, 378, 152, GOLD_PALE)
    fill_circle(552, 340, 138, NAVY)
    # small crater dots on the lit limb
    fill_circle(392, 330, 13, GOLD)
    fill_circle(372, 428, 9, GOLD)

    # orbit ellipse around the moon (dashed, tilted), drawn before moon
    tilt = math.radians(-18)
    for i in range(90):
        if i % 6 in (4, 5):
            continue
        a0 = 2 * math.pi * i / 90
        a1 = 2 * math.pi * (i + 1) / 90
        pts = []
        for a in (a0, a1):
            ex, ey = 238 * math.cos(a), 82 * math.sin(a)
            pts.append((500 + ex * math.cos(tilt) - ey * math.sin(tilt),
                        372 + ex * math.sin(tilt) + ey * math.cos(tilt)))
        thick_line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], 6, TEAL)
    # satellite on the orbit
    sa = math.radians(-24)
    ex, ey = 238 * math.cos(sa), 82 * math.sin(sa)
    sx = 500 + ex * math.cos(tilt) - ey * math.sin(tilt)
    sy = 372 + ex * math.sin(tilt) + ey * math.cos(tilt)
    fill_circle(sx, sy, 17, GOLD)
    fill_circle(sx, sy, 8, NAVY)

    # robot ear caps
    fill_circle(276, 595, 26, GOLD)
    fill_circle(748, 595, 26, GOLD)
    fill_circle(276, 595, 12, NAVY)
    fill_circle(748, 595, 12, NAVY)
    # visor-eye pill
    rounded_rect(288, 548, 736, 642, 47, TEAL)
    rounded_rect(288, 548, 736, 642, 47, TEAL)  # ensure solid
    # scan lines on the visor, either side of the pupil
    for x0, x1 in ((322, 418), (606, 702)):
        for yy in (578, 595, 612):
            thick_line(x0, yy, x1, yy, 6, TEAL_DARK)
    fill_ellipse(512, 595, 56, 36, NAVY_DEEP)   # pupil
    fill_circle(532, 582, 10, WHITE)            # glint

    # lettering
    draw_text("NIGHT SHIFT", 512, 684, 62, WHITE, spacing=9)
    draw_text("OPERATOR · 03:00", 512, 774, 43, GOLD, spacing=7)

    # status lights
    for x, c in ((462, TEAL), (512, GOLD), (562, WHITE)):
        fill_circle(x, 884, 9, c)


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        for x in range(OUT):
            r = g = b = 0
            for dy in (0, 1):
                base = ((2 * y + dy) * S + 2 * x) * 3
                r += buf[base] + buf[base + 3]
                g += buf[base + 1] + buf[base + 4]
                b += buf[base + 2] + buf[base + 5]
            i = (y * OUT + x) * 3
            out[i], out[i + 1], out[i + 2] = r // 4, g // 4, b // 4
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * OUT * 3:(y + 1) * OUT * 3] for y in range(OUT))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    render()
    path = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    write_png(path, downsample())


if __name__ == "__main__":
    main()
