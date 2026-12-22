"""Bi Garden's inscribed limestone, autumn bank and pond planting.

Coordinates are relative to the academy. Seen from the lawn, the stone sits
between the whitewashed ginkgo and the two drops below the pavilion.
"""

from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

from facade import strokes
from mesh import tint

# Brush paths follow the four red characters down the stone, not the
# horizontal, even-width metal letters on the library's 百年之娇 plinth.
ROOTS = (
    (  # 百
        ((0.8, 2.7, 0.7), (3, 2.8, 1.2), (12, 1.4, 1.5), (15.4, 1.8, 0.6)),
        ((8.5, 2.1, 1.5), (6.8, 5.4, 0.5)),
        ((3.6, 5.5, 1.2), (4.1, 15.6, 1.4)),
        ((3.9, 6.2, 0.8), (11.9, 4.9, 1.4), (12.6, 5.7, 1.6), (11.8, 15, 1.2)),
        ((4.3, 10.7, 0.8), (10.3, 9.4, 1.4)),
        ((4.2, 14.8, 1.1), (11.6, 13.9, 1.2)),
    ),
    (  # 年
        ((4.4, 0, 1.2), (3.8, 2.8, 1.4), (1, 6.7, 0.3)),
        ((3.4, 3.1, 0.9), (12.8, 2.1, 1.4)),
        ((3.8, 7.2, 1.1), (12.8, 6.1, 1.3)),
        ((4.2, 7.3, 1.3), (4.7, 11, 0.9)),
        ((0.6, 12.3, 0.7), (3, 11.6, 1.4), (13.5, 10, 1.4), (15.4, 10.4, 0.5)),
        ((8.8, 3, 1.2), (9, 12.4, 1.6), (8.6, 16, 0.3)),
    ),
    (  # 之
        ((6.5, 0.3, 0.8), (9.1, 2.7, 1.9)),
        ((3.1, 6.7, 0.9), (10.9, 5, 1.4), (12.3, 5.4, 1.3), (5.1, 12.5, 0.5)),
        ((0.6, 14.7, 1.1), (4.2, 11.7, 1), (9.2, 14, 1.3), (13.3, 14.8, 1.7), (16, 14.3, 0.3)),
    ),
    (  # 根
        ((0.4, 5.7, 0.7), (6.4, 4.4, 1.1)),
        ((3.6, 0.3, 1.3), (3.9, 13, 1.2), (3.6, 16, 0.4)),
        ((3.7, 5.1, 0.9), (2.3, 9.3, 1.1), (0, 12.1, 0.4)),
        ((4.2, 7.1, 0.6), (6.3, 9.2, 1.2)),
        ((7.3, 1.8, 1.1), (7.6, 14.9, 1.2), (10.9, 12.5, 0.35)),
        ((7.4, 2.2, 0.8), (13.5, 1.1, 1.1), (13.1, 7.4, 1.1)),
        ((7.5, 5.1, 0.6), (12.7, 4.3, 0.95)),
        ((7.5, 8.2, 0.8), (13.2, 7.2, 1)),
        ((14.6, 8.8, 1.2), (11.6, 11.1, 0.5)),
        ((9.1, 8.4, 0.6), (11.5, 12, 1), (15.6, 15, 1.5)),
    ),
)


def centenary_stone(f):
    """Leave a flat face for the letters between two broken, veined edges."""
    rng = Random(903)
    # Height, left and right edges, depth of the rear of the boulder.
    contour = [
        (0, -1.04, 1.14, -0.92),
        (0.66, -1, 1.08, -0.83),
        (1.19, -0.87, 1.11, -0.76),
        (1.91, -0.82, 0.99, -0.78),
        (2.48, -0.83, 0.96, -0.7),
        (2.96, -0.67, 0.81, -0.55),
        (3.23, -0.45, 0.49, -0.42),
    ]
    last = None
    for y, left, right, back in contour:
        row = [
            (left, y, 0.22),
            (left + 0.16, y, 0.45),
            (-0.35, y, 0.56),
            (0.33, y, 0.56),
            (right - 0.31, y, 0.48),
            (right - 0.1, y, 0.28),
            (right, y, -0.23),
            (right * 0.6, y, back),
            (left * 0.57, y, back + 0.05),
            (left, y, -0.35),
        ]
        rim = [
            p if i in (2, 3) else (p[0], y + rng.uniform(-0.13, 0.1), p[2] + rng.uniform(-0.08, 0.08))
            for i, p in enumerate(row)
        ]
        if last:
            for i in range(len(row)):
                tone = "#c1b8a1" if i == 3 else rng.choice(("#aaa798", "#cec8b8", "#9f9a88", "#b3b29e"))
                low = tint(tone, "#474630", max(0, 0.63 - 0.31 * y))
                f.quad(last[i - 1], rim[i - 1], rim[i], last[i], (low, tone, tone, low))
        last = rim
    for i in range(len(last)):
        f.tri(last[i - 1], last[i], (0.06, 3.47, -0.03), rng.choice(("#dad4bf", "#c6bfae", "#b5afa4")))
    if not f.detail:
        return
    # Tapered mineral streaks follow the grain, in front of the rock but
    # below the colour and shadow of the inscription.
    for i in range(41):
        x = rng.uniform(-0.33, 0.33)
        y = rng.uniform(0.45, 2.95)
        w = rng.uniform(0.012, 0.052)
        h = rng.uniform(0.09, 0.45)
        dr = rng.uniform(-0.06, 0.06)
        f.quad(
            (x - dr, y - h, 0.563),
            (x - w, y, 0.563),
            (x + dr, y + h * 0.55, 0.563),
            (x, y + 0.02, 0.563),
            rng.choice(("#b8b19e", "#d2cbb8", "#acaa96")),
        )
    for i, glyph in enumerate(ROOTS):
        strokes(f, glyph, -0.045, 2.84 - i * 0.59, 0.604, 0.54, 0.51, "#da2719", "#852f20")


def ginkgo(f):
    rng = Random(41)

    def bough(nodes, color, n=6):
        last = None
        for x, y, z, r in nodes:
            row = [f.p(x + r * cos(tau * i / n), y, z + r * sin(tau * i / n)) for i in range(n)]
            if last:
                f.m.band(last, row, color)
            last = row

    # The whitewash ends where the mature trunk divides.
    fork = (0.19, 2.46, -0.09, 0.44)
    bough([(0, 0, 0, 0.69), (0.09, 1.19, -0.02, 0.43), fork], "#e1d8bd", 9)
    bough([fork, (0.15, 3.31, 0, 0.37), (-0.13, 5.8, 0.1, 0.22), (-0.45, 8.9, 0.24, 0.05)], "#544636")
    for j in range(9):
        a = j * tau / 9
        r = 2.52 + 0.57 * sin(j * 4)
        x, z = r * cos(a) - 0.84, r * sin(a) - 0.36
        y = 6.58 + 0.82 * sin(j * 2.7)
        elbow = (x * 0.49, y - 2.38, z * 0.53, 0.108)
        bough([(0.14, 2.41, 0, 0.21), elbow, (x, y, z, 0.056)], "#584535", 5)
        for k in range(4 if f.detail else 1):
            p = a + k * 2.4
            u = x * (1 - k * 0.29) + 0.78 * cos(p) - k * 0.38
            v = z * (1 - k * 0.29) + 0.95 * sin(p)
            h = y + 0.91 * k
            if k and f.detail:
                bough([elbow, (u, h, v, 0.05)], "#725037", 4)
            tone = rng.choice(("#eead25", "#ffdb55", "#ffd333", "#feb52b", "#efbd39"))
            f.m.crown(*f.p(u, h, v), 1.47 if f.detail else 2.4, 1.85 if f.detail else 4.4, tone, 7, p)
            if not f.detail:
                continue
            # Smaller lit sprays break up the edge of the gold canopy.
            for t in range(8):
                b = p + t * pi / 4
                dx, dz = cos(b), sin(b)
                tip = f.at(u + 1.49 * dx, v + 1.49 * dz, b, lift=h + rng.uniform(-0.75, 0.62))
                tip.m.crown(*tip.p(0, 0, 0), rng.uniform(0.31, 0.63), 0.69, tone, 4, b)
                for leaf_index in range(9):
                    # A cluster of fan-shaped leaves dipping below each spray.
                    w, q = rng.uniform(0.26, 0.7), rng.uniform(-0.49, 0.22)
                    z0 = 0.31 * sin(leaf_index * 2.4)
                    leaf = tip.at(w, z0, leaf_index * 2.4, lift=q)
                    colour = rng.choice(("#ffda5e", "#e8ac1e", "#ffe080", "#ffcf4a"))
                    leaf.tri((-0.14, 0.14, -0.06), (0.17, -0.08, -0.09), (0, -0.16, 0), colour)
                    leaf.tri((-0.14, 0.14, -0.06), (0, -0.16, 0), (-0.1, -0.14, 0.17), tone)


def reeds(f, rng, height):
    for i in range(12):
        angle = i * 2.4
        leaf = f.at(0, 0, angle)
        r = height * rng.uniform(0.37, 1.1)
        h = height * rng.uniform(0.63, 1.22)
        color = rng.choice(("#bcba47", "#9dad46", "#b2c751", "#7c9c4c"))
        mid = (r * 0.47, h * 0.87, 0)
        for s in (-1, 1):
            edge = (r * 0.45, h * 0.81, 0.052 * s)
            shade = tint(color, "#4f712f", 0.36) if s == 1 else color
            leaf.tri((0, 0, 0), mid, edge, ("#536c35", color, shade))
            leaf.tri(edge, mid, (r, h * 0.56, 0), (shade, color, "#e2d771"))


def stone_bank(f):
    # A low grassy bank between the walk and the western waterfall.
    rng = Random(110)
    bank = f.at(-13.24, 4.38)
    for i in range(16):
        a, b = (i * tau / 16, (i + 1) * tau / 16)
        bank.tri(
            (0, 1.36, 0),
            (2.63 * cos(a), 0.04, 3.24 * sin(a)),
            (2.63 * cos(b), 0.04, 3.24 * sin(b)),
            ("#a8a34e", "#88984a", "#88984a"),
        )
    ginkgo(f.at(-14.12, 3.58, lift=0.47))
    centenary_stone(f.at(-12.61, 5.34, -0.23, lift=0.19))
    if not f.detail:
        return
    for j in range(19):
        x, z = -14.14 + j * 0.32, 6.9 - 0.29 * max(0, j - 4)
        if abs(x + 12.61) > 0.48:
            reeds(f.at(x, z, lift=0.2), rng, rng.uniform(0.43, 0.87))
    for j in range(11):
        z = 1.48 + j * 0.43
        f.m.crown(*f.p(-14.49, 0.94 + 0.21 * sin(j * 0.38), z), 0.61, 1.08, "#648342", 6)
    # Shaded undergrowth masks the earth below the high boardwalk.
    for _ in range(44):
        x, z = rng.uniform(-14.2, -10.25), rng.uniform(0.56, 2.95)
        y = 1.67 - 0.32 * z + rng.uniform(0.16, 0.73)
        f.m.crown(
            *f.p(x, y, z), rng.uniform(0.53, 1.1), 1.47, rng.choice(("#48743a", "#5e8136", "#80953f")), 6
        )
        reeds(f.at(x, z, lift=y + 0.3), rng, 0.8)
    # Fallen fans on the grass near the steps.
    for _ in range(112):
        x, z = rng.uniform(-14.78, -9.8), rng.uniform(9.26, 13.36)
        leaf = f.at(x, z, rng.uniform(0, tau))
        leaf.quad(
            (0, 0.108, 0),
            (0.09, 0.125, 0.06),
            (0.16, 0.112, 0),
            (0.1, 0.114, -0.06),
            rng.choice(("#e2af30", "#bbb03d", "#efc250")),
        )


def pond_life(f):
    """Floating, notched leaves and a small school of koi below the falls."""
    rng = Random(81)
    for x, z in [(-10.15, 6.74), (-6.31, 6.49), (-2.3, 5.69), (5.83, 6.26)]:
        for i in range(9):
            a = i * 2.4
            d = i**0.5 * 0.31
            r = rng.uniform(0.13, 0.24)
            leaf = f.at(x + d * cos(a), z + 0.64 * d * sin(a), a, lift=0.36 + i * 0.007)
            shade = rng.choice(("#819042", "#a7ac47", "#799444", "#cabc53"))

            def rim(k, r=r):
                return r * cos(k * tau / 12), 0.037 + 0.025 * sin(k * tau / 3), r * sin(k * tau / 12)

            for j in range(11):
                leaf.tri((0, 0, 0), rim(j), rim(j + 1), ("#475f3f", shade, shade))
                if j % 2 == 0:
                    end = rim(j)
                    leaf.tri((0, 0.004, -0.009), end, (0, 0.004, 0.009), "#dfd789")
    for x, z, yaw in [(-9, 6, 0.5), (-8.6, 6.6, 0.2), (-7.8, 6.4, -0.39), (-4.4, 5.93, 1.09), (0, 6, -0.2)]:
        fish = f.at(x, z, yaw, lift=0.346)
        body = [(-0.27, 0.022), (-0.09, 0.078), (0.06, 0.087), (0.16, 0.065), (0.22, 0.019)]
        for i, ((a, w), (b, d)) in enumerate(pairwise(body)):
            fish.quad(
                (a, 0, -w), (a, 0, w), (b, 0, d), (b, 0, -d), ("#d9722c", "#ffdb9c", "#e47938", "#ef9737")[i]
            )
        for s in (-1, 1):
            fish.tri((-0.26, 0, 0), (-0.41, 0, s * 0.104), (-0.36, 0, -s * 0.02), "#efb45b")
    for x, z in [(-13.27, 7.92), (-12.17, 8.33), (-9, 8.21), (-6.95, 8.49), (-1.1, 8.03), (7.21, 7.57)]:
        for k in range(4):
            reeds(f.at(x + 0.22 * k, z + 0.17 * sin(k * 4), lift=0.14), rng, rng.uniform(0.26, 0.61))
