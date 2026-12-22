"""Bi Garden's inscribed limestone, autumn bank and pond planting.

Coordinates are relative to the academy. Seen from the lawn, the stone sits
between the whitewashed ginkgo and the two drops below the pavilion.
"""

from itertools import pairwise
from math import cos, pi, sin, tau
from random import Random

from facade import strokes
from mesh import tint

from .garden_gate import branch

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
    """Grey, vertically striated limestone with a single dressed strip for the inscription."""
    rng = Random(903)

    def grain(u, v, t):
        return tuple(x + (y - x) * t + dz for x, y, dz in zip(u, v, (0, 0, 0.007)))

    # The summit leans to the right. The long shallow flutes follow the
    # irregular silhouette around the face rather than crossing the type.
    contour = (
        (0, -1.04, 1.18, -0.92),
        (0.76, -1.05, 1.1, -0.84),
        (1.12, -0.96, 1.12, -0.82),
        (1.9, -0.93, 1.01, -0.78),
        (2.12, -0.85, 1, -0.8),
        (2.56, -0.84, 0.97, -0.68),
        (2.86, -0.69, 0.92, -0.59),
        (3.16, -0.49, 0.77, -0.48),
    )
    last = []
    for y, left, right, back in contour:
        edges = [(left, 0.19), (-0.36, 0.56), (0.33, 0.56), (right, 0.13)]
        if f.detail:
            # Gather striations as the stone narrows, keeping the corners
            # just clear of the lettering even under the tilted summit.
            a, b = -left - 0.36, right - 0.33
            drift = 0.09 * sin(4 * y)
            edges = [
                (left, 0.19),
                (left + 0.14 * a, 0.36),
                (left + (0.35 + drift) * a, 0.39),
                (left + (0.58 + drift) * a, 0.52),
                (left + (0.81 + drift) * a, 0.48),
                (-0.36, 0.56),
                (0.33, 0.56),
                (0.33 + (0.16 + drift) * b, 0.52),
                (0.33 + (0.29 + drift) * b, 0.55),
                (0.33 + (0.45 + drift) * b, 0.47),
                (0.33 + (0.61 + drift) * b, 0.38),
                (0.33 + 0.84 * b, 0.26),
                (right, 0.13),
            ]
        edges.extend(((right, -0.26), (right * 0.62, back), (left * 0.54, back + 0.05), (left, -0.26)))
        rim = []
        for x, depth in edges:
            if depth == 0.56:
                point = (x, y, depth)
                tone = "#a6a49b"
            else:
                point = (
                    x + rng.uniform(-0.008, 0.008),
                    y + rng.uniform(-0.09, 0.09),
                    depth + rng.uniform(-0.04, 0.04),
                )
                tone = rng.choice(("#99988f", "#bab6a9", "#a7a59b", "#ababa4"))
            rim.append((point, tint(tone, "#444739", max(0, 0.71 - 0.55 * y))))
        if last:
            for i in range(len(rim)):
                points, shades = zip(last[i - 1], rim[i - 1], rim[i], last[i])
                f.quad(*points, shades)
                if f.detail and i in (2, 4, 8, 9, 10):
                    # Thin quartz veins follow the same diagonal as each
                    # facet instead of standing off the side of the stone.
                    a, b, c, d = points
                    f.quad(
                        grain(a, c, 0.24), grain(b, c, 0.37), grain(a, c, 0.51), grain(a, d, 0.37), "#c4c2b4"
                    )
        last = rim
    for i in range(len(last)):
        f.tri(last[i - 1][0], last[i][0], (0.22, 3.52, 0.17), (last[i - 1][1], last[i][1], "#d6d1c6"))
    if not f.detail:
        return
    # Light and dark mineral ribbons fork and taper along the face, below
    # the shadow and colour of the red lettering.
    for i in range(76):
        x = rng.uniform(-0.31, 0.29)
        y = rng.uniform(0.64, 2.88)
        w = rng.uniform(0.012, 0.047)
        h = rng.uniform(0.15, 0.59)
        dr = rng.uniform(-0.04, 0.04)
        f.quad(
            (x - dr, y - h, 0.567),
            (x - w, y, 0.567),
            (x + dr, y + h * 0.46, 0.567),
            (x, y + 0.02, 0.567),
            rng.choice(("#9c998f", "#c4c1af", "#88887b", "#d2cdbc")),
        )
    for i, glyph in enumerate(ROOTS):
        strokes(f, glyph, -0.045, 2.84 - i * 0.59, 0.604, 0.54, 0.51, "#da2719", "#852f20")


def ginkgo_spray(f, rng, x, y, z, size):
    """Bright, notched fans along the margins of a denser spray."""
    angle = rng.uniform(0, tau)
    tone = rng.choice(("#f8bf1a", "#ffdf3e", "#ffd62f", "#efc33c", "#ffde4a"))
    f.m.crown(*f.p(x, y, z), size, size * 1.25, tone, 6, angle)
    for j in range(7):
        a = angle + j * tau / 7
        r = size * rng.uniform(0.78, 1.02)
        tip = f.at(x + r * cos(a), z + r * sin(a), a, lift=y + size * rng.uniform(-0.41, 0.08))
        f.m.crown(*tip.p(0, 0, 0), 0.43 * size, 0.56 * size, tone, 4, a)
        for k in range(13):
            t = k * 2.4
            u, v = 0.42 * cos(t), 0.42 * sin(t)
            fan = tip.at((0.09 + u) * size, v * size, t + 0.85, lift=rng.uniform(-0.34, 0.23))
            w = rng.uniform(0.068, 0.167)
            shade = rng.choice(("#ffe470", "#fdc539", "#e8a916", "#ffe996"))
            # Vary the pitch and tilt so that both edges catch the light.
            drop, tilt = rng.uniform(0.22, 0.84) * w, rng.uniform(-0.86, 0.86) * w
            root = (0, drop, -0.6 * w)
            notch = (0, -0.95 * drop, 0.82 * w)
            fan.tri(root, (-w, -drop - tilt, w), notch, (tone, shade, shade))
            fan.tri(root, notch, (w, -drop + tilt, w), (tone, shade, shade))


def ginkgo(f):
    """A short whitewashed bole and spreading, low-forked scaffold limbs."""
    rng = Random(41)
    last = []
    n = 17 if f.detail else 6
    for x, y, z, radius, tone in (
        (0, -0.28, 0, 0.61, "#68624a"),
        (0, 0.06, 0, 0.57, "#91845d"),
        (0, 0.31, 0, 0.54, "#cec5ad"),
        (-0.02, 0.88, -0.04, 0.49, "#dbd3c6"),
        (-0.04, 1.58, -0.02, 0.48, "#e4e0d6"),
        (-0.04, 1.63, -0.02, 0.51, "#4e3d2e"),
        (0.05, 1.96, -0.1, 0.57, "#553b2a"),
        (0, 2.53, -0.12, 0.37, "#554333"),
        (0.17, 3.17, -0.19, 0.27, "#453423"),
    ):
        row = []
        for i in range(n):
            a = tau * i / n
            r = radius * (1 + 0.11 * sin(5 * a + y))
            point = (x + r * cos(a), y + 0.074 * sin(3 * a), z + r * sin(a))
            shade = tint(tone, "#3c3322", 0.11 * (1 + cos(7 * a - y)))
            row.append((point, shade))
        if last:
            for i in range(n):
                points, shades = zip(last[i - 1], row[i - 1], row[i], last[i])
                f.quad(*points, shades)
        last = row
    # A few broad, bent limbs fan above the rail. Keep the lower branches
    # behind the wall eaves on the left, and short of the pavilion on the right.
    for i, (start, elbow, fork, top) in enumerate(
        (
            (
                (-0.17, 1.72, 0, 0.27),
                (-0.92, 2.39, -0.36, 0.19),
                (-2.49, 3.68, -1.86, 0.13),
                (-3.73, 5.41, -3.46, 0.04),
            ),
            (
                (-0.11, 2, 0.03, 0.29),
                (-1.23, 3.29, -0.07, 0.24),
                (-2.17, 4.65, -0.97, 0.17),
                (-2.87, 6.9, -1.22, 0.05),
            ),
            (
                (0, 1.99, 0.16, 0.21),
                (0.44, 2.95, 0.54, 0.15),
                (0.03, 4.27, 1.27, 0.1),
                (0.17, 5.97, 2.19, 0.06),
            ),
            (
                (0.12, 1.7, -0.17, 0.21),
                (1.03, 2.69, -0.83, 0.17),
                (1.64, 3.95, -1.15, 0.11),
                (1.99, 5.57, -1.78, 0.04),
            ),
            (
                (0.22, 2.37, 0, 0.23),
                (0.93, 3.29, 0.11, 0.19),
                (1.95, 4.19, 0.69, 0.14),
                (2.35, 6.43, 0.8, 0.06),
            ),
            (
                (0, 2.66, -0.18, 0.23),
                (-0.31, 4.03, -0.82, 0.17),
                (0.16, 5.05, -1.28, 0.13),
                (0.45, 7.37, -2.16, 0.06),
            ),
            (
                (0.1, 2.78, -0.19, 0.27),
                (0.26, 4.23, 0.12, 0.21),
                (-0.41, 5.49, 0.26, 0.17),
                (-0.63, 8.23, -0.38, 0.06),
            ),
        )
    ):
        branch(f, [start, elbow, fork, top], 7 if f.detail else 5)
        x, y, z, _ = top
        if not f.detail:
            f.m.crown(*f.p(x, y, z), 2.23, 3.7, "#ffd343", 6, i)
            continue
        ginkgo_spray(f, rng, x, y, z, 1.54)
        for s in (-1, 1):
            a = 1.32 * i + pi * (s + 1) / 2
            u, v = x + 1.32 * cos(a), z + 1.48 * sin(a)
            h = y - rng.uniform(0.41, 1.25)
            mid = (fork[0] * 0.46 + u * 0.54, h - 0.68, fork[2] * 0.42 + v * 0.58, 0.065)
            branch(f, [(*fork[:3], 0.093), mid, (u, h, v, 0.031)], 4)
            # A few thinner side shoots catch light in the gap below the leaves.
            for j in range(3):
                t = 0.11 + 0.28 * j
                a0, h0, b0 = (a * (1 - t) + b * t for a, b in zip(elbow[:3], fork[:3]))
                dx = rng.uniform(0.23, 0.92) * s
                dz = rng.uniform(-0.98, 0.98)
                branch(
                    f,
                    [
                        (a0, h0, b0, 0.057),
                        (a0 + dx, h0 + 0.62, b0 + dz, 0.029),
                        (a0 + 1.41 * dx, h0 + 1.5, b0 + dz * 1.33, 0.012),
                    ],
                    4,
                )
            ginkgo_spray(f, rng, u, h, v, 1.11)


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
    """A continuous bank from the stairs to the water, sloping down from the deck."""
    rng = Random(110)

    def ground(z):
        return 2.21 - 0.31 * z

    shoreline = (
        (1.08, -10.29, "#5c6939"),
        (3.72, -9.84, "#79843d"),
        (5.91, -10.93, "#919448"),
        (7.08, -13.4, "#9ca559"),
    )
    for (z, x, top), (v, u, low) in pairwise(shoreline):
        f.quad(
            (-14.92, ground(z), z),
            (x, ground(z), z),
            (u, ground(v), v),
            (-14.92, ground(v), v),
            (top, top, low, low),
        )
        for a, b in ((x, u), (-14.92, -14.92)):
            f.quad((a, ground(z), z), (b, ground(v), v), (b, 0, v), (a, 0, z), "#626937")
    z, x, _ = shoreline[0]
    f.quad((-14.92, ground(z), z), (x, ground(z), z), (x, 0, z), (-14.92, 0, z), "#626937")
    ginkgo(f.at(-14.31, 5.01, lift=0.68))
    centenary_stone(f.at(-12.61, 5.34, -0.23, lift=0.19))
    if not f.detail:
        return
    # Contact shadows follow the same inclined plane as the lawn.
    for x, z, rx, rz in ((-14.31, 5.01, 0.61, 0.96), (-12.61, 5.34, 1.42, 1.09)):
        rim = []
        for j in range(13):
            a = j * tau / 13
            v = z + rz * sin(a)
            rim.append((x + rx * cos(a), ground(v) + 0.009, v))
        for j in range(len(rim)):
            f.tri(rim[j - 1], rim[j], (x, ground(z) + 0.009, z), ("#848942", "#848942", "#373b23"))
    # The low hedge behind the trunk leaves the whitewash and inscription clear.
    for _ in range(35):
        x, z = rng.uniform(-14.47, -10.47), rng.uniform(1.14, 2.36)
        y = ground(z) + rng.uniform(0.16, 0.59)
        f.m.crown(
            *f.p(x, y, z), rng.uniform(0.42, 0.97), 1.47, rng.choice(("#345536", "#496333", "#628142")), 5
        )
    # Taller blades behind the rock and shorter tufts in front of it.
    for j in range(23):
        x, z = -14.44 + j * 0.21, 6.76 - 0.21 * max(0, j - 6)
        if abs(x + 12.61) > 0.77:
            reeds(
                f.at(x, z, lift=ground(z) - 0.06),
                rng,
                rng.uniform(0.37, 0.59) if z > 5.1 else rng.uniform(0.46, 1.05),
            )
    for x, z in ((-13.68, 5.78), (-13.41, 6.19), (-13.04, 6.29), (-12, 6.11)):
        reeds(f.at(x, z, lift=ground(z) - 0.03), rng, 0.31)
    # Shed leaves continue below the whitewashed trunk and across the lawn.
    for j in range(216):
        if j < 124:
            x, z = rng.uniform(-14.83, -12.59), rng.uniform(2.54, 6.57)
            y = ground(z) + 0.018
        else:
            x, z = rng.uniform(-14.78, -9.8), rng.uniform(9.26, 13.36)
            y = 0.108
        r = rng.uniform(0.036, 0.086)
        leaf = f.at(x, z, rng.uniform(0, tau), lift=y)
        leaf.quad(
            (0, 0, 0),
            (r, 0.036, r),
            (r * 1.56, 0.023, 0),
            (r, 0.036, -r),
            rng.choice(("#e2af30", "#ddd367", "#efc250")),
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
