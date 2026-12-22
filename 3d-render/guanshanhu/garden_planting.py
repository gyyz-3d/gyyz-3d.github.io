"""Pond-side maples, pruned evergreens, stepping stones and path lights."""

from math import cos, pi, sin, tau
from random import Random

from mesh import tint

from .garden_gate import branch


def maple(f, seed, spread, height):
    """A low, divided trunk. Fine, overhanging sprays leave the boughs visible."""
    rng = Random(seed)
    colours = ("#b12336", "#da2738", "#cd1f3d", "#ad1b2e", "#d83d30", "#eb4731")
    branch(f, [(0, -0.18, 0, 0.36), (-0.08, 0.49, 0, 0.27), (0.16, 1.26, 0.12, 0.13)], 7)
    for i in range(9):
        angle = i * 2.4
        arm = f.at(0, 0, angle)
        h = height + i * 0.235 + rng.uniform(-0.24, 0.23)
        x = spread * (1 - 0.086 * i)
        fork = (x * 0.55, h * 0.63, 0)
        branch(
            arm,
            [
                (0, 0.33, 0, 0.178),
                (0.45, 0.81, 0.12, 0.139),
                (0.41, 1.21, 0.09, 0.124),
                (*fork, 0.078),
                (x, h, 0, 0.026),
            ],
            5 if f.detail else 3,
        )
        if not f.detail:
            arm.m.crown(*arm.p(x, h, 0), 1.52, 1.9, colours[i % 6], 5)
            continue
        for j in (-1, 0, 1):
            u, y, v = x + rng.uniform(-0.31, 0.33), h - abs(j) * rng.uniform(0.23, 0.96), 0.77 * j
            if j:
                branch(arm, [(*fork, 0.069), (0.81 * u, y - 0.42, v * 0.64, 0.044), (u, y, v, 0.017)], 4)
            tone = rng.choice(colours)
            arm.m.crown(*arm.p(u, y, v), 0.72, 0.76, tone, 6, angle)
            for k in range(6):
                a = tau * k / 6 + rng.uniform(-0.32, 0.32)
                distance = rng.uniform(0.41, 0.93)
                tuft = arm.at(
                    u + distance * cos(a), v + distance * sin(a), a, lift=y + rng.uniform(-0.38, 0.25)
                )
                red = rng.choice(colours)
                light = tint(red, "#ff9961", 0.46)
                dark = tint(red, "#61183a", 0.51)
                # Serrated, alternating leaf sprays curl around a shaded centre.
                for s in (-1, 1):
                    tuft.tri((-0.42, 0, 0), (0.25, 0.16, 0), (0.34, 0, 0.29 * s), (dark, light, red))
                    for t in range(3):
                        dx = 0.22 * t
                        tip = (
                            dx + rng.uniform(0.1, 0.29),
                            rng.uniform(-0.33, 0.07),
                            s * rng.uniform(0.15, 0.42),
                        )
                        tuft.tri((dx - 0.19, 0, 0.09 * s), (dx, 0.14, 0.09 * s), tip, (dark, red, light))


def evergreen(f):
    """Asymmetric shelves of foliage beside the eastern steps."""
    branch(f, [(0, -0.12, 0, 0.22), (-0.22, 1.02, 0, 0.18), (0, 2.61, 0, 0.1), (-0.33, 4.12, 0, 0.06)], 6)
    rng = Random(236)
    for i in range(7):
        h, side = 1.19 + i * 0.51, (-1) ** i
        x, z = side * (1.5 - 0.236 * i) - 0.21, 0.42 * sin(3.71 * i)
        branch(f, [(-0.15, h - 0.55, 0, 0.1), (x * 0.52, h - 0.29, z, 0.064), (x, h, z, 0.036)], 4)
        for j in range(5 if f.detail else 1):
            a = j * 2.4
            pos = f.p(x + 0.52 * cos(a), h + rng.uniform(-0.12, 0.15), z + 0.39 * sin(a))
            f.m.crown(
                *pos,
                rng.uniform(0.71, 1.1),
                0.67,
                rng.choice(("#144633", "#226144", "#346645", "#427249")),
                5,
                a,
            )


def planter(f, rng, radius):
    """Mounded shrubs with sunlit outer shoots and a dark contact patch."""
    f.m.cyl(*f.p(0, 0.11, 0), radius * 0.82, 0.028, "#596b3e", 9)
    f.m.crown(*f.p(0, 0.72 * radius, 0), radius, radius * 1.34, "#22553e", 8)
    if f.detail:
        for j in range(18):
            a = j * 2.4
            r = radius * (0.82 - 0.038 * j)
            pos = f.p(r * cos(a), radius * (0.67 + j * 0.042), r * sin(a))
            f.m.crown(
                *pos,
                0.38 * radius,
                0.59 * radius,
                rng.choice(("#235535", "#386c42", "#568044", "#275e43")),
                4,
                a,
            )


def path_lamp(f):
    """Dark post, four tapering glass panes and a shallow overhanging cap."""
    f.m.cyl(*f.p(0, 0.36, 0), 0.105, 0.63, "#363534", 8)
    f.box(0, 0.67, 0, 0.31, 0.08, 0.31, "#262930")
    f.box(0, 1.06, 0, 0.49, 0.056, 0.49, "#373431")
    for i in range(4):
        side = f.at(0, 0, i * pi / 2)
        side.quad(
            (-0.132, 0.7, 0.14),
            (0.132, 0.7, 0.14),
            (0.165, 1.04, 0.19),
            (-0.165, 1.04, 0.19),
            ("#c1ab84", "#c1ab84", "#fff1cb", "#fff1cb"),
        )
        side.quad((0.13, 0.7, 0.14), (0.14, 0.7, 0.13), (0.19, 1.04, 0.164), (0.164, 1.04, 0.19), "#38312f")
        side.tri((-0.25, 1.08, 0.25), (0.25, 1.08, 0.25), (0, 1.17, 0), "#66635e")


def pond_walk(f):
    maple(f.at(-2.97, 2.71, lift=0.27), 84, 1.94, 2.66)
    maple(f.at(9.44, 3.38, 0.68, lift=0.12), 61, 2.14, 3.65)
    evergreen(f.at(9.63, 6.98))
    rng = Random(412)
    for x, z, r in [(3.59, 9.67, 0.85), (7.54, 9.63, 0.92), (-4.4, 3.46, 0.79), (-5.88, 3.7, 0.72)]:
        planter(f.at(x, z), rng, r)
    if not f.detail:
        return
    for x, z in [(-13.24, 12.38), (-6.3, 11.36), (-0.13, 10.34), (8.95, 9.42)]:
        path_lamp(f.at(x, z, lift=0.08))
    # Staggered warm-grey slabs run behind the statue, leaving turf between joints.
    for i in range(26):
        x = -10.08 + 0.84 * i
        z = 9.39 - 0.066 * x - 0.49 * sin(x * 0.29)
        f.box(
            x,
            0.121,
            z,
            0.72,
            0.116,
            1.19,
            rng.choice(("#d2cabe", "#bcb4a7", "#cac4bb")),
            -0.066 - 0.142 * cos(x * 0.29),
        )
    for i in range(5):
        f.box(11.39, 0.09, 5.73 + 0.55 * i, 1.62, 0.11, 0.45, "#ccc4b6")
    for i in range(96):
        x, z = rng.uniform(-4.68, 11.32), rng.uniform(9.36, 13.53)
        leaf = f.at(x, z, rng.uniform(0, tau))
        leaf.tri(
            (-0.068, 0.101, 0),
            (0, 0.113, 0.073),
            (0.086, 0.12, 0),
            rng.choice(("#c97637", "#ca4933", "#ecac36")),
        )


def gate_crossing(f):
    """Continue the existing paving to the drive opposite Yiqun's north entrance."""
    f.box(-2.15, 0.047, 16.38, 32.3, 0.138, 4.83, "#c7c2ba")
    # End the apron at the oblique campus road. Keep the model's road alignment.
    drive = f.at(-2.15, 24.98, 0.0734)
    drive.tile(0, 0.059, -0.12, 32.2, 6.52, "#66676c")
    f.quad((-18.3, 0.084, 18.78), (14, 0.084, 18.78), (14, 0.084, 22.94), (-18.3, 0.084, 20.56), "#66676c")
    if not f.detail:
        return
    f.box(-2.15, 0.101, 18.81, 32.3, 0.164, 0.19, "#a4a09a")
    for i in range(23):
        f.tile(-17.68 + 1.4 * i, 0.124, 16.38, 0.026, 4.81, "#aaa59d")
    for i in range(1, 5):
        f.tile(-2.15, 0.126, 13.97 + 0.963 * i, 32.29, 0.023, "#b0aaa0")
    # A rounded kerb with a thin amber line, clear of the striped crossing.
    for i in range(12):
        f.tile(-14.45 + i * 0.815, 0.097, 20.51, 0.406, 2.95, "#e6e1d7")
    f.box(5.35, 0.124, 20.53, 17.3, 0.143, 2.9, "#bcb8b2")
    f.box(5.35, 0.143, 21.93, 17.3, 0.144, 0.16, "#948e86")
    f.tile(5.35, 0.108, 22.19, 17.3, 0.102, "#d6a03d")
    f.tile(-16.78, 0.111, 22.19, 3.04, 0.102, "#d6a03d")

    def point(i, r, h):
        a = i * pi / 14
        return -3.3 - r * sin(a), h, 20.53 + r * cos(a)

    for i in range(14):
        f.tri((-3.3, 0.195, 20.53), point(i, 1.45, 0.195), point(i + 1, 1.45, 0.195), "#bcb8b2")
        f.quad(
            point(i, 1.45, 0.195),
            point(i + 1, 1.45, 0.195),
            point(i + 1, 1.45, 0.06),
            point(i, 1.45, 0.06),
            "#948e86",
        )
        f.quad(
            point(i, 1.61, 0.108),
            point(i + 1, 1.61, 0.108),
            point(i + 1, 1.71, 0.108),
            point(i, 1.71, 0.108),
            "#d6a03d",
        )


def wooded_bank(f):
    """Layer the tree line behind the lower walk and the rear gable."""
    rng = Random(1208)
    palette = ("#2b5d45", "#45683d", "#457949", "#214d3d", "#697f3e", "#527740")
    for i in range(17):
        x = -17.5 + 1.94 * i
        z = (-8.8 if x < -2.4 else -19.7) + rng.uniform(-1.5, 1.31)
        y = 3.61 if x < -2.4 else 1.26
        h = rng.uniform(7.17, 10.6) if x < -2.4 else rng.uniform(10.36, 13.7)
        f.m.cyl(*f.p(x, y + h * 0.37, z), 0.173, h * 0.86, "#5e4735", 5)
        f.m.crown(*f.p(x, y + h * 0.73, z), 2.55, h * 0.88, rng.choice(palette), 7)
        for j in range(8):
            a = j * 2.4
            r = rng.uniform(1.13, 2.52)
            px, pz = x + r * cos(a), z + r * sin(a)
            h1 = y + h * (0.49 + 0.079 * j)
            f.m.crown(
                *f.p(px, h1, pz), rng.uniform(1.22, 2.37), rng.uniform(2.54, 4.63), rng.choice(palette), 5, a
            )


def crevice_plants(f):
    """Folded, arching leaves along the dark stone and water line."""
    rng = Random(65)
    for x, y, z in [
        (-10.7, 0.36, 5.54),
        (-9.69, 1.19, 5.34),
        (-7.17, 1.07, 5.29),
        (-6.36, 0.44, 5.27),
        (-5.08, 0.72, 4.38),
        (-4.3, 0.4, 4.58),
        (-2.75, 0.25, 4.4),
        (-2.13, 0.39, 4.28),
        (-0.43, 0.34, 4.42),
        (0.94, 0.57, 4.31),
        (3.67, 0.51, 4.43),
        (4.85, 0.36, 4.32),
        (5.92, 0.31, 4.54),
        (7.27, 0.21, 4.67),
    ]:
        for i in range(19):
            leaf = f.at(x + rng.uniform(-0.38, 0.38), z + rng.uniform(-0.16, 0.21), i * 2.4, lift=y - 0.13)
            h = rng.uniform(0.44, 1.29)
            r = rng.uniform(0.27, 0.68)
            pale = rng.choice(("#c0cb58", "#9bb536", "#71954b", "#b3c757"))
            for s in (-1, 1):
                edge = (r * 0.57, h * 0.67, s * 0.087)
                ridge = (r * 0.45, h * 0.8, 0)
                leaf.tri((0, 0, 0), edge, ridge, ("#365435", "#69843f", pale))
                leaf.tri(edge, ridge, (r, h * 0.92, 0), ("#69843f", pale, "#c0c878"))
