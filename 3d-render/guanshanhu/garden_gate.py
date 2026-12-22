"""Bi Garden's moon gate, viewed from the timber walk on the east."""

from math import atan2, cos, sin, tau
from random import Random

from facade import strokes

HALF_BAY = 2.23
EAVE = 5.38
INK = "#303439"

# Hand-drawn 苾园. Pressure tapers at the ends of the cursive strokes.
BI = (
    ((1.3, 3.9, 0.4), (5, 3.4, 1.1), (11, 2.8, 0.8), (14, 2.6, 1.2)),
    ((3.9, 1, 1.3), (5, 5.2, 0.56)),
    ((11.5, 0.3, 1.3), (10.6, 3.6, 0.88), (9, 5.6, 0.22)),
    ((6.8, 5.1, 0.44), (8.2, 6.9, 1.3)),
    ((2.4, 8.3, 0.42), (1.8, 10.8, 1.2), (1, 11.4, 0.42)),
    (
        (4.5, 7.4, 0.68),
        (5.2, 10.5, 1),
        (7.1, 12, 1.1),
        (10.4, 12.6, 1.2),
        (13.4, 12.2, 1.3),
        (12.7, 10.5, 0.36),
    ),
    ((11.1, 5.6, 1.38), (9.9, 8.5, 1), (6.8, 12.7, 1.1), (3.3, 15.8, 0.24)),
    ((12.7, 7, 0.38), (15.2, 9, 1.35)),
)
YUAN = (
    ((1.8, 2.2, 1.1), (1.4, 8, 0.8), (1.1, 14.4, 1.24)),
    (
        (1.8, 2.4, 0.45),
        (10.1, 1.1, 0.95),
        (13.6, 1.4, 1.28),
        (14.1, 4, 1.1),
        (13.8, 13, 1.18),
        (13.1, 15, 1.3),
        (11, 13.4, 0.38),
    ),
    ((4.6, 5.1, 0.67), (10, 4.5, 1.05)),
    ((3.5, 8, 0.52), (8.2, 7, 1), (11.6, 6.8, 0.81)),
    ((6.5, 7.5, 1), (5.7, 9.8, 0.77), (3.3, 12.3, 0.25)),
    ((8.6, 7.3, 0.91), (8.5, 10.6, 1), (11.5, 10.5, 0.98), (11.1, 9, 0.33)),
    ((1.5, 14, 0.64), (6.4, 13.6, 1), (12.7, 13.2, 0.84)),
)


def plaque(f):
    """Two curved mouldings around the dark, fan-shaped wooden tablet."""
    n = 12 if f.detail else 4

    def outline(inset, z):
        bottom, top = [], []
        for i in range(n + 1):
            u = 2 * i / n - 1
            bottom.append(f.p((0.63 - inset / 2) * u, 4.33 + inset - 0.08 * u**2, z))
            top.append(f.p((1.04 - 1.57 * inset) * u, 5.08 - inset - 0.16 * u**2, z))
        return bottom + top[::-1]

    rim = outline(0, 0.35)
    f.m.band(outline(0, 0.238), rim, "#351e1b")
    if f.detail:
        for inset, depth, color in (
            (0.022, 0.368, "#895c41"),
            (0.054, 0.368, "#402723"),
            (0.067, 0.351, "#231716"),
            (0.083, 0.362, "#a07758"),
            (0.093, 0.348, "#3c221c"),
        ):
            edge = outline(inset, depth)
            f.m.band(rim, edge, color)
            rim = edge
    for i in range(n):
        f.m.quad(rim[i], rim[i + 1], rim[-2 - i], rim[-1 - i], ("#432823", "#432823", "#634239", "#634239"))
    if f.detail:
        # The grain follows the arc of the lower moulding. Keep it behind
        # both the inscription and its bevel.
        rng = Random(33)
        for i in range(54):
            t = rng.uniform(0.03, 0.97)
            x = rng.uniform(-0.5, 0.5) * (1 + 0.37 * t)
            y = 4.432 + 0.534 * t - 0.16 * x**2
            w = rng.uniform(0.036, 0.148)
            f.tri(
                (x - w, y + 0.32 * x * w, 0.351),
                (x, y + 0.009, 0.351),
                (x + w, y - 0.32 * x * w, 0.351),
                rng.choice(("#6e4637", "#503027", "#754f42")),
            )
        for x, glyph in ((-0.285, BI), (0.285, YUAN)):
            strokes(f, glyph, x, 4.685, 0.398, 0.41, 0.477, "#ffc07c", "#251519")


def opening(f, moon):
    """Continuous plaster either side of a real opening with a deep reveal."""
    n = (64 if f.detail else 16) if moon else 8
    y, radius, trim = (2.25, 1.67, 1.93) if moon else (2.47, 0.77, 0.9)

    def ring(r, z):
        angles = (tau * (i if moon else i + 0.5) / n for i in range(n))
        return [f.p(r * cos(a), y + r * sin(a), z) for a in angles]

    for z in (-0.24, 0.24):
        corners = []
        for i in range(n):
            u, v = cos(tau * i / n), sin(tau * i / n)
            s = 1 / max(abs(u), abs(v))
            corners.append(f.p(HALF_BAY * u * s, y + v * s * ((EAVE - y) if v > 0 else y), z))
        f.m.band(corners, ring(trim, z), ("#f6f2ec", "#fffcf7", "#fffcf7", "#f6f2ec"))
        f.m.band(ring(trim, z), ring(radius, z), "#535256" if moon else INK)
    f.m.band(ring(radius, -0.24), ring(radius, 0.24), "#443834")
    if not moon:
        for i in range(-2, 3):
            length = 1.44 if abs(i) < 2 else 1.09
            f.face(0, y + i * 0.22, 0, length, 0.056, INK)
            if f.detail:
                f.face(i * 0.22, y, 0.019, 0.056, length, INK)
        return
    if not f.detail:
        return

    # Project the two lips forward of the pale recessed ground for the fret.
    f.m.band(ring(radius, 0.24), ring(radius, 0.32), "#3a3734")
    f.m.band(ring(radius, 0.32), ring(1.71, 0.32), "#686968")
    f.m.band(ring(1.71, 0.32), ring(1.71, 0.266), INK)
    f.m.band(ring(1.71, 0.266), ring(1.89, 0.266), "#ddd2bc")
    f.m.band(ring(1.89, 0.266), ring(1.89, 0.32), "#4e4d49")
    f.m.band(ring(1.89, 0.32), ring(trim, 0.32), "#686968")
    f.m.band(ring(trim, 0.32), ring(trim, 0.24), INK)

    # An interlocking key pattern laid out in polar coordinates.
    def key(i, r):
        a = tau * i / 36
        return r * cos(a), y + r * sin(a), 0.306

    for i in range(36):
        for left, right, inner, outer in (
            (-0.07, 0.07, 1.70, 1.80),
            (-0.28, 0.28, 1.80, 1.84),
            (0.43, 0.57, 1.80, 1.90),
            (0.22, 0.78, 1.76, 1.80),
        ):
            a, b = i + left, i + right
            f.quad(key(a, inner), key(b, inner), key(b, outer), key(a, outer), "#575b5c")


def tiled_eaves(f):
    length = HALF_BAY * 6 + 0.3
    edge = length / 2
    f.box(0, 5.42, 0, length, 0.13, 0.92, "#2b2322")
    f.box(0, 5.84, 0, length, 0.39, 0.22, INK)
    f.box(0, 6.04, 0, length + 0.05, 0.06, 0.28, "#545654")
    for side in (-1, 1):
        eave = side * 0.62
        f.quad((-edge, 5.47, eave), (edge, 5.47, eave), (edge, 5.78, 0), (-edge, 5.78, 0), "#47484a")
        f.tri((side * edge, 5.78, 0), (side * edge, 5.47, 0.62), (side * edge, 5.47, -0.62), INK)
        if f.detail:
            f.quad((-edge, 5.47, eave), (edge, 5.47, eave), (edge, 5.47, 0), (-edge, 5.47, 0), INK)
            f.face(0, 5.21, side * 0.247, length - 0.3, 0.29, ("#f9f4e9", "#f9f4e9", "#bbb1a4", "#bbb1a4"))
    if not f.detail:
        return
    for i in range(38):
        x = (i - 18.5) * length / 38
        # Repeating triangular shadows below the curved drips.
        f.tri(
            (x, 5.31, 0.251),
            (x + length / 38, 5.31, 0.251),
            (x + length / 76, 5.11, 0.251),
            ("#c3b4a4", "#c3b4a4", "#e3d5c6"),
        )
        for j in (-0.12, 0, 0.12):
            f.face(x + j, 5.94, 0.117, 0.104, 0.15, "#4a4c4e")
        # The far slope is only visible when looking down from the hill.
        for s in (-1, 1):
            f.quad(
                (x, 5.88, 0),
                (x + s * 0.11, 5.78, 0),
                (x + s * 0.11, 5.47, -0.63),
                (x, 5.58, -0.63),
                "#777b80",
            )
        rim, inset, back = [], [], []
        for j in range(12):
            a = tau * j / 12
            rim.append(f.p(x + 0.11 * cos(a), 5.52 + 0.11 * sin(a), 0.682))
            inset.append(f.p(x + 0.086 * cos(a), 5.52 + 0.086 * sin(a), 0.696))
            back.append(f.p(x + 0.11 * cos(a), 5.808 + 0.11 * sin(a), 0.102))
        for j in range(6):
            f.m.quad(rim[j], rim[j + 1], back[j + 1], back[j], "#74777c")
        f.m.band(rim, inset, "#5f6165")
        for j in range(2, len(inset)):
            f.m.tri(inset[0], inset[j - 1], inset[j], INK)
        # A shallow mask on the tile end and a pointed drip between the rolls.
        for s in (-1, 1):
            f.quad(
                (x, 5.536, 0.745),
                (x + s * 0.04, 5.567, 0.721),
                (x + s * 0.071, 5.543, 0.706),
                (x + s * 0.034, 5.546, 0.718),
                "#8a8d8d",
            )
            f.quad(
                (x, 5.536, 0.745),
                (x + s * 0.017, 5.535, 0.735),
                (x + s * 0.031, 5.51, 0.724),
                (x, 5.495, 0.749),
                "#777879",
            )
            f.tri(
                (x + s * 0.025, 5.527, 0.715),
                (x + s * 0.053, 5.531, 0.715),
                (x + s * 0.037, 5.512, 0.723),
                "#acaba7",
            )
            f.quad(
                (x, 5.476, 0.727),
                (x + s * 0.055, 5.506, 0.722),
                (x + s * 0.071, 5.498, 0.704),
                (x, 5.457, 0.719),
                "#696b6c",
            )
        if i < 37:
            x += length / 76
            for s in (-1, 1):
                f.quad(
                    (x, 5.49, 0.633),
                    (x + s * 0.145, 5.49, 0.633),
                    (x + s * 0.1, 5.39, 0.648),
                    (x, 5.32, 0.65),
                    "#585b62",
                )
                f.quad(
                    (x, 5.36, 0.663),
                    (x + s * 0.098, 5.42, 0.663),
                    (x + s * 0.074, 5.43, 0.663),
                    (x, 5.386, 0.663),
                    "#a1a3a1",
                )


def branch(f, joints, n):
    """Tapered bough with continuous bark around each bend."""
    last = None
    for i, (x, y, z, r) in enumerate(joints):
        a, b = joints[max(i - 1, 0)], joints[min(i + 1, len(joints) - 1)]
        angle = atan2(b[0] - a[0], b[1] - a[1])
        row = []
        for j in range(n):
            dx = r * cos(tau * j / n)
            row.append(f.p(x + dx * cos(angle), y - dx * sin(angle), z + r * sin(tau * j / n)))
        if last:
            f.m.band(last, row, "#604135")
        last = row


def bloom(f, rng, x, y, z):
    radius = rng.uniform(0.056, 0.135)
    phase = rng.uniform(0, tau)
    tilt = rng.uniform(-1.15, 1.15)
    tint = rng.choice(("#fe82a7", "#ffbdd6", "#fff3ee", "#ffa5c1", "#ffdae0"))

    def petal(angle, size, depth):
        w = radius * size
        return x + w * cos(angle), y + w * sin(angle) * cos(tilt), z + w * sin(angle) * sin(tilt) + depth

    for i in range(5):
        a = phase + i * tau / 5
        l, r = petal(a - 0.59, 0.66, 0.02), petal(a + 0.59, 0.66, 0.02)
        f.tri((x, y, z), l, r, ("#ca3554", tint, tint))
        f.quad(l, petal(a - 0.34, 1, 0.04), petal(a + 0.34, 1, 0.04), r, tint)
        f.tri((x, y, z + 0.024), petal(a, 0.26, 0.03), petal(a + tau / 5, 0.26, 0.03), "#ffc858")


def flowering_tree(f, rng, side):
    # Stay within the strip beside the boardwalk. Only the upper twigs lean
    # over the path, framing the plaque and leaving both characters clear.
    base = 3.33 * side
    f.box(base, 0.32, 0.5, 0.98, 0.64, 0.42, "#766a5c")
    if f.detail:
        f.box(base, 0.66, 0.5, 1.03, 0.09, 0.45, "#ad9f89")
        f.tile(base, 0.72, 0.5, 0.91, 0.36, "#504239")
    path = [
        (base, 0.65, 0.51, 0.14),
        (side * 3.04, 1.58, 0.5, 0.109),
        (side * 3.15, 2.16, 0.54, 0.088),
        (side * 2.61, 2.92, 0.67, 0.076),
        (side * 2.49, 3.63, 0.83, 0.06),
        (side * 1.82, 4.36, 1.04, 0.041),
        (side * 1.65, 5.16, 1.23, 0.033),
        (side * 0.92, 5.79, 1.14, 0.015),
    ]
    if side > 0:
        path = [(x + 0.54 * sin(y - 1) * min(1, y / 4), y, z, r) for x, y, z, r in path]
    branch(f, path, 6 if f.detail else 3)
    if f.detail:
        # Buds and leaf tips gather along the inner margin of the canopy.
        shoots = Random(264 + side)
        for i in range(2, 7):
            x, y, z, _ = path[i]
            for k in range(3):
                a = shoots.uniform(0.48, 2.39)
                length = shoots.uniform(0.17, 0.42)
                u = x + side * length * cos(a)
                v = y + length * sin(a)
                branch(f, [(x, y, z, 0.022), (u, v, z + 0.23, 0.009)], 4)
                bloom(f, shoots, u, v, z + 0.23)
                for s in (-1, 1):
                    f.tri(
                        (u, v, z + 0.2),
                        (u + 0.08 * s, v + 0.11, z + 0.25),
                        (u + 0.224 * s, v + 0.15, z + 0.26),
                        ("#485735", "#a1ac52", "#778348"),
                    )
    for i in range(2, len(path)):
        x, y, z, r = path[i]
        if not f.detail:
            f.m.crown(*f.p(x, y, z), 0.45, 0.64, "#ef92aa", 4)
            continue
        for direction in (-1, 1):
            dx = side * direction * rng.uniform(0.49, 1.23)
            if direction < 0 and i in (3, 4, 5):
                dx *= 0.56
            dy = rng.uniform(-0.12, 1.07) + (0.34 if i >= 6 else 0)
            dz = rng.uniform(0, 0.57)
            sprig = [(x, y, z, r * 0.6)]
            for j in range(1, 5):
                t = j / 4
                a, b, c = x + t * dx, y + t * dy + rng.uniform(-0.11, 0.11), z + t * dz
                sprig.append((a, b, c, 0.029 - 0.021 * t))
                for k in range(rng.randint(1, 4)):
                    bud = a + k * dx * 0.056, b + 0.099 * sin(k * 2.4), c + 0.105 * cos(k * 2.4)
                    f.tri((a - 0.014, b, c), (a + 0.014, b, c), bud, "#784331")
                    bloom(f, rng, *bud)
            branch(f, sprig, 4)


def framed_walk(f):
    """A suggested garden path beyond the opening, descending to the lawn."""
    for i in range(3):
        h = 0.48 - 0.16 * i
        f.box(0, h / 2, -0.54 - 0.41 * i, 1.41 + i * 0.16, h, 0.41, "#a49b8b")
    if not f.detail:
        return
    rng = Random(26)
    for i in range(16):
        # Turn each flagstone across the path, with staggered planting clear
        # of both edges. The three steps above meet the first stone.
        t = i * 0.4
        x, z = -0.79 * sin(t - 0.08), (-1.95 - i * 0.71 if i else -1.88)
        f.box(
            x,
            0.042,
            z,
            rng.uniform(1.23, 1.48),
            0.09,
            0.55,
            rng.choice(("#bfb8ab", "#cfc8b7", "#a79d8d")),
            -0.4 * cos(t) if i else 0,
        )
        for side in (-1, 1):
            r = rng.uniform(0.42, 0.9)
            for j in range(2):
                u = x + side * (1.04 + r + 0.64 * j)
                f.m.crown(
                    *f.p(u, 0.42 * r, z + 0.29 * j),
                    r,
                    r * (1.18 + j * 0.85),
                    rng.choice(("#55703a", "#588048", "#94ae4a", "#788e3b")),
                    5,
                    t,
                )

    # Seat the fallen petals on the sill and individual treads, clear of the edges.
    for _ in range(72):
        step = rng.randrange(4)
        x = rng.uniform(-0.62, 0.62)
        z = -0.13 - 0.41 * step + rng.uniform(-0.15, 0.15)
        y = 0.649 - 0.16 * step
        petal = f.at(x, z, rng.uniform(0, tau), lift=y)
        petal.quad(
            (-0.034, 0, 0),
            (0, 0.013, 0.028),
            (0.045, 0, 0.014),
            (0, 0.01, -0.028),
            rng.choice(("#fbc1cb", "#ffe5e6", "#db6880")),
        )

    # Cloud-pruned pine boughs frame the longer view through the moon gate.
    for x, z, s, rise in ((1.85, -5.26, 1, 0), (-2.21, -8.44, -1, 0.59)):
        branch(
            f,
            [
                (x, 0, z, 0.27),
                (x + s * 0.42, 1.3 + rise, z, 0.16),
                (x, 2.83 + rise, z, 0.12),
                (x - s * 0.37, 4.45 + rise, z, 0.043),
            ],
            6,
        )
        for i in range(5):
            dx = s * (-1 if i % 2 else 1) * (1.24 - i * 0.21)
            h = 1.35 + 0.68 * i + rise
            a, b = x + s * (0.41 - i * 0.17), z + 0.54 * sin(i * 2.7)
            branch(
                f, [(a, h, z, 0.083), (a + dx * 0.67, h + 0.12, b, 0.055), (a + dx, h + 0.39, b, 0.021)], 4
            )
            for j in range(5):
                angle = tau * j / 5
                center = f.p(a + dx + 0.56 * cos(angle), h + rng.uniform(0.31, 0.59), b + 0.45 * sin(angle))
                f.m.crown(
                    *center,
                    rng.uniform(0.55, 0.91),
                    0.78,
                    rng.choice(("#295941", "#386947", "#407c53", "#567d52")),
                    5,
                    angle,
                )


def garden_wall(f):
    """One continuous wall, centred on the opening between two lattice windows."""
    opening(f, True)
    for s in (-1, 1):
        opening(f.at(s * HALF_BAY * 2, 0), False)
        end = s * HALF_BAY * 3
        f.quad((end, 0, -0.24), (end, 0, 0.24), (end, EAVE, 0.24), (end, EAVE, -0.24), "#ece3d1")
    f.box(0, 0.25, 0, HALF_BAY * 6, 0.5, 0.56, "#6d6660")
    f.box(0, 0.53, 0, HALF_BAY * 6, 0.08, 0.59, "#91877a")
    f.box(0, 0.32, 0.23, 1.36, 0.64, 1.13, "#aba398")
    framed_walk(f)
    tiled_eaves(f)
    plaque(f)
    rng = Random(184)
    for s in (-1, 1):
        flowering_tree(f, rng, s)
