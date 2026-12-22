"""International programme. The open galleries run east to west."""

from itertools import pairwise
from math import cos, hypot, pi, sin

from facade import LETTERS, Frame, contact, strokes

from .intl_bridge import DECK_BOTTOM, ENTRY, YAW, deck, portal_end
from .intl_lane import ASPHALT, lane

BRICK, LIGHT, DARK = "#e49378", "#f6ae8e", "#bc6d56"
WHITE, IVORY, EDGE = "#fff7e9", "#e9e0d0", "#b6aaa0"
TEAL, AQUA, BLUE = "#448994", "#59b7bc", "#286375"
SLATE, METAL = "#606875", "#586062"

# The last two letters of School are cropped in the photo.
ENTRY_NAME = "International Department of Guiyang No.1 High School"

# Provisional readings of the courtyard photo. Some words are too soft
# to verify, so keep the transcription separate from the letter shapes.
ENGLISH = (
    "Embracing Chinese identity and acquiring global vision",
    "We aspire to gain integrity and be future leaders",
)

# Single-line lettering. Each pair is x,y in tenths of the cap height,
# measured down from the cap line. Descenders go below the baseline.
LATIN = {
    " ": (),
    "1": ("03 30 3A", "0A 6A"),
    ".": ("09 0A",),
    "D": ("00 50 71 82 88 79 5A 0A 00",),
    "G": ("81 60 20 02 08 2A 6A 89 85 55",),
    "H": ("00 0A", "05 85", "80 8A"),
    "I": ("00 40", "20 2A", "0A 4A"),
    "N": ("0A 00 8A 80",),
    "S": ("81 60 20 01 03 14 75 86 89 6A 2A 09",),
    "C": ("81 60 20 02 08 2A 6A 89",),
    "E": ("70 00 0A 7A", "05 55"),
    "W": ("00 2A 53 8A A0",),
    "a": ("04 23 43 54 5A", "56 16 07 09 1A 3A 59"),
    "b": ("00 0A", "04 23 43 54 59 4A 2A 09"),
    "c": ("54 43 13 04 09 1A 4A 59",),
    "d": ("50 5A", "54 33 13 04 09 1A 3A 59"),
    "e": ("59 4A 1A 09 04 13 43 54 56 06",),
    "f": ("1A 11 20 40", "03 43"),
    "g": ("54 33 13 04 08 19 39 58", "53 5C 4D 1D 0C"),
    "h": ("00 0A", "05 23 43 54 5A"),
    "i": ("03 0A", "00 01"),
    "l": ("00 0A",),
    "m": ("03 0A", "05 23 33 44 4A", "45 63 73 84 8A"),
    "n": ("03 0A", "05 23 43 54 5A"),
    "o": ("13 43 54 59 4A 1A 09 04 13",),
    "p": ("03 0D", "04 23 43 54 59 4A 2A 09"),
    "q": ("53 5D", "54 33 13 04 09 1A 3A 59"),
    "r": ("03 0A", "05 23 43"),
    "s": ("54 43 13 04 05 16 47 58 59 4A 1A 09",),
    "t": ("11 19 2A 4A", "03 43"),
    "u": ("03 09 1A 3A 58", "53 5A"),
    "v": ("03 3A 63",),
    "y": ("03 3A", "63 2C 1D 0D"),
}


def caption(f, text, y, span, *, height=0.18, space=2):
    strokes, cursor = [], 0
    for char in text:
        width = space if char == " " else 0
        for path in LATIN[char]:
            points = [(int(x, 16), int(v, 16)) for x, v in path.split()]
            width = max(width, *(x for x, _ in points))
            strokes.extend(pairwise((cursor + x, v) for x, v in points))
        cursor += width + 3.3
    length = cursor - 3.3
    sx, sy = span / length, height / 10
    weight = height / 0.18
    shadow = (0.045, 0.013, -0.03, "#633423") if text == ENTRY_NAME else (0.061, 0.008, -0.017, "#8a4d31")
    for (a, b), (c, d) in strokes:
        x, v = (a - length / 2) * sx, y - (b - 5) * sy
        u, w = (c - a) * sx, (b - d) * sy
        k = 0.0107 * weight / hypot(u, w)
        for z, dx, dy, color in [shadow, (0.118, 0, 0, "#fff0be")]:
            f.quad(
                *[
                    (x + dx + u * t - w * k * s, v + dy + w * t + u * k * s, z)
                    for t, s in ((-0.67 * k, -1), (1 + 0.67 * k, -1), (1 + 0.67 * k, 1), (-0.67 * k, 1))
                ],
                color,
            )


# Original single-stroke lettering, 16-unit em square. Polylines follow the
# pressure and slant of the two lines on the courtyard face of the stair.
GLYPHS = {
    "部": (
        "4,0 6,2",
        "1,3 9,2",
        "2,4 4,7",
        "8,4 6,7",
        "0,8 9,7",
        "2,10 2,16",
        "2,10 8,10 8,15 2,15",
        "10,2 10,16",
        "10,2 15,1 12,7 15,10 15,13 14,14 12,13",
    ),
    "中": ("2,4 2,11", "2,5 14,4 14,10", "2,10 14,9", "8,0 8,16"),
    "国": (
        "2,1 2,15",
        "2,2 14,1 14,15",
        "2,14 14,14",
        "4,5 12,4",
        "8,5 8,12",
        "5,8 11,8",
        "4,12 12,11",
        "10,9 11,10",
    ),
    "灵": (
        "3,2 13,1 12,7",
        "4,5 12,4",
        "3,8 12,7",
        "4,9 5,11",
        "12,9 10,11",
        "8,8 7,12 4,14 1,15",
        "8,10 11,13 15,15",
    ),
    "魂": (
        "1,4 6,3",
        "0,7 7,6",
        "4,7 1,13 6,11",
        "5,9 6,12",
        "12,0 10,3",
        "8,3 8,9",
        "8,3 15,2 14,9",
        "8,6 14,5",
        "8,9 14,8",
        "11,3 11,8 9,13 6,15",
        "12,9 11,14 15,14 16,12",
        "14,9 13,12 15,11",
    ),
    "际": (
        "2,2 2,16",
        "2,2 6,1 4,6 6,9 5,11 3,10",
        "8,3 14,2",
        "6,7 16,6",
        "11,7 11,15 8,14",
        "8,9 5,14",
        "13,9 16,13",
    ),
    "视": (
        "2,1 4,3",
        "0,5 6,4 3,8 0,11",
        "3,8 3,16",
        "4,8 6,10",
        "8,2 8,11",
        "8,2 14,1 14,10",
        "11,4 11,8 9,13 6,15",
        "12,9 12,14 15,14 16,12",
    ),
    "野": (
        "1,2 1,8",
        "1,2 8,1 8,8",
        "1,5 8,4",
        "1,8 8,7",
        "4,2 4,14",
        "1,11 8,10",
        "0,15 9,13",
        "9,2 15,1 12,5",
        "10,4 13,7",
        "9,8 16,7 14,10",
        "12,8 12,15 10,14",
    ),
    "求": (
        "1,5 15,4",
        "8,0 8,15 5,14",
        "2,7 5,9",
        "1,14 6,10",
        "14,6 10,9",
        "8,6 11,11 15,14",
        "11,1 13,2",
    ),
    "真": (
        "2,3 14,2",
        "8,0 8,5",
        "4,5 4,12",
        "4,5 12,4 12,12",
        "4,7 12,6",
        "4,9 12,8",
        "4,11 12,10",
        "0,13 16,12",
        "6,13 2,16",
        "10,13 14,15",
    ),
    "向": ("7,0 5,4", "2,4 2,15", "2,4 14,3 14,15 11,14", "6,7 6,12", "6,7 10,6 10,11", "6,11 10,11"),
    "善": (
        "4,0 6,2",
        "12,0 10,2",
        "2,3 14,2",
        "3,5 13,4",
        "1,7 15,6",
        "8,3 8,10",
        "4,7 5,10",
        "12,7 11,9",
        "0,10 16,9",
        "4,12 4,16",
        "4,12 12,11 12,15",
        "4,15 12,15",
    ),
    "未": ("3,5 13,4", "1,9 15,8", "8,0 8,16", "7,9 4,12 1,14", "9,9 12,12 15,14"),
    "来": ("2,4 14,3", "3,5 5,8", "13,5 11,8", "1,9 15,8", "8,0 8,16", "7,9 4,12 1,14", "9,9 12,12 15,14"),
    "领": (
        "4,1 2,5 0,7",
        "4,1 7,5",
        "3,6 5,8",
        "1,10 7,9 4,13",
        "2,12 6,15",
        "8,2 16,1",
        "12,2 10,5",
        "9,5 9,12",
        "9,5 15,4 15,12",
        "12,7 11,12 8,15",
        "12,12 16,15",
    ),
    "袖": (
        "2,1 4,3",
        "0,5 6,4 3,8 0,11",
        "3,8 3,16",
        "4,8 6,10",
        "8,5 8,15",
        "8,5 15,4 15,15",
        "8,10 15,9",
        "8,14 15,14",
        "11,0 11,14",
    ),
}


def lettering(f):
    # Model the relief and its contact shadow.
    for row, (text, y) in enumerate((("中国灵魂国际视野", 10.97), ("求真向善未来领袖", 8.27))):
        for i, char in enumerate(text):
            x = (i - 3.5) * 0.676 + (0.22 if i >= 4 else -0.22)
            for stroke in GLYPHS[char]:
                points = [tuple(map(int, p.split(","))) for p in stroke.split()]
                for (a, b), (c, d) in pairwise(points):
                    u, v = c - a, d - b
                    k = 0.021 / hypot(u, v)

                    def p(X, Y, s, t, *, k=k, x=x, y=y, u=u, v=v):
                        return (
                            x + (X - 8 + 0.074 * (8 - Y)) * 0.034 + k * (u * s + v * t),
                            y + (8 - Y) * 0.036 + k * (u * t - v * s),
                        )

                    pts = (
                        p(a, b, -0.8, -0.84),
                        p(c, d, 0.72, -1.09),
                        p(c, d, 0.92, 1.09),
                        p(a, b, -0.66, 0.84),
                    )
                    top = [(X, Y, 0.14) for X, Y in pts]
                    f.quad(*top, "#ffe29a" if row == 0 else "#ffd07a")
                    if f.detail:
                        f.quad(*[(X + 0.021, Y - 0.039, 0.075) for X, Y in pts], "#743d29")
                        base = [(X, Y, 0.023) for X, Y in pts]
                        # Adjacent segments already cover the internal ends.
                        for j in (1, 3):
                            f.quad(
                                base[j - 1], base[j], top[j], top[j - 1], "#af692c" if j < 3 else "#dc993c"
                            )
        if f.detail:
            caption(f, ENGLISH[row], y - 0.565, 5.94 if row == 0 else 5.55)


def pane(f, x, y, z, w, h, count=2):
    f.face(x, y, z + 0.04, w, h, WHITE)
    f.face(x, y + 0.02, z + 0.078, w - 0.14, h - 0.14, TEAL)
    # On the long elevations the frame and mullions already define the
    # glazing. Reserve the projecting sills for the stairwell and ends.
    if not f.detail:
        return
    for j in range(1, count):
        f.face(x - w / 2 + w * j / count, y, z + 0.124, 0.055, h - 0.07, WHITE)
    if count == 2:
        f.face(x, y - 0.14, z + 0.095, w - 0.18, h - 0.49, AQUA)
        f.face(x, y + h / 2 - 0.156, z + 0.106, w - 0.14, 0.147, BLUE)
        f.face(x, y - h / 2, z + 0.16, w + 0.08, 0.071, IVORY)
        f.tile(x, y - h / 2 + 0.035, z + 0.08, w + 0.08, 0.16, IVORY)


def stair(f):
    f.box(0, 5.9, -3.05, 6.81, 11.8, 6.1, LIGHT)
    f.box(0, 0.36, -3.05, 6.91, 0.71, 6.28, SLATE)
    f.box(0, 11.83, -3.05, 6.96, 0.12, 6.32, IVORY)
    f.box(0, 11.91, -3.05, 6.57, 0.08, 6.01, EDGE)
    contact(f, 0, -3, 6.85, 6.1, 0.136)
    if f.detail:
        # Light raking lines in the warm tile cladding.
        for j in range(5, 79):
            y = j * 0.149
            f.face(0, y, 0.014, 6.78, 0.011, "#da906e")
            i = (j * 7 % 15) - 7
            f.face((i + 0.5 * (j % 2)) * 0.435, y - 0.072, 0.016, 0.01, 0.129, "#e89a78")
    for elev in (f, f.at(0, -6.1, pi)):
        for j, y in enumerate((1.61, 5.57, 9.33)):
            for i in range(4):
                pane(elev, (i - 1.5) * 1.103, y, 0, 0.865, 0.89 if j == 0 else 0.83)
    lettering(f)


def bunting(f, x, y, z, w):
    spacing = 0.48 if w > 10 else 0.27
    for i in range(1, int(w / spacing)):
        X = x - w / 2 + i * spacing
        Y = y - 0.16 * sin(pi * i * spacing / w)
        f.tri(
            (X - 0.092, Y, z),
            (X, Y - 0.196, z + 0.043),
            (X + 0.092, Y, z),
            ("#e78b6b", "#d6ba72", "#75b3aa", "#fff1d7", "#a75142", "#869fc0")[i % 6],
        )


def bridges(f):
    for s in (-1, 1):
        x = s * 6
        for i in range(1, 4):
            y = i * 3.55
            f.box(x, y - 0.15, -2.36, 5.29, 0.32, 3.87, WHITE)
            f.box(x, y - 0.12, -0.39, 5.29, 0.66 if i < 3 else 0.58, 0.26, BRICK)
            if i == 3:
                f.box(x, y - 0.46, -0.58, 5.29, 0.12, 0.49, WHITE)
                continue
            f.box(x, y + 0.35, -0.44, 5.29, 0.71, 0.27, BRICK)
            f.box(x, y + 0.93, -0.44, 5.29, 0.062, 0.077, METAL)
            f.box(x, y + 0.4, -4.15, 5.29, 0.85, 0.18, IVORY)
            if f.detail:
                for j in range(7):
                    f.face(x - 2.58 + j * 0.86, y + 0.8, -0.44, 0.034, 0.25, METAL)
                bunting(f, x, y + 0.83, -0.28, 5.06)
                f.box(x + 0.25 * s, y - 0.01, -0.18, 3.37, 0.38, 0.34, DARK)
                for j in range(7):
                    f.m.crown(
                        *f.p(x + 0.25 * s + (j - 3) * 0.47, y + 0.27 + 0.14 * sin(j), -0.12),
                        0.38,
                        0.65,
                        "#77984f" if j % 2 else "#64844b",
                        3,
                    )
        f.box(s * 8.54, 5.31, -0.5, 0.42, 10.62, 0.49, BRICK)
        f.box(s * 8.54, 5.31, -4.28, 0.42, 10.62, 0.39, IVORY)


def wing(f, w):
    # The galleries project into the court, with a solid classroom facade
    # behind them. The rear elevation looks out over the rest of the campus.
    f.box(0, 5.28, -6.62, w, 10.56, 7.89, BRICK)
    f.box(0, 0.27, -6.62, w + 0.23, 0.53, 8.23, SLATE)
    f.box(0, 10.65, -5.16, w + 0.43, 0.34, 11.12, WHITE)
    f.box(0, 10.91, -5.16, w + 0.12, 0.25, 10.89, EDGE)
    f.box(0, 11.08, -5.8, w - 0.41, 0.15, 7.6, "#546879")
    f.tile(0, 11.179, -7.81, w - 0.51, 3.48, "#62798b")
    if f.detail:
        f.box(0, 11.22, -6.05, w - 0.36, 0.16, 0.29, "#b4c5c7")
        for s in (-1, 1):
            f.box(s * (w / 2 - 0.17), 11.11, -5.31, 0.29, 0.32, 10.66, IVORY)
    contact(f, 0, -5.22, w, 10.91, 0.124)
    rear = f.at(0, -10.565, pi)
    for j in range(9):
        x = w * (j / 8 - 0.5)
        f.box(x, 5.26, -0.22, 0.39, 10.52, 0.42, WHITE)
        f.face(x, 5.24, 0.009, 0.31, 10.48, BRICK)
        if f.detail:
            f.face(x, 5.29, -2.41, 0.32, 10.56, IVORY)
            f.tile(x, 11.21, -5.8, 0.091, 7.58, EDGE)
            f.face(x, 10.93, 0.24, 0.049, 0.4, METAL)
    if f.detail:
        f.box(0, 11.17, 0.24, w, 0.048, 0.049, METAL)
    for i in range(3):
        y = 3.55 * i
        if i:
            f.box(0, y - 0.15, -1.15, w + 0.26, 0.35, 2.99, WHITE)
            f.box(0, y + 0.39, 0.061, w, 0.79, 0.32, BRICK)
            f.box(0, y + 1.05, 0.052, w, 0.057, 0.06, METAL)
            if f.detail:
                f.box(0, y - 0.41, -1.14, w, 0.21, 2.74, IVORY)
                f.face(0, y + 0.78, 0.235, w, 0.072, IVORY)
                f.tile(0, y + 0.041, -1.2, w, 2.12, "#afa99e")
                for j in range(20):
                    f.face(w * (j / 20 - 0.49), y + 0.89, 0.085, 0.042, 0.34, METAL)
                bunting(f, 0, y + 0.89, 0.25, w)
                f.beam(0, y + 1.1, 0.04, w, 0.08, 0.24, WHITE)
                f.face(0, y - 0.51, 0.237, w, 0.085, "#98604c")
        if f.detail:
            f.face(0, y + 1.79, -2.657, w, 3.51, "#c5b6a9")
        else:
            f.face(0, y + 1.85, -2.63, w - 0.54, 1.82, TEAL)
        rear.face(0, y + 0.58, 0.105, w, 0.21, WHITE)
        for j in range(8):
            x = w * ((j + 0.5) / 8 - 0.5)
            pane(rear, x, y + 1.95, 0, w / 8 - 0.72, 1.96, 4)
            if f.detail:
                pane(f, x + 0.59, y + 1.85, -2.64, w / 8 - 2.15, 1.84, 3)
                f.face(x - w / 16 + 0.77, y + 1.31, -2.61, 1.18, 2.5, IVORY)
                f.face(x - w / 16 + 0.77, y + 1.29, -2.57, 1.04, 2.41, BLUE)
                f.face(x - w / 16 + 0.77, y + 1.84, -2.53, 0.83, 1.07, TEAL)
                f.tile(x, y + 3.017, -1.22, 1.41, 0.19, WHITE)
    for s in (-1, 1):
        side = f.at(s * w / 2, -6.6, -s * pi / 2)
        side.face(0, 5.39, 0.045, 3.02, 9.18, DARK)
        for i in range(3):
            pane(side, 0, 2.03 + 3.55 * i, 0.05, 2.3, 1.87)


def entrance(f, w, h):
    """A double entrance, sheltered landing and three broad treads."""
    f.beam(0, h, 0, w + 1.64, 0.22, 2.22, IVORY)
    f.face(0, h / 2, 0.29, w, h - 0.16, BLUE)
    if not f.detail:
        f.tile(0, 0.164, 1.53, w + 1.4, 3.06, "#bcb4a6")
        return
    f.beam(0, h + 0.12, 0, w + 1.28, 0.096, 2.08, SLATE)
    f.face(0, h - 0.26, 0.315, w, 0.29, "#23485a")
    f.face(0, h - 0.45, 0.34, w, 0.09, WHITE)
    for i in range(4):
        x = (i - 1.5) * w / 4
        f.face(x, h / 2 + 0.05, 0.33, w / 4 - 0.1, h - 1.1, TEAL if i in (0, 3) else "#375565")
        f.face(x, h / 2 - 0.16, 0.35, w / 4 - 0.1, 0.094, "#e9c791")
    for s in (-1, 1):
        f.box(s * (w / 2 + 0.38), h / 2, 1.83, 0.25, h, 0.25, WHITE)
        f.face(s * 0.17, h * 0.46, 0.39, 0.056, 0.49, IVORY)
    for i in range(3):
        z = 3.23 - i * 0.49
        y = 0.236 + i * 0.132
        w_step = w + 1.96 - i * 0.31
        f.face(0, y - 0.07, z, w_step, 0.14, "#a69789")
        f.tile(0, y, z / 2, w_step, z, "#e4dbca")
        for s in (-1, 1):
            f.at(w_step * s / 2, z / 2, -s * pi / 2).face(0, y - 0.07, 0, z, 0.14, EDGE)


def side_block(f, w, d, n, dorm=False, *, to_bridge=False):
    """Pale dorm roofs and the lower south and east perimeter wings."""
    h = n * 3.5
    if to_bridge:
        east = portal_end(f, w, d, h, -1, BRICK)
    else:
        f.box(0, h / 2, 0, w, h, d, BRICK)
    f.box(0, h - 0.16, 0, w + 0.46, 0.36, d + 0.51, WHITE)
    f.box(0, h + 0.08, 0, w - 0.37, 0.16, d - 0.37, "#a3adb2" if dorm else "#576b7d")
    bays = max(4, int(w / 5.3))
    if dorm:
        f.box(0, 0.27, 0, w + 0.38, 0.55, d + 0.59, SLATE)
        contact(f, 0, 0, w + 0.8, d + 0.98, 0.121)
        entrance(f.at(0 if bays % 2 else -w / (2 * bays), d / 2), 3.92, 3.03)
        f.box(1.1 - w / 2, h / 2, -d * 0.12, 5.21, h + 0.9, d * 0.65, "#cd7862")
        f.box(1.1 - w / 2, h + 0.47, -d * 0.12, 5.6, 0.37, d * 0.68, IVORY)
        if f.detail:
            for s in (-1, 1):
                f.box(0, h + 0.25, s * (d / 2 - 0.08), w, 0.36, 0.29, WHITE)
                f.box(s * (w / 2 - 0.08), h + 0.25, 0, 0.29, 0.36, d, WHITE)
                f.box(s * (w / 2 - 2), h / 2, d / 2, 2.65, h - 0.6, 1.16, LIGHT)
            for j in range(7):
                f.tile((j - 3) * 5, h + 0.2, 0, 0.095, d - 0.38, "#89939b")
            # Twin edge flashings on the two numbered dormitory roofs.
            for side in (-1, 1):
                f.tile(0, h + 0.45, side * (d / 2 - 0.08), w, 0.37, "#a6b7c2")
                f.face(0, h - 0.13, side * (d / 2 + 0.06), w, 0.16, SLATE)
            # The raised stair volume meets the roof walk beside the parapet.
            f.tile(0, h + 0.218, -1.49, w - 0.63, 1.33, "#c4c5bf")
            f.box(1.1 - w / 2, h + 1.02, -d * 0.12, 4.85, 1.42, 5.85, LIGHT)
            f.box(1.1 - w / 2, h + 1.8, -d * 0.12, 5.3, 0.22, 6.3, IVORY)
            f.at(3.525 - w / 2, -d * 0.12, -pi / 2).face(0, h + 1, 0.03, 1.21, 1.35, BLUE)
            for x in (-8, 7):
                f.box(x, h + 0.54, -d * 0.33, 2.5, 0.76, 1.9, "#8a9499")
                f.box(x, h + 0.95, -d * 0.33, 2.84, 0.15, 2.23, IVORY)
                for j in range(3):
                    f.face(x, h + 0.41 + j * 0.164, -d * 0.33 + 0.98, 2.1, 0.074, METAL)
    for g in (f, f.at(0, 0, pi)):
        for i in range(n):
            g.face(0, i * 3.5 + 1.99, d / 2 + 0.052, w - 1.28, 1.97, TEAL)
            if dorm and f.detail:
                g.beam(0, i * 3.5 + 0.82, d / 2, w - 0.55, 0.24, 0.62, IVORY)
                g.shade(0, i * 3.5 + 0.69, d / 2 + 0.19, w - 0.8, 0.45, DARK)
            else:
                g.face(0, i * 3.5 + 0.82, d / 2 + 0.094, w - 1.28, 0.26, IVORY)
            if f.detail:
                g.face(0, i * 3.5 + 2.78, d / 2 + 0.08, w - 1.34, 0.35, BLUE)
                g.face(0, i * 3.5 + 2.58, d / 2 + 0.123, w - 1.34, 0.075, WHITE)
        for j in range(1, bays):
            x = w * (j / bays - 0.5)
            if dorm and f.detail:
                g.beam(x, h / 2, d / 2, 1.26, h - 0.42, 0.65, LIGHT)
                g.face(x + 0.8, h / 2, d / 2 + 0.216, 0.31, h - 0.47, DARK)
            else:
                g.face(x, h / 2, d / 2 + (0.19 if f.detail else 0.141), 1.26 if dorm else 0.71, h - 0.42, BRICK)
        if f.detail:
            for j in range(bays):
                x = w * ((j + 0.5) / bays - 0.5)
                # One mullion per bay, masked between floors by brick spandrels.
                g.face(x, h / 2 + 0.24, d / 2 + 0.13, 0.093, h - 1.54, WHITE)
            for i in range(1, n):
                g.face(0, i * 3.5 + 0.08, d / 2 + 0.16, w - 1.28, 1.20, BRICK)
            if to_bridge and g is not f:
                continue
            # On the west end the stair tower projects beyond the brick wall.
            tower = dorm and g is not f
            end = g.at(w / 2 + (1.505 if tower else 0), d * 0.12 if tower else 0, -pi / 2)
            end.face(0, h / 2, 0.036, 3, h - 1.24, DARK)
            if dorm:
                for s in (-1, 1):
                    end.beam(2.38 * s, h / 2, 0, 0.35, h - 0.65, 0.27, LIGHT)
                    end.face(2.38 * s, h / 2, 0.299, 0.086, h - 0.68, IVORY)
            for i in range(n):
                end.face(0, i * 3.5 + 1.94, 0.064, 2.4, 1.87, TEAL)
                if dorm:
                    end.face(0, i * 3.5 + 1.94, 0.095, 0.095, 1.87, IVORY)
                    end.beam(0, i * 3.5 + 0.974, 0, 2.8, 0.14, 0.34, IVORY)
            if dorm and g is f:
                # Recessed blue stair glazing on the two outer corners.
                for s in (-1, 1):
                    x = s * (w / 2 - 2)
                    g.face(x, h / 2, d / 2 + 0.61, 1.39, h - 1.28, DARK)
                    for i in range(n):
                        g.face(x, i * 3.5 + 1.87, d / 2 + 0.655, 1.12, 1.9, BLUE)
                        g.face(x, i * 3.5 + 1.52, d / 2 + 0.68, 1.12, 0.074, IVORY)
    if dorm and f.detail:
        for i in range(1, n):
            y = 3.5 * i
            f.beam(0, y + 0.046, d / 2, w - 6.92, 0.22, 1.12, IVORY)
            f.shade(0, y - 0.08, d / 2 + 0.178, w - 7, 0.44, "#a9624e")
            f.face(0, y + 0.54, d / 2 + 1.11, w - 6.92, 0.66, "#628289")
            f.face(0, y + 0.935, d / 2 + 1.12, w - 6.92, 0.095, IVORY)
            for j in range(bays + 1):
                f.face((w - 7) * (j / bays - 0.5), y + 0.55, d / 2 + 1.138, 0.1, 0.82, WHITE)
            for s in (-1, 1):
                f.at((w / 2 - 3.46) * s, d / 2 + 0.55, -s * pi / 2).face(
                    0, y + 0.53, 0, 1.12, 0.78, "#628289"
                )

    if to_bridge:
        return east


def shop_shelf(g, x):
    for row in range(3):
        y = 0.57 + 0.37 * row
        g.beam(x, y, 0.09, 0.88, 0.053, 0.095, "#b6ccca")
        for j, color in enumerate(("#d7a060", "#b36252", "#719781")):
            u = x + (j - 1) * 0.26
            h = (0.29, 0.21, 0.26)[(j + row) % 3]
            g.beam(u, y + 0.025 + h / 2, 0.09, 0.19, h, 0.06, color)
            g.face(u, y + h * 0.64, 0.165, 0.19, 0.047, IVORY)


def storefront(g, width, *, laundry, display=False):
    """Illustrative pictograms, not a transcription of commercial signage."""
    accent = "#267589" if laundry else "#ac493c"
    g.face(0, 1.42, 0.05, width - 0.26, 2.58, BLUE)
    g.face(0, 2.86, 0.12, width - 0.18, 0.64, accent)
    if not g.detail:
        return
    g.face(0, 1.35, 0.08, width - 0.43, 2.31, ("#284458", "#365a62", "#80c0ca", "#599aaa"))
    g.face(0, 2.49, 0.14, width - 0.25, 0.09, IVORY)
    g.face(0, 1.02, 0.12, width - 0.39, 0.09, IVORY)
    # Recessed lights and the slim returns below the continuous canopy.
    g.beam(0, 2.52, 0.12, width - 0.2, 0.054, 0.13, METAL)
    g.beam(0, 3.19, 0.12, width - 0.2, 0.044, 0.13, IVORY)
    g.box(0, 3.24, 1.09, 1.32, 0.036, 0.36, METAL)
    g.tile(0, 3.20, 1.09, 1.24, 0.28, "#fff2c4")
    if display:
        # The rightmost bay continues the shop fascia without a second door.
        for x in (-0.92, 0, 0.92):
            g.face(x, 1.34, 0.15, 0.06, 2.4, WHITE)
        for x in (-1.38, -0.46, 0.46, 1.38):
            shop_shelf(g, x)
        return
    for s in (-1, 1):
        g.face(0.83 * s, 1.34, 0.15, 0.095, 2.4, WHITE)
        g.face(0.12 * s, 1.24, 0.18, 0.054, 0.52, WHITE)
    g.face(0, 1.34, 0.15, 0.045, 2.4, METAL)
    g.tile(0, 0.19, 0.83, 1.82, 1.63, SLATE)

    def disc(x, y, radius, color, depth=0.19):
        def point(i):
            a = i * pi / 4
            return (x + radius * cos(a), y + radius * sin(a), depth)

        for i in range(1, 7):
            g.tri(point(0), point(i), point(i + 1), color)

    # Keep the side lights legible at street level through the tinted glass.
    for sign in (-1, 1):
        x = sign * 1.36
        if laundry:
            g.face(x, 0.65, 0.13, 0.83, 0.88, "#aac0c2")
            g.face(x, 0.97, 0.16, 0.59, 0.072, BLUE)
            disc(x, 0.62, 0.288, IVORY)
            disc(x, 0.62, 0.236, BLUE, 0.21)
            disc(x - 0.032, 0.65, 0.145, "#518d9d", 0.23)
            disc(x - 0.092, 0.71, 0.048, "#afd5da", 0.25)
        else:
            shop_shelf(g, x)
    if laundry:
        g.face(0, 2.85, 0.16, 0.41, 0.49, WHITE)
        g.face(0, 3.035, 0.18, 0.29, 0.046, accent)
        disc(0, 2.81, 0.14, accent)
    else:
        g.quad((-0.23, 2.77, 0.16), (0.23, 2.77, 0.16),
               (0.32, 3, 0.16), (-0.32, 3, 0.16), WHITE)
        g.face(-0.33, 3.04, 0.16, 0.16, 0.066, WHITE)
        for s in (-1, 1):
            g.face(s * 0.16, 2.69, 0.16, 0.085, 0.085, WHITE)


def curved_wing(f):
    """Foreign teachers' residence, with a sheltered shopping arcade."""
    bays, radius, turn = 6, 34, 0.91
    step = turn / bays
    half = 6.4
    roof = 21
    glass = ("#325b6d", "#3d7580", "#82c4c6", "#6eb2b8")

    def pt(i, y, z):
        a = step * (i - bays / 2)
        return (sin(a) * (radius - z), y, radius - cos(a) * (radius - z))

    def deck(i, y, a, b, color):
        f.quad(pt(i, y, b), pt(i + 1, y, b), pt(i + 1, y, a), pt(i, y, a), color)

    def strip(i, y, h, z, color):
        j, k = (i, i + 1) if z > 0 else (i + 1, i)
        f.quad(pt(j, y, z), pt(k, y, z), pt(k, y + h, z), pt(j, y + h, z), color)

    for i in range(bays):
        # Fit each flat shopfront to the chord, keeping the column joints radial.
        a = step * (i + 0.5 - bays / 2)
        r = (radius - half) * cos(step / 2)
        g = f.at(r * sin(a), radius - r * cos(a), a)
        width = 2 * (radius - half) * sin(step / 2)
        deck(i, 0.151, -7.51, 15.8, "#cfbfaa")
        deck(i, 3.5, 6.34, 8.61, IVORY)
        strip(i, 3.25, 0.25, 8.61, WHITE)
        if f.detail:
            deck(i, 3.25, 8.61, 6.34, EDGE)
            deck(i, 0.164, 8.91, 9.14, IVORY)
            deck(i, 0.166, half, 8.61, "#ae9e90")
            for z in (10.55, 12.28, 14.01, 15.74):
                deck(i, 0.17, z, z + 0.046, "#a59480")
            f.quad(pt(i, 0.18, 8.61), pt(i + 0.014, 0.18, 8.61),
                   pt(i + 0.014, 0.18, 15.8), pt(i, 0.18, 15.8), "#ac9a85")
        # From the courtyard: one laundry bay, then shop doors and display.
        if i in (2, 3, 4):
            storefront(g, width, laundry=i == 2, display=i == 4)
        else:
            g.face(0, 1.64, 0.05, width - 0.32, 2.29, TEAL)
            if f.detail:
                g.face(0, 1.64, 0.09, 0.09, 2.29, WHITE)
                g.face(0, 2.46, 0.11, width - 0.32, 0.095, IVORY)
                g.face(0, 0.36, 0.07, width, 0.35, SLATE)
        deck(i, roof, -half, half, "#697883")
        for s in (-1, 1):
            strip(i, 0, roof, s * half, LIGHT)
            strip(i, roof - 0.22, 0.58, s * 6.5, WHITE)
            deck(i, roof + 0.36, s * 5 - 1.5, s * 5 + 1.5, IVORY)
            if f.detail:
                deck(i, roof + 0.04, s * 2 - 0.82, s * 2 + 0.82, "#b7bfbd")
            # Continuous glazing and mullions sit behind the repeated spandrels.
            start = 3.5 if s > 0 else 0
            strip(i, start + 0.62, roof - start - 1.09, s * 6.45, glass)
            if f.detail:
                for u in (0.33, 0.67):
                    x = i + u
                    z = s * 6.50
                    f.quad(pt(x, start + 0.62, z), pt(x + 0.021, start + 0.62, z),
                           pt(x + 0.021, roof - 0.47, z), pt(x, roof - 0.47, z), WHITE)
            for j in range(1 if s > 0 else 0, 6):
                y = j * 3.5
                strip(i, y, 0.64, s * 6.56, BRICK)
                if s > 0:
                    deck(i, y + 0.09, half, 7.78, IVORY)
                    strip(i, y - 0.17, 0.26, 7.78, WHITE)
                    if f.detail:
                        strip(i, y + 0.09, 0.69, 7.75, "#93b0ad")
                        strip(i, y + 0.91, 0.08, 7.75, IVORY)
                        for jx in (0.25, 0.5, 0.75):
                            f.quad(pt(i + jx, y + 0.09, 7.78), pt(i + jx + 0.014, y + 0.09, 7.78),
                                   pt(i + jx + 0.014, y + 0.93, 7.78), pt(i + jx, y + 0.93, 7.78), METAL)
                elif f.detail:
                    strip(i, y + 0.54, 0.12, -6.59, IVORY)
        if f.detail:
            for side in (-1, 1):
                g.face(side * (width / 2 - 0.31), 12.22, 0.23, 0.56, 16.95, LIGHT)
            g.face(0, 12.24, 0.18, 0.12, 16.9, IVORY)
            for j in range(1, 6):
                g.face(0, j * 3.5 + 2.76, 0.21, width, 0.084, IVORY)
                g.face(0, j * 3.5 + 3.03, 0.10, width, 0.41, BLUE)
    for i in range(bays + 1):
        a = step * (i - bays / 2)
        f.box(*pt(i, 1.69, 8.27), 0.31, 3.21, 0.35, IVORY, a, cap_top=False, cap_bottom=False)
        f.box(*pt(i, 12.16, 7.04), 0.39, 17.42, 1.46, IVORY, a, cap_bottom=False)
        if f.detail:
            f.box(*pt(i, 0.39, 8.27), 0.39, 0.5, 0.43, SLATE, a, cap_bottom=False)
            f.box(*pt(i, 10.45, -6.43), 0.72, 20.9, 0.36, BRICK, a, cap_bottom=False)
    for i in (0, bays):
        a = step * (i - bays / 2)
        f.box(*pt(i, roof / 2, 0), 0.51, roof, 12.94, BRICK, a)
        x, _, z = pt(i, 0, 0)
        end = f.at(x, z, a + (pi / 2 if i == 0 else -pi / 2))
        for side, width in [(-3.58, 3.97), (2.25, 1.05)]:
            end.face(side, 10.5, 0.30, width, 19.7, glass)
            if f.detail:
                end.face(side, 10.5, 0.34, 0.10, 19.7, IVORY)
        for j in range(1, 6):
            end.face(0, j * 3.5, 0.38, 12.94, 1.04, LIGHT)
            if f.detail:
                end.face(0, j * 3.5 + 0.49, 0.41, 12.94, 0.13, WHITE)


def dining_hall(f, w, d, h, rise, south=False):
    """Two adjoining dining spaces with independent shallow barrel vaults."""
    if south:
        west = portal_end(f, w, d, h, 1, BRICK)
    else:
        f.box(0, h / 2, 0, w, h, d, BRICK)
    f.box(0, 0.31, 0, w + 0.19, 0.58, d + 0.21, SLATE)
    contact(f, 0, 0, w, d, 0.114)
    f.box(0, h - 0.14, 0, w + 0.44, 0.3, d + 0.53, IVORY)
    n = 14 if f.detail else 7
    a, b = w / 2 + 0.48, d / 2 + 0.37

    def arch(t, z, offset=0):
        return ((2 * t - 1) * a, h + 0.032 + rise * 4 * t * (1 - t) + offset, z)

    for i in range(n):
        u, v = i / n, (i + 1) / n
        f.quad(arch(u, b), arch(v, b), arch(v, -b), arch(u, -b), "#46596a" if i < n // 2 else "#536878")
        if f.detail:
            for edge in (-b, b):
                f.quad(arch(u, edge, 0.056), arch(v, edge, 0.056),
                       arch(v, edge * 0.965, 0.056), arch(u, edge * 0.965, 0.056), "#bac3c5")
        if f.detail and i:
            f.quad(
                arch(u, b, 0.027),
                arch(u + 0.004, b, 0.027),
                arch(u + 0.004, -b, 0.027),
                arch(u, -b, 0.027),
                "#778895",
            )
    for g in (f, f.at(0, 0, pi)):
        exposed = (g is f) == south
        for i in range(n):
            u, v = i / n, (i + 1) / n
            g.tri(arch(u, b), (0.0, h, b), arch(v, b), BLUE)
            if f.detail:
                if exposed or not south:
                    g.quad(
                        arch(u, b + 0.02, -0.12),
                        arch(v, b + 0.02, -0.12),
                        arch(v, b + 0.02),
                        arch(u, b + 0.02),
                        AQUA,
                    )
                    if i:
                        x, y, _ = arch(u, b)
                        g.face(x, (y + h) / 2, b + 0.031, 0.098, y - h, IVORY)
                g.quad(
                    arch(u, b + 0.038),
                    arch(v, b + 0.038),
                    arch(v, b + 0.038, 0.21),
                    arch(u, b + 0.038, 0.21),
                    WHITE,
                )
        if exposed:
            g.face(0, h * 0.51, b - 0.29, w * 0.76, h * 0.85, TEAL)
            for j in (1, 2):
                g.face(0, h * j / 3, b - 0.21, w * 0.78, 0.3, IVORY)
            entrance(g.at(0, d / 2), w * 0.34, h / 3 + 0.23)
            if f.detail:
                g.beam(0, h - 0.49, b - 0.38, w + 0.14, 0.24, 0.83, WHITE)
                for j in range(3):
                    g.face(0, (j + 0.86) * h / 3, b - 0.23, w * 0.76, 0.46, BLUE)
                for j in range(-5, 6):
                    g.face(j * w * 0.075, h * 0.51, b - 0.16, 0.129, h * 0.86, WHITE)
                for s in (-1, 1):
                    g.beam(s * w * 0.41, h * 0.47, d / 2, 0.62, h * 0.94, 0.51, LIGHT)
                    g.face(s * w * 0.45, h * 0.48, d / 2 + 0.062, 0.082, h * 0.88, IVORY)
        side = g.at(w / 2, 0, -pi / 2)
        if south and g is f:
            # Leave the bridge landing open and use the stair-side glazing.
            side.face(0, 1.43, 0.05, d - 0.57, 1.82, TEAL)
            side.face(0, 7.14, 0.05, d - 0.57, 1.52, TEAL)
            if f.detail:
                for i in range(-6, 7):
                    side.face(i * 1.08, 1.43, 0.09, 0.07, 1.82, WHITE)
                    side.face(i * 1.08, 7.14, 0.09, 0.07, 1.52, WHITE)
            continue
        for j in range(3):
            side.face(0, (j + 0.5) * h / 3, 0.058, d - 0.57, h * 0.17, TEAL)
            if f.detail:
                side.beam(0, (j + 0.23) * h / 3, 0.033, d - 0.45, 0.18, 0.39, IVORY)
                side.face(0, (j + 0.67) * h / 3, 0.087, d - 0.56, 0.43, BLUE)
                side.face(0, (j + 0.6) * h / 3, 0.102, d - 0.56, 0.081, WHITE)
                for k in (-3, -1, 1, 3):
                    side.face(k * (d - 0.74) / 8, (j + 0.5) * h / 3, 0.124, 0.095, h * 0.17, WHITE)
        if f.detail:
            for j in range(-2, 3):
                side.beam(j * (d - 0.74) / 4, (h - 0.39) / 2, 0, 0.44, h - 0.39, 0.49, LIGHT)
            side.beam(0, h - 0.41, 0, d + 0.25, 0.21, 0.84, WHITE)
            side.shade(0, h - 0.53, 0.053, d - 0.42, 0.38, DARK)
    if south:
        forecourt = f.at(0, d / 2)
        for s in (-1, 1):
            x = s * 6.66
            forecourt.box(x, 0.34, 1.76, 3.18, 0.51, 1.51, "#afa394")
            forecourt.tile(x, 0.62, 1.76, 2.96, 1.33, "#718950")
            if f.detail:
                for i in range(4):
                    forecourt.m.crown(
                        *forecourt.p(x + (i - 1.5) * 0.72, 0.8, 1.76),
                        0.59,
                        0.72,
                        "#608d5c" if i % 2 else "#8caa54",
                        4,
                    )

        return west


def service_wing(f):
    f.box(0, 3.43, 0, 5.78, 6.86, 12.05, BRICK)
    f.box(0, 0.29, 0, 5.98, 0.58, 12.27, SLATE)
    f.box(0, 6.96, 0, 6.11, 0.35, 12.34, IVORY)
    f.tile(0, 7.161, 0, 5.63, 11.76, "#9bacae")
    side = f.at(-2.89, 0, pi / 2)
    for g, width, count in [(f.at(0, 6.025), 4.9, 2), (side, 10.82, 4)]:
        for y in (1.91, 5.11):
            g.face(0, y, 0.045, width, 1.52, TEAL)
            if g.detail:
                g.face(0, y + 0.56, 0.072, width, 0.34, BLUE)
                g.beam(0, y - 0.79, 0, width, 0.16, 0.32, IVORY)
                for i in range(1, count):
                    g.face(width * (i / count - 0.5), y, 0.11, 0.19, 1.56, IVORY)
    if f.detail:
        for z in (-2.79, 2.79):
            f.box(0, 7.47, z, 2.64, 0.71, 1.85, SLATE)
            f.box(0, 7.88, z, 2.96, 0.18, 2.17, IVORY)
            for i in range(5):
                f.tile((i - 2) * 0.44, 7.994, z, 0.19, 1.41, EDGE)


def garden(f):
    # Leave a clear sightline to both inscriptions below the bridge roof.
    for s in (-1, 1):
        f.box(5.19 * s, 0.26, 4.8, 4.22, 0.35, 4.6, EDGE)
        f.box(5.19 * s, 0.43, 4.8, 3.87, 0.26, 4.24, "#95b772")
        f.tree(5.19 * s, 4.8, 4.9, 0.56)
        X, Y, Z = f.p(4.31 * s, 0.56, 3.84)
        f.m.tree(X, Z, 3.92, Y)
        f.box(5.19 * s, 0.28, 16, 3.1, 0.36, 7, EDGE)
        f.box(5.19 * s, 0.44, 16, 2.94, 0.26, 6.75, "#95b772")
        f.tree(5.19 * s, 16.8, 5.6, 0.57)
        f.tile(2.2 * s, 0.137, 16, 0.18, 31, "#b4a692")
    if f.detail:
        for j in range(12):
            f.tile(0, 0.126, j * 2.66, 16.74, 0.041, "#cdbfa9")
        for y, h, r, c in [
            (1.54, 3, 0.056, METAL),
            (3.08, 0.14, 0.16, METAL),
            (3.36, 0.29, 0.27, WHITE),
            (3.54, 0.095, 0.4, METAL),
        ]:
            f.m.cyl(*f.p(0, y, 5), r, h, c, 8)
        for s in (-1, 1):
            f.quad(
                (0, 3.02, 5.28),
                (0.04 * s, 3.02, 5.28),
                (0.42 * s, 3.56, 5.28),
                (0.36 * s, 3.56, 5.28),
                METAL,
            )


def grounds(f):
    """Pedestrian links, small garden courts and avenues below the hill."""
    # The north dorm court joins the hill trail, the east road and the school.
    f.tile(11, 0.079, -62.39, 62, 4.42, "#d1c5b2")
    f.tile(-18.08, 0.085, -58.78, 3.84, 5.46, "#d1c5b2")
    f.tile(-20.07, 0.084, -56.39, 7.54, 3.83, "#d1c5b2")
    f.tile(1.26, 0.078, -58.22, 31.42, 4.94, "#afbf7e")
    f.tile(26.18, 0.078, -58.22, 15.73, 4.94, "#afbf7e")
    f.tile(16.22, 0.089, -65.78, 5.52, 23.85, "#e3d5bd")
    f.tile(-5.48, 0.081, -70.91, 4.37, 18.72, "#d9cbb7")
    f.tile(6.88, 0.087, -54.47, 57.74, 4.75, "#dfd5be")
    f.tile(36.8, 0.082, -63, 4.26, 21.53, "#dfd5be")
    # Southwards to the curved wing and the dining terrace.
    f.tile(-14.48, 0.138, -23.83, 4.44, 60.06, "#eee0c6")
    f.tile(-36.42, 0.14, 5.37, 40.55, 3.56, "#e5dbca")
    f.tile(-46.14, 0.118, 25.19, 6.27, 47.5, "#ddcfb9")
    f.tile(-52.03, 0.131, 46.56, 13.84, 1.88, "#deceb6")
    f.tile(11.48, 0.139, -26.56, 5.36, 12.5, "#e8dac2")
    f.tile(3.01, 0.127, -22.7, 53, 3.6, "#d8cbb7")
    f.tile(-13.89, 0.127, -5.81, 26, 3.17, "#d8cbb7")
    beds = [
        (4.71, -68.9, 15.72, 5.63),
        (26.87, -68.9, 13.83, 5.63),
        (0.27, -27.96, 15.55, 5.16),
        (23.71, -27.96, 16.63, 5.16),
        (-7, 26.85, 35.31, 4.73),
        (-26.26, -6.1, 6.49, 14.84),
    ]
    for x, z, w, d in beds:
        f.tile(x, 0.161, z, w, d, "#aead94")
        f.tile(x, 0.185, z, w - 0.48, d - 0.48, "#9cb879")
    if f.detail:
        for x, z in [(9, -66.01), (26, -66.01), (3, -25.27), (24, -25.27), (-24, -10)]:
            f.box(x, 0.51, z, 2.74, 0.18, 0.62, "#ae7953")
            for s in (-1, 1):
                f.at(x + s * 1.06, z, pi / 2).face(0, 0.27, 0, 0.54, 0.49, SLATE)
        for x, z in [
            (12, -71),
            (21, -71),
            (5, -29),
            (17, -29),
            (-48, 43),
            (-70, 45),
        ]:
            for frame in (f.at(x, z), f.at(x, z, pi / 2)):
                frame.face(0, 1.93, 0, 0.111, 3.79, METAL)
            f.box(x, 3.92, z, 0.39, 0.48, 0.39, WHITE)
            f.tile(x, 4.17, z, 0.57, 0.57, METAL)
        for x in (-16.52, -12.38):
            f.tile(x, 0.149, 23.5, 0.135, 42.35, "#b6a890")
    # Smaller trees use compact crowns so long rows stay distinct.
    trees = [(x, z, 6.76 + sin(x)) for x in (0, 6.9, 23.42, 30.28) for z in (-68.9, -27.96)]
    trees += [(-26.37, z, 6.27 + sin(z)) for z in (-10.1, -3.5)]
    trees += [(x, -58.22, 5.14 + cos(x)) for x in (-11, -3, 5, 22, 30)]
    trees += [(-22 + i * 6, 27, 5.1 + cos(i)) for i in range(6)]
    for x, z, h in trees:
        X, _, Z = f.p(x, 0, z)
        f.m.tree(X, Z, h, 0.078 if z == -58.22 else 0.185)
        if f.detail and h > 5.4:
            f.m.crown(
                *f.p(x + 0.83, 0.56 * h, z - 0.89), 0.21 * h, 0.41 * h, "#799b55" if x < 0 else "#5a954f", 4
            )


def entry_span(f, west, east):
    """Front of the walk linking the dining and teaching buildings."""
    f.tile(0, 0.202, 6.5, 12.4, 17, ASPHALT)
    f.quad((-6.2, 0.202, 15), (6.2, 0.202, 15), (4.87, 0.202, 22), (-2.13, 0.202, 22), ASPHALT)
    mid, width = deck(f, west, east)
    for sign in (-1, 1):
        x = sign * 6.97
        f.box(x, DECK_BOTTOM / 2, 0, 1.02, DECK_BOTTOM, 2.54, "#b76b55")
        f.box(x, 0.56, 0, 1.1, 1.12, 2.61, "#535b61")
        # The yellow approach lines end outside the gate in the wide shot.
        x = sign * 6
        f.tile(x, 0.221, 12.5, 0.12, 5, "#e6b24e")
        u = 1.37 + sign * 3.28
        f.quad(
            (x - 0.06, 0.221, 15),
            (x + 0.06, 0.221, 15),
            (u + 0.06, 0.221, 22),
            (u - 0.06, 0.221, 22),
            "#e6b24e",
        )
    lane(f)
    if not f.detail:
        return
    for x in (-9.67, 9.95):
        f.box(x, DECK_BOTTOM / 2, 0, 0.54, DECK_BOTTOM, 2.41, BRICK)
    # Running bond on the lintel, with a projecting coping and its shadow.
    f.face(mid, 5.093, 1.29, width, 0.102, "#8b4939")
    for row in range(1, 14):
        y = 3.455 + row * 0.12
        f.face(mid, y, 1.284, width, 0.012, "#9f5642")
        for i in range(-4, 5):
            x = i * 1.49 + ((row * 3) % 7 - 3) * 0.22
            f.face(x, y - 0.06, 1.284, 0.015, 0.108, "#a45c48")
    # Pale soffit with a suspended red service pipe, brackets and two downlights.
    f.tile(0, 0.222, 0, 12.4, 2.64, "#596069")
    for s in (-1, 1):
        f.box(0, 3.293, s * 0.99, 12.92, 0.10, 0.2, "#d6cec4")
        f.box(s * 3.65, 3.29, -0.3, 0.52, 0.085, 0.38, "#fff6d9")
        f.box(6.97 * s, 1.12, 0, 1.13, 0.094, 2.64, "#818888")
        for i in range(1, 4):
            f.face(6.97 * s, i * 0.26, 1.32, 1.1, 0.024, "#43494f")
    pipe = f.at(0, 0.18, pi / 2)

    def edge(t, z):
        return (0.087 * cos(t), 3.12 + 0.087 * sin(t), z)

    for i in range(8):
        a = pi * i / 4
        b = a + pi / 4
        pipe.quad(edge(a, -6.46), edge(a, 6.46), edge(b, 6.46), edge(b, -6.46), "#a02c39")
    for x in (-5.16, -2.5, 1.38, 5.16):
        f.box(x, 3.186, 0.18, 0.065, 0.316, 0.23, "#4b4848")
    for i, char in enumerate("贵阳一中国际部"):
        if i < 3:
            glyph = LETTERS[(0, 1, 4)[i]]
        else:
            glyph = [
                [(int(a), int(b), 1.10) for a, b in (p.split(",") for p in path.split())]
                for path in GLYPHS[char]
            ]
        strokes(f, glyph, (i - 3) * 1.389, 4.596, 1.422, 0.93, 0.817, "#ffda80", "#533421")
    caption(f.at(0, 1.27), ENTRY_NAME, 3.842, 10.64, height=0.285, space=5)


def build(m, detail):
    ground = Frame(m, detail, 629, 340, YAW)
    ground.box(0, 0.04, 0, 83, 0.13, 107, "#e1d5bf")
    ground.box(-59, 0.035, 25, 39, 0.117, 45, "#d3c9b6")
    ground.box(18, 0.024, -85.28, 50, 0.148, 24.11, "#dfcfb9")
    grounds(ground)
    f = Frame(m, detail, 650, 342, pi / 2 + YAW)
    stair(f)
    bridges(f)
    wing(f.at(-8.6, 9, -pi / 2), 39)
    wing(f.at(8.6, 13, pi / 2), 44)
    garden(f)
    # Blocks 11 and 10, from north to south. The number of storeys is inferred.
    side_block(Frame(m, detail, 653, 256, 0.08), 43, 16, 5, dorm=True)
    side_block(Frame(m, detail, 643, 298, YAW), 42, 20, 5, dorm=True)
    curved_wing(Frame(m, detail, 599, 306, -0.94))
    east = side_block(Frame(m, detail, 624, 379, YAW), 47, 9, 3, to_bridge=True)
    side_block(Frame(m, detail, 664, 371.5, 1.62), 32, 9, 3)
    dining = Frame(m, detail, 567, 362, YAW)
    dining_hall(dining.at(0, -7.4), 28, 20.5, 10.5, 3.29)
    west = dining_hall(dining.at(2, 10.57), 20.8, 14.9, 8.45, 2.37, south=True)
    entry_span(Frame(m, detail, *ENTRY, YAW), west, east)
    service_wing(dining.at(-11.21, 8.86))
