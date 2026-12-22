"""Shared facade geometry for both campuses."""

from itertools import pairwise
from math import cos, hypot, sin

BRICK, SHADE, LIGHT = "#bb6750", "#964e41", "#cc785b"


GLASS, SKY, FRAME = "#39566a", "#568595", "#bcceca"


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
            *self.p(x, y, z),
            w,
            h,
            d,
            color,
            self.yaw + yaw,
            cap_top=cap_top,
            cap_bottom=cap_bottom,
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


class Soffit:
    """Turn upright strokes onto the ceiling, with the tops towards the street."""

    def __init__(self, frame, height):
        self.frame = frame
        self.height = height
        self.detail = frame.detail

    def quad(self, a, b, c, d, color):
        self.frame.quad(*((x, self.height - relief * 0.5, z) for x, z, relief in (a, b, c, d)), color)


def ink(f, x, y, z, width, color, path):
    """Raised strips on the vertical surface of a sign or relief."""
    for (a, b), (c, d) in pairwise(path):
        k = width / (2 * hypot(d - b, c - a))
        dx, dy = (b - d) * k, (c - a) * k
        f.quad(
            (x + a - dx, y + b - dy, z),
            (x + c - dx, y + d - dy, z),
            (x + c + dx, y + d + dy, z),
            (x + a + dx, y + b + dy, z),
            color,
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

                f.quad(pt(x, y, -0.45, -r), pt(u, v, 0.49, -t), pt(u, v, 0.58, t), pt(x, y, -0.79, r), shade)


STONE_NAME = (0, 1, 3, 4, 5, 6)
