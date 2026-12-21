"""Xingtan Lane sports hall and the courts beside the river.

The deep eaves, pier rhythm, gallery bands, figure frieze and striped shelters
come from the old photos. Footprints, back walls, pool lanes, court lines and
fittings are estimates. The present Guanshanhu sports grounds are separate.
"""

from itertools import pairwise
from math import cos, hypot, pi, sin

from court import arc, basket
from facade import Frame, contact

PORCELAIN, SILL, SOFFIT = "#f4ecda", "#c8c8bf", "#817f79"
METAL, TEAL, IVORY = "#809ca1", "#2c695e", "#fff7db"
GLASS = ("#233b43", "#273d4d", "#577181", "#405768")


def ink(f, x, y, z, width, color, path):
    """Raised strips on the vertical surface of a sign or relief."""
    for (a, b), (c, d) in pairwise(path):
        k = width / (2 * hypot(d - b, c - a))
        dx, dy = (b - d) * k, (c - a) * k
        f.quad(
            (x + a - dx, y + b - dy, z),
            (x + c - dx, y + d - dy, z),
            (x + c + dx, y + d + dy, z),
            (x + a + dx, y + b + dy, z),
            color,
        )


def hall_sign(f):
    # Reading of the five dark characters over the court: 一中体育馆.
    paths = (
        "1,7 15,7",
        "2,3 2,11 14,11 14,3 2,3|8,0 8,15",
        "5,0 1,7|3,4 3,16|5,5 16,5|10,0 10,16|10,5 8,9 5,13|11,5 13,9 16,12|7,12 14,12",
        "7,0 9,2|1,3 15,3|7,3 3,6 13,6|11,4 15,7|4,16 4,8 12,8 12,15 10,15|4,10 12,10|4,13 12,13",
        "3,0 0,7|2,4 6,4 5,7|3,6 3,15 6,12|10,0 11,2|7,5 7,3 15,3 15,5|8,16 8,6 14,6 14,9 8,9|8,11 15,11 15,15 8,15",
    )
    for i, glyph in enumerate(paths):
        for path in glyph.split("|"):
            pairs = (map(int, coords.split(",")) for coords in path.split())
            stroke = [((a - 8) * 0.092, (8 - b) * 0.105) for a, b in pairs]
            ink(f, (i - 2) * 3.83, 9.22, 1.87, 0.18, "#573438", stroke)


def frieze(f):
    # A folded ribbon separates two rows of stylised athletes. The lettering
    # across the gallery is too indistinct to transcribe in its entirety.
    f.beam(16.4, 10.1, 1.57, 11, 5.36, 0.27, PORCELAIN)
    for j, color in enumerate(("#ce7d54", "#cfad68", "#83a8a5")):
        x, y = 11.42 + 0.18 * j, 9.9 + 0.18 * j
        ink(
            f,
            0,
            0,
            1.89,
            0.14,
            color,
            [
                (x, 12.7),
                (x, y + 0.32),
                (x + 0.32, y),
                (20.9 - j * 0.18, y),
                (21.22 - j * 0.18, y - 0.32),
                (21.22 - j * 0.18, 7.5),
            ],
        )
    if not f.detail:
        return
    for i in range(10):
        x, y = 12.95 + i % 5 * 1.78, 11.48 - i // 5 * 2.68
        reach = 0.27 + sin(i * 1.7) * 0.42
        bronze = "#9a6750" if i % 3 else "#587b7b"
        ink(f, x, y, 1.9, 0.22, bronze, [(0.21, 0.32), (-0.08, -0.2)])
        ink(f, x, y, 1.9, 0.26, bronze, [(0.32, 0.5), (0.32, 0.77)])
        ink(
            f,
            x,
            y,
            1.9,
            0.1,
            bronze,
            [
                (-0.65, -reach),
                (-0.34, 0.19),
                (0.13, 0.22),
                (0.45, 0.04),
                (0.8, reach),
            ],
        )
        ink(
            f,
            x,
            y,
            1.9,
            0.12,
            bronze,
            [
                (-0.73, -0.44),
                (-0.44, -0.62),
                (-0.08, -0.18),
                (0.45, -0.32),
                (reach, -0.93),
            ],
        )


def wall(f, span, bays, *, end=False, plaza=False):
    """Recessed dark glazing behind two projecting galleries and tall fins."""
    pitch = span / bays
    for y, h in ((1.58, 2.92), (5.08, 2.45), (12.49, 10.29)):
        depth = 0.58 if y > 10 else 0.03
        f.face(0, y, depth, span, h, GLASS)
        if f.detail:
            f.face(0, y + h / 2 - 0.28, depth + 0.03, span, 0.56, "#213546")
            for k in range(1, bays * 3):
                x = -span / 2 + k * pitch / 3
                f.face(x, y, depth + 0.06, 0.092 if k % 3 == 0 else 0.05, h, METAL)
            rows = round(h / 1.18)
            for k in range(1, rows):
                f.face(0, y - h / 2 + k * h / rows, depth + 0.065, span, 0.055, "#76878b")
            if y > 10:
                for i in range(bays):
                    x = (i + 0.5) * pitch - span / 2
                    f.beam(x, 13.03, depth, pitch - 0.48, 0.16, 0.22, "#9aa9a8")
                    if (i + bays) % 3:
                        f.face(x, 12.45, depth + 0.07, pitch / 3, 1.06, "#20313e")
                        f.quad(
                            (x - pitch / 6, 11.98, depth + 0.48),
                            (x + pitch / 6, 11.98, depth + 0.48),
                            (x + pitch / 6, 12.91, depth + 0.11),
                            (x - pitch / 6, 12.91, depth + 0.11),
                            "#7191a4",
                        )
                        f.beam(x, 11.97, depth + 0.41, pitch / 3, 0.065, 0.09, SILL)
    for i in range(bays + 1):
        x = pitch * i - span / 2
        f.beam(x, 12.3, 0.03, 0.55, 11.12, 1.51, PORCELAIN)
        f.beam(x, 3.38, 0.04, 0.42, 6.56, 0.95, SILL)
        if f.detail:
            f.face(x, 11.98, 1.56, 0.06, 10.4, SILL)
            f.face(x, 16.48, 1.56, 0.56, 2.24, "#dedbce")
            for sign in (-1, 1):
                f.beam(x + sign * 0.19, 7.26, 1.55, 0.074, 0.64, 0.061, SOFFIT)
    for y in (3.45, 6.86):
        f.beam(0, y, 0, span + 3.07, 1.14, 1.64, PORCELAIN)
        if f.detail:
            f.face(0, y - 0.47, 1.67, span + 3.07, 0.12, SILL)
            f.beam(0, y + 0.58, 1.63, span + 3.1, 0.11, 0.11, SILL)
            for i in range(1, bays * 4):
                f.face(-span / 2 + i * pitch / 4, y, 1.665, 0.022, 1.13, "#d3d0c5")
    if end:
        f.beam(0, 9.17, 1.55, pitch * 5.1, 4.18, 0.27, PORCELAIN)
        f.beam(0, 11.3, 1.55, pitch * 5.13, 0.17, 0.34, SILL)
        hall_sign(f)
        # Recessed central doors with a transom below the first gallery.
        for x in (-0.79, 0.79):
            f.beam(x, 1.33, 0.04, 1.55, 2.5, 0.28, METAL)
            f.face(x, 1.47, 0.35, 1.37, 1.98, GLASS)
            f.beam(x * 0.26, 1.32, 0.35, 0.064, 0.66, 0.13, IVORY)
        f.box(0, 0.11, 1.1, 4, 0.22, 2.14, SILL)
        f.box(0, 0.055, 2.46, 4.6, 0.11, 0.58, "#a89e91")
    if plaza:
        frieze(f)
        for i in (5, 9):
            x = (i + 0.5) * pitch - span / 2
            f.beam(x, 8.33, 0.13, pitch - 0.54, 1.93, 0.85, "#83463d")
            f.beam(x, 9.46, 0.12, pitch - 0.52, 0.45, 1.47, PORCELAIN)


def stairs(f):
    """Two opposing concrete flights and a return landing at the back corner."""
    f.box(-5.7, 1.54, 3.38, 2.24, 3.08, 5.55, SILL)
    f.box(5.7, 6.32, 1.96, 2.24, 0.28, 2.64, PORCELAIN)
    f.box(5.96, 3.13, 2.93, 0.34, 6.26, 0.34, SILL)
    f.box(-6.77, 3.51, 3.38, 0.21, 0.87, 5.55, PORCELAIN)
    f.box(6.74, 6.89, 1.96, 0.21, 0.87, 2.64, PORCELAIN)
    for reverse in (False, True):
        run = f.at(0, 2.92 if reverse else 5.01, pi if reverse else 0)
        y0, y1 = (3.08, 6.46) if reverse else (0, 3.08)
        n = 19 if f.detail else 8
        for i in range(n):
            top = y1 + (y0 - y1) * i / n
            h = min(top, 0.52)
            run.box(-4.58 + (i + 0.5) * 9.16 / n, top - h / 2, 0, 9.16 / n, h, 1.98, "#adaba1")
        for sign in (-1, 1):
            run.quad(
                (-4.58, y1 - 0.34, sign * 1.01),
                (4.58, max(0, y0 - 0.34), sign * 1.01),
                (4.58, y0 + 0.98, sign * 1.01),
                (-4.58, y1 + 0.98, sign * 1.01),
                PORCELAIN,
            )
            ink(run, 0, 1, sign * 1.02, 0.12, SOFFIT, [(-4.58, y1), (4.58, y0)])


def gym(f):
    contact(f, 0, 0, 34.38, 46.4, 0.02)
    f.box(0, 8.87, 0, 30.9, 17.74, 42.9, "#64747b", cap_bottom=False)
    for side in (f, f.at(0, 0, pi)):
        wall(side.at(0, 21.45), 30.9, 7, end=side is f)
        wall(side.at(-15.45, 0, pi / 2), 42.9, 15, plaza=side is f)
        for s in (-1, 1):
            side.box(s * 16.32, 12.38, 22.32, 1.31, 10.18, 1.31, PORCELAIN)
            side.box(s * 16.18, 3.43, 22.18, 1.37, 6.86, 1.37, SILL)
    stairs(f.at(-15.45, -14.3, pi / 2))

    # A shallow ridged roof behind a broad, level cream fascia.
    f.box(0, 17.85, 0, 35, 0.92, 47, PORCELAIN)
    f.box(0, 18.39, 0, 35.18, 0.16, 47.12, "#46515e")
    for side, tone in ((f, "#5c6571"), (f.at(0, 0, pi), "#495363")):
        side.quad((0, 20.14, 23.5), (17.48, 18.46, 23.5), (17.48, 18.46, -23.5), (0, 20.14, -23.5), tone)
        side.tri((-17.48, 18.46, 23.5), (17.48, 18.46, 23.5), (0, 20.14, 23.5), "#727882")
        if f.detail:
            for s in (-1, 1):
                ink(side, 0, 0, 23.52, 0.16, "#999da0", [(0, 20.14), (17.48 * s, 18.46)])
            for i in range(-20, 21):
                z = i * 1.13
                side.quad(
                    (0, 20.17, z),
                    (17.48, 18.49, z),
                    (17.48, 18.49, z - 0.06),
                    (0, 20.17, z - 0.06),
                    "#838b92",
                )
            for z in (-20.2, -4.1, 9.9, 19.8):
                side.box(17.12, 8.75, z, 0.18, 17.4, 0.18, METAL)
    f.box(0, 20.14, 0, 0.51, 0.17, 47.16, "#91999f")


def fence(f, width, height, count):
    """Green chain-link screens with the diamond weave clipped at the rails."""
    half = width / 2
    for i in range(count + 1):
        x = width * i / count - half
        f.box(x, height / 2 + 0.06, 0, 0.105, height + 0.12, 0.105, TEAL, cap_bottom=False)
    for y in (0.23, height):
        f.box(0, y, 0, width, 0.092, 0.092, TEAL)
    if not f.detail:
        f.face(0, height / 2, 0, width, 0.06, TEAL)
        return
    # Single strips instead of solid wire, so the court is visible through them.
    for sign in (-1, 1):
        for i in range(1, int((width + height) / 0.54)):
            t = i * 0.54
            a, b = max(0.08, height - t), min(height, width + height - t)
            if a >= b:
                continue
            path = [(sign * (t + y - height - half), y) for y in (a, b)]
            ink(f, 0, 0, sign * 0.018, 0.024, "#478471", path)


def court(f):
    """Two-point keys, older trapezoidal paint and white courtside markings."""
    n, lw = (40, 0.094) if f.detail else (16, 0.16)
    f.tile(0, 0.17, 0, 28, 15, ("#449075", "#378266", "#438970", "#35856b"))
    f.tile(0, 0.21, 0, lw, 15, IVORY)
    arc(f, 0, 0.22, 0, 1.82, lw, IVORY, n)
    for side in (f, f.at(0, 0, pi)):
        side.tile(0, 0.21, -7.5, 28, lw, IVORY)
        side.tile(-14, 0.21, 0, lw, 15.05, IVORY)
        side.quad((-14, 0.19, 3), (-8.24, 0.19, 1.8), (-8.24, 0.19, -1.8), (-14, 0.19, -3), "#347565")
        side.tile(-8.24, 0.21, 0, lw, 3.6, IVORY)
        for sign in (-1, 1):
            a, b = 3 * sign, 1.8 * sign
            side.quad(
                (-14, 0.21, a),
                (-8.24, 0.21, b),
                (-8.24, 0.21, b + lw),
                (-14, 0.21, a + lw),
                IVORY,
            )
            side.tile(-13.24, 0.21, sign * 6.25, 1.56, lw, IVORY)
        arc(side, -12.48, 0.21, 0, 6.25, lw, IVORY, n, -pi / 2, pi / 2)
        arc(side, -8.24, 0.21, 0, 1.8, lw, IVORY, n // 2, -pi / 2, pi / 2)
        if f.detail:
            for i in range(8):
                a = pi / 2 + i * pi / 8
                arc(side, -8.24, 0.21, 0, 1.8, lw, IVORY, 2, a, a + pi / 14)
            side.tile(-14.33, 0.18, 0, 1.45, 1.51, "#276651")
        basket(side.at(-13, 0, -pi / 2, lift=0.06), f.detail)


def courts(f):
    f.box(0, 0.055, 0, 34, 0.11, 48, TEAL, cap_bottom=False)
    f.tile(0, 0.12, 0, 34, 48, "#508e69")
    for side in (f, f.at(0, 0, pi)):
        court(side.at(0, 10.94))
        fence(side.at(0, 23.67), 33.2, 4.15, 11)
        for z in (-12.4, 12.4):
            fence(side.at(-16.6, z, pi / 2), 22.54, 4.15, 7)
        for x in (-9, 9):
            side.box(x, 0.33, 21.76, 6.8, 0.46, 0.52, "#c6bba5")
            side.box(x, 0.59, 21.76, 7.1, 0.13, 0.6, "#f6e2bf")
            if f.detail:
                for i in range(-5, 6):
                    side.tile(x + i * 0.61, 0.67, 21.76, 0.036, 0.58, "#ab9f89")


def shelter(f, span, depth, stripes):
    """The striped, pale green barrel awning beside the sports hall."""
    w = span / 2
    n = 12 if f.detail else 4
    for sign in (-1, 1):
        x = sign * w
        f.box(x, 2.57, 0, 0.13, 0.26, depth, TEAL)
        for z in (-depth * 0.44, 0, depth * 0.44):
            f.box(x, 1.36, z, 0.16, 2.72, 0.16, SILL)
    for i in range(stripes):
        z1, z2 = depth * (i / stripes - 0.5), depth * ((i + 1) / stripes - 0.5)
        tone = ("#c8df8d", "#faf6da")[i % 2]
        for j in range(n):
            a, b = (k / n * 2 - 1 for k in (j, j + 1))
            y, h = 3.61 - 0.91 * a**2, 3.61 - 0.91 * b**2
            f.quad((a * w, y, z2), (b * w, h, z2), (b * w, h, z1), (a * w, y, z1), tone)
            if f.detail and (i == 0 or i == stripes - 1):
                ink(f, 0, 0, z2 if i else z1, 0.14, SILL, [(a * w, y), (b * w, h)])
        for x in (-w, w):
            f.quad((x, 2.7, z1), (x, 2.7, z2), (x, 2.39, z2), (x, 2.39, z1), tone)


def pool(f):
    """Shallow reflecting surface, tiled rim and lane ropes, with inferred equipment."""
    f.box(0, 0.09, 0, 15, 0.18, 30, "#d9d0bd", cap_bottom=False)
    f.tile(0, 0.195, 0, 13.12, 25.67, "#2f8488")
    f.tile(0, 0.21, 0, 12.62, 25.15, ("#64c6c5", "#6accc7", "#429fae", "#3292a7"))
    for side in (f, f.at(0, 0, pi)):
        side.box(0, 0.26, 12.85, 13.7, 0.15, 0.53, PORCELAIN)
        side.box(-6.59, 0.26, 0, 0.53, 0.15, 25.17, PORCELAIN)
        if f.detail:
            # Tile joints and drainage grates on the short and long decks.
            for i in range(-14, 15):
                side.tile(i * 0.5, 0.196, 14, 0.023, 1.88, "#afaba0")
            for i in range(-29, 30):
                side.tile(-7.18, 0.197, i * 0.5, 0.64, 0.021, "#afaba0")
            for i in range(-24, 25):
                side.tile(-6.59, 0.35, i * 0.51, 0.48, 0.022, "#a3bdba")
                side.tile(-7.11, 0.214, i * 0.51, 0.19, 0.49, "#879691")
                for j in (-0.18, -0.06, 0.06, 0.18):
                    side.tile(-7.11, 0.22, i * 0.51 + j, 0.22, 0.043, SILL)
            for z in (-10, 10):
                for delta in (-0.34, 0.34):
                    rail = [
                        (-6.78, 0.31),
                        (-6.78, 0.94),
                        (-6.59, 1.13),
                        (-6.22, 1.13),
                        (-5.96, 0.89),
                        (-5.96, 0.21),
                    ]
                    ink(side, 0, 0, z + delta, 0.082, "#cbdddd", rail)
    for i in range(6):
        x = (i - 2.5) * 2.1
        f.tile(x, 0.225, 0, 0.17, 22.3, "#348f9d")
        for z in (-11.14, 11.14):
            f.tile(x, 0.225, z, 1, 0.17, "#348f9d")
        if f.detail:
            f.box(x, 0.56, 12.98, 0.4, 0.56, 0.42, SILL)
            f.box(x, 0.91, 12.84, 0.73, 0.14, 0.73, "#3d82a3")
            for k in range(24):
                z = k - 11.6 + 0.2 * sin(k * 2 + i)
                f.tile(x + 0.71 * cos(4 * k + i), 0.235, z, 0.52 + 0.3 * sin(k), 0.06, "#93dbd2")
        if i < 5:
            n = 60 if f.detail else 5
            for j in range(n):
                color = "#cb694e" if j < n / 5 or j >= 4 * n / 5 else ("#f5eecf", "#397ba6")[j % 2]
                f.box(
                    x + 1.05,
                    0.265,
                    25 * ((j + 0.5) / n - 0.5),
                    0.113,
                    0.102,
                    25 / n,
                    color,
                    cap_bottom=False,
                )


def planting(f, w, d, n, tree_height):
    """Low clipped hedging under the trees, with a raised stone kerb."""
    f.box(0, 0.14, 0, w, 0.28, d, SILL, cap_bottom=False)
    f.tile(0, 0.295, 0, w - 0.31, d - 0.31, "#84a95f")
    for i in range(n):
        u = (i + 0.5) / n - 0.5
        x, z = (u * w, 0) if w > d else (0, u * d)
        f.tree(x, z, tree_height + 0.91 * sin(i + f.z), 0.3)
    if not f.detail:
        return
    for sign in (-1, 1):
        for i in range(2 * n):
            u = (i + 0.5) / (2 * n) - 0.5
            x, z = (u * w, sign * (d / 2 - 0.51)) if w > d else (sign * (w / 2 - 0.51), u * d)
            c = ("#65954b", "#71a647", "#669244", "#447946")[i % 4]
            f.m.crown(*f.p(x, 0.47, z), 0.49, 0.65 + 0.15 * sin(i), c, 6, i)


def build(m, detail):
    world = Frame(m, detail, 0, 0, 0)
    gym(world.at(174, 75))
    courts(world.at(154, 126))
    pool(world.at(182.5, 126))
    shelter(world.at(177.05, 106.24), 8.2, 8.36, 11)
    shelter(world.at(163.8, 100.12, pi / 2), 3.1, 12.06, 13)
    if detail:
        # Narrow benches run beneath the two striped canopies.
        for x, z, span, yaw in ((163.8, 100, 10, 0), (177.05, 103.81, 6, 0), (180, 106.9, 4, pi / 2)):
            seat = world.at(x, z, yaw)
            for edge in (-1, 1):
                seat.box(0, 0.49, edge * 0.17, span, 0.12, 0.29, "#bc8256")
            for u in (-0.44, 0, 0.44):
                seat.box(u * span, 0.215, 0, 0.18, 0.43, 0.61, SOFFIT)
    for x, z, w, d, n, h in (
        (192.65, 76, 2.37, 39, 7, 3.98),
        (149.15, 85.1, 3.75, 24, 5, 6.72),
        (188.87, 105.8, 4.6, 6.2, 2, 5.82),
        (173.31, 137.6, 2.23, 18.5, 4, 4.41),
        (181, 144.15, 11, 3.22, 3, 4.8),
    ):
        planting(world.at(x, z), w, d, n, h)
