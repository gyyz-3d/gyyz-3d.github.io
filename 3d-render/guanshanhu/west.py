"""West-facing library and the garden at Zhengben Academy.

The campus map identifies this as the library. The circular window, shading
fins, lettering and sculpture follow the west-facing photographs.
"""

import itertools
from math import atan2, cos, pi, sin, tau
from random import Random

from facade import Frame
from mesh import tint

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
SILVER = ("#bec4c7", "#fffcf3", "#e2e6e3", "#b3bbbe", "#57626b", "#a7aeb1", "#8b969e")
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
            (0.41, 1.05),
            (0.83, 0.92),
            (1, 0.54),
            (0.91, -0.84),
            (0.64, -1.02),
            (0.29, -0.98),
            (0.08, -0.88),
        ]
        colors = (*SILVER[:5], "#c9d5db", "#f7f4e8", "#a7b3b7", SILVER[-1])
    else:
        profile = [(0, 0.6), (1, 0.57), (0.8, -0.75), (0.12, -0.82)]
        colors = ("#e4e4df", "#939da3", "#b0b7b8", "#8d999f")
    previous = None
    for x, y, u, v, z, half, twist in smooth_sections(rows, steps if f.detail else 1):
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
    n = 9 if f.detail else 4
    rings = []
    for latitude in (-0.64, 0.02, 0.71) if f.detail else (0,):
        rings.append(
            [
                f.p(
                    x + radius * cos(latitude) * cos(tau * i / n),
                    y + radius * sin(latitude),
                    z + radius * cos(latitude) * sin(tau * i / n),
                )
                for i in range(n)
            ]
        )
    for i in range(n):
        f.m.tri(f.p(x, y - radius, z), rings[0][i - 1], rings[0][i], "#bd7526")
        f.m.tri(f.p(x, y + radius, z), rings[-1][i], rings[-1][i - 1], "#ffe798")
        if f.detail:
            f.m.quad(rings[0][i - 1], rings[1][i - 1], rings[1][i], rings[0][i], "#8a4d10")
            f.m.quad(
                rings[1][i - 1], rings[2][i - 1], rings[2][i], rings[1][i], "#fff4c1" if i == 4 else "#e7a12f"
            )


def sculpture(f):
    # The stone die and black tile podium share the axis of the main doors.
    f.box(0, 0.58, 0, 5.34, 1.02, 3.8, "#272731")
    f.box(0, 1.075, 0, 5.4, 0.1, 3.84, "#36363b")
    f.box(0, 2.19, 0, 2.34, 2.13, 2.34, "#e4d4b5")
    f.box(0, 3.28, 0, 2.45, 0.12, 2.43, "#f3e9cf")
    if f.detail:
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
    "院": [
        [(1, 15), (1, 2), (5, 1), (3, 6), (5, 9), (4, 11), (2, 10)],
        [(9, 0), (11, 2)],
        [(6, 5), (7, 2), (15, 2), (15, 5)],
        [(8, 6), (13, 5)],
        [(6, 9), (15, 8)],
        [(9, 9), (8, 12), (4, 15)],
        [(12, 9), (12, 14), (15, 14), (15, 12)],
    ],
    "書": [
        [(4, 2), (12, 1), (12, 5), (4, 6)],
        [(1, 4), (15, 3)],
        [(3, 8), (13, 7)],
        [(1, 10), (15, 9)],
        [(8, 0), (8, 9)],
        [(4, 11), (4, 16), (12, 15), (12, 10), (4, 11)],
        [(4, 13), (12, 12)],
    ],
    "本": [
        [(2, 5), (14, 4)],
        [(8, 0), (8, 16)],
        [(8, 5), (5, 9), (0, 13)],
        [(8, 5), (12, 9), (16, 12)],
        [(5, 12), (11, 11)],
    ],
    "正": [
        [(2, 2), (14, 1)],
        [(8, 2), (8, 14)],
        [(4, 7), (4, 14)],
        [(8, 8), (14, 7)],
        [(1, 15), (15, 13)],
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


def build(m, detail):
    academy(m, detail)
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
            m.tree(u, v, height, 0.1)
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


# Zhengben Academy is a diagrammatic garden. The campus illustration supplies
# the location and roof form. Three garden photographs inform the facade, pavilion and rockeries.
INK = "#313a4a"
TEAK = "#aa5230"
LACQUER = "#733525"
PORCELAIN = "#fff5d8"


def garden_wall(f, moon):
    # Each front/back annulus connects the hole to a square. The reveal
    # bridges both faces so that the opening remains clear even from the side.
    n = (24 if f.detail else 8) if moon else 8
    r = 1.67 if moon else 0.72
    half = 2.23
    center = 2.25
    sides = []
    for z in (-0.24, 0.24):
        outer, trim, inner = [], [], []
        for i in range(n):
            angle = tau * (i + (0.5 if not moon else 0)) / n
            u, v = cos(angle), sin(angle)
            unit = half / max(abs(u), abs(v))
            outer.append(f.p(u * unit, center + v * unit, z))
            trim.append(f.p(u * (r + 0.14), center + v * (r + 0.14), z))
            inner.append(f.p(u * r, center + v * r, z))
        f.m.band(outer, trim, PORCELAIN)
        f.m.band(trim, inner, INK)
        sides.append(inner)
    f.m.band(sides[0], sides[1], "#564234")
    if not moon:
        for i in range(-2, 3):
            length = 1.34 if abs(i) < 2 else 0.89
            f.face(0, center + i * 0.21, 0, length, 0.062, INK)
            if f.detail:
                f.face(i * 0.21, center, 0.025, 0.066, length, INK)
    f.box(0, 4.57, 0, half * 2 + 0.06, 0.21, 0.84, INK)
    f.box(0, 0.25, 0, half * 2, 0.48, 0.53, "#716866")
    if f.detail:
        for i in range(-8, 9):
            f.tile(i * 0.26, 4.696, 0, 0.11, 0.9, "#474f5d")


def academy_hall(f):
    """Wooden gable and paired lattice doors facing the cascades."""
    vermilion, wood = "#ae332b", "#eda469"
    f.box(0, 5.98, -4.3, 10, 4.26, 8.6, wood)
    f.box(0, 2, -4.3, 10.12, 4, 9.2, "#a78263")
    f.box(-0.26, 4.03, 0, 12.9, 0.19, 1.78, TEAK)
    for sign in (-1, 1):
        wall = f.at(sign * 5, -4.3, -sign * pi / 2)
        for x in (-3.92, 0, 3.92):
            wall.beam(x, 6.08, 0.02, 0.22, 4.25, 0.11, vermilion)
        if f.detail:
            for i in range(19):
                wall.face(0, 4.27 + i * 0.207, 0.04, 8.5, 0.029, "#bf6842")

    # The slope of the infill, verge and projecting purlins is shared.
    def roof(x):
        return 11.38 - abs(x) * 0.56

    for end in (0, -8.6):
        f.tri((-5, 8.1, end), (5, 8.1, end), (0, roof(0), end), "#d28a4b")
    for sign in (-1, 1):
        x = sign * 5.94
        for z, color in ((0.96, "#5a4b3b"), (-9.3, INK)):
            f.quad((0, roof(0), z), (x, roof(x), z), (x, roof(x) - 0.18, z), (0, roof(0) - 0.18, z), color)
        f.quad((0, roof(0), 0.96), (x, roof(x), 0.96), (x, roof(x), -9.3), (0, roof(0), -9.3), INK)
        f.quad(
            (0, roof(0) - 0.18, 0.96),
            (x, roof(x) - 0.18, 0.96),
            (x, roof(x) - 0.18, -9.3),
            (0, roof(0) - 0.18, -9.3),
            "#472628",
        )
        f.quad(
            (0, roof(0), 0.99),
            (x, roof(x), 0.99),
            (x, roof(x) + 0.11, 0.99),
            (0, roof(0) + 0.11, 0.99),
            "#e3dbca",
        )
        if f.detail:
            for j in range(36):
                z = 0.96 - j * 0.287
                f.quad(
                    (0, roof(0) + 0.04, z),
                    (x, roof(x) + 0.04, z),
                    (x, roof(x) + 0.04, z - 0.09),
                    (0, roof(0) + 0.04, z - 0.09),
                    "#666876",
                )
        x = 2.4 * sign
        f.face(x, 5.54, 0.09, 2.5, 2.97, "#481e19")
        for leaf in (-0.58, 0.58):
            u = x + leaf
            f.face(u, 5.5, 0.13, 1.12, 2.74, "#922329")
            f.face(u, 5.79, 0.17, 0.88, 1.34, "#302229")
            if f.detail:
                f.face(u, 4.59, 0.17, 0.83, 0.65, "#7a2222")
                for s in (-1, 1):
                    f.face(u + s * 0.21, 5.79, 0.2, 0.055, 1.34, "#d36648")
                    for h in (5.36, 6.22):
                        f.face(u + s * 0.32, h, 0.2, 0.24, 0.06, "#d36648")
                for h in (5.48, 6.1):
                    f.face(u, h, 0.21, 0.88, 0.063, "#ce5d42")
                f.face(u - leaf * 0.74, 4.96, 0.19, 0.07, 0.22, "#dda13e")
        if f.detail:
            f.beam(x, 6.99, 0.02, 2.66, 0.14, 0.25, "#7d241c")
            f.face(sign * 4.84, 6.24, 0.34, 0.24, 3.61, "#64151d")
    for i in range(-3, 4):
        x = 1.61 * i
        top = roof(x) - 0.23
        bottom = 4.09 if i in (-3, 0, 3) else 8.04
        f.beam(x, (top + bottom) / 2, 0.06, 0.3, top - bottom, 0.24, vermilion)
        if f.detail:
            f.box(x, top - 0.13, 0.53, 0.21, 0.24, 0.89, "#6e251e")
            for j in range(8):
                a, b = j * pi / 4, (j + 1) * pi / 4
                f.tri(
                    (x, top - 0.13, 1.01),
                    (x + 0.161 * cos(a), top - 0.13 + 0.161 * sin(a), 1.01),
                    (x + 0.161 * cos(b), top - 0.13 + 0.161 * sin(b), 1.01),
                    "#d84434",
                )
    for y, w in ((8.1, 10.05), (8.94, 7.43), (9.81, 4.48)):
        f.beam(0, y, 0.09, w, 0.25, 0.19, vermilion)
    f.box(0, 9.18, 0.37, 3.96, 1.19, 0.18, "#3b1e20")
    nameplate(f, "院書本正", 0, 9.18, 0.496, 0.75)
    if f.detail:
        for i in range(32):
            y = 4.27 + 0.207 * i
            width = min(10, 2 * (11.38 - y) / 0.56)
            f.face(0, y, 0.039, width, 0.026, "#c57847")
        for y in (8.65, 9.71):
            f.face(0, y, 0.48, 3.83, 0.035, "#b97739")
        # Colour and outline only. No legible wording on the notice or pillars.
        f.face(0.68, 6.46, 0.11, 0.82, 1.34, PORCELAIN)
        f.face(0.68, 6.46, 0.15, 0.73, 1.26, "#bcd3da")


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
                f.box((t - 0.5) * w, y + 0.64 + rise * t, 0, 0.069, 0.94, 0.061, "#88302a")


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
    for x, start, end, high, low, w, steps, color in [
        (0, -4.9, -1.98, 4.125, 2.82, 1.96, 7, TEAK),
        (-11.95, 1.1, 5.6, 2.82, 0.58, 2.54, 12, TEAK),
        (11.32, -4.9, 5.45, 4.125, 0.12, 1.64, 21, "#988769"),
    ]:
        n = steps if f.detail else 1
        for i in range(n):
            z, a = start + (end - start) * i / n, start + (end - start) * (i + 1) / n
            h, b = high + (low - high) * i / n, high + (low - high) * (i + 1) / n
            if f.detail:
                f.tile(x, h, (z + a) / 2, w, a - z, color)
                if color == TEAK:
                    f.tile(x, h + 0.021, a - 0.041, w, 0.079, "#c57750")
                    for sign in (-1, 1):
                        f.tile(x + sign * (w / 2 - 0.18), h + 0.022, a - 0.14, 0.05, 0.05, "#633223")
                for sign in (-1, 1):
                    edge = x + sign * w / 2
                    f.tri((edge, h, z), (edge, h, a), (edge, b, a), "#ad977a")
                f.face(x, (h + b) / 2, a, w, h - b, "#693d2d")
            else:
                f.quad((x - w / 2, h, z), (x + w / 2, h, z), (x + w / 2, b, a), (x - w / 2, b, a), color)
        for s in (-1, 1):
            side = f.at(x + s * w / 2, (start + end) / 2, pi / 2)
            side.quad(
                (-(end - start) / 2, 0, 0),
                (-(end - start) / 2, high, 0),
                ((end - start) / 2, low, 0),
                ((end - start) / 2, 0, 0),
                "#ad977a",
            )
            if f.detail and x < 10:
                railing(side, end - start, high, low - high)
    f.box(-11.95, 2.64, -0.1, 2.72, 0.36, 2.42, TEAK)
    f.box(-11.95, 0.29, 9.5, 2.54, 0.58, 7.82, TEAK)
    railing(f.at(-10.7, 9.48, pi / 2), 7.73, 0.58)
    for i in range(4):
        f.box(-11.95, 0.24 - i * 0.059, 13.56 + i * 0.37, 2.54, 0.49 - i * 0.115, 0.4, TEAK)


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

    def pt(t, r, lift=0):
        return 3.64 * t * r, 9.12 - 3.6 * r + 1.02 * r * r + 0.49 * t**6 * r**2 + lift, 3.64 * r

    n = 25 if f.detail else 4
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
        for i in range(n):
            a, b = 2 * i / n - 1, 2 * (i + 1) / n - 1
            mid = (a + b) / 2
            side.tri(pt(a, 0.5), (0, 9.12, 0), pt(b, 0.5), "#7d7a74")
            side.quad(pt(a, 0.5), pt(b, 0.5), pt(b, 1), pt(a, 1), "#706e69")
            side.quad(pt(a, 1), pt(b, 1), pt(b, 1, -0.27), pt(a, 1, -0.27), "#ac3628")
            if f.detail:
                # Upswept eaves, clay barrel tiles and their shadowed mouths.
                for t, shade in ((a, "#aaa7a0"), (b, "#88877f")):
                    side.tri((0, 9.12, 0), pt(t, 0.5), pt(mid, 0.5, 0.1), shade)
                    side.quad(pt(t, 0.5), pt(mid, 0.5, 0.1), pt(mid, 1.036, 0.12), pt(t, 1.036), shade)
                side.tri(pt(a, 1.036), pt(mid, 1.036, 0.12), pt(b, 1.036), "#504b45")
                side.tri(pt(a, 1.036), pt(mid, 1.036, -0.093), pt(b, 1.036), "#bbb3a2")
                side.quad(pt(a, 0.74, -0.09), pt(b, 0.74, -0.09), pt(b, 1, -0.27), pt(a, 1, -0.27), "#55251c")
        if f.detail:
            for r, t in ((0.01, 0.5), (0.5, 0.85), (0.85, 1), (1, 1.05)):
                side.quad(pt(0.94, r), pt(1, r, 0.17), pt(1, t, 0.17), pt(0.94, t), "#aca79d")
                side.quad(pt(1, r, 0.17), pt(1, r), pt(1, t), pt(1, t, 0.17), "#625d55")
            for sign in (-1, 1):
                side.quad(
                    (sign * 2.56, 5.77, 2.58),
                    (sign * 2.56, 6.22, 2.58),
                    (sign * 1.88, 6.32, 2.58),
                    (sign * 2.1, 6.18, 2.58),
                    "#7c231b",
                )
    for y, r, h in (
        [(9.23, 0.35, 0.4), (9.5, 0.24, 0.32), (9.81, 0.127, 0.45)] if f.detail else [(9.36, 0.26, 0.67)]
    ):
        f.m.crown(*f.p(0, y, 0), r, h, "#57544c", 6)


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
        base, tip = tint(color, "#173338", 0.48), tint(color, "#ffdfa6", 0.21)
        f.m.band(foot, crest, (base, tip, color, base))
    else:
        f.m.band(foot, crest, color)
    for i in range(1, 4):
        f.m.tri(crest[0], crest[i], crest[i + 1], color)


STONE = ("#5e5a50", "#817b6d", "#625f56", "#978b75", "#494942")
LEAVES = ("#527444", "#456c39", "#7e983f", "#95ae5d", "#60944a")


def cascade(f, rng, path):
    """Wet shelves separate each drop. Broken highlights follow the falling water."""
    for x, y, z, w, u, v, t, width in path:
        # A wide flat ledge supports the lip, with a distinct pool between drops.
        rock(f, x, 0.02, z - 0.98, w + 1.63, y - 0.14, 1.94, "#534f46")
        f.tile(x, y, z - 0.86, w + 0.36, 1.74, "#668882")
        if f.detail:
            for sign in (-1, 1):
                f.box(x + sign * (w / 2 + 0.19), y - 0.18, z - 0.76, 0.41, 0.44, 1.64, "#625d50")
        f.face(x, y - 0.15, z - 0.012, w + 0.92, 0.28, "#46493e")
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
    # Split into unequal streams: each pitches forward over the edge and
    # then drops almost vertically, leaving narrow glimpses of the rock.
    for j in range(13):
        a = j / 13 - 0.5
        b = a + rng.uniform(0.052, 0.092)
        bias = rng.uniform(0.018, 0.091)

        def ribbon(fraction, fall, drift, bias=bias):
            return (
                (x + w * fraction) * (1 - fall) + (u + width * fraction) * fall,
                y + (v - y) * fall,
                z + (t - z) * drift + bias,
            )

        start, edge, end = [(ribbon(a, h, d), ribbon(b, h, d)) for h, d in ((0, 0), (0.16, 0.55), (1, 1))]
        f.quad(*start, *reversed(edge), rng.choice(("#abcdc9", "#7ea7aa", "#bed1cc")))
        f.quad(*edge, *reversed(end), rng.choice(("#7b989c", "#83a4aa", "#9ebbbb", "#c4d2ce")))
        for k in range(2):
            h = rng.uniform(0.16, 0.74)
            s = ribbon(a, h, 0.55 + 0.45 * (h - 0.16) / 0.84)
            f.tri(
                (s[0], s[1], s[2] + 0.018),
                (s[0] + 0.036, s[1], s[2] + 0.018),
                (end[0][0], v, end[0][2] + 0.025),
                "#e3ebe7",
            )
        f.m.crown(
            *f.p(end[0][0], v + 0.04, t + rng.uniform(0.07, 0.26)),
            rng.uniform(0.085, 0.2),
            0.13,
            "#d9e5df",
            3,
        )


def water_garden(f):
    rng = Random(57)
    # Both falls drain to a low irregular pond below the bank.
    bank = [
        (-11, 5),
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
        (-6.9, 8.15),
        (-10.6, 7.32),
        (-11, 5),
    ]
    for (x, z), (u, v) in itertools.pairwise(bank):
        f.tri((-1, 0.32, 5.66), (x, 0.32, z), (u, 0.32, v), "#628c7d")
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
            (-8.3, 3.7, 3.54, 0.54, -8.23, 2.27, 3.89, 0.77),
            (-8.51, 2.26, 4.65, 0.82, -8.38, 0.32, 5.19, 1.04),
        ],
    )
    cascade(
        f,
        rng,
        [
            (3.24, 4.02, 0.73, 1.21, 3.17, 1.9, 1.21, 1.42),
            (3.12, 1.9, 2.47, 1.78, 3.26, 1.12, 2.76, 1.94),
            (3.56, 1.12, 3.98, 2.33, 3.64, 0.32, 4.48, 2.59),
        ],
    )
    for x, y, z, w in ((-5.54, 1.81, 2.81, 3.45), (7.88, 3.14, -1.64, 4.51)):
        f.box(x, y / 2, z, w - 0.16, y, 1.34, "#73814b")
        f.box(x, y + 0.19, z, w, 0.56, 1.43, "#517a3d")
    if f.detail:
        # Broken concentric ripples where each final sheet reaches the pond.
        for x, z, width in ((-8.38, 5.19, 1.04), (3.64, 4.48, 2.59)):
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
                        ripple(k + 0.97, 0.053),
                        ripple(k, 0.053),
                        ("#c3d9cc", "#98b9ad")[j % 2],
                    )
        for i in range(22):
            f.tile(
                rng.uniform(-8.9, 7.3),
                0.354,
                rng.uniform(5.72, 7.18),
                rng.uniform(0.17, 0.84),
                0.05,
                "#93b6a2",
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
                f.m.crown(*f.p(a, y + 0.89, b), rng.uniform(0.41, 0.82), 0.83, rng.choice(LEAVES), 4)
        for i in range(13):
            x = -5.26 + 0.24 * i
            f.m.crown(*f.p(x, 2.26, 3.45), 0.71, 0.91, rng.choice(LEAVES), 4)
    if f.detail:
        # Pond path and the small louvred lamps just beyond the stone border.
        f.tile(-0.3, 0.147, 8.93, 21.5, 1.09, "#cac4ad")
        for x in (-9.8, -0.36, 8.81):
            f.box(x, 0.44, 9.55, 0.36, 0.73, 0.35, "#55554a")
            for i in range(4):
                f.face(x, 0.53 + i * 0.078, 9.741, 0.28, 0.038, "#f7e3b6")
        for i in range(29):
            x = rng.uniform(-11, 10)
            z = rng.uniform(-10, -6) if x < -2 else rng.uniform(-22, -18)
            f.m.crown(
                *f.p(x, rng.uniform(4.9, 9.95), z),
                rng.uniform(1.2, 2.4),
                rng.uniform(2, 4),
                rng.choice(("#4a7543", "#417353", "#587e46", "#708c3a")),
                4,
            )
    # Low arching maple between the two falls.
    f.m.cyl(*f.p(-2.76, 2.45, 2.15), 0.12, 3.4, "#5c3527", 5)
    for i in range(18 if f.detail else 4):
        a = tau * i / 13
        r = 1.96 * (1 - i / 26)
        x = -2.76 + r * cos(a)
        y = 3.66 + i * 0.065
        if f.detail:
            f.quad(
                (-2.8, 2, 2),
                (-2.66, 2, 2),
                (x + 0.11, y, 2.15 + r * sin(a)),
                (x, y, 2.15 + r * sin(a)),
                "#633b26",
            )
        f.m.crown(
            *f.p(x, y, 2.15 + r * sin(a)),
            0.99,
            1.06,
            rng.choice(("#933929", "#b05c34", "#a34a2c", "#bf7344")),
            5,
        )


def garden_bust(f):
    """A dark bronze in a long coat, with folded sleeves and a rectangular stone plinth."""
    black, bronze = "#303438", "#263936"
    f.box(0, 0.185, 0, 2.29, 0.27, 1.78, "#484645")
    f.box(0, 0.89, 0, 1.62, 1.29, 1.21, black)
    f.box(0, 1.57, 0, 1.82, 0.17, 1.37, "#414445")

    def loft(profile, color, n=10):
        prev = None
        for x, y, z, w, d in profile:
            ring = [f.p(x + w * cos(tau * j / n), y, z + d * sin(tau * j / n)) for j in range(n)]
            if prev:
                f.m.band(prev, ring, color)
            prev = ring
        for j in range(1, n - 1):
            f.m.tri(prev[0], prev[j], prev[j + 1], color)

    loft(
        [
            (0, 1.63, 0, 0.85, 0.51),
            (0, 2.23, 0, 0.87, 0.59),
            (0, 2.9, 0, 0.92, 0.54),
            (0, 3.11, 0, 0.76, 0.47),
            (0, 3.35, 0, 0.33, 0.33),
        ],
        bronze,
        10 if f.detail else 5,
    )
    if not f.detail:
        f.m.crown(*f.p(0, 3.8, 0.04), 0.435, 1.09, bronze, 5)
        return
    loft(
        [
            (0, 3.17, 0, 0.32, 0.31),
            (0, 3.38, 0, 0.22, 0.26),
            (0, 3.48, 0.108, 0.235, 0.341),
            (0, 3.76, 0.037, 0.386, 0.45),
            (0, 4.07, 0, 0.398, 0.444),
            (0, 4.22, -0.03, 0.339, 0.37),
            (0, 4.31, -0.04, 0.2, 0.25),
            (0, 4.34, -0.04, 0.1, 0.11),
        ],
        "#31423f",
        12,
    )
    for s in (-1, 1):
        f.m.crown(*f.p(s * 0.39, 3.77, 0.06), 0.077, 0.235, bronze, 5)
        f.m.crown(*f.p(s * 0.147, 3.87, 0.449), 0.11, 0.058, "#192927", 5)
        loft(
            [
                (s * 0.66, 1.66, 0.13, 0.23, 0.34),
                (s * 0.79, 2.03, 0.21, 0.33, 0.43),
                (s * 0.87, 2.49, 0.06, 0.31, 0.38),
                (s * 0.82, 2.97, 0, 0.21, 0.29),
                (s * 0.67, 3.1, 0, 0.09, 0.17),
            ],
            "#2d403b",
            7,
        )
        f.quad((s * 0.33, 3.28, 0.25), (s * 0.41, 3.25, 0.23), (0.08, 2.87, 0.56), (0, 2.88, 0.56), "#52605b")
    loft(
        [(0, 3.74, 0.488, 0.081, 0.067), (0, 3.84, 0.46, 0.069, 0.067), (0, 3.93, 0.421, 0.04, 0.04)],
        "#52645d",
        5,
    )
    f.face(0, 3.63, 0.487, 0.17, 0.026, "#1e3028")
    for y in (2.8, 2.58, 2.36):
        f.face(-0.013, y, 0.596, 0.19, 0.046, "#667171")
    for s in (-1, 1):
        loft(
            [
                (s * 0.27, 1.8, 0.5, 0.18, 0.21),
                (s * 0.47, 1.92, 0.56, 0.3, 0.22),
                (s * 0.76, 2.12, 0.36, 0.29, 0.36),
                (s * 0.85, 2.33, 0.21, 0.22, 0.27),
            ],
            "#354945",
            6,
        )
    f.box(0.33, 2.07, 0.57, 0.67, 0.82, 0.13, "#232b2c", 0.16)
    f.m.crown(*f.p(-0.22, 1.98, 0.63), 0.26, 0.32, "#42504a", 7)
    f.m.crown(*f.p(0.29, 1.87, 0.65), 0.28, 0.34, "#42504a", 7)
    rng = Random(191)
    for i in range(13):
        a = tau * i / 13
        x, z = 1.61 * cos(a), 1.11 * sin(a)
        f.m.crown(*f.p(x, 0.32, z), 0.56, 0.67, rng.choice(LEAVES), 4)
        f.m.crown(*f.p(x, 0.64, z), 0.31, 0.28, rng.choice(("#c92242", "#ec5b6a", "#bd2332")), 4)


def academy(m, detail):
    # The academy's bank meets the hill behind the reading room. The wall
    # and moon gate turn along the western flank, preserving the pond view.
    f = Frame(m, detail, 291, 416, 0)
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
        f.quad((-14, y, z), (13, y, z), (13, b, a), (-14, b, a), "#98aa62")
        for x in (-14, 13):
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
    garden_bust(f.at(5.55, 9.59, 0.1))
    for i in range(3):
        garden_wall(f.at(-14, 2 + i * 4.46, -pi / 2), i == 1)
    for x, z, h in [
        (-17, -3, 10),
        (-17, 5, 6),
        (14, -5, 8),
        (13, 4, 5),
        (-12, -11, 11),
        (-4, -12, 12),
        (-8, -12, 10),
        (-2, -19, 10),
    ]:
        f.tree(x, z, h, 3.37 if z < -6 else 0)
    if detail:
        rng = Random(1208)
        for i in range(12):
            x = rng.uniform(-16, 13)
            z = rng.uniform(-25, -18)
            # Keep the rear windbreak out of the ridge and preserve a clean
            # silhouette at the garden camera's shallow viewing angle.
            if x > 7:
                z -= 8
            z = min(z, -21)
            m.crown(
                *f.p(x, rng.uniform(4, 9) - (4 if x > 7 else 0), z),
                rng.uniform(2.3, 4.7),
                rng.uniform(5, 9),
                rng.choice(("#679255", "#34836a", "#82aa62", "#557c50")),
                5,
            )
        # A continuous tree line behind the eaves, well clear of the roof.
        m.crown(*f.p(12, 7, -25), 6.2, 13, "#486e50", 7)
        for i in range(12):
            x = rng.uniform(-11, -6.1)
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
    f.tile(0, 0.091, 17.43, 28, 6.93, "#d3c3a4")
