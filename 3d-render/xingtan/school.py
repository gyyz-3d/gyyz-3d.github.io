"""The stepped school facade facing the river. See docs/xingtan/references.md."""

from math import cos, pi, sin
from random import Random

from facade import GLASS, MOTTO, SKY, Frame, strokes
from fruit import sculpture
from mesh import Mesh, tint

IVORY, EDGE, OCHRE = "#f5ecd8", "#fffae8", "#d89a51"
ROOF = "#78878a"
BAY = 4.1


def arch(f, x, y, z, width, rise, color):
    n = 14 if f.detail else 6
    for i in range(n):
        a, b = i * pi / n, (i + 1) * pi / n

        def point(t, rim):
            return x + (width / 2 + rim) * cos(t), y + (rise + rim) * sin(t), z

        f.tri((x, y, z), point(a, 0), point(b, 0), color)
        if f.detail:
            f.quad(point(a, 0), point(a, 0.095), point(b, 0.095), point(b, 0), "#907659")


def glazing(f, x, lo, hi, width, tone, panes=4):
    h = hi - lo
    f.face(x, lo + h / 2, 0.036, width, h, tone)
    if f.detail:
        # Silver mullions, transoms and a pair of sliding sashes below each arch.
        for i in range(1, panes):
            f.face(x + width * (i / panes - 0.5), lo + h / 2, 0.075, 0.052, h, "#cbd3cf")
        for i in range(1, round(h / 1.3)):
            f.face(x, lo + h * i / round(h / 1.3), 0.079, width, 0.06, "#c7d3cf")
        f.beam(x, lo, 0.03, width + 0.1, 0.11, 0.21, EDGE)
        f.shade(x, hi, 0.09, width - 0.1, 0.23, "#2a4351")
    else:
        f.face(x, lo + h / 2, 0.06, 0.1, h, "#a4b5b2")


def roof(f, width, depth, height):
    f.box(0, height - 0.18, -depth / 2, width + 0.24, 0.36, depth + 0.26, EDGE)
    f.tile(0, height + 0.02, -depth / 2, width - 0.55, depth - 0.56, ROOF)
    for i in range(1, round(width / 2.4)):
        f.tile(-width / 2 + i * 2.4, height + 0.063, -depth / 2, 0.084, depth - 0.53, "#a2b1af")
    if f.detail:
        for side in [-1, 1]:
            f.box(side * (width / 2 - 0.1), height + 0.18, -depth / 2, 0.21, 0.44, depth, IVORY)
            f.box(0, height + 0.18, -depth / 2 + side * (depth / 2 - 0.1), width, 0.44, 0.2, IVORY)
        for i in range(1, round(depth / 3)):
            f.tile(0, height + 0.04, -3 * i, width - 0.5, 0.07, "#a2aaa3")


def window_rows(f, width, count, floors, step=4.1):
    for floor in range(floors):
        y = 2.18 + floor * step
        for i in range(count):
            x = width * ((i + 0.5) / count - 0.5)
            w = width / count * 0.77
            f.face(x, y, 0.032, w, step * 0.58, SKY if (i + floor) % 4 else GLASS)
            if f.detail:
                f.face(x, y, 0.064, 0.08, step * 0.59, IVORY)
                f.face(x, y + 0.51, 0.072, w, 0.066, EDGE)
                f.beam(x, y - step * 0.29, 0.04, w + 0.13, 0.12, 0.16, IVORY)


def wing(f, bays, rows, depth, *, center=False, open_floor=False):
    width, top = bays * BAY, rows[-1][1]
    height = top + 2.6
    f.box(0, height / 2, -depth / 2, width, height, depth, IVORY)
    roof(f, width, depth, height)
    if center:
        # Six lunettes rise towards the ridge. The tiled triangle sits behind the cornice.
        for i in range(13):
            x = (i - 6) * 1.87
            f.tile(
                x,
                height + 3.19 - abs(x) * 3.1 / (width / 2 + 0.18),
                -depth / 2,
                0.105,
                depth + 0.48,
                "#b4c4bd",
            )
        for end in (0, -depth):
            f.tri(
                (-width / 2, height - 0.01, end),
                (0, height + 3.1, end),
                (width / 2, height - 0.01, end),
                IVORY,
            )
        for s in (-1, 1):
            a = s * (width / 2 + 0.18)
            f.quad(
                (a, height, 0.34),
                (0, height + 3.1, 0.34),
                (0, height + 3.1, -depth - 0.32),
                (a, height, -depth - 0.32),
                ROOF,
            )
            f.quad(
                (a, height - 0.58, 0.34),
                (0, height + 2.52, 0.34),
                (0, height + 3.11, 0.34),
                (a, height + 0.01, 0.34),
                EDGE,
            )
        f.box(0, height + 3.14, -depth / 2, 0.32, 0.19, depth + 0.88, "#9ba5a7")
    for i in range(bays):
        x = (i - (bays - 1) / 2) * BAY
        for j, (lo, hi) in enumerate(rows):
            tone = GLASS if (i + 2 * j) % 5 == 0 else SKY
            glazing(f, x, lo, hi, 3.34, tone)
        rise = [1.36, 1.92, 2.76, 2.76, 1.92, 1.36][i] if center else 1.64
        arch(f, x, top, 0.05, 3.34, rise, OCHRE)
        if open_floor or center:
            glazing(f, x, 0.24, 4.07, 3.6, GLASS)
    for i in range(bays + 1):
        x = (i - bays / 2) * BAY
        f.beam(x, top / 2, 0, 0.36 if i in (0, bays) else 0.64, top, 0.23, IVORY)
    if f.detail:
        for lo, hi in rows:
            for y in (lo - 0.19, hi + 0.21):
                f.face(0, y, 0.045, width, 0.043, "#d5c8ae")
    for s in (-1, 1):
        wall = f.at(s * width / 2, -depth / 2, -s * pi / 2)
        window_rows(wall, depth - 1, 5, int((height - 1) / 4.6), 4.6)
    window_rows(f.at(0, -depth, pi), width, bays, int((height - 1) / 4.5), 4.5)


def main(f):
    wing(f, 6, [(5, 8.6), (9.4, 14.4), (15.5, 22.5), (26.4, 30.3), (31.8, 37.3)], 18, center=True)
    for s in (-1, 1):
        wing(f.at(s * 4.5 * BAY, -1.6), 3, [(0.8, 4), (5, 13.8), (17, 21.4), (23, 26.8)], 16.4)
        wing(f.at(s * 7 * BAY, -3.5), 2, [(5, 14), (17, 21.4)], 14.5, open_floor=True)
        wing(f.at(s * 9.5 * BAY, -0.65), 3, [(5, 14), (17, 21.4)], 17.35, open_floor=True)
        wing(f.at(s * 13.5 * BAY, -3), 5, [(0.8, 4), (5, 13.6)], 15)
    # Historic lettering reads left to right, unlike the vertical Guanshanhu motto.
    f.face(0, 24.45, 0.25, 24.6, 3.72, IVORY)
    for i, paths in enumerate(MOTTO[4:] + MOTTO[:4]):
        glyph = [[(int(a), int(b), 1.24) for a, b in (p.split(",") for p in path.split())] for path in paths]
        strokes(f, glyph, (i - 3.5) * 2.97, 24.44, 0.34, 1.92, 2.14, "#ab302e", "#4a2934")
    for i in range(12):
        height = 0.2 * (12 - i)
        f.box(0, height / 2, 1.9 + i * 0.41, 17.4 + 0.3 * i, height, 0.41, "#c4ada1")
    f.box(0, 1.2, 0.85, 17.7, 2.4, 1.7, "#d6bca6")
    for x in (-8.2, -4.1, 0, 4.1, 8.2):
        f.beam(x, 3.51, 0, 0.7, 2.62, 0.84, EDGE)
    f.beam(0, 4.61, 0, 17.25, 0.28, 1.78, IVORY)


def block(f):
    # Eleven bays and alternating paired fans on the square-windowed end building.
    f.box(0, 13.4, -11, 39, 26.8, 22, "#e3d6bd")
    roof(f, 39, 22, 26.8)
    for s in (-1, 1):
        wall = f.at(s * 19.5, -11, -s * pi / 2)
        window_rows(wall, 20.8, 6, 6)
    window_rows(f.at(0, -22, pi), 37, 11, 6)
    for i in range(11):
        x = (i - 5) * 3.46
        for j in range(6):
            glazing(f, x, 1.23 + 4.04 * j, 3.54 + 4.04 * j, 2.35, GLASS if (j + i) % 3 else SKY, 2)
        if i < 6 and not i % 2:
            arch(f, x + 1.73, 24.02, 0.05, 5.8, 1.83, GLASS)
            f.face(x + 1.73, 24.82, 0.09, 0.82, 1.75, IVORY)
        if i in (7, 9):
            arch(f, x + 1.73, 19.83, 0.05, 5.8, 1.65, GLASS)
            f.face(x + 1.73, 20.56, 0.09, 0.82, 1.6, IVORY)
    for i in range(12):
        f.beam((i - 5.5) * 3.46, 12.9, 0, 0.4, 25.8, 0.15, IVORY)
    f.box(-2, 28.1, -12, 25, 2.6, 7, IVORY)
    f.face(-2, 28.1, -8.45, 24, 1.89, GLASS)
    f.box(-2, 29.48, -12, 26, 0.31, 7.8, ROOF)


def rear(f):
    # Obscured courtyard. The panoramic view and the riverside clip constrain
    # the silhouettes, not the depth or uses of the rear wings.
    for x, z, width, depth, floors in [
        (48, 22, 22, 18, 5),
        (95, 16, 69, 13, 5),
        (151, 17, 39, 13, 5),
        (183, 23, 23, 16, 6),
    ]:
        body = f.at(x, z)
        h = floors * 3.64 + 1
        body.box(0, h / 2, -depth / 2, width, h, depth, "#d4c3aa")
        roof(body, width, depth, h)
        # Low roof access enclosures and parapet trim are illustrative.
        for pos in [0] if width < 40 else [-19, 19]:
            body.box(pos, h + 1.04, -depth * 0.59, 7.4, 2.09, 4.55, IVORY)
            body.box(pos, h + 2.15, -depth * 0.59, 8, 0.29, 5.1, "#7a8584")
            body.face(pos, h + 0.99, -depth * 0.59 + 2.31, 5, 1.04, GLASS)
            for i in (-2, -1, 0, 1, 2):
                body.face(pos + i, h + 0.99, -depth * 0.59 + 2.36, 0.12, 1.1, IVORY)
            for i in range(3):
                body.box(pos - 4.8, h + 0.38, -depth * 0.68 + i * 1.53, 1.02, 0.78, 1.22, "#d4d4c5")
        for sign in (-1, 1):
            wall = body.at(0, -depth / 2 + sign * depth / 2, 0 if sign > 0 else pi)
            window_rows(wall, width - 1, round(width / 3.9), floors, 3.64)
            if width < 40:
                for i in range(floors):
                    wall.beam(0, 3.64 * i + 0.47, 0, width - 1, 0.31, 1.18, IVORY)
                    wall.beam(0, 3.64 * i + 0.93, 1, width - 1, 0.78, 0.18, "#ad9b82")
        for sign in (-1, 1):
            window_rows(body.at(sign * width / 2, -depth / 2, -sign * pi / 2), depth - 2, 3, floors, 3.64)
    for x in range(16, 193, 8):
        f.tree(x, -2.5, 6 + (x % 5))
    for x in range(68, 172, 8):
        f.tree(x, 26, 5 + (x % 7))


def old_fountain(f):
    # The same sculpture before relocation, in a diamond pool without the
    # new campus's red bridges or jets. Use the cooler metal of the 2007 photo.
    rim = f.at(0, 0, pi / 4)
    rim.box(0, 0.26, 0, 13.7, 0.48, 13.7, "#93584c")
    rim.tile(0, 0.66, 0, 11.9, 11.9, ("#3f8078", "#316960", "#20504a", "#215f51"))
    if f.detail:
        for i in range(134):
            x, z = 5.2 * sin(i * 4.98), 5.16 * cos(i * 9.31)
            rim.tile(x, 0.681, z, 0.36 + 0.21 * sin(i), 0.039, "#74a996")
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
    metal = Mesh()
    sculpture(Frame(metal, f.detail, 0, 0, 0), running=False)
    for a, b, c, tone in metal.triangles:
        if min(a[1], b[1], c[1]) >= 3.54:
            colors = tone if isinstance(tone, tuple) else (tone,) * 3
            tone = tuple(tint(color, "#b2c0cd", 0.68) for color in colors)
        elif tone in ("#494647", "#4e4f4d", "#373737", "#434543", "#444644"):
            tone = "#254e42"
        f.tri(a, b, c, tone)


def forecourt(f):
    for s in (-1, 1):
        f.box(118 + 14 * s, 0.4, 58.2, 5, 0.78, 17, "#cbb699")
        f.box(118 + 14 * s, 0.89, 58.2, 4.7, 0.4, 16.7, "#569044")
        for i in range(6):
            f.m.crown(118 + 14 * s, 1.89, 51.3 + 2.75 * i, 1.32, 1.92, "#598e45", 8)
        for x in [118 + 15 * s, 118 + 32 * s]:
            f.tree(x, 53, 9.8)
    f.box(90, 1.6, 56, 17, 3.2, 1.6, "#eedfc7")
    f.box(90, 0.32, 56.83, 17.3, 0.64, 0.34, "#99604c")
    for i in range(15):
        f.m.crown(83 + i, 3.33, 56, 0.93, 1.42, "#619042", 6)
    # A vine-covered wall and broad canopy flank the stairs to the left.
    rng = Random(2007)
    for i in range(49):
        x = rng.uniform(81.6, 98.4)
        length = rng.uniform(0.63, 2.34)
        f.m.crown(x, 3.46 - length / 2, 56.92, 0.25, length, "#416b41", 4)
    f.m.cyl(96, 5.9, 60, 0.42, 11.8, "#694f3b", 7)
    for i in range(20):
        x, z = rng.uniform(-5.5, 5.5), rng.uniform(-3, 3)
        f.m.crown(
            96 + x,
            16 - abs(x) + sin(i) * 2,
            60 + z,
            4.7,
            9.86,
            rng.choice(["#437a54", "#497d3e", "#548543"]),
            6,
            i,
        )
    # Columnar tree in the centre of both front photographs.
    f.m.cyl(122, 5.6, 61, 0.44, 11.2, "#6e5646", 7)
    for i in range(6):
        radius = 3.3 - i * 0.24
        for k in range(5):
            a = i * 0.75 + k * 1.257
            f.m.crown(
                122 + radius * cos(a) / 2,
                9.5 + i * 4.11 + sin(a),
                61 + radius * sin(a) / 2,
                radius * 0.59,
                10.21,
                ["#518557", "#658c47", "#38855a"][k % 3],
                6,
                a,
            )
    for sign in (-1, 1):
        for k in range(5):
            x, z = 118 + sign * (20 + 2.4 * k), 51.2 + (k % 3) * 1.49
            f.m.crown(x, 1.63, z, 2.2, 2.83, "#55833a", 7, k)
            f.m.crown(x + 0.62, 2.67, z, 1.26, 1.46, "#81a949", 7, k)
        for k in range(4):
            x = 118 + sign * (8 + 0.45 * k)
            z = 49.9 + 1.23 * k
            f.m.cyl(x, 2.765 - k * 0.6, z, 0.46, 0.73, "#aa6347", 8)
            f.m.crown(x, 3.2 - k * 0.6, z, 0.71, 0.76, "#cc5336", 7)
    old_fountain(f.at(118, 78))
    if f.detail:
        for x in range(80, 150, 3):
            f.tile(x, 0.035, 79.5, 0.028, 43, "#b8aa91")
        for z in range(58, 102, 3):
            f.tile(115, 0.037, z, 70, 0.028, "#b8aa91")


def build(m, detail):
    f = Frame(m, detail, 0, 0, 0)
    main(f.at(118, 48))
    block(f.at(32, 46))
    rear(f)
    forecourt(f)
