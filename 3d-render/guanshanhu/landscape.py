"""Ground, hillside, water, secondary buildings and landscape planting.

Coordinates refer to the half-size, entrance-aligned site plan documented in
docs/guanshanhu/references.md. Heights and hidden paths are illustrative.
"""

import itertools
from bisect import bisect_left
from math import atan2, cos, exp, hypot, sin, tau
from random import Random

from court import strip
from facade import Frame
from mesh import ring, tint

from . import lakeside

PAVING = "#d2cabb"
WALK = "#f7dfb1"
LAWN = "#a4c574"
CREAM = "#f6e2bf"
WINDOW = "#445b6d"
BRICK = "#bb6750"

# Shared by the lawn cut-out and both levels of the east grounds.
EAST_TRACK = (551, 487, 0.061)
BASKETBALL_BOUNDS = (34, -60, 65, 62.5)


def grade(x, z):
    """Illustrative 3.5% descent from the junction to the level gate apron.

    The west verge rises gradually to meet the original street. Behind the
    retaining wall the track stays level, with a short bank at its west end.
    """
    ramp = max(-3.01, min(0, 0.035 * (x - 150)))
    if z <= 180:
        return ramp
    verge = (z - 240) * 3.01 / 60
    bank = min(3.01 * (z - 181), (x - 68) * 3.01 / 4)
    return min(0, max(ramp, verge, bank))


def ground_point(x, y, z):
    return x, y + grade(x, z), z


def patch(m, x, z, w, d, color, yaw=0, y=0.05):
    u, v = cos(yaw), sin(yaw)
    corners = [
        ground_point(x + i * u - j * v, y, z + i * v + j * u)
        for i, j in ((-w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2))
    ]
    m.quad(*corners, color)


def path(m, points, width, color, y=0.03, loop=False):
    """Sweep a ribbon through a centreline. Use shallow bends."""
    offsets = []
    for i, (x, z) in enumerate(points):
        a, b = points[i - 1] if i or loop else points[i]
        c, d = points[(i + 1) % len(points)] if i + 1 < len(points) or loop else points[i]
        t = atan2(d - b, c - a)
        offsets.append(
            [
                ground_point(x - sign * width / 2 * sin(t), y, z + sign * width / 2 * cos(t))
                for sign in (-1, 1)
            ]
        )
    for i in range(0 if loop else 1, len(points)):
        m.quad(*offsets[i - 1], *reversed(offsets[i]), color)


def curve(points, subdivisions=4):
    # Closed Catmull-Rom spline passing through the control points.
    result = []
    for i in range(len(points)):
        a, b, c, d = (points[j % len(points)] for j in range(i - 1, i + 3))
        for k in range(subdivisions):
            t = k / subdivisions
            result.append(
                tuple(
                    q + 0.5 * t * ((r - p) + t * ((2 * p - 5 * q + 4 * r - s) + t * (3 * q - 3 * r + s - p)))
                    for p, q, r, s in zip(a, b, c, d)
                )
            )
    return result


def slab(m):
    # Rounded corners soften the silhouette without implying a surveyed boundary.
    corners = [(19, -42), (680, -42), (680, 647), (19, 604)]
    edge = []
    for i, (x, z) in enumerate(corners):
        for j in range(5):
            a = (i + j / 4 - 2) * tau / 4
            edge.append(
                (
                    x + (14 if i in (0, 3) else -14) + 14 * cos(a),
                    z + (14 if i < 2 else -14) + 14 * sin(a),
                )
            )

    # Split the cutaway edge at the same grade changes as the streets.
    edge[5:5] = [(64, -42), (150, -42)]
    edge.extend([(19, 240), (19, 180)])

    # A fine brass rim above a bevelled, recessed plinth.
    top = [ground_point(x, 0, z) for x, z in edge]
    for y, inset, color in [
        (-1.4, 0, "#638c54"),
        (-3.3, 0, "#ffd18b"),
        (-9, 0, "#415969"),
        (-11, 2, "#2e4156"),
        (-13, 3, "#233449"),
    ]:
        scale = 1 - inset / 330
        bottom = [
            (350 + (x - 350) * scale, y + grade(x, z) * max(0, 1 + y / 11), 300 + (z - 300) * scale)
            for x, z in edge
        ]
        m.band(bottom, top, color)
        top = bottom
    for i, p in enumerate(top):
        m.tri(top[i - 1], p, (350, -13, 330), "#233449")

    # Flat remainder, west street and dining slope. No underlying flat lawn
    # can intersect the lowered road when the sports layer is exchanged.
    def fill(points):
        vertices = [ground_point(x, 0, z) for x, z in points]
        for i in range(2, len(vertices)):
            m.tri(vertices[0], vertices[i], vertices[i - 1], LAWN)

    # The basketball court lies inside the fan triangle facing the straight
    # east boundary. Split that triangle around the rotated opening, leaving
    # the floor and retaining walls to the interchangeable sports meshes.
    centre = (150, 240)
    east = edge.index((680, -28))
    a, b = edge[east : east + 2]
    fill([centre, *edge[6 : east + 1]])
    fill([centre, *edge[east + 1 : -1]])
    x, z, yaw = EAST_TRACK
    l, n, r, s = BASKETBALL_BOUNDS
    nw, ne, se, sw = [
        (x + u * cos(yaw) - v * sin(yaw), z + u * sin(yaw) + v * cos(yaw))
        for u, v in ((l, n), (r, n), (r, s), (l, s))
    ]
    fill([centre, a, ne, nw])
    fill([a, b, se, ne])
    fill([b, centre, sw, se])
    fill([centre, nw, sw])
    fill([(68, 181), (150, 181), (150, 240), (68, 240)])
    fill([(64, 180), (19, 180), *edge[:6]])
    fill([(64, -42), (150, -42), (150, 180), (64, 180)])
    fill([(19, 180), (64, 180), (64, 240), (19, 240)])
    fill([(64, 180), (68, 180), (68, 181)])
    fill([(64, 180), (68, 181), (68, 240), (64, 240)])
    fill([(68, 180), (150, 180), (150, 181), (68, 181)])


def roads(m):
    # The two-lane approach and divided south road.
    road = "#697581"
    path(m, [(35, -36), (35, 180), (35, 240), (35, 578), (38, 590)], 17, road)
    path(m, [(35, -36), (35, 180), (35, 240), (35, 574)], 0.6, WALK, 0.045)

    def south(x):
        return 587 + 0.065 * (x - 19)

    # Use disjoint strips to avoid overlap of large road triangles.
    for dz, width, color in [
        (-14, 1.5, WALK),
        (-8, 10.58, road),
        (0, 5.5, "#79a24c"),
        (8, 10.58, road),
        (14, 1.5, WALK),
    ]:
        path(m, [(x, south(x) + dz) for x in (22, 676)], width, color, 0.05)
    for x in range(48, 668, 12):
        for s in (-8, 8):
            patch(m, x, south(x) + s, 5, 0.36, CREAM, 0.065, 0.095)
    for x in (254, 319, 502):
        for i in range(11):
            patch(m, x, south(x) + i * 2.3 - 11.5, 5, 1.1, "#f7e7c5", 0.065, 0.102)
    for x in (264, 307):
        path(m, [(x, 585), (x, 603)], 12, PAVING, 0.065)
    for x in range(68, 655, 23):
        if not (244 < x < 325 or 492 < x < 511):
            m.tree(x, south(x), 7, 0.05)

    # Campus roads are separate from paving belonging to the individual zones.
    for route in [
        # Second gate, then the northern perimeter road.
        [(500, 611), (500, 590), (503, 577), (503, 551)],
        [(43.5, 44), (64, 44), (116.5, 44)],
        [(211, 185), (196, 192), (181, 193)],
        [
            (35, -27),
            (64, -27),
            (135, -29),
            (150, -29),
            (201, -27),
            (257, -31),
            (339, -34),
            (372, -31),
            (386, -19),
        ],
        [(142, 36), (145, -17), (150, -20), (162, -26)],
        [(204, 36), (201, -27)],
        [(269, 46), (264, 14), (348, 3)],
        # Gate 5 faces the glass roof band. The walk curves north to Daxia.
        [(43.5, 475), (90, 475)],
        [(74, 475), (77, 452), (82, 434), (94, 419), (178, 414)],
        [(180, 172), (181, 410), (175, 510), (180, 536)],
        [(139, 533), (180, 536), (490, 559), (504, 557), (508, 546), (508, 415)],
        [(180, 433), (316, 443), (477, 455), (510, 455)],
        [(508, 415), (556, 420), (655, 423), (668, 414), (673, 399), (674, 259)],
        [(590, 421), (590, 400)],
        [(568, 420), (568, 377)],
        [(631, 422), (629, 537), (641, 557), (641, 570), (634, 583), (615, 586), (504, 580), (498, 555)],
        [(178, 268), (245, 268)],
        [
            (165, 172),
            (229, 148),
            (253, 146),
            (282, 149),
            (313, 165),
            (323, 164),
            (350, 139),
        ],
        [(123.5, 100), (146.5, 100)],
        [(153.5, 100), (183, 101), (229, 100), (275, 100)],
        [(150, 47), (160, 32), (263, 28), (270, 38), (277, 125), (302, 157)],
        [(209, 151), (205, 31)],
        [(273, 65), (310, 65)],
    ]:
        path(m, route, 7, PAVING)

    # Split the dining lane at both cross streets instead of overlapping
    # ribbons. Its west edge is shared with the edge of the sloping apron.
    patch(m, 120, 104.5, 7, 128, PAVING, y=0.05)
    m.quad(
        ground_point(123.5, 0.05, 40.5),
        ground_point(123.5, 0.05, 49),
        ground_point(146.5, 0.05, 67.5),
        ground_point(146.5, 0.05, 59),
        PAVING,
    )
    for x in (148.25, 151.75):
        patch(m, x, 107.25, 3.5, 122.5, PAVING, y=0.05)
    for x, z, rx, rz in [(236, 267, 39, 38), (182, 127, 26, 14)]:
        loop = [(x + rx * cos(t), z + rz * sin(t)) for t in (i * tau / 36 for i in range(36))]
        path(m, loop, 4.7, WALK, 0.045, True)
    path(m, [(181, 120.2), (181, 92)], 3.5, WALK, 0.052)
    path(m, [(209, 266), (275, 266)], 3.5, WALK, 0.053)
    path(
        m,
        [
            (83, 48),
            (78, 33),
            (78, 26),
            (131, 25),
            (150, 23),
            (170, 21),
            (275, 17),
            (290, 19),
            (301, 27),
        ],
        4,
        WALK,
        0.055,
    )
    # Carry the sidewalks through the descending section. The south walk
    # terminates against the exposed face of the track retaining wall.
    for a, b in ((64, 116.5), (123.5, 146.5)):
        patch(m, (a + b) / 2, 166.75, b - a, 3.5, WALK)
        patch(m, (a + b) / 2, 168.76, b - a, 0.15, "#e5ae43", y=0.094)
    for a, b in ((64, 150), (150, 164)):
        patch(m, (a + b) / 2, 177.75, b - a, 4.5, WALK)
        patch(m, (a + b) / 2, 175.65, b - a, 0.3, "#ae9275", y=0.065)
    path(m, [(35, 172), (64, 172), (150, 172), (183.5, 172)], 7, "#73787c", 0.075)
    patch(m, 107, 175.24, 86, 0.15, "#e5ae43", y=0.094)
    for x in range(67, 149, 6):
        patch(m, x, 172, 3.7, 0.13, "#eeeadd", y=0.095)
    for x in (89, 125):
        for direction in (-1, 1):
            z = 172 + 1.68 * direction
            patch(m, x, z, 2.65, 0.23, "#eeeadd", y=0.1)
            m.tri(
                ground_point(x + 2.6 * direction, 0.1, z),
                ground_point(x + 1.28 * direction, 0.1, z - 0.59),
                ground_point(x + 1.28 * direction, 0.1, z + 0.59),
                "#eeeadd",
            )
    path(m, [(180, 174), (183, 191), (198, 198), (218, 199)], 3.5, WALK, 0.07)
    path(m, [(156, 121), (150, 123), (143, 125), (123.5, 128)], 3.5, WALK, 0.07)
    path(m, [(309, 440), (309, 405), (320, 390)], 4, WALK, 0.06)
    path(m, [(109, 567), (165, 570), (220, 577), (247, 577), (269, 570)], 3.5, WALK, 0.06)
    path(
        m,
        [(307, 573), (366, 578), (436, 592), (506, 591), (564, 598), (625, 597)],
        3.5,
        WALK,
        0.06,
    )
    classroom_lane(m)


def classroom_lane(m):
    """The drive under the glazed walkway, looking north from the teaching courts."""
    lane = Frame(m, False, 397.5, 500, atan2(5, 104))
    # Keep the asphalt and both painted edges clear through the ground-level span.
    lane.tile(0, 0.046, 0, 7, 98, "#606271")
    for side in (-1, 1):
        lane.tile(side * 3.18, 0.065, 0, 0.105, 96, "#efb94f")
        lane.box(side * 3.58, 0.105, 3.2, 0.16, 0.19, 85, "#d8d5c9")
    lane.box(4.91, 0.105, 3.2, 2.5, 0.15, 85, "#c6c8c4")
    for z in range(-31, 17, 2):
        lane.tile(4.91, 0.193, z, 2.47, 0.041, "#999da1")
    # Raised stone bed and the low, clipped hedge along the east pavement.
    lane.box(6.31, 0.365, 0, 0.32, 0.67, 45.6, "#858378")
    lane.box(6.31, 0.716, 0, 0.4, 0.086, 45.74, "#b8b3a9")
    wall = lane.at(6.13, 0, tau / 4)
    for i in range(23):
        x = i * 1.19 - 15.5
        tint = ("#aaa79a", "#646761", "#989589", "#737671")[i % 4]
        wall.quad((x, 0.18, 0), (x + 1.12, 0.18, 0), (x + 1.32, 0.65, 0), (x + 0.2, 0.65, 0), tint)
    for i, green in enumerate(("#61853c", "#577d3c", "#678741", "#58783b", "#628341")):
        h = 1.03 + 0.043 * sin(i * 7)
        lane.box(6.99, 0.23 + h / 2, -18 + i * 9, 1.04, h, 8.99, green)
    # Waste bin by the hedge, set back from the traffic lane.
    lane.box(5.67, 0.67, -14, 0.65, 0.98, 0.47, "#525e61")
    lane.face(5.67, 0.61, -13.75, 0.51, 0.66, "#a1acaf")
    lane.box(5.67, 1.18, -14, 0.72, 0.083, 0.54, "#d4d2c9")
    # Dated images disagree on the colour and use of the eastern apron.
    # Preserve its footprint and the uninterrupted western passage under the bridge.
    lane.tile(14.2, 0.055, 6.2, 21.4, 94, "#b8b7ae")
    lane.tile(-8.8, 0.055, 3.2, 10.6, 85, "#c4bfae")
    lane.tile(7.3, 0.068, 50.5, 8.4, 6.3, PAVING)

    def island(x, z, width, depth):
        # Chamfered corners leave room to turn into the two west-side entrances.
        a, b = width / 2, depth / 2
        c = min(1.35, width / 4)
        outline = [
            (-a + c, -b),
            (a - c, -b),
            (a, -b + c),
            (a, b - c),
            (a - c, b),
            (-a + c, b),
            (-a, b - c),
            (-a, -b + c),
        ]
        bottom = [lane.p(x + u, 0.04, z + v) for u, v in outline]
        curb = [lane.p(x + u, 0.23, z + v) for u, v in outline]
        m.band(bottom, curb, "#aaa28f")
        turf = [lane.p(x + u * (1 - 0.23 / a), 0.23, z + v * (1 - 0.23 / b)) for u, v in outline]
        m.band(curb, turf, "#e9ddc3")
        for i in range(2, len(turf)):
            m.tri(turf[0], turf[i], turf[i - 1], "#789954")

    island(8.91, 12.5, 5.5, 68)
    for i in range(11):
        # Set the first crowns back so the upper glass remains visible from the lane.
        x, z = 9.97 + 0.25 * sin(i), -18 + i * 6.1
        h = min(6.35 + i, 8.6 + 0.6 * cos(2 * i))
        lane.tree(x, z, h, 0.23)
        if i < 4:
            for side, color in ((-1, "#928638" if i == 1 else "#477756"), (1, "#6e9654")):
                m.crown(*lane.p(x + 0.6 * sin(i), 0.59 * h, z + side * 1.4), 1.64, 3.19, color, 5, i + side)

    island(-7.9, 0, 6.1, 23.6)
    island(-7.9, 34.5, 6.1, 17.8)
    for z in (-3.5, 2.7, 8.1, 29, 34.6, 40):
        lane.tree(-7.9, z, 6.55 + 0.52 * cos(z), 0.23)
    # Clustered foliage at the corner of the Qiyi steps.
    lane.tree(-6.99, -8.21, 8.8, 0.23)
    for i, color in enumerate(("#397054", "#4f7c47", "#619050", "#49805d")):
        m.crown(*lane.p(-6.6 + 0.87 * cos(i * 2), 5 + i * 0.91, -8 + sin(i * 2)), 1.95, 3.8, color, 6, i)
    lane.box(-5.49, 0.71, -0.2, 0.85, 0.96, 20, "#557935")


def north_approach(m, detail):
    for a, b in ((57, 64), (64, 150), (150, 169)):
        patch(m, (a + b) / 2, 2, b - a, 38, PAVING)
    for i in range(25):
        for z in (-10, 9):
            patch(m, 64 + 4 * i, z, 0.16, 7, CREAM, 0.03, 0.09)
    if detail:
        # Stay clear of the Zhongshan gate opening and the dining junction.
        for x in (70, 90, 110):
            y = grade(x, 48)
            m.box(x, y + 2.31, 48, 0.14, 4.62, 0.14, "#58656a")
            m.box(x, y + 4.68, 48, 0.59, 0.25, 0.59, "#fff4c9")
            m.box(x, y + 4.85, 48, 0.75, 0.1, 0.75, "#475664")
        for sign in (-1, 1):
            for i in range(7):
                x = 61 + i * 8
                z = 44 + sign * 3.15
                patch(m, x, z, 6.7, 0.12, "#eddfba", y=0.075)
        for i in range(7):
            patch(m, 55.75, 41.45 + i * 0.85, 1.9, 0.42, "#fff2d8", y=0.08)


def planting(m):
    rng = Random(42)

    def pavilion_grove(x, z):
        # The trees flanking the stone path belong to the pavilion model.
        return 189 < x < 212 and 307 < z < 326

    def row(x, z, u, v, n, height, variation=1):
        for i in range(n):
            a = x + (u - x) * i / (n - 1) + rng.uniform(-variation, variation)
            b = z + (v - z) * i / (n - 1) + rng.uniform(-variation, variation)
            h = height * rng.uniform(0.8, 1.2)
            # The two single-storey walks meet the residence doors under cover.
            if 170 < a < 181 and 56 < b < 78 or 236 < a < 247 and 52 < b < 75:
                continue
            # Keep the north pier and the guardhouse clear of trunks.
            if 51 < a < 57 and 34 < b < 56 or pavilion_grove(a, b):
                continue
            # Leave a gap for the drive under the international entrance.
            if not (585 < a < 595 and 401 < b < 410 or a < 125 and 39 < b < 50 or 494 < a < 506 and b > 559):
                m.tree(a, b, h, grade(a, b))

    for args in [
        (52, -21, 58, 149, 18, 10),
        (57, 191, 55, 400, 24, 10),
        (68, 27, 181, 27, 13, 8),
        (185, -20, 184, 17, 5, 8),
        (369, -19, 365, 42, 8, 10),
        (139, -17, 305, -23, 17, 9),
        (390, -20, 654, -26, 29, 13),
        (25, 27, 25, 550, 38, 8),
        (51, 505, 96, 566, 10, 11),
        (84, 577, 250, 587, 18, 10),
        (329, 594, 659, 615, 34, 11),
        (110, 553, 250, 563, 17, 10),
        (331, 568, 485, 580, 18, 10),
        (190, 530, 254, 535, 9, 6),
        (320, 541, 388, 547, 10, 7),
        (405, 548, 491, 555, 11, 7),
        (188, 443, 255, 447, 10, 8),
        (325, 451, 386, 455, 8, 8),
        (412, 459, 489, 464, 9, 7),
        (187, 449, 184, 521, 9, 8),
        (500, 456, 494, 548, 12, 8),
        (190, 199, 193, 254, 9, 8),
        (191, 288, 193, 416, 14, 10),
        (675, 435, 675, 582, 14, 8),
        (70, 186, 162, 186, 12, 9),
        (130, 41, 132, 164, 11, 11),
        (64, 41, 64, 161, 14, 9),
        (90, 39, 280, 13, 16, 11),
        (144, 46, 143, 150, 11, 9),
        (216, 48, 216, 148, 10, 8),
        (185, 105, 197, 105, 3, 6),
        (160, 60, 196, 60, 5, 8),
        (224, 60, 258, 60, 4, 7),
        (227, 104, 262, 104, 5, 7),
        (574, 405, 655, 407, 11, 9),
    ]:
        row(*args)
    for x, z, w, d, n in [
        (169, 558, 151, 35, 48),
        (412, 571, 157, 27, 44),
        (576, 596, 151, 18, 34),
        (43, 244, 9, 386, 24),
        (185, 128, 40, 16, 6),
        (100, 32, 95, 22, 8),
        (143, 148, 13, 28, 4),
        (206, 325, 22, 60, 9),
    ]:
        for _ in range(n):
            u, v = x + w * (rng.random() - 0.5), z + d * (rng.random() - 0.5)
            if not (492 < u < 512 and 558 < v < 608 or u < 61 and 164 < v < 180):
                h = rng.uniform(7, 13)
                # Keep subsequent rows deterministic when replacing the oval grove.
                if (x, z) != (185, 128) and not pavilion_grove(u, v):
                    m.tree(u, v, h, grade(u, v))


def height(x, z, *, lawn=True):
    """Blend three ridges and clip to the visible clearings and roads."""

    def dome(cx, cz, rx, rz):
        return exp(-(((x - cx) / rx) ** 2) - ((z - cz) / rz) ** 2)

    summit = (
        63 * dome(501, 135, 116, 148)
        + 29 * dome(589, 192, 125, 94)
        + 33 * dome(332, 246, 86, 125)
        + 19 * dome(249, 353, 62, 70)
    )
    northwest = max(z - 175, x - 369 + 3 * sin(z / 23), min(x - 355, z - 168))
    se = max(min(267 - z, max(235 - z, 613 - x)), 539 - x, min(533 - x, 335 - z))
    foot = max(382 - z if x < 313 else 354 - z + 5 * sin(x / 15), min(256 - x, 418 - z))
    # Ease the ridge back from the pavilion lawn without cutting the hillside path.
    limits = min(x - 197, 674 - x, z + 40, northwest, se, foot, hypot(x - 234, z - 266) - 47)
    if lawn:
        limits = min(limits, max(x - 213, 305 - z, z - 326))
    t = max(0, min(1, limits / 48))
    return max(-0.08, summit * t * t * (3 - 2 * t) - 0.08)


def forest_crown(m, x, y, z, r, angle):
    # Smaller, individually branched trees replace the forest mass around the pavilion.
    if hypot(x - 205, z - 318) < r + 3:
        return
    # Broad bands of colour follow the ridge, broken into small mixed stands.
    # Use each crown's rotation to soften the edges without changing the seed.
    variation = sin((x + z) / 29) + cos(z / 21 - x / 45) + 0.65 * sin(x / 13 + cos(z / 12))
    variation += 0.55 * cos(angle)
    if variation < -0.65:
        # Staggered tiers, darker needles under the branches and a sunlit tip.
        for base, radius, peak, color in [
            (0.42, 0.91, 1.78, "#246659"),
            (1.05, 0.70, 2.34, "#348366"),
        ]:
            rim = ring(x, y + base * r, z, radius * r, 5, angle + base)
            for i, p in enumerate(rim):
                m.tri(rim[i - 1], p, (x, y + (base - 0.62) * r, z), tint(color, "#193547", 0.45))
                m.tri(p, rim[i - 1], (x, y + peak * r, z), (color, color, tint(color, "#c1cd68", 0.35)))
        return

    palette = ("#438759", "#65a44f", "#91b64a", "#f6b139", "#ea7636", "#c74931")
    index = sum(variation > step for step in (-0.12, 0.44, 1.09, 1.64, 2.16))
    h = r * (2 + 0.38 * sin(angle))
    m.crown(x, y + h * 0.32, z, r, h, palette[index], 4, angle)


def trail(x):
    """Diagrammatic forest traverse between the west clearing and the east road."""
    points = [
        (197, 197),
        (236, 202),
        (291, 217),
        (350, 246),
        (410, 218),
        (430, 227),
        (465, 261),
        (500, 264),
        (555, 272),
        (616, 281),
        (675, 276),
    ]
    for (a, b), (c, d) in itertools.pairwise(points):
        if x <= c:
            return b + (d - b) * (x - a) / (c - a)
    return 276


def ridge_section(x):
    # Share the path edges with the hillside. A level cross-section cuts into
    # the uphill bank and fills the downhill edge, including both approaches.
    z = trail(x)
    y = max(0.08, height(x, z)) if x <= 615 else height(x, z)
    # Keep the clinic, ground-floor threshold and its approach on the
    # level apron. Only trim the north foot, retaining the path samples.
    def north_foot(t):
        if x < 228 and t < 195:
            return -0.08
        return height(x, t)

    return (
        [(x, north_foot(t), t) for t in (-40 + i * (z + 34) / 21 for i in range(22))]
        + [(x, y, z + dz) for dz in (-2.42, -2, 2, 2.42)]
        + [(x, height(x, t), t) for t in (z + 6 + i * (412 - z) / 17 for i in range(18))]
    )


def trail_steps(m, low, high):
    """Cut a flight into a steep span. Close each tread against both sloping curbs."""
    rise = high[1] - low[1]
    count = round(rise / 0.22)
    for i in range(count):
        x, y, z = (a + (b - a) * i / count for a, b in zip(low, high))
        u, v, w = (a + (b - a) * (i + 1) / count for a, b in zip(low, high))
        m.quad((x, y, z), (x, y, z + 4), (x, v, z + 4), (x, v, z), "#a48d71")
        m.quad((x, v, z), (x, v, z + 4), (u, v, w + 4), (u, v, w), WALK)
        # Alternate the stone joints without moving either edge of a flight.
        lip = x + (u - x) * 0.16
        offset = z + (w - z) * 0.16
        m.quad((x, v + 0.014, z), (x, v + 0.014, z + 4),
               (lip, v + 0.014, offset + 4), (lip, v + 0.014, offset), "#c7ad88")
        for joint in (1.29, 2.67):
            j = joint + 0.39 * (i % 2)
            m.quad((x, v + 0.023, z + j), (x, v + 0.023, z + j + 0.024),
                   (u, v + 0.023, w + j + 0.024), (u, v + 0.023, w + j), "#aa916e")
        for d in (0, 4):
            m.tri((x, y, z + d), (x, v, z + d), (u, v, w + d), "#958169")


def trail_rail(m, a, b):
    # The low side of the trail faces the campus. Follow the stepped spans
    # without placing a post in the tread or interrupting the landing.
    def point(t, h):
        x, y, z = (u + (v - u) * t for u, v in zip(a, b))
        return x, y + h, z + 0.21

    for h in (0.62, 1.12):
        strip(m, [point(0, h), point(1, h)], 0.16, "#cbad80")
        m.quad(point(0, h), point(1, h), point(1, h - 0.13), point(0, h - 0.13), "#895e43")
    for i in range(5):
        t = 0.02 + 0.24 * i
        m.box(*point(t, 0.54), 0.14, 1.27, 0.14, "#784935")
        m.box(*point(t, 0.065), 0.23, 0.21, 0.23, "#776659")
        m.box(*point(t, 1.19), 0.19, 0.061, 0.19, "#d6b486")


# The forest stays in the base. The interchangeable hill mesh only supplies
# the path between the shared curbs and the small vegetation along it.
TRAIL_ROW = 23
X_VALUES = tuple(197 + 477 * i / 48 for i in range(49))
TRACKS = tuple(ridge_section(x) for x in X_VALUES)


def surface(x, z):
    # The sampled ridge can sit below the analytical height at a crest.
    # Intersect the vertical planting line with the actual pair of triangles.
    i = bisect_left(X_VALUES, x)
    if i == 0 or i == len(X_VALUES):
        return 0
    left, right = TRACKS[i - 1], TRACKS[i]
    t = (x - X_VALUES[i - 1]) / (X_VALUES[i] - X_VALUES[i - 1])

    def cross(a, b):
        return a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2])

    y0, z0 = cross(left[0], right[0])
    for j in range(1, len(left)):
        # Cross the diagonal a-c, then the outer edge b-c of each quad.
        for p in (left[j - 1], left[j]):
            y1, z1 = cross(p, right[j])
            if z0 <= z < z1:
                return max(0, y0 + (z - z0) * (y1 - y0) / (z1 - z0))
            y0, z0 = y1, z1
    return 0


def forest_path(m, detail):
    for i, (left, right) in enumerate(itertools.pairwise(TRACKS)):
        a, b = left[TRAIL_ROW : TRAIL_ROW + 2]
        d, c = right[TRAIL_ROW : TRAIL_ROW + 2]
        if max(a[1], d[1]) < 0:
            continue
        if detail and abs(a[1] - d[1]) > 2:
            trail_steps(m, *sorted((a, d), key=lambda p: p[1]))
            trail_rail(m, b, c)
        else:
            m.quad(a, b, c, d, WALK if i % 2 else "#e4c99c")
    if not detail:
        return

    # Small understory clusters along both verges. Keep the upper canopy
    # clear of bends, even where the trail runs diagonally across the mesh.
    # Low ground cover on the steep verges follows the sampled triangles,
    # with a separate seed so the established tree line stays fixed.
    border = Random(716)
    for left, right in itertools.pairwise(TRACKS):
        a, b = left[TRAIL_ROW], right[TRAIL_ROW]
        if abs(a[1] - b[1]) <= 2:
            continue
        for side in (-1, 1):
            for i in range(11):
                t = (i + border.random()) / 11
                x = a[0] + t * (b[0] - a[0])
                z = a[2] + t * (b[2] - a[2]) + 2 + side * border.uniform(2.98, 4.35)
                y = surface(x, z)
                radius = border.uniform(0.38, 0.84)
                leaf = border.choice(("#98af57", "#718d3f", "#528044", "#628a59", "#bd8e48"))
                m.crown(x, y + radius * 0.28, z, radius, radius * 1.32, leaf, 5, t * tau)
    shrubs = Random(452)
    for left, right in itertools.pairwise(TRACKS):
        for side in (-1, 1):
            x = shrubs.uniform(left[0][0], right[0][0])
            z = trail(x) + side * shrubs.uniform(5.8, 8.6)
            y = surface(x, z)
            if y > 0.4:
                m.crown(x, y + 0.94, z, 2.16, 2.83, shrubs.choice(("#537e43", "#7e9f45", "#346f53")), 4)
                for dx in (-1.8, 2.1):
                    u, v = x + dx, z + side * 1.25
                    m.crown(
                        u,
                        surface(u, v) + 0.62,
                        v,
                        1.45,
                        1.87,
                        shrubs.choice(("#698b44", "#849a44", "#468155")),
                        4,
                        x,
                    )


def mountain(m):
    for left, right in itertools.pairwise(TRACKS):
        for j in range(1, len(right)):
            a, b, c, d = left[j - 1], left[j], right[j], right[j - 1]
            if j == TRAIL_ROW + 1 or max(a[1], b[1], c[1], d[1]) < 0:
                continue
            if j in (TRAIL_ROW, TRAIL_ROW + 2):
                color = "#aa9375"
            else:
                # Cooler forest floor above the foot, lighter grass at the clearings.
                color = tuple(
                    "#366751" if y > 29 else "#487b4c" if y > 6 else "#789350" for _, y, _ in (a, b, c, d)
                )
            m.quad(a, b, c, d, color)

    # Irregular groups of close-knit crowns above a shaded understorey.
    rng = Random(83)
    occupied = set()
    canopies = []
    for _ in range(135):
        x, z = rng.uniform(207, 665), rng.uniform(16, 412)
        for _ in range(10):
            u, v = x + rng.gauss(0, 17), z + rng.gauss(0, 18)
            # Scatter against the original slope so the clearing doesn't reseed
            # the rest of the hill. Plant on the actual surface below.
            y = height(u, v, lawn=False)
            distance = abs(trail(u) - v)
            if y < 0.12 or u > 665 or v < 16 or distance < 6:
                continue
            r = min(rng.uniform(5.7, 11.3), distance * 0.81 - 2.1)
            # Skip near-coincident crowns without moving subsequent trees.
            angle = rng.uniform(0, tau)
            cy = y + r * 0.44
            if any(
                (u - a) ** 2 + (cy - b) ** 2 + (v - c) ** 2 < (0.8 * min(r, radius)) ** 2
                for a, b, c, radius in canopies
            ):
                continue
            canopies.append((u, cy, v, r))
            if u >= 229 or v >= 202:
                forest_crown(m, u, surface(u, v), v, r, angle)
            occupied.add((round(u / 15), round(v / 15)))
    for i in range(14, 45):
        for j in range(-1, 28):
            if (i, j) in occupied:
                continue
            u, v = i * 15 + rng.uniform(-6, 6), j * 15 + rng.uniform(-6, 6)
            distance = abs(trail(u) - v)
            if height(u, v, lawn=False) < 0 or distance < 7:
                continue
            r = min(rng.uniform(6.4, 10.5), distance * 0.81 - 2.1)
            angle = rng.uniform(0, tau)
            if u >= 229 or v >= 202:
                forest_crown(m, u, surface(u, v), v, r, angle)

    # Connect the shaded hill foot to the planted roads behind the courts.
    for x, z, w, d, n in [
        (230, 416, 57, 19, 19),
        (286, 382, 30, 15, 14),
        (379, 357, 126, 13, 22),
        (520, 377, 32, 63, 32),
        (541, 402, 15, 13, 6),
        (560, 302, 46, 51, 37),
        (536, 309, 16, 73, 16),
        (592, 267, 51, 16, 14),
        (326, 172, 62, 10, 15),
        (239, 172, 73, 11, 13),
        (192, 375, 10, 69, 10),
        (369, 437, 116, 7, 22),
        (459, 449, 66, 6, 12),
        (364, 76, 12, 112, 14),
    ]:
        for _ in range(n):
            u, v = x + w * (rng.random() - 0.5), z + d * (rng.random() - 0.5)
            y = surface(u, v)
            h = rng.uniform(5, 12)
            color = rng.choice(("#6ca153", "#508644", "#92b650", "#44805c", "#59984b", "#efa734", "#ef8933"))
            angle = rng.uniform(0, tau)
            if u < 225 and v < 192:
                continue
            # Leave a clear approach to the terrace stairs and the concert hall.
            if 530 < u < 624 and abs(trail(u) - v) < 2.5 + h * 0.47:
                continue
            if (377 < u < 393 and 432 < v < 444) or (480 < u < 495 and 444 < v < 454):
                continue
            # Keep the low mass of foliage off the cherry walk. Its western edge
            # has a row of shrubs in the replaceable planting layer instead.
            if 390 < v < 414 and u < 550 and u + h * 0.47 > 549:
                continue
            m.crown(
                u,
                y + h * 0.4,
                v,
                h * 0.47,
                h,
                color,
                4,
                angle,
            )

    path(m, [(181, 197), (197, 197)], 4, WALK, 0.08)
    path(m, [(614, 281), (624, 289)], 3.8, WALK)


def lake(m, detail):
    # Ordered from the north end down either shore, in the site plan frame.
    west = [
        (326, 22),
        (306, 28),
        (302, 40),
        (305, 51),
        (311, 61),
        (314, 69),
        (313, 81),
        (310, 91),
        (312, 101),
        (317, 107),
        (324, 109),
    ]
    east = [
        (326, 22),
        (343, 24),
        (349, 35),
        (347, 47),
        (341, 59),
        (335, 69),
        (332, 81),
        (332, 91),
        (333, 100),
        (330, 106),
        (324, 109),
    ]
    samples = 5 if detail else 3
    rim = curve(west + east[-2:0:-1], samples)
    n = len(rim) // 2

    def shore(d, y):
        points = []
        for i, (x, z) in enumerate(rim):
            a, b = rim[i - 1]
            c, e = rim[(i + 1) % len(rim)]
            length = hypot(c - a, e - b)
            points.append((x - (e - b) * d / length, y, z + (c - a) * d / length))
        return points

    beach = shore(0, 0.23)
    # A dark reflected treeline softens into greener shallows and a cool channel.
    water = "#297c74"
    rail_start = len(rim) - 4 * samples
    if detail:
        deep = shore(-4, 0.23)
        lakeside.reflected_shore(m, beach, deep, rail_start, n)
    else:
        deep = beach
        tint = "#284d48"
        for width, color in [(0.65, "#567959"), (1.85, "#63a088"), (4, water)]:
            inner = shore(-width, 0.23)
            m.band(inner, deep, (color, tint, tint, color))
            deep, tint = inner, color
    m.band(beach, shore(0.24, 0.57), "#97846b")
    m.band(shore(0.24, 0.57), shore(1, 0.57), "#decdbb")
    m.band(shore(1, 0.57), shore(1.9, 0), "#819857")

    m.tri(deep[0], deep[1], deep[-1], water)
    m.tri(deep[n - 1], deep[n], deep[n + 1], water)
    for i in range(1, n - 1):
        m.quad(deep[i], deep[i + 1], deep[-i - 1], deep[-i], water)
    path(m, [(x, z) for x, y, z in shore(4, 0.065)[: n + 1]], 3.4, WALK, 0.08)
    path(
        m,
        [(324, 113), (326, 117), (332, 125), (332, 132), (327, 141), (315, 149), (308, 161)],
        3.4,
        WALK,
        0.07,
    )
    path(
        m,
        [
            (325, 18),
            (335, 18),
            (347, 21),
            (353, 28),
            (355, 38),
            (352, 50),
            (344, 62),
            (341, 72),
            (341, 81),
            (340, 94),
            (337, 108),
            (327, 117),
        ],
        2.2,
        WALK,
        0.069,
    )
    rng = Random(921)
    glints = []
    for _ in range(200 if detail else 41):
        i = rng.randrange(2, n - 3)
        f = rng.random()
        a, _, b = ((1 - f) * p + f * q for p, q in zip(deep[i], deep[i + 1]))
        c, _, d = ((1 - f) * p + f * q for p, q in zip(deep[-i], deep[-i - 1]))
        t = rng.uniform(0.2, 0.8)
        x, z = (1 - t) * a + t * c, (1 - t) * b + t * d
        # Short tapered glints, brightest in a column just west of centre.
        w = rng.uniform(0.28, min(2.6, (c - a) * 0.18))
        ripple = rng.uniform(0.07, 0.21)
        tint = "#d2e7ce" if abs(t - 0.39) < 0.1 else rng.choice(("#7dbdb0", "#8dbfaa", "#307b75"))
        # Keep coplanar glints apart, accounting for the slope of each stroke.
        row = z - 0.08 * x
        if any(abs(x - u) < w + width and abs(row - v) < 0.5 for u, v, width in glints):
            continue
        glints.append((x, row, w))
        m.quad(
            (x - w, 0.26, z - w * 0.08),
            (x, 0.26, z + ripple),
            (x + w, 0.26, z + w * 0.08),
            (x, 0.26, z - ripple),
            tint,
        )
    lakeside.garden(m, detail)
    # Continue around the broad northern end to the wooded side.
    rail = shore(0.64, 0.57)
    lakeside.balustrade(m, rail[rail_start:] + rail[: n + 1], detail)
    shrubs = shore(1.7, 0.4)
    for x, _, z in shrubs[samples::samples]:
        if 48 < z < 64 and x < 317:
            continue
        r = rng.uniform(0.52, 1.46)
        m.crown(x, 0.6, z, r, r * 1.1, rng.choice(("#7da052", "#86ae63", "#5a9853")), 5)
        if detail:
            for _ in range(3):
                m.crown(x + rng.uniform(-1, 1), 0.4, z + rng.uniform(-1, 1), 0.64, 0.91, "#89ae54", 5)
    # Keep trunks and crown heights in place when the close-up arrives.
    trees = Random(5807)
    for x, _, z in shore(8.7, 0)[samples :: samples * 2]:
        if (x < 321 and z < 72) or (296 < x < 310 and z < 84):
            continue
        m.tree(x, z, trees.uniform(6, 10), 0, detail)
    for x, z in [
        (277, 25),
        (289, 26),
        (285, 34),
        (278, 50),
        (292, 56),
        (284, 76),
        (293, 95),
        (284, 106),
        (303, 109),
        (306, 118),
        (356, 110),
        (351, 93),
        (361, 75),
        (367, 45),
    ]:
        m.tree(x, z, trees.uniform(6, 10), 0, detail)
    for x, z in [(326, 12), (335, 10), (344, 12), (355, 13)]:
        m.tree(x, z, trees.uniform(6, 10), 0, detail)
    # Stepped groups of rocks and reeds along the wooded bank.
    for x, _, z in shore(0.12, 0.4)[n + 2 : -4 * samples : 4 if detail else 2]:
        for j in range(3 if detail else 1):
            r = rng.uniform(0.45, 1.35)
            m.crown(
                x + rng.uniform(-0.45, 0.45),
                0.48,
                z + rng.uniform(-0.8, 0.8),
                r,
                r * 1.44,
                rng.choice(("#988a70", "#ad9f80", "#d0b594", "#b49f7f")),
                5,
            )
        if detail:
            for _ in range(12):
                a, b = x + rng.uniform(-1.2, 0.5), z + rng.uniform(-1.3, 1.3)
                m.tri(
                    (a - 0.08, 0.22, b),
                    (a + 0.08, 0.22, b),
                    (a + rng.uniform(-0.4, 0.4), rng.uniform(0.8, 1.7), b),
                    rng.choice(("#919d3a", "#a4b949", "#738436")),
                )
    for x, z, w, d, n in [
        (365, 62, 13, 89, 21),
        (351, 85, 8, 46, 11),
        (347, 116, 18, 14, 8),
        (293, 44, 9, 21, 5),
        (290, 90, 10, 24, 6),
        (287, 18, 18, 9, 4),
        (304, 78, 6, 12, 4),
    ]:
        for _ in range(n):
            a, b = x + w * (trees.random() - 0.5), z + d * (trees.random() - 0.5)
            h = trees.uniform(5, 14)
            if 296 < a < 310 and 48 < b < 84:
                continue
            # Simple silhouettes for the second row behind the bank trees.
            m.tree(a, b, h)
    if detail:
        for x, z in [(287, 41), (286, 84), (302, 97)]:
            m.box(x, 0.51, z, 0.65, 0.12, 2.3, "#98673c")
            for d in (-0.84, 0.84):
                m.box(x, 0.24, z + d, 0.45, 0.5, 0.17, "#696050")
