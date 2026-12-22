"""Xingtan Lane sports hall and the courts beside the river.

The deep eaves, pier rhythm, gallery bands, figure frieze and striped shelters
come from the old photos. Footprints, back walls, pool lanes, court lines and
fittings are estimates. The present Guanshanhu sports grounds are separate.
"""

from math import cos, pi, sin

from court import arc, basket
from facade import Frame, contact, ink, strokes

PORCELAIN, SILL, SOFFIT = "#f4f3eb", "#c8c8bf", "#817f79"
METAL, TEAL, IVORY = "#809ca1", "#2c695e", "#fff7db"
GLASS = ("#233b43", "#273d4d", "#577181", "#405768")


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


def gallery_sign(f, pitch):
    # 高标准 (标 is behind a lamp) and 严要求. Trace only the visible red
    # shapes in the last group, without guessing the obscured text.
    words = (
        "7,0 9,2|0,3 16,3|4,5 12,5 12,8 4,8 4,5|1,16 1,10 15,10 15,16 13,16|5,12 11,12 11,15 5,15 5,12",
        "0,5 7,5|4,0 4,16|4,5 0,12|4,6 7,10|8,2 15,2|7,6 16,6|11,6 11,15 9,15|9,8 6,14|13,8 16,14",
        "1,2 4,5|0,14 4,9|9,0 4,7|7,4 7,16|11,0 13,3|7,4 16,4|11,4 11,15|7,8 15,8|7,11 15,11|7,15 16,15",
        "0,1 16,1|6,1 6,8|10,1 10,8|1,3 4,7|15,3 12,7|1,16 3,12 3,8 16,8",
        "0,1 16,1|6,1 6,8|10,1 10,8|2,4 14,4 14,8 2,8 2,4|0,11 16,11|8,8 5,13 14,16|12,11 10,14 2,16",
        "0,4 16,4|8,0 8,15 5,15|1,6 5,9|1,14 8,9|8,5 11,10 16,14|11,10 15,6|11,0 14,2",
    )
    # Irregular fragments of the last three silhouettes as seen above the trees.
    fragments = (
        "2,3 4,5|2,6 4,6 4,14 7,12|6,4 14,4|9,2 9,10 7,14|6,10 14,10|13,1 13,15",
        "4,4 13,4|4,7 12,7|2,9 14,9|8,0 7,6 2,13|10,5 14,12|8,8 8,16|5,12 12,12",
        "1,3 8,3|4,1 4,7|2,14 2,6 7,6 7,15|4,8 6,11 4,14|10,6 15,6|12,2 11,10 9,14|12,8 15,15",
    )
    for i, glyph in enumerate(words + fragments):
        x = (i + i // 3 - 6) * pitch
        if f.detail:
            paths = [[(*map(int, p.split(",")), 1.4) for p in line.split()] for line in glyph.split("|")]
            tone = "#b83847" if i < len(words) else "#b75b58"
            strokes(f, paths, x, 6.87, 1.77, 0.84, 0.84, tone, "#753d40")
        else:
            for j in (-1, 0, 1):
                f.face(x, 6.87 + j * 0.32, 1.72, 0.79 + 0.1 * sin(i * j), 0.23, "#b15a5a")


def frieze(f):
    """Two registers of pale, raised sporting figures. Poses are illustrative."""
    f.beam(16.4, 10.14, 1.57, 11, 5.52, 0.27, "#deded4")
    for x in (10.97, 21.83):
        f.beam(x, 10.14, 1.84, 0.14, 5.52, 0.08, SILL)
    for y in (7.46, 12.82):
        f.beam(16.4, y, 1.84, 11, 0.15, 0.08, SILL)
    # Folded return at each end of the central band.
    for i, tone in enumerate(("#92a2a1", "#fff5de", "#b7b3a2")):
        y = 10.06 + 0.105 * i
        a, b = 11.4 + 0.105 * i, 21.2 - 0.105 * i
        ink(
            f,
            0,
            0,
            1.92,
            0.105,
            tone,
            [(a, 12.75), (a, y + 0.35), (a + 0.35, y), (b - 0.35, y), (b, y - 0.35), (b, 7.52)],
        )
    if not f.detail:
        return

    # Hand-drawn poses. Each pair traces the arms or legs through their joints.
    # fmt: off
    poses = (
        ((-0.61, 0.18), (-0.3, 0.4), (0.37, 0.04), (0.68, 0.39),
         (-0.84, -0.27), (-0.52, -0.58), (0.45, -0.12), (0.33, -0.76)),
        ((-0.7, 0.51), (-0.34, 0.15), (0.48, 0.34), (0.72, 0.63),
         (-0.78, -0.82), (-0.34, -0.41), (0.27, -0.53), (0.73, -0.66)),
        ((-0.78, 0.03), (-0.35, 0.11), (0.37, 0.64), (0.04, 0.82),
         (-0.79, -0.48), (-0.51, -0.58), (0.37, -0.28), (0.61, -0.85)),
        ((-0.69, 0.67), (-0.33, 0.48), (0.48, 0.05), (0.75, -0.18),
         (-0.53, -0.88), (-0.39, -0.5), (0.4, -0.07), (0.72, -0.23)),
        ((-0.44, 0.82), (-0.31, 0.46), (0.39, 0.47), (0.57, 0.81),
         (-0.77, -0.3), (-0.39, -0.37), (0.34, -0.57), (0.64, -0.81)),
    )
    # fmt: on
    for i in range(10):
        x, y = 12.78 + i % 5 * 1.81, 11.46 - i // 5 * 2.61
        direction = 1 if i < 5 else -1
        limbs = [(u * direction, v) for u, v in poses[i * 3 % 5]]
        shoulder, hip = (direction * 0.09, 0.28), (-direction * 0.08, -0.14)
        for z, shift, tone in ((1.879, -0.05, "#879790"), (1.948, 0, "#fff9e9")):
            ink(f, x, y + shift, z, 0.28, tone, [shoulder, hip])
            ink(f, x, y + shift, z, 0.112, tone, [*limbs[:2], shoulder, *limbs[2:4]])
            ink(f, x, y + shift, z, 0.153, tone, [*limbs[4:6], hip, *limbs[6:]])
            # Round head in shallow relief against the stone field.
            head = x + 0.19 * direction, y + shift + 0.55, z
            for j in range(10):
                a, b = j * pi / 5, (j + 1) * pi / 5
                f.tri(
                    head,
                    (head[0] + 0.127 * cos(a), head[1] + 0.145 * sin(a), z),
                    (head[0] + 0.127 * cos(b), head[1] + 0.145 * sin(b), z),
                    tone,
                )


def clerestory(f, span, bays):
    """Three rows of separate dark metal windows recessed behind white piers."""
    pitch = span / bays
    f.face(0, 12.45, 0.11, span, 10.32, ("#c9ccc6", "#eae9dc", "#c4c8c6", "#d8ddd8"))
    for row, (lo, hi) in enumerate(((9.5, 11.6), (12.24, 14.55), (15.25, 17.46))):
        h, y = hi - lo, (hi + lo) / 2
        f.face(0, y, 0.2, span, h, GLASS if row < 2 else ("#304755", "#354652", "#253942", "#192f3a"))
        if not f.detail:
            f.face(0, y, 0.25, span, 0.078, SOFFIT)
            continue
        f.beam(0, lo - 0.07, 0.11, span, 0.14, 0.43, SILL)
        f.shade(0, hi, 0.24, span, 0.24 if row < 2 else 0.65, "#233446")
        f.face(0, y + 0.29, 0.29, span, 0.086, "#423b3c")
        for i in range(bays):
            x = (i + 0.5) * pitch - span / 2
            w = (pitch - 0.56) / 3
            for s in (-1, 1):
                f.face(x + s * w / 2, y, 0.28, 0.066, h, "#473f43")
                f.face(x + s * w / 2 + 0.034, y, 0.31, 0.018, h, METAL)
            if (row + i * 3) % 7 == 2:
                # Occasional propped-open transom.
                f.face(x, hi - 0.38, 0.32, w, 0.73, "#1c2833")
                f.quad(
                    (x - w / 2, hi - 0.64, 0.71),
                    (x + w / 2, hi - 0.64, 0.71),
                    (x + w / 2, hi, 0.33),
                    (x - w / 2, hi, 0.33),
                    GLASS,
                )
                f.beam(x, hi - 0.65, 0.65, w, 0.064, 0.1, SILL)


def wall(f, span, bays, *, end=False, plaza=False):
    """Recessed dark glazing behind two projecting galleries and tall fins."""
    pitch = span / bays
    clerestory(f, span, bays)
    depth = 0.03
    for y, h in ((1.58, 2.92), (5.08, 2.45)):
        f.face(0, y, depth, span, h, GLASS)
        if f.detail:
            f.face(0, y + h / 2 - 0.28, depth + 0.03, span, 0.56, "#213546")
            for k in range(1, bays * 3):
                x = -span / 2 + k * pitch / 3
                f.face(x, y, depth + 0.06, 0.092 if k % 3 == 0 else 0.05, h, METAL)
            rows = round(h / 1.18)
            for k in range(1, rows):
                f.face(0, y - h / 2 + k * h / rows, depth + 0.065, span, 0.055, "#76878b")
    for i in range(bays + 1):
        x = pitch * i - span / 2
        f.beam(x, 12.87, 0.03, 0.55, 9.36, 1.51, PORCELAIN)
        f.beam(x, 3.38, 0.04, 0.42, 6.56, 0.95, SILL)
        if f.detail:
            f.face(x, 12.86, 1.56, 0.057, 9.33, SILL)
            f.face(x, 17.17, 1.56, 0.55, 0.45, "#d0d3ce")
            f.shade(x, 8.19, 0.17, 0.56, 0.34, "#9ca398")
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
        gallery_sign(f, pitch)
        for i in (5, 9):
            x = (i + 0.5) * pitch - span / 2
            f.beam(x, 8.32, 0.14, 1.73, 1.97, 0.14, "#914339")
            f.beam(x, 9.38, 0.12, pitch + 0.26, 0.26, 1.58, SILL)
            if f.detail:
                f.shade(x, 9.25, 0.31, 1.73, 0.51, "#69332e")
                f.face(x, 8.32, 0.33, 0.06, 1.97, "#64362c")
                for s in (-1, 1):
                    f.beam(x + s * 0.1, 8.18, 0.32, 0.045, 0.22, 0.07, METAL)
                    f.beam(x + s * 0.67, 9.16, 0.33, 0.11, 0.2, 1.02, SOFFIT)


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
    # The photographed plaza elevation has an uninterrupted gallery.
    # The location of the service stair on the hidden side is inferred.
    stairs(f.at(15.45, -14.3, -pi / 2))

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
            for z in (-21.45, -7.15, 7.15, 21.45):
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
    # The hedge along the plaza runs under the entire gallery, including
    # the two red doors above it. Low crowns leave the relief visible.
    for i in range(27):
        x, z = 152.6, 54.5 + i * 1.58
        m.crown(
            x,
            1.04,
            z,
            1.12,
            1.78 + 0.32 * sin(i),
            ("#497956", "#2c6950", "#477e45")[i % 3],
            7 if detail else 4,
            i,
        )
        if detail:
            m.crown(x + 0.39, 1.29, z + 0.59, 0.87, 1.56, "#659445", 7, i)
    for x, z, w, d, n, h in (
        (192.65, 82.1, 2.37, 28, 5, 3.98),
        (153.5, 75, 3.05, 42.8, 9, 3.83),
        (188.87, 105.8, 4.6, 6.2, 2, 5.82),
        (173.31, 137.6, 2.23, 18.5, 4, 4.41),
        (181, 144.15, 11, 3.22, 3, 4.8),
    ):
        planting(world.at(x, z), w, d, n, h)
