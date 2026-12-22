"""View through the international entrance, looking along local -z."""

from itertools import pairwise
from math import cos, pi, sin

LEVEL = 3.782
ASPHALT = "#64666a"
BRICK, COPING, REVEAL = "#c37358", "#e5946d", "#804336"
STONE, TRIM, METAL = "#b7ad9f", "#f2ebdb", "#434849"
BLUE, GLASS = "#295363", "#5a9fac"
RED, WINE = "#cb3642", "#922538"


def drive(f):
    # Meet the apron exactly, then fan out to the parking bays and cross path.
    edges = [(-2, -6.2, 6.2), (-6, -7.2, 10.6), (-21, -9.93, 10.6), (-35, -9.93, 10.6)]
    for (z, a, b), (v, c, d) in pairwise(edges):
        f.quad((a, 0.202, z), (b, 0.202, z), (d, 0.202, v), (c, 0.202, v), ASPHALT)
    f.quad((-11.52, 0.202, -2), (-6.2, 0.202, -2), (-7.2, 0.202, -6), (-11.52, 0.202, -6), STONE)
    f.tri((6.2, 0.202, -2), (10.6, 0.202, -2), (10.6, 0.202, -6), ASPHALT)
    if not f.detail:
        return
    for x, z, w, d in [(-6.82, -12, 1.97, 16), (8.91, -11.28, 4.24, 10.8)]:
        f.tile(x, 0.215, z, w, d, "#55585e")
    for side, z, count in [(1, -18.5, 6), (-1, -22.4, 4)]:
        f.tile(9.3 * side, 0.224, z - 1.26 * count, 0.079, 2.52 * count, "#d1cfc2")
        for i in range(count + 1):
            f.tile(6.95 * side, 0.224, z - 2.52 * i, 4.74, 0.079, "#d1cfc2")
    for r, y, c in [(0.43, 0.216, METAL), (0.36, 0.228, "#858589")]:
        pts = [(0.88 + r * cos(i * pi / 4), y, -8.7 + r * sin(i * pi / 4)) for i in range(8)]
        for a, b in pairwise(pts[1:]):
            f.tri(pts[0], b, a, c)


def stair(f):
    # The two dining walls step in at the landing. The brick cheek rises
    # alongside the flight and continues as a parapet past the doors.
    wall = f.at(-6.18, 0, -pi / 2)
    start, end = 4.25, 11.45
    # The flight climbs from the apron to the second-floor No. 6 dining hall.
    n = 20
    rise, run = (LEVEL - 0.202) / n, (end - start) / n
    for i in range(n):
        z, y = -start - i * run, 0.202 + (i + 1) * rise
        f.face(-9.03, y - rise / 2, z, 4.98, rise, STONE)
        f.tile(-9.03, y, z - run / 2, 4.98, run, "#e1dbce")
        if f.detail:
            f.face(-9.03, y - 0.034, z + 0.014, 4.98, 0.042, "#968c82")
            f.tile(-9.03, y + 0.018, z - 0.068, 4.94, 0.057, "#947e62")
            if i % 4 == 0 or i == n - 1:
                f.box(-6.75, y + 0.42, z - run / 2, 0.08, 0.88, 0.08, METAL)
    if f.detail:
        # Match the first and final tread centres and continue onto the landing.
        for lift in (0.49, 0.86):
            a, b = start + run / 2, end - run / 2
            u, v = 0.202 + rise + lift, LEVEL + lift
            wall.quad((a, u, -0.57), (b, v, -0.57), (b, v + 0.07, -0.57), (a, u + 0.07, -0.57), METAL)
            wall.face((b + 14) / 2, v + 0.035, -0.57, 14 - b, 0.07, METAL)
        f.box(-6.75, LEVEL + 0.46, -14, 0.08, 0.94, 0.08, METAL)
    f.tile(-9.03, LEVEL, -15.825, 4.98, 8.75, STONE)
    f.face(-8.24, 2.34, -20.2, 3.4, 4.68, BRICK)
    f.face(-6.36, 0.55, -start, 0.36, 1.1, BRICK)
    f.face(-6.36, 2.34, -20.2, 0.36, 4.68, BRICK)
    for a, b, h, k in [(start, end, 1.1, 4.68), (end, 20.2, 4.68, 4.68)]:
        wall.quad((a, 0, 0), (b, 0, 0), (b, k, 0), (a, h, 0), BRICK)
        wall.quad((a, h, -0.36), (b, k, -0.36), (b, k, 0), (a, h, 0), COPING)
        if f.detail:
            wall.quad((a, h, -0.36), (b, k, -0.36), (b, 0, -0.36), (a, 0, -0.36), REVEAL)
            wall.quad((a, h - 0.14, 0.017), (b, k - 0.14, 0.017), (b, k, 0.017), (a, h, 0.017), COPING)
            wall.quad(
                (a, h - 0.2, 0.014), (b, k - 0.2, 0.014), (b, k - 0.14, 0.014), (a, h - 0.14, 0.014), REVEAL
            )
    if not f.detail:
        return

    # Bridge the narrow joint between the two dining wings at the head of the stair.
    f.at(-11.50, -11.58, -pi / 2).face(0, 4.2, 0, 0.42, 8.4, BRICK)
    for i in range(23):
        y = 0.36 + i * 0.181
        left = start + max(0, y - 1.09) * run / rise
        wall.face((20.2 + left) / 2, y, 0.012, 20.2 - left, 0.018, "#af634d")
    wall.face(12.22, 0.36, 0.026, 15.95, 0.32, "#86786c")
    wall.face(15.43, 1.67, 0.032, 2.32, 2.95, REVEAL)
    wall.face(15.38, 1.55, 0.048, 1.91, 2.71, "#473e3a")
    for i in range(3):
        wall.face(17.26 + 1.08 * i, 2.13, 0.039, 0.12, 3.49, "#99503f")
    # Small green parking plaque on the brickwork.
    wall.face(9.47, 2.16, 0.036, 1.29, 0.83, TRIM)
    wall.face(9.47, 2.16, 0.052, 1.21, 0.75, "#24786d")
    for x, y, w, h in [
        (9.1, 2.16, 0.09, 0.54),
        (9.28, 2.39, 0.34, 0.08),
        (9.28, 2.12, 0.34, 0.08),
        (9.41, 2.26, 0.08, 0.23),
        (9.82, 2.14, 0.31, 0.08),
    ]:
        wall.face(x, y, 0.076, w, h, TRIM)


def glazing(f):
    hall = f.at(-9.41, 0, -pi / 2)
    # Project beyond the existing strip windows and the masonry pilasters.
    hall.beam(15.64, 6.86, -0.52, 7.81, 6.3, 0.52, BRICK)
    hall.face(13.74, LEVEL + 1.243, 0.111, 1.61, 2.486, "#263f4e")
    hall.beam(13.74, 6.47, 0, 4, 0.13, 1.606, BLUE)
    glass = f.at(-10.98, 0, -pi / 2)
    glass.beam(7.04, 5.19, -0.55, 8.73, 5.44, 0.55, BLUE)
    glass.face(7.04, 5.17, 0.027, 8.49, 5.12, GLASS)
    if not f.detail:
        hall.face(15.64, 6.64, 0.04, 7.1, 5.75, GLASS)
        return
    for x, w, n in [(13.74, 3.35, 4), (17.51, 2.95, 3)]:
        hall.face(x, 6.64, 0.025, w, 5.75, BLUE)
        hall.face(x, 7.01, 0.048, w - 0.16, 4.41, GLASS)
        hall.face(x, 5.13, 0.062, w - 0.16, 2.61, "#305663")
        for i in range(n + 1):
            hall.face(x + (w - 0.08) * (i / n - 0.5), 6.64, 0.079, 0.079, 5.75, "#c4d6cf")
        for y in (4.64, 6.31, 7.78, 9.43):
            hall.face(x, y, 0.095, w, 0.085, TRIM)
    # Two central glazed doors meet the top landing; the outer lights are fixed.
    for sign in (-1, 1):
        hall.face(13.74 + sign * 0.4, 5.28, 0.129, 0.71, 1.69, "#447381")
        hall.face(13.74 + sign * 0.11, 4.94, 0.15, 0.048, 0.52, TRIM)
    for i in range(6):
        hall.tile(12.04 + i * 0.68, 6.55, 0.84, 0.068, 1.46, "#879eab")
    for x in (12.36, 15.12):
        hall.face(x, 6.33, 1.28, 0.036, 0.22, METAL)
        hall.m.crown(*hall.p(x, 6.19, 1.28), 0.235, 0.44, RED, 4)
        hall.face(x, 5.91, 1.28, 0.055, 0.15, "#e69234")
    for i in range(11):
        glass.face(2.84 + 0.84 * i, 5.2, 0.045, 0.086, 5.23, TRIM)
    for y in (4.12, 5.31, 7.18):
        glass.face(7.04, y, 0.064, 8.46, 0.082, TRIM)


def lamp(f):
    f.box(0, 1.83, 0, 0.095, 3.29, 0.095, METAL)
    f.m.cyl(*f.p(0, 3.59, 0), 0.18, 0.31, "#ffe4af", 5)
    f.m.crown(*f.p(0, 3.79, 0), 0.35, 0.23, METAL, 5)
    arc = [(0.45 * cos(i * pi / 7), 3.99 + 0.51 * sin(i * pi / 7)) for i in range(4, 12)]
    for (x, y), (u, v) in pairwise(arc):
        f.quad(
            (x, y, 0),
            (u, v, 0),
            (u * 1.1, 3.99 + (v - 3.99) * 1.1, 0),
            (x * 1.1, 3.99 + (y - 3.99) * 1.1, 0),
            METAL,
        )
    f.face(-0.1, 4.6, 0, 0.053, 0.2, METAL)
    f.face(-0.1, 4.69, 0, 0.52, 0.092, METAL)


def shade_tree(f, tilt):
    if not f.detail:
        f.tri((-0.2, 0.2, 0), (0, 4, 0), (0.2, 0.2, 0), "#604535")
        f.m.crown(*f.p(0, 4.23, 0), 2.43, 3.8, "#527947", 3)
        return
    f.box(0, 0.37, 0, 2.71, 0.38, 2.3, "#bcb5a8")
    f.tile(0, 0.575, 0, 2.45, 2.08, "#78804c")
    f.m.cyl(*f.p(0, 0.99, 0), 0.166, 0.87, TRIM, 4)
    f.m.cyl(*f.p(0, 1.98, 0), 0.153, 1.14, "#665240", 4)
    for sign in (-1, 1):
        branch = f.at(0, 0, sign * tilt)
        branch.quad(
            (-0.16, 1.66, 0),
            (0.12, 1.66, 0),
            (1.21 * sign + 0.08, 3.72, 0),
            (1.21 * sign - 0.08, 3.72, 0),
            "#5c4436",
        )
    for x, y, z, r, h, c in [
        (0, 4, 0, 2.45, 3.76, "#3f704b"),
        (-1.36, 3.88, 0.63, 1.61, 2.36, "#56834b"),
        (1.32, 4.16, -0.4, 1.66, 2.88, "#547d45"),
        (-0.34, 5.24, -0.05, 1.82, 2.3, "#76984e"),
        (0.48, 4.02, 1.44, 1.46, 2.48, "#477a50"),
    ]:
        f.m.crown(*f.p(x, y, z), r, h, c, 5, tilt + y)


def red_display(f):
    # The freestanding red plinth, seal and two peaks under the trees.
    f.box(0, 0.391, 0, 4.29, 0.382, 0.52, RED)
    f.face(0, 0.36, 0.28, 4.28, 0.077, WINE)
    f.face(0.34, 0.87, 0, 2.39, 0.58, WINE)
    for x, r, z, c in [(-1.26, 0.5, 0.056, TRIM), (-1.26, 0.43, 0.074, RED)]:
        pts = [(x + r * cos(i * pi / 6), 1 + r * sin(i * pi / 6), z) for i in range(12)]
        for a, b in pairwise(pts[1:]):
            f.tri(pts[0], a, b, c)
    for x, y, w in [(0.31, 0.78, 2.06), (0.26, 1, 1.31)]:
        f.face(x, y, 0.04, w, 0.098, TRIM)
    for x in (1.45, 1.7):
        f.tri((x - 0.37, 0.58, 0.1), (x + 0.37, 0.58, 0.1), (x, 0.96, 0.1), RED)


def phone_box(f):
    f.box(0, 1.44, 0, 1.12, 2.49, 1.14, WINE)
    f.box(0, 2.66, 0, 1.23, 0.15, 1.25, RED)
    for side in (f, f.at(0, 0, pi / 2)):
        side.face(0, 1.45, 0.58, 0.87, 1.62, "#393842")
        side.face(0, 2.42, 0.59, 0.83, 0.14, TRIM)
        side.face(0, 1.45, 0.61, 0.056, 1.62, RED)
        for i in range(3):
            side.face(0, 1.05 + 0.4 * i, 0.6, 0.87, 0.056, RED)


def planters(f):
    for i, z in enumerate((-5.62, -15.93, -17.53)):
        x = 6.94 + i * 0.27
        f.box(x, 0.575, z, 0.86, 0.75, 1.44, "#99502d")
        f.tile(x, 0.964, z, 0.76, 1.3, "#6a663b")
        for side, w, n in [(f.at(x, z + 0.74), 0.82, 4), (f.at(x - 0.45, z, pi / 2), 1.4, 7)]:
            for j in range(n):
                side.face(w * ((j + 0.5) / n - 0.5), 0.58, 0, 0.158, 0.57, "#c58042")
            side.face(0, 0.89, 0.02, w, 0.087, "#d9a065")
    f.box(-6.89, 0.54, -3.19, 1.36, 0.68, 1.95, "#777979")
    f.tile(-6.89, 0.891, -3.19, 1.24, 1.82, "#536345")
    for i, c in enumerate(("#85a54c", "#557046", "#6a863f")):
        f.m.crown(*f.p(-6.86, 1.14 + 0.21 * (i % 2), -2.61 - i * 0.59), 0.57, 0.96, c, 4)


def lane(f):
    drive(f)
    stair(f)
    glazing(f)
    shade_tree(f.at(8.57, -8.1), 0.35)
    shade_tree(f.at(8.38, -14.18), -0.57)
    if f.detail:
        x, y, z = f.p(-7.25, 0.12, -43.4)
        f.m.tree(x, z, 7.4, y)
        lamp(f.at(-5.62, -10.87))
        planters(f)
        red_display(f.at(6.83, -10.6, 1.31))
        phone_box(f.at(10.21, -10.49, 1.02))
