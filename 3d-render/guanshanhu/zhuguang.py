"""Early cherries. Look along the paved walk towards the terrace steps."""

from math import cos, sin, tau
from random import Random

from facade import Frame
from mesh import ring, tint

from .garden_gate import branch


def blossom(f, x, y, z, r, angle, shade):
    """Five flared petals and a warm centre, facing out from the branch."""

    def pt(a, d, h):
        return (x + d * r * cos(a), y + d * r * sin(a), z + h * r)

    for j in range(5):
        a = angle + j * tau / 5
        l, u = pt(a - 0.59, 0.65, 0.24), pt(a + 0.59, 0.65, 0.24)
        f.tri((x, y, z), l, u, ("#dc8593", shade, shade))
        f.quad(l, pt(a - 0.38, 1, 0.38), pt(a + 0.38, 1, 0.38), u, shade)
    f.tri(pt(0, 0.21, 0.13), pt(2.1, 0.21, 0.13), pt(4.2, 0.21, 0.13), "#ffd667")


def flower_spray(f, rng, x, y, z, size, near):
    # A broken silhouette of overlapping, warm-white sprays. The buds and
    # five individual petals are most visible beneath the nearest branches.
    base = rng.choice(("#fff2ec", "#ffebe7", "#fee0df", "#ffe9e1", "#fff5ed"))
    for i in range(4):
        a = i * tau / 3
        reach = 0 if i == 3 else size * 0.46
        cx, cz = x + reach * cos(a), z + reach * sin(a)
        cy = y + size * (0.4 if i == 3 else rng.uniform(-0.24, 0.16))
        r = size * rng.uniform(0.36, 0.61)
        # Offset two rings to break the straight edges of the flower masses.
        top, bottom = f.p(cx, cy + 0.89 * r, cz), f.p(cx, cy - 0.7 * r, cz)
        upper = ring(*f.p(cx, cy + 0.31 * r, cz), r, 5, a)
        lower = ring(*f.p(cx, cy - 0.32 * r, cz), 0.84 * r, 5, a + 0.62)
        f.m.band(lower, upper, ("#edbfc0", base, base, "#edbfc0"))
        for j in range(5):
            f.m.tri(top, upper[j], upper[j - 1], ("#fffaf0", base, base))
            f.m.tri(bottom, lower[j - 1], lower[j], ("#e9a9ab", "#edbfc0", "#edbfc0"))
        for j in range(4 if near else 1):
            face = f.at(cx, cz, a + j * 2.4, lift=cy)
            blossom(
                face,
                0,
                rng.uniform(-0.55, 0.57) * r,
                r * 0.93,
                rng.uniform(0.079, 0.14),
                j * 0.83,
                rng.choice(("#fff4f1", "#ffdfda", "#fff9ec", "#ffbec9")),
            )
    for _ in range(5 if near else 2):
        a = rng.uniform(0, tau)
        cx, cz = x + size * cos(a), z + size * sin(a)
        cy = y + size * rng.uniform(-0.45, 0.6)
        # Buds hang on thin stems beyond the main clusters.
        f.tri((x, y, z), (cx, cy, cz), (cx + 0.02, cy + 0.023, cz), "#966356")
        f.quad(
            (cx - 0.07, cy, cz),
            (cx, cy - 0.085, cz + 0.05),
            (cx + 0.08, cy, cz),
            (cx, cy + 0.089, cz - 0.03),
            base,
        )


def cherry(f, rng, near):
    if not f.detail:
        f.m.cyl(*f.p(0, 1.38, 0), 0.17, 2.76, "#5a4035", 5)
        for x, y, z in ((-0.9, 3.76, -0.3), (0.76, 4.12, 0.65), (0, 5.2, 0)):
            f.m.crown(*f.p(x, y, z), 1.84, 2.61, "#ffdfde", 5)
        return
    f.m.band(ring(*f.p(0, 0, 0), 1.3, 22), ring(*f.p(0, 0.16, 0), 1.05, 22), "#7e9d40")
    f.m.cyl(*f.p(0, 0.082, 0), 1.05, 0.17, "#6f9942", 22)
    for i in range(200):
        a, r = rng.uniform(0, tau), rng.uniform(0.22, 1.13)
        x, z = r * cos(a), r * sin(a)
        f.tri(
            (x - 0.036, 0.16, z),
            (x + 0.036, 0.16, z),
            (x + 0.068 * cos(a), rng.uniform(0.21, 0.35), z + 0.08 * sin(a)),
            rng.choice(("#719947", "#b1bf4d", "#578b35")),
        )
    lean = rng.uniform(-0.17, 0.17)
    branch(
        f,
        [
            (0, 0.1, 0, 0.27),
            (0, 0.4, 0, 0.19),
            (lean, 1.44, 0, 0.153),
            (0.07, 2.5, -0.21, 0.113),
            (0.3, 3.76, 0, 0.074),
            (0.12, 5.31, 0, 0.025),
        ],
        9,
    )
    for i in range(10):
        # Rotate each fork separately so the longitudinal walk has a clear
        # trunk zone and successive crowns overlap only high above it.
        height = 1.5 + i * 0.314
        # Bind each fork to the centre line of the tapering trunk.
        if height < 2.5:
            t = (height - 1.44) / 1.06
            x, z = lean * (1 - t) + 0.07 * t, -0.21 * t
        elif height < 3.76:
            t = (height - 2.5) / 1.26
            x, z = 0.07 + 0.23 * t, -0.21 * (1 - t)
        else:
            x, z = 0.3 - 0.18 * (height - 3.76) / 1.55, 0
        arm = f.at(x, z, i * 2.4 + rng.uniform(-0.28, 0.28))
        reach = rng.uniform(1.55, 2.38) * (1 - (i / 12) ** 3)
        y = height + rng.uniform(1.45, 2.18)
        branch(
            arm,
            [
                (0, height, 0, 0.102),
                (reach * 0.52, height + 0.79, 0, 0.075),
                (reach, y, -0.12, 0.043),
                (reach + 0.34, y + 0.59, 0, 0.012),
            ],
            5,
        )
        for j in (-1, 0, 1):
            x = reach + rng.uniform(-0.36, 0.33)
            z = j * rng.uniform(0.55, 0.92)
            h = y + rng.uniform(0.05, 0.86)
            branch(
                arm,
                [
                    (reach * 0.52, height + 0.79, 0, 0.042),
                    (x * 0.85, h - 0.51, z * 0.64, 0.026),
                    (x, h, z, 0.014),
                ],
                4,
            )
            flower_spray(arm, rng, x, h, z, rng.uniform(0.41, 0.77), near)
            flower_spray(arm, rng, x * 0.85, h - 0.51, z * 0.64, 0.35, False)
            if rng.random() < 0.55:
                arm.tri((x, h, z), (x + 0.31, h + 0.68, z), (x + 0.44, h + 0.72, z), "#88ad46")


def build(m, detail):
    # Inferred position. The 2021 photograph shows low steps, a stone kerb,
    # a fence and round beds, but does not identify a building or a shoreline.
    f = Frame(m, detail, 555.5, 402, 0, lift=0.17)
    f.box(-1, -0.09, 0, 9.6, 0.18, 21.85, "#c7b79d")
    # Continue to the pavement, with a shallow flight on the far side. Only
    # the lower risers are visible in the photograph, so the landing is inferred.
    f.quad((-5.8, 0, 10.92), (-5.8, -0.13, 14.06), (3.61, -0.13, 14.06), (3.61, 0, 10.92), "#dfceb0")
    for i in range(5):
        height = (i + 1) * 0.155
        z = -11.12 - i * 0.39
        f.box(-2.45, height / 2 - 0.09, z, 5.2, height + 0.18, 0.39, "#b0a697")
        if detail:
            f.box(-2.45, height - 0.02, z + 0.017, 5.23, 0.045, 0.395, "#eae0ce")
    f.box(-2.45, 0.30, -14.0, 5.2, 0.95, 2.25, "#c1b69e")
    for x, z, h in [(-7.5, -13, 7.2), (2.3, -13.8, 6.9), (-3.5, -16.9, 8.3)]:
        f.tree(x, z, h, 0)
        m.crown(*f.p(x, 0.99, z), 2.07, 2.38, "#668649", 7)
    # A low, uneven border leaves the sightline to the steps open.
    rng = Random(112)
    for i in range(0, 14, 1 if detail else 3):
        z = i * 1.48 - 10
        x = -7.14 + rng.uniform(-0.37, 0.12)
        h = rng.uniform(0.45, 0.92)
        m.crown(*f.p(x, 0.41 * h, z), 1.12 if detail else 1.35, 1.5 * h, "#52743c", 5 if detail else 4)
        if detail:
            for j in range(6):
                a = j * tau / 6
                m.crown(
                    *f.p(x + 0.69 * cos(a), h * rng.uniform(0.41, 0.85), z + 0.79 * sin(a)),
                    0.48,
                    0.74,
                    rng.choice(("#81a54c", "#5b8c49", "#608740")),
                    5,
                    a,
                )
    f.box(3.61, 0.18, 0, 0.22, 0.42, 21.8, "#a39882")
    f.box(4.51, 0.05, 0, 1.61, 0.46, 21.8, "#536437")
    for i in range(5):
        cherry(f.at(1.9, (i - 2) * 4.28, 0.7 * i), Random(319 + i), i >= 2)
    for i in range(14):
        z = (i - 6.5) * 1.56
        bush = f.at(4.44, z)
        colour = ("#a93956", "#c03456", "#697a36", "#832f44")[i % 4]
        m.crown(*bush.p(0, 1.18, 0), 1.06, 2.05, colour, 6 if detail else 4)
        if detail:
            rng = Random(73 + i)
            for j in range(19):
                a = j * 2.4
                x, dz = -0.79 * abs(sin(a)), 0.81 * cos(a)
                y = rng.uniform(0.71, 2.02)
                m.crown(
                    *bush.p(x, y, dz),
                    rng.uniform(0.19, 0.38),
                    0.47,
                    rng.choice((colour, "#e45773", "#991c47", "#75894b")),
                    4,
                )
    if not detail:
        return
    rng = Random(440)
    for j in range(76):
        for i in range(16):
            x = -5.8 + 0.58 * i + (j % 2) * 0.29
            f.tile(
                x + 0.29,
                0.012,
                (j - 37.5) * 0.286,
                0.567,
                0.274,
                tint("#d9c9ae", "#f4e7c9", rng.random() * 0.5),
            )
    f.box(3.61, 0.41, 0, 0.31, 0.066, 21.87, "#dfceaf")
    for j in range(111):
        f.box(5.34, 1.09, (j - 55) * 0.198, 0.04, 2.16, 0.04, "#283837")
    for y in (0.43, 1.83, 2.08):
        f.box(5.34, y, 0, 0.08, 0.066, 21.86, "#304439")
    for j in range(10):
        m.crown(*f.p(6.2, 2.58, j * 2.24 - 10), 1.93, 4.9, rng.choice(("#416d4c", "#508548", "#778d35")), 7)
    for _ in range(430):
        z = rng.uniform(-10.8, 10.8)
        x = rng.uniform(-3.3, 3.4)
        f.tri(
            (x - 0.042, 0.025, z),
            (x, 0.031, z + 0.058),
            (x + 0.06, 0.025, z - 0.025),
            rng.choice(("#fff3ee", "#ffaeb5", "#ffded7")),
        )
