"""West-facing library and the garden at Zhengben Academy.

The campus map identifies this as the library. The circular window, shading
fins, lettering and sculpture follow the west-facing photographs.
"""

import itertools
from math import atan2, cos, pi, sin, tau
from random import Random

from facade import Frame
from mesh import tint

from .academy_hall import academy_hall
from .garden import pond_life, stone_bank
from .garden_bust import garden_bust
from .garden_gate import garden_wall
from .garden_planting import (
    crevice_plants,
    gate_crossing,
    path_lamp,
    pond_walk,
    wooded_bank,
)
from .landscape import BRICK, CREAM, WINDOW


def flat_roof(f, width, depth, height):
    """Pale inset deck behind brick parapets with light coping."""
    f.tile(0, height + 0.04, 0, width, depth, "#c9d5ce")
    if f.detail:
        for i in range(1, round(width / 3)):
            x = width * (i / round(width / 3) - 0.5)
            f.tile(x, height + 0.073, 0, 0.084, depth - 0.8, "#abb9b3")
        for j in range(1, round(depth / 3)):
            z = depth * (j / round(depth / 3) - 0.5)
            f.tile(0, height + 0.077, z, width - 0.8, 0.084, "#abb9b3")
        for sign in (-1, 1):
            f.tile(0, height + 0.09, sign * (depth / 2 - 0.67), width - 0.8, 0.48, "#96a5a4")
            f.tile(sign * (width / 2 - 0.67), height + 0.09, 0, 0.48, depth - 1.82, "#96a5a4")
    for side in (-1, 1):
        for wall, length in (
            (f.at(0, side * (depth - 0.4) / 2), width),
            (f.at(side * (width - 0.4) / 2, 0, pi / 2), depth - 0.8),
        ):
            wall.box(0, height + 0.48, 0, length, 1, 0.4, "#945a48")
            wall.tile(0, height + 1.02, 0, length + 0.08, 0.58, CREAM)


def reading_wing(f, side):
    """East–west reading rooms. Only the outer long wall has uninterrupted bays."""
    f.box(0, 9.6, 0, 40, 19.2, 14.2, BRICK)
    flat_roof(f, 40, 14.2, 19.2)
    for wall, width, sign in ((f, 38, side), (f.at(-13.6, 0), 10, -side)):
        for level in range(4):
            y = 2.92 + 4.53 * level
            wall.face(0, y, 7.16 * sign, width, 2.74, WINDOW)
            wall.face(0, y - 1.39, 7.19 * sign, width + 0.1, 0.3, CREAM)
            if f.detail:
                wall.face(0, y + 0.55, 7.21 * sign, width, 0.11, "#b4c6c4")
                wall.tile(0, y - 1.22, 7.37 * sign, width + 0.1, 0.54, CREAM)
                wall.face(0, y + 1.4, 7.2 * sign, width, 0.16, "#713f33")
        bays = round(width / 2)
        for i in range(1, bays):
            x = width * (i / bays - 0.5)
            pier = i in (2, bays - 2) and width > 10
            if pier or not i % 2:
                wall.face(x, 9.55, 7.29 * sign, 0.97 if pier else 0.29, 18.96, BRICK)
            elif f.detail:
                for level in range(4):
                    wall.face(x, 2.92 + 4.53 * level, 7.24 * sign, 0.13, 2.72, CREAM)
    end = f.at(20, 0, -pi / 2)
    end.face(0, 9.6, 0.08, 6.5, 17.7, CREAM)
    end.face(0, 9.6, 0.12, 5.1, 17.7, WINDOW)
    for i in range(1, 4):
        end.face(0, 4.53 * i, 0.17, 5.24, 0.45, BRICK)


# The west elevation has two different planes of glass. The foyer and its
# canopy stand out in front of the circular reading-room window.
MULLION = "#a6b6b3"
LIMESTONE = "#efece0"
TINT = ("#2b4852", "#235f69", "#25818a", "#61a2a8")


class Facade(Frame):
    def glazing(self, x, y, z, w, h, nx, ny, shades=TINT):
        if not self.detail:
            self.face(x, y, z, w, h, shades[len(shades) // 2])
            return
        self.face(x, y, z, w, h, MULLION)
        for j in range(ny):
            yy = y + h * ((j + 0.5) / ny - 0.5)
            tone = shades[len(shades) * j // ny]
            self.face(x, yy, z + 0.035, w - 0.095, h / ny - 0.085, tone)
            for i in range(nx):
                if (i + j) % 3 == 1:
                    self.face(
                        x + w * ((i + 0.5) / nx - 0.5),
                        yy,
                        z + 0.055,
                        w / nx - 0.09,
                        h / ny - 0.085,
                        tint(tone, "#96c6d2", 0.16),
                    )
        for i in range(1, nx):
            self.face(x + w * (i / nx - 0.5), y, z + 0.07, 0.069, h, MULLION)

    def circle(self):
        rings = []
        n = 48 if self.detail else 14
        for r, z in [(2.22, 0.3), (2.22, 0.8), (1.94, 0.8), (1.94, 0.36)]:
            rings.append([self.p(r * cos(i * tau / n), 14.43 + r * sin(i * tau / n), z) for i in range(n)])
        for a, b, color in zip(rings, rings[1:], ("#a2826a", LIMESTONE, "#776657")):
            self.m.band(a, b, color)
        if self.detail:
            # A narrow inner reveal catches light below the round opening.
            for i in range(n):
                a, b = tau * i / n, tau * (i + 1) / n
                self.quad(
                    *[
                        (r * cos(t), 14.43 + r * sin(t), 0.63)
                        for r, t in ((1.94, a), (1.94, b), (1.86, b), (1.86, a))
                    ],
                    "#cfdbd6" if i >= n // 2 else "#546268",
                )
                if i % 3 == 0:
                    self.quad(
                        *[
                            (r * cos(t), 14.43 + r * sin(t), 0.822)
                            for r, t in ((1.95, a), (1.95, a + 0.015), (2.21, a + 0.015), (2.21, a))
                        ],
                        "#b1ada5",
                    )
        center = self.p(0, 14.43, 0.36)
        for i in range(n):
            self.m.tri(rings[-1][i - 1], rings[-1][i], center, "#3b4b51")
        if self.detail:
            for i in range(-2, 3):
                chord = 2 * (1.94**2 - (i * 0.74) ** 2) ** 0.5
                self.face(i * 0.74, 14.43, 0.43, 0.084, chord, MULLION)
                self.face(0, 14.43 + i * 0.74, 0.45, chord, 0.085, MULLION)

    def upper_hall(self, depth):
        self.box(0, 10.14, -depth / 2, 22, 20.28, depth, BRICK)
        flat_roof(self.at(0, -depth / 2), 22, depth, 20.28)
        for side in (-1, 1):
            self.glazing(
                side * 7.49,
                15.05,
                0.07,
                5.94,
                9.62,
                5,
                8,
                ("#23545f", "#187580", "#258a91", "#4f9ba2", "#aec8c7"),
            )
            self.beam(side * 4.31, 15.92, 0, 0.78, 10.95, 0.49, "#a95741")
            if self.detail:
                for y in (13.1, 13.36, 17.28, 17.54, 19.1):
                    self.face(side * 7.49, y, 0.19, 5.95, 0.085, "#344850")
        self.box(0, 16.05, 0.1, 7.87, 10.93, 0.4, "#af5a40")
        self.circle()
        if self.detail:
            nameplate(self, "图書館", 0.046, 18.39, 0.34, 1.48, "#62352c")
            nameplate(self, "图書館", 0, 18.46, 0.41, 1.48)
        rear = self.at(0, -depth, pi)
        rear.face(0, 10, 0.08, 17.8, 17.8, WINDOW)
        for i in range(-6, 7):
            rear.face(i * 1.39, 10, 0.14, 0.24, 17.8, CREAM)

    def end_wall(self, x):
        # Eleven projecting fins continue past the parapet on each end.
        self.glazing(x, 11.07, 1.24, 12, 15.58, 1, 12, ("#1b4750", "#195360", "#206670", "#237884"))
        for i in range(-5, 6):
            self.beam(x + i, 12.45, 1.18, 0.253, 18.46, 0.48, LIMESTONE)
            if self.detail:
                self.face(x + i + 0.21, 11.07, 1.325, 0.18, 15.54, "#213f46")
                self.face(x + i - 0.081, 12.45, 1.688, 0.045, 18.46, "#fffef2")
                for y in (6.31, 10.23, 14.09, 17.99, 20.28):
                    self.face(x + i, y, 1.687, 0.25, 0.048, "#adaea5")
        if self.detail:
            for y in (6.3, 10.22, 14.08, 17.98):
                for dy in (0, 0.26, 0.57):
                    self.face(x, y + dy, 1.36, 11.95, 0.069, MULLION)
            for s in (-1, 1):
                self.box(x + s * 6.18, 20.39, 0.97, 0.13, 0.46, 0.16, "#4d5250")
                self.box(x + s * 6.18, 20.72, 1, 0.54, 0.48, 0.3, "#565f5f")
                self.face(x + s * 6.18, 20.72, 1.17, 0.38, 0.34, "#cbcdb8")
        self.beam(x, 3.18, 1.19, 14.2, 0.25, 0.56, LIMESTONE)
        self.beam(x, 1.54, 1.19, 14.2, 3.06, 0.16, "#9a8773")
        if self.detail:
            for i in range(-5, 6):
                self.face(x + i, 1.54, 1.37, 0.035, 3.0, "#70655d")
            for i in range(1, 4):
                self.face(x, i * 0.77, 1.39, 14.18, 0.04, "#827364")
            # Roof aerials sit behind the two parapet lights.
            for dx, h in ((-2, 1.85), (0.6, 2.56), (3.7, 1.69)):
                self.box(x + dx, 19.25 + h / 2, -0.34, 0.086, h, 0.086, "#717673")
                self.box(x + dx, 18.8 + h, -0.34, 0.24, 0.86, 0.2, "#bec3c0")

    def canopy(self):
        self.beam(0, 6.71, 0, 10.36, 0.18, 3.63, "#a6c5c1")
        self.face(0, 6.57, 3.66, 10.49, 0.18, "#607376")
        if self.detail:
            for z in (0.34, 1.37, 2.4, 3.43):
                self.box(0, 6.47, z, 10.3, 0.43, 0.099, "#859599")
            for i in range(-4, 5):
                self.box(i * 1.265, 6.43, 1.89, 0.105, 0.55, 3.55, "#687a7d")
            self.face(0, 6.76, 3.706, 10.52, 0.086, "#e0e3d9")
            for i in range(-4, 4):
                x = (i + 0.5) * 1.265
                self.tile(x, 6.828, 1.82, 1.15, 3.44, "#90bcc2" if i % 2 else "#a2ced2")
                self.tile(x, 6.594, 1.82, 0.24, 1.5, "#fff4cf")

    def entrance(self, setback):
        for side in (-1, 1):
            x = side * 18.1
            reading_wing(self.at(x, -18.8, -pi / 2), side)
            self.end_wall(x)
        self.box(0, 5.48, -setback / 2, 22, 10.96, setback, BRICK)
        self.tile(0, 11.01, -setback / 2, 22, setback, "#7c8580")
        self.box(0, 11.12, -0.16, 22, 0.43, 0.32, "#aa5b45")
        self.tile(0, 11.36, -0.14, 22, 0.54, LIMESTONE)
        self.glazing(0, 8.29, 0.061, 8.73, 3.52, 8, 3, ("#203a43", "#234953", "#30656b"))
        self.glazing(0, 4.82, 0.06, 8.73, 3.18, 1, 1, ("#152d34",))
        for side in (-1, 1):
            self.glazing(
                side * 6.62, 6.61, 0.06, 3.03, 6.88, 3, 7, ("#1a3f47", "#1e4f57", "#284957", "#2d666e")
            )
            self.beam(side * 4.74, 7.36, 0, 0.75, 8.49, 0.25, "#af5d47")
            self.beam(side * 9.6, 7.41, 0, 2.8, 8.42, 0.21, BRICK)
            if self.detail:
                for i in range(1, 15):
                    self.face(side * (5.14 + i * 0.2), 4.82, 0.159, 0.024, 3.09, "#5f8589")
                for i in range(3):
                    x = side * (1.14 + i * 1.06)
                    self.face(x, 4.54, 0.15, 0.087, 2.64, MULLION)
                    self.face(x + side * 0.53, 4, 0.23, 1.02, 0.085, "#c24931")
                self.box(side * 1.31, 4.44, 0.24, 0.055, 0.65, 0.102, LIMESTONE)
                self.face(side * 4.75, 4.98, 0.285, 0.67, 0.48, "#187691")
        if self.detail:
            for x, w in ((-9.61, 2.74), (9.61, 2.74)):
                for y in (4.9, 8.02):
                    self.face(x, y, 0.24, w, 0.034, "#d3987a")
            for i in range(3):
                self.face(-4.75, 5.11 - i * 0.11, 0.31, 0.47, 0.03, "#add0ce")
            self.face(-4.75, 5.49, 0.287, 0.68, 0.39, "#ddba67")
        self.face(0, 5.89, 0.17, 8.73, 0.13, MULLION)
        self.face(0, 4.52, 0.18, 2.16, 2.6, "#132127")
        if self.detail:
            # Door leaves under the deep metal grid. The central pair stays dark.
            for sign in (-1, 1):
                for j in range(4):
                    u = sign * (0.54 + 1.08 * j)
                    self.face(u, 4.59, 0.232, 1.01, 2.42, ("#13252e", "#294651", "#1b3940", "#2b4c55")[j])
                    self.face(u, 3.43, 0.251, 1.02, 0.13, "#778286")
                    if j:
                        self.face(u, 4.12, 0.26, 1.0, 0.069, "#b45346")
                    handle = u + sign * (0.39 if j % 2 == 0 else -0.39)
                    self.box(handle, 4.52, 0.29, 0.051, 0.64, 0.08, "#d6d9c6")
                self.face(sign * 4.33, 4.55, 0.25, 0.079, 2.55, MULLION)
            self.face(0, 5.78, 0.24, 8.68, 0.067, "#a3b5b8")
        self.canopy()
        self.stairs()

    def stairs(self):
        steps = 19 if self.detail else 8
        rise, run = 3.2 / steps, 7 / steps
        for i in range(steps):
            y, z = 3.2 - i * rise, 1.2 + (i + 1) * run
            self.tile(0, y, z - run / 2, 23.4, run, "#c3c5bc")
            self.face(0, y - rise / 2, z, 23.4, rise, "#929896")
            if self.detail:
                self.tile(0, y + 0.015, z - 0.051, 23.3, 0.095, "#dadbd1")
                for x in (-4.25, 4.25):
                    self.tile(x, y + 0.014, z - run / 2, 0.145, run, "#495253")
                    self.face(x, y - rise / 2, z + 0.014, 0.145, rise, "#404546")
        self.box(0, 1.6, 0.6, 23.4, 3.2, 1.2, "#b6b9ae")
        for sign in (-1, 1):
            rail = [
                self.p(sign * (11.86 + i), j, k)
                for i in (-0.26, 0.26)
                for j, k in [(0, 1), (0, 8.5), (0.9, 8.5), (4.1, 1)]
            ]
            self.m.band(rail[:4], rail[4:], "#b2ac9b")
            self.m.quad(*rail[:4], "#d3cdbb")
            self.m.quad(*rail[4:], "#d3cdbb")
            if self.detail:
                x = sign * 11.86
                for j in range(6):
                    self.box(x, 4.52 - 0.64 * j, 1 + j * 1.5, 0.084, 0.9, 0.084, "#87979b")
                for y in (4.48, 4.94):
                    self.quad((x, y, 1), (x, y - 3.2, 8.5), (x, y - 3.11, 8.5), (x, y + 0.09, 1), "#657b7f")
                    self.quad(
                        (x - 0.06, y + 0.09, 1),
                        (x + 0.06, y + 0.09, 1),
                        (x + 0.06, y - 3.11, 8.5),
                        (x - 0.06, y - 3.11, 8.5),
                        "#d1d7d5",
                    )


# The paired edges below use the 692 × 389 straight-on photograph as a
# drawing plane. A section is (left x,y, right x,y, depth, half depth, twist).
# Only the edge positions are measured. The oblique photograph constrains
# which folds pass in front and how deep they are.
SILVER = (
    "#7b8e9b", "#fafbf5", "#e5edf0", "#b5cad2", "#f6f7f2", "#96a6b2",
    "#505c6c", "#c9d5db", "#f7f4e8", "#a7b3b7", "#8b969e"
)
STATUE_SCALE = 0.026
BASE_TOP = 3.34


def smooth_sections(rows, subdivisions):
    """Interpolate both edges together through the drawn sections."""
    for i, (p, q) in enumerate(itertools.pairwise(rows)):
        a, b = rows[max(0, i - 1)], rows[min(len(rows) - 1, i + 2)]
        yield p
        for j in range(1, subdivisions):
            t = j / subdivisions
            yield tuple(
                u + 0.5 * t * ((v - l) + t * ((2 * l - 5 * u + 4 * v - r) + t * (-l + 3 * u - 3 * v + r)))
                for l, u, v, r in zip(a, p, q, b)
            )
    yield rows[-1]


def metal_strip(f, rows, steps=4):
    """Loft a closed, cambered metal sheet. The bevels catch a narrow highlight."""
    if f.detail:
        profile = [
            (0, 0.61),
            (0.10, 0.89),
            (0.32, 1.035),
            (0.53, 1.05),
            (0.61, 1.035),
            (0.83, 0.92),
            (1, 0.54),
            (0.91, -0.84),
            (0.64, -1.02),
            (0.29, -0.98),
            (0.08, -0.88),
        ]
        colors = SILVER
    else:
        profile = [(0, 0.6), (1, 0.57), (0.8, -0.75), (0.12, -0.82)]
        colors = ("#e4e4df", "#939da3", "#b0b7b8", "#8d999f")
    previous = None
    for x, y, u, v, z, half, twist in smooth_sections(rows, steps * 3 if f.detail else 1):
        section = [
            f.p(
                (x + (u - x) * a - 307) * STATUE_SCALE,
                BASE_TOP + (251 - y - (v - y) * a) * STATUE_SCALE,
                (z + max(1.3, half) * b + (a - 0.5) * twist) * STATUE_SCALE,
            )
            for a, b in profile
        ]
        if previous is not None:
            for i, shade in enumerate(colors):
                j = (i + 1) % len(section)
                f.m.quad(previous[i], previous[j], section[j], section[i], shade)
        else:
            for j in range(1, len(section) - 1):
                f.m.tri(section[0], section[j + 1], section[j], "#828e97")
        previous = section
    for j in range(1, len(section) - 1):
        f.m.tri(section[0], section[j], section[j + 1], "#b6bdbd")


def gold_bead(f, x, y, z, r):
    # Bright upper glint, warm reflected light below the dark equator.
    x, y, z = (x - 307) * STATUE_SCALE, BASE_TOP + (251 - y) * STATUE_SCALE, z * STATUE_SCALE
    radius = r * STATUE_SCALE
    n = 20 if f.detail else 4
    bands = (-1.22, -0.90, -0.51, -0.23, 0.04, 0.35, 0.65, 0.96, 1.25) if f.detail else (0,)
    shades = ("#d88423", "#ffbc3c", "#bd6517", "#793e14", "#c07616", "#ffa82b", "#ffc944", "#ffe899")
    last = None
    for j, angle in enumerate(bands):
        row = [
            f.p(
                x + radius * cos(angle) * cos(i * tau / n),
                y + radius * sin(angle),
                z + radius * cos(angle) * sin(i * tau / n),
            )
            for i in range(n)
        ]
        for i in range(n):
            if last:
                shade = "#fffee5" if j in (6, 7) and i in (6, 7) else shades[j - 1]
                f.m.quad(last[i - 1], row[i - 1], row[i], last[i], shade)
            else:
                f.m.tri(f.p(x, y - radius, z), row[i - 1], row[i], "#bd7526")
        last = row
    for i in range(n):
        f.m.tri(f.p(x, y + radius, z), last[i], last[i - 1], "#ffe798")


def sculpture(f):
    # The stone die and black tile podium share the axis of the main doors.
    f.box(0, 0.58, 0, 5.34, 1.02, 3.8, "#272731")
    f.box(0, 1.075, 0, 5.4, 0.1, 3.84, "#36363b")
    f.box(0, 2.19, 0, 2.34, 2.13, 2.34, "#e4d4b5")
    f.box(0, 3.28, 0, 2.45, 0.12, 2.43, "#f3e9cf")
    if f.detail:
        # Recessed joints around the black podium, a polished edge and the
        # narrow reveal under the limestone cap. Keep the title panel clear.
        f.box(0, 0.19, 0, 5.46, 0.13, 3.96, "#36353c")
        f.box(0, 0.265, 0, 5.39, 0.036, 3.89, "#64646c")
        f.box(0, 1.126, 0, 5.44, 0.042, 3.88, "#54545b")
        f.box(0, 1.162, 0, 2.54, 0.053, 2.54, "#c0ad91")
        f.box(0, 1.21, 0, 2.45, 0.049, 2.45, "#fbecd1")
        f.box(0, 3.19, 0, 2.39, 0.056, 2.39, "#b8a689")
        for j in range(-3, 4):
            f.face(j * 0.72, 0.56, -1.92, 0.026, 0.95, "#585963")
        f.face(0, 1.08, -1.94, 5.38, 0.036, "#767879")
        for j in (-1.95, -1.26, 1.26, 1.95):
            f.face(j, 0.56, 1.918, 0.019, 0.95, "#696769")
        for s in (-1, 1):
            flank = f.at(0, 0, s * pi / 2)
            for j in (-1.14, -0.38, 0.38, 1.14):
                flank.face(j, 0.56, 2.685, 0.018, 0.95, "#696769")
        nameplate(f, "百年之娇", 0, 0.672, 1.955, 0.49)
        # Shallow frame and incised, branching relief. The finer motifs and
        # the line beneath the title cannot be read from either photograph.
        for k in range(4):
            side = f.at(0, 0, k * pi / 2)
            for s in (-1, 1):
                side.face(s * 1.07, 2.17, 1.189, 0.027, 1.9, "#bfaa89")
                side.face(0, 2.17 + s * 0.95, 1.19, 2.17, 0.031, "#bfaa89")
                if k == 0:
                    side.face(s * 0.39, 2.17, 1.19, 0.018, 1.9, "#c2b392")
                    for yy in (1.46, 1.56, 1.66, 1.76):
                        side.face(s * 0.6, yy, 1.215, 0.78, 0.023, "#c6b190")
                    side.face(s * 0.91, 2.17, 1.217, 0.029, 0.88, "#c6b190")
            for line in [
                [(-1, 2.82), (-0.51, 2.51), (0, 2.39), (0.56, 2.55), (1, 2.83)],
                [(0, 1.35), (0, 2.39), (0.48, 2.96)],
                [(-0.92, 1.65), (-0.5, 2.06), (0, 2.23), (0.88, 1.53)],
            ]:
                for (a, b), (c, d) in itertools.pairwise(line):
                    if a == c:
                        side.face(a, (b + d) / 2, 1.20, 0.044, abs(b - d), "#c6b190")
                    else:
                        side.quad(
                            (a, b, 1.2), (a, b + 0.033, 1.2), (c, d + 0.033, 1.2), (c, d, 1.2), "#c6b190"
                        )
                        if k == 0:
                            side.quad(
                                (a, b + 0.033, 1.2),
                                (a, b + 0.063, 1.2),
                                (c, d + 0.063, 1.2),
                                (c, d + 0.033, 1.2),
                                "#fcf0d4",
                            )

    # Tall crescent, lower folded page and the returning scroll on the right.
    metal_strip(
        f,
        [
            (259, 252, 299, 252, -8, 27, 8),
            (238, 218, 279, 210, -5, 31, -8),
            (234, 177, 272, 180, -3, 28, 3),
            (241, 130, 280, 138, -1, 22, 5),
            (265, 88, 304, 92, 3, 19, 3),
            (309, 50, 338, 59, 2, 15, -4),
            (367, 25, 381, 36, -1, 11, -2),
            (425, 16, 428, 24, -4, 6, 0),
            (476, 17, 473, 19, -6, 2, 0),
        ],
    )
    metal_strip(
        f,
        [
            (314, 252, 355, 252, -3, 28, -2),
            (350, 221, 382, 220, -2, 27, 5),
            (376, 189, 398, 184, 0, 22, 4),
            (381, 158, 399, 148, 1, 20, 2),
            (366, 124, 384, 112, -1, 19, -3),
            (343, 108, 361, 86, -6, 18, -4),
            (319, 100, 344, 87, -7, 8, 0),
        ],
    )
    metal_strip(
        f,
        [
            (216, 235, 240, 215, 20, 4, 2),
            (246, 239, 269, 204, 20, 20, 5),
            (283, 246, 300, 213, 22, 19, -7),
            (296, 252, 318, 222, 18, 19, -13),
            (319, 252, 350, 215, 13, 20, -12),
            (359, 215, 380, 184, 10, 13, -4),
            (386, 178, 386, 162, 9, 8, 0),
        ],
        2,
    )
    # Sweeping crosspiece stands proud of the crescent and curls around the
    # right hand arch. Leave genuine openings above and below this fold.
    metal_strip(
        f,
        [
            (171, 118, 174, 120, 34, 2, 1),
            (208, 110, 211, 132, 36, 16, -7),
            (257, 132, 254, 151, 35, 19, 1),
            (303, 138, 301, 158, 31, 16, 4),
            (342, 133, 342, 154, 30, 17, 6),
            (369, 118, 368, 139, 28, 17, -5),
            (388, 122, 385, 133, 19, 11, -8),
            (398, 144, 392, 157, 6, 6, 0),
        ],
    )
    # Folded vanes at the crest, each tied into the top of the long sweep.
    metal_strip(
        f,
        [
            (212, 9, 220, 11, 9, 2, 0),
            (224, 21, 229, 34, 12, 7, -1),
            (245, 23, 244, 33, 13, 12, 4),
            (291, 20, 277, 30, 12, 9, 4),
            (320, 17, 312, 25, 7, 12, 5),
            (347, 12, 318, 44, 4, 14, 0),
            (356, 23, 325, 48, 2, 9, -4),
        ],
        2,
    )
    metal_strip(
        f,
        [
            (230, 2, 232, 3, 0, 1, 0),
            (243, 10, 240, 14, 0, 6, 2),
            (263, 12, 257, 17, 2, 10, 5),
            (302, 15, 290, 20, 5, 10, 0),
            (328, 20, 319, 26, 11, 9, 0),
        ],
        2,
    )
    for bead in [
        (305, 92, 4, 6.1),
        (313, 100, 3, 6.1),
        (322, 102, 3, 5.6),
        (276, 161, 13, 7.0),
        (275, 173, 13, 6.8),
        (281, 179, 13, 6.5),
        (334, 156, 26, 6.2),
        (346, 154, 26, 6.6),
        (358, 149, 25, 7.1),
        (370, 143, 24, 6.9),
    ]:
        gold_bead(f, *bead)


# Hand-traced inscriptions. A unit is 1/16 of the cap height.
LETTERS = {
    "書": [
        [(4, 2), (12, 1), (12, 5), (4, 6)],
        [(1, 4), (15, 3)],
        [(3, 8), (13, 7)],
        [(1, 10), (15, 9)],
        [(8, 0), (8, 9)],
        [(4, 11), (4, 16), (12, 15), (12, 10), (4, 11)],
        [(4, 13), (12, 12)],
    ],
    "图": [
        [(1, 1), (1, 15), (15, 15), (15, 1), (1, 1)],
        [(6, 2), (3, 6)],
        [(5, 4), (12, 4), (9, 7), (6, 9), (2, 10)],
        [(5, 5), (8, 7), (14, 9)],
        [(7, 9), (10, 10.6)],
        [(5.5, 11.6), (10.5, 13.5)],
    ],
    "館": [
        [(0, 6), (4, 0), (7, 3)],
        [(3, 3), (4, 4)],
        [(2, 5), (6, 4), (6, 9), (2, 10)],
        [(2, 7), (6, 6.5)],
        [(2, 5), (2, 15), (5, 12)],
        [(6, 10), (4, 12), (7, 15)],
        [(10, 0), (11, 2)],
        [(7, 5), (7.5, 2.5), (15, 2.5), (15, 5)],
        [(8, 5), (13, 5), (13, 8), (8, 8)],
        [(8, 5), (8, 15), (14, 15), (14, 11), (8, 11)],
    ],
    "百": [
        [(1, 2), (15, 1)],
        [(8, 2), (6, 5)],
        [(3, 5), (3, 15), (13, 15), (13, 5), (3, 5)],
        [(3, 10), (13, 10)],
    ],
    "年": [
        [(4, 0), (1, 5)],
        [(3, 3), (14, 2)],
        [(4, 11), (4, 7), (13, 6)],
        [(1, 11), (15, 10)],
        [(9, 3), (9, 16)],
    ],
    "之": [[(7, 0), (9, 3)], [(3, 6), (13, 5), (5, 13)], [(1, 15), (4, 12), (8, 14), (15, 15)]],
    "娇": [
        [(4, 0), (1, 10), (6, 14)],
        [(0, 5), (6, 4), (4, 12), (0, 15)],
        [(8, 3), (14, 1)],
        [(7, 6), (15, 5)],
        [(11, 2), (10, 6), (6, 10)],
        [(11, 5), (15.5, 10)],
        [(9, 10), (8, 14), (6, 16)],
        [(13, 9), (13, 16)],
    ],
}


def nameplate(f, text, x, y, z, size, color="#ffce65"):
    for i, char in enumerate(text):
        center = x + (i - (len(text) - 1) / 2) * size * 1.27
        for stroke in LETTERS[char]:
            for (a, b), (c, d) in itertools.pairwise(stroke):
                angle = atan2(d - b, c - a)

                def point(u, v, s, t, angle=angle, center=center):
                    return f.p(
                        center + size / 16 * (u - 8 + s * cos(angle) - t * sin(angle) - 0.058 * (v - 8)),
                        y + size / 16 * (8 - v - s * sin(angle) - t * cos(angle)),
                        z,
                    )

                f.m.quad(
                    point(a, b, -0.45, -0.59),
                    point(c, d, 0.46, -0.59),
                    point(c, d, 0.46, 0.59),
                    point(a, b, -0.45, 0.59),
                    color,
                )


def library(m, detail):
    # Match the existing loop in landscape.roads, leaving its outer rim visible.
    center = (236, 0.069, 267)
    ring = [(236 + 38 * cos(i * tau / 36), 0.069, 267 + 37 * sin(i * tau / 36)) for i in range(36)]
    for i, edge in enumerate(ring):
        m.tri(center, edge, ring[i - 1], "#e0d6bd")

    f = Facade(m, detail, 216, 267, pi / 2 - 0.04)
    f.tile(0, 0.087, 17, 26, 34, "#b9afa1")
    for side in (-1, 1):
        f.tile(12.64 * side, 0.1, 17, 0.6, 34, "#948779")
        f.tile(16.5 * side, 0.096, 11.4, 7, 17.4, "#91a869")
        for x, z, height in ((17, 9, 9), (16, 16, 10), (26, 4, 8.5), (13, -46, 8)):
            u, _, v = f.p(x * side, 0, z)
            m.tree(u, v, height, 0.1, detail)
    if detail:
        for side in (-1, 1):
            for x in (13.1, 19.9):
                f.box(side * x, 0.19, 11.4, 0.22, 0.26, 17.4, "#ccbfa9")
            f.box(16.5 * side, 0.19, 20.1, 7, 0.26, 0.22, "#ccbfa9")
            for j in range(9):
                m.crown(
                    *f.p(18.94 * side, 0.63, 4.23 + j * 1.83),
                    1.19,
                    1.46,
                    ("#4e7945", "#648648", "#87a449")[j % 3],
                    6,
                )
        # Follow the two existing clipped hedges with a fine, broken fringe.
        rng = Random(2021)
        for side in (-1, 1):
            for i in range(120):
                z = 3.62 + 16.1 * rng.random()
                x = side * rng.uniform(17.82, 19.34)
                m.crown(
                    *f.p(x, rng.uniform(0.48, 0.99), z),
                    rng.uniform(0.19, 0.52),
                    rng.uniform(0.41, 0.93),
                    rng.choice(("#568445", "#6e9740", "#40744c")),
                    4,
                )
        for i in range(9, 34, 2):
            f.tile(0, 0.107, i, 24.6, 0.075, "#a19483")
        for i in range(-10, 11, 2):
            f.tile(i, 0.127, 21, 0.075, 25, "#a19483")
    setback = 9.8
    f.entrance(setback)
    x, _, z = f.p(0, 0, -setback)
    Facade(m, detail, x, z, f.yaw).upper_hall(33.8 - setback)
    sculpture(f.at(0, 20.35))
    if detail:
        for x in (-13.62, 13.62):
            f.box(x, 0.64, 5, 2.99, 1.09, 7.35, "#bcb39c")
            for i in range(6):
                top = 3.9 - i * 0.48
                f.box(x, (top + 1) / 2, 2.4 + i * 1.06, 2.98, top - 1, 1.05, "#9f998c")
                m.crown(*f.p(x, top + 0.22, 2.4 + i * 1.06), 1.52, 1.44, ["#507742", "#608146"][i % 2], 6)


# The campus illustration locates Zhengben Academy. The garden photographs
# guide the pond, moon gate and relative positions of the stone and bust.
TEAK = "#ad4e35"
LACQUER = "#9c392e"
GARDEN_ORIGIN = (291, 416, 0)


def railing(f, w, y, rise=0):
    """A run along local X, optionally following a flight of steps."""

    def beam(h, thickness, color):
        a, b = y + h, y + h + rise
        f.quad((-w / 2, a, 0), (w / 2, b, 0), (w / 2, b + thickness, 0), (-w / 2, a + thickness, 0), color)
        if f.detail:
            f.quad(
                (-w / 2, a + thickness, -0.06),
                (w / 2, b + thickness, -0.06),
                (w / 2, b + thickness, 0.06),
                (-w / 2, a + thickness, 0.06),
                "#ad5442",
            )

    beam(0.11, 0.105, LACQUER)
    beam(1.08, 0.115, LACQUER)
    bays = max(1, round(w / 1.74)) if f.detail else 1
    for j in range(bays + 1):
        x, h = (j / bays - 0.5) * w, y + rise * j / bays
        if f.detail:
            f.box(x, h + 0.66, 0, 0.165, 1.36, 0.17, LACQUER)
            f.box(x, h + 1.36, 0, 0.214, 0.089, 0.214, "#b9604c")
            f.box(x, h + 0.13, 0, 0.195, 0.26, 0.199, "#55231a")
        else:
            f.face(x, h + 0.61, 0, 0.16, 1.25, LACQUER)
    if f.detail:
        for j in range(1, bays * 7):
            if j % 7:
                t = j / (bays * 7)
                f.box((t - 0.5) * w, y + 0.64 + rise * t, 0, 0.069, 0.94, 0.061, "#ab463a")


def boardwalk(f):
    """The red-railed timber path links the lower entrance, pavilion and terrace."""
    f.box(-1.83, 2.54, -0.95, 5.7, 0.56, 2.08, "#a8967b")
    f.box(-1.83, 2.72, -0.95, 5.73, 0.2, 2.12, TEAK)
    if f.detail:
        for j in range(26):
            x = -4.59 + j * 0.216
            f.tile(x, 2.844, -0.95, 0.19, 2.06, ("#965342", "#88442f", "#b06948")[j % 3])
            for z in (-1.82, -0.08):
                f.tile(x, 2.863, z, 0.046, 0.046, "#514337")
        for x in (-3.87, 0.62):
            f.box(x, 1.94, -0.94, 0.37, 1.66, 1.86, "#9e8e7c")
    railing(f.at(-1.85, 0.06), 5.6, 2.82)
    railing(f.at(-2.8, -1.98), 3.56, 2.82)
    railing(f.at(5.6, -4.97), 9.26, 4.14)
    # The first and last stations of each flight meet the adjoining decks.
    for x, start, end, high, low, w, steps in [
        (0, -4.9, -1.98, 4.125, 2.82, 1.96, 7),
        (-16.2, 1.1, 5.6, 2.82, 0.58, 2.54, 12),
        (11.32, -4.9, 5.45, 4.125, 0.12, 1.96, 21),
    ]:
        n = steps if f.detail else 1
        for i in range(n):
            z, a = start + (end - start) * i / n, start + (end - start) * (i + 1) / n
            h, b = high + (low - high) * i / n, high + (low - high) * (i + 1) / n
            if f.detail:
                f.tile(x, h, (z + a) / 2, w, a - z, TEAK)
                f.tile(x, h + 0.021, a - 0.041, w, 0.079, "#d68c63")
                for sign in (-1, 1):
                    f.tile(x + sign * (w / 2 - 0.18), h + 0.022, a - 0.14, 0.05, 0.05, "#633223")
                    edge = x + sign * w / 2
                    f.tri((edge, h, z), (edge, h, a), (edge, b, a), "#ad977a")
                f.face(x, (h + b) / 2, a, w, h - b, "#a23a30")
            else:
                f.quad((x - w / 2, h, z), (x + w / 2, h, z), (x + w / 2, b, a), (x - w / 2, b, a), TEAK)
        for s in (-1, 1):
            side = f.at(x + s * w / 2, (start + end) / 2, pi / 2)
            side.quad(
                (-(end - start) / 2, 0, 0),
                (-(end - start) / 2, high, 0),
                ((end - start) / 2, low, 0),
                ((end - start) / 2, 0, 0),
                "#ad977a",
            )
            if f.detail:
                railing(side, end - start, high, low - high)
    # Wrap the upper deck around the ginkgo.
    f.box(-13.96, 2.64, -0.1, 7.02, 0.36, 2.42, TEAK)
    railing(f.at(-14.06, -1.31), 6.86, 2.82)
    railing(f.at(-12.81, 1.1), 4.24, 2.82)
    railing(f.at(-17.47, -0.1, pi / 2), 2.4, 2.82)


def bi_garden(m, detail):
    """The gate and the lower landing share the academy's coordinate frame."""
    f = Frame(m, detail, *GARDEN_ORIGIN)
    garden_wall(f.at(-18.25, 10.46, -pi / 2))
    # Keep the rail and boards in the foreground when the academy is at low detail.
    f.box(-16.2, 0.29, 9.5, 2.54, 0.58, 7.82, TEAK)
    railing(f.at(-14.93, 7.36, pi / 2), 3.52, 0.58)
    railing(f.at(-14.93, 12.6, pi / 2), 1.62, 0.58)
    if f.detail:
        rng = Random(812)
        for i in range(35):
            z = 5.71 + 0.224 * i
            f.tile(-16.2, 0.594, z, 2.54, 0.208, ("#a15336", "#945335", "#a76239")[i % 3])
            for x in (-17.32, -15.08):
                f.tile(x, 0.6, z, 0.035, 0.035, "#472f2b")
            for _ in range(rng.randrange(1, 5)):
                x, a = rng.uniform(-17.31, -15.09), rng.uniform(0, tau)
                edge = f.at(x, z + rng.uniform(-0.051, 0.051), a, lift=0.603)
                edge.quad(
                    (-0.037, 0, 0), (0, 0.007, 0.022), (0.023, 0.01, 0), (0, 0.012, -0.021),
                    rng.choice(("#e78e95", "#efaca2", "#f4d2c0")),
                )
        for i in range(3):
            f.box(-14.72 + 0.4 * i, 0.25 - 0.07 * i, 10.46, 0.41, 0.5 - 0.14 * i, 2.35, "#c0b9a1")
        for i in range(5):
            f.tile(-13.36 + i * 0.644, 0.127, 10.46 - i * 0.075, 0.56, 1.46, "#d0cbb5")
    for i in range(4):
        f.box(-16.2, 0.24 - i * 0.059, 13.56 + i * 0.37, 2.54, 0.49 - i * 0.115, 0.4, TEAK)


def pavilion_roof(f):
    """Flared hips with staggered seams, grey tile noses and a turned finial."""

    def pt(t, r, lift=0):
        y = 9.12 - 3.6 * r + 1.02 * r * r + 0.49 * t**6 * r**2
        return 3.64 * t * r, y + lift, 3.64 * r

    n = 17 if f.detail else 4
    for k in range(4):
        side = f.at(0, 0, k * pi / 2)
        for i in range(n):
            a, b = 2 * i / n - 1, 2 * (i + 1) / n - 1
            side.quad(pt(a, 1), pt(b, 1), pt(b, 1, -0.28), pt(a, 1, -0.28), "#a5302b")
            side.tri(pt(a, 0.5), (0, 9.12, 0), pt(b, 0.5), "#646260")
            side.quad(pt(a, 0.5), pt(b, 0.5), pt(b, 1), pt(a, 1), "#535353")
            if not f.detail:
                continue
            side.quad(pt(a, 0.74, -0.08), pt(b, 0.74, -0.08), pt(b, 1, -0.28), pt(a, 1, -0.28), "#512326")
            side.quad(
                pt(a, 1.003, -0.229),
                pt(b, 1.003, -0.229),
                pt(b, 1.003, -0.254),
                pt(a, 1.003, -0.254),
                "#edbdaa",
            )

            # Rounded ridges widen towards the eave. A short shaded band
            # at the high end of each tile reads as the lap of the next row.
            def row(r, a=a, b=b):
                return [
                    pt(a + (b - a) * t, r, h * r**0.71)
                    for t, h in ((0, 0), (0.26, 0.112), (0.59, 0.136), (0.84, 0.096), (1, 0))
                ]

            start = row(0.021)
            for j in range(8):
                end = row(0.145 + 0.128 * j)
                for t, tone in enumerate(("#979898", "#c1bfba", "#a5a6a1", "#787c80")):
                    side.quad(start[t], start[t + 1], end[t + 1], end[t], ("#686965", "#686965", tone, tone))
                start = end
            lip = pt((a + b) / 2, 1.041, -0.076)
            for j in range(4):
                side.tri(start[j], start[j + 1], lip, ("#b5b4ad", "#b5b4ad", "#737577"))
        if f.detail:
            for r, t in ((0.01, 0.5), (0.5, 0.85), (0.85, 1), (1, 1.056)):
                side.quad(pt(0.933, r, 0.04), pt(1, r, 0.225), pt(1, t, 0.225), pt(0.933, t, 0.04), "#b7b5af")
                side.quad(pt(1, r, 0.225), pt(1, r), pt(1, t), pt(1, t, 0.225), "#67696a")
            side.tri(pt(1, 1.056, 0.08), pt(1, 1.073, 0.375), pt(1, 1, 0.2), "#57595a")

    # The lowest bulb sits on the meeting point of the four hips.
    last = None
    count = 12 if f.detail else 6
    profile = [
        (9.02, 0.32),
        (9.22, 0.38),
        (9.37, 0.23),
        (9.49, 0.19),
        (9.56, 0.259),
        (9.71, 0.214),
        (9.76, 0.13),
        (9.85, 0.163),
        (10.18, 0.018),
    ]
    for y, r in profile if f.detail else profile[::2]:
        ring = [f.p(r * cos(i * tau / count), y, r * sin(i * tau / count)) for i in range(count)]
        if last:
            f.m.band(last, ring, "#545559")
        last = ring


def globe(f, x):
    """Milk glass lamp suspended just inside the turned-up corner."""
    f.m.cyl(*f.p(x, 6.32, 3.06), 0.052, 0.46, "#513831", 6)
    last = None
    for j in range(6):
        a = (j / 5 - 0.5) * 2.91
        r = 0.198 * cos(a)
        ring = [
            f.p(x + r * cos(i * pi / 4), 5.964 + 0.199 * sin(a), 3.06 + r * sin(i * pi / 4)) for i in range(8)
        ]
        if last:
            f.m.band(last, ring, "#fff8e2")
        last = ring


def pavilion(f):
    """Flared tiled roof with scalloped drip edges and a three-part finial."""
    f.box(0, 1.34, 0, 6.18, 2.68, 6.18, "#8d7d66")
    f.box(0, 2.71, 0, 6.48, 0.22, 6.46, TEAK)
    if f.detail:
        for i in range(30):
            f.tile(0, 2.846, -3.1 + 0.214 * i, 6.42, 0.195, ("#9b5438", "#a46045", "#934630")[i % 3])
    for x in (-2.58, 2.58):
        for z in (-2.58, 2.58):
            f.box(x, 4.73, z, 0.31, 3.82, 0.31, "#ac2b26")
            if f.detail:
                f.box(x, 2.98, z, 0.42, 0.31, 0.42, "#7e2920")
                f.box(x, 6.22, z, 0.54, 0.25, 0.54, "#732323")

    pavilion_roof(f)
    for k in range(4):
        side = f.at(0, 0, k * pi / 2)
        side.box(0, 6.43, 2.57, 5.85, 0.28, 0.38, "#7c211c")
        if f.detail:
            for s in (-1, 1):
                side.quad(
                    (s * 2.42, 5.47, 2.64),
                    (s * 2.42, 5.76, 2.64),
                    (s * 1.83, 6.31, 2.64),
                    (s * 1.49, 6.31, 2.64),
                    "#ad392d",
                )
                side.face(s * 2.19, 6.39, 2.79, 0.71, 0.074, "#daa95a")
                if k % 2 == 0:
                    globe(side, s * 3.06)
            # Red cross-beams and rafter tails visible from the timber walk.
            side.box(0, 6.14, 2.57, 5.19, 0.21, 0.28, "#9e3124")
            for j in range(-7, 8):
                x = 0.395 * j
                h = 6.36 + 0.42 * (x / 3.64) ** 6
                side.box(x, h, 3.13, 0.124, 0.16, 0.96, "#962d22")
                side.face(x, h, 3.63, 0.107, 0.13, "#db9b64")
            for sign in (-1, 1):
                side.box(sign * 2.58, 6.04, 2.58, 0.57, 0.17, 0.47, "#be5034")
        if k % 2 == 0:
            railing(side.at(0, 2.82), 5.82, 2.82)
        elif f.detail:
            for sign in (-1, 1):
                railing(side.at(sign * 1.97, 2.87), 1.72, 2.82)


def rock(f, x, y, z, w, h, d, color, angle=0):
    """Faceted limestone with a broken crest, wider at the foot."""
    block = f.at(x, z, angle)
    rim = [
        (-0.55, 0.82, -0.32),
        (0.23, 1.04, -0.49),
        (0.53, 0.74, 0.02),
        (0.17, 0.88, 0.43),
        (-0.34, 0.66, 0.47),
    ]
    foot = [block.p(u * w, y, v * d) for u, _, v in rim]
    crest = [block.p((u * 0.79 - 0.03) * w, y + h + (t - 1) * min(1.08, h), v * d * 0.78) for u, t, v in rim]
    if f.detail:
        # Dark wet feet and lighter facets at the rock lip.
        base, tip = tint(color, "#121722", 0.56), tint(color, "#c8b9a9", 0.23)
        # Offset the fractured layers at different heights to avoid a
        # uniform ring around all the boulders.
        rng = Random(f"{x:.3f}/{z:.3f}/{h:.3f}")
        previous, shade = foot, base
        layers = ((0.39, 0.86, base), (0.51, 1, color), (0.81, 0.97, tip))
        for height, scale, tone in layers if h > 0.78 else layers[1:2]:
            rim_layer = []
            for a, b, c in rim:
                r = scale * rng.uniform(0.81, 1.08)
                v = height * (h + (b - 1) * min(1.08, h))
                rim_layer.append(block.p(a * w * r, y + v * rng.uniform(0.89, 1.08), c * d * r))
            f.m.band(previous, rim_layer, (shade, tone, tone, shade))
            previous, shade = rim_layer, tone
        f.m.band(previous, crest, (shade, color, tip, shade))
    else:
        f.m.band(foot, crest, color)
    for i in range(1, 4):
        f.m.tri(crest[0], crest[i], crest[i + 1], color)


STONE = ("#4c4a50", "#706a66", "#47454b", "#756e67", "#403f42")
LEAVES = ("#527444", "#456c39", "#7e983f", "#95ae5d", "#60944a")


def cascade(f, rng, path):
    """Wet shelves separate each drop. Broken highlights follow the falling water."""
    for x, y, z, w, u, v, t, width in path:
        # A wide flat ledge supports the lip, with a distinct pool between drops.
        rock(f, x, 0.02, z - 0.98, w + 1.63, y - 0.14, 1.94, "#534f46")
        f.tile(x, y, z - 0.86, w + 0.36, 1.74, "#74867c")
        if f.detail:
            for sign in (-1, 1):
                f.box(x + sign * (w / 2 + 0.19), y - 0.18, z - 0.76, 0.41, 0.44, 1.64, "#625d50")
        f.face(x, y - 0.15, z - 0.012, w + 0.92, 0.28, "#38363b")
        for sign in (-1, 1):
            for j in range(5 if f.detail else 1):
                px = max(-9.89, x + sign * (w / 2 + 0.58 + 0.65 * (j % 3)))
                pz = z - 0.79 + (j // 3) * 0.97 + rng.uniform(-0.34, 0.23)
                high = y * (0.97 - 0.11 * j) + rng.uniform(-0.16, 0.31)
                rock(f, px, 0.04, pz, 1.6, high, 1.79, rng.choice(STONE), rng.uniform(-0.45, 0.4))
                if f.detail:
                    size = rng.uniform(0.49, 1.22)
                    rock(
                        f, px + 0.1, high - 0.16, pz + 0.11, 0.96, size, 1.24, rng.choice(STONE), rng.random()
                    )
                    rock(
                        f,
                        px - sign * 0.12,
                        high * 0.37,
                        pz + 0.73,
                        1.13,
                        0.44 * high,
                        1.1,
                        rng.choice(STONE),
                        rng.random(),
                    )
                    f.m.crown(*f.p(px, high * 0.77, pz + 1.12), 0.43, 0.34, rng.choice(LEAVES), 4)
        if not f.detail:
            f.quad(
                (x - w / 2, y, z), (x + w / 2, y, z), (u + width / 2, v, t), (u - width / 2, v, t), "#94c4cc"
            )
            continue
        falling_water(f, rng, x, y, z, w, u, v, t, width)


def falling_water(f, rng, x, y, z, w, u, v, t, width):
    """A thin lip stretches into split streams, narrowing as they accelerate."""
    for i in range(15):
        pos = (i + 0.5) / 15 - 0.5
        forward = rng.uniform(0.83, 1.1)
        stream = rng.choice(("#8a98a3", "#bcc6d0", "#edf1ed", "#adbdca", "#d0d5db"))
        size = rng.uniform(0.19, 0.59)
        if i in (2, 3, 8, 9, 11):
            size = 0.082
        last = None
        # Time is proportional to horizontal travel. The vertical drop is quadratic.
        for j in range(6):
            time = j / 5
            dy = time * time
            r = (w + (width - w) * dy) / 15
            mid = (x + w * pos) * (1 - dy) + (u + width * pos) * dy + rng.uniform(-0.034, 0.034) * time
            thick = r * (0.54 if j < 2 else size * rng.uniform(0.52, 1.1))
            h, d = y + (v - y) * dy, z + (t - z) * time * forward + 0.008
            colour = rng.choice((stream, stream, "#f1f2ee", "#798791"))
            if last:
                a, b, col = last
                f.quad(a, b, (mid + thick, h, d), (mid - thick, h, d), (col, col, colour, colour))
                if j > 1:
                    f.tri(
                        (a[0], a[1], a[2] + 0.012),
                        (a[0] + 0.016, a[1], a[2] + 0.012),
                        (mid, h, d + 0.019),
                        "#f8f5ef",
                    )
            last = (mid - thick, h, d), (mid + thick, h, d), colour
        for _ in range(3):
            rx, rz = mid + rng.uniform(-0.1, 0.1), d + rng.uniform(-0.11, 0.22)
            f.tri(
                (rx - 0.105, v + 0.013, rz),
                (rx, v + rng.uniform(0.03, 0.16), rz - 0.03),
                (rx + 0.085, v + 0.019, rz + 0.062),
                ("#bbcad3", "#fffdfa", "#e1e7ec"),
            )
    # A few airborne beads catch the light above the darker stone ledges.
    spray = Random(f"{x}/{z}")
    for i in range(74):
        angle = i * 2.4
        radius = spray.uniform(0.04, 0.38)
        h = spray.uniform(0.065, 0.34) * (1 - radius)
        spot = f.at(u + radius * cos(angle), t + 0.13 + radius * sin(angle), angle, lift=v + h)
        r = spray.uniform(0.007, 0.029)
        spot.tri((-r, 0, 0), (r, 0, 0), (0, r * 2.8, 0), ("#c0d2d0", "#e5ebe9", "#fffdf8"))


def rock_spire(f, seed, height):
    """Asymmetric, undercut limestone pinnacles beside the pavilion spillway."""
    rng = Random(seed)
    n = 11
    last = None
    dark, mid, high = "#25232c", "#45444b", "#8f8986"
    for j in range(12):
        t = j / 11
        row = []
        for k in range(n):
            a = (k + 0.16 * sin(j)) * tau / n
            r = rng.uniform(0.34, 0.71) * (1 - t**5 * 0.93)
            if j in (4, 8):
                r *= 0.62
            h = height * t + rng.uniform(-0.14, 0.13)
            point = (r * cos(a) + 0.18 * sin(t * 5), h, r * sin(a))
            shade = rng.choice((dark, mid, mid, high)) if j not in (4, 8) else dark
            row.append((point, shade))
        if last:
            for i in range(n):
                (a, b), (c, d), (e, g), (p, q) = last[i - 1], row[i - 1], row[i], last[i]
                f.quad(a, c, e, p, (b, d, g, q))
        last = row


def pond_glints(f):
    """Short broken reflections of the ginkgo and the white spillway."""
    rng = Random(338)
    for x, z, rx, rz, palette in [
        (-9.71, 6.83, 1.75, 1.08, ("#c39e46", "#bfa754", "#ece0a0")),
        (-8.38, 6.65, 0.36, 1.25, ("#c4cbb4", "#b6baa1", "#f3ecc2")),
        (2.48, 5.76, 0.45, 1.08, ("#a1b6aa", "#dee1bf", "#d6d39c")),
        (0.28, 6.46, 3.1, 0.86, ("#8e883f", "#d2ba61", "#c2b66e")),
    ]:
        for _ in range(38):
            a = rng.uniform(0, tau)
            r = rng.random() ** 0.5
            pos = f.at(
                x + rx * r * cos(a),
                z + rz * r * sin(a),
                rng.uniform(-0.12, 0.12),
                lift=rng.uniform(0.321, 0.333),
            )
            w = rng.uniform(0.034, 0.256)
            pos.tri((-w, 0, 0), (0, 0.005, rng.uniform(0.012, 0.059)), (w, 0, 0), rng.choice(palette))


def water_garden(f):
    rng = Random(57)
    # Both falls drain to a low irregular pond below the bank.
    bank = [
        (-13.1, 7.16),
        (-11.37, 6.3),
        (-8, 3),
        (-4, 4),
        (-1.2, 3.7),
        (4.4, 3.8),
        (8.4, 5),
        (8.8, 6.1),
        (7.2, 7.3),
        (2.4, 7.61),
        (-0.4, 8.02),
        (-3.9, 7.53),
        (-6.9, 8.37),
        (-10.6, 8.75),
        (-12.57, 8.19),
        (-13.1, 7.16),
    ]
    for (x, z), (u, v) in itertools.pairwise(bank):
        f.tri((-1, 0.32, 6.74), (x, 0.32, z), (u, 0.32, v), ("#dbba5d", "#50603d", "#50603d"))
        f.quad((x, 0.32, z), (u, 0.32, v), (u, 0, v), (x, 0, z), "#706659")
        if f.detail:
            count = round(((x - u) ** 2 + (z - v) ** 2) ** 0.5 / 0.64)
            for j in range(count):
                a = j / count
                rock(
                    f,
                    x + (u - x) * a,
                    0.04,
                    z + (v - z) * a,
                    rng.uniform(0.6, 1.2),
                    rng.uniform(0.34, 0.68),
                    rng.uniform(0.53, 1.13),
                    rng.choice(STONE),
                    rng.random() * pi,
                )
    cascade(
        f,
        rng,
        [
            (-8.3, 3.7, 3.54, 0.66, -8.37, 2.26, 3.89, 0.53),
            (-8.51, 2.26, 4.65, 0.76, -8.38, 0.32, 5.19, 0.62),
        ],
    )
    cascade(
        f,
        rng,
        [
            (2.36, 4.52, 0.73, 0.85, 2.42, 1.97, 1.21, 0.51),
            (2.54, 1.97, 2.47, 0.69, 2.59, 1.12, 2.76, 0.59),
            (2.37, 1.12, 3.98, 1.37, 2.48, 0.32, 4.48, 0.87),
        ],
    )
    for x, y, z, w in ((-5.54, 1.81, 2.81, 3.45), (7.88, 3.14, -1.64, 4.51)):
        f.box(x, y / 2, z, w - 0.16, y, 1.34, "#73814b")
        f.box(x, y + 0.19, z, w, 0.56, 1.43, "#517a3d")
    if f.detail:
        for i, (x, y, z, h) in enumerate(
            [
                (-9.34, 2.46, 3.14, 2.1),
                (-8.98, 2.54, 2.64, 2.49),
                (-7.43, 2.33, 3.19, 1.89),
                (-6.27, 0.26, 4.48, 2.95),
                (-5.75, 0.31, 4.28, 2.4),
                (-10.28, 0.14, 5.13, 1.92),
                (1.51, 2.39, 0.36, 2.98),
                (3.39, 1.84, 1.05, 2.68),
                (1.09, 0.2, 3.34, 2.74),
                (4.17, 0.17, 3.92, 2.8),
            ]
        ):
            rock_spire(f.at(x, z, lift=y), i, h)
        pond_life(f)
        pond_glints(f)
        # Broken concentric ripples where each final sheet reaches the pond.
        for x, z, width in ((-8.38, 5.19, 0.62), (2.48, 4.48, 0.87)):
            for j in range(4):
                for k in range(14):
                    if (j + 2 * k) % 5 == 0:
                        continue

                    def ripple(t, dr, j=j, x=x, width=width, z=z):
                        a = pi * t / 14
                        r = 0.21 + 0.21 * j + dr
                        return x + (width / 2 + r) * cos(a), 0.347, z + r * sin(a)

                    f.quad(
                        ripple(k, 0),
                        ripple(k + 0.97, 0),
                        ripple(k + 0.97, 0.023),
                        ripple(k, 0.023),
                        ("#dedfb9", "#b9b38a")[j % 2],
                    )
        for x, z, w in [(-5.1, 4, 3.36), (-1, 2, 3.8), (7.71, 1.15, 4.86), (-10, 5.23, 1.03)]:
            for i in range(10):
                a = x + rng.uniform(-0.5, 0.5) * w
                b = z + rng.uniform(-1.17, 1.12)
                y = max(0.18, 1.48 - b * 0.39)
                rock(
                    f,
                    a,
                    y - 0.39,
                    b,
                    1.32,
                    rng.uniform(0.7, 1.82),
                    1.52,
                    rng.choice(STONE),
                    rng.random() * pi,
                )
                f.m.crown(*f.p(a, y + 0.89, b), rng.uniform(0.21, 0.59), 0.49, rng.choice(LEAVES), 4)
        for i in range(13):
            x = -5.26 + 0.24 * i
            f.m.crown(*f.p(x, 2.26, 3.45), 0.47, 0.55, rng.choice(LEAVES), 4)
    pond_walk(f)
    if f.detail:
        crevice_plants(f)
        terrace_path(f)


def terrace_path(f):
    """Continue the pale stepping stones from the east stair to the paved crossing."""
    rng = Random(532)
    for i in range(7):
        z = 9.76 + 0.625 * i
        paver = f.at(11.38 - 0.069 * i, z, rng.uniform(-0.04, 0.04))
        w = rng.uniform(1.41, 1.56)
        paver.box(0, 0.103, 0, w, 0.095, 0.49, "#aaa191")
        paver.tile(0, 0.155, 0, w - 0.043, 0.46, rng.choice(("#d4cdbb", "#d8cdb9", "#c6bfaf")))
    for x, z, y in ((12.61, 5.82, 0.1), (10.01, 12.44, 0.06), (6.4, 2.67, 0.29)):
        path_lamp(f.at(x, z, lift=y))
    # The pond photograph shows low clipped greenery in front of the red maple.
    # Follow the falling bank and keep the southern edge of the water open.
    for cx, cy, cz, r in ((-4.5, 2.26, 3.37, 0.86), (-3.94, 1.65, 3.72, 0.96), (-3.3, 1.27, 4.01, 0.85)):
        for i in range(26):
            a = i * 2.4
            t = (i / 26) ** 0.5
            x, z = cx + r * t * cos(a), cz + r * t * sin(a) * 0.65
            h = cy + r * (0.53 - t**2 * 0.36)
            f.m.crown(*f.p(x, h, z), 0.32, 0.36, rng.choice(("#41662c", "#63813b", "#7e993e")), 5, a)
            for j in range(8):
                sprig = f.at(x, z, a + j * tau / 8, lift=h)
                sprig.tri(
                    (0.126, 0.04, 0), (0.248, 0.153, 0.09), (0.391, 0.112, 0.044),
                    ("#31562c", "#819b3d", "#ced46c"),
                )


def academy(m, detail):
    # The academy's bank meets the hill behind the reading room.
    f = Frame(m, detail, *GARDEN_ORIGIN)
    sections = [
        (-23, 0),
        (-16, 4),
        (-5, 4),
        (-3.67, 2.39),
        (-2, 2.25),
        (1, 1.13),
        (3, 0.12),
        (12, 0.072),
        (14, 0),
    ]
    for (z, y), (a, b) in itertools.pairwise(sections):
        f.quad((-18.25, y, z), (13, y, z), (13, b, a), (-18.25, b, a), "#98aa62")
        for x in (-18.25, 13):
            if y == 0:
                f.tri((x, y, z), (x, b, a), (x, 0, a), "#836950")
            elif b == 0:
                f.tri((x, y, z), (x, b, a), (x, 0, z), "#836950")
            else:
                f.quad((x, y, z), (x, b, a), (x, 0, a), (x, 0, z), "#836950")
    academy_hall(f.at(5.86, -5.79))
    pavilion(f.at(-7.62, -1.06, 0.14))
    boardwalk(f)
    water_garden(f)
    garden_bust(f.at(5.55, 9.59))
    stone_bank(f)
    for x, z, h in [
        (-20.6, -3, 10),
        (-21, 5, 6),
        (14, -5, 8),
        (13, 4, 5),
        (-12, -11, 11),
        (-4, -12, 12),
        (-8, -12, 10),
        (-2, -19, 10),
    ]:
        f.tree(x, z, h, 3.37 if z < -6 else 0)
    if detail:
        wooded_bank(f)
        rng = Random(1208)
        for i in range(12):
            x = rng.uniform(-9.26, -6.1)
            z = rng.uniform(9.43, 10.92)
            m.crown(
                *f.p(x, 0.24, z),
                rng.uniform(0.31, 0.74),
                rng.uniform(0.38, 0.67),
                rng.choice(("#8b9b54", "#81a741", "#91ae64")),
                5,
            )
    for x, y, z in [
        (-4.15, 1.27, 2.68),
        (-4.8, 2.17, 3.26),
        (-0.8, 1.87, 1.3),
        (7.54, 3.5, -1.74),
        (5.95, 3.54, -1.42),
        (10, 4.38, -3.57),
        (8.72, 3.56, -2.17),
        (9.94, 1.76, 2.03),
        (-5.82, 1.66, 3.4),
    ]:
        m.crown(*f.p(x, y, z), 1.21, 1.58, LEAVES[int(abs(x) * 3) % 5], 4)
    if detail:
        # Thin bamboo canes rise beside the walk, in front of the wooded bank.
        for j in range(10):
            x, z = -10 + 0.65 * j, -5.92 + 0.42 * cos(j)
            top = 6.95 + 1.3 * sin(j * 2)
            f.quad((x, 3, z), (x + 0.073, 3, z), (x + 0.24, top, z), (x + 0.17, top, z), "#768345")
            for k in range(3):
                a = top - k * 0.65
                f.tri((x + 0.15, a, z), (x - 0.32, a - 0.15, z), (x - 0.87, a - 0.53, z + 0.14), "#558343")
                f.tri((x + 0.15, a, z), (x + 0.69, a + 0.04, z), (x + 0.97, a - 0.22, z + 0.17), "#7b9b47")
    if not detail:
        for x, z in [(-7, 6), (-3.5, 5), (0.1, 4), (6.55, 5), (8.21, 5)]:
            rock(f, x, 0.1, z, 2.13, 1.13, 1.87, STONE[1])
    gate_crossing(f)
