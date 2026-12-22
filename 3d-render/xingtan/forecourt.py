"""Photo-based forecourt on the central axis of the Xingtan office building."""

from math import cos, pi, sin, tau
from random import Random

from court import arc
from facade import Frame, contact, ink
from flags import flag
from fruit import sculpture
from mesh import Mesh, tint


def old_fountain(f):
    # Reuse the split shell shape. The old photos show silver rather than bronze.
    rim = f.at(0, 0, pi / 4)
    contact(rim, 0, 0, 13.7, 13.7, 0.064)
    rim.box(0, 0.26, 0, 13.7, 0.48, 13.7, "#93584c")
    rim.tile(0, 0.66, 0, 11.9, 11.9, ("#3f8078", "#316960", "#20504a", "#215f51"))
    if f.detail:
        for i in range(134):
            x, z = 5.2 * sin(i * 4.98), 5.16 * cos(i * 9.31)
            rim.tile(x, 0.681, z, 0.36 + 0.21 * sin(i), 0.039, "#74a996")
        # Reflections of the green stems, broken by concentric ripples and
        # small bright clusters seen on the surface in the frontal photograph.
        rng = Random(28)
        for x, z in [(0, 0), (-2.62, 1.27), (2.62, 1.27), (2.62, -1.27), (-2.62, -1.27)]:
            for j in range(22):
                f.tile(x + 0.13 * sin(j), 0.689, z + j / 23, rng.uniform(0.35, 1.3), 0.03, "#133f39")
            for j in range(3):
                arc(f, x, 0.699, z, 0.63 + 0.18 * j, 0.024, "#80b3a5", 17, 0.17 + 0.28 * j, 2.45 + j * 0.37)
        for x, z in [(0, 5.77), (0, 4.49), (-4.75, 1.31), (4.75, 1.31), (-1.36, -3.52), (1.36, -3.52)]:
            for j in range(32):
                a, r = j * 2.4, 0.096 * j**0.5
                u, v = x + r * cos(a), z + r * sin(a)
                f.tri(
                    (u, 0.71, v),
                    (u + 0.08, 0.73, v + 0.11),
                    (u + 0.16, 0.71, v),
                    rng.choice(["#e8dfbd", "#d68963", "#85a866", "#729944"]),
                )
    for i in range(4):
        side = rim.at(0, 0, i * pi / 2)

        # Broad sloping stone coping. Only the rear sides carry the low railing.
        def edge(u, t):
            return (5.68 + t) * u, 0.84 - 0.25 * t, 5.68 + t

        side.quad(edge(-1, 0), edge(1, 0), edge(1, 1.19), edge(-1, 1.19), "#f3dec6")
        side.face(0, 0.648, 5.68, 11.36, 0.38, "#cba88c")
        side.face(0, 0.492, 6.87, 13.74, 0.108, "#f5e8d2")
        if f.detail:
            for j in range(1, 12):
                x = j / 6 - 1
                side.quad(
                    *[
                        (u, y + 0.023, z)
                        for u, y, z in (edge(x, 0), edge(x + 0.005, 0), edge(x + 0.005, 1.19), edge(x, 1.19))
                    ],
                    "#baaa94",
                )
        if i in (1, 2):
            side.box(0, 1.29, 5.52, 11.1, 0.056, 0.065, "#396465")
            for j in range(24 if f.detail else 12):
                x = j * (0.46 if f.detail else 0.92) - 5.3
                side.box(x, 0.96, 5.52, 0.043, 0.71, 0.047, "#385754")

    def silver(point, color):
        x, y, z = point
        # Bright sky, a narrow horizon line and green reflections below it.
        band = y + 0.29 * sin(3 * x + z) + 0.12 * sin(9 * z)
        if band < 4.43:
            shade = "#425252"
        elif band < 4.63:
            shade = "#e1d4b0"
        elif band < 4.96:
            shade = "#394955"
        else:
            shade = "#adcada" if x > -0.78 else "#7d9ab0"
        brightness = int(color[1:3], 16)
        if brightness >= 212:
            shade = "#faffff"
        elif brightness < 105:
            shade = "#243344"
        elif brightness < 148:
            shade = tint(shade, "#162d42", 0.29)
        return tint(color, shade, 0.91)

    metal = Mesh()
    sculpture(Frame(metal, f.detail, 0, 0, 0), running=False)
    for a, b, c, tone in metal.triangles:
        if min(a[1], b[1], c[1]) >= 3.54:
            colors = tone if isinstance(tone, tuple) else (tone,) * 3
            tone = tuple(silver(point, color) for point, color in zip((a, b, c), colors))
        elif tone in ("#494647", "#4e4f4d", "#373737", "#434543", "#444644"):
            tone = "#254e42"
        f.tri(a, b, c, tone)


def ribbon(f):
    """Two upswept stainless ribbons and an open loop on the upper lawn."""
    for h, y, size, paint in [
        (0.18, 2.84, 2.93, "#8c3b3c"),
        (0.68, 3.12, 2.44, "#d6c6b8"),
        (0.22, 3.57, 2.15, "#a32b3b"),
    ]:
        f.box(0, y, 0, size, h, size * 0.72, paint)

    n = 24 if f.detail else 10
    for side in (-1, 1):
        for outer in (True, False):
            last = None
            for i in range(n + 1):
                t = i / n
                if outer:
                    x = side * (0.12 + 1.61 * t - 0.54 * sin(t * tau))
                    y, z = 3.68 + 3.73 * t, 0.32 * cos(pi * t)
                else:
                    a = pi * t
                    x = side * 1.02 * sin(a) * (1 - 0.35 * cos(a))
                    y, z = 3.68 + 1.69 * (1 - cos(a)), 0.34 * sin(a) - 0.35
                angle = t * 4.6 if outer else -pi * t
                w = 0.06 + (0.21 if outer else 0.085) * sin(pi * t)
                dx, dy = w * cos(angle), w * sin(angle)
                row = [(x - dx, y - dy, z), (x, y, z + 0.12), (x + dx, y + dy, z)]
                if last:
                    for j in range(2):
                        sheen = ["#314958", "#859ea8", "#f6ffff", "#ced9d7", "#62737b"]
                        tone = sheen[int(t * 10 + 2 * j) % len(sheen)]
                        f.quad(last[j], last[j + 1], row[j + 1], row[j], tone)
                last = row


def steps(f):
    """Two flights flanking the raised garden. Heights meet the recessed doors."""
    f.box(0, 1.2, 1.6, 24.6, 2.4, 3.2, "#c6b6a4")
    f.box(0, 1.25, 6.7, 14, 2.5, 7, "#b89c8e")
    f.box(0, 2.54, 6.7, 14.22, 0.14, 7.23, "#efddcb")
    f.tile(0, 2.63, 6.7, 13.34, 6.48, "#8a9c4e")
    for side in (-1, 1):
        for j in range(14):
            y = 2.4 * (1 - j / 14)
            z = 3.2 + j * 0.45 + (0.7 if j >= 7 else 0)
            depth = 1.15 if j == 6 else 0.45
            x = side * 9.65
            f.tile(x, y, z + depth / 2, 5.3, depth, "#d4c4ac")
            f.face(x, y - 0.086, z + depth, 5.3, 0.173, "#92847a")
            if f.detail:
                f.face(x, y - 0.018, z + depth + 0.012, 5.3, 0.037, "#f3dfbf")
        f.box(side * 7.03, 1.25, 6.7, 0.21, 2.5, 7, "#c6a897")
        # Sloping outer parapet follows the steps down to the square.
        a, b = side * 12.19, side * 12.45
        for u in (a, b):
            f.quad((u, 0, 3.2), (u, 0, 10.2), (u, 0.43, 10.2), (u, 2.79, 3.2), "#caab9c")
        f.quad((a, 2.79, 3.2), (b, 2.79, 3.2), (b, 0.43, 10.2), (a, 0.43, 10.2), "#f6dbc3")
        f.face(side * 12.32, 0.215, 10.2, 0.26, 0.43, "#c4aa98")
        x = side * 14.9
        f.box(x, 0.9, 5.1, 5.1, 1.8, 10.2, "#c2a292")
        f.tile(x, 1.82, 5.1, 5.1, 10.2, "#588043")
        for i in range(5):
            f.m.crown(
                *f.p(x - side * 0.8, 3.84 - i * 0.23, 1.3 + i * 1.88),
                1.52,
                2.54,
                ["#578332", "#6c9838", "#709938"][i % 3],
                8,
                i,
            )
        for i in range(3):
            u = side * (2.76 + 0.17 * i)
            f.m.crown(*f.p(u, 3.4, 4.22 + 1.45 * i), 0.82, 2.11, "#386842", 6, i)
        for u in (3.83, 5.42, 10.3):
            f.m.cyl(*f.p(side * u, 2.71, 1.57), 0.43, 0.62, "#853e34", 8)
            f.m.crown(*f.p(side * u, 3.62, 1.57), 0.63, 1.71, "#376341", 6, u)
    # Staggered courses of pale rusticated blocks on the three low retaining walls.
    for x, width, rows in ((0, 14, 6), (-14.9, 5.1, 4), (14.9, 5.1, 4)):
        h = (2.48 if not x else 1.78) / rows
        if f.detail:
            for j in range(rows):
                for i in range(-1, round(width) + 1):
                    a = i * 1.27 + (j % 2) * 0.635
                    left, right = max(0, a), min(width, a + 1.27)
                    if right - left > 0.05:
                        f.beam(
                            x + (left + right - width) / 2,
                            (j + 0.5) * h,
                            10.2,
                            right - left - 0.037,
                            h - 0.036,
                            0.073,
                            "#e2c8b8" if (i + j) % 3 else "#d4b8a4",
                        )
        f.box(x, h * rows, 10.28, width + 0.16, 0.11, 0.32, "#f2dbc4")
    f.box(0, 2.68, 5.52, 4.84, 0.16, 4.31, "#eee4cd")
    f.tile(0, 2.78, 5.52, 4.44, 3.95, "#694e42")
    ribbon(f.at(0, 5.52))


def flagstaff(f):
    # The photo shows a red stepped plinth surrounded by a low polygonal rail.
    contact(f, 0, 0, 2.1, 2.1, 0.073)
    for i, r in enumerate([1.43, 1.2, 0.93]):
        f.m.cyl(*f.p(0, 0.14 + 0.19 * i, 0), r, 0.19, "#a82b2c", 8)
    f.box(0, 0.99, 0, 0.96, 0.78, 0.96, "#a92626")
    f.box(0, 1.42, 0, 1.01, 0.08, 1.01, "#c4c8be")
    f.m.cyl(*f.p(0, 18.7, 0), 0.103, 34.6, "#929ca5", 10)
    f.m.crown(*f.p(0, 36.04, 0), 0.19, 0.41, "#c7c3ad", 7)
    flag(f.at(0, 0, pi - 0.13), False, scale=1.55, top=35.62, show_emblem=True)
    for j in range(8):
        a = j * pi / 4
        section = f.at(-3.55 * sin(a), 3.55 * cos(a), a)
        for y in (0.18, 0.84):
            section.box(0, y, 0, 2.95, 0.076, 0.075, "#ced3d4")
        section.box(-1.47, 0.52, 0, 0.103, 1, 0.103, "#a2adb3")
        if f.detail:
            for i in range(1, 10):
                section.box(-1.47 + 0.294 * i, 0.5, 0, 0.033, 0.63, 0.033, "#aab7bc")


def lamp(f):
    f.m.cyl(*f.p(0, 3.97, 0), 0.094, 7.94, "#263637", 7)
    for side in (-1, 1):
        for i in range(6):

            def at(t, dy, side=side):
                return side * 1.26 * t * t, 6.96 + 1.13 * t + dy, 0

            a, b = i / 6, (i + 1) / 6
            f.quad(at(a, 0), at(a, 0.13), at(b, 0.13), at(b, 0), "#393c37")
        f.m.crown(*f.p(1.28 * side, 8.17, 0), 0.43, 0.29, "#f8e8bb", 8)


def relief(f):
    """Low stone panel. Suggest the sun and figures without inventing lettering."""
    f.box(0, 0.88, 0, 17.3, 1.76, 1.6, "#8e463b")
    f.box(0, 3.08, 0, 17.25, 4.96, 1.55, "#e5dbcb")
    for i in range(3):
        f.beam(0, 0.32 + i * 0.46, 0.8, 17.36, 0.44, 0.24 - i * 0.06, "#98483d")
    if f.detail:
        for j in range(7):
            f.face(-7.22 + 2.41 * j, 3.42, 0.8, 2.38, 3.78, "#d8cebd")
        for j in range(18):
            a = j * tau / 18
            f.tri(
                (0, 4.85, 0.84),
                (cos(a) * 1.76, 4.85 + 0.6 * sin(a), 0.84),
                (cos(a + 0.15) * 1.76, 4.85 + 0.6 * sin(a + 0.15), 0.84),
                "#f6f0d9",
            )
        # The silhouettes are schematic. Alternate a reader, an outstretched
        # arm and a figure reaching towards the sun on either side of the slab.
        for j, x in enumerate((-6.9, -4.34, -2.12, 1.68, 4.2, 6.53)):
            direction = 1 if x < 0 else -1
            y = 3.32 + 0.31 * sin(1.5 * j)
            head = (x + 0.22 * direction, y + 0.58, 0.88)
            f.m.crown(*f.p(*head), 0.32, 0.74, "#e9e2d1", 7)
            shoulder, hip = (0, 0), (-0.46 * direction, -1.01)
            arms = [
                [(-0.7, -0.67), (-0.43, 0.05), shoulder, (0.39, -0.58), (1.01, -0.38)],
                [(-1.26, 0.33), (-0.53, 0.12), shoulder, (0.48, 0.31), (1.37, 0.25)],
                [(-0.57, -0.83), (-0.71, -0.15), shoulder, (0.64, 0.52), (0.91, 1.09)],
            ][j % 3]
            for z, dy, tone in [(0.86, -0.09, "#baae98"), (0.94, 0, "#f4ecd9")]:
                ink(f, x, y + dy, z, 0.75, tone, [shoulder, hip])
                ink(f, x, y + dy, z, 0.24, tone, arms)
                ink(f, x, y + dy, z, 0.36, tone, [(-1.12, 1.79 - y), hip, (0.45, 1.8 - y)])
            if j % 3 == 0:
                for sign in (-1, 1):
                    u = x + 0.31
                    v = u + sign * 0.8
                    f.quad((u, y - 0.71, 1), (v, y - 0.48, 1), (v, y, 1), (u, y - 0.22, 1), "#e9d8b9")


def planting(f):
    rng = Random(2007)
    # Layered evergreen border with a taller, spreading tree behind the relief.
    for x in (94, 143):
        f.box(x, 0.31, 51.8, 15.9, 0.62, 7.28, "#c7b6a6")
        f.tile(x, 0.63, 51.8, 15.7, 7.1, "#456e44")
        for j in range(10):
            for z in (50.3, 53.86):
                u = x + (j - 4.5) * 1.55
                h = rng.uniform(2.3, 5.2) if z < 52 else rng.uniform(1.68, 2.6)
                f.m.crown(u, 0.61 + h / 2, z, 1.63, h, rng.choice(["#376642", "#548339", "#476f3c"]), 6, j)
    f.m.cyl(94, 5.9, 54.3, 0.47, 11.8, "#624e39", 7)
    for i in range(57):
        x, z = rng.uniform(-6.7, 6.7), rng.uniform(-3.7, 2.6)
        f.m.crown(
            94 + x,
            17 - abs(x) * 0.67 + sin(i) * 2.4,
            54.3 + z,
            2.52 + 0.76 * sin(i),
            7.52,
            rng.choice(["#34704a", "#487d3b", "#598738", "#689137"]),
            6,
            i,
        )

    # Smaller sunlit tips soften the silhouette at eye level.
    for i in range(87 if f.detail else 27):
        a, h = i * 2.4, rng.uniform(0, 1)
        r = (1 - h**3) * rng.uniform(0.64, 1.08)
        f.m.crown(
            94 + 8.1 * r * sin(a),
            12 + h * 9,
            54.3 + 4.72 * r * cos(a),
            rng.uniform(1.3, 2.2),
            rng.uniform(2, 4.2),
            rng.choice(["#517a36", "#71963c", "#467e3f"]),
            6,
            a,
        )

    # The slim tree is just off the sightline from the tip of the pool.
    x, z = 130, 65
    f.m.cyl(x, 6.12, z, 0.45, 12.24, "#705342", 8)
    f.m.cyl(x, 0.16, z, 1.64, 0.29, "#b5a99a", 12)
    f.m.cyl(x, 0.33, z, 1.45, 0.09, "#6a8142", 12)
    for i in range(9):
        r = 2.75 - 1.84 * (i / 8) ** 2
        for k in range(6):
            a = i * 0.75 + k * tau / 6
            f.m.crown(
                x + r * cos(a) * 0.58,
                8.4 + i * 2.86 + 0.76 * sin(a),
                z + r * sin(a) * 0.58,
                r * 0.59,
                8.13,
                ["#315f42", "#45804f", "#527a38", "#3c733d"][k % 4],
                6,
                a,
            )
        if f.detail:
            for k in range(10):
                a = k * 2.4 + i
                f.m.crown(
                    x + 0.94 * r * cos(a),
                    8.1 + i * 2.86 + 1.36 * sin(a),
                    z + 0.94 * r * sin(a),
                    r * 0.35,
                    rng.uniform(3.6, 6.5),
                    rng.choice(["#316f53", "#497538", "#376947"]),
                    5,
                    a,
                )
    for x, z, h in [(129.4, 52, 12.4), (106.2, 52, 8.6), (83, 53, 13.2), (147, 50, 9.7)]:
        f.m.cyl(x, h * 0.29, z, 0.21, h * 0.58, "#625341", 7)
        for j in range(4):
            f.m.crown(
                x,
                h * (0.36 + j * 0.16),
                z,
                h * (0.18 - j * 0.032),
                h * 0.46,
                "#2e5b47" if j < 2 else "#37694c",
                7,
                j,
            )


def forecourt(f):
    # The fountain, flagstaff and garden sculpture are separate objects.
    plaza = f.at(116, 77)
    plaza.tile(0, 0.026, 0, 69, 42, "#e1d6c2")
    for i in range(23):
        for j in range(14):
            if (i + j) % 2:
                plaza.tile(3 * (i - 11), 0.04, 3 * (j - 6.5), 2.97, 2.97, "#d5cdbc")
    if f.detail:
        for i in range(1, 23):
            plaza.tile(-34.5 + 3 * i, 0.054, 0, 0.033, 42, "#b7ad99")
        for j in range(1, 14):
            plaza.tile(0, 0.055, -21 + 3 * j, 69, 0.033, "#b7ad99")
    steps(f.at(118, 48))
    planting(f)
    flagstaff(f.at(118, 63))
    relief(f.at(92, 57.4))
    lamp(f.at(132, 57.55))
    old_fountain(f.at(118, 78))
