"""North bank silhouette and garden details from the Yaya Lake photograph."""

from itertools import pairwise
from math import atan2, cos, hypot, sin, tau
from random import Random

from facade import FRAME, GLASS, Frame
from mesh import ring, tint

from .architecture import roof, window
from .garden_gate import bloom, branch
from .pool import cycad

STONE = "#f2e8d9"
BRICK = "#ce7351"
SLATE = "#375777"


def gallery(rear):
    """Set the gallery doors back behind a continuous rail and a lit soffit."""
    for y, w, shade in ((11.67, 0.08, "#767c7c"), (12.21, 0.1, "#b1bdbb")):
        rear.box(0, y, 5.09, 39.2, w, 0.13, shade)
    for i in range(6):
        x = (i - 2.5) * 6.5
        for side in (-1, 1):
            bay = x + side * 1.82
            window(rear, bay, 12.74, 3.08, 2.36, 2.95, 2, GLASS)
            for j in range(7):
                rear.box(bay + (j - 3) * 0.36, 11.94, 5.09, 0.039, 0.51, 0.07, "#788789")
            rear.m.cyl(*rear.p(bay, 14.56, 4.11), 0.22, 0.09, "#ffeecc", 9)
        rear.box(x, 13.01, 4.94, 0.89, 1.48, 0.16, "#a95238")
        for j in range(5):
            rear.face(x, 12.54 + j * 0.235, 5.054, 0.78, 0.056, "#d88862")
    for x in (-19.12, 19.12):
        rear.m.cyl(*rear.p(x, 14.21, 5.33), 0.086, 7.16, "#bdc6c2", 8)


def faculty_steps(front):
    # West flight. The first tread starts at the path and the last meets
    # a full landing and a glazed doorway in the low wing.
    for j in range(18):
        top = 0.1 + (j + 1) * 0.196
        x = -19.58 + j * 0.32
        front.box(x, top / 2, 5.41, 0.32, top, 1.81, "#a19385")
        front.tile(x, top + 0.016, 5.41, 0.29, 1.87, "#ddcebc")
        if j % 3 == 0:
            for z in (4.51, 6.31):
                front.m.cyl(*front.p(x, top + 0.51, z), 0.045, 1.01, FRAME, 6)
    for z in (4.51, 6.31):
        for h in (0.52, 1.01):
            front.quad(
                (-19.7, h + 0.18, z),
                (-13.98, h + 3.67, z),
                (-13.98, h + 3.75, z),
                (-19.7, h + 0.26, z),
                FRAME,
            )
        front.box(-12.79, 4.69, z, 2.41, 0.1, 0.1, FRAME)
        for x in (-13.98, -11.6):
            front.box(x, 4.13, z, 0.08, 1.14, 0.08, FRAME)
    front.box(-12.79, 3.496, 5.2, 2.41, 0.264, 2.4, STONE)
    front.box(-12.79, 5.01, 4.28, 2.23, 2.8, 0.21, "#654739")
    front.face(-12.79, 5.13, 4.41, 1.95, 2.45, GLASS)
    front.face(-12.79, 5.13, 4.44, 0.08, 2.48, FRAME)
    front.box(-12.79, 6.54, 5.12, 2.93, 0.17, 2.43, STONE)


def forecourt(f):
    """Recessed main door, stone walk and informal planting below the windows."""
    f.box(0, 1.62, 0.31, 4.37, 3.24, 0.24, "#433731")
    f.face(0, 1.74, 0.47, 4.12, 2.94, GLASS)
    f.box(0, 3.4, 1.41, 6.04, 0.27, 3.1, STONE)
    f.face(0, 3.43, 2.98, 6.05, 0.14, SLATE)
    for i in range(5):
        f.box((i - 2) * 1.01, 1.72, 0.51, 0.071, 2.97, 0.08, FRAME)
    f.face(0, 2.71, 0.56, 4.1, 0.09, FRAME)
    f.box(0, 0.175, 1.36, 5.7, 0.32, 2.71, "#c0b5a3")
    f.box(0, 0.104, 2.87, 5.7, 0.19, 0.37, "#cabfb0")
    f.tile(0, 0.058, 5.36, 5.7, 5.42, "#d1bfaa")
    for side in (-1, 1):
        f.box(side * 2.58, 1.75, 2.56, 0.23, 3.14, 0.28, BRICK)
        f.box(side * 0.12, 1.56, 0.65, 0.055, 0.48, 0.12, "#e9c794")
        for i in range(8):
            x = side * (4.21 + i * 1.29)
            f.m.crown(*f.p(x, 0.51, 3.5), 0.89, 1.24, "#567449" if i % 3 else "#78924e", 7, x)
            for j in range(3):
                f.m.crown(
                    *f.p(x + 0.44 * cos(j), 0.99, 3.5 + 0.48 * sin(j)),
                    0.117,
                    0.18,
                    "#ffd199" if i % 3 else "#f9b39f",
                    4,
                )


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
            window(rear, x + 3.25, 16.32, 5, 5.76, 1.96, 5, deep=detail)
            rear.box(x + 3.25, 12.96, 4.76, 1.32, 2.52, 0.46, BRICK)
    for y in (11.73, 14.62, 17.62):
        rear.beam(0, y, 5, 40, 0.16, 0.26, STONE)
    if detail:
        gallery(rear)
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
                window(front, x + 2.45, y, 4, 4.38, 2.28, 4, deep=detail)
            if detail:
                front.beam(x, 7, 4, 0.42, 7.2, 0.26, BRICK)
    for y in (3.57, 4, 7.76, 10.58):
        front.beam(0, y, 4, 35.2, 0.2 if y < 10 else 0.78, 0.44, STONE)
    if detail:
        faculty_steps(front)
        forecourt(front.at(0, 4))
        for x in (-17.34, 17.34):
            m.cyl(*front.p(x, 5.42, 4.36), 0.094, 10.83, STONE, 8)
        for i in range(7):
            for y in (5.16, 8.92):
                x = (i - 3) * 4.9
                front.face(x + 1.6, y - 0.21, 4.13, 0.89, 1.37, "#3d5761")
                front.face(x, y + 0.4, 4.2, 4.34, 0.087, FRAME)
    roof(front, 36.1, 9, 11.19, 1.4, SLATE)
    for s in (-1, 1):
        end = front.at(17.5 * s, 0, -s * tau / 4)
        for y in (5.16, 8.92):
            window(end, 0, y, 0, 6.48, 2.28, 5)
        front.box(14.5 * s, 11.52, 2.8, 4.2, 1.92, 3, STONE)


def reflected_shore(m, beach, channel, rail_start, rail_end):
    """Rippled reflection of the pale rail and trees within the four-unit shallows."""
    rng = Random(519)
    # A shared water mesh avoids stacking coplanar reflections. The first and
    # last rows stay flat to meet the retaining wall and the open water.
    palette = (
        "#254943", "#426051", "#739170", "#4e795e", "#7caa8c", "#548b77",
        "#639d83", "#53937d", "#398479", "#297c74",
    )
    first = previous = None
    for i in range(len(beach)):
        j = (i + 1) % len(beach)
        railing = i < rail_end or i >= rail_start
        for k in range(8):
            u = k / 8
            start, end = [
                tuple((1 - u) * a + u * b for a, b in zip(edge[i], edge[j]))
                for edge in (beach, channel)
            ]
            row = []
            for r, base in enumerate(palette):
                t = r / (len(palette) - 1)
                wave = sin((i + u) * tau * 23 / len(beach) + 0.61 * r)
                fleck = rng.random()
                y, color = start[1], base
                if 0 < t < 1:
                    t += 0.029 * wave + 0.026 * (fleck - 0.5)
                    y += 0.012 * wave + 0.013 * (fleck - 0.5)
                    color = tint(base, "#153c37", (wave + 1) * 0.15)
                    if railing and r in (2, 4) and fleck > 0.36:
                        color = tint(color, "#eee5c9", 0.48 * fleck)
                    elif railing and k in (0, 7) and r < 6:
                        color = tint(color, "#cbd3b2", 0.36 * fleck)
                    elif r >= 5 and fleck > 0.91:
                        color = tint(color, "#c6e6d7", 0.34)
                x = (1 - t) * start[0] + t * end[0]
                z = (1 - t) * start[2] + t * end[2]
                row.append(((x, y, z), color))
            if previous is None:
                first = row
            else:
                _water_strip(m, previous, row)
            previous = row
    _water_strip(m, previous, first)


def _water_strip(m, left, right):
    for ((a, ca), (b, cb)), ((c, cc), (d, cd)) in zip(pairwise(left), pairwise(right)):
        m.quad(a, c, d, b, (ca, cc, cd, cb))


def _inset_panel(front, width):
    """A raised bevel framing pale limestone, shaded under its upper lip."""
    outer = width / 2 - 0.245
    inner = outer - 0.065

    def edge(z):
        return [
            front.p(-outer, 0.69, z), front.p(-outer, 1.238, z),
            front.p(outer, 1.238, z), front.p(outer, 0.69, z),
        ]

    front.m.band(edge(0.083), edge(0.115), "#baac9c")
    front.face(0, 0.964, 0.094, 2 * inner, 0.43, ("#eee2d2", "#eee2d2", "#c8b8a6", "#c8b8a6"))
    for side in (-1, 1):
        front.quad(
            (side * inner, 0.749, 0.094), (side * outer, 0.69, 0.115),
            (side * outer, 1.238, 0.115), (side * inner, 1.179, 0.094), "#c8b9a6",
        )
    for a, b, color in [(0.69, 0.749, "#faefd9"), (1.238, 1.179, "#a59988")]:
        front.quad(
            (-outer, a, 0.115), (outer, a, 0.115),
            (inner, b, 0.094), (-inner, b, 0.094), color,
        )


def balustrade(m, rim, detail):
    """Close the limestone posts with stepped caps and inset panels on both faces."""

    def post(x, z):
        m.box(x, 1.13, z, 0.32, 1.2, 0.32, STONE)
        m.box(x, 0.68, z, 0.44, 0.23, 0.44, "#c7b9a9")
        m.box(x, 1.63, z, 0.36, 0.057, 0.36, "#b3a699")
        m.box(x, 1.73, z, 0.404, 0.13, 0.404, "#fff6e4")
        m.band(ring(x, 1.795, z, 0.284, 4, tau / 8), ring(x, 1.87, z, 0.19, 4, tau / 8), STONE)
        m.box(x, 1.876, z, 0.27, 0.02, 0.27, STONE)

    for (x, _, z), (u, _, v) in pairwise(rim):
        length = hypot(u - x, v - z)
        f = Frame(m, detail, x, z, atan2(v - z, u - x))
        if not detail:
            f.face(length / 2, 0.94, 0, length, 0.74, "#e4d8ce")
            f.face(length / 2, 1.53, 0, length, 0.13, STONE)
            f.face(0, 1.16, 0, 0.32, 1.21, STONE)
            continue
        post(x, z)
        f.box(length / 2, 0.96, 0, length - 0.22, 0.78, 0.17, "#d5cabe")
        f.box(length / 2, 1.56, 0, length - 0.19, 0.13, 0.21, STONE)
        f.box(length / 2, 1.31, 0, length - 0.2, 0.09, 0.22, STONE)
        sections = max(1, round(length / 2))
        for j in range(sections):
            w = length / sections
            mid = (j + 0.5) * w
            f.box(mid, 1.416, 0, 0.101, 0.17, 0.14, STONE)
            for angle in (0, tau / 2):
                _inset_panel(f.at(mid, 0, angle), w)
    if detail:
        post(rim[-1][0], rim[-1][2])


def blossom_tree(f, h, seed):
    """Sunlit tufts over a branching crown, clear below the blossom line."""
    rng = Random(seed)
    flowers = Random(seed + 13)
    f.m.cyl(*f.p(0, 0.66, 0), 0.16, 1.32, STONE, 7)
    branch(f, [(0, 1.3, 0, 0.155), (-0.13, h * 0.38, 0, 0.139), (0, h * 0.68, 0, 0.055)], 7)
    for j in range(9):
        b = f.at(0, 0, j * 2.4)
        reach = h * (0.38 - 0.029 * j)
        y = h * (0.51 + j * 0.042) + 0.37 * sin(j * 2)
        branch(
            b,
            [(-0.1, h * 0.35, 0, 0.085), (reach * 0.58, y - 0.56, 0, 0.067), (reach, y + 0.21, 0, 0.038)],
            5,
        )
        for k in range(3):
            x, v = reach * (0.63 + 0.24 * k), (k - 1) * 0.65
            b.m.crown(*b.p(x, y, v), h * 0.16, h * 0.205, rng.choice(("#dc8e94", "#e79d99", "#f5b7b4")), 6, j)
            for i in range(5):
                p = b.p(x + 0.6 * cos(2.4 * i), y + rng.uniform(0.13, 0.8), v + 0.55 * sin(2.4 * i))
                b.m.crown(
                    *p, rng.uniform(0.25, 0.53), 0.57, rng.choice(("#ffd5c5", "#fff0da", "#ffbfbd")), 4, i
                )
        # Fine flowering shoots droop below the larger masses of blossom.
        for side in (-1, 1):
            spray = b.at(reach, 0, side * 0.68, lift=y)
            length = flowers.uniform(0.92, 1.48)
            branch(
                spray,
                [(0, 0.21, 0, 0.036), (0.56, 0.04, 0.16, 0.027), (length, -0.625, 0, 0.011)],
                4,
            )
            for i in range(4):
                t = i / 3
                bloom(spray, flowers, 0.56 + (length - 0.56) * t, 0.04 - 0.665 * t, (1 - t) * 0.16)


def sculpture(f):
    """Tapered tail, arched back and upturned open jaws of the garden figure."""
    m = f.m
    count = 24 if f.detail else 8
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
    # The tip sweeps towards the walk. Keep the body over the feet.
    if f.detail:
        smooth = [spine[0]]
        for i, (a, b) in enumerate(pairwise(spine)):
            p, q = spine[max(0, i - 1)], spine[min(len(spine) - 1, i + 2)]
            smooth.append(tuple((9 * (u + v) - s - t) / 16 for s, u, v, t in zip(p, a, b, q)))
            smooth.append(b)
        spine = smooth
    angles = [i * tau / count for i in range(count)]
    loops = [
        [f.p(x, y + h * cos(a), r * sin(a) + 0.09 * min(0, x + 1.36) ** 2) for a in angles]
        for x, y, r, h in spine
    ]
    for left, right in pairwise(loops):
        for i, a in enumerate(angles):
            t = cos(a - tau / (2 * count))
            tone = "#c4af78" if t > 0.83 else "#889467" if t > 0.19 else "#6b7855" if t > -0.54 else "#ac7344"
            m.quad(left[i - 1], left[i], right[i], right[i - 1], tone)
    if not f.detail:
        m.crown(*f.p(1.92, 2.88, 0.08), 0.33, 0.76, "#9c9b79")
        for side in (-1, 1):
            for x in (-0.79, 0.83):
                f.box(x, 0.8, 0.6 * side, 0.43, 1.6, 0.39, "#838961")
        return
    for s in (-1, 1):
        for x, y, r in [(-0.79, 1.5, 0.38), (0.83, 1.62, 0.32)]:
            step = (0.29 if x > 0 else -0.36) + s * 0.17
            bend = -0.085 if x > 0 else 0.11
            sections = [
                (step + 0.08, -0.02, 0.78, 0.225),
                (step + 0.08, 0.14, 0.78, 0.255),
                (step, 0.26, 0.78, 0.193),
                (step * 0.73, 0.44, 0.77, 0.181),
                (bend, 0.73, 0.74, r * 0.64),
                (bend, 0.87, 0.72, r * 0.72),
                (0, y - 0.3, 0.61, r * 0.97),
                (0, y, 0.53, r),
                (0, y + 0.26, 0.4, r * 0.54),
            ]
            rims = [ring(*f.p(x + dx, h, s * z), rad, 12) for dx, h, z, rad in sections]
            # The turf is 0.02 below the sculpture's frame.
            contact = ring(x + step + 0.08, -0.015, s * 0.78, 0.61, 12)
            for i, edge in enumerate(contact):
                f.tri(edge, contact[i - 1], (x + step, -0.015, s * 0.78), ("#71934e", "#71934e", "#343d29"))
            for i, (a, b) in enumerate(pairwise(rims)):
                m.band(a, b, "#92714c" if i < 2 else "#737c50" if i < 5 else "#8e9261")
            for i in (-1, 0, 1):
                m.crown(
                    *f.p(x + step + 0.294 - abs(i) * 0.034, 0.081, s * 0.78 + i * 0.114),
                    0.066,
                    0.145,
                    "#d3b38a",
                    7,
                )
    head = f.at(1.86, 0, 0.9, lift=2.83)
    m.crown(*head.p(0, 0, 0), 0.34, 0.68, "#9c9b79", 8)
    for side in (-1, 1):
        m.crown(*head.p(0.07, 0.12, side * 0.299), 0.091, 0.18, "#cab177", 10)
        m.crown(*head.p(0.084, 0.12, side * 0.368), 0.058, 0.124, "#282c24", 8)
        m.crown(*head.p(0.114, 0.147, side * 0.403), 0.018, 0.034, "#ffedc2", 6)
        m.crown(*head.p(0.487, 0.385, side * 0.123), 0.029, 0.056, "#514136", 6)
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
    sculpture(f.at(0, 0, lift=0.14))
    if detail:
        for i in range(5):
            f.tile(0, 0.126, 3.1 + i, 13, 0.044, "#ae9d89")
        cycad(f.at(3.65, 0.24, lift=-0.35), False, 0.4)
        # Split pale curb blocks, with low foliage on the garden side.
        rng = Random(679)
        for i in range(19):
            f.box((i - 9) * 0.685, 0.174, 2.06, 0.67, 0.107, 0.19, "#e6d7be")
        for i in range(78):
            x = rng.uniform(-6.4, 6.4)
            if abs(x) < 1.74:
                continue
            sprig = f.at(x, rng.uniform(1.33, 1.96), rng.uniform(0, tau), lift=0.125)
            for j in range(9):
                leaf = sprig.at(0, 0, j * 2.4)
                half = rng.uniform(0.13, 0.24)
                tip = (half * 1.66, half * (0.64 + j * 0.25), 0)
                for side in (-1, 1):
                    leaf.tri(
                        (0, 0, 0), (half, tip[1] * 0.77, 0.065 * side), tip, ("#345431", "#749140", "#c1c851")
                    )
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
        if detail:
            blossom_tree(Frame(m, detail, x, z, x), h, 71 * x + z)
        else:
            m.tri((x - 0.2, 0, z), (x + 0.2, 0, z), (x, h * 0.6, z), "#775449")
            m.crown(x, h * 0.64, z, h * 0.39, h * 0.58, "#df93a1", 4)
