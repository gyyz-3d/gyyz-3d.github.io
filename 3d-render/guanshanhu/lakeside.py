"""North bank silhouette and garden details from the Yaya Lake photograph."""

from itertools import pairwise
from math import atan2, cos, hypot, sin, tau

from facade import Frame
from mesh import ring

from .architecture import roof, window
from .pool import cycad

STONE = "#f2e8d9"
BRICK = "#ce7351"
SLATE = "#375777"


def north_block(m, detail):
    """Unnumbered building east of No. 9. The lake faces both long elevations."""
    f = Frame(m, detail, 340, -16, -0.023)
    f.tile(0, 0.07, 0, 44, 24, "#8d9369")
    f.tile(0, 0.09, 0, 42, 22, "#c8bba3")
    # The taller wing steps back behind an open gallery on the penultimate floor.
    rear = f.at(0, -4)
    rear.box(0, 9, -1, 40, 18, 8, BRICK)
    rear.box(0, 16.3, 4, 40, 3.4, 2, BRICK)
    rear.box(0, 5.4, 4, 40, 10.8, 2, BRICK)
    rear.face(0, 12.7, 3.04, 40, 3.8, "#603e38")
    rear.box(0, 11.25, 4.8, 40, 0.9, 0.4, BRICK)
    for i in range(7):
        x = (i - 3) * 6.5
        rear.box(x, 14.3, 4.82, 0.56, 7.2, 0.8, STONE)
        if i < 6:
            window(rear, x + 3.25, 16.32, 5, 5.76, 1.96, 5)
            rear.box(x + 3.25, 12.96, 4.76, 1.32, 2.52, 0.46, BRICK)
    for y in (11.73, 14.62, 17.62):
        rear.beam(0, y, 5, 40, 0.16, 0.26, STONE)
    if detail:
        rear.face(0, 12.19, 5.08, 39, 0.094, "#c1cdcf")
        for i in range(-17, 18):
            rear.face(i * 1.13, 11.97, 5.07, 0.073, 0.45, "#778e9a")
        for i in range(-2, 3):
            rear.face(i * 6.5, 12.9, 3.11, 1.37, 2.95, "#304551")
    roof(rear, 41.3, 11.4, 18.26, 1.63, SLATE)
    for x, h in [(-17.7, 22.2), (12.8, 21.3)]:
        rear.box(x, h / 2, -3.5, 4.7, h, 4.6, "#c06646")
        rear.tile(x, h + 0.03, -3.5, 4.8, 4.7, "#df9670")
        rear.face(x, h - 1.24, -1.16, 0.98, 1.35, "#3c505b")
    # Continuous window bands on the return and street elevations.
    for side in (-1, 1):
        end = rear.at(20 * side, 0, -side * tau / 4)
        for i in range(5):
            window(end, side * 1.05, 1.92 + i * 3.6, 0, 3.36, 1.86, 3)
        back = rear.at(side * 5, 0, tau / 2)
        for i in range(5):
            y = 1.92 + i * 3.6
            back.face(0, y, 5.04, 9.6, 1.85, "#345469")
            back.face(0, y - 0.93, 5.09, 9.6, 0.14, STONE)
    front = f.at(1.5, 5.2)
    front.box(0, 5.4, 0, 35, 10.8, 8, BRICK)
    front.box(0, 1.7, 0.1, 35.1, 3.4, 8, "#66493f")
    front.face(0, 1.67, 4.14, 34.5, 3.1, "#324b53")
    for i in range(8):
        x = (i - 3.5) * 4.9
        front.box(x, 1.67, 4.22, 0.56, 3.34, 0.42, BRICK)
        if i < 7:
            if detail:
                window(front, x + 2.45, 1.82, 4.16, 4.12, 2.8, 4)
            for y in (5.16, 8.92):
                window(front, x + 2.45, y, 4, 4.38, 2.28, 4)
            if detail:
                front.beam(x, 7, 4, 0.42, 7.2, 0.26, BRICK)
    for y in (3.57, 4, 7.76, 10.58):
        front.beam(0, y, 4, 35.2, 0.2 if y < 10 else 0.78, 0.44, STONE)
    if detail:
        # A short flight visible through the trees at the west end.
        for i in range(12):
            front.box(-14.2 - i * 0.4, 3.45 - i * 0.29, 5.25, 0.42, 0.3, 1.6, "#c7b7aa")
        for z in (4.46, 6.04):
            front.quad((-19, 0, z), (-14, 3.52, z), (-14, 4.24, z), (-19, 0.72, z), STONE)
        front.beam(-13.04, 3.46, 4, 1.98, 0.28, 2.1, STONE)
    roof(front, 36.1, 9, 11.19, 1.4, SLATE)
    for s in (-1, 1):
        end = front.at(17.5 * s, 0, -s * tau / 4)
        for y in (5.16, 8.92):
            window(end, 0, y, 0, 6.48, 2.28, 5)
        front.box(14.5 * s, 11.52, 2.8, 4.2, 1.92, 3, STONE)


def balustrade(m, rim, detail):
    """Pale inset panels, open slots and square posts along the coping."""
    for (x, _, z), (u, _, v) in pairwise(rim):
        length = hypot(u - x, v - z)
        f = Frame(m, detail, x, z, atan2(v - z, u - x))
        f.face(length / 2, 0.94, 0, length, 0.74, "#e4d8ce")
        if detail:
            f.box(0, 1.12, 0, 0.31, 1.14, 0.32, STONE)
            f.tile(0, 1.69, 0, 0.37, 0.38, "#fff5df")
            f.box(length / 2, 1.49, 0, length, 0.13, 0.19, STONE)
            if length > 0.58:
                for side in (-1, 1):
                    f.face(length / 2, 0.97, side * 0.04, length - 0.5, 0.47, "#fff1e5")
                f.tile(length / 2, 1.315, 0, length, 0.18, STONE)
            f.face(length / 2, 1.37, 0, 0.1, 0.2, STONE)


def sculpture(f):
    """Tapered tail, arched back and upturned open jaws of the garden figure."""
    m = f.m
    count = 12
    # Cross-sections along the spine. Warm belly, green patina and pale highlights.
    spine = [
        (-4.2, 0.33, 0.04, 0.04),
        (-3.2, 0.46, 0.16, 0.14),
        (-2.2, 0.76, 0.3, 0.27),
        (-1.36, 1.14, 0.49, 0.48),
        (-0.72, 1.44, 0.67, 0.69),
        (0.08, 1.61, 0.79, 0.84),
        (0.79, 1.77, 0.71, 0.8),
        (1.3, 1.99, 0.5, 0.55),
        (1.59, 2.27, 0.36, 0.37),
        (1.78, 2.62, 0.28, 0.35),
        (1.92, 2.84, 0.21, 0.26),
    ]
    angles = [i * tau / count for i in range(count)]
    loops = [[f.p(x, y + h * cos(a), r * sin(a)) for a in angles] for x, y, r, h in spine]
    for left, right in pairwise(loops):
        for i, a in enumerate(angles):
            t = cos(a - tau / (2 * count))
            tone = "#d4bd87" if t > 0.66 else "#8b946f" if t > -0.45 else "#ac7344"
            m.quad(left[i - 1], left[i], right[i], right[i - 1], tone)
    for s in (-1, 1):
        for x, y, r in [(-0.79, 1.5, 0.38), (0.83, 1.62, 0.32)]:
            step = (0.29 if x > 0 else -0.36) + s * 0.17
            hip = ring(*f.p(x, y, s * 0.56), r, 6)
            knee = ring(*f.p(x + (0.06 if x > 0 else -0.13), 0.78, s * 0.73), r * 0.74, 6)
            ankle = ring(*f.p(x + step, 0.12, s * 0.78), 0.17, 6)
            m.band(ankle, knee, "#797955")
            m.band(knee, hip, "#92936a")
            m.crown(*f.p(x, y, s * 0.56), r, 2 * r, "#979672")
            m.crown(*f.p(x + step + 0.1, 0.11, s * 0.78), 0.26, 0.29, "#9b784f")
    head = f.at(1.86, 0, 0.9, lift=2.83)
    m.crown(*head.p(0, 0, 0), 0.34, 0.68, "#9c9b79", 8)
    for side in (-1, 1):
        m.crown(*head.p(0.07, 0.12, side * 0.32), 0.052, 0.105, "#282c24")
    # Flatten the inner arc of each jaw so the two rows of teeth frame a dark throat.
    for upper in (True, False):
        sections = []
        sign = 1 if upper else -1
        for x, r in [(0.05, 0.27), (0.41, 0.24), (0.54, 0.19), (0.6, 0.01)]:
            y = x * (0.74 if upper else 0.1) - 0.09
            sections.append(
                [head.p(x, y + sign * r * 0.7 * sin(i * tau / 12), r * cos(i * tau / 12)) for i in range(7)]
            )
        for a, b in pairwise(sections):
            for i in range(6):
                m.quad(a[i], b[i], b[i + 1], a[i + 1], "#a9a781" if upper else "#c58f50")
            m.quad(a[0], b[0], b[-1], a[-1], "#8f4026")
        for i in range(-3, 4):
            z = i * 0.054
            x = 0.57 - abs(z) * 0.45
            y = x * (0.74 if upper else 0.1) - 0.09
            head.tri((x, y, z - 0.025), (x, y, z + 0.025), (x - 0.02, y - sign * 0.086, z), STONE)


def garden(m, detail):
    # Widen the western walk into a paved apron beside the sculpture.
    f = Frame(m, detail, 303.8, 55.8, 1.05)
    f.tile(0, 0.104, 3, 13, 10, "#c6b5a2")
    f.tile(0, 0.12, 0, 13, 4, "#71934e")
    f.tile(0, 0.14, 2.06, 13, 0.12, "#e7d0b5")
    if detail:
        for i in range(5):
            f.tile(0, 0.126, 3.1 + i, 13, 0.044, "#ae9d89")
        cycad(f.at(3.65, 0.24, lift=-0.35), False, 0.4)
        sculpture(f.at(0, 0, lift=0.14))
        for i in range(6):
            for j in range(-3, 4):
                f.tile(1.8 * j + 0.64 * (i % 2), 0.127, 2.6 + i, 0.034, 0.96, "#ae9d89")
        # Flowering shrubs flank the sculpture, leaving its silhouette open.
        for i in range(14):
            side = 1 if i % 2 else -1
            u, v = side * (5.22 + 0.72 * cos(i * 2)), 1.55 * sin(i * 2)
            m.crown(*f.p(u, 0.6, v), 1.04, 1.22, "#41693c" if i % 3 else "#708e40")
            for j in range(3):
                m.crown(
                    *f.p(u + 0.6 * cos(2 * j + i), 1.09, v + 0.55 * sin(2 * j + i)),
                    0.16,
                    0.24,
                    "#f7d7bc" if i % 3 else "#f39552",
                    4,
                )
        for i in range(22):
            x = 309 + 2.2 * i
            z = 13.9 + 0.009 * (x - 330) ** 2
            m.crown(x, 0.86, z, 1.59, 1.94 + 0.8 * sin(i), "#396148" if i % 3 else "#65843d")
        for x, z in [(314, 17), (341, 16), (299, 46)]:
            m.cyl(x, 1.86, z, 0.074, 3.72, "#3b443d", 6)
            m.cyl(x, 3.52, z, 0.25, 0.58, "#fff2cf", 6)
            m.cyl(x, 3.86, z, 0.39, 0.12, "#494e49", 6)
    for x, z, h in [(306, -14, 10), (309, -20, 13), (315, -17, 9), (355, 9, 8)]:
        m.tree(x, z, h, 0, detail)
    for x, z, h in [
        (296, 51, 7.5),
        (308, 63, 4.7),
        (292, 62, 7.2),
        (312, 19, 7.3),
        (319, 13, 6.2),
        (349, 14, 7.6),
    ]:
        if not detail:
            m.tri((x - 0.2, 0, z), (x + 0.2, 0, z), (x, h * 0.6, z), "#775449")
        else:
            m.cyl(x, 1.45, z, 0.15, 2.9, "#775449", 5)
            m.cyl(x, 0.68, z, 0.16, 1.36, STONE, 5)
        m.crown(x, h * 0.64, z, h * 0.39, h * 0.58, "#df93a1", 6 if detail else 4)
        if detail:
            for i in range(4):
                a = 2.4 * i
                m.crown(
                    x + 1.64 * cos(a),
                    h * 0.72 + 0.66 * sin(i),
                    z + 1.64 * sin(a),
                    h * 0.24,
                    h * 0.36,
                    "#ffbfbe" if i % 2 else "#f7d4cb",
                )
