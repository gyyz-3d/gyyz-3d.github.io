"""Mofan gate, seen from the west looking up the history walk."""

from math import cos, pi, sin, tau

from facade import LETTERS, Frame, strokes

from .landscape import grade

STONE, JOINT = "#e6d8bf", "#948675"
STEEL, GLASS = "#343f43", "#507786"


class Soffit:
    """Turn upright strokes onto the ceiling, with the tops towards the street."""

    def __init__(self, frame, height):
        self.frame = frame
        self.height = height
        self.detail = frame.detail

    def quad(self, a, b, c, d, color):
        self.frame.quad(*((x, self.height - relief * 0.5, z) for x, z, relief in (a, b, c, d)), color)


def portal(f, y):
    h = y + 4.86
    for s in (-1, 1):
        pier = f.at(s * 6.4, 0)
        pier.box(0, y + 2.41, 0, 2, 4.9, 4.3, STONE)
        if not f.detail:
            continue
        for i in range(4):
            face = pier.at(0, 0, i * pi / 2)
            width, depth, columns = (4.3, 1, 4) if i % 2 else (2, 2.15, 2)
            for j in range(1, 8):
                face.face(0, y + j * 4.86 / 8, depth + 0.012, width, 0.017, JOINT)
            for j in range(1, columns):
                face.face(
                    width * (j / columns - 0.5),
                    y + 2.43,
                    depth + 0.012,
                    0.017,
                    4.86,
                    JOINT,
                )
            face.face(0, y + 0.14, depth + 0.014, width, 0.28, "#b9a88c")
    f.box(0, h + 0.44, 0, 14.86, 0.88, 4.4, STONE)
    f.box(0, h + 0.92, 0, 15, 0.1, 4.52, "#f8ebd6")
    f.box(0, h - 0.13, -1.75, 10.8, 0.26, 0.9, "#cabcaa")
    if not f.detail:
        return

    # Let the courses wrap around the exposed corners of the lintel.
    for sign in (-1, 1):
        end = f.at(0, 0, sign * pi / 2)
        for level in (0.21, 0.78):
            end.face(0, h + level, 7.449, 4.4, 0.024, JOINT)
        for j in (-1, 0, 1):
            end.face(j * 1.1, h + 0.44, 7.449, 0.021, 0.88, JOINT)
        f.beam(sign * 6.4, y + 0.16, 2.15, 2.04, 0.29, 0.065, "#b4a289")
    f.beam(0, h + 0.845, 2.2, 14.9, 0.065, 0.085, "#c7b598")
    # Blue enamel address plate and intercom on the left pier.
    for depth, w, h_plate, color in (
        (2.18, 0.67, 0.43, "#103675"),
        (2.19, 0.62, 0.38, "#e5eddf"),
        (2.20, 0.59, 0.35, "#1f55a4"),
    ):
        f.face(-6.83, y + 2.02, depth, w, h_plate, color)
    f.beam(-6.06, y + 1.46, 2.15, 0.2, 0.31, 0.07, "#a8aca6")
    f.face(-6.06, y + 1.47, 2.23, 0.14, 0.17, STEEL)

    # Warm coping, recessed joints and three rows of soffit panels.
    for face in (f, f.at(0, 0, pi)):
        for level in (0.21, 0.78):
            face.face(0, h + level, 2.215, 14.86, 0.022, JOINT)
        for i in range(-6, 7):
            face.face(i * 1.08, h + 0.39, 2.215, 0.017, 0.78, JOINT)
    f.tile(0, h - 0.012, 0.45, 10.8, 3.5, "#867664")
    for i in range(10):
        x = (i - 4.5) * 1.08
        for j in range(3):
            f.tile(x, h - 0.024, 0.45 + (j - 1) * 3.5 / 3, 1.057, 1.144, "#dbccb6")
        if i:
            f.face(x - 0.54, h - 0.13, -1.285, 0.02, 0.26, JOINT)
            f.tile(x - 0.54, h - 0.27, -1.75, 0.02, 0.9, JOINT)

    # Recessed lighting flanks the inscription without obscuring the strokes.
    for s in (-1, 1):
        for x in (-3.78, -1.62, 1.62, 3.78):
            f.box(x, h - 0.046, 0.45 + s * 1.17, 0.76, 0.04, 0.24, STEEL)
            f.tile(x, h - 0.078, 0.45 + s * 1.17, 0.65, 0.14, "#fff3ce")
    ceiling = Soffit(f, h)
    for i, index in enumerate((0, 1, 3, 4, 5, 6)):
        x = (i - 2.5) * 1.08
        f.tile(x, h - 0.04, 0.45, 0.84, 1.15, "#c99a57")
        f.tile(x, h - 0.049, 0.45, 0.78, 1.09, "#843923")
        strokes(ceiling, LETTERS[index], x, 0.55, 0.15, 0.63, 0.93, "#ffe1a6", "#43291e")


def barriers(f, y):
    for s in (-1, 1):
        f.box(s * 3.64, y + 0.61, 0, 0.38, 1.26, 0.48, STEEL)
        x = s * 1.74
        f.box(x, y + 0.69, 0, 3.41, 0.94, 0.072, STEEL)
        f.face(x, y + 0.69, 0.05, 3.24, 0.78, "#a3d6eb")
        if not f.detail:
            continue
        f.face(s * 3.64, y + 0.64, 0.252, 0.3, 1.04, "#a5b0ab")
        f.face(s * 3.64, y + 1.05, 0.265, 0.18, 0.093, "#142e34")
        f.box(s * 0.065, y + 0.15, 0, 0.066, 0.3, 0.073, STEEL)
        f.face(x, y + 0.37, 0.065, 3.24, 0.14, "#399c74")
        # Skyline and book motif on the two printed leaves.
        for i, height in enumerate((0.1, 0.14, 0.07, 0.1, 0.17, 0.08)):
            f.face(x + (i - 2.5) * 0.15, y + 0.44 + height / 2, 0.068, 0.13, height, "#699cb3")
        for side in (-1, 1):
            edge = x + 1.62 * side
            f.tri(
                (edge, y + 0.57, 0.065),
                (edge, y + 0.44, 0.065),
                (edge - side * 0.84, y + 0.44, 0.065),
                "#399c74",
            )
            f.quad(
                (x, y + 0.55, 0.085),
                (x + side * 0.19, y + 0.63, 0.085),
                (x + side * 0.19, y + 0.72, 0.085),
                (x, y + 0.64, 0.085),
                "#f6eedb",
            )
        for i in range(8):
            a, b = i * pi / 4, (i + 1) * pi / 4
            f.tri(
                (x, y + 0.72, 0.07),
                (x + 0.16 * cos(a), y + 0.72 + 0.16 * sin(a), 0.07),
                (x + 0.16 * cos(b), y + 0.72 + 0.16 * sin(b), 0.07),
                "#b93e39",
            )

    # Open pedestrian passage, with the narrow barred leaf folded inward.
    for x in (-5.33, -3.93):
        f.box(x, y + 1.04, 0, 0.115, 2.12, 0.12, STEEL)
    f.box(-4.63, y + 2.08, 0, 1.5, 0.075, 0.12, STEEL)
    if f.detail:
        leaf = f.at(-3.93, -0.64, -pi / 2)
        for i in range(1, 9):
            leaf.face(i * 0.15 - 0.64, y + 1, 0, 0.036, 1.86, STEEL)
        for level in (0.08, 0.77, 1.92):
            leaf.box(0, y + level, 0, 1.28, 0.065, 0.085, STEEL)
        f.box(-3.93, y + 2.21, 0.07, 0.15, 0.18, 0.3, "#dadbd2")
        f.face(-3.93, y + 2.21, 0.23, 0.091, 0.103, STEEL)


def booth(f, y):
    f.box(0, y + 0.45, 0, 1.76, 0.94, 2.5, STONE)
    f.box(0, y + 1.46, 0, 1.73, 1.08, 2.47, GLASS)
    f.box(0, y + 2.18, 0, 1.82, 0.36, 2.56, STONE)
    for i, color in enumerate(("#307aa9", "#275887", "#377ca5", "#236191")):
        side = f.at(0, 0, i * pi / 2)
        w, d = (1.51, 0.97) if i % 2 else (0.97, 1.51)
        side.tri((-w, y + 2.5, d), (w, y + 2.5, d), (0, y + 3.09, 0), color)
        side.face(0, y + 2.43, d, w * 2, 0.14, "#214f79")
        if f.detail:
            # Close the overhanging soffit above the booth windows.
            side.tri((-w, y + 2.36, d), (w, y + 2.36, d), (0, y + 2.36, 0), "#344b5b")
            width, depth = (2.5, 0.91) if i % 2 else (1.76, 1.28)
            side.face(0, y + 1.39, depth - 0.023, width - 0.08, 0.94,
                      ("#223d48", "#345261", "#84acb9", "#709ba9"))
            side.face(0, y + 1.91, depth, width, 0.17, "#334b55")
            side.face(0, y + 1.38, depth, width, 0.045, "#9bb5bc")
            for j in (-1, 0, 1):
                side.face(j * (width / 2 - 0.04), y + 1.46, depth + 0.015, 0.08, 1.08, STEEL)
            side.face(0, y + 2.04, depth + 0.045, width, 0.08, JOINT)
            side.beam(0, y + 0.92, depth, width + 0.08, 0.086, 0.095, "#b9b4a7")
            for h in (0.32, 0.6):
                side.face(0, y + h, depth + 0.02, width, 0.025, JOINT)
            side.beam(0, y + 2.37, d - 0.11, 2 * w + 0.04, 0.085, 0.14, "#193e69")
            for j in range(-3, 4):
                x = j * w / 4
                side.quad((x - 0.018, y + 2.52, d), (x + 0.018, y + 2.52, d),
                          (0.04 * x + 0.018, y + 3.084, 0.04 * d),
                          (0.04 * x - 0.018, y + 3.084, 0.04 * d), "#5187ad")


def mirror(f, y):
    """Orange hood and faceted convex reflector tilted toward the lane."""
    f.box(0, y + 0.93, 0, 0.065, 1.87, 0.065, "#aeb3a6")
    center = y + 1.82
    f.box(0, y + 0.16, 0, 0.14, 0.32, 0.14, STEEL)
    f.box(0, center - 0.46, 0, 0.12, 0.1, 0.12, STEEL)

    def pt(angle, r, z):
        return r * cos(angle), center + r * sin(angle), z

    def tint(angle):
        h = sin(angle)
        if h > 0.36:
            return "#c7e1e7"
        if h > -0.15:
            return "#507567"
        return "#aa9580" if h > -0.56 else "#626a70"

    for i in range(24):
        a, b = i * tau / 24, (i + 1) * tau / 24
        f.tri(pt(a, 0.37, 0.06), pt(b, 0.37, 0.06), (0, center, -0.12), "#b9411e")
        f.quad(pt(a, 0.37, 0.06), pt(b, 0.37, 0.06), pt(b, 0.32, 0.12), pt(a, 0.32, 0.12), "#eb6029")
        if 2 <= i < 10:
            f.quad(pt(a, 0.37, 0.06), pt(b, 0.37, 0.06), pt(b, 0.37, 0.21), pt(a, 0.37, 0.21), "#ff803c")
        f.tri(pt(a, 0.32, 0.12), pt(b, 0.32, 0.12), (0, center, 0.21), (tint(a), tint(b), "#a4b9b4"))


def build(m, detail):
    f = Frame(m, detail, 58, 172, pi / 2)
    y = grade(58, 172) + 0.08
    portal(f, y)
    barriers(f.at(0, -1), y)
    booth(f.at(4.43, -2.75), y)
    if detail:
        mirror(f.at(5, -0.55, 0.62), y)
