"""The upper science plaza and its lower approach beside the concert hall."""

from itertools import pairwise
from math import atan2, hypot, pi
from random import Random

from court import STEEL, outline, panel, rect, strip

from . import concert, science
from .sports import Frame

TERRACE = 2.8
APRON = 0.12
PAVERS = "#d9cfbd"
CURB = "#cdc4b2"


def stairs(frame, width, depth, detail):
    """Flight along local +z with the top landing at z=0."""
    count = 17 if detail else 7
    run = depth / count
    rise = (TERRACE - APRON) / count
    half = width / 2
    for i in range(count):
        y, z = TERRACE - (i + 1) * rise, i * run
        rect(frame, 0, y + rise, z + run / 2, width, run, "#cecac0")
        panel(frame, 0, y + rise / 2, z + run, width, rise, "#857e79")
        if detail:
            rect(frame, 0, y + rise + 0.018, z + run * 0.83, width - 0.38, 0.095, "#eee3c9")
    for x in (-half, half):
        frame.quad((x, 0, 0), (x, TERRACE, 0), (x, APRON, depth), (x, 0, depth), "#978d83")
        rim = [(x, TERRACE + rise + 0.05, 0), (x, APRON + rise + 0.05, depth)]
        strip(frame, rim, 0.32, CURB)
        if detail:
            for j in range(7):
                y = TERRACE + rise + 0.05 - j * (TERRACE - APRON) / 6
                frame.box(x, y + 0.48, depth * j / 6, 0.1, 0.98, 0.1, "#637579")
            a, b = rim
            frame.quad(
                (x, a[1] + 0.9, 0), (x, a[1] + 1, 0), (x, b[1] + 1, depth), (x, b[1] + 0.9, depth), "#5d7078"
            )
            strip(frame, [(u, y + 1, v) for u, y, v in rim], 0.13, "#c6cccb")
            for dy in (0.34, 0.65):
                frame.quad(
                    (x, a[1] + dy, 0),
                    (x, a[1] + dy + 0.06, 0),
                    (x, b[1] + dy + 0.06, depth),
                    (x, b[1] + dy, depth),
                    STEEL,
                )
        for dx in (-0.16, 0.16):
            a = (x + dx, TERRACE + rise + 0.05, 0)
            b = (x + dx, APRON + rise + 0.05, depth)
            frame.quad(a, b, (x + dx, APRON - 0.37, depth), (x + dx, TERRACE - 0.37, 0), "#ada59b")


def wall(m, a, b, detail):
    """Stone retaining wall with a light coping and an open metal guardrail."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    span = hypot(dx, dz)
    f = Frame(m, *a, atan2(dz, dx))
    f.box(span / 2, TERRACE + 0.05, 0, span + 0.19, 0.15, 0.42, CURB)
    panel(f, span / 2, TERRACE + 1.03, 0, span, 0.1, STEEL)
    if detail:
        for y in (0.33, 0.63, 0.89):
            panel(f, span / 2, TERRACE + y, 0, span, 0.05, "#e4e9e3")
        for i in range(1, 7):
            panel(f, span / 2, i * 0.39, -0.026, span, 0.029, "#9e8072")
    n = round(span / (1.7 if detail else 4))
    for j in range(n + 1):
        panel(f, span * j / n, TERRACE + 0.55, -0.034, 0.094, 1.06, STEEL)


def grounds(m, detail):
    # The two photos share this wall, with the upper plaza at its west edge.
    corners = [
        (320, 400),
        (366, 396),
        (410, 384),
        (455, 363),
        (465, 377),
        (433, 396.5),
        (418, 415),
        (418, 421),
        (397, 421),
        (391, 428),
        (329, 428),
        (320, 421),
    ]
    edge = outline(corners, TERRACE)
    for a, b in pairwise(edge + edge[:1]):
        m.tri((391, TERRACE, 410), b, a, PAVERS)
        m.quad(a, b, (b[0], 0, b[2]), (a[0], 0, a[2]), "#876456")
    for a, b in pairwise(corners[4:7]):
        wall(m, a, b, detail)
    # Stone landing to the smaller west entrance of the concert hall.
    lower = [
        *reversed(corners[4:7]),
        (462, 422),
        (474, 435),
        (452, 440),
        (427, 425),
        (427, 415),
    ]
    for a, b in pairwise(outline(lower + [lower[0]], APRON)):
        m.tri((439, APRON, 413), b, a, "#d5c9b5")
    if detail:
        for i in range(9):
            rect(m, 427.33, APRON + 0.022, 415.35 + i * 0.66, 0.26, 0.47, "#837767")
        for z in (403, 409, 415, 421):
            rect(m, 440, APRON + 0.01, z, 24, 0.074, "#c6bba9")
        for x in range(431, 453, 6):
            rect(m, x, APRON + 0.014, 413, 0.074, 21, "#c6bba9")
    rect(m, 488, 0.112, 441, 8, 21, PAVERS)
    rect(m, 384, APRON, 442, 11, 10, PAVERS)
    rect(m, 308, APRON, 417, 8, 6, PAVERS)
    stairs(Frame(m, 418, 418, -pi / 2), 6, 9, detail)
    stairs(Frame(m, 384, 428), 11, 9, detail)
    stairs(Frame(m, 320, 417, pi / 2), 6, 8, detail)
    # Two low sloping banks border the path down to the shared landing.
    m.quad((418, TERRACE, 421), (427, 0.1, 421), (410, 0, 434), (397, TERRACE, 421), "#769952")
    m.quad((397, TERRACE, 421), (410, 0, 434), (391, 0, 435), (391, TERRACE, 428), "#699454")
    m.quad((329, TERRACE, 428), (378.3, TERRACE, 428), (378.3, 0, 434), (325, 0, 434), "#759c56")
    if detail:
        for z in (415, 421, 427):
            rect(m, 359, TERRACE + 0.018, z, 58, 0.084, "#bfb29f")
        for x in range(333, 398, 6):
            rect(m, x, TERRACE + 0.025, 418, 0.083, 18, "#bfb29f")
        for z in (416, 420):
            rect(m, 405, TERRACE + 0.02, z, 26, 0.081, "#b8ad99")
    # Cropped lawn, terraced planting and trees on the upper side of the wall.
    bed = [(394, 409), (403, 405), (426, 396), (414, 414), (397, 414)]
    m.band(outline(bed, TERRACE), outline(bed, 3.07), CURB)
    for a, b in pairwise(outline(bed + [bed[0]], 3.07)):
        m.tri((407, 3.07, 409), b, a, "#839655")
    for x, z, h in (
        (326, 416, 5.9),
        (340, 418, 5.6),
        (357, 425, 6.9),
        (402, 410, 5.5),
        (414, 405, 5.3),
        (420, 400, 4.1),
        (409, 412, 4.6),
    ):
        m.tree(x, z, h, 3.08 if x > 395 else TERRACE, detail)
    rng = Random(202)
    for a, b in pairwise(bed[2:]):
        n = round(hypot(b[0] - a[0], b[1] - a[1]) / (1.45 if detail else 2.6))
        for i in range(n):
            t = (i + 0.5) / n
            x, z = (x * (1 - t) + y * t for x, y in zip(a, b))
            m.crown(
                x - 0.44,
                3.43,
                z - 0.76,
                rng.uniform(0.8, 1.14) if detail else 1.41,
                1.06,
                rng.choice(("#557a42", "#729345", "#527947", "#9a6347")),
                4 if detail else 3,
            )
    # Dense planting on the slope masks the abrupt change of grade.
    for i in range(9 if detail else 4):
        t = i / (9 if detail else 4)
        m.crown(398 + 18 * t, 2.56, 423, 1.5 if detail else 2.4, 1.21, ("#4a794b", "#5b8949")[i % 2], 4)
    for x, z, h in ((413, 433, 5.7), (433, 430, 6.3), (447, 441, 6.9), (494, 390, 8)):
        m.tree(x, z, h, 0, detail)


def foothills(m, detail):
    grounds(m, detail)
    science.science_arts(m, detail)
    concert.music_hall(m, detail)
