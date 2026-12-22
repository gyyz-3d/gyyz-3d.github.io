"""Student dining halls, including the two street fronts by Mofan Gate."""

from itertools import pairwise
from math import cos, hypot, pi, sin, tau

from facade import BRICK, LETTERS, Frame, strokes
from mesh import ring

from .garden_gate import YUAN
from .landscape import CREAM, PAVING, grade, ground_point, patch

TRIM = "#f6f1e7"
RED = "#be2132"
ALLOY = "#cbd4d2"
SHADOW = "#343537"
GLASS = ("#204251", "#152e39", "#32758a", "#3c8889")

# Supplement the school's calligraphic title with 校 and 超.
XIAO = (
    ((0.4, 5.6, 0.6), (6.2, 4.4, 1.14)),
    ((3.7, 0.8, 1.3), (3.5, 15.2, 0.93)),
    ((3.4, 5.5, 1.06), (2, 8.3, 0.86), (0.2, 10.4, 0.21)),
    ((3.8, 6.2, 0.47), (5.5, 8.3, 1.15)),
    ((9.2, 0.2, 0.76), (10.9, 2.3, 1.4)),
    ((6.7, 4, 0.79), (10, 3.4, 0.87), (15.4, 3.1, 1.06)),
    ((8.5, 4.8, 1.14), (6, 7.9, 0.26)),
    ((11.8, 4.7, 0.4), (14.7, 7.3, 1.23)),
    ((12.2, 7, 1.24), (10.9, 10, 1.04), (8.6, 13, 0.76), (5.5, 15.4, 0.15)),
    ((7.5, 7.5, 0.52), (10.8, 11.9, 0.86), (14.9, 14.4, 1.29)),
)
CHAO = (
    ((1.6, 3.5, 0.65), (6.5, 2.8, 1.1)),
    ((4.2, 0.4, 1.14), (4, 6.7, 0.81)),
    ((0.7, 7, 0.63), (7, 5.8, 1.1)),
    ((4.6, 6.6, 1), (4.7, 12.6, 0.96)),
    ((4.8, 9.6, 0.7), (7, 9, 1.2)),
    ((2.4, 8.5, 1.09), (1.6, 12, 0.92), (0.1, 15.1, 0.21)),
    ((2, 11.4, 0.56), (6.8, 14, 1.1), (12.3, 14.6, 1.2), (15.7, 14.3, 0.49)),
    ((7.8, 2, 0.74), (14.4, 1.2, 1.16), (13.3, 6, 1.18), (11.9, 5.1, 0.31)),
    ((10.2, 1.9, 1), (9.4, 4.6, 0.87), (7.5, 6.8, 0.27)),
    ((8.2, 7.9, 1.1), (8.5, 12, 0.97)),
    ((8.6, 8, 0.73), (14.1, 7.5, 1.22), (13.7, 11.5, 0.87)),
    ((8.7, 11.7, 0.73), (13.8, 11.4, 0.97)),
)
SHOP_TITLE = LETTERS[0], LETTERS[1], LETTERS[4], LETTERS[5], XIAO, YUAN, CHAO, LETTERS[2]

# Upright block letters, y down, in a 16-unit square.
PRINT = {
    "第": (
        "3,1 1,4",
        "2,2 7,2",
        "4,2 5,4",
        "10,1 8,4",
        "9,2 15,2",
        "12,2 13,4",
        "2,5 13,5 13,8 3,8 2,11 14,11 13,14 11,14",
        "8,5 8,15",
        "8,11 2,15",
    ),
    "二": ("2,4 14,4", "1,12 15,12"),
    "三": ("2,2 14,2", "3,8 13,8", "1,14 15,14"),
    "食": (
        "1,6 8,1 15,6",
        "8,4 8,6",
        "4,6 12,6 12,10 4,10",
        "4,8 12,8",
        "4,6 4,15 8,13",
        "8,10 11,13 15,15",
        "14,10 11,13",
    ),
    "堂": (
        "8,1 8,4",
        "3,1 5,4",
        "13,1 11,4",
        "1,7 1,4 15,4 15,7",
        "5,6 11,6 11,9 5,9 5,6",
        "8,9 8,15",
        "3,12 13,12",
        "1,15 15,15",
    ),
    "超": (
        "2,3 7,3",
        "5,1 5,6",
        "1,6 7,6",
        "5,6 5,13",
        "5,9 7,9",
        "2,8 2,12 1,15",
        "2,11 6,14 15,14",
        "9,2 15,2 14,6 13,6",
        "11,2 10,5 8,7",
        "9,8 15,8 15,12 9,12 9,8",
    ),
    "市": ("7,1 9,4", "1,4 15,4", "3,13 3,7 13,7 13,13 12,13", "8,4 8,15"),
    "入": ("5,1 8,4 11,11 15,15", "8,5 5,11 1,15"),
    "口": ("2,2 14,2 14,14 2,14 2,2",),
}


def lettering(f, text, x, y, z, size, color, vertical=False):
    for i, char in enumerate(text):
        delta = (i - (len(text) - 1) / 2) * size * 1.13
        u, v = (x, y - delta) if vertical else (x + delta, y)
        for path in PRINT[char]:
            points = [tuple(map(int, pair.split(","))) for pair in path.split()]
            for (a, b), (c, d) in pairwise(points):
                scale = 0.78 / hypot(c - a, d - b)
                dx, dy = (c - a) * scale, (d - b) * scale
                f.quad(
                    *(
                        (u + (s - 8) * size / 16, v + (8 - t) * size / 16, z)
                        for s, t in (
                            (a - dx - dy, b - dy + dx),
                            (c + dx - dy, d + dy + dx),
                            (c + dx + dy, d + dy - dx),
                            (a - dx + dy, b - dy - dx),
                        )
                    ),
                    color,
                )


def dining_sign(door, title):
    """Red enamel sign with inset white panel and a simplified crest."""
    door.box(0, 0, 0, 3.13, 1.02, 0.08, RED)
    door.face(0, 0, 0.06, 2.98, 0.88, TRIM)
    if not door.detail:
        return
    door.face(0, -0.39, 0.075, 1.96, 0.14, RED)
    for i in range(16):
        a, b = i * tau / 16, (i + 1) * tau / 16
        door.tri(
            (-1.19, 0, 0.08),
            (-1.19 + 0.22 * cos(a), 0.22 * sin(a), 0.08),
            (-1.19 + 0.22 * cos(b), 0.22 * sin(b), 0.08),
            RED,
        )
    door.face(-1.19, 0.04, 0.10, 0.15, 0.016, TRIM)
    for i in range(12):
        a, b = i * tau / 12, (i + 1) * tau / 12
        door.quad(
            *(
                (-1.19 + r * cos(t), 0.04 + r * sin(t), 0.10)
                for t, r in ((a, 0.09), (b, 0.09), (b, 0.074), (a, 0.074))
            ),
            TRIM,
        )
    for side in (-1, 1):
        door.tri(
            (-1.19 + side * 0.18, -0.07, 0.10), (-1.19 + side * 0.14, -0.14, 0.10), (-1.19, -0.22, 0.10), TRIM
        )
    lettering(door, title, 0.225, 0.03, 0.10, 0.54, RED)


def dining_door(door, side):
    metal = "#e0e3dc"
    door.face(0, 5.93, 0.05, 3.92, 3.46, metal)
    door.face(0, 5.93, 0.08, 3.74, 3.46, "#183439")
    door.beam(0, 7.89, 0, 5.56, 0.18, 1.38, metal)
    if side > 0:
        dining_sign(door.at(0, 0.20, lift=6.97), "第二食堂")
    if not door.detail:
        return
    door.face(0, 7, 0.11, 3.74, 1.17, "#487372")
    door.face(0, 6.41, 0.14, 3.74, 0.08, metal)
    for dx in (-0.94, 0, 0.94):
        door.face(dx, 7, 0.14, 0.063, 1.17, metal)
    for dx in (-2.5, -1.25, 0, 1.25, 2.5):
        door.tile(dx, 7.79, 0.69, 0.06, 1.38, "#775c46")
    # Pairs of folding glass leaves, splayed away from the clear opening.
    for sign in (-1, 1):
        for hinge, angle in ((1.86, 1.39), (0.94, 1.5)):
            leaf = door.at(hinge * sign, 0.13, sign * angle)
            leaf.face(0.46 * sign, 5.30, 0, 0.92, 2.20, metal)
            leaf.face(0.46 * sign, 5.30, 0.025, 0.82, 2.08, "#46686b")
            leaf.face(0.46 * sign, 5.30, -0.025, 0.82, 2.08, "#446366")
            for z in (-0.05, 0.05):
                leaf.face(0.85 * sign, 5.25, z, 0.1, 0.31, "#b8bab8")
        door.face(2.29 * sign, 5.77, 0.04, 0.46, 0.65, "#f7eed9")
        door.tile(0.74 * sign, 7.78, 1.12, 0.44, 0.17, "#fffde2")
    for i in range(3):
        x = side * (2.77 + i * 0.62)
        door.box(x, 4.4, 0.39, 0.45, 0.4, 0.45, metal)
        door.m.crown(*door.p(x, 4.76 + i * 0.1, 0.39), 0.31, 0.71 + i * 0.2, "#58713a", 5)


def handrail(f, side, rise, start, run, steps):
    """Set the posts on actual treads and follow their centres up the flight."""
    x = 2.68 * side
    for i in (0, 4, 8, 12, 16, 20, steps - 1):
        z = start - run * (i + 0.5) / steps
        y = rise * (i + 1) / steps
        f.m.cyl(*f.p(x, y + 0.45, z), 0.034, 0.92, ALLOY, 6)
        f.m.cyl(*f.p(x, y + 0.036, z), 0.076, 0.073, "#797e7a", 8)
    for h in (0.48, 0.92):
        ends = []
        for i in (0, steps - 1):
            y = rise * (i + 1) / steps + h
            z = start - run * (i + 0.5) / steps
            ends.append(
                [f.p(x + 0.043 * cos(a * tau / 8), y + 0.043 * sin(a * tau / 8), z) for a in range(8)]
            )
        f.m.band(*ends, ALLOY)
        for end in ends:
            for i in range(2, 8):
                f.m.tri(end[0], end[i - 1], end[i], "#858a85")


def dining_stair(f):
    """Broad central stair, two narrow flights and three pairs of clipped hedges."""
    stone, riser, trim = "#c9c8bf", "#a09e97", "#e6e4db"
    rise, start, run, steps = 4.2, 19.9, 9.6, 24
    width = (3 * cos(1.53) + 53 * sin(1.53) - 41) / 2
    for i in range(steps):
        z = start - run * i / steps
        y = rise * (i + 1) / steps
        f.face(0, y - rise / steps / 2, z, 2 * width, rise / steps, riser)
        f.tile(0, y, z - run / steps / 2, 2 * width, run / steps, stone)
        if f.detail:
            f.face(0, y - 0.02, z + 0.022, 2 * width, 0.035, "#6e6e69")
            f.tile(0, y + 0.019, z - 0.08, 2 * width - 0.22, 0.073, "#f9dfa3")
            for strip in (0.16, 0.21):
                f.tile(0, y + 0.011, z - strip, 5.44, 0.022, "#918d85")
            for j in range(-2, 3):
                f.tile(j * 1.3 + 0.24 * (-1) ** i, y + 0.007, z - 0.2, 0.018, 0.39, "#8e8a82")
                f.face(
                    j * 1.3 + 0.24 * (-1) ** i,
                    y - 0.105,
                    z + 0.021,
                    0.024,
                    0.13,
                    "#777775",
                )
    f.box(0, 2.05, 5.15, 12.1, 4.3, 10.3, stone)
    if f.detail:
        for i in range(-5, 6):
            f.tile(i * 1.08, 4.21, 6.35, 0.019, 7.87, "#a7a196")
        for i in range(7):
            f.tile(0, 4.21, 2.7 + i * 1.08, 12, 0.019, "#a7a196")

    for side in (-1, 1):
        if f.detail:
            handrail(f, side, rise, start, run, steps)
        for i in range(3):
            # Interruptions in the planted strips open onto the side stairs.
            lo, hi = i / 3, (i + 0.82) / 3
            for w, bottom, top, color in (
                (0.6, -0.04, 0.33, "#d1d0c6"),
                (0.52, 0.33, 0.68, ("#779039", "#687f35", "#7f953c")[i]),
            ):
                ends = [
                    [
                        f.p(3.47 * side + dx, rise * t + dy, start - run * t)
                        for dx, dy in ((-w, top), (w, top), (w, bottom), (-w, bottom))
                    ]
                    for t in (lo, hi)
                ]
                # The base and the underside of the hedge are buried.
                low, high = ends
                for j in (-1, 0, 1):
                    f.m.quad(low[j], high[j], high[j + 1], low[j + 1], color)
                for end in ends:
                    f.m.quad(*end, color)
            if f.detail:
                for j in range(4):
                    t = lo + (hi - lo) * (j + 0.5) / 4
                    f.m.crown(
                        *f.p(3.47 * side, rise * t + 0.58, start - run * t),
                        0.56,
                        0.56,
                        ("#809842", "#748d3c")[j % 2],
                        5,
                    )
        f.quad(
            (width * side, 0, start),
            (width * side, 0, start - run),
            (width * side, rise, start - run),
            (width * side, rise / steps, start),
            riser,
        )
        door = f.at(side * width, 5.96, side * tau / 4)
        dining_door(door, side)
        # The rear half of the same wall extends past the platform.
        door.face(-14.5 * side, 6.23, 0.10, 15, 2.23, "#327271")
        if f.detail:
            for j in range(8):
                door.face(-(8.2 + j * 1.8) * side, 6.23, 0.15, 0.12, 2.23, trim)
        # Turquoise windows, brick piers and a continuous sill along the stair.
        door.face(7.93 * side, 5.07, 0.08, 10.75, 0.17, trim)
        for j in range(4):
            u = (3.95 + 2.62 * j) * side
            door.face(u, 6.31, 0.06, 2.19, 2.29, "#246466")
            if f.detail:
                door.face(u, 6.65, 0.10, 2.19, 0.074, trim)
                door.face(u, 6.31, 0.10, 0.07, 2.29, trim)
                door.face(u + 0.64, 5.92, 0.10, 0.06, 1.49, trim)
        if f.detail:
            for j in range(16):
                door.face(7.96 * side, 1 + j * 0.253, 0.03, 10.46, 0.026, "#d17e5f")

    # Brick wall behind the landing, dark fascia, open slots in the high span.
    f.box(0, 3.9, 1.21, 12.1, 7.8, 2.42, BRICK)
    f.box(0, 7.65, 2.97, 12.12, 0.66, 1.17, "#4d4544")
    f.box(0, 8.83, 2.46, 12.12, 0.34, 0.49, BRICK)
    for i in range(-4, 5):
        if f.detail:
            f.box(i * 1.46, 8.32, 2.46, 0.21, 0.7, 0.41, BRICK)
        else:
            f.face(i * 1.46, 8.32, 2.61, 0.21, 0.7, BRICK)
    f.face(0, 5.37, 2.46, 1.82, 2.34, "#342d2e")
    for side in (-1, 1):
        f.face(3.47 * side, 5.94, 2.48, 4.59, 1.97, "#af3539")
        f.face(3.47 * side, 5.94, 2.51, 4.52, 1.67, "#f2e9d8")
        if f.detail:
            for j in range(3):
                x = 3.47 * side + (j - 1) * 1.45
                f.face(x, 6.52, 2.54, 1.18, 0.075, "#bc5946")
                for k in range(6):
                    f.face(x, 6.31 - 0.18 * k, 2.54, 1.26, 0.045, "#aca6a0")
            f.beam(3.47 * side, 4.57, 2.42, 3.9, 0.08, 0.46, "#443e37")
            for i in range(6):
                x = 3.47 * side + (i - 2.5) * 0.65
                f.face(x, 4.71, 2.77, 0.24, 0.21, "#c8936a")
                f.tri(
                    (x - 0.14, 4.93, 2.78),
                    (x + 0.14, 4.95, 2.78),
                    (x, 4.8, 2.78),
                    "#687838",
                )


def dining_bay(hall, side):
    """Brick returns and turquoise windows flanking the foot of the stair."""
    bay = hall.at(side * 18.22, -19.49, tau / 2)
    bay.box(0, 4.61, -1.12, 4.67, 9.41, 2.24, BRICK)
    for y in (2.37, 6.13):
        bay.face(0, y, 0.05, 2.13, 2.22, "#327271")
        bay.face(0, y + 1.13, 0.09, 2.4, 0.15, CREAM)
        if hall.detail:
            bay.face(0, y + 0.47, 0.09, 2.13, 0.075, CREAM)
            bay.face(0, y - 0.31, 0.09, 0.075, 1.55, CREAM)
    if hall.detail:
        bay.face(0, 8.81, 0.05, 0.22, 1.01, "#824332")

    # Small coloured kiosks against the brick returns, clear of all flights.
    tone = "#b95355" if side < 0 else "#3f79a1"
    booth = bay.at(0, 1.1)
    booth.box(0, 1.13, 0, 2.26, 2.34, 1.96, tone)
    booth.face(0, 1.68, 1, 2.04, 1.03, "#36595d")
    back = 0.21 if hall.detail else -1.0
    booth.quad((-1.24, 2.72, back), (1.24, 2.72, back), (1.24, 2.31, 1.35), (-1.24, 2.31, 1.35), CREAM)
    if hall.detail:
        booth.box(0, 2.5, -0.42, 2.43, 0.44, 1.26, tone)
        for u in (-1.17, 1.17):
            booth.tri((u, 2.72, 0.21), (u, 2.29, 0.21), (u, 2.31, 1.35), tone)
        booth.box(0, 2.26, 1.33, 2.51, 0.14, 0.1, tone)
        booth.box(0, 1.15, 1.05, 2.26, 0.085, 0.29, tone)
        for sign in (-1, 1):
            window = booth.at(1.16 * sign, 0, -sign * tau / 4)
            window.face(0, 1.68, 0, 1.72, 1.03, "#36595d")
            booth.face(0.52 * sign, 1.68, 1.03, 0.045, 1.03, CREAM)
    entry = hall.at(0, -18.3, tau / 2)
    entry.face(0, 1.7, 0, 5.3, 3.4, GLASS)
    if hall.detail:
        for i in range(-3, 4):
            entry.face(i * 0.87, 1.7, 0.045, 0.098, 3.4, CREAM)
        entry.face(0, 2.68, 0.045, 5.3, 0.12, CREAM)
        for sign in (-1, 1):
            entry.box(sign * 4.06, 1.82, 1.82, 0.23, 3.76, 0.25, CREAM)


def window(f, x, y, w):
    """Repeated pairs of turquoise transoms over a deeper, divided lower sash."""
    f.face(x, y, 0.055, w, 2.28, GLASS)
    if not f.detail:
        f.face(x, y - 1.2, 0.09, w + 0.16, 0.14, TRIM)
        return
    f.face(x, y, 0.025, w + 0.095, 2.39, "#4e3328")
    f.beam(x, y + 1.21, 0, w + 0.2, 0.16, 0.26, TRIM)
    f.shade(x, y + 1.13, 0.08, w, 0.15, "#25515c")
    f.beam(x, y - 1.2, 0, w + 0.18, 0.14, 0.32, TRIM)
    f.face(x, y + 0.55, 0.10, w, 0.068, ALLOY)
    panes = 4 if w > 3 else 2
    for i in range(panes):
        u = x + w * ((i + 0.5) / panes - 0.5)
        if i == panes - 1:
            f.face(u, y - 0.3, 0.07, w / panes, 1.68, ("#384448", "#313a42", "#5c6c76", "#4e6874"))
        if i % 2:
            f.face(u - 0.5 * w / panes, y - 0.3, 0.10, 0.055, 1.68, ALLOY)
    for i in (-1, 0, 1):
        f.box(x + i * w / 2, y, 0.086, 0.07, 2.3, 0.106, ALLOY)


def stone_foot(f, x, w, z):
    f.face(x, 0.42, z, w, 0.84, "#52606b")
    if not f.detail:
        return
    for i in range(3):
        f.face(x, i * 0.28 + 0.15, z + 0.016, w, 0.245, ("#6c7880", "#839099", "#859094", "#72808d"))
        for j in range(round(w / 0.53) - 1):
            u = x - w / 2 + (j + 0.75 + i % 2 * 0.5) * 0.53
            f.face(u, i * 0.28 + 0.15, z + 0.032, 0.023, 0.245, "#626d76")


def facade(f, *, end=False, shop=False, third=False, bay=0):
    """Long elevations and outward-facing returns, in street-facing coordinates."""
    count, span = (6, 4.8) if end else (5, 6)
    for i in range(count):
        x = (i - (count - 1) / 2) * span
        window(f, x, 6.33, span - 0.58)
        doorway = (third and i == 0) or (not end and i == 2)
        if not (shop or doorway):
            window(f, x, 2.38, span - 0.58)
            stone_foot(f, x, span - 0.12, 0.032)
    if not f.detail:
        return
    extent = 18 if end else 20.5
    for i in range(count + 1):
        x = (i - count / 2) * span
        width = 0.58 if i in (0, count // 2, count) else 0.38
        f.beam(x, 4.22, 0, width, 8.44, 0.34, "#c47354")
        stone_foot(f, x, width, 0.35)
        for j in range(6, 54):
            f.face(x, 0.155 * j, 0.363, width, 0.015, "#af614a")
    for y in (0.99, 3.78, 4.7):
        if shop and y < 4:
            continue
        for sign in (-1, 1):
            f.face(sign * (extent - 1.8), y, 0.05, 3.56, 0.055, "#dc865f")
    for side in (-1, 1):
        if side == bay or (third and side < 0):
            continue
        left = count * span / 2
        stone_foot(f, (extent + left) / 2 * side, extent - left, 0.032)
        for y in (2.38, 6.33):
            window(f, (extent - 2.3) * side, y, 1.87)
    f.shade(0, 8.33, 0.04, 2 * extent - 0.6, 0.55)


def third_entry(f):
    """Notched brick corner pier and recessed doors around the corner from the shop."""
    pier = f.at(-18.32, 0.51)
    pier.box(0, 4.15, -0.44, 4.41, 8.44, 0.88, BRICK)
    for sign in (-1, 1):
        pier.box(1.17 * sign, 8.88, -0.44, 2.06, 1.05, 0.88, BRICK)
    for y in (2.38, 6.33):
        window(pier, 0, y, 1.74)
    door = f.at(-12, 0)
    door.beam(0, 4.01, 0, 6.78, 0.26, 1.93, TRIM)
    door.face(0, 1.46, -2.28, 4.61, 2.93, "#283638")
    door.face(0, 2.62, 0.08, 4.65, 0.55, GLASS)
    door.box(0, 2.34, 0.095, 4.7, 0.081, 0.14, ALLOY)
    dining_sign(door.at(0, 0.15, lift=3.39), "第三食堂")
    if not f.detail:
        return
    stone_foot(pier, 0, 4.39, 0.03)
    for j in range(1, 60):
        for x in (-1.58, 1.58):
            pier.face(x, j * 0.155, 0.04, 1.22, 0.018, "#ad5d48")
    door.tile(0, 0.014, -1.14, 4.6, 2.34, "#857b70")
    for i in (-1, 0, 1):
        door.face(1.14 * i, 2.62, 0.12, 0.08, 0.61, ALLOY)
        door.tile(1.52 * i, 3.86, 1.21, 0.36, 0.36, "#fff7dc")
    for side in (-1, 1):
        # Pale side walls with a low blue seat rail, glimpsed through the open doors.
        inside = door.at(2.277 * side, -1.14, side * pi / 2)
        inside.face(0, 1.41, 0, 2.29, 2.85, "#baa995")
        inside.face(0, 1.14, 0.03, 2.27, 0.05, "#675343")
        inside.beam(0, 0.47, 0, 1.92, 0.12, 0.38, "#358899")
        door.box(side * 2.31, 1.44, 0.09, 0.13, 2.92, 0.15, ALLOY)
        door.face(side * 1.84, 1.18, 0.07, 0.83, 2.32, GLASS)
        door.box(side * 1.39, 1.16, 0.09, 0.09, 2.32, 0.13, ALLOY)
        leaf = door.at(side * 1.39, 0.095, -side * 1.30)
        leaf.face(-side * 0.64, 1.16, 0, 1.28, 2.28, "#4b6666")
        for y in (0.07, 0.98, 2.26):
            leaf.box(-side * 0.64, y, 0, 1.28, 0.08, 0.068, ALLOY)
        for x in (0.06, 1.23):
            leaf.box(-side * x, 1.16, 0, 0.089, 2.27, 0.076, ALLOY)
        leaf.box(-side * 1.13, 1.13, 0, 0.085, 0.37, 0.18, "#eee6d7")
        door.face(2.65 * side, 2.11, 0.055, 0.322, 0.52, TRIM)
        for j in range(4):
            door.face(2.65 * side, 2.23 - j * 0.089, 0.081, 0.25, 0.04, "#958a79")


def market_sign(f):
    """Golden timber fascia with vertical central staves and horizontal ends."""
    f.beam(0, 4.43, 0, 29.8, 1.42, 1.02, "#b88136")
    f.tile(0, 3.71, 0.51, 29.81, 1.03, TRIM)
    if not f.detail:
        return
    for y in (3.745, 5.11):
        f.box(0, y, 1.043, 29.8, 0.066, 0.098, "#734821")
    for i in range(-42, 43):
        f.face(i * 0.18, 4.43, 1.04, 0.158, 1.30, ("#ba863f", "#bc8841", "#e9b868", "#e8af59"))
    for side in (-1, 1):
        for j in range(8):
            f.face(
                11.27 * side,
                3.855 + j * 0.164,
                1.04,
                7.24,
                0.141,
                ("#b97c3a", "#c18747", "#edbd72", "#e4b462"),
            )
    for i, glyph in enumerate(SHOP_TITLE):
        x = (i - 3.5) * 1.64
        strokes(f, glyph, x, 4.44, 1.16, 0.91, 1.0, "#fffcec", "#49321f")
    for i in range(-4, 5):
        f.box(i * 3.36, 3.65, 0.77, 0.072, 0.18, 0.071, SHADOW)
        f.box(i * 3.36, 3.53, 0.77, 0.17, 0.135, 0.227, SHADOW)
        f.tile(i * 3.36, 3.45, 0.77, 0.14, 0.18, "#ffe8cd")


def street_flag(f):
    """Small red flags on angled poles under the fascia, as in the second photo."""
    f.m.band(ring(*f.p(0, 2.51, 0.31), 0.023, 5), ring(*f.p(0, 3.61, 1.46), 0.023, 5), TRIM)
    f.m.crown(*f.p(0, 3.61, 1.46), 0.041, 0.093, "#efbe6e")
    # Fold the fly toward the street. The hoist follows the pole.
    profiles = [(0, 0), (0.29, 0.032), (0.48, -0.031), (0.73, 0.056), (1, 0.012)]

    def point(u, v, fold=0):
        return -0.42 * v, 3.56 - 0.49 * u - 0.52 * v + fold, 1.41 - 0.51 * u + 0.49 * v + fold

    for ((a, sa), (b, sb)), color in zip(pairwise(profiles), ("#c31d28", "#d62e2e", "#a81528", "#de3230")):
        f.quad(point(a, 0), point(b, 0), point(b, 1, sb), point(a, 1, sa), color)
    for x, y, r in (
        (0.25, 0.17, 0.15),
        (0.10, 0.33, 0.05),
        (0.20, 0.4, 0.05),
        (0.35, 0.4, 0.05),
        (0.45, 0.33, 0.05),
    ):

        def tip(i, x=x, y=y, r=r):
            angle = i * tau / 10
            t = r if i % 2 == 0 else r * 0.4
            return point(x - t * cos(angle), y + t * sin(angle) * 2 / 3, 0.021)

        for j in range(0, 10, 2):
            f.quad(point(x, y, 0.021), tip(j - 1), tip(j), tip(j + 1), "#ffdc67")


def shop_glazing(f):
    """Two entrances with shaded interiors and a bank of teal display windows."""
    for i in range(6):
        bay = f.at((i - 2.5) * 4.8, 0)
        entrance = i in (1, 4)
        side = 1 if i == 4 else -1
        frosted = ("#89a5a4", "#9eb4b5", "#cad8d6", "#bacbc9")
        bay.face(0, 3.23, 0.04, 4.5, 0.99, "#263235")
        if entrance:
            bay.face(-side * 1.10, 1.58, 0.066, 2.21, 2.36, frosted)
            bay.face(1.1 * side, 3.23, 0.075, 2.19, 0.96, RED)
        else:
            bay.face(0, 1.58, 0.04, 4.5, 2.32, GLASS if i in (2, 3) else frosted)
        if not f.detail:
            continue
        for j in range(-2, 3):
            u = j * 1.1
            bay.box(u, 3.23, 0.107, 0.064, 1, 0.076, ALLOY)
            if not (entrance and j == side):
                bay.box(u, 1.58, 0.11, 0.068, 2.35, 0.08, ALLOY)
            if j < 2 and (not entrance or side * (j + 0.5) < 0):
                bay.face(u + 0.54, 3.33, 0.069, 0.43, 0.02, "#ddd7c4")
        for y in (2.73, 3.7):
            bay.box(0, y, 0.11, 4.43, 0.068, 0.08, TRIM)
        if entrance:
            # Shadowed return, floor strip, ceiling lights and shelves inside.
            shop = bay.at(1.1 * side, 0)
            shop.face(0, 1.57, -2.26, 2.25, 2.34, "#283333")
            shop.tile(0, 0.46, -1.15, 2.28, 2.4, "#777772")
            shop.tile(0, 2.72, -1.15, 2.28, 2.4, SHADOW)
            for k in (-1, 1):
                jamb = shop.at(1.1 * k, -1.15, k * pi / 2)
                jamb.face(0, 1.57, 0, 2.36, 2.31, "#3f4641")
                shop.tile(0, 2.7, -1.10 + k * 0.54, 1.34, 0.074, "#fffde9")
            for j in range(4):
                shop.beam(0, 0.72 + j * 0.35, -2.26, 1.81, 0.08, 0.44, "#7e7970")
                for k in range(7):
                    shop.box(
                        -0.75 + k * 0.25,
                        0.86 + j * 0.35,
                        -1.95,
                        0.18,
                        0.21,
                        0.16,
                        ("#955842", "#567981", "#bca45e", "#916e47")[(k + j) % 4],
                    )
            if side == 1:
                for u, text in ((-0.55, "超市"), (0.55, "入口")):
                    lettering(shop, text, u, 3.23, 0.126, 0.334, TRIM, vertical=True)
        else:
            bay.face(0, 1.86, 0.077, 4.44, 0.063, "#dfe0cd")
            if i in (2, 3):
                for x in (-0.97, 0.97):
                    bay.face(x, 1.68, 0.086, 1.57, 1.58, ("#318386", "#147982", "#286573", "#125464"))
                    bay.box(x, 0.59, 0.23, 1.75, 0.22, 0.32, "#bd9364")
                    for a in (-0.51, 0, 0.51):
                        bay.m.crown(*bay.p(x + a, 0.78, 0.24), 0.29, 0.31, "#6f9149", 5)
    if f.detail:
        for x in (-9.6, -4.8, 0, 4.8):
            street_flag(f.at(x, 0))


def shop_steps(f):
    """Three shallow granite steps to the glazed shopfront."""
    for i in range(3):
        depth, height = 2.76 - 0.38 * i, 0.15 * (i + 1)
        f.box(0, height / 2 - 0.02, depth / 2, 29.8, height + 0.04, depth, "#c5bbae")
        if f.detail:
            f.face(0, height - 0.037, depth + 0.014, 29.77, 0.063, "#e3dcce")
            for j in range(-10, 11):
                f.face(j * 1.38 + i % 2 * 0.29, height - 0.074, depth + 0.029, 0.018, 0.14, "#948e84")
    if not f.detail:
        return
    for j in range(-15, 16):
        f.tile(j * 0.92, 0.461, 1.08, 0.018, 1.82, "#9c9489")
    for i in range(-2, 3):
        cone = f.at(i * 2.42, 3.49)
        cone.box(0, 0.025, 0, 0.49, 0.05, 0.47, "#272a2a")
        last = ring(*cone.p(0, 0.05, 0), 0.19, 8)
        for j in range(6):
            current = ring(*cone.p(0, 0.15 + j * 0.1, 0), 0.17 - j * 0.023, 8)
            cone.m.band(last, current, ("#c9d932", "#272a2a")[j % 2])
            last = current
        cone.m.cyl(*cone.p(0, 0.67, 0), 0.056, 0.06, "#272a2a", 8)
    # Freestanding entrance arrow beside the right-hand door.
    board = f.at(6.42, 1.09, -0.25)
    board.box(0, 0.51, 0, 0.93, 0.12, 0.56, SHADOW)
    board.box(0, 1.17, 0, 0.825, 1.28, 0.09, SHADOW)
    board.face(0, 1.17, 0.067, 0.75, 1.21, RED)
    for i, text in enumerate(("超市", "入口")):
        lettering(board, text, 0, 1.53 - i * 0.31, 0.086, 0.25, TRIM)
    board.face(-0.051, 0.855, 0.09, 0.42, 0.089, TRIM)
    board.tri((0.09, 0.72, 0.09), (0.32, 0.855, 0.09), (0.09, 0.99, 0.09), TRIM)


def roof(hall):
    """Blue perimeter pitches, level service deck and capped ventilators."""
    hall.box(0, 8.39, 0, 43, 0.25, 38, TRIM)
    hall.box(0, 10.18, 0, 33.88, 0.4, 28.88, "#a2a5aa")
    for sign in (-1, 1):
        for a, b, yaw, radius in ((0, 18, 0, 21.5), (20.5, 0, -pi / 2, 19)):
            f = hall.at(sign * a, sign * b, yaw + (pi if sign < 0 else 0))

            def pt(x, t, radius=radius, lift=0):
                return x * (radius - 4.6 * t), 8.51 + 1.88 * t + lift, 1.0 - 4.6 * t

            f.quad(pt(-1, 0), pt(1, 0), pt(1, 1), pt(-1, 1), ("#465d76", "#526b88", "#7498b8", "#728ca6"))
            if not f.detail:
                continue
            f.box(0, 8.46, 1.01, 2 * radius, 0.125, 0.12, "#7d868d")
            f.box(0, 10.46, -3.6, 2 * radius - 9.2, 0.18, 0.15, "#d9d5c9")
            # Slender seams follow the tile courses, with mitred hip edges.
            for j in range(1, 12):
                y, z = pt(0, j / 12)[1:]
                f.face(0, y, z, 2 * pt(1, j / 12)[0], 0.062, "#4d6581")
            for j in range(-28, 29):
                u = j / 29

                f.quad(
                    pt(u, 0, lift=0.04),
                    pt(u + 0.004, 0, lift=0.04),
                    pt(u + 0.004, 1, lift=0.04),
                    pt(u, 1, lift=0.04),
                    "#7494ad",
                )
    if not hall.detail:
        return
    for k in (-1, 1):
        hood = hall.at(9 * k, 3.6)
        hood.box(0, 10.95, 0, 4.29, 1.18, 6.46, "#b9b7af")
        hood.box(0, 11.58, 0, 4.59, 0.14, 6.81, "#ddd8cc")
        for side in (-1, 1):
            grille = hood.at(side * 2.16, 0, -side * pi / 2)
            grille.face(0, 10.95, 0, 5.36, 0.75, SHADOW)
            for j in range(5):
                grille.face(0, 10.65 + j * 0.15, 0.05, 5.38, 0.067, ALLOY)
    for x in range(-12, 13, 4):
        hall.m.cyl(*hall.p(x, 10.67, -9.4), 0.72, 0.61, "#737e82", 12)
        hall.m.cyl(*hall.p(x, 10.99, -9.4), 0.81, 0.13, "#d2d5ce", 12)


def south_hall(hall):
    """Cut through the ground floor for both shop doors and the dining entrance."""
    street = hall.at(20.5, 0, -pi / 2)
    hall.box(0, 5.66, 0, 41, 5.48, 36, BRICK)
    hall.box(-5.41, 1.41, 0, 30.18, 3.02, 36, BRICK)
    hall.box(12, 1.41, 1.17, 4.64, 3.02, 33.66, BRICK)
    hall.box(16.21, 1.41, 0, 3.78, 3.02, 36, BRICK)
    for lo, hi in ((-18, -9.4), (-7.2, 7.2), (9.4, 18)):
        street.box((lo + hi) / 2, 1.41, -1.2, hi - lo, 3.02, 2.4, BRICK)
    facade(street, end=True, shop=True)
    market_sign(street)
    shop_glazing(street)
    shop_steps(street)
    third_entry(hall.at(0, -18, pi))


def flower_bank(m, detail, podium):
    """A low strip of red and pink planting beside the sloping approach."""
    n = 32 if detail else 10
    x, z = 109, 159.6

    def edge(i, inset, lift):
        a = i * tau / n
        return ground_point(x + (5.3 - inset) * cos(a), lift, z + (2.22 - inset) * sin(a))

    outer = [edge(i, 0, 0.17) for i in range(n)]
    m.band([edge(i, 0, 0.03) for i in range(n)], outer, "#bdb3a4")
    inner = [edge(i, 0.14, 0.17) for i in range(n)]
    m.band(outer, inner, "#e8dccc")
    for i in range(n):
        m.tri(inner[i - 1], inner[i], (x, podium + 0.14, z), ("#639049", "#639049", "#aed06b"))
    if detail:
        for i in range(94):
            a, b, c = edge(i * n / 94, 0.39, 0.32)
            m.crown(a, b, c, 0.256, 0.31, "#568243", 4, i)
            for j in range(3):
                color = ("#d92144", "#fd749e", "#ffedde", "#ed3051")[(i + j * j) % 4]
                m.crown(a + 0.13 * cos(j * 2), b + 0.12, c + 0.13 * sin(j * 2), 0.107, 0.14, color, 4, i + j)


def dining(m, detail):
    # Shared level podium against the sloping road. Bake its height into each
    # frame so the pruning volumes and the geometry use the same coordinates.
    podium = grade(114, 150) + 0.12
    for a, b in ((66, 68), (114, 116.5)):
        patch(m, (a + b) / 2, 104.5, b - a, 105, PAVING)
    patch(m, 91.25, 161, 50.5, 8, PAVING)
    corners = [(68, 52), (114, 52), (114, 157), (68, 157)]
    m.band(
        [ground_point(x, -0.12, z) for x, z in corners],
        [(x, podium - 0.2, z) for x, z in corners],
        "#b99572",
    )
    m.box(91, podium - 0.1, 104.5, 46.2, 0.2, 105.2, "#edd9b5")
    approach = 8 if detail else 4
    for i in range(approach):
        height = 1.42 - i * 1.33 / approach
        depth = 3.2 / approach
        m.box(92, podium - 1.42 + height / 2, 157.1 + depth * (i + 0.5), 22, height, depth, "#dec7a7")
    flower_bank(m, detail, podium)
    dining_stair(Frame(m, detail, 90.5, 105.5, 1.53 + pi, lift=podium))
    for x, z in ((89, 79), (92, 132)):
        hall = Frame(m, detail, x, z, 1.53, lift=podium)
        south = z == 132
        if south:
            south_hall(hall)
        else:
            hall.box(0, 4.15, 0, 41, 8.5, 36, BRICK)
            facade(hall.at(-20.5, 0, pi / 2), end=True)
        dining_bay(hall, -1 if south else 1)
        for side in (-1, 1):
            front = hall.at(0, 18 * side, pi if side == -1 else 0)
            facade(front, third=south and side == -1, bay=(1 if south else -1) if side == -1 else 0)
            front.beam(0, 3.94, 0, 8.6, 0.31, 2.72, TRIM)
            if side == 1:
                front.face(0, 1.73, 0.1, 5.34, 3.46, GLASS)
                if detail:
                    for j in range(-3, 4):
                        front.box(0.88 * j, 1.75, 0.13, 0.085, 3.51, 0.13, ALLOY)
                    front.face(0, 2.65, 0.2, 5.34, 0.08, ALLOY)
        roof(hall)
