#!/usr/bin/env python3
"""A friendly robot trying to bake: 1024x1024 PNG, pure stdlib.

No PIL: pixels are painted into a bytearray and encoded by hand
(zlib + struct, one IDAT, filter 0 rows).
"""
import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        half = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
        rect(cx - half, y, cx + half + 1, y + 1, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rrect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                    (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
        circle(cx, cy, r, color)


def line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               width // 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = 90
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
               width // 2, color)


def gradient(top, bottom):
    for y in range(H):
        t = y / (H - 1)
        color = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                      for i in range(3))
        rect(0, y, W, y + 1, color)


def draw():
    # Warm kitchen wall and floor.
    gradient((252, 222, 168), (238, 164, 102))
    rect(0, 800, W, H, (166, 96, 58))
    for x in range(0, W, 128):
        rect(x, 800, x + 4, H, (140, 78, 46))
    rect(0, 792, W, 806, (120, 66, 38))

    # Window with morning sun, top left.
    rrect(56, 64, 330, 380, 26, (255, 248, 230))
    rrect(78, 86, 308, 358, 18, (168, 216, 235))
    circle(248, 150, 42, (255, 205, 84))
    ellipse(150, 300, 86, 30, (255, 255, 255))
    ellipse(238, 322, 70, 24, (244, 250, 252))
    rect(186, 86, 200, 358, (255, 248, 230))
    rect(78, 214, 308, 228, (255, 248, 230))

    # Shelf with jars, top right.
    rect(660, 250, 972, 268, (140, 84, 48))
    for jx, jc in ((690, (232, 120, 96)), (790, (120, 184, 140)),
                   (890, (240, 196, 92))):
        rrect(jx, 160, jx + 64, 250, 12, jc)
        rect(jx + 8, 146, jx + 56, 164, (110, 66, 40))
        circle(jx + 32, 205, 14, (255, 244, 214))

    # Oven with a glowing window, right side.
    rrect(700, 470, 972, 880, 30, (84, 78, 92))
    rrect(724, 496, 948, 556, 16, (64, 58, 74))
    for kx in (768, 836, 904):
        circle(kx, 526, 17, (214, 206, 220))
        circle(kx, 526, 6, (84, 78, 92))
    rrect(734, 588, 938, 800, 22, (52, 44, 58))
    rrect(756, 610, 916, 778, 16, (255, 140, 54))
    ellipse(836, 724, 66, 34, (255, 196, 92))
    ellipse(836, 738, 40, 20, (255, 226, 150))
    rect(724, 828, 948, 846, (64, 58, 74))

    # Counter the robot stands behind.
    rect(40, 852, 690, 882, (188, 120, 70))
    rect(40, 882, 690, H, (150, 90, 52))
    for x in (180, 360, 540):
        rect(x, 882, x + 5, H, (128, 74, 42))

    # Robot body: round, mint and cream, wearing an apron.
    ellipse(400, 884, 216, 24, (120, 66, 40))  # soft shadow on counter
    ellipse(400, 712, 196, 190, (146, 205, 190))
    rrect(300, 590, 500, 876, 46, (255, 250, 238))
    rect(300, 590, 500, 626, (244, 160, 140))
    circle(400, 700, 34, (244, 120, 130))
    ellipse(400, 716, 30, 26, (244, 120, 130))
    circle(400, 700, 12, (255, 214, 218))

    # Neck and head.
    rect(368, 500, 432, 560, (120, 170, 162))
    circle(212, 386, 34, (120, 170, 162))
    circle(588, 386, 34, (120, 170, 162))
    circle(212, 386, 16, (244, 196, 92))
    circle(588, 386, 16, (244, 196, 92))
    circle(400, 386, 186, (250, 244, 228))
    ellipse(400, 398, 148, 126, (52, 62, 84))

    # Sleepy-happy glowing face.
    ellipse(338, 382, 26, 34, (126, 232, 220))
    ellipse(462, 382, 26, 34, (126, 232, 220))
    circle(346, 368, 8, (255, 255, 255))
    circle(470, 368, 8, (255, 255, 255))
    arc(400, 420, 44, 25, 155, 13, (126, 232, 220))
    ellipse(292, 440, 30, 16, (250, 150, 150))
    ellipse(508, 440, 30, 16, (250, 150, 150))

    # Chef hat: three puffs over a band.
    circle(302, 196, 72, (255, 255, 255))
    circle(400, 158, 86, (255, 255, 255))
    circle(498, 196, 72, (255, 255, 255))
    rrect(272, 216, 528, 286, 24, (248, 244, 236))
    rect(272, 262, 528, 286, (232, 224, 210))

    # Arms reaching forward to the tray.
    line(248, 660, 196, 770, 52, (146, 205, 190))
    line(552, 660, 606, 770, 52, (146, 205, 190))
    circle(192, 776, 34, (250, 244, 228))
    circle(610, 776, 34, (250, 244, 228))

    # Baking tray with cookies and one proud muffin.
    rrect(150, 756, 652, 812, 18, (196, 200, 210))
    rrect(150, 756, 652, 776, 10, (226, 230, 238))
    for cx in (238, 356, 566):
        ellipse(cx, 748, 52, 26, (222, 164, 96))
        for dx, dy in ((-24, -6), (4, -14), (26, -4), (-6, 4)):
            circle(cx + dx, 748 + dy, 7, (110, 66, 40))
    rect(438, 716, 506, 762, (244, 160, 140))
    ellipse(472, 716, 52, 34, (250, 205, 140))
    circle(472, 686, 13, (226, 84, 96))

    # Steam curls rising off the fresh bake.
    for sx in (300, 472, 580):
        for s in range(46):
            t = s / 45
            x = sx + int(22 * math.sin(t * math.pi * 2.2))
            y = 690 - int(t * 120)
            circle(x, y, 7, (255, 248, 236))


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def output_dir() -> Path:
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return Path(env)
    if Path("/output").is_dir():
        return Path("/output")
    return Path("output")


def main() -> None:
    draw()
    png = encode_png()
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(png)
    print(f"entry.png written: {W}x{H}, {len(png)} bytes, fresh from the oven")


if __name__ == "__main__":
    main()
