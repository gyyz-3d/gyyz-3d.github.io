"""Campus names and hand-drawn lettering, including the Dezhong stair wall."""

from itertools import pairwise
from math import hypot

from school_name import TRADITIONAL_GLYPHS, TRADITIONAL_NAME

COURTS = ("德忠楼", "其毅楼", "森璕楼")
ADMIN = "逸群楼"

# Hand-drawn centre lines in a 32-unit square. Keep the fine strokes of
# complex characters separate so the inscriptions survive GLB quantization.
GLYPHS = {
    "跟": (
        "3,3 3,13",
        "3,3 12,3 12,13 3,13",
        "8,13 8,27",
        "8,19 13,18",
        "3,18 3,28",
        "1,29 14,25",
        "16,2 16,30 22,26",
        "16,3 28,2 28,15 16,15",
        "16,9 28,8",
        "20,15 23,23 31,30",
        "29,17 23,22",
    ),
    "党": (
        "6,3 10,7",
        "16,1 16,9",
        "26,2 22,7",
        "4,8 2,15",
        "4,9 30,8 28,14",
        "9,13 9,19",
        "9,13 23,12 23,19 9,19",
        "13,19 11,25 7,29 2,31",
        "19,19 19,28 21,30 28,30 30,24",
    ),
    "走": (
        "5,7 26,6",
        "15,1 15,13",
        "2,14 30,13",
        "16,14 16,26",
        "16,20 26,19",
        "9,17 7,24 2,30",
        "8,21 14,26 21,28 31,28",
    ),
    "听": ("2,6 3,24", "2,7 11,6 11,22 3,22", "28,2 15,6", "16,5 15,21 11,30", "15,13 31,12", "24,13 24,31"),
    "话": (
        "5,2 9,6",
        "1,13 7,12 7,27 12,22",
        "28,2 13,6",
        "21,4 21,19",
        "11,12 31,11",
        "14,19 14,30",
        "14,19 28,18 28,29 14,29",
    ),
    "德": (
        "9,1 7,4 2,8",
        "10,8 7,13 1,19",
        "6,15 6,31",
        "11,6 23,4 30,4",
        "22,1 20,9",
        "12,9 13,17",
        "12,10 28,8 29,9 27,16",
        "18,10 18,16",
        "23,10 23,16",
        "13,17 28,16",
        "10,22 25,20 31,20",
        "12,24 10,29",
        "16,23 16,27 19,30 24,31 27,30 26,26",
        "20,23 23,26",
        "27,23 31,27",
    ),
    "忠": (
        "5,6 7,16",
        "6,8 24,5 27,6 24,14",
        "7,15 25,13",
        "16,1 17,4 16,20",
        "6,22 3,28",
        "10,21 11,26 15,29 21,30 24,29 23,25",
        "16,22 20,25",
        "25,21 30,26",
    ),
    "其": (
        "4,7 28,6",
        "10,2 10,23",
        "23,1 22,22",
        "10,12 22,11",
        "10,18 22,17",
        "2,24 30,23",
        "12,26 5,31",
        "20,26 27,31",
    ),
    "毅": (
        "9,1 11,4",
        "3,6 17,5",
        "6,8 8,12",
        "14,7 11,13",
        "1,14 17,13",
        "11,14 7,17 2,19",
        "8,17 11,20 12,24 12,29 10,31 7,29",
        "10,20 6,23 2,24",
        "11,24 7,27 2,29",
        "16,17 12,21",
        "13,21 18,25",
        "21,3 21,8 18,11",
        "21,3 27,2 27,9 28,10 31,9",
        "19,15 29,14 26,21 22,26 16,31",
        "20,17 23,23 26,27 31,30",
    ),
    "森": (
        "6,6 27,5",
        "16,1 16,15",
        "15,6 11,10 4,14",
        "17,6 22,10 29,13",
        "1,20 14,19",
        "9,14 9,31",
        "8,20 5,25 1,29",
        "10,21 14,25",
        "17,20 31,19",
        "23,14 23,31",
        "22,20 19,25 14,29",
        "24,20 27,25 31,29",
    ),
    "璕": (
        "1,6 9,5",
        "2,15 9,14",
        "5,6 5,25",
        "1,27 9,23",
        "13,2 27,2 27,10",
        "11,6 31,6",
        "13,10 27,10",
        "11,14 19,13",
        "15,14 15,19",
        "10,20 19,18",
        "22,13 22,19",
        "22,13 29,13 29,19",
        "22,19 29,19",
        "12,23 31,22",
        "25,20 25,30 23,31 20,29",
        "14,25 17,28",
    ),
    "逸": (
        "17,1 14,5 10,8",
        "15,4 24,3 20,9",
        "12,9 13,16",
        "12,10 28,9 27,15",
        "13,16 27,15",
        "20,10 20,14 18,19 15,22 10,24",
        "21,16 21,22 23,24 29,23 30,20",
        "25,17 28,19",
        "3,3 7,7",
        "1,14 7,13 6,23",
        "1,28 6,24 11,27 19,29 31,29",
    ),
    "群": (
        "3,4 14,3 14,15",
        "1,10 15,9",
        "3,16 14,15",
        "8,4 8,11 7,17 4,23 1,26",
        "6,21 6,30",
        "6,21 15,20 14,29",
        "6,29 14,28",
        "19,2 22,6",
        "29,1 25,8",
        "18,9 30,8",
        "18,16 29,15",
        "16,23 31,22",
        "24,9 24,31",
    ),
    "楼": (
        "1,11 10,10",
        "7,1 7,31",
        "6,12 4,18 1,23",
        "8,14 11,18",
        "14,3 17,7",
        "29,2 25,7",
        "13,10 30,9",
        "21,1 21,17",
        "20,10 16,14 13,16",
        "22,10 26,14 31,16",
        "19,17 15,24 22,26 30,31",
        "26,20 23,25 18,29 10,31",
        "12,21 31,20",
    ),
}


def character(f, char, x, y, z, size, color, shade, *, brush=False):
    scale = size / 32
    layers = ((0.81, shade), (0, color)) if f.detail else ((0, color),)
    for path in GLYPHS[char]:
        points = [tuple(map(int, pair.split(","))) for pair in path.split()]
        for (a, b), (c, d) in pairwise(points):
            u, v = c - a, d - b
            radius = (0.86 if abs(v) < abs(u) else 1.04) / hypot(u, v)
            start, end = 0.88, 1.05
            if brush:
                # A rising crossbar starts light, a left-falling stroke lifts at the tip.
                start, end = (0.76, 1.32) if u >= 0 else (1.24, 0.41)
            for offset, tone in layers:
                corners = []
                for X, Y, cap, side in [
                    (a, b, -0.61, -start),
                    (c, d, 0.73, -end),
                    (c, d, 0.62, end),
                    (a, b, -0.74, start),
                ]:
                    dx = X - 16 + radius * (u * cap + v * side) + (16 - Y) * (0.07 if brush else 0.025)
                    dy = 16 - Y + radius * (u * side - v * cap)
                    corners.append(
                        (x + scale * (dx + 0.51 * offset), y + scale * (dy - offset), z - offset * 0.054)
                    )
                f.quad(*corners, tone)


def court_name(f, index):
    # Individual red-brown letters, also visible from the plaza in the overview.
    ink, shadow = ("#a34726", "#905437") if index == 0 else ("#852f1c", "#99573b")
    for i, char in enumerate(COURTS[index]):
        size = 1.02 if char == "忠" else 1.12
        character(f, char, 0, 16.8 + (1 - i) * 1.54, 0.066, size, ink, shadow, brush=True)


def admin_name(f):
    # 10:42 in the anniversary film. The bronze name is between the
    # transom and the long turquoise window. The display sits below it.
    f.face(0, 7.96, 10.825, 11.91, 0.81, "#332f32")
    if f.detail:
        f.beam(0, 7.96, 10.38, 12.13, 0.944, 0.41, "#938f86")
        f.beam(0, 11.98, 9.3, 11.48, 1.76, 0.227, "#ce8059")
        for y in (11.14, 12.82):
            f.beam(0, y, 9.53, 11.46, 0.093, 0.146, "#f3e6d4")
        for i, char in enumerate(ADMIN):
            character(f, char, (i - 1) * 1.48, 11.98, 9.662, 1.076, "#864222", "#de9c70")
        for s, text in [(-1, "跟党走"), (1, "听党话")]:
            f.beam(9.12 * s, 9.04, 9.3, 1.04, 7.95, 0.58, "#d18a67")
            for i, char in enumerate(text):
                character(f, char, 9.12 * s, 10.85 - i * 1.89, 9.974, 0.949, "#ce2322", "#8d3228")


ROOF_SIZE = {
    "貴": (1.77, 2.22), "陽": (1.46, 1.96), "第": (1.43, 1.98),
    "一": (0.96, 2.04), "中": (1.51, 2.03), "學": (1.61, 2.11),
}


def brush_path(stroke):
    # Cut the corners of the centreline, interpolating pressure as the
    # brush turns. Limit the cut to keep the narrow counters of 貴 open.
    yield stroke[0]
    for prev, point, following in zip(stroke, stroke[1:], stroke[2:]):
        for other in (prev, following):
            t = min(0.34, 0.78 / hypot(other[0] - point[0], other[1] - point[1]))
            yield tuple(a + t * (b - a) for a, b in zip(point, other))
    yield stroke[-1]


def roof_stroke(f, x, width, height, stroke):
    # Sweep a continuous strip, narrowing the ends where the brush lifts.
    path = list(brush_path(stroke)) if f.detail else stroke
    for offset, color in ((0.22, "#6c202b"), (0, "#ae1f29")) if f.detail else ((0, "#ae1f29"),):
        def project(u, v, offset=offset):
            return (
                x + (u - 8 + (8 - v) * 0.07) * width / 16,
                21.75 + (8 - v - offset) * height / 16,
                10.21 - offset * 0.05,
            )

        previous = None
        for i, (u, v, pressure) in enumerate(path):
            a, b, _ = path[max(0, i - 1)]
            c, d, _ = path[min(len(path) - 1, i + 1)]
            scale = 0.63 * pressure / hypot(c - a, d - b)
            dx, dy = (c - a) * scale, (d - b) * scale
            low, high = project(u - dy, v + dx), project(u + dy, v - dx)
            if previous is None:
                f.tri(project(u - dx, v - dy), low, high, color)
            else:
                f.quad(previous[0], low, high, previous[1], color)
            previous = low, high
        f.tri(low, project(u + dx, v + dy), high, color)


def roof_name(f):
    for i, char in enumerate(TRADITIONAL_NAME):
        x = (i - 2.5) * 3.14
        for stroke in TRADITIONAL_GLYPHS[char]:
            roof_stroke(f, x, *ROOF_SIZE[char], stroke)
        # The short 一 sits directly on a lower, narrower frame.
        span, rise = (0.79, 1.75) if char == "一" else (1.02, 2.28)
        for s in (-1, 1):
            post = x + span * s / 2
            f.face(post, 19.98 + rise / 2, 10.07, 0.055, rise, "#763535")
            if f.detail:
                f.box(post, 20.01 + rise / 2, 10.02, 0.042, rise, 0.063, "#7e3937")
        if f.detail:
            for y in (20.53, 20 + rise):
                f.box(x, y, 10.04, span + 0.09, 0.054, 0.056, "#7e3937")
