"""Track, uphill garden walk and open space in front of the gymnasium."""

from math import atan2, cos, hypot, pi, sin
from random import Random

from court import arc, goal, join, layer, outline, rect, strip
from facade import Frame

PAINT, CLAY = "#ffe7bf", "#c8644d"


def track(f):
    n = 56 if f.detail else 24

    def oval(radius):
        return [
            (s * radius * cos(i * pi / n), s * (24 + radius * sin(i * pi / n)))
            for s in (1, -1)
            for i in range(n + 1)
        ]

    f.tile(0, 0.06, 0, 61.5, 109, "#94a758")
    layer(f, oval(29.55), 0.115, CLAY)
    layer(f, oval(22.4), 0.124, "#8d9c4f")
    # The long straight extends separately past the bend, almost to the gate.
    f.tile(-26, 0.135, 4.6, 7.4, 117, CLAY)
    for lane in range(7):
        r = 22.4 + lane * 1.16
        if lane % 2:
            join(f, outline(oval(r - 1.16), 0.142), outline(oval(r), 0.142), "#d97559")
        lw = 0.087 if f.detail else 0.147
        if f.detail or lane % 2 == 0:
            join(f, outline(oval(r - lw / 2), 0.18), outline(oval(r + lw / 2), 0.18), PAINT)
            f.tile(-r, 0.185, 4.5, lw, 117, PAINT)
        if f.detail and lane < 6:
            for s in (-1, 1):
                angle = lane * pi * 1.16 / r
                strip(
                    f,
                    [(s * t * cos(angle), 0.2, s * (24 + t * sin(angle))) for t in (r, r + 1.16)],
                    0.105,
                    PAINT,
                )
                for mark in (6, 12, 18, 23):
                    f.tile(s * (r + 0.29), 0.19, s * mark, 0.52, 0.11, "#ffcd6e")
    for z in (-50, 50, 58):
        f.tile(-26, 0.21, z, 7.2, 0.16, PAINT)
    # Old photographs show worn turf, particularly between the goals.
    rng = Random(1971)
    for i in range(125 if f.detail else 40):
        x, z = rng.uniform(-16, 16), rng.uniform(-34, 34)
        r = rng.uniform(0.5, 3.6)
        y = 0.137 + 0.00065 * i
        patch = [(x + r * cos(k * pi / 3), z + r * 0.57 * sin(k * pi / 3)) for k in range(6)]
        layer(f, patch, y, rng.choice(["#a1a456", "#92a74e", "#809449", "#b5a566"]))
    lw = 0.135 if f.detail else 0.24
    rect(f, 0, 0.27, 0, 37, lw, PAINT)
    arc(f, 0, 0.27, 0, 6.2, lw, PAINT, n)
    rect(f, 0, 0.29, 0, 0.45, 0.45, PAINT)
    for s in (-1, 1):
        rect(f, 18.5 * s, 0.27, 0, lw, 68, PAINT)
        rect(f, 0, 0.27, s * 34, 37, lw, PAINT)
        for width, depth in [(23, 10.6), (12, 4)]:
            rect(f, 0, 0.28, s * (34 - depth), width, lw, PAINT)
            for k in (-1, 1):
                rect(f, width * k / 2, 0.28, s * (34 - depth / 2), lw, depth, PAINT)
        arc(f, 0, 0.28, 26 * s, 5, lw, PAINT, n // 2, -2.56 * s, -0.58 * s)
        goal(f, s, 34, 0.86, f.detail)


def hedge(f, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    length = hypot(dx, dz)
    row = f.at(*a, atan2(dz, dx))
    row.box(length / 2, 0.19, 0, length, 0.38, 1.49, "#c6ad89")
    row.box(length / 2, 0.72, 0, length, 0.75, 1.16, "#578546")
    if f.detail:
        for i in range(round(length)):
            row.m.crown(*row.p(i + 0.5, 1.1, 0), 0.68, 0.78, "#6b9b4a", 5, 1.47 * i)


def landscaping(f):
    rng = Random(1906)
    # The tree-lined drive curves away from the track and forks before the fountain.
    drive = [
        (63, 181),
        (64, 168),
        (70, 154),
        (79, 141),
        (85, 128),
        (88, 111),
        (86, 94),
        (80, 77),
        (72, 63),
        (62, 52),
        (10, 52),
    ]
    side = [(66, 164), (79, 146), (96, 127), (114, 112), (135, 97)]
    for path in [drive, side]:
        strip(f, [(x, 0.067, z) for x, z in path], 7.8, "#f9e4bd")
        strip(f, [(x, 0.078, z) for x, z in path], 6.9, "#c6b597")
    for patch in [[(92, 96), (126, 96), (94, 121)], [(79, 152), (100, 128), (129, 107), (130, 147)]]:
        layer(f, patch, 0.092, "#9da952")
        for a, b in zip(patch, patch[1:] + patch[:1]):
            hedge(f, a, b)
    for row in [
        [(x, 49) for x in range(16, 63, 6)],
        [(12, z) for z in range(50, 181, 9)],
        [
            (65, 68),
            (70, 77),
            (75, 86),
            (78, 95),
            (78, 104),
            (79, 113),
            (78, 122),
            (76, 131),
            (73, 139),
            (66, 148),
            (61, 155),
            (57, 162),
            (54, 170),
        ],
        [
            (95, 101),
            (99, 111),
            (104, 101),
            (111, 99),
            (84, 151),
            (91, 145),
            (99, 136),
            (111, 129),
            (120, 121),
            (125, 111),
            (49, 169),
            (38, 168),
            (78, 173),
        ],
    ]:
        for x, z in row:
            height = rng.uniform(7.3, 13.8)
            f.tree(x, z, height, 0.17)
            # Tall trees form a continuous canopy on the track side of the walk.
            if x < 85:
                for k in range(4):
                    a = k * pi / 2 + z
                    f.m.crown(
                        x + 2.02 * sin(a),
                        height * (0.67 + 0.14 * sin(k)),
                        z + 2.3 * cos(a),
                        height * 0.25,
                        height * 0.43,
                        rng.choice(["#559154", "#7eac49", "#469059", "#b6bd47", "#a98433", "#367359"]),
                        5,
                        a,
                    )
    for z in range(62, 175, 18):
        f.box(8.7, 4, z, 0.27, 8, 0.27, "#6e6351")
        f.box(8.7, 7.25, z, 0.18, 0.21, 2.54, "#6e6351")
        for k in (-1, 0, 1):
            f.box(8.7, 7.57, z + k * 1.1, 0.2, 0.43, 0.17, "#314856")
    if f.detail:
        for z in range(62, 170, 3):
            f.box(14, 1.24, z, 0.1, 2.48, 0.1, "#3d6158")
            for y in (0.34, 2.4):
                f.box(14, y, z + 1.5, 0.066, 0.09, 3, "#3d6158")
            for i in range(10):
                f.box(14, 1.35, z + 0.3 * i, 0.036, 2.15, 0.036, "#5b8676")
        for z in (80, 104, 127, 149):
            bench = f.at(74 if z >= 140 else 80, z, -pi / 2)
            for x in (-1.5, 1.5):
                bench.box(x, 0.38, 0, 0.35, 0.68, 0.7, "#c5ab91")
            for j in range(4):
                bench.box(0, 0.78, 0.18 * j - 0.26, 3.9, 0.12, 0.14, "#a56138")


def build(m, detail):
    f = Frame(m, detail, 0, 0, 0)
    track(f.at(45, 110))
    landscaping(f)
