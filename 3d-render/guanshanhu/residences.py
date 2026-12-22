"""Student residences west and north of Yaya Lake.

The map fixes building numbers, centres and orientation. Keep the six window
levels and inset roof decks of qualiawu's 学生公寓. The two courtyard walks
use the single white colonnade and covered entrance seen in the photographs.
"""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, tau

from facade import BRICK, LETTERS, Frame, strokes
from mesh import ring

from .landscape import patch

# In map order, including the two oblique blocks at the south end of the lake.
BLOCKS = (
    (177, 88, 40, -0.06),
    (174, 47, 40, -0.045),
    (240, 43, 41, -0.05),
    (243, 84, 40, -0.06),
    (247, 122, 39, -0.06),
    (297, 136, 40, 0.72),
    (353, 145, 40, -0.82),
    (229, 0, 40, -0.075),
    (283, -7, 40, -0.075),
)
STONE, TRIM, ALUMINIUM = "#737981", "#eee8d9", "#b6c7ca"
BRICKS = ("#b55d44", "#b96950", "#b95f47")
PANES = (
    ("#163544", "#203844", "#52808f", "#45829c"),
    ("#183946", "#293740", "#49727b", "#497489"),
    ("#1a4956", "#1c4148", "#5396a1", "#518197"),
)
STOREY = 3.35


def fourth_sign(f):
    """The photo confirms the wording. The entrance faces the modelled walk."""
    burgundy = "#7a2831"
    f.box(0, 2.92, 0.5, 1.58, 0.64, 0.05, "#f5e9d9")
    f.face(0, 3.19, 0.54, 1.57, 0.087, burgundy)
    # The lower edge is a rising double wave.
    wave = [(-0.786 + j * 0.1572, 2.66 - 0.04 * sin(j * 0.63)) for j in range(11)]
    for y, z, color in ((0.04, 0.54, "#c28e83"), (0, 0.556, burgundy)):
        for (u, h), (v, k) in pairwise(wave):
            a, b = (u, h + y, z), (v, k + y, z)
            f.quad((a[0], 2.61, z), (b[0], 2.61, z), b, a, color)
    # The photos show 第四学生宿舍, with the building number written in Chinese.
    four = (
        ((1, 2, 1.2), (1, 15, 1.2)),
        ((1, 2, 1.2), (15, 2, 1.2), (15, 15, 1.2)),
        ((1, 14, 1.2), (15, 14, 1.2)),
        ((6, 2, 1.1), (6, 7, 1.1), (3, 11, 1.1)),
        ((10, 2, 1.1), (10, 10, 1.1), (14, 10, 1.1)),
    )
    sheng = (
        ((4, 1, 1.1), (1, 7, 1.1)),
        ((3, 4, 1.2), (14, 4, 1.2)),
        ((2, 9, 1.2), (14, 9, 1.2)),
        ((8, 0, 1.2), (8, 15, 1.2)),
        ((0, 15, 1.2), (16, 15, 1.2)),
    )
    su = (
        ((7, 0, 1), (9, 2, 1)),
        ((1, 5, 1), (1, 3, 1), (15, 3, 1), (15, 5, 1)),
        ((5, 5, 1), (1, 10, 1)),
        ((3, 8, 1), (3, 16, 1)),
        ((6, 6, 1), (15, 6, 1)),
        ((11, 6, 1), (10, 9, 1)),
        ((7, 16, 1), (7, 9, 1), (14, 9, 1), (14, 16, 1)),
        ((7, 12, 1), (14, 12, 1)),
        ((7, 15, 1), (14, 15, 1)),
    )
    she = (
        ((0, 6, 1.2), (8, 0, 1.2), (16, 6, 1.2)),
        ((4, 5, 1), (12, 5, 1)),
        ((1, 8, 1), (15, 8, 1)),
        ((8, 3, 1), (8, 11, 1)),
        ((3, 16, 1), (3, 11, 1), (13, 11, 1), (13, 16, 1)),
        ((3, 15, 1), (13, 15, 1)),
    )
    for i, glyph in enumerate((LETTERS[3], four, LETTERS[6], sheng, su, she)):
        strokes(f, glyph, (i - 2.5) * 0.248, 2.93, 0.588, 0.202, 0.214, "#471d21", "#cdb4a0")


def entrance(f, covered, numbered):
    wood = "#553630"
    f.beam(0, 2.97, 0, 4.36, 0.68, 0.47, TRIM)
    if not covered:
        f.beam(0, 3.39, 0, 5.18, 0.19, 1.85, TRIM)
    if not f.detail:
        f.face(0, 1.55, 0.04, 3.52, 2.34, "#274957")
        return
    for i in range(3):
        depth = 1.1 - i * 0.32
        f.beam(0, 0.15 + 0.127 * i, 0, 3.76, 0.135, depth, "#9e9286")
        f.face(0, 0.186 + 0.127 * i, depth + 0.02, 3.76, 0.062, "#c1b6a3")
    # Shallow porch, bronze double doors and narrow fixed sidelights.
    f.beam(0, 2.6, -0.21, 3.63, 0.13, 0.42, wood)
    for side in (-1, 1):
        f.beam(side * 1.93, 1.45, 0, 0.34, 2.9, 0.45, "#9c4e39")
        if numbered:
            f.beam(side * 1.93, 0.51, 0.45, 0.35, 0.8, 0.046, STONE)
            for i in range(13):
                f.face(side * 1.93, 0.94 + 0.13 * i, 0.471, 0.34, 0.017, "#844232")
                f.face(side * (1.85 + 0.15 * (i % 2)), 1.005 + 0.13 * i, 0.472, 0.015, 0.116, "#844232")
        f.beam(side * 1.71, 1.5, -0.14, 0.15, 2.19, 0.33, wood)
        f.face(side * 1.35, 1.52, 0.015, 0.62, 2.12, "#203945")
        f.beam(side * 1.06, 1.5, -0.11, 0.094, 2.19, 0.28, wood)
        # Leave one leaf open to the shaded corridor in the photographed view.
        opened = numbered and side == 1
        door = f.at(side * 1.01, 0.12, 1.44 if opened else 0)
        u = -0.502 * side
        door.face(u, 1.53, 0, 1.01, 2.13, PANES[0])
        for x in (0, 2 * u):
            door.box(x, 1.53, 0, 0.068, 2.12, 0.086, wood)
        for y, h in ((0.56, 0.21), (2.51, 0.077)):
            door.box(u, y, 0, 1.06, h, 0.11, wood)
        door.face(u, 1.51, 0.06, 0.92, 0.12, "#aa2026")
        door.box(u * 1.67, 1.39, 0.104, 0.045, 0.35, 0.085, "#d2b888")
        if numbered:
            door.face(u, 1.51, 0.076, 0.6, 0.026, "#ebaf62")
            for y in (1.26, 1.51, 1.56):
                door.box(u * 1.67, y, 0.105, 0.068, 0.032, 0.117, "#9e8057")
    if numbered:
        fourth_sign(f)


def elevation(f, w, brick, number, side):
    """Pair larger windows and narrow blue side panes between white fins."""
    pitch = (w - 1.6) / 8
    linked = (number, side) in ((1, -1), (2, 1), (3, 1), (4, -1))
    entrance(f, linked, number == 4 and side == -1)
    if not f.detail:
        f.face(0, 12.05, 0.05, w - 1.6, 16.48, "#365161")
        for sign in (-1, 1):
            f.face(sign * (w / 4 + 1), 2.12, 0.05, w / 2 - 3.6, 2.02, "#365161")
        for i in range(1, 6):
            f.face(0, i * STOREY + 0.43, 0.08, w - 1.6, 1.42, brick)
            f.face(0, i * STOREY + 1.13, 0.11, w - 1.6, 0.13, TRIM)
        for i in range(9):
            u = (i - 4) * pitch
            bottom = 3.65 if i == 4 else 0.95
            f.face(u, (20.37 + bottom) / 2, 0.14, 1.24, 20.37 - bottom, BRICK)
            f.face(u, (20.37 + bottom) / 2, 0.16, 0.25, 20.37 - bottom, TRIM)
        return

    # Paired downpipes rise past the storey bands, with a slim shaded return.
    for i in range(9):
        u = (i - 4) * pitch
        low = 3.48 if i == 4 else 0.22
        if i % 2 == 0:
            f.beam(u, (20.3 + low) / 2, 0, 0.22, 20.3 - low, 0.33, TRIM)
        else:
            f.beam(u, 10.4, 0, 0.32, 19.2, 0.18, BRICK)
        for sign in (-1, 1):
            if 0 < i + sign * 0.5 < 8:
                start = 3.47 if i == 4 else 0.99
                f.beam(u + sign * 0.62, (20.29 + start) / 2, 0, 0.14, 20.29 - start, 0.205, TRIM)

    for j in range(6):
        y = STOREY * j + 2.13
        if j:
            f.beam(0, y - 1.52, 0, w, 0.087, 0.27, "#dbcaad")
        for i in range(8):
            u = (i - 3.5) * pitch
            # At the porch, the inner pair of ground windows stop at the jamb.
            width = pitch - 1.3
            if j == 0 and i in (3, 4):
                width -= 1.5
                u += 0.75 * (1 if i == 4 else -1)
            index = (i + j * 5 + number) % 3
            f.face(u, y, 0.035, width, 2.04, PANES[index])
            f.face(u, y + 0.54, 0.08, width, 0.065, ALUMINIUM)
            f.face(u, y, 0.104, 0.066, 2.04, ALUMINIUM)
            if width > 2:
                # A few darker sliding screens interrupt the blue glazing.
                if (i + j * 3 + number) % 4 == 0:
                    f.face(u + width * 0.36, y - 0.26, 0.061, width * 0.26, 1.48, "#454d50")
                f.face(u + width * 0.22, y - 0.26, 0.099, 0.066, 1.5, ALUMINIUM)
            if j == 0 or number == 4:
                f.beam(u, y - 1.064, 0, width + 0.11, 0.128, 0.334, TRIM)
            else:
                f.tile(u, y - 1, 0.167, width + 0.11, 0.334, TRIM)
                f.face(u, y - 1.064, 0.334, width + 0.11, 0.128, "#d5d0c4")
            f.face(u + 0.069, y - 1.205, 0.021, width, 0.17, "#8f493e")
            if i % 2 == 0 and not (j == 0 and i == 4):
                f.face(u - width / 2 - 0.37, y, 0.055, 0.47, 2.04, PANES[2])
                f.face(u - width / 2 - 0.37, y + 0.34, 0.088, 0.47, 0.1, TRIM)
    for sign in (-1, 1):
        for y in (0.33, 0.6, 0.87):
            f.face(sign * (w / 4 + 0.94), y, 0.194, w / 2 - 1.88, 0.032, "#575963")
        f.tile(sign * (w / 4 + 0.94), 0.96, 0.105, w / 2 - 1.88, 0.21, "#a6a9a4")
        if linked:
            for row in range(3):
                for i in range(14):
                    x = 2.16 + 0.75 * i + (row % 2) * 0.375
                    f.face(sign * x, 0.193 + 0.27 * row, 0.195, 0.025, 0.244, "#575963")


def end_wall(f):
    """Plain brick gable, one line of narrow windows and horizontal ledges."""
    for i in range(6):
        y = 1.98 + STOREY * i
        f.face(0, y, 0.035, 0.96, 1.68, PANES[1])
        if f.detail:
            for side in (-1, 1):
                f.face(side * 0.48, y, 0.071, 0.073, 1.75, ALUMINIUM)
                f.face(side * 7.22, y - 0.79, 0.088, 3.56, 0.096, TRIM)
            f.face(0, y + 0.35, 0.091, 0.96, 0.077, ALUMINIUM)
            f.beam(0, y - 0.871, 0, 1.16, 0.097, 0.19, TRIM)
    if f.detail:
        for side in (-1, 1):
            f.m.cyl(*f.p(side * 6.58, 10.47, 0.117), 0.089, 19.63, "#cfcbb9", 6)
            f.face(side * 8.07, 10.54, 0.05, 0.55, 19.48, BRICK)


def roof(f, w, brick):
    # Blue-grey skirt and charcoal deck, with a stepped brick stair head.
    a, b = w / 2 + 0.54, 9.54
    rim = [(-a, -b), (a, -b), (a, b), (-a, b)]
    deck = [(u * (a - 2.5) / a, v * (b - 2.5) / b) for u, v in rim]
    hem = [f.p(u, 20.53, v) for u, v in rim]
    top = [f.p(u, 22.08, v) for u, v in deck]
    f.m.band([f.p(u, 20.21, v) for u, v in rim], hem, TRIM)
    f.m.band(hem, top, "#4c6985")
    f.m.quad(*reversed(top), "#424853")
    f.box(14, 21.97, -6.25, 5.37, 3.84, 5.57, brick)
    f.box(12.43, 24.11, -6.25, 2.23, 0.44, 5.57, brick, cap_bottom=False)
    f.box(15.54, 24.11, -6.25, 2.29, 0.44, 5.57, brick, cap_bottom=False)
    f.face(14, 21.74, -9.07, 2.41, 1.78, "#245366")
    if not f.detail:
        return
    f.m.band(
        [f.p(u, 20.21, v) for u, v in rim],
        [f.p(u * w / (2 * a), 20.21, v * 9 / b) for u, v in rim],
        TRIM,
    )
    f.m.band([f.p(u, 22.88, v) for u, v in deck], [f.p(u, 22.96, v) for u, v in deck], "#b2bfc3")
    for side in (-1, 1):
        edge = f.at(0, 0, 0 if side > 0 else pi)
        for i in range(-8, 9):
            edge.face(i * (a - 2.5) / 8, 22.5, b - 2.5, 0.069, 0.84, "#b2bfc3")
            u = (a - 2.5) * i / 8
            edge.quad(
                (u, 22.11, b - 2.5),
                (u + 0.05, 22.11, b - 2.5),
                (u + 0.05, 20.56, b),
                (u, 20.56, b),
                "#5f7b96",
            )
    for i in range(-3, 4):
        f.tile(i * 4.46, 22.105, 0, 0.066, 13.95, "#666e78")
    f.face(14, 21.71, -9.12, 0.084, 1.82, TRIM)
    f.face(14, 20.82, -9.12, 2.7, 0.134, TRIM)
    f.face(14, 22.18, -9.115, 2.45, 0.074, ALUMINIUM)
    f.face(14, 22.71, -9.11, 2.73, 0.15, TRIM)
    for x in (12.43, 15.54):
        f.tile(x, 24.35, -6.25, 2.33, 5.66, "#985445")


def dorm(m, number, detail):
    x, z, w, yaw = BLOCKS[number - 1]
    f = Frame(m, detail, x, z, yaw)
    brick = BRICKS[(number - 1) % 3]
    patch(m, x + 1.4, z - 1.3, w + 6, 24, "#768b60", yaw, 0.066)
    patch(m, x, z, w + 3, 21, "#8e897c", yaw, 0.073)
    if detail:
        # Through lobby above three shallow steps, visible through the open leaf.
        f.box(0, 11.69, 0, w, 17.62, 18, brick)
        f.box(0, 0.23, 0, 3.56, 0.483, 18, "#b4a692")
        for sign in (-1, 1):
            u = sign * (w / 4 + 0.88)
            f.box(u, 1.44, 0, w / 2 - 1.76, 2.88, 18, brick)
            f.box(u, 0.47, 0, w / 2 - 1.76, 0.94, 18.35, STONE)
        if number == 4:
            for s in (-1, 1):
                inner = f.at(1.74 * s, 0, s * pi / 2)
                inner.face(0, 1.62, 0, 18, 2.39, "#9c937f")
                inner.face(0, 0.63, 0.035, 18, 0.36, "#655045")
                inner.face(0, 1.29, 0.033, 18, 0.062, "#604337")
            for i in range(-2, 3):
                f.tile(0, 2.794, i * 3.5, 0.58, 0.58, "#fff4dc")
    else:
        f.box(0, 10.25, 0, w, 20.5, 18, brick)
        f.box(0, 0.47, 0, w + 0.25, 0.94, 18.3, STONE)
    for side in (-1, 1):
        elevation(f.at(0, side * 9, 0 if side > 0 else pi), w, brick, number, side)
        end_wall(f.at(side * w / 2, 0, -side * pi / 2))
    roof(f, w, brick)
    return f


def display(f):
    """Pair of pale green notices seen from the courtyard walk."""
    for x in (-0.64, 0.64):
        for side in (-1, 1):
            f.box(x + side * 0.54, 1.05, 0, 0.067, 2.1, 0.087, TRIM)
        f.box(x, 1.21, 0, 1.11, 1.74, 0.071, "#c9ddc6")
        f.face(x, 1.98, 0.064, 1.02, 0.074, "#8ba886")
        f.face(x, 1.54, 0.068, 0.61, 0.46, "#88b4a2")
        f.face(x, 0.45, 0.06, 1.02, 0.11, "#568467")
        for i in range(5):
            f.face(x - 0.048 * (i % 2), 1.19 - i * 0.1, 0.06, 0.88 - 0.096 * (i % 2), 0.036, "#6e8874")


def garden_light(f, x, z):
    """The shallow inverted cone sits in a dark metal cradle."""
    f.m.cyl(*f.p(x, 1.67, z), 0.051, 3.23, "#505354", 6)
    f.m.cyl(*f.p(x, 0.46, z), 0.127, 0.76, "#475054", 6)
    bottom = ring(*f.p(x, 3.28, z), 0.11, 8)
    top = ring(*f.p(x, 3.62, z), 0.53, 8)
    f.m.band(bottom, top, ("#c4bca9", "#fff3d6", "#fff3d6", "#c4bca9"))
    f.m.cyl(*f.p(x, 3.65, z), 0.564, 0.079, "#404b49", 8)
    for i in range(0, 8, 2):
        a, b = bottom[i], top[i]
        f.m.tri((a[0], a[1] - 0.21, a[2]), b, (b[0], b[1] - 0.09, b[2]), "#404b49")


def courtyard(f, length, exits):
    # A paved cross-walk with a softer edge on the grass.
    half = length / 2
    f.tile(0, 0.083, half, 20.3, 3.52, "#c2bfb1")
    for side, end in zip((-1, 1), exits):
        f.tile(0, 0.091, half + side * 1.7, 20.32, 0.13, "#d8d5c9")
        # Join the road on each side. Local +x points west along the walk.
        a, b = (f.p(side * 10.15, 0.083, half + offset) for offset in (-1.76, 1.76))
        f.m.quad(a, b, (end, 0.076, 63.4), (end, 0.076, 66.6), "#c2bfb1")
    if not f.detail:
        return
    for i in range(-12, 13):
        for j in range(-2, 2):
            color = ("#d6d2c5", "#bbbcb7", "#c7c8bd", "#b0b1ab")[(i * 5 + j * 3 + i * j) % 4]
            f.tile(i * 0.81, 0.099, half + (j + 0.5) * 0.815, 0.78, 0.788, color)
    # Plant short beds only, clear of the passage between residences.
    for side in (-1, 1):
        for z in (5.6, length - 5.6):
            f.box(2.35 * side, 0.141, z, 0.152, 0.182, 7.32, "#b9b3a4")
            f.tile(3.42 * side, 0.104, z, 2.04, 7.31, "#97805a")
            f.tree(3.91 * side, z - 1.39, 6.51 + side * 0.61)
            for i, tone in enumerate(("#487343", "#7d974b", "#43855d", "#5c8539", "#709e47")):
                f.m.crown(
                    *f.p((3 + 0.27 * (i % 2)) * side, 0.48, z - 2.6 + i * 1.21),
                    0.77,
                    0.95 + 0.08 * i,
                    tone,
                )
            for i in range(12):
                x = (2.65 + i % 3 * 0.14) * side
                v = z - 3.26 + i * 0.55
                for j in range(6):
                    dx, dz = 0.33 * sin(j * tau / 6), 0.33 * cos(j * tau / 6)
                    f.tri(
                        (x - dz * 0.18, 0.12, v + dx * 0.18),
                        (x + dz * 0.18, 0.12, v - dx * 0.18),
                        (x + dx, 0.41 + 0.09 * (j % 3), v + dz),
                        ("#386543", "#497548", "#adc96a"),
                    )
        display(f.at(5.53 * side, half + 2.36 * side, (pi if side > 0 else 0) + 0.135))
        garden_light(f, 8.4 * side, half - 2.4 * side)


def covered_walk(south, north, exits):
    """Link facing door centres even where the two blocks have different yaws."""
    x, _, z = south.p(0, 0, -9)
    u, _, v = north.p(0, 0, 9)
    length = hypot(u - x, v - z)
    half = length / 2
    f = Frame(south.m, south.detail, x, z, atan2(x - u, v - z))
    courtyard(f, length, exits)
    f.tile(0, 0.119, half, 4.58, length, "#9e9082")
    f.box(0, 3.53, half, 4.73, 0.44, length + 0.17, TRIM)
    f.tile(0, 3.78, half, 4.36, length, "#a19f99")
    for side in (-1, 1):
        for i in range(5):
            bay = 2.8 + (length - 5.6) * i / 4
            u = 1.94 * side
            f.m.cyl(*f.p(u, 1.72, bay), 0.194, 3.22, TRIM, 10 if f.detail else 4)
            if f.detail:
                f.m.cyl(*f.p(u, 0.247, bay), 0.216, 0.26, "#ada99c", 8)
                f.box(u, 3.11, bay, 0.48, 0.27, 0.49, "#d1cabc")
                f.m.cyl(*f.p(u, 0.134, bay), 0.37, 0.019, "#756e62", 8)
                if side == 1:
                    f.box(0, 3.22, bay, 4.16, 0.19, 0.34, TRIM)
        if not f.detail:
            continue
        f.box(1.94 * side, 3.16, half, 0.38, 0.34, length + 0.16, TRIM)
        f.box(2.23 * side, 3.27, half, 0.17, 0.15, length + 0.17, "#a2573c")
        f.box(2.23 * side, 3.165, half, 0.17, 0.077, length + 0.17, TRIM)
        f.box(2.31 * side, 3.779, half, 0.16, 0.11, length, "#d2cbba")
        f.tile(2.094 * side, 0.128, half, 0.36, length, "#867f73")
    if not f.detail:
        return
    # Flush circular lamps, a dark suspended pipe and white return drain.
    for i in range(6):
        bay = 0.94 + (length - 1.88) * i / 5
        f.m.cyl(*f.p(0, 3.284, bay), 0.191, 0.061, "#968e82", 10)
        f.m.cyl(*f.p(0, 3.23, bay), 0.166, 0.069, "#fff7d4", 10)
        f.box(1.37, 3.13, bay, 0.072, 0.37, 0.07, "#5f5144")
    for i in range(1, 12):
        f.tile(0, 0.129, i * length / 12, 3.8, 0.018, "#938375")
    f.m.band(
        *[
            [f.p(1.37 + 0.071 * sin(i * pi / 4), 3.005 + 0.071 * cos(i * pi / 4), z) for i in range(8)]
            for z in (0, length)
        ],
        "#3d3f43",
    )
    for z in (2.8, length - 2.8):
        f.m.cyl(*f.p(-1.693, 1.69, z), 0.073, 3.2, "#c7c3ac", 7)
        for y in (0.56, 2.83):
            f.m.cyl(*f.p(-1.693, y, z), 0.088, 0.073, "#9a9683", 7)
    # Pipe sleeves at the walls, with a short vertical drop beside the sign.
    for z in (0.58, length - 0.58):
        f.m.cyl(*f.p(1.37, 2.937, z), 0.098, 0.28, "#433e3b", 8)
        f.box(1.37, 2.86, z, 0.25, 0.066, 0.25, "#70564c")


def residences(m, detail):
    halls = {n: dorm(m, n, detail) for n in range(1, len(BLOCKS) + 1)}
    covered_walk(halls[1], halls[2], (202.8, 153.4))
    covered_walk(halls[4], halls[3], (269, 209.5))
