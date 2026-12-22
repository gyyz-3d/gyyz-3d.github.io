"""The stepped school facade facing the river. See docs/xingtan/references.md."""

from math import cos, pi, sin
from random import Random

from court import strip
from facade import GLASS, MOTTO, SKY, Frame, strokes

from .forecourt import forecourt

IVORY, EDGE, OCHRE = "#f5ecd8", "#fffae8", "#d89a51"
ROOF = "#78878a"
BAY = 4.1


def arch(f, x, y, z, width, rise, color):
    n = 16 if f.detail else 8
    golden = color == OCHRE
    for i in range(n):
        a, b = i * pi / n, (i + 1) * pi / n

        def point(t, rim):
            return x + (width / 2 + rim) * cos(t), y + (rise + rim) * sin(t), z

        paint = ("#f3b46e", color, color) if golden else color
        f.tri((x, y, z), point(a, 0), point(b, 0), paint)
        if f.detail:
            f.quad(point(a, 0), point(a, 0.065), point(b, 0.065), point(b, 0), "#907659")
            if golden:
                # A tiled reveal shades each ochre fan above the blue windows.
                l, r = point(a, 0.065), point(b, 0.065)
                f.quad(l, r, (*r[:2], 0.23), (*l[:2], 0.23), "#c6b7a1")
    if f.detail and golden:
        for i in range(-4, 5):
            h = rise * (1 - (i / 4.6) ** 2) ** 0.5
            f.face(x + i * width / 9.2, y + h / 2, z + 0.011, 0.021, h, "#e7aa65")
        f.face(x, y, z + 0.045, width, 0.09, "#e3d8c7")


def glazing(f, x, lo, hi, width, tone, panes=4, *, phase=0, curtain=False):
    h = hi - lo
    f.face(x, lo + h / 2, 0.036, width, h, tone)
    if f.detail:
        # Silver mullions and transoms span several storeys without a solid floor band.
        for i in range(1, panes):
            f.face(x + width * (i / panes - 0.5), lo + h / 2, 0.075, 0.052, h, "#cbd3cf")
        rows = max(2, round(h / 1.32))
        for i in range(1, rows):
            f.face(x, lo + h * i / rows, 0.085, width, 0.06, "#c7d3cf")
        f.beam(x, lo, 0.03, width + 0.1, 0.11, 0.21, EDGE)
        f.shade(x, hi, 0.065, width - 0.1, 0.18, "#1c3d52")
        if panes == 4:
            # Reflected sky, darker sashes and occasional red curtains in photo 10.
            pitch, step = width / panes, h / rows
            for j in range(rows):
                u = x + ((phase + j) % panes - 1.5) * pitch
                f.face(u, lo + (j + 0.5) * step, 0.05, pitch, step, "#326b83" if j else "#19384b")
            if curtain:
                for sign in (-1, 1):
                    u = x + sign * width / 2
                    f.quad(
                        (u, lo, 0.061),
                        (u - sign * 0.47, lo, 0.061),
                        (u - sign * 0.19, lo + step, 0.061),
                        (u, lo + step, 0.061),
                        "#943f54",
                    )
            elif phase % 4 == 1 and rows >= 3 and lo > 4:
                # Tilt the bottom edge of a top-hung casement out from its recess.
                u = x + (0.5 if phase % 3 else -0.5) * pitch
                a, b = u - pitch / 2, u + pitch / 2
                l, t = lo + step, lo + step * 2
                f.face(u, l + step / 2, 0.061, pitch, step, "#122a36")
                f.quad((a, l, 0.54), (b, l, 0.54), (b, t, 0.095), (a, t, 0.095), "#6296a5")
                f.face(u, l, 0.55, pitch, 0.067, "#d9e0da")
                for edge in (a, b):
                    f.quad(
                        (edge - 0.026, l, 0.55),
                        (edge + 0.026, l, 0.55),
                        (edge + 0.026, t, 0.11),
                        (edge - 0.026, t, 0.11),
                        "#cedbdc",
                    )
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


def wing(f, bays, rows, depth, *, center=False, outer=0, neighbor=0):
    width, top = bays * BAY, rows[-1][1]
    height = top + 2.6
    porcelain = "#f6f4ec"
    # The office doors are recessed behind a row of piers, on the stair landing.
    soffit = 5.95 if center else 0
    f.box(0, (height + soffit) / 2, -depth / 2, width, height - soffit, depth, porcelain)
    f.face(
        0, (height + soffit) / 2, 0.011, width, height - soffit, ("#dadcd8", "#dadcd8", porcelain, porcelain)
    )
    if center:
        f.box(0, soffit / 2, -(depth + 1.35) / 2, width, soffit, depth - 1.35, "#b3bcb9")
        f.beam(0, soffit + 0.1, 0, width, 0.2, 0.45, porcelain)
        f.box(0, 1.2, -0.675, width, 2.4, 1.35, "#b4a28c")
        doors = f.at(0, -1.35)
        for i in range(6):
            x = (i - 2.5) * BAY
            glazing(doors, x, 2.4 if i in (1, 2, 3, 4) else 3.1, 5.74, 3.66, GLASS, phase=i)
            if f.detail and i in (1, 2, 3, 4):
                for s in (-1, 1):
                    doors.beam(x + s * 0.13, 3.51, 0.09, 0.052, 0.63, 0.13, "#efdbac")
    if not center:
        roof(f, width, depth, height)
    else:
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
                porcelain,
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
            phase = round(f.x / BAY) + i + 3 * j
            if lo < 4:
                tone = GLASS
            elif not center and lo > 17 and hi < 24:
                tone = ("#435359", "#607075", "#7c959f", "#9bb1b8")
            elif phase % 3:
                tone = ("#123553", "#184b62", "#187da3", "#438aa4")
            else:
                tone = ("#17364f", "#143450", "#286084", "#387e9f")
            glazing(f, x, lo, hi, 3.34, tone, phase=phase, curtain=lo > 26 and hi < 31 and phase % 3 == 0)
        rise = [1.38, 1.84, 2.62, 2.62, 1.84, 1.38][i] if center else 1.64
        arch(f, x, top, 0.05, 3.34, rise, OCHRE)
    for i in range(bays + 1):
        x = (i - bays / 2) * BAY
        pier = 0.69 if 0 < i < bays else 0.38
        f.beam(x, top / 2, 0, pier, top, 0.23, porcelain)
        if center:
            f.box(x, soffit / 2, -0.64, pier, soffit, 1.3, porcelain)
        if f.detail:
            # White ceramic facing. A few joints across the piers continue the
            # coursing on the horizontal bands between the tall windows.
            for row in range(1, int(top / 0.52)):
                f.face(x, row * 0.52, 0.239, pier, 0.02, "#c6cbc7")
    if f.detail:
        for lo, hi in rows:
            f.shade(-0.08, lo - 0.06, 0.028, width, 0.15, "#adb5b2")
        for row in range(1, int(top / 0.52)):
            y = row * 0.52
            if y > soffit and all(y < lo or y > hi for lo, hi in rows):
                f.face(0, y, 0.021, width, 0.023, "#c6cbc7")
    # Only rows above the adjoining roof are exposed on a party wall.
    floors = int((height - neighbor - 0.36) / 4.6)
    if floors:
        for s in (-1, 1) if center else (outer,):
            wall = f.at(s * width / 2, -depth / 2, -s * pi / 2, lift=height - floors * 4.6 - 0.36)
            window_rows(wall, depth - 1, 5, floors, 4.6)
    # The reverse aerial at 00:07 shows dark two-storey lights between pale
    # piers on the garden side, with smaller windows on the upper storeys.
    garden = f.at(0, -depth, pi)
    for i in range(bays):
        x = (i - (bays - 1) / 2) * BAY
        for lo, hi in rows:
            garden.face(x, (lo + hi) / 2, 0.045, 3.1, hi - lo, GLASS)
            if f.detail:
                garden.face(x, (lo + hi) / 2, 0.071, 0.073, hi - lo, "#c6ced3")
                for j in range(1, round((hi - lo) / 1.55)):
                    y = lo + j * (hi - lo) / round((hi - lo) / 1.55)
                    garden.face(x, y, 0.087, 3.1, 0.069, "#c6ced3")
        if center:
            garden.face(x, 2.1, 0.048, 3.25, 4.14, GLASS)
        # The shape of the heads is indistinct in the oblique view.
        garden.face(x, top + 0.57, 0.043, 3.1, 1.17, "#6390a1")
    for i in range(bays - 1):
        garden.beam((i + 1 - bays / 2) * BAY, top / 2, 0, 0.66, top, 0.32, porcelain)
    for lo, hi in rows:
        garden.beam(0, lo - 0.18, 0, width, 0.34, 0.47, EDGE)
        if f.detail:
            garden.shade(0, lo - 0.36, 0.026, width - 0.2, 0.34, "#9eadae")


def main(f):
    # Two uninterrupted window ribbons below the motto. The next row aligns
    # with the arched windows on the three-bay sections on either side.
    office = [(7.4, 16.1), (17.55, 24.2), (27.6, 30.8), (32, 37.3)]
    inner = [(2.55, 5.6), (7.4, 16.1), (19.45, 23.8), (26.1, 29.4)]
    middle = [(2.55, 5.6), (7.4, 16.1), (19.45, 23.8)]
    end = [(2.55, 5.6), (7.4, 16.1)]
    wing(f, 6, office, 18, center=True, neighbor=32)
    for s in (-1, 1):
        wing(f.at(s * 4.5 * BAY, -1.6), 3, inner, 16.4, outer=s, neighbor=26.4)
        wing(f.at(s * 7 * BAY, -3.5), 2, middle, 14.5, outer=s, neighbor=26.4)
        wing(f.at(s * 9.5 * BAY, -0.65), 3, middle, 17.35, outer=s, neighbor=18.7)
        wing(f.at(s * 13.5 * BAY, -3), 5, end, 15, outer=s)
    # Historic lettering reads left to right, unlike the vertical Guanshanhu motto.
    f.beam(0, 25.9, 0, 24.6, 3.23, 0.25, "#f5f3ed")
    if f.detail:
        for i in range(-17, 18):
            f.face(i * 0.69, 25.9, 0.258, 0.018, 3.23, "#cecec8")
        for i in range(-3, 4):
            f.face(0, 25.9 + i * 0.45, 0.264, 24.6, 0.022, "#c9c9c3")
    for i, paths in enumerate(MOTTO[4:] + MOTTO[:4]):
        glyph = [[(int(a), int(b), 1.24) for a, b in (p.split(",") for p in path.split())] for path in paths]
        strokes(f, glyph, (i - 3.5) * 2.97, 25.9, 0.39, 1.92, 2.04, "#af2637", "#582738")
    # 办公楼, one smaller red character on each of the three central piers.
    office_sign = (
        ("2,5 12,5 11,15 8,14", "8,1 7,9 5,13 2,15", "3,7 1,11", "13,7 15,11"),
        ("6,1 3,6 1,8", "10,1 13,6 15,8", "8,6 4,14 13,13", "10,10 14,15"),
        (
            "0,5 6,5",
            "3,1 3,15",
            "3,5 0,11",
            "3,6 6,9",
            "6,4 15,4",
            "11,0 11,8",
            "7,1 8,3",
            "14,1 13,3",
            "11,4 6,8",
            "11,4 15,7",
            "6,10 16,10",
            "10,8 8,12 15,15",
            "14,10 12,13 6,15",
        ),
    )
    for i, paths in enumerate(office_sign):
        glyph = [[(int(a), int(b), 1.35) for a, b in (p.split(",") for p in path.split())] for path in paths]
        strokes(f, glyph, (i - 1) * BAY, 8.5, 0.34, 1.03, 1.14, "#af2637", "#582738")


def block(f):
    # The high oblique view at 00:13 confirms a through lightwell with
    # continuous pale gallery edges, rather than a roof over the centre.
    for x, z, width, depth in [(0, 0, 39, 9), (0, -28, 39, 9), (-14.5, -9, 10, 19), (14.5, -9, 10, 19)]:
        body = f.at(x, z)
        body.box(0, 13.4, -depth / 2, width, 26.8, depth, "#eee9df")
        roof(body, width, depth, 26.8)
    f.tile(0, 0.06, -18.5, 19, 19, "#7a8783")
    f.tile(0, 0.11, -18.5, 12, 12, "#547965")
    for i in range(4):
        gallery = f.at(0, -18.5, i * pi / 2).at(0, -9.5)
        gallery.face(0, 13, 0.046, 19, 26, GLASS)
        for j in range(6):
            gallery.beam(0, 1.12 + j * 4.15, 0, 19, 0.95, 0.93, "#d1d7d1")
        for j in range(-2, 3):
            gallery.beam(3.73 * j, 13, 0, 0.34, 26, 0.82, "#d4ddd8")
    for s in (-1, 1):
        wall = f.at(s * 19.5, -18.5, -s * pi / 2)
        window_rows(wall, 36, 10, 6)
    window_rows(f.at(0, -37, pi), 37, 11, 6)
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


def rear(f):
    # Reverse aerial, 00:07–00:14. The long offset row faces the grove.
    # Its reddish cross wing and winding path are shortened at the model edge.
    for x, z, width, depth, floors in [
        (61, 16, 12, 11, 4),
        (80, 14, 25, 10, 5),
        (106, 14.7, 26, 10.7, 5),
        (143, 15.2, 46, 10.2, 4),
        (172, 16, 11, 12, 5),
        (184, 22, 12, 17, 5),
    ]:
        body = f.at(x, z)
        h = floors * 3.64 + 1
        body.box(0, h / 2, -depth / 2, width, h, depth, "#d9c9b4")
        if x == 143:
            # Low pitched tile roofs meet in a T.
            for part, span, length, valley in (
                (body.at(0, -depth / 2), width, depth, 0),
                (f.at(148, 2.25, pi / 2), 15.7, 10, depth / 2),
            ):
                for side in (-1, 1):
                    eave = side * length / 2
                    a, b = -span / 2, span / 2
                    part.quad(
                        (a, h, eave),
                        (b - valley, h, eave),
                        (b, h + 1.7, 0),
                        (a, h + 1.7, 0),
                        "#9c6456",
                    )
                for u in (-span / 2,) if valley else (-span / 2, span / 2):
                    part.tri((u, h, -length / 2), (u, h, length / 2), (u, h + 1.7, 0), IVORY)
                part.box(0, h + 1.7, 0, span, 0.18, 0.27, "#cc8868")
            cross = f.at(148, -5.6, pi)
            cross.box(0, h / 2, -5.3, 10, h, 10.6, IVORY)
            for side in (-1, 1):
                window_rows(cross.at(side * 5, -5.3, -side * pi / 2), 10, 3, floors, 3.64)
            window_rows(cross, 9, 3, floors, 3.64)
        else:
            roof(body, width, depth, h)
        for wall in (body, body.at(0, -depth, pi)):
            bays = round(width / 3.7)
            for floor in range(floors):
                y = 3.64 * floor
                wall.face(0, y + 1.91, 0.04, width - 0.5, 2.58, GLASS)
                wall.beam(0, y + 0.61, 0, width, 0.88, 0.72, IVORY)
                if f.detail:
                    wall.face(0, y + 2.61, 0.076, width - 0.5, 0.094, "#c5d2ca")
                    wall.beam(0, y + 1.09, 0.67, width, 0.12, 0.24, "#a17661")
            for i in range(bays + 1):
                wall.beam((width - 0.39) * (i / bays - 0.5), h / 2, 0, 0.36, h, 0.38, "#eae7db")
        if width > 16:
            body.box(-width / 4, h / 2, 0.49, 4.28, h + 0.73, 2.1, "#c5947b")
            for floor in range(floors):
                body.face(-width / 4, 2.32 + floor * 3.64, 1.57, 2.92, 1.49, GLASS)

    # Tall, overlapping trees between the teaching blocks and rear galleries.
    # Keep the foliage in both levels of detail so the grove retains its outline.
    grove = Frame(f.m, False, 0, 0, 0)
    for x, z, width, depth in [(116, 22.3, 118, 10), (97, -1.4, 85, 9.6), (169, -1.2, 27, 9.8)]:
        f.tile(x, 0.038, z, width, depth, "#7e9c5d")
    walk = [(56 + i, 0.079, 22.4 + 2.1 * sin(i * 0.135)) for i in range(121)]
    strip(f.m, walk, 1.78, "#eadabc")
    # The last frames show the path doubling back beside the cross wing.
    path = [(55 + i, 0.083, -1.2 + 1.2 * sin(i * 0.22)) for i in range(54)]
    for i in range(61):
        a = i * pi / 12
        path.append((109 + i * 0.52 + 1.54 * sin(a), 0.083, -1.2 + 2.89 * sin(a)))
    strip(f.m, path, 1.35, "#f2e9cf")
    rng = Random(2002)
    for x, _, z in walk[3::4]:
        for side in (-1, 1):
            X = x + rng.uniform(-1, 1)
            Z = z + side * rng.uniform(2.2, 3.2)
            height = rng.uniform(7, 13.4) + 3 * cos(x * 0.08)
            grove.tree(X, Z, height)
            if f.detail:
                f.m.crown(X + 0.94, height * 0.54, Z, height * 0.24, height * 0.59, "#426e4f", 5)
    for x in range(19, 184, 7):
        if 109 < x < 155:
            continue
        grove.tree(x, -4.91 if 55 < x < 139 else -1.6, rng.uniform(4.2, 8.6))


def build(m, detail):
    f = Frame(m, detail, 0, 0, 0)
    main(f.at(118, 48))
    block(f.at(32, 46))
    rear(f)
    forecourt(f)
