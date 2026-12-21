"""Yizhong (Changong) Bridge, looking out from the old campus at z=0.

The pre-redevelopment concrete bridge measured 80 x 11 m. The span spacing,
rise, balustrade and five-globe standards are estimates from the photographs
in 《干流河上桥之美》 and 《筑城筑迹·贵阳城建百年变迁（9）》.
"""

from itertools import pairwise
from math import cos, pi, sin

STONE, COPING, RECESS = "#c2bcae", "#e1d9c6", "#887f74"
SOFFIT, STEEL = "#696965", "#546367"
BEARINGS = (1.3, 27.1, 52.9, 78.7)


def strip(f, x, width, a, b, color):
    """Join two (z, y) points across the deck."""
    z, y = a
    end, top = b
    lo, hi = x - width / 2, x + width / 2
    f.quad((hi, y, z), (lo, y, z), (lo, top, end), (hi, top, end), color)


def band(f, x, width, a, b, depth, color):
    z, y = a
    end, top = b
    for side in (x - width / 2, x + width / 2):
        f.quad(
            (side, y, z),
            (side, top, end),
            (side, top - depth, end),
            (side, y - depth, z),
            color,
        )


def arches(f):
    # The 16 relief arches are actual openings. Three at each abutment,
    # five over each pier. Sample the barrel at their jambs for flush joins.
    openings = [2.45, 4.45, 6.45, 73.55, 75.55, 77.55]
    for pier in BEARINGS[1:3]:
        openings.extend(pier + offset for offset in (-4, -2, 0, 2, 4))

    def height(z):
        offset = min(abs(p - z) for p in BEARINGS)
        return -0.68 - 4.65 * (1 - offset / 12.9) ** 2

    radius = 0.83
    stations = set(BEARINGS)
    for center in openings:
        start, end = center - radius, center + radius
        stations.update((start, end))
        for z in (start, end):
            strip(f, 0, 10.16, (z, height(z)), (z, -1.63), RECESS)
        count = 7 if f.detail else 4
        curve = [
            (center - radius * cos(pi * i / count), -1.63 + 0.72 * sin(pi * i / count))
            for i in range(count + 1)
        ]
        for (z, y), (t, h) in pairwise(curve):
            strip(f, 0, 10.16, (z, y), (t, h), SOFFIT)
            for x in (-5.08, 5.08):
                f.quad((x, y, z), (x, h, t), (x, -0.52, t), (x, -0.52, z), STONE)
            if f.detail:
                band(f, 0, 10.19, (z, y + 0.14), (t, h + 0.14), 0.14, COPING)

    steps = 16 if f.detail else 10
    for a, b in pairwise(BEARINGS):
        for i in range(1, steps):
            sample = a + (b - a) * i / steps
            if all(abs(sample - z) > 0.12 for z in stations):
                stations.add(sample)
    for z, t in pairwise(sorted(stations)):
        y, h = height(z), height(t)
        band(f, 0, 10.4, (z, y), (t, h), 0.72, (COPING, COPING, STONE, STONE))
        strip(f, 0, 10.4, (z, y - 0.72), (t, h - 0.72), SOFFIT)
        strip(f, 0, 10.4, (z, y), (t, h), STONE)
        if f.detail:
            band(f, 0, 10.43, (z, y - 0.51), (t, h - 0.51), 0.09, RECESS)
        if min(abs((z + t) / 2 - c) for c in openings) >= radius:
            for x in (-5.08, 5.08):
                f.quad((x, y, z), (x, h, t), (x, -0.52, t), (x, -0.52, z), STONE)

    for z in BEARINGS[1:3]:
        # Pointed cutwaters and a pale collar just above the river.
        pier = f.at(0, z)

        def course(level, w, d, pier=pier):
            points = [(-w, -d), (w, -d), (w + d, 0), (w, d), (-w, d), (-w - d, 0)]
            return [pier.p(x, level, t) for x, t in points]

        course_top = course(-6.17, 5.1, 1.14)
        f.m.band(course(-7.55, 5.1, 1.14), course_top, "#a4a193")
        f.m.band(course_top, course(-5.67, 4.48, 0.76), STONE)
        f.box(0, -5.52, z, 10.46, 0.38, 1.54, STONE)


def railing(f, x):
    # Each slightly bowed handrail spans one perforated concrete panel.
    f.box(x, 0.26, 40, 0.24, 0.22, 80, STONE, cap_bottom=False)
    bays = 30
    pitch = 80 / bays
    for i in range(bays + 1):
        z = min(79.93, max(0.07, i * pitch))
        f.box(x, 0.64, z, 0.2, 0.56, 0.14, STONE, cap_top=False, cap_bottom=False)
        if i == bays:
            break
        divisions = 4 if f.detail else 2
        arc = [
            ((i + j / divisions) * pitch, 1.01 + 0.16 * sin(pi * j / divisions))
            for j in range(divisions + 1)
        ]
        for a, b in pairwise(arc):
            strip(f, x, 0.22, a, b, COPING)
            band(f, x, 0.22, a, b, 0.15, STONE)
            if f.detail:
                strip(f, x, 0.22, (a[0], a[1] - 0.15), (b[0], b[1] - 0.15), RECESS)
                # The sill rises beneath the balusters in the same rhythm.
                p, q = (a[0], a[1] - 0.58), (b[0], b[1] - 0.58)
                strip(f, x, 0.21, p, q, COPING)
                band(f, x, 0.21, p, q, 0.23, STONE)
        count = 7 if f.detail else 3
        for k in range(1, count):
            t = k / count
            z = (i + t) * pitch
            h = 0.52 + 0.16 * sin(pi * t)
            if f.detail:
                f.box(x, 0.36 + h / 2, z, 0.13, h, 0.092, STONE, cap_top=False, cap_bottom=False)
            else:
                band(f, x, 0.12, (z - 0.07, h + 0.36), (z + 0.07, h + 0.36), h, STONE)


def lamp(f):
    f.box(0, 2.51, 0, 0.12, 4.78, 0.12, STEEL)
    if f.detail:
        f.box(0, 0.61, 0, 0.26, 1, 0.26, STEEL)
        f.box(0, 1.1, 0, 0.29, 0.16, 0.29, "#b6a16c")
    for w, d in ((1.68, 0.09), (0.09, 1.68)):
        f.box(0, 4.54, 0, w, 0.09, d, STEEL)
    for x, y, z in ((0, 5.14, 0), (0.79, 4.8, 0), (-0.79, 4.8, 0), (0, 4.8, 0.79), (0, 4.8, -0.79)):
        r = 0.27 if x == z == 0 else 0.22
        n = 6 if f.detail else 4
        ring = [(x + r * cos(i * 2 * pi / n), y, z + r * sin(i * 2 * pi / n)) for i in range(n)]
        for i in range(n):
            f.tri(ring[i - 1], ring[i], (x, y - r, z), "#e1d4aa")
            f.tri(ring[i], ring[i - 1], (x, y + r, z), "#fff9dc")


def build(f):
    arches(f)
    f.box(0, -0.26, 40, 11, 0.52, 80, "#c1b19f")
    f.tile(0, 0.012, 40, 7.4, 80, "#ac9c8d")
    for sign in (-1, 1):
        x = sign * 4.6
        f.box(x, 0.075, 40, 1.8, 0.15, 80, "#dbccb6", cap_bottom=False)
        if f.detail:
            f.tile(3.8 * sign, 0.163, 40, 0.2, 80, COPING)
            f.tile(5.08 * sign, 0.163, 40, 0.32, 80, "#b5ac98")
            for i in range(1, 40):
                f.tile(x, 0.174, i * 2, 1.7, 0.032, "#a09a8f")
        railing(f, sign * 5.36)
        for z in BEARINGS:
            lamp(f.at(sign * 5.04, z))
