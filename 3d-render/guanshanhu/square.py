"""Forecourt furniture, paving and flag terrace on the Nanming–Yiqun axis."""

from itertools import pairwise
from math import atan2, cos, pi, sin
from random import Random


def paving(f):
    # Keep the grid below the paired salmon bands, and the bands below the inset.
    f.box(0, 0.045, 39, 63, 0.15, 79, "#ded9ce")
    f.box(0, 0.055, 80.25, 34, 0.13, 3.5, "#ded9ce")
    if f.detail:
        for i in range(-46, 47):
            f.tile(i * 0.5, 0.134, 45.5, 0.021, 66, "#c1bcb0")
        for i in range(25, 157):
            f.tile(0, 0.142, i * 0.5, 46, 0.021, "#bbb7b0")
    for s in (-1, 1):
        for x in (12.3, 14.3):
            f.tile(x * s, 0.153, 41.5, 0.13, 58, "#b58476")
        for z in (32.4, 34.4, 62.7):
            f.tile(s * 11.5, 0.16, z, 23, 0.13, "#b58476")
        f.tile(1.59 * s, 0.153, 27.73, 0.13, 9.19, "#b58476")
    diamond = f.at(0, 46.8, pi / 4)
    diamond.tile(0, 0.167, 0, 13.84, 13.84, "#706e6b")
    diamond.tile(0, 0.176, 0, 13.56, 13.56, "#868a86")
    if not f.detail:
        return

    # Paired salmon courses cross the approach and frame the stone inset.
    for s in (-1, 1):
        for x in (12.3, 14.3):
            for i in range(13, 60):
                f.tile(x * s, 0.172, i, 0.135, 0.03, "#865f54")
        f.tile(s * 11.5, 0.16, 60.7, 23, 0.13, "#b58476")
    # Inlaid joints along the four edges of the rotated central inset.
    for i in range(4):
        edge = diamond.at(0, 0, i * pi / 2)
        edge.tile(0, 0.195, 5.385, 10.79, 0.096, "#646863")
        edge.tile(0, 0.196, 5.288, 10.56, 0.065, "#d1c9af")
        edge.tile(0, 0.198, 6.84, 13.63, 0.06, "#efd5ab")
        for j in range(-6, 7):
            edge.tile(j, 0.211, 6.84, 0.06, 0.16, "#664d44")
    # Split the outside courses of the slate diamond into irregular stones.
    rng = Random(126)
    for i in range(4):
        edge = diamond.at(0, 0, i * pi / 2)
        courses = []
        for depth in [6.73, 6.1, 5.44]:
            row = [(-depth, depth)]
            # The fixed corner closes each course. Jitter only interior joints.
            for j in range(1, 18):
                row.append(
                    (depth * (j / 9 - 1) + rng.uniform(-0.18, 0.18), depth + rng.uniform(-0.095, 0.095))
                )
            courses.append(row + [(depth, depth)])
        for outer, inner in pairwise(courses):
            for (a, b), (c, d) in zip(pairwise(outer), pairwise(inner)):
                x, z = (a[0] + d[0]) / 2, (a[1] + d[1]) / 2
                edge.quad(
                    *((u + (x - u) * 0.06, 0.184, v + (z - v) * 0.06) for u, v in (a, b, d, c)),
                    rng.choice(("#a3a9a6", "#a6a8a6", "#9da3a4", "#b1b4b2")),
                )
    for i in range(9):
        for j in range(9):
            diamond.tile(
                (i - 4) * 1.18,
                0.184,
                (j - 4) * 1.18,
                1.16,
                1.16,
                rng.choice(("#9da2a1", "#9b9f9e", "#9fa4a2")),
            )


def book(f):
    """Open stone books on the edge of the square. Pages carry no invented text."""
    f.tile(0, 0.166, 0, 2.93, 1.76, "#b4aca0")
    f.box(0, 0.25, 0, 2.49, 0.25, 1.33, "#797a77")
    f.box(0, 0.48, 0, 2.28, 0.26, 1.21, "#a6a59f")
    f.box(0, 0.63, 0, 2.34, 0.1, 1.28, "#dedbd0")
    for s in (-1, 1):
        profile = [(0, 0.74), (0.31, 0.839), (0.74, 0.85), (1.17, 0.766)]
        for (u, y), (v, h) in pairwise(profile):
            x, X = s * u, s * v
            f.quad((x, y, 0.56), (X, h, 0.56), (X, h + 0.52, -0.53), (x, y + 0.52, -0.53), "#faf8ef")
            f.quad((x, 0.68, 0.56), (X, 0.68, 0.56), (X, h, 0.56), (x, y, 0.56), "#c6beb2")
            f.quad(
                (x, 0.68, -0.53), (X, 0.68, -0.53), (X, h + 0.52, -0.53), (x, y + 0.52, -0.53), "#b2aea3"
            )
        x = 1.17 * s
        f.quad((x, 0.68, -0.53), (x, 0.68, 0.56), (x, 0.766, 0.56), (x, 1.286, -0.53), "#c3c2bb")
        for i in range(5):
            z = i * 0.118 - 0.221
            h = 0.861 + (0.56 - z) * 0.477
            f.quad(
                (s * 0.25, h, z),
                (s * 0.79, h, z),
                (s * 0.79, h + 0.018, z - 0.038),
                (s * 0.25, h + 0.018, z - 0.038),
                "#b0afa6",
            )


def flag(f, school):
    """Cut the red borders into the waving cloth so they cannot flicker."""
    n = 18 if f.detail else 4
    w, h = (1.98, 1.32) if school else (2.46, 1.64)
    top = 15.83 if school else 17.08

    def point(x, y, dz=0):
        t = x / 30
        return (
            -0.048 - t * w,
            top - h * y / 20 - t * (0.36 + 0.06 * cos(7 * t)),
            0.152 * t * sin(7.2 * t) + dz,
        )

    bands = [(0, 20, "#de2523")]
    if school:
        bands = (
            [(0, 2, "#c7313c"), (2, 18, "#fffaf1"), (18, 20, "#c7313c")]
            if f.detail
            else [(0, 20, "#fffaf1")]
        )
    for i in range(n):
        a, b = 30 * i / n, 30 * (i + 1) / n
        for y, v, color in bands:
            f.quad(point(a, v), point(b, v), point(b, y), point(a, y), color)
    if not f.detail:
        return
    for dz in (-0.024, 0.024):
        if school:
            # The white book and inner ring distinguish the school seal at small sizes.
            for i in range(18):
                a, b = i * pi / 9, (i + 1) * pi / 9

                def mark(t, r, *, dz=dz):
                    return point(15 + r * cos(t), 9.4 + r * sin(t), dz)

                f.quad(mark(a, 5.05), mark(b, 5.05), mark(b, 3.56), mark(a, 3.56), "#a82a38")
                f.tri(point(15, 9.4, dz), mark(a, 2.73), mark(b, 2.73), "#b93240")
            for s in (-1, 1):
                f.quad(
                    point(15, 13.9, dz * 1.7),
                    point(15 + 5.6 * s, 11.83, dz * 1.7),
                    point(15 + 6.1 * s, 13.55, dz * 1.7),
                    point(15, 15.1, dz * 1.7),
                    "#8f2632",
                )
                f.quad(
                    point(15, 12.9, dz * 2.3),
                    point(15 + 4 * s, 11.2, dz * 2.3),
                    point(15 + 4.7 * s, 12.68, dz * 2.3),
                    point(15, 14.09, dz * 2.3),
                    "#fffaf1",
                )
            continue
        for x, y, r in ((5, 5, 3), (10, 2, 1), (12, 4, 1), (12, 7, 1), (10, 9, 1)):
            angle = -pi / 2 if r == 3 else atan2(5 - y, 5 - x)
            tips = []
            for j in range(10):
                a = angle - j * pi / 5
                d = r * (0.382 if j % 2 else 1)
                tips.append(point(x + d * cos(a), y + d * sin(a), dz))
            for j, tip in enumerate(tips):
                f.tri(point(x, y, dz), tips[j - 1], tip, "#ffde4d")


def balustrade(f, bays, side=0):
    ivory, stone = "#f3efe4", "#b7b3aa"
    for i in range(bays + 1):
        x = 1.44 * i
        if i:
            f.box(x - 0.72, 0.965, 0, 1.22, 0.59, 0.14, "#d9d6cc")
            f.box(x - 0.72, 1.27, 0, 1.24, 0.073, 0.19, ivory)
            f.face(x - 0.72, 1, 0.082, 1.09, 0.38, stone)
            u = x - 0.72
            for sign in (-1, 1):
                f.quad(
                    (u, 0.82, 0.1),
                    (u + 0.29 * sign, 0.915, 0.1),
                    (u + 0.49 * sign, 1.15, 0.1),
                    (u + 0.12 * sign, 1.08, 0.1),
                    ivory,
                )
            f.tri((u - 0.058, 1.04, 0.1), (u + 0.058, 1.04, 0.1), (u, 1.18, 0.1), ivory)
        if side and (i == (0 if side > 0 else bays)):
            continue
        f.box(x, 1.14, 0, 0.23, 0.92, 0.23, "#e4dfd5")
        f.box(x, 1.55, 0, 0.28, 0.11, 0.28, ivory)


def flag_platform(f):
    # Open on the Yiqun side. The stone rail faces the pool.
    # The first riser reaches the bank paving at 0.12 in this frame.
    for i, (y, height) in enumerate(((0.225, 0.21), (0.415, 0.18), (0.59, 0.18))):
        f.box(0, y, 0, 8.52 - 0.5 * i, height, 4.24 - 0.5 * i, "#c9c6be")
    if f.detail:
        balustrade(f.at(-3.6, 1.44), 5)
        for s in (-1, 1):
            rail = f.at(s * 3.6, s * 1.44, -s * pi / 2)
            # The corner posts are shared with the long front panel.
            balustrade(rail, 2, s)
    for s in (-1, 0, 1):
        pole = f.at(s * 2.15, 0)
        top = 15.96 if s else 17.23
        pole.m.cyl(
            *pole.p(0, (top + 0.68) / 2, 0),
            0.068 if not s else 0.054,
            top - 0.68,
            "#adb5bb",
            10 if f.detail else 4,
        )
        if f.detail:
            pole.m.crown(*pole.p(0, top + 0.06, 0), 0.087, 0.19, "#e2ddd3", 6)
            for y, r, h in ((0.8, 0.31, 0.25), (1.04, 0.208, 0.23), (1.26, 0.13, 0.22)):
                pole.m.cyl(*pole.p(0, y, 0), r, h, "#878c8f", 8)
        flag(pole, bool(s))


def flower_border(f):
    """Two rows of small pots follow the slope beside the pale central panel."""
    for side in (-1, 1):
        for i in range(10):
            y = 0.91 - 0.076 * i
            x, z = side * 2.964, 20.14 + i * 0.3
            f.m.cyl(*f.p(x, y + 0.102, z), 0.141, 0.22, "#ece6dc", 5)
            f.m.crown(*f.p(x, y + 0.28, z), 0.221, 0.32, "#546134", 4)
            f.m.crown(*f.p(x, y + 0.401, z), 0.202, 0.208, ("#b32f4d", "#bb2848", "#dd4c54")[i % 3], 4)


def ginkgo(f, side):
    """Golden canopy framing each bridge landing, with the lower trunk painted white."""
    if not f.detail:
        f.tree(0, 0, 11)
        return
    f.m.cyl(*f.p(0, 0.21, 0), 1.85, 0.17, "#999683", 12)
    f.m.cyl(*f.p(0, 0.32, 0), 1.72, 0.1, "#5c723d", 12)
    f.m.cyl(*f.p(0, 0.993, 0), 0.255, 1.28, "#eae6da", 8)
    f.m.cyl(*f.p(0, 3.23, 0), 0.24, 3.2, "#614a32", 8)
    rng = Random(210 + side)
    for i in range(9):
        b = f.at(0, 0, i * 2.4 + side)
        rise = 2.68 + 0.256 * i
        reach = rng.uniform(3.46, 3.94) - 0.176 * i
        end = rise + 3.48 + 0.57 * cos(i) + 0.22 * i
        for z in (-0.066, 0.066):
            b.quad(
                (-0.11, rise, z),
                (reach, end, z),
                (reach - 0.17, end, z),
                (-0.15, rise + 0.33, z),
                "#664932",
            )
        b.quad((0, rise, -0.066), (0, rise, 0.066), (reach, end, 0.066), (reach, end, -0.066), "#4a3b30")
        for j, color in enumerate(("#b68a31", "#daa538", "#ebbf42", "#f6cd54")):
            b.m.crown(
                *b.p(reach - j * 0.43, end + j * 0.56, 0.59 * sin(i * 4 + j)),
                1.81 - 0.07 * j,
                1.84,
                color,
                5,
                i,
            )

        # Sunlit sprays break up the silhouettes, especially along the eaves.
        for _ in range(10):
            h = rng.uniform(-0.38, 1.78)
            b.m.crown(
                *b.p(reach + 1.38 - 0.43 * h, end + h, rng.uniform(-1.42, 1.42)),
                rng.uniform(0.39, 0.9),
                rng.uniform(0.49, 1.16),
                rng.choice(("#dda632", "#f1c33e", "#e9b63e", "#d49c2f")),
                4,
                i,
            )


def garden_path(f):
    """Short stone walk around a clipped round bed behind the entrance stone."""
    f.box(0, 0.2, 90.92, 17.4, 0.15, 3.74, "#688147")
    f.box(0, 0.285, 90.92, 1.34, 0.04, 3.74, "#aaa698")
    for i in range(8):
        f.tile(0, 0.31, 89.28 + i * 0.461, 1.29, 0.43, "#c3bfb3" if i % 3 else "#b2b1a9")
    for y, r, h, c in (
        (0.32, 1.76, 0.07, "#b3ada3"),
        (0.45, 1.12, 0.23, "#a19888"),
        (0.76, 1.07, 0.42, "#91a936"),
    ):
        f.m.cyl(*f.p(0, y, 91), r, h, c, 16)
    for s in (-1, 1):
        for i in range(8):
            u = s * (2.06 + i * 0.843)
            f.box(u, 0.47, 89.66, 0.84, 0.41, 0.94, "#718c37")
            for j in range(3):
                f.m.crown(
                    *f.p(u + s * 0.06 * j, 0.67 + 0.17 * j, 89.64 + j * 0.96),
                    0.569 + j * 0.1,
                    0.48 + j * 0.5,
                    ("#7d9837", "#466c34", "#547739")[j],
                    5,
                    i,
                )
