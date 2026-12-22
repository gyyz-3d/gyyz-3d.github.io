"""Science and Arts Centre, facing the upper plaza beside the concert hall.

The arc and tower positions come from the campus plan. Storey setbacks, the
back elevation and dimensions hidden in the plaza photograph are illustrative.
"""

from itertools import pairwise
from math import cos, pi, sin, tau

import facade
from court import STEEL, panel

from . import portico
from .sports import LIGHT, Frame

BRICK, RETURN, CAP = "#b76b53", "#955642", "#cf8065"
FASCIA, ALUMINIUM, CILL = "#f8f4e9", "#c1cece", "#839498"
GLASS, SKY, SHADE = "#344955", "#547078", "#253943"
STONE = "#737878"

# Radial projection from the plan arc, then base / sill / lintel / parapet.
STOREYS = (
    (12.6, 0, 4.28, 6.95, 8.36),
    (10.34, 8.36, 8.94, 10.94, 12.46),
    (7.66, 12.46, 12.98, 14.98, 17.2),
)
STAIRS = (3.84, 4.98, 16.16, 17.3)
ENTRANCE = (9.18, 12.22)

# Hand-drawn paths in the same 16-unit square as facade.strokes.
SIGN = {
    "科": ("51 03", "06 65", "32 3F", "36 29 0C", "37 59", "81 A3", "76 98", "D0 DF", "6C FA"),
    "技": ("14 64", "40 4E 2D", "0A 78", "74 F3", "B0 B7", "77 E7 CB 9E 6F", "88 BB FE"),
    "艺": ("03 F3", "41 56", "B1 A6", "28 C7 4C 3D 4E DE FD FB"),
    "术": ("15 F4", "80 8F", "75 59 1D", "95 BA FD", "B1 E3"),
    "馆": (
        "20 13 05",
        "24 64 55",
        "27 2E 5B",
        "A0 C2",
        "73 65",
        "73 F3 E5",
        "86 8F",
        "86 D6 D9 89",
        "8B EB EE 8E",
    ),
}


def site(i, y=0, offset=0):
    angle = -0.029 + 0.023 * i
    return 328 + (244 + offset) * sin(angle), y, 155 + (244 + offset) * cos(angle)


def academy_backdrop(m, x, z, detail):
    """The square west tower and ribbed silver cap seen over the pavilion."""
    m.box(x, 8.55, z, 9.35, 17.1, 9.35, "#be7045", 0.04)
    m.box(x, 17.21, z, 9.8, 0.57, 9.8, "#d9cfba", 0.04)
    for i in range(4):
        wall = Frame(m, x, z, 0.04 + i * pi / 2)
        panel(wall, 0, 15.21, 4.72, 0.69, 3.56, LIGHT)
        for sign in (-1, 1):
            u = 2.42 * sign
            panel(wall, u, 8.2, 4.72, 1.29, 14.49, "#573734")
            panel(wall, u, 8.2, 4.75, 1.05, 14.35, "#54707a")
            if detail:
                panel(wall, u, 8.2, 4.78, 0.076, 14.37, STEEL)
                for j in range(5):
                    panel(wall, u, 1.34 + 3.28 * j, 4.79, 1.18, 0.22, LIGHT)
                    panel(wall, u, 2.08 + 3.28 * j, 4.8, 1.12, 0.07, STEEL)
    n, levels = (36, 12) if detail else (12, 5)

    def pt(a, h, r=4.27):
        elevation = -0.58 + (pi / 2 + 0.58) * h / levels
        radius = r * cos(elevation)
        return x + radius * cos(a), 19.79 + r * sin(elevation), z + radius * sin(a)

    for i in range(n):
        a, b = i * tau / n, (i + 1) * tau / n
        color = ("#b5b7b4", "#bfc2c0", "#abafae", "#c6c8c4")[i % 4]
        for j in range(levels - 1):
            m.quad(pt(a, j), pt(b, j), pt(b, j + 1), pt(a, j + 1), color)
            if detail:
                m.quad(
                    pt(a, j, 4.31),
                    pt(a + 0.012, j, 4.31),
                    pt(a + 0.012, j + 1, 4.31),
                    pt(a, j + 1, 4.31),
                    STEEL,
                )
        m.tri(pt(a, levels - 1), pt(b, levels - 1), pt(0, levels), color)


def dome(m, x, z, base, r, detail):
    """Low flared curb and silver panels, with a cool reflected horizon."""
    n, levels = (48, 10) if detail else (16, 4)

    def point(i, radius, h):
        a = tau * i / n
        return x + radius * cos(a), base + h, z + radius * sin(a)

    curb = [(r + 1.34, 0), (r + 1.34, 0.22), (r + 0.34, 0.65), (r, 0.65)]
    for (u, y), (v, h), color in zip(curb, curb[1:], ("#69777d", "#a1b0b7", "#dee2e1")):
        for i in range(n):
            m.quad(point(i, u, y), point(i, v, h), point(i + 1, v, h), point(i + 1, u, y), color)

    if detail:
        # Dark ventilation slots below the two differently sized shells.
        for i in range(0, n, 2):
            m.quad(
                point(i, r + 1.37, 0.04),
                point(i + 1, r + 1.37, 0.04),
                point(i + 1, r + 1.37, 0.17),
                point(i, r + 1.37, 0.17),
                "#405365",
            )

    def skin(i, j, lift=0):
        a = pi * j / (2 * levels)
        return point(i, (r + lift) * cos(a), 0.65 + (0.86 * r + lift) * sin(a))

    tints = (
        ("#a3b5c1", "#acbdc7"),
        ("#b9c6cd", "#c2cdd2"),
        ("#cdd6da", "#d4dce0"),
        ("#e3e6e5", "#dce1e4"),
    )
    for i in range(n):
        for j in range(levels):
            color = tints[j * 4 // levels][i % 2]
            if j == levels - 1:
                m.tri(skin(i, j), skin(0, levels), skin(i + 1, j), color)
                continue
            m.quad(skin(i, j), skin(i, j + 1), skin(i + 1, j + 1), skin(i + 1, j), color)
            if detail:
                m.quad(
                    skin(i, j, 0.04),
                    skin(i, j + 1, 0.04),
                    skin(i + 0.06, j + 1, 0.04),
                    skin(i + 0.06, j, 0.04),
                    "#839cae",
                )
                if j < levels - 2:
                    m.quad(
                        skin(i, j, 0.021),
                        skin(i, j + 0.057, 0.026),
                        skin(i + 1, j + 0.057, 0.026),
                        skin(i + 1, j, 0.021),
                        "#738598",
                    )


def windows(f, x, y, z, w, h, panes):
    """Dark sashes split by an aluminium grid and a lighter row of transoms."""
    f.face(x, y, z, w, h, GLASS)
    if f.detail:
        for k in range(1, panes, 4):
            f.face(
                x + w * ((k + 0.5) / panes - 0.5),
                y - 0.14 * h,
                z + 0.017,
                w / panes,
                h * 0.72,
                "#435b66" if k % 8 == 1 else "#3d5460",
            )
        f.face(x, y + 0.36 * h, z + 0.021, w, h * 0.28, SKY)
        f.face(x, y + 0.49 * h, z + 0.04, w, 0.14, SHADE)
        f.face(x, y - 0.25 * h, z + 0.04, w, 0.054, ALUMINIUM)
        f.face(x, y - 0.5 * h, z + 0.055, w, 0.12, CILL)
    f.face(x, y + 0.22 * h, z + 0.05, w, 0.087 if f.detail else 0.14, FASCIA)
    for i in range(panes + 1):
        if not f.detail and i % 2:
            continue
        u = x + (i / panes - 0.5) * w
        major = i % 4 == 0
        f.face(u, y, z + 0.074, 0.14 if major else 0.069, h, FASCIA if major else ALUMINIUM)


def entrance_steps(f):
    # Six shallow stone risers flanked by hedges on sloping beds.
    for i in range(6):
        h = 0.96 - i * 0.16
        d = 1.43 + i * 0.39
        run = 0.39 if i else d
        f.tile(0, 2.8 + h, 9.58 + d - run / 2, 9.76, run, "#b9afa5")
        f.face(0, 2.8 + h - 0.08, 9.58 + d, 9.76, 0.16, "#92877c")
        if f.detail:
            f.tile(0, 2.81 + h, 9.58 + d - 0.044, 9.76, 0.088, "#ded6c9")
    for sign in (-1, 1):
        for j, (x, w, h, color) in enumerate(
            (
                (7.04, 4.32, 0.2, "#a69e8f"),
                (7.45, 3.31, 0.33, "#567139"),
            )
        ):
            l, r = sign * (x - w / 2), sign * (x + w / 2)
            b, d = 9.64, 13.49 - j * 0.14
            y, low = 3.76 + h, 2.8 + h
            f.quad((l, y, b), (l, low, d), (r, low, d), (r, y, b), color)
            f.face(sign * x, 2.8 + h / 2, d, w, h, color)
            for u in (l, r):
                f.quad((u, 2.8, b), (u, y, b), (u, low, d), (u, 2.8, d), color)


def portal_windows(f, y):
    """A six-bay centre flanked by two pairs. Some lower sashes tilt outwards."""
    for x, w, n in ((-5.83, 2.1, 2), (0, 8.55, 6), (5.83, 2.1, 2)):
        f.face(x, y, 9.65, w, 2.42, SHADE)
        f.beam(x, y + 1.46, 9.6, w + 0.06, 0.5, 0.17, FASCIA)
        f.face(x, y + 0.88, 9.68, w, 0.59, "#91abb5")
        for i in range(n + 1):
            f.face(x + w * (i / n - 0.5), y, 9.72, 0.069, 2.42, ALUMINIUM)
        if not f.detail:
            continue
        for j in (-1, 0, 1):
            f.face(x, y + j * 0.6, 9.71, w, 0.069, ALUMINIUM)
        for i in range(n):
            if x == 0 and i in (2, 3):
                continue
            u = x + w * ((i + 0.5) / n - 0.5)
            f.face(u, y - 0.6, 9.74, 0.058, 1.2, ALUMINIUM)
            for j in (0, 1):
                if y < 12 or (i + j) % 3 == 0:
                    continue
                a, b = u - w / n * 0.46, u + w / n * 0.46
                top = y - 0.6 * j
                f.quad((a, top, 9.75), (b, top, 9.75), (b, top - 0.5, 9.98), (a, top - 0.5, 9.98), "#aac0c4")
                for l, r in ((a + 0.05, u - 0.03), (u + 0.03, b - 0.05)):
                    f.quad(
                        (l, top - 0.04, 9.8),
                        (r, top - 0.04, 9.8),
                        (r, top - 0.44, 9.99),
                        (l, top - 0.44, 9.99),
                        "#435765",
                    )


def garden_stones(f):
    """Two dark craggy silhouettes on pale plinths beside the stairs."""
    for side in (-1, 1):
        base = f.at(7.67 * side, 14.14)
        base.box(0, 2.99, 0, 2.13, 0.38, 1.62, "#ded3bd")
        for x, y, z, w, h in (
            (0, 3.61, 0, 1.02, 1.15),
            (-0.48, 4.13, 0, 0.47, 1.08),
            (0.43, 4.26, 0.12, 0.43, 0.94),
            (0, 4.77, 0.02, 0.59, 0.82),
            (-0.32, 5.08, 0, 0.28, 0.57),
            (0.67, 3.64, 0.27, 0.36, 0.69),
        ):
            base.m.crown(*base.p(x * side, y, z), w, h, "#444449", 4, y)


def portal(f):
    f.box(0, 9.05, -0.8, 18.4, 18.1, 20.8, BRICK)
    f.box(0, 18.27, -0.8, 18.46, 0.44, 20.86, "#c1c1b9")
    f.box(0, 18.6, -0.8, 18.55, 0.18, 20.87, "#b4b7b4")
    if f.detail:
        # Thin mortar courses on the brick piers and across the sign band.
        for j in range(94):
            y = 3.52 + 0.154 * j
            if y > 15.8 or 11.52 < y < 12.78:
                f.face(0, y, 9.627, 18.36, 0.023, "#a65e47")
            else:
                for side in (-1, 1):
                    f.face(side * 8.07, y, 9.627, 2.21, 0.023, "#a65e47")
    for i, letter in enumerate("科技艺术馆"):
        glyph = [[(int(x, 16), int(y, 16), 1.08) for x, y in path.split()] for path in SIGN[letter]]
        facade.strokes(f, glyph, (i - 2) * 1.68, 16.99, 9.716, 1.28, 1.42, "#ffdf82", "#623927")

    for y in (9.75, 14.05):
        portal_windows(f, y)
    f.face(0, 5.49, 9.64, 14.02, 3.52, SHADE)
    windows(f, 0, 5.5, 9.66, 13.2, 3.48, 12)
    for i in (-1, 1):
        x = i * 2.4
        f.face(x, 4.96, 9.79, 2.27, 2.4, "#25444b")
        for u in (-1.13, 0, 1.13):
            f.face(x + u, 4.96, 9.83, 0.082, 2.4, ALUMINIUM)
        if f.detail:
            for sign in (-1, 1):
                f.face(x + sign * 0.19, 4.91, 9.91, 0.054, 0.61, FASCIA)
    f.face(0, 6.16, 9.85, 7.24, 0.104, ALUMINIUM)
    f.face(0, 5.01, 9.96, 3.82, 2.48, "#16242c")
    if f.detail:
        for side in (-1, 1):
            f.face(1.94 * side, 5.01, 10, 0.089, 2.51, STEEL)
            f.face(0.17 * side, 4.93, 10, 0.063, 0.58, ALUMINIUM)
    portico.build(f)
    if f.detail:
        garden_stones(f)
    entrance_steps(f)
    back = f.at(0, 0, pi)
    for y in (5.5, 9.75, 14.05):
        windows(back, 0, y, 11.24, 13.4, 2.6, 12)


def hedge(f, width, z):
    """Stone curb with a low clipped hedge along the base of the glazing."""
    f.face(0, 2.91, z + 1.16, width, 0.22, "#b8b2a3")
    f.tile(0, 3.02, z + 0.58, width, 1.16, "#cec5b0")
    f.face(0, 3.24, z + 0.98, width, 0.5, "#4c712f")
    f.tile(0, 3.49, z + 0.49, width, 0.98, "#84a747")
    for x in (-width / 2, width / 2):
        f.quad((x, 2.8, z), (x, 2.8, z + 1.1), (x, 3.49, z + 1.1), (x, 3.49, z), "#638731")
    if f.detail:
        for i in range(8):
            f.tile(
                (i - 3.5) * width / 8,
                3.5 + 0.04 * (i % 2),
                z + 0.49,
                width / 8 - 0.03,
                0.91,
                ("#81a440", "#88a54b", "#73943d")[i % 3],
            )


def wing(m, detail, a, b, stair):
    """One chord per window bank. Vary chord length with radius so the
    setbacks meet the adjoining banks without overlapping at the corners.
    """
    half = 0.023 * (b - a) / 2
    yaw = 0.029 - 0.023 * (a + b) / 2
    f = facade.Frame(m, detail, 328, 155, yaw)

    def span(offset):
        radius = 244 + offset
        return 2 * radius * sin(half), radius * cos(half)

    w, z = span(-8)
    back = f.at(0, z, pi)
    back.face(0, 8.6, 0, w, 17.2, RETURN)
    for y in (5.28, 9.8, 14.04):
        back.face(0, y, 0.06, w - 0.73, 2.56, GLASS)
        if detail:
            back.face(0, y + 1.48, 0.081, w, 0.44, FASCIA)
            back.face(0, y + 0.53, 0.08, w - 0.73, 0.073, ALUMINIUM)
            for i in range(-3, 4):
                back.face(i * (w - 0.73) / 8, y, 0.1, 0.097, 2.56, ALUMINIUM)

    # In the photograph the lowest band is the deepest, with white heads,
    # brick spandrels and occasional much narrower, recessed stair bays.
    prev_w, prev_z = w, z
    top = 17.2
    for j, (depth, low, sill, head, high) in enumerate(STOREYS):
        w, z = span(7.48 if stair else depth)
        tone = FASCIA if stair else BRICK
        f.face(0, (low + high) / 2, z, w, high - low, tone)
        if not j:
            f.face(0, 2.02, z + 0.028, w, 2.84, STONE)
            if not stair:
                hedge(f, w, z)
        elif not stair:
            f.quad(
                (-prev_w / 2, low, prev_z),
                (prev_w / 2, low, prev_z),
                (w / 2, low, z),
                (-w / 2, low, z),
                "#a99c8e",
            )
        prev_w, prev_z = w, z
        if not stair:
            if detail:
                if j < 2:
                    # Dark balustrades stand just behind the edge of each terrace.
                    for dy in (0.21, 0.76):
                        f.face(0, high + dy, z - 0.16, w, 0.068, SHADE)
                    for i in range(13):
                        f.box((w - 0.08) * (i / 12 - 0.5), high + 0.4, z - 0.16, 0.06, 0.8, 0.067, GLASS)
                    for u in (a, b):
                        if u in (*STAIRS, *ENTRANCE, 0, 25):
                            for dy in (0.21, 0.76):
                                m.quad(
                                    site(u, high + dy, depth - 0.16),
                                    site(u, high + dy, STOREYS[j + 1][0]),
                                    site(u, high + dy + 0.068, STOREYS[j + 1][0]),
                                    site(u, high + dy + 0.068, depth - 0.16),
                                    SHADE,
                                )
                f.face(0, high - 0.064, z + 0.036, w, 0.12, CAP)
                f.face(0, head - 0.072, z + 0.155, w - 0.56, 0.14, SHADE)
                f.beam(0, head + 0.31, z, w, 0.62, 0.23, FASCIA)
            else:
                f.face(0, head + 0.31, z + 0.062, w, 0.62, FASCIA)
            for sign in (-1, 1):
                f.face(sign * (w / 2 - 0.14), (sill + head) / 2, z + 0.13, 0.28, head - sill, FASCIA)
        margin = 0.34 if stair else 0.57
        panes = 6 if stair else 10
        windows(f, 0, (head + sill) / 2, z + 0.036, w - margin, head - sill, panes)
        if not j and detail:
            # Narrow security bars in front of the first-floor windows.
            for k in range(1, 3 * panes):
                if k % 3:
                    x = (w - margin) * (k / (3 * panes) - 0.5)
                    f.face(x, (head + sill) / 2, z + 0.157, 0.038, head - sill, "#95a5a2")
        for u in (a, b):
            if not stair and (u in STAIRS or u in ENTRANCE):
                m.quad(
                    site(u, low, 7.48),
                    site(u, low, depth),
                    site(u, high, depth),
                    site(u, high, 7.48),
                    RETURN,
                )
    rear, rear_z = span(-8)
    f.quad((-w / 2, top, z), (w / 2, top, z), (rear / 2, top, rear_z), (-rear / 2, top, rear_z), "#d2ccc1")
    if detail:
        for off in (-7.54, 7.04):
            width, depth = span(off)
            f.tile(0, top + 0.05, depth, width, 0.31, ALUMINIUM)
        f.tile(0, top + 0.024, 244 * cos(half), 0.077, 14.93, "#b2b0a9")


def science_arts(m, detail):
    west = (0, 1.92, *STAIRS[:2], 7.08, ENTRANCE[0])
    east = (ENTRANCE[1], 14.19, *STAIRS[2:], 19.22, 21.14, 23.07, 25)
    for run in (west, east):
        for a, b in pairwise(run):
            wing(m, detail, a, b, a in STAIRS and b in STAIRS)

    for i in (0, 25):
        x, _, z = site(i)
        end = Frame(m, x, z, 0.029 - 0.023 * i + pi / 2)
        for depth, low, _, _, high in STOREYS:
            panel(end, (depth - 8) / 2, (low + high) / 2, 0, depth + 8, high - low, BRICK)
        if detail:
            for j in (1, 3.4, 5.8):
                panel(end, j, 9.59, 0.05 if i == 0 else -0.05, 1.33, 11.98, GLASS)
                for y in (7.1, 11.31, 15.1):
                    panel(end, j, y, 0.09 if i == 0 else -0.09, 1.36, 0.14, STEEL)
    x, _, z = site(-0.5)
    academy_backdrop(m, x, z, detail)
    m.box(*site(24.4, 9.34, -5.86), 7.35, 18.58, 6.8, BRICK, -0.53)
    m.box(*site(24.4, 18.83, -5.86), 7.66, 0.41, 7.1, LIGHT, -0.53)
    for i in (24, 24.4, 24.8):
        m.box(*site(i, 10, -9.27), 0.79, 15, 0.23, GLASS, -0.53)
    x, _, z = site(10.7)
    portal(facade.Frame(m, detail, x, z, -0.2171))
    x, _, z = site(10.7, offset=2.1)
    dome(m, x, z, 18.69, 6.05, detail)
