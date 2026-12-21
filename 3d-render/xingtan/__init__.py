"""Xingtan Lane campus. +z points through the entrance towards the river."""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin
from random import Random

from court import layer, outline, strip
from facade import Frame
from mesh import Mesh

from . import bridge, field, gate, school, sports

ZONES = ("river", "class", "field", "hall")
HERO = {"target": (102, 3, 132), "span": 353, "azimuth": 14, "elevation": 34}
BRIDGE = (75, 196, 0.265)
# Upper embankment. The apron beside the bridge is offset from the gate.
BANK = [
    (3, -7),
    (194, -7),
    (203, 10),
    (208, 34),
    (209, 70),
    (205, 110),
    (199, 134),
    (192, 148),
    (178, 161),
    (156, 174),
    (132, 184),
    (106, 191),
    (89, 194),
    (81, 196),
    (69, 196),
    (40, 196),
    (26, 194),
    (14, 189),
    (7, 181),
    (4, 163),
    (4, 106),
    (2, 71),
    (-4, 36),
    (-4, 10),
]
WATER = -7.2
STONE, MOSS = "#d2bfa4", "#4d8051"


def edging(points, distance):
    """Offset the closed bank without widening the path on diagonal stretches."""

    def normal(a, b):
        x, z = b[1] - a[1], a[0] - b[0]
        return x / hypot(x, z), z / hypot(x, z)

    result = []
    for i, (x, z) in enumerate(points):
        a, b = normal(points[i - 1], points[i])
        c, d = normal(points[i], points[(i + 1) % len(points)])
        k = distance / (1 + a * c + b * d)
        result.append((x + k * (a + c), z + k * (b + d)))
    return result


def river(m):
    # A rounded cutaway; the north-west corner of the slab joins the mainland.
    shore = []
    for x, z, start, r in [
        (199, 30, -pi / 2, 59),
        (208, 232, 0, 50),
        (6, 232, pi / 2, 50),
        (20, 35, pi, 64),
    ]:
        for i in range(11):
            a = start + pi * i / 20
            shore.append((x + r * cos(a), z + r * sin(a)))
    for y, height, tone in [(-12, -11.3, "#d6bca2"), (-11.3, -8, "#296277"), (-8, WATER, "#378789")]:
        m.band(outline(shore, y), outline(shore, height), tone)
    layer(m, shore, -12, "#64574e")
    for i, (x, z) in enumerate(shore):
        u, v = shore[i - 1]
        m.tri((x, WATER, z), (u, WATER, v), (101, WATER, 118), ("#56abb3", "#56abb3", "#1c706e"))
    rng = Random(1993)
    for _ in range(1050):
        x, z = rng.uniform(-38, 248), rng.uniform(-28, 280)
        if not all(
            (b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]) > 5 * hypot(b[0] - a[0], b[1] - a[1])
            for a, b in zip(shore, shore[1:] + shore[:1])
        ):
            continue
        if 0 < x < 182 and -5 < z < 174:
            continue
        w, d = rng.uniform(0.5, 4.1), rng.uniform(0.09, 0.44)
        m.tri(
            (x - w, -7.16, z),
            (x + w, -7.16, z + d),
            (x + w * 0.43, -7.16, z - d),
            rng.choice(["#7bc2bc", "#438f98", "#94d6ce", "#4c9c9e"]),
        )
    # The weir is visible beyond the folded facade, on the right of the bridge.
    dam = Frame(m, False, 142, 185, 0.083)
    dam.box(55, -6.8, 0, 110, 1.14, 1.43, "#4a6a69")
    dam.tile(55, -6.2, 0, 110, 1.22, "#b8e2d7")
    for i in range(144):
        dam.face(i * 0.76, -6.7, 0.77, 0.77, 0.96, rng.choice(["#86c1c2", "#a1d4d3", "#e1f6e4"]))
        dam.tile(i * 0.76, -7.13, 1.58, 0.79, rng.uniform(1.57, 2.83), "#d8efe0")


def riverside(f):
    # Low-level river walk has a continuous rail and lamps below the campus wall.
    outer = edging(BANK, 4.8)
    for i, (a, b) in enumerate(pairwise(outer)):
        if i == 0 or i == 13:
            continue
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dz)
        row = f.at(*a, atan2(dz, dx), lift=-5.28)
        row.box(length / 2, 1.02, 0, length, 0.09, 0.1, "#566661")
        row.box(length / 2, 0.23, 0, length, 0.08, 0.11, "#65796f")
        n = round(length / 2.64)
        for j in range(n):
            x = length * j / n
            row.box(x, 0.56, 0, 0.23, 1.12, 0.23, STONE)
            if f.detail:
                for k in (0.24, 0.5, 0.76):
                    row.box(x + k * length / n, 0.61, 0, 0.047, 0.82, 0.067, "#677168")
            if j % 7 == 0 and (i != 14 or j):
                row.box(x, 1.87, -0.53, 0.13, 3.74, 0.13, "#3d5052")
                row.m.crown(*row.p(x, 3.8, -0.53), 0.32, 0.65, "#fff4bc", 6)
    for side in [-1, 1]:
        for i in range(28):
            f.box(75 + side * (6.8 + 0.37 * i), -0.19 * i - 0.14, 198.1, 0.38, 0.28, 3.11, "#dbcfb9")
    for x in (75, 54.05):
        z = 196.15 if x == 75 else 273.22
        f.box(x, -3.65, z, 12.7, 7.26, 2.3, "#988775", 0.265)
    # The opposite bank follows the cutaway and ties the bridge into a street.
    far = f.at(54.05, 273.22, 0.265)
    path = [
        (6, 263),
        (10, 263),
        (24, 264),
        (46, 269),
        (62, 273.5),
        (81, 274),
        (102, 272),
        (149, 269),
        (181, 268),
        (208, 273),
    ]
    for i, ((x, z), (u, v)) in enumerate(pairwise(path)):
        end = 282.04
        for h, top, depth, offset, tone in [
            (-7.25, -5.3, -3.3, -3.3, "#968e7d"),
            (-5.3, -5.3, -3.3, 0, "#e3d5b9"),
            (-5.3, -0.5, 0, 0, "#927f6e"),
            (-0.5, -0.29, 0, 0, STONE),
        ]:
            f.quad((x, h, z + depth), (u, h, v + depth), (u, top, v + offset), (x, top, z + offset), tone)
        f.quad((x, -0.29, z), (u, -0.29, v), (u, -0.29, end), (x, -0.29, end), "#b4a99a")
        f.face((x + u) / 2, -4.145, end, u - x, 7.71, "#887c6a")
        if i in (0, len(path) - 2):
            a, b = (x, z) if not i else (u, v)
            f.quad((a, -0.29, b), (a, -0.29, end), (a, -8, end), (a, -7.25, b), "#887c6a")
            f.quad((a, -5.3, b - 3.3), (a, -5.3, b), (a, -7.25, b), (a, -7.25, b - 3.3), "#968e7d")
        if 2 <= i <= 4:
            continue
        count = round((u - x) / 6)
        for k in range(count):
            t = (k + 0.5) / count
            X, Z = x + t * (u - x), z + t * (v - z)
            f.box(X, 0.14, Z + 1.57, 6.08, 0.85, 2.46, MOSS, atan2(v - z, u - x))
            f.tree(X, Z + 1.57, 7.7 + 2.21 * sin(X), 0.57)
    far.box(0, -3.71, 2.3, 27, 7.37, 4.8, "#ab9984")
    far.tile(0, 0, 2.3, 27, 4.8, "#cab59e")
    for sign in [-1, 1]:
        far.box(sign * 10, 0.45, 1.7, 6.6, 0.86, 3.1, MOSS)
        for k in range(2):
            far.tree(sign * (8.4 + 3.8 * k), 1.6, 4.1 + k * 0.95, 0.87)
    bridge.build(f.at(*BRIDGE))


def willow(f, x, z, height):
    rng = Random(x + z)
    f.m.cyl(x, 0.29 * height, z, 0.037 * height, height * 0.58, "#6b5035", 6)
    f.m.crown(x, 0.72 * height, z, 0.41 * height, 0.6 * height, "#628b47", 7)
    for j in range(12):
        a = j * pi / 6
        u, v = x + height * 0.34 * cos(a), z + height * 0.34 * sin(a)
        h = rng.uniform(0.57, 1.24) * height
        f.m.crown(
            u,
            0.68 * height - h / 2.8,
            v,
            0.106 * height,
            h,
            rng.choice(["#7fa84d", "#58854a", "#81aa59"]),
            4,
            a,
        )


def ground():
    m = Mesh()
    river(m)
    f = Frame(m, False, 0, 0, 0)
    # Mainland behind the school is cropped at the block by the former square.
    f.box(97.8, -3.68, -18.2, 187.6, 7.32, 23.3, "#ac9174")
    f.tile(97.8, -0.013, -18.2, 187.6, 23.3, "#969889")
    for x in range(12, 189, 8):
        f.tree(x, -26, 6.1 + 1.8 * cos(x), 0.01)
    for x in range(8, 189, 7):
        f.tile(x, 0.02, -19, 3.2, 0.24, "#f6e7b4")
        f.tree(x, -11, 7.18 + 2.22 * sin(x), 0.035)
    layer(m, BANK, 0, "#ddceb6")
    stages = [
        (0, 0, None),
        (0, -0.54, STONE),
        (0, -4.73, "#827867"),
        (0.2, -5.28, "#675c50"),
        (5, -5.28, "#ebd8b7"),
        (5, -5.6, "#ac9985"),
        (5, -7.4, "#7b7569"),
    ]
    for (a, y, _), (b, h, tone) in pairwise(stages):
        m.band(outline(edging(BANK, b), h), outline(edging(BANK, a), y), tone)
    # Retaining-wall coping and vine fringe stop at the bridge.
    rng = Random(2005)
    edge = edging(BANK, -0.92)
    for i, (a, b) in enumerate(pairwise(edge)):
        if i == 0 or i == 13:
            continue
        dx, dz = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dz)
        row = f.at(*a, atan2(dz, dx))
        row.box(length / 2, 0.29, 0, length, 0.58, 1.12, "#bead94")
        row.box(length / 2, 0.84, 0, length, 0.71, 1.02, MOSS)
        for k in range(round(length / 1.23)):
            x = k * 1.23
            r = rng.uniform(0.62, 0.91)
            row.m.crown(*row.p(x, 1.04, 0.1), r, 1.36, rng.choice(["#648f3f", "#619044", "#427952"]), 4)
            if k % 3:
                row.m.crown(*row.p(x, -0.12, -0.88), 0.59, rng.uniform(1.77, 3.76), "#4b7949", 4)
    for x, z in [
        (3, 16),
        (6, 37),
        (198, 21),
        (202, 37),
        (205, 54),
        (204, 68),
        (202, 87),
        (200, 104),
        (196, 122),
        (190, 138),
        (178, 154),
        (157, 169),
    ]:
        willow(f, x, z, rng.uniform(8, 12))
    for x, z in [
        (143, 155),
        (149, 160),
        (158, 157),
        (168, 154),
        (27, 178),
        (80, 166),
        (79, 159),
        (76, 156),
        (75, 146),
    ]:
        f.tree(x, z, rng.uniform(7, 13))
    strip(
        f,
        [(x, 0.043, z) for x, z in [(12, 182), (31, 188), (83, 190), (117, 184), (139, 175), (182, 154)]],
        7.45,
        "#b5ac9c",
    )
    f.tile(75, 0.05, 192.3, 12, 7.4, "#b5ac9c")
    return m


def region(zone, detail):
    m = Mesh()
    if zone == "river":
        gate.build(m, detail)
        riverside(Frame(m, detail, 0, 0, 0))
    elif zone == "class":
        school.build(m, detail)
    elif zone == "field":
        field.build(m, detail)
    elif zone == "hall":
        sports.build(m, detail)
    else:
        raise ValueError(zone)
    return m
