#!/usr/bin/env python3
"""The Great Croissant Rescue: a tiny hamster hauls a giant croissant.

Deterministic, standard-library-only raster painter. Draws the wordless
comedy scene -- a determined hamster in a red scarf dragging an enormous
golden croissant on a checkered cloth across a cozy kitchen counter,
crumb trail behind -- supersampled 2x to a 1024x1024 PNG.
No text, captions or sound-effect lettering anywhere.
"""
import math
import os
import random
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)
rng = random.Random(38275)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def row_fill(y, x0, x1, c, a=255):
    if y < 0 or y >= S:
        return
    x0 = max(0, x0)
    x1 = min(S - 1, x1)
    if x1 < x0:
        return
    if a >= 255:
        base = (y * S + x0) * 3
        buf[base:base + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)
    else:
        ia = 255 - a
        for x in range(x0, x1 + 1):
            i = (y * S + x) * 3
            buf[i] = (c[0] * a + buf[i] * ia) // 255
            buf[i + 1] = (c[1] * a + buf[i + 1] * ia) // 255
            buf[i + 2] = (c[2] * a + buf[i + 2] * ia) // 255


def rect(x, y, w, h, c, a=255):
    for yy in range(int(y * SS), int((y + h) * SS)):
        row_fill(yy, int(x * SS), int((x + w) * SS) - 1, c, a)


def vgrad(x, y, w, h, top, bot):
    for yy in range(int(y * SS), int((y + h) * SS)):
        t = (yy - y * SS) / max(1.0, h * SS)
        row_fill(yy, int(x * SS), int((x + w) * SS) - 1, lerp(top, bot, t))


def ellipse(cx, cy, rx, ry, c, a=255):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        row_fill(yy, int(cx - dx), int(cx + dx), c, a)


def circle(cx, cy, r, c, a=255):
    ellipse(cx, cy, r, r, c, a)


def poly(pts, c, a=255):
    P = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in P]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(P)):
            x1, y1 = P[i]
            x2, y2 = P[(i + 1) % len(P)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            row_fill(yy, int(nodes[i]), int(nodes[i + 1]), c, a)


def stamp(cx, cy, r, c, a=255):
    circle(cx, cy, r, c, a)


def line(x1, y1, x2, y2, w, c, a=255):
    d = math.hypot(x2 - x1, y2 - y1)
    steps = max(2, int(d / max(1.0, w * 0.32)))
    for i in range(steps + 1):
        t = i / steps
        stamp(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c, a)


def bez(pts, t):
    if len(pts) == 3:
        (x1, y1), (x2, y2), (x3, y3) = pts
        return ((1 - t) ** 2 * x1 + 2 * (1 - t) * t * x2 + t * t * x3,
                (1 - t) ** 2 * y1 + 2 * (1 - t) * t * y2 + t * t * y3)
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = pts
    return ((1 - t) ** 3 * x1 + 3 * (1 - t) ** 2 * t * x2
            + 3 * (1 - t) * t * t * x3 + t ** 3 * x4,
            (1 - t) ** 3 * y1 + 3 * (1 - t) ** 2 * t * y2
            + 3 * (1 - t) * t * t * y3 + t ** 3 * y4)


def curve(pts, w0, w1, c, a=255):
    n = 90
    for i in range(n + 1):
        t = i / n
        x, y = bez(pts, t)
        stamp(x, y, (w0 + (w1 - w0) * t) / 2, c, a)


def arc(cx, cy, rx, ry, a0, a1, w, c, alpha=255):
    n = max(12, int(abs(a1 - a0) * 44))
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        stamp(cx + rx * math.cos(t), cy + ry * math.sin(t), w / 2, c, alpha)


def glow(cx, cy, r, c, strength=80):
    for rr in range(int(r), 10, -12):
        a = int(strength * (1 - rr / r) ** 1.7) + 3
        ellipse(cx, cy, rr, rr * 0.85, c, min(110, a))


# ---------------------------------------------------------------- scene
def kitchen():
    # warm plaster wall + sage tile backsplash
    vgrad(0, 0, W, 620, (250, 228, 196), (240, 204, 162))
    for ty in range(408, 620, 54):
        for tx in range(0, 1024, 92):
            off = 46 if (ty // 54) % 2 else 0
            rect(tx + off - 44, ty, 86, 48, (168, 188, 164))
            rect(tx + off - 44, ty, 86, 8, (188, 206, 182))
    rect(0, 400, W, 10, (196, 150, 104))
    # morning window, right: sun, hills, curtains, herb pots on sill
    rect(716, 52, 264, 330, (140, 96, 62))
    vgrad(734, 70, 228, 294, (255, 240, 196), (250, 206, 140))
    circle(884, 150, 44, (255, 246, 204))
    circle(884, 150, 34, (255, 238, 168))
    poly([(734, 364), (734, 300), (820, 252), (900, 300), (900, 364)],
         (168, 188, 140))
    poly([(848, 364), (848, 316), (920, 276), (962, 316), (962, 364)],
         (140, 170, 120))
    rect(840, 70, 13, 294, (140, 96, 62))
    rect(734, 206, 228, 12, (140, 96, 62))
    for x0 in (700, 946):
        for i in range(4):
            curve([(x0 + i * 10, 40), (x0 + i * 13 - 6, 210),
                   (x0 + i * 8, 396)], 16, 12, (206, 110, 84))
        rect(x0 - 4, 36, 52, 18, (186, 92, 70))
    line(692, 38, 1004, 38, 8, (110, 74, 48))
    rect(706, 382, 284, 18, (156, 108, 68))
    for px in (756, 836, 920):  # herb pots
        poly([(px - 26, 382), (px + 26, 382), (px + 19, 342),
              (px - 19, 342)], (190, 106, 72))
        rect(px - 28, 332, 56, 14, (204, 122, 84))
        for ang in (-2.2, -1.7, -1.2, -0.7):
            ex, ey = px + 44 * math.cos(ang), 336 + 44 * math.sin(ang)
            curve([(px, 336), ((px + ex) / 2, (336 + ey) / 2 - 8), (ex, ey)],
                  9, 4, (96, 150, 88))
            ellipse(ex, ey, 15, 8, (116, 172, 100))
    # open shelf, left: jars, mugs, tiny plant, stacked plates
    rect(36, 238, 392, 16, (156, 108, 68))
    rect(36, 238, 392, 6, (182, 132, 86))
    for jx, body, lid in [(64, (244, 226, 196), (190, 106, 72)),
                          (140, (226, 196, 160), (140, 96, 62)),
                          (216, (238, 214, 178), (168, 188, 164))]:
        rect(jx, 140, 62, 98, body)
        rect(jx, 140, 62, 20, lid)
        ellipse(jx + 31, 196, 19, 24, (252, 244, 228), 170)
        for _ in range(12):
            circle(jx + rng.uniform(8, 54), rng.uniform(210, 232),
                   rng.uniform(2.4, 4.4), (196, 150, 104), 190)
    for mx, mc in [(306, (206, 110, 84)), (362, (120, 160, 170))]:
        rect(mx, 182, 48, 56, mc)
        arc(mx + 52, 210, 15, 19, -1.4, 1.4, 9, mc)
        rect(mx, 182, 48, 10, (252, 244, 228))
    rect(36, 392, 330, 15, (156, 108, 68))
    for i in range(5):  # stacked plates
        ellipse(112, 384 - i * 17, 62, 13, (250, 246, 238))
        ellipse(112, 380 - i * 17, 62, 12, (236, 228, 214))
    for bx, bc in [(222, (168, 188, 164)), (286, (244, 204, 140))]:
        poly([(bx - 34, 360), (bx + 34, 360), (bx + 24, 392),
              (bx - 24, 392)], bc)
        ellipse(bx, 360, 34, 9, (252, 248, 240))
    # hanging rail with pans and utensils, centre-left
    line(452, 120, 692, 120, 8, (110, 74, 48))
    for hx, kind in [(486, 0), (548, 1), (606, 0), (660, 1)]:
        line(hx, 120, hx, 150, 5, (90, 62, 42))
        if kind == 0:
            circle(hx, 206, 52, (84, 92, 100))
            circle(hx, 206, 42, (116, 126, 134))
            circle(hx, 206, 30, (92, 102, 110))
            ellipse(hx - 16, 186, 15, 9, (190, 200, 206), 190)
        else:
            rect(hx - 6, 150, 12, 74, (156, 108, 68))
            ellipse(hx, 248, 21, 27, (196, 202, 206))
            ellipse(hx, 248, 13, 19, (164, 172, 178))
    # pendant lamp over the counter, warm pool of light
    line(512, 0, 512, 66, 6, (90, 62, 42))
    poly([(438, 140), (586, 140), (548, 66), (476, 66)], (206, 110, 84))
    poly([(438, 140), (586, 140), (574, 116), (450, 116)], (186, 92, 70))
    ellipse(512, 142, 74, 14, (252, 224, 160))
    glow(512, 190, 230, (255, 214, 140), 66)
    # sunlight shaft from the window
    poly([(760, 120), (950, 180), (700, 760), (420, 700)],
         (255, 236, 182), 40)
    for _ in range(44):
        t = rng.random()
        circle(880 - t * 330 + rng.uniform(-50, 50),
               190 + t * 480 + rng.uniform(-36, 36),
               rng.uniform(1.6, 3.4), (255, 248, 216), 150)


def counter():
    # butcher-block counter top, front face, cupboards below
    poly([(0, 618), (1024, 618), (1024, 700), (0, 700)], (222, 176, 122))
    poly([(0, 618), (1024, 618), (1024, 640), (0, 640)], (240, 200, 148))
    for i in range(9):
        line(i * 128 + 6, 622, i * 128 - 44, 698, 4, (196, 148, 96), 160)
    for _ in range(60):  # wood grain flecks
        x, y = rng.uniform(10, 1014), rng.uniform(626, 692)
        line(x, y, x + rng.uniform(18, 52), y + rng.uniform(-2, 2), 3,
             (206, 160, 106), 130)
    rect(0, 700, W, 26, (172, 126, 78))
    vgrad(0, 726, W, 298, (150, 168, 146), (122, 142, 122))
    for i in range(4):
        dx = 36 + i * 252
        rect(dx, 756, 212, 226, (138, 156, 134))
        rect(dx + 16, 772, 180, 194, (150, 168, 146))
        circle(dx + 178, 872, 10, (196, 150, 84))
        circle(dx + 178, 872, 5, (160, 116, 60))
    # step stool the hamster climbed, leaning on the cupboards
    poly([(120, 1024), (196, 780), (238, 780), (196, 1024)], (172, 126, 78))
    poly([(330, 1024), (300, 780), (342, 780), (402, 1024)], (156, 112, 68))
    for sy, sx0, sx1 in [(830, 182, 316), (908, 160, 344), (986, 138, 372)]:
        poly([(sx0, sy), (sx1, sy), (sx1 + 12, sy + 24), (sx0 - 12, sy + 24)],
             (196, 148, 96))
        poly([(sx0, sy), (sx1, sy), (sx1 + 4, sy + 9), (sx0 - 4, sy + 9)],
             (222, 176, 122))
    # checkered towel hanging from a cupboard knob
    poly([(618, 800), (716, 800), (708, 972), (626, 972)], (250, 244, 232))
    for i in range(3):
        rect(634 + i * 28, 800, 14, 168, (206, 84, 72))
    for j in range(4):
        rect(622, 826 + j * 38, 90, 12, (206, 84, 72))
    rect(618, 800, 98, 16, (236, 228, 214))
    # woven rug strip along the floor
    poly([(0, 1024), (0, 982), (1024, 982), (1024, 1024)], (206, 110, 84))
    for i in range(16):
        poly([(i * 66, 1024), (i * 66 + 33, 984), (i * 66 + 66, 1024)],
             (226, 150, 104))
    # flour dust + scattered crumbs across the worktop
    for _ in range(90):
        x, y = rng.uniform(24, 1000), rng.uniform(632, 696)
        circle(x, y, rng.uniform(1.8, 4.2), (252, 246, 232), 150)


def checkered_cloth():
    # the cloth sled under the croissant, trailing to the right
    cloth = [(468, 676), (952, 660), (986, 700), (500, 722)]
    poly(cloth, (250, 244, 232))
    for i in range(9):
        x = 500 + i * 54
        poly([(x, 674 - i * 1.6), (x + 27, 673 - i * 1.6),
              (x + 34, 716 - i * 1.2), (x + 7, 717 - i * 1.2)],
             (206, 84, 72), 215)
    for j in range(2):
        y = 686 + j * 18
        poly([(472, y), (962, y - 14), (972, y + 2), (482, y + 16)],
             (206, 84, 72), 170)
    # frayed leading edge the hamster grips via the rope
    for i in range(6):
        line(472, 680 + i * 7, 446 - rng.uniform(0, 14), 684 + i * 7, 5,
             (250, 244, 232))


def croissant():
    # giant croissant: fat centre, tapered curled ends, layered segments
    cx, cy = 724, 540
    ellipse(cx + 10, cy + 138, 252, 34, (120, 76, 44), 110)
    # body silhouette, crescent leaning right
    body = [(512, 596), (540, 500), (624, 424), (736, 398), (848, 428),
            (930, 506), (946, 588), (896, 648), (780, 676), (648, 672),
            (556, 640)]
    poly(body, (196, 118, 52))
    # segment lobes, darkest at the curled tips
    lobes = [(556, 592, 62, 68, (214, 140, 66)),
             (638, 534, 86, 102, (228, 158, 76)),
             (736, 506, 102, 120, (240, 176, 92)),
             (834, 536, 86, 98, (228, 158, 76)),
             (904, 592, 58, 64, (214, 140, 66))]
    for lx, ly, rx, ry, c in lobes:
        ellipse(lx, ly, rx, ry, c)
    # toasted tops + glossy highlights
    for lx, ly, rx, ry, c in lobes:
        ellipse(lx - rx * 0.12, ly - ry * 0.42, rx * 0.72, ry * 0.5,
                (248, 196, 116), 215)
        ellipse(lx - rx * 0.3, ly - ry * 0.58, rx * 0.4, ry * 0.24,
                (254, 226, 164), 220)
    # segment grooves
    for gx, gy, tilt in [(600, 556, 0.95), (688, 520, 0.5), (788, 522, -0.5),
                         (870, 560, -0.95)]:
        curve([(gx - 34 * tilt, gy - 88), (gx + 22, gy - 6),
               (gx + 30 * tilt, gy + 92)], 10, 10, (186, 112, 54), 200)
        curve([(gx - 34 * tilt + 13, gy - 84), (gx + 33, gy - 6),
               (gx + 30 * tilt + 13, gy + 88)], 6, 6, (254, 222, 156), 180)
    # flaky layer lines following the curve of the pastry
    for k in range(3):
        arc(cx, cy + 34 + k * 10, 188 - k * 30, 112 - k * 17,
            math.pi * 1.16, math.pi * 1.84, 5, (214, 142, 70), 120)
    for _ in range(34):  # baked speckles + loose flakes
        ang = rng.uniform(-2.8, -0.3)
        rr = rng.uniform(60, 205)
        x = cx + rr * math.cos(ang)
        y = cy + 22 + rr * 0.58 * math.sin(ang)
        circle(x, y, rng.uniform(2.2, 4.4), (196, 122, 60), 130)
    for _ in range(22):
        x, y = rng.uniform(540, 930), rng.uniform(640, 694)
        poly([(x, y), (x + rng.uniform(8, 18), y + 3),
              (x + rng.uniform(2, 10), y + 8)], (240, 186, 110))
    # curled tips
    arc(548, 600, 34, 30, 0.4, 5.4, 17, (206, 128, 58))
    arc(912, 600, 32, 28, -2.2, 2.8, 17, (206, 128, 58))
    # warm steam / fresh-baked aroma curls
    for ox in (-90, 10, 104):
        curve([(cx + ox, cy - 132), (cx + ox - 18, cy - 168),
               (cx + ox + 14, cy - 202), (cx + ox - 4, cy - 228)],
              8, 12, (252, 246, 236), 54)


def hamster():
    # tiny hero, leaning back at 40 degrees, hauling the rope
    hx, hy = 318, 552
    ellipse(hx + 16, hy + 66, 104, 20, (120, 76, 44), 110)
    # braced hind feet, toes dug in
    ellipse(hx - 62, hy + 58, 34, 16, (244, 196, 160))
    ellipse(hx + 30, hy + 64, 36, 16, (244, 196, 160))
    for fx in (hx - 88, hx - 74, hx + 4, hx + 18):
        line(fx, hy + 62, fx - 12, hy + 72, 6, (226, 168, 132))
    # round body tilted back, golden-brown with cream belly
    ellipse(hx, hy, 76, 86, (196, 132, 76))
    ellipse(hx - 14, hy - 30, 56, 56, (222, 164, 102))
    ellipse(hx + 20, hy + 30, 48, 50, (252, 238, 214))
    ellipse(hx + 6, hy + 46, 32, 32, (254, 246, 228))
    # braced feet in front of the body, toes dug into the counter
    ellipse(hx - 56, hy + 76, 32, 15, (244, 196, 160))
    ellipse(hx + 46, hy + 78, 34, 15, (244, 196, 160))
    for fx in (hx - 80, hx - 66, hx + 24, hx + 38):
        line(fx, hy + 80, fx - 12, hy + 90, 6, (226, 168, 132))
    # back stripe + fur tufts
    arc(hx - 6, hy - 4, 76, 70, math.pi * 0.95, math.pi * 1.75, 20,
        (168, 104, 56), 200)
    for tx, ty, ang in [(hx - 78, hy - 30, 2.6), (hx - 84, hy + 8, 3.0),
                        (hx - 66, hy - 62, 2.2)]:
        poly([(tx, ty), (tx + 30 * math.cos(ang), ty + 30 * math.sin(ang)),
              (tx + 16, ty + 16)], (196, 132, 76))
    # stubby tail
    circle(hx - 82, hy + 44, 17, (252, 238, 214))
    # ears, flattened with effort
    circle(hx - 44, hy - 72, 27, (196, 132, 76))
    circle(hx - 44, hy - 72, 16, (244, 180, 168))
    circle(hx + 40, hy - 78, 27, (196, 132, 76))
    circle(hx + 40, hy - 78, 16, (244, 180, 168))
    # puffed cheeks, full of determination (and maybe a crumb)
    ellipse(hx - 52, hy + 6, 34, 30, (238, 188, 130))
    ellipse(hx + 58, hy + 2, 36, 32, (238, 188, 130))
    ellipse(hx - 56, hy - 4, 18, 13, (250, 216, 168), 210)
    ellipse(hx + 52, hy - 8, 18, 13, (250, 216, 168), 210)
    # squeezed-shut straining eyes (><), brows up
    line(hx - 48, hy - 46, hx - 24, hy - 32, 9, (66, 44, 32))
    line(hx - 24, hy - 32, hx - 48, hy - 18, 9, (66, 44, 32))
    line(hx + 54, hy - 48, hx + 30, hy - 34, 9, (66, 44, 32))
    line(hx + 30, hy - 34, hx + 54, hy - 20, 9, (66, 44, 32))
    line(hx - 50, hy - 56, hx - 16, hy - 64, 8, (140, 92, 52))
    line(hx + 16, hy - 64, hx + 52, hy - 58, 8, (140, 92, 52))
    # nose, whiskers, gritted teeth
    ellipse(hx + 4, hy - 14, 11, 8, (226, 130, 128))
    for side in (-1, 1):
        for k in range(3):
            curve([(hx + side * 26, hy - 8 + k * 8),
                   (hx + side * 66, hy - 16 + k * 11),
                   (hx + side * 104, hy - 12 + k * 14)],
                  4, 2, (120, 92, 70), 190)
    rect(hx - 12, hy + 16, 30, 20, (252, 250, 244))
    line(hx + 3, hy + 16, hx + 3, hy + 36, 4, (200, 180, 160))
    curve([(hx - 22, hy + 14), (hx + 3, hy + 8), (hx + 28, hy + 14)],
          7, 7, (140, 84, 60))
    ellipse(hx - 62, hy + 26, 16, 10, (246, 168, 148), 180)
    ellipse(hx + 70, hy + 22, 16, 10, (246, 168, 148), 180)
    # red rescue scarf, streaming behind
    curve([(hx - 48, hy + 40), (hx - 124, hy + 22), (hx - 190, hy + 44)],
          19, 11, (206, 64, 56))
    curve([(hx - 44, hy + 54), (hx - 112, hy + 52), (hx - 170, hy + 74)],
          15, 8, (186, 52, 48))
    for i in range(4):
        line(hx - 190, hy + 38 + i * 6, hx - 210, hy + 42 + i * 6, 5,
             (206, 64, 56))
    arc(hx + 2, hy + 22, 56, 40, math.pi * 0.12, math.pi * 0.88, 22,
        (206, 64, 56))
    circle(hx + 52, hy + 52, 15, (186, 52, 48))
    # front paws gripping the rope over one shoulder
    curve([(hx + 56, hy + 30), (hx + 104, hy + 2), (hx + 132, hy - 34)],
          30, 22, (222, 164, 102))
    circle(hx + 134, hy - 38, 19, (244, 196, 160))
    curve([(hx + 30, hy + 52), (hx + 86, hy + 34), (hx + 120, hy - 2)],
          28, 20, (210, 150, 92))
    circle(hx + 122, hy - 6, 18, (244, 196, 160))
    for px, py in [(hx + 134, hy - 38), (hx + 122, hy - 6)]:
        for dx in (-9, 0, 9):
            line(px + dx, py - 12, px + dx, py + 4, 4, (206, 158, 120))
    # sweat drops flying off
    for sx, sy, r in [(hx - 108, hy - 84, 11), (hx + 96, hy - 104, 9),
                      (hx - 136, hy - 30, 8)]:
        poly([(sx, sy - r * 1.7), (sx + r, sy + r * 0.4),
              (sx - r, sy + r * 0.4)], (150, 210, 240))
        circle(sx, sy + r * 0.4, r, (150, 210, 240))
        circle(sx - r * 0.35, sy, r * 0.36, (226, 246, 255))


def rope_and_trail():
    # taut rope: hamster paws -> cloth sled -> looped round the croissant
    curve([(452, 514), (536, 522), (606, 562)], 11, 11, (150, 110, 72))
    curve([(440, 546), (526, 566), (600, 606)], 11, 11, (150, 110, 72))
    for t in [i / 14 for i in range(15)]:  # rope twist marks
        x, y = bez([(452, 514), (536, 522), (606, 562)], t)
        line(x - 5, y - 6, x + 5, y + 6, 4, (120, 84, 52))
        x, y = bez([(440, 546), (526, 566), (600, 606)], t)
        line(x - 5, y - 6, x + 5, y + 6, 4, (120, 84, 52))
    circle(606, 584, 16, (132, 94, 60))  # knot at the croissant's tip
    circle(606, 584, 9, (164, 124, 82))
    # crumb trail + tiny paw prints showing the journey so far
    for i in range(26):
        t = i / 25
        x = 150 + t * 330 + rng.uniform(-16, 16)
        y = 688 - t * 22 + rng.uniform(-9, 9)
        r = rng.uniform(3, 8)
        poly([(x, y), (x + r * 1.7, y + r * 0.5), (x + r * 0.6, y + r)],
             (232, 172, 102))
    for i in range(7):
        x = 120 + i * 52
        y = 660 + (i % 2) * 26
        ellipse(x, y, 11, 8, (196, 148, 96), 170)
        for dx in (-9, 0, 9):
            circle(x + dx, y - 11, 4.4, (196, 148, 96), 170)
    # effort motion lines behind the hamster
    for y, ln in [(520, 74), (566, 96), (616, 84)]:
        line(196 - ln, y, 196, y, 8, (206, 150, 96), 170)
    # empty plate it was stolen from + jam jar + butter dish, far left
    ellipse(96, 652, 84, 24, (250, 246, 238))
    ellipse(96, 648, 84, 23, (236, 228, 214))
    ellipse(96, 648, 58, 15, (250, 246, 238))
    for _ in range(14):
        circle(96 + rng.uniform(-46, 46), 648 + rng.uniform(-9, 9),
               rng.uniform(2.4, 5), (232, 172, 102))
    rect(196, 574, 52, 66, (206, 64, 72))
    rect(192, 560, 60, 16, (240, 232, 216))
    ellipse(222, 606, 15, 19, (250, 220, 214), 190)
    rect(262, 612, 76, 14, (250, 246, 238))
    poly([(272, 612), (282, 584), (318, 584), (328, 612)], (252, 226, 150))
    # mug of cocoa with marshmallows, right foreground
    rect(906, 612, 74, 82, (120, 160, 170))
    arc(984, 652, 20, 26, -1.4, 1.4, 11, (120, 160, 170))
    ellipse(943, 612, 37, 11, (140, 92, 62))
    for mx, my in [(926, 606), (948, 602), (964, 608)]:
        ellipse(mx, my, 11, 8, (252, 248, 242))
    curve([(930, 592), (918, 556), (934, 524)], 8, 12, (252, 246, 236), 66)
    curve([(958, 592), (970, 556), (956, 526)], 8, 12, (252, 246, 236), 54)
    # stray berries rolling away
    for bx, by in [(420, 690), (866, 700), (150, 700)]:
        circle(bx, by, 13, (120, 70, 130))
        circle(bx - 4, by - 5, 4.4, (196, 160, 210))
        ellipse(bx + 6, by - 13, 8, 4, (96, 150, 88))


def vignette():
    for i in range(24):
        a = int(3.0 * i)
        rect(0, 0, W, 6, (84, 50, 30), a)
        rect(0, W - 6 - i * 2, W, 6, (84, 50, 30), a)
        rect(0, 0, 6, W, (84, 50, 30), a)
        rect(W - 6 - i * 2, 0, 6, W, (84, 50, 30), a)


def save_png(path):
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        r0 = (2 * y) * S * 3
        r1 = (2 * y + 1) * S * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            raw.append((buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2)
            raw.append((buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1]
                        + buf[i1 + 4]) >> 2)
            raw.append((buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2]
                        + buf[i1 + 5]) >> 2)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    if len(png) > 1048576:
        raise SystemExit("PNG exceeds 1 MiB gate: %d bytes" % len(png))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    kitchen()
    counter()
    checkered_cloth()
    croissant()
    rope_and_trail()
    hamster()
    vignette()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    print("wrote", out, save_png(out), "bytes")


if __name__ == "__main__":
    main()
