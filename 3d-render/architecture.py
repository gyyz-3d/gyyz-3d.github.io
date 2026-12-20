"""Entrance and teaching courts. Local +z looks out of each facade."""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin
from random import Random

from badminton import sports_yard
from building_names import admin_name, court_name, roof_name
from dezhong import elevation as dezhong_elevation
from fruit import sculpture
from pool import NORTH_RISE, fountain
from square import book, flag_platform, flower_border, garden_path, ginkgo, paving
from yard_gallery import courtyard_gallery, end_gallery, terrace

BRICK, SHADE, LIGHT = "#bb6750", "#964e41", "#cc785b"
TRIM, STONE = "#f6e2bf", "#cec4b0"
ROOF, RIDGE = "#566b7e", "#98aaba"
GLASS, SKY, FRAME = "#39566a", "#568595", "#bcceca"
GRASS, LEAF = "#95b772", "#617f48"


class Frame:
    def __init__(self, m, detail, x, z, yaw, lift=0):
        self.lift = lift
        self.m, self.detail = m, detail
        self.x, self.z, self.yaw = x, z, yaw
        self.c, self.s = cos(yaw), sin(yaw)

    def p(self, x, y, z):
        return self.x + x * self.c - z * self.s, self.lift + y, self.z + z * self.c + x * self.s

    def at(self, x, z, yaw=0, *, lift=0):
        X, Y, Z = self.p(x, lift, z)
        return Frame(self.m, self.detail, X, Z, self.yaw + yaw, Y)

    def box(self, x, y, z, w, h, d, color, yaw=0, *, cap_top=True, cap_bottom=True):
        self.m.box(
            *self.p(x, y, z), w, h, d, color, self.yaw + yaw,
            cap_top=cap_top, cap_bottom=cap_bottom,
        )

    def quad(self, a, b, c, d, color):
        self.m.quad(self.p(*a), self.p(*b), self.p(*c), self.p(*d), color)

    def tri(self, a, b, c, color):
        self.m.tri(self.p(*a), self.p(*b), self.p(*c), color)

    def tree(self, x, z, h, y=0.12):
        X, Y, Z = self.p(x, y, z)
        self.m.tree(X, Z, h, Y, self.detail)

    def face(self, x, y, z, w, h, color):
        a, b, l, t = x - w / 2, x + w / 2, y - h / 2, y + h / 2
        # Window panes reflect dark foliage near the sill and pale sky up high.
        if color == GLASS:
            color = ("#16344d", "#203d50", "#6095a8", "#6095a8")
        elif color == SKY:
            color = ("#225269", "#305b6c", "#84c1d4", "#a2d7dd")
        self.quad((a, l, z), (b, l, z), (b, t, z), (a, t, z), color)

    def tile(self, x, y, z, w, d, color):
        a, b, l, t = x - w / 2, x + w / 2, z - d / 2, z + d / 2
        self.quad((a, y, t), (b, y, t), (b, y, l), (a, y, l), color)

    def beam(self, x, y, z, w, h, depth, color, *, cap_top=True):
        """Horizontal projection from the wall plane z, with open back."""
        a, b, l, t = x - w / 2, x + w / 2, y - h / 2, y + h / 2
        front = z + depth
        self.face(x, y, front, w, h, color)
        if cap_top:
            self.tile(x, t, z + depth / 2, w, depth, color)
        self.quad((a, l, z), (b, l, z), (b, l, front), (a, l, front), color)
        for u, v, X in [(z, front, a), (front, z, b)]:
            self.quad((X, l, u), (X, l, v), (X, t, v), (X, t, u), color)

    def shade(self, x, y, z, w, drop, color=SHADE):
        """Shadow beneath a projecting edge, lit from the front left."""
        l, r, dx = x - w / 2, x + w / 2, drop * 0.54
        self.quad((l + dx, y - drop, z), (r + dx, y - drop, z), (r, y, z), (l, y, z), color)


def contact(f, x, z, w, d, y):
    """Short contact shadows on the light paving around a grounded object."""
    for i, (r, color) in enumerate(((0.62, "#cec1ad"), (0.32, "#b7ab99"), (0.12, "#a19686"))):
        f.tile(x + 0.28 * r, y + 0.012 * i, z - 0.24 * r, w + r * 2, d + r * 2, color)


def roof(f, w, d, eave, rise, color=ROOF, *, spacing=1.4):
    """Hipped roof with projecting cornice, ridge rolls and standing seams."""
    a, b = w / 2, d / 2
    k, y = a - min(b * 0.54, a * 0.45), eave + rise
    f.box(0, eave - 0.17, 0, w, 0.34, d, TRIM)
    for side, tone in ((f, color), (f.at(0, 0, pi), "#748893")):
        side.quad((-a, eave, b), (a, eave, b), (k, y, 0), (-k, y, 0), tone)
        side.tri((a, eave, b), (a, eave, -b), (k, y, 0), "#4c5c6e")
        if f.detail:
            side.beam(0, eave - 0.043, b, w, 0.108, 0.09, "#8499a8")
            for s in (-1, 1):
                side.quad(
                    (s * a - 0.092, eave + 0.08, b),
                    (s * a + 0.092, eave + 0.08, b),
                    (s * k + 0.092, y + 0.08, 0),
                    (s * k - 0.092, y + 0.08, 0),
                    "#afc0c7",
                )
            for i in range(1, int(w / spacing)):
                x = -a + w * i / int(w / spacing)
                X = x * k / a
                side.quad(
                    (x, eave + 0.035, b),
                    (x + 0.065, eave + 0.035, b),
                    (X + 0.065, y + 0.035, 0),
                    (X, y + 0.035, 0),
                    RIDGE,
                )
    f.box(0, y, 0, 2 * k + 0.3, 0.22, 0.36, RIDGE)


def window(f, x, y, z, w, h, panes, color=SKY, deep=False):
    f.face(x, y, z + 0.035, w, h, GLASS)
    if not f.detail:
        return
    f.face(x, y - 0.1, z + 0.07, w - 0.17, h - 0.42, color)
    f.face(x, y + 0.26 * h, z + 0.12, w - 0.08, 0.065, FRAME)
    if deep:
        f.beam(x, y - h / 2, z, w + 0.22, 0.115, 0.32, TRIM)
        f.shade(x, y - h / 2 - 0.056, z + 0.025, w + 0.22, 0.31)
        f.shade(x, y + h / 2, z + 0.095, w - 0.12, 0.27, "#253d4c")
        f.face(x - w / 2 + 0.095, y - 0.05, z + 0.113, 0.17, h - 0.1, "#324d60")
        f.face(x + w / 2 - 0.055, y, z + 0.11, 0.062, h - 0.08, "#8cabb3")
        f.face(x, y + 0.42 * h, z + 0.08, w - 0.09, 0.17, "#253d4c")
        f.face(x, y - 0.27 * h, z + 0.10, w - 0.2, 0.12, "#7196a1")
        for s in (-1, 1):
            f.beam(x + s * (w / 2 + 0.055), y, z, 0.14, h + 0.1, 0.23, LIGHT)
    for i in range(1, panes):
        f.face(x - w / 2 + w * i / panes, y, z + 0.155, 0.062, h - 0.08, FRAME)


def passage(f):
    # Broad stone stair and landing. The central bay stays open to the hill.
    height = 1.53
    f.box(0, height / 2, 0, 12.05, height, 19.24, "#bbaa96")
    for i, c in enumerate(("#a49887", "#8b8072", "#766962")):
        f.tile(0, height + 0.017 * (i + 1), 0, 11.91, 17.76 - 3.05 * i, c)
    # The south stair has a full-width intermediate landing and two
    # separate flights. Keep the passage floor continuous to the north.
    for side, front in ((f, True), (f.at(0, 0, pi), False)):
        width, depth, floor = (24, 3.45, 0.88) if front else (13, 4.25, 0.12)
        steps = 10 if f.detail else 5
        for i in range(steps):
            z = 9.62 + depth * i / steps
            y = height - i / steps * (height - floor)
            side.box(0, y / 2, z + depth / (2 * steps), width, y, depth / steps, "#b3b1aa")
            if f.detail:
                side.face(0, y - 0.032, z + depth / steps + 0.016, width, 0.047, "#e5e0d7")
        if front:
            side.box(0, 0.44, 16.535, 24, 0.88, 6.93, "#d6cdbd")
            for i in range(6):
                y = floor - 0.127 * i
                step_width = 8.8 + i * 0.39
                for sign in (-1, 1):
                    x = (3.2 + step_width / 2) * sign
                    side.box(x, y / 2, 20.25 + i * 0.5, step_width, y, 0.5, "#bfbbb6")
                    if f.detail:
                        side.face(x, y - 0.053, 20.52 + i * 0.5, step_width, 0.067, "#968f88")
            side.quad(
                (-3.2, 0.906, 20), (3.2, 0.906, 20), (3.2, 0.168, 23.02), (-3.2, 0.168, 23.02), "#fff9e9"
            )
            for sign in (-1, 1):
                x = 3.2 * sign
                side.quad((x, 0.906, 20), (x, 0.168, 23.02), (x, 0.14, 23.02), (x, 0.14, 20), STONE)
            if f.detail:
                landing(side)
        if f.detail:
            for sign in (-1, 1):
                rail = side.at(sign * (width / 2 - 0.07), 9.62, pi / 2)
                for i in range(19):
                    t = i / 18
                    rail.face(depth * t, height + (floor - height) * t + 0.49, 0, 0.048, 1.12, "#595350")
                for r in (0.28, 1.02):
                    rail.quad(
                        (0, height + r, 0),
                        (depth, floor + r, 0),
                        (depth, floor + r + 0.07, 0),
                        (0, height + r + 0.07, 0),
                        "#877869",
                    )
    if f.detail:
        f.box(0, 7.55, 0, 11.93, 0.19, 18.53, "#342f30")
        for x in range(-21, 22):
            f.tile(x * 0.239, 7.436, 0, 0.067, 18.5, "#574946")
        for s in (-1, 1):
            f.box(s * 5.18, 7.39, 0, 0.47, 0.21, 18.48, TRIM)
            wall = f.at(s * 5.995, 0, s * pi / 2)
            for z in (-4.5, 4.5):
                wall.beam(z, 4.68, 0, 7.68, 4.97, 0.09, "#98856e")
                wall.beam(z, 4.68, 0.095, 7.46, 4.78, 0.04, "#dbcdb1")
                for j in range(7):
                    wall.face(z - 3 + j, 4.68, 0.16, 0.024, 4.78, "#c5b38f")
                # Only the irregular relief silhouette is legible in the passage.
                for j in range(26):
                    x = z - 3.5 + j * 0.28
                    h = 0.72 + 0.37 * cos(j * 1.52) + 0.24 * sin(j * 2.2)
                    wall.beam(x, 3.29 + h * 0.5, 0.14, 0.29, h, 0.05, "#caba9e")
        for x in (-3.4, -1, 1, 3.4):
            for z in (-6, -2, 2, 6):
                f.box(x, 7.401, z, 0.17, 0.055, 1.94, "#fffbea")
        for j in range(3):
            f.beam(-6.55, 3.1 + 0.61 * j, 9.64, 0.83, 0.54, 0.07, ("#c59c51", "#967441", "#81745f")[j])


def landing(f):
    """Cycads and a row of planters along the front edge of the landing."""
    for i in range(-23, 24):
        f.tile(i / 2, 0.902, 16.54, 0.026, 6.89, "#b8ae9d")
    for i in range(1, 14):
        f.tile(0, 0.907, 13.06 + i / 2, 24, 0.023, "#b8ae9d")
    for s in (-1, 1):
        f.m.cyl(*f.p(s * 2.1, 1.21, 19.28), 0.31, 0.63, "#f6f3e7", 8)
        f.m.crown(*f.p(s * 2.1, 1.78, 19.28), 0.51, 0.82, "#598344", 8)
        f.m.cyl(*f.p(s * 9.78, 1.34, 18.22), 0.56, 0.89, "#583d2f", 10)
        for y in (1.11, 1.57, 1.75):
            f.m.cyl(*f.p(s * 9.78, y, 18.22), 0.59, 0.07, "#c29956", 10)
        for i in range(34):
            frond = f.at(s * 9.78, 18.22, i * 2.4)
            h = 2.57 + 0.34 * sin(i * 1.94)
            for edge in (-1, 1):
                frond.tri((0, 1.73, 0), (0.71, h, 0), (0.68, h - 0.15, 0.136 * edge), "#406437")
                frond.tri((0.71, h, 0), (1.39, h - 0.46, 0), (0.68, h - 0.15, 0.136 * edge), "#50783f")
    flower_border(f)


def offices(f, x, y, z, w, h, panes, variant):
    """Aluminium grids, blue shades and occasional top-hung ventilation lights."""
    colors = ("#2a556c", "#347895", "#375469", "#317286", "#497488")
    window(f, x, y, z, w, h, panes, colors[variant % 5], True)
    if not f.detail:
        return
    for i in range(panes):
        u = x - w / 2 + (i + 0.5) * w / panes
        if (i + variant) % 3 == 0:
            f.face(
                u, y - 0.06, z + 0.086, w / panes - 0.084, h * 0.85, colors[(variant + i * 3 + 1) % 5]
            )
        if h > 2 and (i + variant) % 5 == 1:
            a, b = u - w / panes / 2 + 0.07, u + w / panes / 2 - 0.07
            top, low = y + 0.22 * h, y - 0.125 * h
            f.quad(
                (a, low, z + 0.41), (b, low, z + 0.41), (b, top, z + 0.18), (a, top, z + 0.18), "#478da3"
            )
            f.face(u, low, z + 0.43, b - a + 0.04, 0.064, FRAME)
            for v in (a, b):
                f.quad(
                    (v - 0.032, low, z + 0.43),
                    (v + 0.032, low, z + 0.43),
                    (v + 0.032, top, z + 0.192),
                    (v - 0.032, top, z + 0.192),
                    FRAME,
                )
    if h > 2:
        f.face(x, y - 0.14 * h, z + 0.149, w - 0.11, 0.058, FRAME)


def main_building(f):
    passage(f)
    for s in (-1, 1):
        contact(f, s * 19.5, 4.68, 26.1, 9.38, 0.134)
        f.box(s * 19.5, 9.65, 0, 27, 19.3, 17, BRICK)
        f.box(s * 19.5, 0.47, 0, 27.2, 0.76, 17.32, SHADE)
        f.box(s * 19.5, 0.84, 0, 27.42, 0.18, 17.55, STONE)
        f.box(s * 20, 0.19, 0, 28, 0.16, 18.8, "#afa692")
        for z in (-6, 0, 6):
            f.box(s * 5.7, 3.82, z, 0.65, 7.48, 0.78, STONE)
    # The front and rear openings share a clear height of nearly six units.
    f.box(0, 13.69, 0, 32, 12.22, 18.6, BRICK)
    f.box(0, 7.56, 0, 12.6, 0.18, 18.6, "#755449")
    for elev in (f, f.at(0, 0, pi)):
        for s in (-1, 1):
            elev.shade(s * 24.5, 19.22, 8.522, 16.6, 0.76, "#86493e")
            elev.shade(s * 24.5, 4.2, 8.53, 16.6, 0.5)
            elev.box(s * 6.29, 3.84, 9, 0.72, 7.56, 1.26, LIGHT)
            elev.box(s * 6.29, 0.51, 9, 0.98, 0.66, 1.48, STONE)
            elev.box(s * 11.3, 3.85, 8.87, 9.4, 7.55, 0.85, BRICK)
            for i in range(5):
                x = s * (17.73 + i * 3.37)
                for level in range(5):
                    y = 2.45 + level * 3.73
                    offices(elev, x, y, 8.5, 2.68, 2.54, 2, level + i + s)
            for i, x in enumerate((7.44, 10.91, 14.06)):
                for level in range(5):
                    if i == 2 and level < 4:
                        continue
                    y = 2.45 + level * 3.73
                    if level == 3:
                        y = 13.86
                    offices(
                        elev,
                        s * x,
                        y,
                        9.3,
                        2.1 if not i else 2.53,
                        1.34 if level == 3 else 2.76,
                        2,
                        level - i + s,
                    )
            elev.beam(16.02 * s, 12, 8.5, 0.42, 14.6, 1.07, LIGHT)
            elev.beam(s * 24.5, 4.33, 8.5, 16.98, 0.23, 0.52, TRIM)
            if f.detail:
                for i in range(5):
                    elev.beam(s * (19.39 + 3.37 * i), 10, 8.5, 0.3, 18.38, 0.3, BRICK)
                for level in range(1, 5):
                    elev.face(24.5 * s, 0.76 + level * 3.73, 8.55, 16.91, 0.18, SHADE)
        for y, h in ((9.89, 2.05), (13.86, 1.34), (17.43, 2.95)):
            offices(elev, 0, y, 9.3, 11.4, h, 8, round(y))
            elev.beam(0, y - h / 2, 9.31, 11.64, 0.15, 0.47, "#f4eee2")
            if f.detail and y < 11:
                elev.face(0, 9.15, 9.476, 11.29, 0.43, "#39b5bd")
        for x in (-12.48, -9.12, -6.24, 6.24, 9.12, 12.48):
            elev.beam(x, 12.03, 9.3, 0.54, 14.94, 0.48, LIGHT)
        for y in (15.7, 19.45):
            elev.beam(0, y, 9.23, 32.6, 0.22, 0.89, TRIM)
            elev.shade(-0.12, y - 0.11, 9.331, 31.54, 0.72, "#894338")
        for sign in (-1, 1):
            elev.beam(sign * 11.32, 4.49, 9.23, 9.96, 0.22, 0.89, TRIM)
            elev.shade(sign * 11.23 - 0.12, 4.38, 9.331, 9.37, 0.41, "#894338")
            elev.beam(sign * 14.12, 9.9, 9.3, 3.57, 11.29, 0.68, "#bf7960")
        elev.beam(0, 7.98, 9.26, 12.42, 0.89, 1.52, STONE)
        if f.detail:
            for x in (-12.48, -9.12, -6.24, 6.24, 9.12, 12.48):
                elev.face(x + 0.41, 11.77, 9.322, 0.33, 14.27, SHADE)
    for s in (-1, 1):
        roof(f.at(24.6 * s, 0), 18.5, 18.52, 19.56, 1.5)
    roof(f, 33.96, 20.88, 20, 2.26, "#416680")
    facade_letters(f)
    admin_name(f)


# Original hand-lettered strokes on a 16-unit square. The third component
# controls brush pressure at each knot. Coordinates run top to bottom.
LETTERS = (
    # 贵
    (
        ((3, 2, 1), (3.4, 5, 1)),
        ((3, 2, 0.8), (12.4, 1.7, 1), (12, 4.7, 0.9)),
        ((3, 4.6, 0.6), (12, 4.4, 1)),
        ((7.9, 0, 1.1), (8, 6.2, 0.9)),
        ((0.4, 6.9, 0.7), (8, 6.4, 0.9), (15.2, 6.1, 1)),
        ((3.6, 8.2, 1.2), (3.7, 13, 1)),
        ((3.6, 8.4, 0.6), (12.1, 8, 1.2), (12, 13, 1)),
        ((8, 9.5, 1.3), (7.7, 12, 1), (5.8, 14, 0.9), (1.5, 15.8, 0.16)),
        ((9, 12.9, 0.45), (12, 14, 1), (14, 15.5, 1.3)),
    ),
    # 阳
    (
        ((1.5, 1.5, 1.1), (1.4, 15.8, 0.8)),
        (
            (1.4, 1.8, 0.75),
            (6, 1.2, 1.15),
            (3.7, 6.2, 0.65),
            (5.5, 9, 1),
            (5.2, 11.8, 1.2),
            (2.7, 11, 0.24),
        ),
        ((8, 2, 1.15), (8, 14.7, 1)),
        ((8, 2.4, 0.6), (14.6, 1.9, 1.3), (14.1, 14.5, 1.1)),
        ((8, 7.8, 0.75), (14, 7.3, 1)),
        ((8, 13.6, 0.7), (14.5, 13, 1)),
    ),
    # 市
    (
        ((7, 0, 0.8), (8.5, 2, 1.5)),
        ((0.4, 4.3, 0.75), (7, 3.7, 0.9), (15.6, 3.4, 1.1)),
        ((2.8, 6.8, 1.2), (2.8, 13.4, 0.85)),
        ((3, 7, 0.7), (13.1, 6.4, 1.3), (13, 13, 1), (10.4, 12, 0.25)),
        ((8, 4.4, 1.15), (8, 14.4, 0.97), (7.7, 16, 0.25)),
    ),
    # 第
    (
        ((4.2, 0.2, 1.2), (2.9, 2.6, 1), (0.4, 4.9, 0.2)),
        ((3.2, 2.4, 0.74), (7.3, 2, 1)),
        ((4.2, 2.5, 0.57), (5, 4.6, 1.1)),
        ((10, 0.1, 1.1), (8.9, 2.4, 1), (7.4, 4.1, 0.2)),
        ((9.4, 2, 0.66), (15.6, 1.5, 1)),
        ((12, 2, 0.95), (11.5, 4, 0.5)),
        ((2, 5.8, 0.72), (13.2, 5.1, 1.12), (12.8, 8, 0.97)),
        ((3, 8, 0.84), (13.5, 7.7, 0.94)),
        ((3, 7.7, 1), (2.3, 11, 1), (14.3, 10.2, 1.2), (13.5, 14, 1), (11.2, 13, 0.15)),
        ((8, 5.3, 1), (8.1, 15.9, 0.81)),
        ((7.8, 10.5, 1), (5, 13, 0.95), (0.5, 15.1, 0.16)),
    ),
    # 一
    (((0.3, 8.8, 0.65), (1.5, 9, 1), (7, 8, 0.8), (13.3, 7.36, 1.25), (15.4, 7.7, 0.52)),),
    # 中
    (
        ((2, 4.1, 1.07), (2.4, 11, 1)),
        ((2.2, 4.6, 0.85), (13.9, 3.7, 1.3), (13.1, 10.5, 1.15)),
        ((2.3, 10.2, 0.64), (13.5, 9.4, 1)),
        ((7.7, 0, 1.15), (8.1, 13.6, 1), (7.7, 16, 0.16)),
    ),
    # 学
    (
        ((2, 1, 0.59), (3.4, 3.6, 1.27)),
        ((6.7, 0.3, 0.7), (7.9, 3.1, 1.16)),
        ((12.7, 0.2, 1.36), (10.2, 3.9, 0.4)),
        ((1.9, 4.3, 0.98), (0.6, 7.5, 1.22)),
        ((1.8, 5.1, 0.68), (14.9, 4.4, 1.3), (13.1, 7.3, 0.46)),
        ((4.3, 7.7, 0.72), (11, 7.1, 1.1), (8, 9.6, 0.69)),
        ((7, 9.1, 0.4), (8.5, 11, 1), (8.7, 14.1, 1), (8, 15.5, 1.1), (5.4, 14, 0.18)),
        ((0.6, 11.6, 0.74), (7, 11.1, 0.83), (15.4, 10.7, 1.13)),
    ),
)


MOTTO = (
    # 自强不息
    ("8,0 6,3", "3,3 3,15", "3,3 13,3 13,15", "3,7 13,7", "3,11 13,11", "3,15 13,15"),
    (
        "1,2 6,1 6,6 2,6 1,10 6,9 5,15 2,14",
        "8,1 8,5 14,5 14,1 8,1",
        "8,8 8,12 15,11 15,7 8,8",
        "11,5 11,14",
        "7,15 15,14",
        "14,13 16,15",
    ),
    ("2,3 14,2", "9,3 6,8 1,12", "8,6 8,16", "10,7 15,12"),
    (
        "8,0 6,2",
        "4,2 4,10",
        "4,2 12,2 12,10",
        "4,5 12,5",
        "4,7 12,7",
        "4,10 12,10",
        "3,12 1,15",
        "6,12 7,15 13,15 13,13",
        "8,11 10,13",
        "13,11 16,14",
    ),
    # 勤慎朴实
    (
        "0,3 9,2",
        "3,1 3,5",
        "7,1 7,5",
        "1,6 1,9 8,8 8,5 1,6",
        "4,5 4,14",
        "1,11 8,10",
        "1,13 8,12",
        "0,15 8,14",
        "9,6 15,5 14,15 11,14",
        "12,1 11,10 8,16",
    ),
    (
        "2,4 1,8",
        "3,1 3,16",
        "4,4 5,7",
        "6,3 15,2",
        "10,0 10,5",
        "7,5 7,12",
        "7,5 14,5 14,12",
        "7,7 14,7",
        "7,9 14,9",
        "7,11 14,11",
        "5,13 16,12",
        "9,13 6,16",
        "12,13 15,15",
    ),
    ("1,6 9,5", "5,1 5,16", "5,6 1,12", "5,7 8,10", "11,0 11,16", "11,6 15,9"),
    (
        "7,0 9,2",
        "2,3 1,6",
        "2,4 15,3 14,6",
        "5,5 7,7",
        "3,7 6,9",
        "1,11 15,10",
        "10,5 9,10 7,13 2,16",
        "9,12 14,15",
    ),
)


def strokes(f, glyph, x0, y0, z, w, h, color, shadow):
    for stroke in glyph:
        for (x, y, r), (u, v, t) in pairwise(stroke):
            a, b = u - x, v - y
            k = 0.62 / hypot(a, b)
            for offset, shade in [(0.68, shadow), (0, color)] if f.detail else [(0, color)]:

                def pt(X, Y, adv, side, *, k=k, a=a, b=b, offset=offset):
                    return (
                        x0 + (X - 8 + k * (a * adv + b * side) + (8 - Y) * 0.07) * w / 16,
                        y0 + (8 - Y + k * (a * side - b * adv) - offset) * h / 16,
                        z - 0.05 * offset,
                    )

                f.quad(
                    pt(x, y, -0.45, -r), pt(u, v, 0.49, -t), pt(u, v, 0.58, t), pt(x, y, -0.79, r), shade
                )


STONE_NAME = (0, 1, 3, 4, 5, 6)


def inscription(f):
    for i, j in enumerate(STONE_NAME):
        strokes(f, LETTERS[j], (i - 2.5) * 1.96, 1.99, 1.594, 1.34, 1.65, "#ffd167", "#674424")


def facade_letters(f):
    roof_name(f)
    for i, paths in enumerate(MOTTO):
        x = -14.12 if i < 4 else 14.12
        y = 14.05 - 2.43 * (i % 4)
        if f.detail:
            glyph = [
                [(int(a), int(b), 1.12) for a, b in (p.split(",") for p in path.split())]
                for path in paths
            ]
            strokes(f, glyph, x, y, 10.097, 1.58, 1.84, "#ffcf79", "#754327")
        else:
            f.face(x, y, 10.073, 0.8, 1.21, "#efbb72")


def monument(f):
    # Broad dressed face, fractured shoulders and weathered undulating crest.
    rng = Random(154)
    contact(f, 0, 0.15, 19.5, 4.97, 0.154)
    heights = [
        2.89,
        3.54,
        3.71,
        3.64,
        3.25,
        3.15,
        3.38,
        3.39,
        3.45,
        3.4,
        3.37,
        3.49,
        3.57,
        3.61,
        3.52,
        3.26,
        2.81,
    ]
    tones = ["#a7a6a1", "#c3bfb5", "#b6b4ad", "#aaa9a5", "#b8b6b0"]
    prev = None
    for i, h in enumerate(heights):
        x = (i - 8) * 1.12
        b = x * 0.94
        pts = [
            (x, 0.35, 1.24),
            (b, 0.91 + 0.18 * sin(i * 2.85), 1.51),
            (b, h - 0.29 - 0.13 * cos(i * 2.23), 1.54),
            (b * 1.01, h, rng.uniform(0.76, 1.27)),
            (x, h + 0.14, -0.37),
            (x * 1.03, h - 0.32, -1.24),
            (x * 1.05, 0.35, -1.3),
        ]
        if prev:
            for j in range(len(pts) - 1):
                if j == 1 and abs(x - 0.56) < 6.72:
                    # Pale, weathered stone. The lettering sits above the cleft faces.
                    mid = (b - 0.53, 1.97 + 0.38 * cos(i * 1.6), 1.47 + 0.068 * sin(i))
                    face = (prev[j], pts[j], pts[j + 1], prev[j + 1])
                    if f.detail:
                        for k in range(4):
                            f.tri(face[k - 1], face[k], mid, tones[(i + k) % len(tones)])
                    else:
                        f.quad(*face, tones[i % len(tones)])
                else:
                    f.tri(prev[j], pts[j], pts[j + 1], rng.choice(tones))
                    f.tri(prev[j], pts[j + 1], prev[j + 1], rng.choice(tones))
        if i in (0, 16):
            for a, b in pairwise(pts[1:]):
                f.tri(pts[0], a if i else b, b if i else a, rng.choice(tones))
        prev = pts
    inscription(f)
    f.box(0, 0.27, 0.15, 19.5, 0.38, 4.97, "#705f4b")
    f.box(0, 0.32, 0.19, 19.24, 0.4, 4.8, "#576534")
    for s in (-1, 1):
        f.box(s * 9.72, 0.34, 0.13, 0.34, 0.48, 5.14, STONE)
        f.box(0, 0.35, 0.19 + s * 2.47, 19.58, 0.49, 0.28, STONE)
    if f.detail:
        for i in range(-12, 13):
            f.face(0.77 * i, 0.34, 2.827, 0.025, 0.41, "#8c8479")
        # Fine broken veins follow the bedding of the pale limestone.
        for j, level in enumerate((0.94, 1.41, 2.31, 2.83)):
            last = None
            for i in range(52):
                x = (i - 25.5) * 0.316
                y = level + 0.096 * sin(i * 0.51 + j) + 0.085 * sin(i * 0.916) + 0.052 * sin(i * 3)
                pts = (x, y, 1.552), (x, y + 0.026 + 0.014 * cos(i), 1.552)
                if last and (i + 7 * j) % 15 > 4:
                    f.quad(*last, pts[1], pts[0], "#86837c")
                last = pts
        for i in range(54):
            x = (i - 26.5) * 0.348
            f.m.crown(*f.p(x, 0.71, 2.17), 0.41, 0.52, rng.choice(("#668241", "#58773b", "#80943d")), 4)
        for s in (-1, 1):
            for j in range(8):
                x = s * (9.61 + 0.13 * j)
                f.box(x, 0.91, -0.21, 0.068, 1.55, 1.19, "#a8a89f")
                f.box(x, 1.72, -0.21, 0.09, 0.09, 1.23, "#d4d3c6")
    else:
        f.box(0, 0.71, 2.01, 19.22, 0.47, 0.75, "#849539")


def entrance_garden(f):
    """The low interlocking burgundy and lime hedges in the opening frame."""
    rng = Random(120)
    f.box(0, 0.25, 110.94, 12.8, 0.26, 27.12, STONE)
    f.box(0, 0.47, 110.94, 12.26, 0.24, 26.74, "#513c32")
    # Contours are sampled once and shared between colour bands.
    n = 30 if f.detail else 8

    def slice_at(t):
        x = 6.13 * t
        curl = cos(t * pi)
        return [
            (x, y, z)
            for y, z in [
                (0.73, 97.57),
                (0.87, 99.75 - 0.51 * curl),
                (0.91, 101.41 - 0.66 * curl),
                (0.79, 104.64 + 2.51 * curl),
                (0.97, 105.4 + 2.46 * curl),
                (0.91, 106.84 + 2.57 * curl),
                (0.76, 107.37 + 2.65 * curl),
                (0.78, 116.25 - 2 * curl),
                (0.98, 117.6 - 2 * curl),
                (0.88, 119.11 - 1.78 * curl),
                (0.81, 124.31),
            ]
        ]

    purple = ("#6b4245", "#693942", "#734344")
    green = ("#517737", "#65903c", "#79963c")
    for i in range(n):
        a, b = (slice_at(2 * j / n - 1) for j in (i, i + 1))
        for j, palette in enumerate(
            [
                green,
                green,
                ("#64833e", "#517538"),
                ("#a1bc3c", "#a7bd42"),
                purple,
                green,
                purple,
                green,
                green,
                purple,
            ]
        ):
            f.quad(a[j], a[j + 1], b[j + 1], b[j], rng.choice(palette))
            if f.detail:
                # Scatter shallow sprays of foliage above the continuous hedge.
                for k in range(2):
                    t = rng.uniform(0.05, 0.95)
                    x, y, z = (u + t * (v - u) for u, v in zip(a[j], a[j + 1]))
                    r = rng.uniform(0.16, 0.35)
                    crown = (x + 0.11, y + rng.uniform(0.06, 0.16), z)
                    color = rng.choice(palette)
                    base = [(x - r, y, z), (x, y - 0.06, z + r), (x + r, y, z), (x, y - 0.05, z - r)]
                    for index, point in enumerate(base):
                        f.tri(point, base[index - 1], crown, color)
        for j in (0, -1):
            f.quad(a[j], b[j], (b[j][0], 0.49, b[j][2]), (a[j][0], 0.49, a[j][2]), "#493738")
    for s in (-1, 1):
        for a, b in pairwise(slice_at(s)):
            f.quad(a, b, (b[0], 0.49, b[2]), (a[0], 0.49, a[2]), "#504337")
    for z in (100.55, 114):
        # Round topiary rises out of the inner lobe of each scroll.
        count = 16 if f.detail else 6
        if f.detail:

            def outline(k, r, h, *, z=z, count=count):
                angle = k * 2 * pi / count
                return (3.47 * cos(angle) * r, h, z + 1.9 * sin(angle) * r)

            # Wrap both edges of the clipped border down to the planting bed.
            for j in range(count):
                for a, y, b, h, color in (
                    (0.79, 0.65, 0.79, 1.044, "#3b5c33"),
                    (0.79, 1.044, 1.32, 1.044, "#547439"),
                    (1.32, 1.044, 1.424, 1.016, "#99b432"),
                    (1.424, 1.016, 1.424, 0.65, "#647a31"),
                ):
                    f.quad(
                        outline(j, a, y),
                        outline(j + 1, a, y),
                        outline(j + 1, b, h),
                        outline(j, b, h),
                        color,
                    )
        for j in range(count):

            def point(k, t, *, z=z, count=count):
                a = k * 2 * pi / count
                return (2.86 * cos(a) * cos(t), 0.75 + 0.82 * sin(t), z + 1.74 * sin(a) * cos(t))

            levels = [0, 0.43, 0.8, 1.23] if f.detail else [0, 0.78]
            for a, b in pairwise(levels):
                f.quad(point(j, a), point(j + 1, a), point(j + 1, b), point(j, b), purple[j % 3])
            f.tri(point(j, levels[-1]), point(j + 1, levels[-1]), (0, 1.57, z), purple[j % 3])


def gatehouse(f):
    """Low gate pavilions flanking the stone, with angled window heads."""
    f.box(0, 1.79, 0, 4.86, 3.32, 6.27, "#c8c1b6")
    f.box(0, 2.16, 0, 4.98, 1.93, 6.41, "#34556a")
    f.box(0, 3.46, 0, 5.39, 0.54, 6.88, "#e2ded1")
    if not f.detail:
        return
    f.box(0, 0.45, 0, 5.01, 0.65, 6.43, "#8c8980")
    f.box(0, 3.78, 0, 5.48, 0.1, 6.95, "#b2b0ac")
    for side, width, d in [
        (f, 4.98, 3.22),
        (f.at(0, 0, pi), 4.98, 3.22),
        (f.at(0, 0, pi / 2), 6.41, 2.51),
        (f.at(0, 0, -pi / 2), 6.41, 2.51),
    ]:
        for i in range(7):
            side.beam(width * (i / 6 - 0.5), 2.18, d - 0.08, 0.086, 1.99, 0.14, "#8ea5ae")
        side.face(0, 2.64, d + 0.03, width, 0.077, FRAME)
        side.beam(0, 1.21, d - 0.04, width, 0.11, 0.23, "#dfddd1")
    f.face(0, 3.47, 3.462, 1.48, 0.4, "#4b6177")


def approach(f):
    f.box(0, 0.045, 109, 34, 0.13, 54, "#d6ccb5")
    entrance_garden(f)
    if f.detail:
        garden_path(f)
    # The cross street connects to the east and west tree-lined road.
    f.tile(0, 0.153, 85.77, 34, 6.4, "#777575")
    for s in (-1, 1):
        lane = ((88.97, 10.41, 15.05), (98, 10.41, 15.05), (105, 6.69, 13.78), (134, 6.69, 13.78))
        for (z, a, b), (Z, c, d) in pairwise(lane):
            f.quad((s * a, 0.152, z), (s * c, 0.152, Z), (s * d, 0.152, Z), (s * b, 0.152, z), "#777575")
            if f.detail:
                for p, q in [(a + 0.19, c + 0.19), (b - 0.31, d - 0.31)]:
                    f.quad(
                        (s * p, 0.184, z),
                        (s * q, 0.184, Z),
                        (s * (q + 0.12), 0.184, Z),
                        (s * (p + 0.12), 0.184, z),
                        "#eebb43",
                    )
        f.box(s * 18, 0.14, 110, 6, 0.2, 50, GRASS)
        gatehouse(f.at(s * 17.78, 94.31))
        for z in range(89, 135, 7):
            if z != 96:
                f.tree(s * 18, z, 8.6 + cos(z), 0.24)
            f.tree(s * 25, z, 9.3 + sin(z), 0)
            if f.detail and z % 2:
                lamp(f, s * 14.1, z)
        if f.detail:
            f.tile(s * 5.78, 0.192, 82.79, 6.42, 0.116, "#efc04e")
            f.tile(s * 5.08, 0.192, 88.69, 10.16, 0.116, "#efc04e")
            for j in range(7):
                f.tile(s * (10.9 + j * 0.604), 0.196, 89.99, 0.37, 1.78, "#eeeade")
                f.tile(s * 10.75, 0.196, 83.42 + 0.816 * j, 2.63, 0.39, "#eeeade")
            f.tile(s * 12.7, 0.184, 96.03, 0.17, 2.5, "#f6f2e5")
            for sign in (-1, 1):
                x = s * 12.7
                f.quad(
                    (x, 0.186, 94.77),
                    (x + sign * 0.68, 0.186, 93.94),
                    (x + sign * 0.83, 0.186, 94.06),
                    (x, 0.186, 95.08),
                    "#f6f2e5",
                )
                f.tri(
                    (x + sign * 1.22, 0.186, 93.49),
                    (x + sign * 0.94, 0.186, 94.49),
                    (x + sign * 0.35, 0.186, 93.97),
                    "#f6f2e5",
                )
    f.box(0, 0.125, 128.4, 12.24, 0.23, 6.84, STONE)
    f.box(0, 0.25, 128.4, 11.8, 0.19, 6.45, GRASS)


def lamp(f, x, z):
    for y, r, h, c in [
        (0.48, 0.23, 0.74, STONE),
        (2.62, 0.1, 4.1, "#465461"),
        (4.73, 0.27, 0.14, "#465461"),
        (5.09, 0.24, 0.58, "#fff2c8"),
        (5.42, 0.31, 0.12, "#465461"),
    ]:
        f.m.cyl(*f.p(x, y, z), r, h, c, 6)


def plaza(f):
    paving(f)
    for s in (-1, 1):
        for start, end in ((12, 28), (33, 46), (50, 72)):
            z = (start + end) / 2
            contact(f, s * 26, z, 5.51, end - start, 0.144)
            f.box(s * 26, 0.23, z, 5.52, 0.28, end - start, STONE)
            f.box(s * 26, 0.38, z, 5.03, 0.23, end - start - 0.5, GRASS)
            for i in range(start + 3, end, 6):
                f.tree(s * 26, i, 10.4 + sin(i), 0.495)
            if f.detail:
                lamp(f, s * 22.9, start + 1)
        contact(f, s * 15, 13, 10.4, 2.8, 0.155)
        f.box(s * 15, 0.21, 13, 10.4, 0.19, 2.8, STONE)
        f.box(s * 15, 0.48, 13, 9.9, 0.45, 2.2, LEAF)
        f.tree(s * 19, 13, 9.65, 0.705)
        f.tree(s * 16.45, 14, 7.45, 0.705)
        if f.detail:
            for z in (23, 36, 49, 62):
                book(f.at(s * 21.84, z, s * pi / 2))
        # Keep the view from the pool across the west bridge to Dezhong open.
        ginkgo(f.at(-17.15, 80.6) if s < 0 else f.at(16.43, 76.1), s)
    approach(f)
    # The flag terrace sits between the paving inset and the north bank.
    flag_platform(f.at(0, 69.61, lift=NORTH_RISE))
    pool = f.at(0, 76.45)
    fountain(pool)
    sculpture(pool)
    monument(f.at(0, 94.35))
    main_building(f)


def gallery(f, width, floors, columns, outer=False, *, planted=False, front_z=2.23):
    """Open stacked corridors linking the stair towers."""

    def run(y, z, h, d, color, *, top=True, bottom=True):
        # Both ends enter the stair towers. Omit their sealed caps.
        for sign in (-1, 1):
            f.face(0, y, z + sign * d / 2, width, h, color)
        if top:
            f.tile(0, y + h / 2, z, width, d, color)
        if bottom:
            f.tile(0, y - h / 2, z, width, d, color)

    h = floors * 3.66
    post = 3.34 if planted else h
    contact(f, 0, 0, width, 5.94, 0.113)
    run(0.19, 0, 0.22, 5.91, STONE, bottom=False)
    # Floor and roof slabs close the ends of each post.
    for i in range(columns + 1):
        x = width * (i / columns - 0.5)
        for z, w, c in [(front_z, 0.43, TRIM if planted else LIGHT), (-2.23, 0.56, BRICK)]:
            if z < 0 and not outer:
                continue
            for sign in (-1, 1):
                f.face(x, post / 2, z + 0.25 * sign, w, post, c)
                u = x + w / 2 * sign
                f.quad(
                    (u, 0, z - 0.25),
                    (u, 0, z + 0.25),
                    (u, post, z + 0.25),
                    (u, post, z - 0.25),
                    c,
                )
    for i in range(1, floors + 1):
        y = i * 3.66
        run(y - 0.16, 0, 0.32, 5.6, TRIM, top=i < floors)
        if i < floors and not (planted and f.detail):
            run(y + 0.5, 2.34, 1, 0.35, BRICK, bottom=False, top=not f.detail)
            if f.detail:
                run(y + 1, 2.34, 0.13, 0.49, STONE)
            if outer:
                run(y + 0.5, -2.34, 1, 0.35, SHADE, bottom=False, top=not f.detail)
                if f.detail:
                    run(y + 1, -2.34, 0.13, 0.49, STONE)
        if f.detail and i < floors and not planted:
            f.tile(0, y + 0.022, 0, width, 4.24, "#b7a38c")
            for j in range(columns):
                f.face(
                    width * ((j + 0.5) / columns - 0.5),
                    y + 0.53,
                    2.54,
                    width / columns - 0.82,
                    0.56,
                    SHADE,
                )
    run(h + 0.09, 0, 0.18, 5.73, "#b7ae9b")
    if f.detail:
        for s in (-1, 1):
            run(h + 0.28, s * 2.72, 0.26, 0.21, STONE, bottom=False)
        for j in range(1, columns):
            f.tile(width * (j / columns - 0.5), h + 0.214, 0, 0.085, 5.24, "#968b7c")


def classrooms(f, light_roof, *, row):
    # Six classroom divisions per wing, long gallery on the opposite face.
    planted = row < 2
    f.box(0, 9.16, 0.92, 44.6, 18.32, 9.17, BRICK, cap_top=False, cap_bottom=False)
    f.box(0, 0.42, 1, 44.8, 0.79, 9.49, SHADE, cap_bottom=False)
    f.box(0, 0.23, 0, 45.6, 0.29, 13.6, "#bcb19e", cap_bottom=False)
    contact(f, 0, 0, 45.15, 13.46, 0.117)
    f.shade(-0.21, 18.2, 5.536, 43.92, 0.64, "#874339")
    # Set middle-wing columns behind the white rail, clear of both stair flights.
    gallery(f.at(0, -6.37, pi), 44.5, 5, 8, planted=planted, front_z=1.55 if row == 1 else 2.23)
    back = f.at(0, 0, pi)
    for i in range(5):
        y = 2.04 + i * 3.66
        f.beam(0, y - 1.48, 5.51, 44.53, 0.19, 0.44, TRIM)
        f.shade(-0.09, y - 1.57, 5.531, 44.08, 0.42)
        for j in range(6):
            x = (j - 2.5) * 7.22
            if not f.detail:
                f.face(x, y, 5.545, 5.92, 2.13, GLASS)
                continue
            # Repeated window bays share a projecting sill and a single shadow edge.
            f.face(x, y, 5.56, 5.92, 2.13, SKY if (i + j) % 3 else "#497787")
            f.face(x, y + 0.98, 5.6, 5.92, 0.17, "#304a5b")
            f.face(x, y + 0.54, 5.64, 5.92, 0.072, FRAME)
            for dx in (-1.48, 0, 1.48):
                f.face(x + dx, y, 5.68, 0.072, 2.11, FRAME)
            f.face(x, y - 1.11, 5.83, 6.15, 0.15, STONE)
            f.tile(x, y - 1.035, 5.67, 6.15, 0.32, STONE)
            if i or not planted:
                back.face(x, y, 3.73, 5.61, 2.31, "#375565")
                back.face(x, y + 0.59, 3.78, 5.61, 0.075, FRAME)
                back.face(x, y, 3.8, 0.09, 2.31, FRAME)
    for j in range(7):
        # The roof slab encloses the top of each pier.
        f.beam((j - 3) * 7.22, 9.62, 5.49, 0.61, 17.32, 0.53, LIGHT, cap_top=False)
        if j < 6 and f.detail:
            f.face((j - 3) * 7.22 + 0.47, 9.3, 5.529, 0.36, 16.6, SHADE)
    # The lighter roof strips still share the slate front edge in the maps.
    roof(f, 45.2, 12.71, 18.54, 1.4, "#c5d0d3" if light_roof else ROOF, spacing=2.4)
    f.face(0, 18.42, 6.393, 45.2, 0.216, "#40576c")
    if f.detail:
        for j in range(7):
            x = (j - 3) * 7.22
            f.face(x - 0.24, 9.56, 6.051, 0.12, 17.23, "#df9472")
            f.face(x + 0.24, 9.56, 6.051, 0.13, 17.23, "#a4523e")
        for j in range(6):
            f.face((j - 2.5) * 7.22, 17.51, 5.642, 5.91, 0.16, "#7299a1")


def bridge_landing(f, direction):
    """Recess the three entrances into the south end of the stair's outside wall."""
    a, b = 2.84, 5.54
    for low, high in ((-6.55, a), (b, 6.55)):
        f.box(0, 9.8, direction * (low + high) / 2, 8.43, 19.6, high - low, BRICK)
    mid = direction * (a + b) / 2
    f.box(-0.81, 9.8, mid, 6.81, 19.6, b - a, SHADE)
    base = 0
    for level in (2, 3, 4):
        floor = 3.66 * level
        f.box(3.405, (base + floor) / 2, mid, 1.62, floor - base, b - a, BRICK)
        f.tile(3.4, floor + 0.019, mid, 1.62, b - a, STONE)
        base = floor + 2.74
        if f.detail:
            portal = f.at(2.595, mid, -pi / 2)
            portal.face(0, floor + 1.38, 0.036, 2.58, 2.71, "#394352")
            portal.face(0, floor + 2.45, 0.071, 2.49, 0.36, SKY)
            portal.beam(0, base + 0.075, 1.59, 2.92, 0.16, 0.22, TRIM)
    f.box(3.405, (base + 19.6) / 2, mid, 1.62, 19.6 - base, b - a, BRICK)


def named_stair(side, index):
    """Use the Dezhong sign layout on the other two teaching blocks."""
    # Project the stair bay beyond the paired classroom windows. The upper
    # landing is blind, with the lettering to the right of the lower windows.
    side.face(0, 10.27, 4.24, 13.1, 18.41, "#eba682")
    side.beam(-3.4, 9.81, 4.21, 6.3, 19.4, 0.74, "#f4b48e")
    side.tile(-3.4, 19.53, 4.59, 6.33, 0.79, TRIM)
    court_name(side.at(-1.48, 4.95), index)
    for i in range(5):
        y = 2.33 + i * 3.66
        if i < 4:
            window(side, -3.33, y, 4.95, 1.48, 2.05, 2, "#4197a6")
            side.face(-3.33, y + 1.08, 5.06, 1.67, 0.12, TRIM)
        for x in (1.41, 4.29):
            window(side, x, y, 4.25, 2.36, 1.12, 3)
    if side.detail:
        side.face(-5.61, 10.22, 5, 0.087, 18.46, TRIM)
        side.face(0.06, 10.22, 4.27, 0.61, 18.45, "#aa6049")
    # The overview omits the raised coping, so its posts reach the roof slab.
    rail_count = 20 if side.detail else 10
    base = 20.19 if side.detail else 19.91
    side.face(0, 20.67, 4.08, 12.6, 0.055, "#869493")
    for j in range(rail_count + 1):
        x = 12.6 * (j / rail_count - 0.5)
        side.face(x, (20.67 + base) / 2, 4.08, 0.035, 20.67 - base, "#9da8a6")


def stairs(f, bridge_end, exposed, name_index=None):
    """Recessed slit glazing and raised end bays at the ends of each block."""
    side = f.at(0, 0, -pi / 2)
    if name_index == 0:
        dezhong_elevation(side)
    elif bridge_end:
        bridge_landing(f, bridge_end)
    else:
        f.box(0, 9.8, 0, 8.43, 19.6, 13.1, BRICK, cap_top=False, cap_bottom=False)
    contact(f, 0, 0, 8.61, 13.44, 0.114)
    if name_index != 0:
        f.box(0, 0.58, 0, 8.66, 1, 13.28, SHADE, cap_bottom=False)
        f.box(0, 19.62, 0, 8.72, 0.27, 13.53, TRIM)
        f.box(0, 19.82, 0, 8.22, 0.22, 13.03, "#bfb39e", cap_bottom=False)
        if f.detail:
            f.tile(0, 19.956, 0, 7.81, 12.79, "#ac9f8f")
            for s in (-1, 1):
                # Only the top, inner and outer faces of the continuous coping are exposed.
                for edge, length, z in ((f.at(0, 0, pi / 2), 13.17, 4), (f, 7.87, 6.47)):
                    edge.tile(0, 20.205, s * z, length, 0.22, STONE)
                    for delta in (-0.11, 0.11):
                        edge.face(0, 20.03, s * z + delta, length, 0.35, STONE)
                f.tile(0, 19.99, s * 2.12, 7.73, 0.08, "#8f8678")
            f.tile(0, 19.99, 0, 0.1, 12.76, "#8f8678")
    for direction, face in ((1, f), (-1, f.at(0, 0, pi))):
        if direction != exposed:
            # These returns open into a covered gallery, behind its stacked landings.
            face.face(0, 9.2, 6.58, 5.4, 18.0, "#e6d9c4")
            for level in range(5 if f.detail else 0):
                face.face(0, 1.58 + 3.66 * level, 6.61, 1.7, 2.66, GLASS)
            continue
        face.shade(-0.09, 19.48, 6.586, 8.17, 0.42)
        face.beam(0.67, 10.05, 6.51, 4.42, 18.83, 0.51, LIGHT)
        face.face(0.67, 10.02, 7.07, 2.8, 16.31, SHADE)
        if f.detail:
            face.beam(-3.74, 9.96, 6.49, 0.78, 18.37, 0.39, "#c7735d")
            face.face(-3.24, 10.02, 6.62, 0.22, 18.06, SHADE)
            face.beam(0.67, 3.92, 6.98, 3.12, 0.17, 1.29, STONE)
            face.beam(0.67, 4.04, 6.98, 3.19, 0.079, 1.34, TRIM)
            face.face(0.67, 2.09, 7.32, 0.085, 2.71, FRAME)
        for level in range(5 if f.detail else 0):
            y = 2.86 + 3.55 * level
            window(face, 0.67, y, 7.1, 1.94, 2.48, 2)
            face.face(0.67, y - 1.31, 7.38, 2.27, 0.11, TRIM)
            face.tile(0.67, y - 1.255, 7.2, 2.27, 0.36, TRIM)
        if not f.detail:
            face.face(0.67, 10.02, 7.1, 1.94, 15.93, GLASS)
    # The opposite side of the stair is embedded in the classrooms.
    if name_index == 0:
        return
    if name_index is not None:
        named_stair(side, name_index)
    elif f.detail:
        for s in (-1, 1):
            side.beam(s * 6.11, 9.96, 4.19, 0.73, 18.37, 0.24, "#cc7358")
        x = 0 if bridge_end else 4.12
        side.face(x, 9.5, 4.229, 2.16, 17.61, SHADE)
        for s in (-1, 1):
            side.face(x + s * 1.14, 9.5, 4.247, 0.133, 17.7, TRIM)
        for i in range(5):
            side.face(x, 2.1 + 3.6 * i, 4.27, 1.8, 2.4, GLASS)
            side.face(x, 2.65 + 3.6 * i, 4.32, 1.8, 0.07, FRAME)
            side.face(x, 0.84 + 3.6 * i, 4.35, 2.09, 0.105, TRIM)
        if not bridge_end:
            # The square openings and tall white-edged recess are visible
            # on the exposed end walls in the oblique photograph.
            for i in range(4):
                for j in range(4):
                    side.face(
                        -3.52 + 1.41 * i, 10.3 + 1.67 * j, 4.26, 0.46, 0.54, "#65372f"
                    )
            side.beam(-1.39, 9.51, 4.21, 5.36, 0.38, 0.23, TRIM)


def east_entry(f):
    """Short covered entrance from the middle court, stopping before the drive."""
    # The two pale extensions with steps are visible in plan. The open
    # colonnade and canopy height follow the adjoining gallery module.
    f.box(0, 0.415, 0, 11.9, 0.83, 7.74, "#b2a38d")
    f.box(0, 0.86, 0, 12.05, 0.14, 7.86, STONE)
    f.box(0, 3.52, 0, 12.28, 0.26, 7.97, TRIM)
    f.box(0, 3.72, 0, 12.09, 0.16, 7.92, "#d4cbb7")
    for s in (-1, 1):
        for z in (-2.73, 2.94):
            f.box(s * 5.55, 2.16, z, 0.63, 2.54, 0.72, BRICK)
        f.box(s * 5.83, 3.86, 0, 0.21, 0.24, 7.92, STONE)
        if f.detail:
            f.box(s * 5.56, 1.27, 0, 0.32, 0.7, 5.55, BRICK)
            f.box(s * 5.56, 1.67, 0, 0.39, 0.095, 5.55, TRIM)
            f.tile(s * 1.98, 3.82, 0, 0.046, 7.77, "#b1a48f")
    for i in range(5):
        h = 0.92 - i * 0.174
        f.box(0, h / 2, 4.12 + 0.405 * i, 10.9, h, 0.405, STONE)
        if f.detail:
            f.face(0, h - 0.095, 4.34 + 0.405 * i, 10.9, 0.129, "#998b79")


def court(f, index):
    f.box(0, 0.042, 0, 62.53, 0.116, 86.2, "#dcd2bf")
    for j, z in enumerate((-35, 0, 35)):
        # Both long open galleries face the playing surface.
        flip = j == 0
        wing = f.at(0, z - 1.2 if flip else z + 1.2, pi if flip else 0)
        classrooms(wing, index == 0 or (index == 2 and j == 2), row=j)
        if j < 2:
            courtyard_gallery(wing.at(0, -6.37, pi), index, j)
        for s in (-1, 1):
            link = j == 0 and ((index == 1 and s == 1) or (index == 2 and s == -1))
            stairs(
                f.at(26 * s, z, 0 if s > 0 else pi), s if link else 0, s * (j - 1),
                name_index=index if j == 2 and s == 1 else None,
            )
            if f.detail:
                f.box(s * 24.5, 0.36, z + 7.9, 4.89, 0.52, 1.5, STONE)
    for s in (-1, 1):
        end_gallery(f.at(26 * s, -17.5, pi * s / 2), s)
        gallery(f.at(26 * s, 17.5, pi * s / 2), 22.09, 4, 4, True)
    if index == 1:
        for z in (-19.1, 17.5):
            east_entry(f.at(32.33, z, -pi / 2))
    sports_yard(f.at(0, -17.5), index)
    terrace(f.at(0, -17.5), wrap=index == 2)
    for s in (-1, 1):
        contact(f, s * 14.2, 17.4, 11.08, 12.71, 0.117)
        f.box(s * 14.2, 0.2, 17.4, 11.08, 0.21, 12.71, STONE)
        f.box(s * 14.2, 0.34, 17.4, 10.27, 0.16, 11.93, GRASS)
        f.tree(s * 14, 15.26, 7.29 + sin(index + s), 0.42)
        f.tree(s * 16, 20.44, 6.4, 0.42)
        f.box(s * 11.3, 0.64, 19.57, 1.8, 0.79, 6.53, LEAF)
        f.tile(s * 7, 0.14, 17.31, 0.56, 19.38, "#b8a795")
        if f.detail:
            for z in (11, 23.8):
                f.box(s * 14, 0.72, z, 4.16, 0.25, 0.76, "#996244")
                for dx in (-1.64, 1.64):
                    f.box(s * 14 + dx, 0.45, z, 0.36, 0.6, 0.61, STONE)
            for j in range(3):
                f.tile(s * (2.19 + j * 2), 0.144, 17.3, 0.058, 18.71, "#c4b69e")
    if f.detail:
        for j in range(9):
            f.tile(0, 0.146, 9.3 + j * 2, 12.8, 0.062, "#c4b69e")


def bridge_facade(f, edge, south):
    """Fold each course around the same corners as the soffit and roof."""
    sign = 1 if south else -1

    def strip(bottom, top, color, depth=0, lip=None):
        for (x, z), (u, v) in pairwise(edge):
            a, b = z + sign * depth, v + sign * depth
            c, d = (a, b) if lip is None else (z + sign * lip, v + sign * lip)
            f.quad((x, bottom, a), (u, bottom, b), (u, top, d), (x, top, c), color)

    # Opaque blue reflections enclose the full height on both sides.
    strip(6.88, 17.86, "#3e607b")
    for level in (2, 3, 4, 5):
        y = level * 3.66 - 0.44
        strip(y, y, "#b4aba0", 0, 0.28)
        strip(y, y + 0.18, "#f1e5d6", 0.28)
        strip(y + 0.18, y + 0.18, STONE, 0.28, 0.12)
        if level == 5:
            break
        strip(y + 0.18, y + 1.62, BRICK, 0.12)
        strip(y + 1.62, y + 1.62, SHADE, 0.12, 0)
        if f.detail:
            strip(y + 1.62, y + 1.69, "#364859", 0.05)
            strip(y + 3.39, y + 3.66, "#283e55", 0.027)
            if south:
                strip(y + 1.72, y + (2.48 if level > 2 else 2.1), "#8dbbd1", 0.035)
                strip(y + 1.81, y + 1.89, "#485568", 0.19)
                strip(y + 1.89, y + 1.94, "#cad3d4", 0.19)
    strip(18.04, 18.56, BRICK, 0.12)
    strip(18.56, 18.71, SHADE, 0.12)
    strip(18.71, 18.71, SHADE, 0.12, 0.29)
    strip(18.71, 19.12, BRICK, 0.29)
    strip(19.12, 19.12, LIGHT, 0.29, 0.05)
    strip(18.77, 19.12, SHADE, 0.05)


def bridge_windows(f, left, right, panes, south):
    """The pale panels are prints on the glass. Leave the diagonal returns bare."""
    step = (right - left) / panes
    for i in range(panes):
        x = left + (i + 0.5) * step
        if f.detail and i:
            f.face(x - step / 2, 12.37, 0.06, 0.11, 10.95, "#253e52")
        if not south:
            continue
        for level in (2, 3, 4):
            y = level * 3.66
            if f.detail:
                tint = "#567ea0" if (i + level) % 4 else "#6089a8"
                f.face(x, y + 2.19, 0.019, step - 0.13, 1.48, tint)
                # A sliver of reflected sky above the posters.
                a, b = x - step / 2 + 0.07, x + step / 2 - 0.07
                f.quad(
                    (a, y + 2.69, 0.044),
                    (b, y + 2.83, 0.044),
                    (b, y + 2.95, 0.044),
                    (a, y + 2.95, 0.044),
                    "#739bb5",
                )
            paper = "#c1e3f0" if (i + level) % 3 else "#b4daeb"
            f.face(x, y + (2.23 if level == 2 else 2.16), 0.085, step * 0.67, 1.04, paper)
            if f.detail:
                f.face(x, y + 1.29, 0.18, 0.052, 0.22, "#b8c5cc")


def north_bridge(west, east):
    """Three enclosed levels between the two northern stair towers."""
    x, _, z = west.p(30.215, 0, -30.18)
    u, _, v = east.p(-30.215, 0, -30.18)
    f = Frame(west.m, west.detail, (x + u) / 2, (z + v) / 2, atan2(v - z, u - x))
    half = hypot(u - x, v - z) / 2 + 0.14

    # The south photograph fixes the two setbacks. Depths and the hidden
    # north wall are estimates, tapering into the original stair landings.
    # South and north offsets, column lines and pane counts per straight run.
    runs = (
        (4.32, -1.64, (-16.96, -10.54, 0.98), (5, 8)),
        (2.62, -2.68, (2.96, 9.41), (5,)),
        (0.92, -3.82, (11.39, 17.21), (5,)),
    )
    sections = [(-half, 1.13, -2.67)]
    for front, back, stations, counts in runs:
        sections.extend(((stations[0], front, back), (stations[-1], front, back)))
        # Keep the long bay spanning the lane near x=399 free of columns.
        for (a, b), panes in zip(pairwise(stations), counts, strict=True):
            bridge_windows(f.at(0, front), a + 0.13, b - 0.78, panes, True)
            bridge_windows(f.at(0, back, pi), 0.78 - b, -a - 0.13, panes, False)
            mid = b - 0.39
            for s, z in ((1, front), (-1, back)):
                f.box(mid, 8.93, z - s * 0.22, 0.77, 17.86, 0.86, BRICK)
                f.box(mid, 0.31, z - s * 0.22, 0.89, 0.62, 0.98, STONE)
            f.box(mid, 6.68, (front + back) / 2, 0.72, 0.42, front - back, SHADE)

    sections.append((half, 0.92, -2.67))
    for (a, front, back), (b, end, rear) in pairwise(sections):
        f.quad(
            (a, 6.88, back),
            (b, 6.88, rear),
            (b, 6.88, end),
            (a, 6.88, front),
            "#b6aa99",
        )
        f.quad(
            (a, 18.77, front + 0.05),
            (b, 18.77, end + 0.05),
            (b, 18.77, rear - 0.05),
            (a, 18.77, back - 0.05),
            "#d4cbb7",
        )
    for south in (True, False):
        bridge_facade(f, [(x, front if south else back) for x, front, back in sections], south)


def admin_joint(m, detail):
    """Short enclosed return from the administration building to the middle court."""
    f = Frame(m, detail, 325.24, 460.65, 0.075)
    f.box(0, 9.55, 0, 3.64, 19.1, 11.48, BRICK)
    f.box(0, 19.17, 0, 3.86, 0.31, 11.82, TRIM)
    f.box(0, 19.38, 0, 3.54, 0.15, 11.46, STONE)
    for g in (f, f.at(0, 0, pi)):
        for level in range(5):
            y = level * 3.66 + 2.12
            window(g, 0, y, 5.74, 1.74, 2.17, 2)
            g.beam(0, y - 1.19, 5.74, 2.4, 0.12, 0.23, TRIM)


def build(m, zone, detail):
    if zone == "plaza":
        plaza(Frame(m, detail, 291, 458, 0.035))
    elif zone == "courts":
        courts = [Frame(m, detail, x, z, 0.075) for x, z in ((226, 489), (354, 498), (452, 506))]
        for i, f in enumerate(courts):
            court(f, i)
        admin_joint(m, detail)
        north_bridge(courts[1], courts[2])
