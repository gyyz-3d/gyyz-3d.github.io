"""Nanming Square pool and its two red timber bridges. South is local +z."""

from itertools import pairwise
from math import cos, pi, sin, sqrt, tau
from random import Random

WATER = 0.729
NORTH_RISE = 0.8
RED, DARK, GLAZE = "#b62b2e", "#802124", "#d35546"


def timber(f, x, z, y, end, top, w, h, color, highlight):
    """A continuous beam between two z stations. Ends are buried in the joints."""
    l, r = x - w / 2, x + w / 2
    f.quad((r, y, z), (l, y, z), (l, top, end), (r, top, end), highlight)
    f.quad((l, y - h, z), (r, y - h, z), (r, top - h, end), (l, top - h, end), DARK)
    for u in (l, r):
        f.quad((u, y, z), (u, top, end), (u, top - h, end), (u, y - h, z), color)


def bridge(f):
    """Timber deck, paired curved stringers, and six bays of crossed braces."""

    def height(z):
        return 1.57 - 0.57 * (z / 3.06) ** 2

    bays = 6 if f.detail else 4
    stations = [-3.06 + 6.12 * i / bays for i in range(bays + 1)]
    for s in (-1, 1):
        x = 1.17 * s
        for z in stations:
            y = height(z)
            f.box(x, y + 0.505, z, 0.16, 1.05, 0.16, RED)
            if f.detail:
                f.box(x, y + 1.09, z, 0.171, 0.144, 0.171, "#bf3734")
                f.tile(x, y + 1.166, z, 0.152, 0.152, GLAZE)
        for a, b in pairwise(stations):
            y, t = height(a), height(b)
            if f.detail:
                timber(f, x, a, y + 0.95, b, t + 0.95, 0.123, 0.124, RED, GLAZE)
                timber(f, x, a, y + 0.265, b, t + 0.265, 0.103, 0.119, "#9b2529", "#c6423b")
                # Offset the two braces by half their thickness to lap at the crossing.
                for sign, u, v in ((1, 0.88, 0.23), (-1, 0.23, 0.88)):
                    timber(f, x + sign * 0.026, a, y + u, b, t + v, 0.052, 0.066, RED, "#c9453b")
            else:
                for u, v in ((0.95, 0.95), (0.88, 0.16), (0.16, 0.88)):
                    f.quad((x, y + u, a), (x, t + v, b), (x, t + v - 0.1, b), (x, y + u - 0.1, a), RED)
                f.quad(
                    (x - 0.07, y + 0.95, a),
                    (x + 0.07, y + 0.95, a),
                    (x + 0.07, t + 0.95, b),
                    (x - 0.07, t + 0.95, b),
                    GLAZE,
                )

    planks = ("#bb5141", "#be4939", "#c45b48", "#b44a3e")
    for bay, (a, b) in enumerate(pairwise(stations)):
        if not f.detail:
            timber(f, 0, a, height(a), b, height(b), 2.6, 0.24, DARK, "#bf5946")
            continue
        for i in range(3):
            z, end = a + i * 0.34, a + (i + 1) * 0.34
            y, t = height(z), height(end)
            for x in (-1.09, 1.09):
                timber(f, x, z, y - 0.074, end, t - 0.074, 0.225, 0.206, "#952226", RED)
            f.quad(
                (-1.3, y - 0.075, z),
                (1.3, y - 0.075, z),
                (1.3, t - 0.075, end),
                (-1.3, t - 0.075, end),
                DARK,
            )
            for j in (0, 1):
                u, v = z + j * 0.17, z + (j + 1) * 0.17
                h, k = height(u), height(v)
                tone = planks[(bay * 6 + i * 2 + j) % len(planks)]
                f.quad((-1.3, k, v), (1.3, k, v), (1.3, h, u), (-1.3, h, u), tone)
                f.tile(0, h + 0.006, u, 2.6, 0.014, "#73332a")
                for x in (-1.3, 1.3):
                    f.quad((x, h, u), (x, k, v), (x, k - 0.075, v), (x, h - 0.075, u), RED)

    # The plaza end lands directly on the high bank. Only the street end has steps.
    f.box(0, 0.958, -3.44, 2.6, 0.084, 0.76, "#a44336")
    if f.detail:
        for i in range(1, 5):
            f.tile(0, 1.006, -3.06 - 0.152 * i, 2.6, 0.014, "#74322c")
    f.box(0, 0.56, 3.44, 2.6, 0.88, 0.76, "#a44336")
    steps = 7 if f.detail else 3
    depth, rise = (6.05 - 3.82) / steps, 0.88 / steps
    for i in range(steps):
        z, y = 3.82 + depth * (i + 1), 1 - rise * i
        f.tile(0, y, z - depth / 2, 2.6, depth, "#c15c48")
        f.face(0, y - rise / 2, z, 2.6, rise, "#9d4034")
        for x in (-1.3, 1.3):
            f.quad((x, 0.12, z), (x, 0.12, z - depth), (x, y, z - depth), (x, y, z), DARK)
        if f.detail:
            f.face(0, y - 0.017, z + 0.006, 2.6, 0.034, "#d87258")
    if f.detail:
        for i in range(1, 5):
            f.tile(0, 1.006, 3.06 + 0.152 * i, 2.6, 0.014, "#74322c")


def north_bank(f):
    """Paving meets the stone coping and gently grades back into the square."""
    y, ground = 0.12 + NORTH_RISE, 0.124
    edge, back, foot = -3.06, -9.25, -17.25
    w = 13
    f.tile(0, y, (edge + back) / 2, 2 * w, edge - back, "#dad5c9")
    f.quad((-w, y, back), (w, y, back), (w, ground, foot), (-w, ground, foot), "#ded9ce")
    for s in (-1, 1):
        # Let the sides fall away outside the bridge paths.
        x, end = s * w, s * 18.5
        f.quad((x, y, edge), (x, y, back), (end, ground, back), (end, ground, edge), "#d7d2c7")
        f.tri((x, y, back), (x, ground, foot), (end, ground, back), "#d9d4c9")
        f.tri((x, y, edge), (x, 0.12, edge), (end, 0.12, edge), "#a7a397")
    if not f.detail:
        return
    # Preserve the square's paired red inlays over the grade break.
    for i in range(-25, 26):
        x = i / 2
        f.tile(x, y + 0.007, (edge + back) / 2, 0.022, edge - back, "#b4aea7")
        f.quad(
            (x, y + 0.007, back),
            (x + 0.021, y + 0.007, back),
            (x + 0.021, ground + 0.007, foot),
            (x, ground + 0.007, foot),
            "#b4aea7",
        )
    for i in range(28):
        z = back + i * 0.5 - 7.74
        level = y - max(0, back - z) * (y - ground) / (back - foot)
        f.tile(0, level + 0.014, z, 2 * w, 0.022, "#b5afa5")
    for s in (-1, 1):
        x = 12.3 * s
        f.quad(
            (x, y + 0.022, back),
            (x + 0.13 * s, y + 0.022, back),
            (x + 0.13 * s, ground + 0.022, foot),
            (x, ground + 0.022, foot),
            "#b58476",
        )
        f.tile(x + 0.065 * s, y + 0.022, back + 1.66, 0.13, 3.32, "#b58476")
    f.tile(0, y - (back + 13.75) * (y - ground) / (back - foot) + 0.035, -13.75, 26, 0.13, "#b58476")


def basin(f):
    f.box(0, 0.418, 0, 26, 0.613, 6.12, "#6a6d6a")
    # The bronze sculpture sits over a dark channel between two bright shallows.
    deep, edge = "#078996", "#59e0c6"
    f.tile(0, WATER, 1.34, 25.24, 2.68, (edge, deep, deep, edge))
    f.tile(0, WATER, -1.34, 25.24, 2.68, (deep, edge, edge, deep))
    for s in (-1, 1):
        for wall, length in (
            (f.at(0, s * 2.68, pi if s == 1 else 0), 26),
            (f.at(s * 12.62, 0, pi * s / 2), 5.36),
        ):
            wall.box(0, 0.781, -0.19, length, 0.148, 0.38, "#3683a6")
            wall.box(0, 0.888, -0.19, length, 0.076, 0.401, "#c7c5bc")
            if f.detail:
                wall.face(0, 0.837, 0.006, length, 0.027, "#2c627b")
                wall.face(0, 0.779, 0.006, length, 0.012, "#8caebc")
                for i in range(1, int(length / 0.2)):
                    wall.face(i * 0.2 - length / 2, 0.788, 0.01, 0.011, 0.124, "#77a1b0")
                for i in range(1, int(length)):
                    wall.tile(i - length / 2, 0.931, -0.19, 0.019, 0.395, "#948e84")
        f.tile(10.75 * s, 0.733, 0, 2.8, 5.36, "#317370")
        if not f.detail:
            continue
        f.tile(10.85 * s, 0.737, 0, 2.34, 5.36, "#255c60")
        for z in (-2.59, 2.59):
            f.tile(6.38 * s, 0.736, z, 12.45, 0.17, "#398b8c")
        rng = Random(161 + s)
        for _ in range(132):
            x, z = rng.uniform(0.5, 12.12), rng.uniform(-2.52, 2.52)
            w, d = rng.uniform(0.11, 0.46), rng.uniform(0.012, 0.053)
            if x > 9.33:
                color = rng.choice(("#376e70", "#478784", "#385f61"))
            elif x > 8.83:
                color = rng.choice(("#98766a", "#386e6b"))
            else:
                color = rng.choice(("#65b9b1", "#438e8d", "#95d9ca", "#68b1a1"))
            x *= s
            f.tri((x - w, 0.743, z), (x + w, 0.743, z + d), (x + w / 4, 0.743, z - d), color)


def spray(f, seed):
    """A spherical manifold of steel spokes and fine falling fans of spray."""
    rng = Random(seed)
    hub = 1.6
    if not f.detail:
        for stem in (f, f.at(0, 0, pi / 2)):
            stem.face(0, 1.16, 0, 0.082, 0.89, "#716f62")
        for i in range(8):
            arm = f.at(0, 0, i * pi / 4)
            y = 1.7 + 0.27 * sin(i * 2.4)
            arm.tri((0, hub, 0), (0.48, y, -0.074), (0.48, y, 0.074), "#b3af9f")
            arm.quad(
                (0.48, y, -0.074), (0.48, y, 0.074), (0.77, WATER, 0.13), (0.77, WATER, -0.13), "#c5e7e4"
            )
        return
    f.m.cyl(*f.p(0, 1.16, 0), 0.035, 0.89, "#878778", 6)
    f.m.crown(*f.p(0, hub, 0), 0.086, 0.165, "#8a7e67", 5)
    # Evenly distribute spokes over a sphere, leaving a gap around the stem.
    for i in range(36):
        a = i * 2.39996
        arm = f.at(0, 0, a)
        dy = 1 - (i + 0.5) / 19
        r, y = 0.48 * sqrt(1 - dy * dy), hub + 0.48 * dy
        arm.quad((0, hub, -0.012), (0, hub, 0.012), (r, y, 0.012), (r, y, -0.012), "#938775")
        dx, dh = dy * 0.011, r * 0.023
        arm.quad(
            (-dx, hub + dh, 0), (dx, hub - dh, 0), (r + dx, y - dh, 0), (r - dx, y + dh, 0), "#d0c9b7"
        )
        speed = rng.uniform(0.23, 0.44)
        fall = y + speed * dy - WATER
        x = r
        for j in range(1, 6):
            t = j / 5
            u = r + speed * t
            v = hub + 0.48 * dy + speed * dy * t - fall * t * t
            if j < 4 or rng.random() < 0.65:
                w = 0.011 + t * 0.008
                arm.quad(
                    (x, y, -w),
                    (x, y, w),
                    (u, v, w),
                    (u, v, -w),
                    rng.choice(("#c5e7e4", "#f4fffa", "#96d6d9")),
                )
            x, y = u, v
        for _ in range(4):
            t = rng.random()
            x = r + speed * t + rng.uniform(-0.07, 0.08)
            y = hub + 0.48 * dy + speed * dy * t - fall * t * t
            z = rng.uniform(-0.12, 0.12)
            arm.tri((x, y + 0.035, z), (x, y, z + 0.019), (x + 0.019, y, z - 0.016), "#eefdf7")
    for r in (0.71, 0.86, 1.04):
        for i in range(16):
            a, b = i * tau / 16, (i + rng.uniform(0.4, 1)) * tau / 16
            f.quad(
                (r * cos(a), 0.753, r * sin(a)),
                (r * cos(b), 0.753, r * sin(b)),
                ((r - 0.035) * cos(b), 0.753, (r - 0.035) * sin(b)),
                ((r - 0.02) * cos(a), 0.753, (r - 0.02) * sin(a)),
                "#afe4dd",
            )


def cycad(f, pot, angle):
    base, top = (0.74, 1.5) if pot else (0.51, 1.04)
    if not f.detail:
        f.box(0, (top + base) / 2, 0, 0.23, top - base, 0.23, "#624932")
        if pot:
            f.box(0, 0.43, 0, 0.75, 0.62, 0.75, "#947255")
        for i in range(8):
            leaf = f.at(0, 0, angle + i * 2.4)
            leaf.tri((0, top, 0), (1.08, top + 0.25, 0), (0.45, top + 0.5, -0.34), "#416239")
            leaf.tri((0, top, 0), (0.55, top + 0.66, 0.22), (0.6, top + 0.91, 0), "#668649")
        return

    if pot:
        # Flared glazed planter with a rolled lip and a narrow gold band.
        profile = [(0.12, 0.29), (0.2, 0.36), (0.66, 0.43), (0.69, 0.46), (0.75, 0.46)]
        for i in range(10):
            u, v = tau * i / 10, tau * (i + 1) / 10
            for ((a, r), (b, s)), color in zip(
                pairwise(profile), ("#63503b", "#896048", "#c9a26a", "#694c35")
            ):
                f.quad(
                    (r * cos(u), a, r * sin(u)),
                    (s * cos(u), b, s * sin(u)),
                    (s * cos(v), b, s * sin(v)),
                    (r * cos(v), a, r * sin(v)),
                    color,
                )
            f.tri(
                (0, 0.75, 0),
                (0.46 * cos(v), 0.75, 0.46 * sin(v)),
                (0.46 * cos(u), 0.75, 0.46 * sin(u)),
                "#483827",
            )
    f.m.cyl(*f.p(0, (top + base) / 2, 0), 0.145, top - base, "#60452f", 7)
    f.m.crown(*f.p(0, top - 0.16, 0), 0.217, 0.5, "#785032", 7)
    for i in range(34):
        leaf = f.at(0, 0, angle + i * 2.39996)
        t = i / 34
        length = 1.23 - 0.66 * t * t
        lift = 1.05 * t + 0.05 * sin(i * 1.7)
        mid = (length * 0.52, top + 0.32 + lift * 0.5, 0)
        tip = (length, top - 0.16 + lift, 0)
        for s, color in ((1, "#43683a"), (-1, "#577d3b")):
            edge = (mid[0], mid[1] - 0.071, 0.156 * s)
            leaf.tri((0, top, 0), mid, edge, "#355933")
            leaf.tri(mid, tip, edge, color if i < 25 else "#78933d")


def south_bank(f):
    # Inclined white stone between the planted beds. The inscription is illegible.
    f.quad(
        (-3.15, 0.923, 3.06), (-3.15, 0.235, 6.05), (3.15, 0.235, 6.05), (3.15, 0.923, 3.06), "#f6f3e7"
    )
    f.face(0, 0.1775, 6.05, 6.3, 0.115, "#beb7a4")
    for s in (-1, 1):
        x = 3.15 * s
        f.quad((x, 0.12, 3.06), (x, 0.923, 3.06), (x, 0.235, 6.05), (x, 0.12, 6.05), "#d1cbbd")
        f.box(s * 6.25, 0.32, 4.555, 6.2, 0.41, 2.99, "#928b75")
        f.box(s * 6.25, 0.675, 4.56, 6.16, 0.38, 2.94, "#507733")
        if f.detail:
            for i in range(1, 4):
                x = s * 1.56 * i / 2
                f.quad(
                    (x, 0.929, 3.06),
                    (x, 0.241, 6.05),
                    (x + 0.014, 0.241, 6.05),
                    (x + 0.014, 0.929, 3.06),
                    "#dad8cd",
                )
            for i in range(13):
                x = s * (3.42 + i * 0.47)
                f.face(x, 0.311, 6.06, 0.45, 0.277, "#aaa591")
                for dz, color in ((-1, "#658143"), (1, "#7a953e")):
                    z = 4.56 + dz * 1.14
                    y = 0.94 + 0.019 * sin(i * 4.3)
                    a, b = x - 0.235, x + 0.235
                    f.quad(
                        (a, 0.867, z - dz * 0.34), (b, 0.867, z - dz * 0.34), (b, y, z), (a, y, z), color
                    )
                    f.quad(
                        (a, y, z),
                        (b, y, z),
                        (b, 0.866, z + dz * 0.324),
                        (a, 0.866, z + dz * 0.324),
                        "#839e4b",
                    )
                    f.tri(
                        (x, y + 0.039, z),
                        (b, y - 0.015, z + dz * 0.19),
                        (a, y - 0.016, z + dz * 0.21),
                        "#8fa94a",
                    )


def fountain(f):
    basin(f)
    north_bank(f)
    south_bank(f)
    for s in (-1, 1):
        bridge(f.at(s * 10.75, 0))
        for x in (5.55, 8):
            spray(f.at(s * x, 0), s * x + 37)
        cycad(f.at(s * 6.8, -4.2, lift=NORTH_RISE), True, s)
        cycad(f.at(s * 4.4, 4.48), False, s + 0.4)
