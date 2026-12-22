"""Guiyang No. 1 High School flag, in a 600 × 400 cloth coordinate system."""

import json
from functools import cache
from itertools import pairwise
from math import cos, hypot, pi, sin
from pathlib import Path

from .building_names import SCHOOL_GLYPHS, SCHOOL_NAME, brush_path
from .international import LATIN

RED, WHITE, INK = "#b62b40", "#fffdf7", "#982036"
ENGLISH = "Guiyang No. 1 High School"


@cache
def crest():
    # Triangulated red contours from the supplied 400 × 400 school seal.
    # Its book, globe, lettering and date are negative space in the white cloth.
    data = json.loads(Path(__file__).with_name("flag_crest.json").read_text())
    points = [(138 + (x - 200) * 0.33, 205 + (y - 200) * 0.33) for x, y in data["vertices"]]
    indices = iter(data["indices"])
    return tuple((points[a], points[b], points[c]) for a, b, c in zip(indices, indices, indices, strict=True))


# Centre and print scale for each traced rooftop letter. The flag has
# tighter spacing and a different baseline, with no frames or signature.
PRINT_LAYOUT = {
    "貴": (51, 76, 0.89, 0.91),
    "陽": (156, 76, 1.03, 1.06),
    "第": (253, 74, 1.02, 0.99),
    "一": (342, 65, 1.24, 0.88),
    "中": (426, 61, 1.1, 1),
    "学": (531, 52, 0.94, 0.9),
}


def lettering():
    for i, char in enumerate(SCHOOL_NAME):
        cx, cy, sx, sy = PRINT_LAYOUT[char]
        for stroke in SCHOOL_GLYPHS[char]:
            yield [
                (252 + 53 * i + (x - cx) * sx, 187 + (y - cy) * sy, r * sy * 0.89)
                for x, y, r in brush_path(stroke)
            ]
    paths, cursor = [], 0
    for char in ENGLISH:
        width = 3 if char == " " else 0
        for path in LATIN[char]:
            points = [(int(x, 16), int(y, 16)) for x, y in path.split()]
            width = max(width, *(x for x, _ in points))
            paths.append([(cursor + x, y) for x, y in points])
        cursor += width + 3.3
    for path in paths:
        yield [(230 + 311 * x / (cursor - 3.3), 233 + 1.86 * y, 1.27) for x, y in path]


@cache
def print_faces():
    faces = list(crest())
    for path in lettering():
        for (x, y, r), (u, v, t) in pairwise(path):
            length = hypot(u - x, v - y)
            a, b = (u - x) / length, (v - y) / length
            # Extend each stroke half a nib to close gaps at turns.
            x, y = x - 0.5 * r * a, y - 0.5 * r * b
            u, v = u + 0.5 * t * a, v + 0.5 * t * b
            faces.append(
                (
                    (x - b * r, y + a * r),
                    (x + b * r, y - a * r),
                    (u + b * t, v - a * t),
                    (u - b * t, v + a * t),
                )
            )
    return faces


def school_flag(f, detail, x, top, width, phase):
    """Attach the hoist to local x. Both sides read left to right."""
    scale = width / 600

    def cloth(u, v, ink=0):
        # Keep the seal panels planar so the cutouts follow the fabric exactly.
        t = u / 600
        fold = max(0, min(1, (u - 202) / 196))
        fly = max(0, (u - 538) / 62)
        wave = 23 * sin(pi * fold) ** 2 + fly * (19 * sin(3.7 * fly + phase) + v * 0.04)
        hoist = max(0, 1 - u / 58)
        wave += (5 + 0.025 * v) * sin(2 * pi * hoist) * hoist
        z = (0.05 + 0.025 * phase) * u + wave
        drop = (31 + 7 * phase) * t + 10 * fold - fly**2 * (17 + 7 * cos(phase))
        return x + scale * u, top - scale * (v + drop), scale * z + ink

    folds = (0, 10, 20, 30, 40, 50, 58, 202, *range(216, 398, 14), 398, 538, 550, 562, 574, 586, 600)
    for a, b in pairwise(folds if detail else (0, 202, 300, 398, 538, 600)):
        for y, end, color in ((0, 68, RED), (68, 342, WHITE), (342, 400, RED)):
            f.quad(cloth(a, y), cloth(a, end), cloth(b, end), cloth(b, y), color)

    for side in (-1, 1):

        def mark(u, v, side=side):
            return cloth(u if side > 0 else 600 - u, v, side * 0.009)

        if detail:
            for face in print_faces():
                draw = f.tri if len(face) == 3 else f.quad
                draw(*(mark(*p) for p in face), INK)
        else:
            # At overview scale keep the seal silhouette and the two lines of ink.
            rim = [mark(138 + 62 * cos(i * pi / 5), 205 + 62 * sin(i * pi / 5)) for i in range(10)]
            for i in range(2, len(rim)):
                f.tri(rim[0], rim[i - 1], rim[i], INK)
            for y, h in ((168, 37), (231, 18)):
                for a, b in pairwise((230, 300, 398, 538)):
                    f.quad(mark(a, y), mark(a, y + h), mark(b, y + h), mark(b, y), INK)
