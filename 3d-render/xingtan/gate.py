"""Xingtan Lane entrance facing the bridge.

The frontal photograph (12 in docs/xingtan/references.md) determines the
canopy, lettering and grille. The river views constrain the gatehouse footprint.
Dimensions, rear elevations, roof, shopfronts and small fixtures are inferred.
"""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, tau

from facade import Frame, Soffit, strokes
from mesh import tint
from school_name import TRADITIONAL_GLYPHS, TRADITIONAL_NAME

CAP = "#f7dbb0"
GATE_ANGLE = 0.41
EAVES = 7.45
WALL, TRIM, SHADE = "#ece6d8", "#fffaed", "#b4ad9f"
IRON, METAL, GLASS = "#3a494a", "#a6b6af", "#274d5d"
TERRA, CLAY = "#ac5341", "#c9765a"


def glazing(f, width, y, h, phase=0):
    """Smoked blue ribbon windows with a continuous transom."""
    f.face(0, y, 0.036, width, h, "#263b43")
    colors = ("#182e39", "#243e48", "#528095", "#477082")
    f.face(0, y, 0.06, width - 0.14, h - 0.13, colors)
    if not f.detail:
        panes = max(1, round(width / 2.2))
        for j in range(1, panes):
            x = width * (j / panes - 0.5)
            f.face(x, y, 0.09, 0.063, h, METAL)
        return

    panes = max(2, round(width / 1.23))
    pitch = (width - 0.14) / panes
    for j in range(panes):
        x = (j + 0.5 - panes / 2) * pitch
        if (phase + j) % 8 == 2:
            # A few slightly open top-hung lights along the river frontage.
            low, high = y + h * 0.15, y + h * 0.45
            a, b = x - pitch * 0.46, x + pitch * 0.46
            f.quad((a, low, 0.32), (b, low, 0.32), (b, high, 0.1), (a, high, 0.1), "#73959f")
            f.face(x, low, 0.33, b - a, 0.055, METAL)
            for edge in (a, b):
                f.quad(
                    (edge - 0.023, low, 0.32),
                    (edge + 0.023, low, 0.32),
                    (edge + 0.023, high, 0.1),
                    (edge - 0.023, high, 0.1),
                    METAL,
                )
        elif (phase + j) % 5 == 0:
            f.face(x, y - h * 0.13, 0.078, pitch - 0.05, h * 0.66, "#476b74")
        f.face(x - pitch / 2, y, 0.094, 0.056, h - 0.06, METAL)
    f.face(width / 2 - 0.07, y, 0.094, 0.056, h - 0.06, METAL)
    f.face(0, y + 0.18 * h, 0.112, width - 0.07, 0.05, METAL)
    f.beam(0, y - h / 2, 0, width + 0.05, 0.093, 0.205, TRIM)
    f.shade(-0.055, y - h / 2 - 0.045, 0.021, width, 0.168, SHADE)
    f.face(0, y + h / 2 - 0.08, 0.126, width, 0.13, "#213844")


def fence(f, width, height=2.55, tone=IRON):
    """One leaf of the dark steel grille or one section of adjoining fence."""
    for y in (0.24, height - 0.2, height):
        f.box(0, y, 0, width, 0.085, 0.1, tone)
    count = max(2, round(width / (0.235 if f.detail else 0.4)))
    for j in range(count + 1):
        x = (width - 0.09) * (j / count - 0.5)
        if j in (0, count) or f.detail:
            w = 0.085 if j in (0, count) else 0.061
            f.box(x, 0.53 * height, 0, w, height - 0.12, w, tone)
        else:
            f.face(x, 0.53 * height, 0, 0.066, height - 0.12, tone)


def name_plaques(f):
    """Six separate dark panels seen looking up from the bridge approach."""
    f.tile(0, EAVES, 0, 24, 6.5, ("#f6fffb", "#e9f6f3", "#ccdace", "#dbe8dc"))
    f.box(0, EAVES - 0.13, -3.09, 24, 0.27, 0.32, WALL)
    f.box(0, EAVES - 0.28, -3.14, 24, 0.055, 0.13, "#6c6861")
    ceiling = Soffit(f, EAVES)
    for i, char in enumerate(TRADITIONAL_NAME):
        x = (i - 2.5) * 1.58
        # Long in depth so that the panels appear square when seen from below.
        f.box(x, EAVES - 0.027, -0.63, 0.86, 0.054, 1.91, "#101518")
        strokes(ceiling, TRADITIONAL_GLYPHS[char], x, -0.63, 0.18, 0.69, 1.49, "#f9ffff", "#44473f")


def gate_pier(f):
    """A pair of granite uprights with a recessed bronze lattice between them."""
    f.box(0, 1.49, 0, 1.87, 2.98, 0.66, "#8c8d91")
    for s in (-1, 1):
        x = 0.66 * s
        f.box(x, 1.58, 0, 0.58, 3.06, 0.96, "#d6d9dd")
        f.box(x, 0.16, 0, 0.61, 0.31, 1, "#888478")
    for face in (f, f.at(0, 0, pi)):
        face.face(0, 1.51, 0.35, 0.73, 2.67, "#3c3529")
        if not f.detail:
            continue
        for x in (-0.32, 0.32):
            face.beam(x, 1.52, 0.35, 0.043, 2.66, 0.047, "#aa8f5c")
        for y in (0.23, 0.64, 2.36, 2.81):
            face.beam(0, y, 0.36, 0.63, 0.054, 0.058, "#b89e6b")
        for y in (0.44, 2.58):
            for x in (-0.17, 0, 0.17):
                face.beam(x, y, 0.36, 0.054, 0.37, 0.064, "#aa8f5c")
        for s in (-1, 1):
            for y in (0.73, 1.5):
                for dy in (0, 0.385):
                    a, b = (0.28 * s, 0) if dy else (0, 0.28 * s)
                    face.quad(
                        (a, y + dy, 0.406),
                        (b, y + dy + 0.385, 0.406),
                        (b, y + dy + 0.49, 0.406),
                        (a, y + dy + 0.105, 0.406),
                        "#85754c",
                    )


def gate_roller(f, x, steel):
    """Recessed roller resting on the track at y=0.12."""

    def edge(angle, depth):
        return x + 0.113 * cos(angle), 0.233 + 0.113 * sin(angle), depth

    for i in range(10):
        a, b = tau * i / 10 + pi / 2, tau * (i + 1) / 10 + pi / 2
        f.quad(edge(a, -0.08), edge(a, 0.08), edge(b, 0.08), edge(b, -0.08), steel)
        for z in (-0.08, 0.08):
            f.tri(edge(a, z), edge(b, z), (x, 0.233, z), "#131b20")
    f.face(x, 0.233, 0.091, 0.076, 0.073, "#b9ab8e")


def sliding_gate(f):
    """Fixed railings flank two leaves slid back behind the stone piers."""
    steel = "#191e21"
    f.tile(0, 0.107, 0, 24, 0.27, "#686561")
    for z in (-0.07, 0.07):
        f.tile(0, 0.12, z, 24, 0.046, METAL)
    for s in (-1, 1):
        gate_pier(f.at(s * 6.33, 0.64))
        fence(f.at(s * 9.64, 0.64), 4.72, 3.04, steel)
        leaf = f.at(s * 5.84, 0)
        fence(leaf.at(0, 0, lift=0.08), 5.86, 2.94, steel)
        if f.detail:
            leaf.box(0, 0.27, 0, 5.91, 0.16, 0.17, steel)
            for x in (-2.66, 2.66):
                gate_roller(leaf, x, steel)
            leaf.box(-s * 2.78, 1.4, 0.13, 0.045, 0.51, 0.06, "#a08c68")
            for y in (1.15, 1.65):
                leaf.box(-s * 2.78, y, 0.07, 0.06, 0.05, 0.13, steel)


def guard_window(f):
    # Pale inside returns, with dark divided windows above the brown dado.
    f.face(0, 4.16, 0.015, 6.5, 6.49, WALL)
    f.face(0, 2.52, 0.041, 6.24, 2.78, "#192327")
    f.face(0, 2.52, 0.072, 6.06, 2.58, ("#182e36", "#173639", "#438598", "#285564"))
    f.beam(0, 1.09, 0, 6.47, 0.16, 0.23, TRIM)
    f.beam(0, 4.01, 0, 6.47, 0.125, 0.15, TRIM)
    if f.detail:
        for x in (-2.04, 0, 2.04):
            f.beam(x, 2.52, 0.074, 0.095, 2.74, 0.059, "#15222a")
        f.beam(0, 1.92, 0.074, 6.15, 0.088, 0.067, "#15222a")
        f.beam(0, 3.84, 0.074, 6.22, 0.11, 0.05, "#151e24")


def portal(f):
    # Keep the original survey coordinates while rotating the gatehouse
    # about the opening, so the piers frame the main building as in photo 12.
    f = f.at(57, 181, GATE_ANGLE).at(-57, -181)
    for x, w in ((37, 16), (72, 6)):
        f.box(x, EAVES / 2, 181, w, EAVES, 6.5, WALL)
        f.box(x, 0.53, 181, w + 0.08, 1.06, 6.58, "#80543d")
        f.box(x, 1.09, 181, w + 0.11, 0.082, 6.64, TRIM)
        if f.detail:
            for side in (f.at(x, 184.26), f.at(x, 177.74, pi)):
                for row in range(1, 8):
                    side.face(0, 1.11 + row * 0.78, 0, w, 0.018, "#cfcbc1")
                for j in range(1, int(w)):
                    side.face(j - w / 2, 4.26, 0, 0.014, 6.21, "#cfcbc1")

    # The fascia is a thin, unlettered band. The six plaques are on the soffit.
    f.box(52, EAVES + 0.185, 181, 46.26, 0.31, 6.68, "#d9d4c8")
    f.box(52, EAVES + 0.34, 181, 46.32, 0.055, 6.78, "#b6b3aa")
    f.box(52, EAVES, 184.29, 46.24, 0.07, 0.09, "#807568")
    name_plaques(f.at(57, 181))
    f.tile(57, 0.08, 181, 24, 6.64, "#a6a7a5")
    if f.detail:
        for j in range(22):
            f.tile(31 + 2 * j, EAVES + 0.38, 181, 0.053, 6.66, "#d3d0c5")
        for j in range(12):
            f.tile(57, 0.092, 183.99 - j * 0.55, 24, 0.022, "#92867e")

    # Guard windows facing the street and the two sides of the drive.
    for booth in (f.at(72, 184.265), f.at(72, 177.74, pi)):
        glazing(booth, 5.46, 2.54, 2.57)
        booth.beam(0, 3.89, 0, 5.8, 0.125, 0.39, CAP)
        if f.detail:
            booth.face(0, 1.74, 0.139, 5.32, 0.19, "#a04335")
    for side in (f.at(45, 181, -pi / 2), f.at(69, 181, pi / 2)):
        guard_window(side)
    glazing(f.at(43, 184.265), 2.89, 2.31, 2.07)
    if f.detail:
        f.face(40.89, 2.63, 184.28, 0.58, 0.34, "#22467c")
        f.face(40.89, 2.63, 184.30, 0.51, 0.02, TRIM)
        f.beam(44.42, 1.49, 184.22, 0.24, 0.44, 0.16, METAL)
        f.face(44.42, 1.58, 184.39, 0.14, 0.12, IRON)
        glazing(f.at(35, 177.74, pi), 9.33, 2.33, 2.04)
        for x in (42, 72):
            rear = f.at(x, 177.74, pi)
            dx = 0 if x == 42 else -1.89
            rear.beam(dx, 1.45, 0, 1.67, 2.84, 0.33, IRON)
            for s in (-1, 1):
                rear.face(dx + s * 0.39, 1.52, 0.35, 0.7, 2.47, GLASS)
                rear.face(dx + s * 0.39, 1.4, 0.38, 0.7, 0.064, METAL)
                rear.box(dx + s * 0.13, 1.39, 0.405, 0.04, 0.57, 0.084, CAP)

    sliding_gate(f.at(57, 178.1))


def side_passage(f):
    """Round-topped pedestrian grille beside the steps to the corner entrance."""
    # Short return between the angled gatehouse and the riverside stair.
    x, _, z = f.at(57, 181, GATE_ANGLE).p(18, 0, -2.8)
    fence(f.at((x + 78.28) / 2, (z + 181.9) / 2, atan2(181.9 - z, 78.28 - x)), hypot(78.28 - x, 181.9 - z))
    for x in (78.28, 82.2):
        f.box(x, 1.8, 181.9, 0.46, 3.6, 0.57, WALL)
        f.box(x, 3.57, 181.9, 0.58, 0.21, 0.68, SHADE)
    fence(f.at(80.24, 181.9), 3.48, 2.8)
    n = 14 if f.detail else 6
    for i in range(n):
        a, b = pi * i / n, pi * (i + 1) / n
        x, y = 80.24 + 1.97 * cos(a), 3.52 + 0.91 * sin(a)
        u, v = 80.24 + 1.97 * cos(b), 3.52 + 0.91 * sin(b)
        f.quad((x, y, 182.04), (u, v, 182.04), (u, v + 0.23, 182.04), (x, y + 0.23, 182.04), WALL)
        f.quad((x, y, 181.76), (u, v, 181.76), (u, v + 0.23, 181.76), (x, y + 0.23, 181.76), SHADE)
        f.quad(
            (x, y + 0.23, 181.76), (u, v + 0.23, 181.76), (u, v + 0.23, 182.04), (x, y + 0.23, 182.04), TRIM
        )
        if i and f.detail:
            f.box(x, (2.77 + y) / 2, 181.9, 0.045, y - 2.74, 0.06, IRON)

    # Red stair cheek follows the rise from the pavement to the first landing.
    f.box(81.28, 1.04, 174.6, 6.65, 2.06, 3.7, TERRA)
    f.box(81.28, 2.09, 174.6, 6.65, 0.13, 3.7, CAP)
    n = 12 if f.detail else 6
    depth = 5.04 / n
    for j in range(n):
        h = 0.08 + (2.15 - 0.08) * (j + 1) / n
        z = 181.49 - depth * (j + 0.5)
        f.box(80.24, h / 2, z, 3.5, h, depth, CLAY, cap_bottom=False)
        f.tile(80.24, h + 0.012, z, 3.5, depth, "#e2c3a4")
    for x in (78.28, 82.2):
        for w in (x - 0.23, x + 0.23):
            f.quad((w, 0.04, 181.59), (w, 0.04, 176.42), (w, 2.42, 176.42), (w, 0.36, 181.59), TERRA)
        f.quad(
            (x - 0.23, 0.36, 181.59),
            (x + 0.23, 0.36, 181.59),
            (x + 0.23, 2.42, 176.42),
            (x - 0.23, 2.42, 176.42),
            CLAY,
        )
        for y in (0.48, 1.03):
            f.quad((x, y, 181.59), (x, y + 2.06, 176.42), (x, y + 2.15, 176.42), (x, y + 0.09, 181.59), IRON)
        for j in range(7):
            f.box(x, 0.72 + j * 2.06 / 6, 181.59 - j * 5.17 / 6, 0.068, 0.81, 0.068, IRON)
    # The flights and guard rails share corner posts.
    for segment, width, first in (
        (f.at(78.28, 174.7, pi / 2), 3.46, 0),
        (f.at(81.44, 172.97), 6.32, 1),
        (f.at(83.4, 176.42), 2.4, 1),
    ):
        for y in (2.56, 3.135):
            segment.box(0, y, 0, width, 0.083, 0.073, IRON)
        count = round(width / 0.75)
        for j in range(first, count):
            segment.box(width * (j / count - 0.5), 2.64, 0, 0.067, 1.01, 0.067, IRON)


def parasol(f):
    """Small red umbrellas seen on the bridge approach."""
    f.box(0, 1.45, 0, 0.068, 2.9, 0.068, "#554739")
    f.box(0, 0.51, 0, 1.56, 0.92, 0.86, "#8c6447")
    f.box(0, 0.99, 0, 1.68, 0.1, 0.98, CAP)
    for i in range(10):
        angle, end = tau * i / 10, tau * (i + 1) / 10
        a, b = 1.54 * cos(angle), 1.54 * sin(angle)
        c, d = 1.54 * cos(end), 1.54 * sin(end)
        f.tri((a, 2.21, b), (0, 2.89, 0), (c, 2.21, d), "#cc392f" if i % 2 else "#ea543c")
        f.quad((a, 2.21, b), (c, 2.21, d), (c, 2.05, d), (a, 2.05, b), "#b73328")
        if f.detail:
            f.quad((a, 2.05, b), (c, 2.05, d), (c, 2.01, d), (a, 2.01, b), CAP)
    if f.detail:
        for j, color in enumerate((TERRA, GLASS, "#a0ab62")):
            f.box(0.4 * (j - 1), 1.16, 0.03, 0.31, 0.27, 0.61, color)
        f.tile(0.15, 0.069, -0.11, 1.96, 1.27, "#95816d")


# The front follows the river in a succession of splays. The flat rear and
# parapet returns are not visible from the bridge and are approximate.
PLAN = (
    (84.6, 169),
    (84.6, 181.6),
    (89, 184.4),
    (95.7, 184.4),
    (111.3, 178.5),
    (117.2, 178.9),
    (128.6, 173.4),
    (132.5, 169.7),
    (138, 167.2),
    (138, 153.3),
    (89.1, 153.3),
)


def roof_joints(f):
    """Trim the roof grid at the angled parapets."""
    for axis, first, count in ((0, 86, 17), (1, 155, 10)):
        for i in range(count):
            k = first + 3.12 * i
            edges = []
            for a, b in pairwise((*PLAN, PLAN[0])):
                if min(a[axis], b[axis]) <= k < max(a[axis], b[axis]):
                    t = (k - a[axis]) / (b[axis] - a[axis])
                    edges.append((1 - t) * a[1 - axis] + t * b[1 - axis])
            edges.sort()
            for lo, hi in zip(edges[::2], edges[1::2]):
                if axis == 0:
                    f.tile(k, 16.568, (lo + hi) / 2, 0.046, hi - lo, "#976b63")
                else:
                    f.tile((lo + hi) / 2, 16.577, k, hi - lo, 0.046, "#976b63")


def ribbon_building(f):
    def inside(a, b, height):
        return (a * 0.982 + 100 * 0.018, height, b * 0.982 + 165 * 0.018)

    for index, ((x, z), (u, v)) in enumerate(pairwise((*PLAN, PLAN[0]))):
        width = hypot(u - x, v - z)
        wall = f.at((x + u) / 2, (z + v) / 2, atan2(v - z, u - x))
        wall.face(0, 8.7, 0, width, 17.4, WALL)
        wall.face(0, 0.29, 0.025, width, 0.58, SHADE)
        wall.face(0, 17.22, 0.024, width, 0.18, TRIM)
        # Long horizontal fields turn the corners without a white pier.
        bays = 7 if index == 9 else 1
        margin = 0.59 if index in (6, 7, 8, 9, 10) else 0.055
        for j in range(bays):
            pane = wall.at(width * ((j + 0.5) / bays - 0.5), 0)
            for story in range(3):
                glazing(pane, width / bays - 2 * margin, 5.98 + story * 3.94, 2.325, j + index + story)
        if index == 0:
            wall.face(-0.59, 3.29, 0.05, 2.74, 2.42, IRON)
            wall.face(-0.59, 3.47, 0.075, 2.51, 1.83, GLASS)
            wall.beam(-0.58, 4.57, 0, 3.61, 0.2, 2.22, SHADE)
            if f.detail:
                wall.face(-0.59, 3.32, 0.084, 0.087, 2.31, METAL)
                wall.face(-0.59, 3.94, 0.091, 2.48, 0.081, METAL)
                for sign in (-1, 1):
                    wall.box(-0.59 + 0.15 * sign, 3.24, 0.128, 0.062, 0.61, 0.11, CAP)
                    wall.box(-0.59 + 1.66 * sign, 3.28, 1.98, 0.13, 2.4, 0.13, SHADE)
        elif index in (1, 2):
            glazing(wall, width - 0.56, 1.86, 3.19)
            wall.beam(0, 3.63, 0, width + 0.04, 0.22, 0.78, WALL)
        else:
            count = max(1, round(width / 4.25))
            for j in range(count):
                x0 = width * ((j + 0.5) / count - 0.5)
                wall.face(x0, 2.08, 0.035, width / count - 0.48, 2.55, GLASS)
                if f.detail:
                    wall.face(x0, 2.68, 0.063, width / count - 0.48, 0.048, METAL)
                    for dx in (-0.26, 0, 0.26):
                        wall.face(x0 + dx * width / count, 2.06, 0.061, 0.056, 2.57, METAL)
        if f.detail:
            wall.tile(0, 0.067, 0.13, width, 0.58, "#aa9a8a")
            for y in (4.11, 8.16, 12.09, 15.99):
                wall.face(0, y, 0.018, width, 0.037, "#cabfab")
            wall.beam(0, 17.35, 0, width + 0.03, 0.105, 0.113, TRIM)
            wall.shade(-0.06, 17.29, 0.044, width - 0.14, 0.105, SHADE)

        # Flat, rose-coloured roof visible above the solid white parapet.
        p, q = inside(x, z, 17.4), inside(u, v, 17.4)
        a, b = inside(x, z, 16.55), inside(u, v, 16.55)
        f.quad((x, 17.4, z), (u, 17.4, v), q, p, TRIM)
        f.quad(a, b, q, p, "#c8af98")
        f.tri(a, b, (100, 16.55, 165), "#b37b71")

    # Sloping roof stair enclosure rises above the left end wall.
    for x in (90, 96.4):
        f.quad((x, 16.55, 159), (x, 16.55, 176), (x, 19.92, 176), (x, 17, 159), WALL)
    f.face(93.2, 18.235, 176, 6.4, 3.37, WALL)
    f.face(93.2, 16.775, 159, 6.4, 0.45, SHADE)
    f.face(94.94, 17.78, 176.034, 1.31, 2.45, IRON)
    f.quad(
        (89.82, 16.99, 158.8),
        (96.58, 16.99, 158.8),
        (96.58, 19.98, 176.16),
        (89.82, 19.98, 176.16),
        "#c89880",
    )
    if f.detail:
        roof_joints(f)
        for x in (89.93, 96.31):
            f.quad(
                (x - 0.13, 17.05, 158.8),
                (x + 0.13, 17.05, 158.8),
                (x + 0.13, 20.05, 176.16),
                (x - 0.13, 20.05, 176.16),
                TRIM,
            )


def wheel(f):
    """Tyre centred on the side elevation, with its flat tread on the apron."""
    n = 12 if f.detail else 8
    angles = [(i + 0.5) * tau / n for i in range(n)]

    def ring(r, depth):
        return [(r * sin(a), 0.31 + r * cos(a), depth) for a in angles]

    radius = 0.31 / cos(pi / n)
    tread = ring(radius, 0.944)
    back = ring(radius, 0.73)
    rim = ring(0.185, 0.953)
    for i in range(n):
        f.quad(back[i - 1], tread[i - 1], tread[i], back[i], "#292b31")
        f.quad(tread[i - 1], rim[i - 1], rim[i], tread[i], "#202227")
        f.tri(rim[i - 1], (0, 0.31, 0.97), rim[i], "#acb0ae" if i % 2 else "#c6c6bd")
        if f.detail:
            f.tri(back[i - 1], back[i], (0, 0.31, 0.73), "#333435")


def saloon(f, paint, long_roof):
    """Three-box cars and a longer roof variant, facing local +z."""
    dark = tint(paint, "#273137", 0.36)
    light = tint(paint, "#fff7d9", 0.23)
    f.tile(0.11, 0.009, -0.11, 2.03, 4.54, "#8d877c")
    f.tile(0, 0.014, 0, 1.82, 4.16, "#595754")

    def belt(w, y, d):
        return [
            f.p(x, y, z)
            for x, z in (
                (-w + 0.15, -d),
                (w - 0.15, -d),
                (w, -d + 0.19),
                (w, d - 0.19),
                (w - 0.15, d),
                (-w + 0.15, d),
                (-w, d - 0.19),
                (-w, -d + 0.19),
            )
        ]

    sill = belt(0.81, 0.22, 2.08)
    bumper = belt(0.89, 0.46, 2.19)
    shoulder = belt(0.88, 0.78, 2.15)
    deck = belt(0.80, 0.87, 2.04)
    f.m.band(sill, bumper, dark)
    f.m.band(bumper, shoulder, paint)
    f.m.band(shoulder, deck, light)
    for i in range(2, 8):
        f.m.tri(deck[0], deck[i], deck[i - 1], paint)
        if f.detail:
            f.m.tri(sill[0], sill[i - 1], sill[i], dark)

    rear, back, top = (-1.97, -1.59, 1.51) if long_roof else (-1.54, -0.91, 1.41)
    panes = ("#1a3448", "#263f50", "#738e99", "#84a3ac")
    f.tile(0, top, (0.44 + back) / 2, 1.34, 0.44 - back, light)
    for sign in (-1, 1):
        end = f if sign == 1 else f.at(0, 0, pi)
        a, b = (1.19, 0.44) if sign == 1 else (-rear, -back)
        end.quad((-0.8, 0.87, a), (0.8, 0.87, a), (0.67, top, b), (-0.67, top, b), panes)
        for s in (-1, 1):
            end.quad(
                (s * 0.81, 0.87, a + 0.015),
                (s * 0.735, 0.87, a + 0.015),
                (s * 0.62, top, b + 0.015),
                (s * 0.68, top, b + 0.015),
                paint,
            )
            end.face(0.542 * s, 0.625, 2.191, 0.345, 0.16, "#ffe7ac" if sign == 1 else "#c5362b")
            if f.detail:
                end.face(0.681 * s, 0.625, 2.202, 0.073, 0.17, "#f69736")
        end.face(0, 0.446, 2.2, 1.56, 0.114, "#42464b")
        end.face(0, 0.41, 2.212, 0.41, 0.132, "#28537c")
        if sign == 1:
            end.face(0, 0.625, 2.186, 0.68, 0.163, IRON)
        if f.detail:
            end.face(0, 0.483, 2.206, 1.53, 0.019, METAL)
            end.face(0, 0.414, 2.224, 0.32, 0.034, "#f6e9c8")
            end.face(0, 0.63, 2.202, 0.07, 0.064, METAL)

        side = f.at(0, 0, -sign * pi / 2)
        for axle in (-1.33, 1.33):
            wheel(side.at(axle, 0))
        f.quad(
            (sign * 0.8, 0.87, rear),
            (sign * 0.8, 0.87, 1.19),
            (sign * 0.67, top, 0.44),
            (sign * 0.67, top, back),
            panes,
        )
        for z, t, width, color in ((rear, back, 0.115, paint), (-0.22, -0.22, 0.075, IRON)):
            f.quad(
                (sign * 0.812, 0.87, z),
                (sign * 0.812, 0.87, z + width),
                (sign * 0.682, top, t + width),
                (sign * 0.682, top, t),
                color,
            )
        if f.detail:
            side.face(0, 0.555, 0.896, 3.88, 0.042, IRON)
            side.face(0, 0.735, 0.895, 2.01, 0.033, light)
            for z in (-1.01, -0.22, 0.97):
                side.face(-z * sign, 0.607, 0.902, 0.018, 0.343, dark)
            for z in (-0.86, -0.06):
                side.face(-z * sign, 0.704, 0.915, 0.139, 0.042, IRON)
            side.box(-sign * 0.85, 0.915, 0.885, 0.16, 0.105, 0.23, dark)


def parking(f):
    # The apron runs between the gatehouse and the hedge on the upper bank.
    # Stop well short of the main gate opening and the bridge steps.
    level = 0.058
    f.quad(
        (27.9, level, 186.65), (53.4, level, 187.4), (53.4, level, 193.44), (27.9, level, 192.1), "#b7ae9e"
    )
    for x, z, yaw, paint, long_roof in (
        (30.3, 189.37, -0.14, "#bfc5c2", False),
        (33.4, 189.45, pi - 0.09, "#8e4338", False),
        (36.65, 189.61, -0.13, "#ede4d1", True),
        (40.1, 190.19, -0.08, "#476176", False),
        (44.6, 190.3, pi + 0.07, "#f4efdf", False),
        (47.8, 190.61, 0.05, "#4c5354", True),
    ):
        saloon(f.at(x, z, yaw, lift=level), paint, long_roof)


def build(m, detail):
    f = Frame(m, detail, 0, 0, 0)
    portal(f)
    side_passage(f)
    ribbon_building(f)
    parking(f)
    for x in (78.6, 83.35):
        parasol(f.at(x, 184.4))
