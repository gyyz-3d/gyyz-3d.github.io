"""The two classroom fronts overlooking each badminton courtyard."""

from itertools import pairwise
from math import pi
from random import Random

WIDTH = 44.5
BAY = WIDTH / 8
FLOOR = 3.66
BRICK = "#d88661"
FRAME = "#1c3041"
BASKETS = (-14.44, 0, 14.44)


def _window_box(f, x, rng):
    """A raised timber tub with slender legs and a folded crown of foliage."""
    f.face(x, 0.83, 1.91, 1.57, 0.63, "#bd633f")
    for y in (0.71, 0.93):
        f.face(x, y, 1.932, 1.57, 0.034, "#85442c")
    f.face(x, 1.117, 1.94, 1.62, 0.082, "#e79459")
    for side in (-1, 1):
        u = x + side * 0.785
        f.quad(
            (u, 0.515, 1.30),
            (u, 0.515, 1.91),
            (u, 1.145, 1.91),
            (u, 1.145, 1.30),
            "#803e2c",
        )
        f.face(u - side * 0.055, 0.43, 1.89, 0.075, 0.22, "#79412d")
    a, b = (x - 0.785, 1.145, 1.91), (x + 0.785, 1.145, 1.91)
    c, d = (x + 0.785, 1.145, 1.30), (x - 0.785, 1.145, 1.30)
    left = (x - 0.36, rng.uniform(1.33, 1.60), 1.68)
    right = (x + 0.39, rng.uniform(1.37, 1.56), 1.58)
    f.quad(a, left, right, b, "#35573e")
    f.quad(d, left, right, c, "#69924d")
    f.tri(a, d, left, "#527a3b")
    f.tri(b, c, right, "#426d3e")


def _glass_front(f, rng):
    # A low reflection of the blue courts runs through the bottom of the glazing.
    f.face(0, 1.82, 1.23, WIDTH, 3.04, "#25495a")
    f.face(0, 0.94, 1.25, WIDTH, 0.77, "#325879")
    f.face(0, 2.71, 1.30, WIDTH, 0.084, FRAME)
    f.tile(0, 0.321, 2.09, WIDTH, 1.73, "#b2a999")
    for j in range(8):
        x = (j - 3.5) * BAY
        u = x + rng.uniform(-2.54, 0.11)
        f.tri(
            (u, rng.uniform(1.4, 2.0), 1.27),
            (u + 1.11, 3.33, 1.27),
            (u + 2.39, 3.33, 1.27),
            "#315969",
        )
        for k in (-1, 0, 1):
            f.face(x + 1.34 * k, 1.82, 1.32, 0.087 if k else 0.14, 3.04, FRAME)
        f.face(x + 0.11, 1.48, 1.36, 0.043, 0.54, "#92a7aa")
        _window_box(f, x + (1.58 if j < 4 else -1.58), rng)
    # Fold the painted kerb over the edge of the existing floor slab.
    a = WIDTH / 2
    f.quad(
        (-a, 0.345, 2.89),
        (a, 0.345, 2.89),
        (a, 0.276, 3.08),
        (-a, 0.276, 3.08),
        "#302f32",
    )
    f.face(0, 0.226, 3.08, WIDTH, 0.10, "#26282a")
    for j in range(16):
        u = (j - 7.5) * BAY / 2
        f.quad(
            (u - 0.67, 0.367, 2.89),
            (u + 0.67, 0.367, 2.89),
            (u + 0.67, 0.298, 3.08),
            (u - 0.67, 0.298, 3.08),
            "#ffc445",
        )


def _lockers(f, x, y):
    # Inset doors leave a thin silver rim around the cabinet and between columns.
    f.face(x, y + 0.93, -1.98, 5.64, 1.81, "#9caeaf")
    f.tile(x, y + 1.835, -2.32, 5.64, 0.68, "#7a8f98")
    for u in (x - 2.82, x + 2.82):
        f.quad(
            (u, y, -2.66),
            (u, y, -1.98),
            (u, y + 1.835, -1.98),
            (u, y + 1.835, -2.66),
            "#39536a",
        )
    for j in range(5):
        f.face(
            x + (j - 2) * 1.12,
            y + 0.93,
            -1.95,
            1.055,
            1.72,
            "#326299" if j % 2 else "#305784",
        )
    for h in (0.63, 1.23):
        f.face(x, y + h, -1.92, 5.64, 0.045, "#a2b4be")


def _trailing(f, x, y, rng):
    """Fold the shrub over the brickwork with a broken, trailing lower edge."""
    f.face(x, y + 0.43, 2.88, 5.96, 1.19, "#a86045")
    # Fan the lower surface back into the shaded centre of the planter.
    base = (x, y + 0.34, 2.79)
    prev = None
    for i in range(8):
        u = x + (i - 3.5) * 0.94
        high = rng.uniform(1.26, 1.73)
        low = rng.uniform(-0.17, 0.36) if i % 2 else rng.uniform(0.26, 0.68)
        depth = rng.uniform(3.21, 3.51)
        if i in (0, 7):
            high, low, depth = 1.06, 0.61, 2.94
        strip = (
            (u, y + 0.96, 2.61),
            (u + rng.uniform(-0.2, 0.2), y + high, depth - 0.1),
            (u + rng.uniform(-0.32, 0.32), y + low, depth),
        )
        if i in (1, 3, 5):
            # Separate leaf tips hang below the main mass over the parapet.
            a, b, c = strip[2]
            f.tri(
                (a - 0.31, b + 0.49, c), (a + 0.27, b + 0.43, c),
                (a - 0.12, b - 0.28 - 0.09 * i, c - 0.2),
                ("#89b34f", "#67943d", "#366136"),
            )
        if prev:
            f.quad(
                prev[0], strip[0], strip[1], prev[1], rng.choice(("#89aa49", "#729949"))
            )
            f.tri(
                prev[1],
                strip[1],
                strip[2],
                rng.choice(("#58883e", "#699542", "#4d7d3a")),
            )
            f.tri(
                prev[1],
                strip[2],
                prev[2],
                rng.choice(("#47753a", "#548241", "#58883e")),
            )
            f.tri(prev[2], strip[2], base, "#365e38")
        prev = strip


def _balcony(f, level, rng, *, west):
    y = level * FLOOR
    f.face(0, y + 1.67, -2.685, WIDTH, 3.34, "#e4dac8")
    f.face(0, y + 0.38, 2.83, WIDTH, 1.28, BRICK)
    f.tile(0, y + 1.02, 2.49, WIDTH, 0.68, "#c27c58")
    f.face(0, y + 1.31, 2.65, WIDTH, 0.079, "#b3bdc2")
    f.face(0, y + 0.96, 2.86, WIDTH, 0.13, "#f1d5a5")
    f.face(0, y + 0.84, 2.85, WIDTH, 0.11, "#874236")
    f.tile(0, y + 1.35, 2.61, WIDTH, 0.08, "#f0f2e9")
    for side in (-1, 1):
        for x in (4.7, 7.2, 9.7, 18.6, 21.1):
            f.face(side * x, y + 1.155, 2.61, 0.059, 0.30, "#919da2")
    for x in (-14.44, -7.22, 0, 7.22, 14.44):
        f.face(x, y + 1.34, -2.64, 0.96, 2.64, "#263f4f")
        if west:
            # Blue classroom signs seen in the west court. Omit unverified numbers.
            f.face(x, y + 2.93, -2.61, 0.87, 0.34, "#336799")
            f.face(x, y + 2.93, -2.59, 0.52, 0.067, "#e1edf4")
    for x in BASKETS:
        _trailing(f, x, y, rng)
    if level < 4:
        for x in (-18.05, 3.61, 18.05) if level % 2 else (-10.83, -3.61, 10.83):
            _lockers(f, x, y)


def _raised_walk(f):
    """The open side has displays and exposed fire pipes above the raised path."""
    f.face(0, 2.04, -2.685, WIDTH, 2.6, "#928880")
    f.face(0, 3.0, -2.66, WIDTH, 0.66, "#705f59")
    f.face(0, 3.10, 1.43, WIDTH, 0.09, "#963934")
    f.tile(0, 3.145, 1.38, WIDTH, 0.10, "#ac4435")
    for i in range(8):
        x = (i - 3.5) * BAY
        f.face(x, 3.22, 1.39, 0.075, 0.24, "#662d29")
        f.tile(x, 3.31, 0.41, 1.38, 0.22, "#fffbea")
    for i in range(-2, 3):
        x = i * 7.22
        f.face(x, 1.72, -2.62, 1.10, 2.91, "#253b47")
        f.face(x, 2.61, -2.59, 0.89, 0.83, "#456f76")
    for x in (-10.83, 10.83):
        f.beam(x, 2.19, -2.64, 4.31, 1.26, 0.26, "#91402e")
        f.face(x, 2.08, -2.36, 4.18, 0.96, "#efe5cf")
        for j in range(-2, 3):
            f.face(
                x + j * 0.8, 2.12, -2.34, 0.63, 0.65, "#afbbbb" if j % 2 else "#c49675"
            )


def courtyard_gallery(f, index, wing):
    """Dress an existing eight-bay gallery, with +z facing the courts."""
    if not f.detail:
        for level in range(1, 5):
            for x in BASKETS:
                f.face(x, level * FLOOR + 0.79, 3.03, 6.31, 1.27, "#568243")
        return

    # The brick fascia hides the edge of the gallery roof in the courtyard.
    f.face(0, 5 * FLOOR + 0.095, 2.90, WIDTH, 0.75, BRICK)
    f.tile(0, 5 * FLOOR + 0.47, 2.74, WIDTH, 0.32, "#bb7553")
    rng = Random(509 + 2 * index + wing)
    if wing == 0:
        _glass_front(f, rng)
    else:
        _raised_walk(f)
    for level in range(1, 5):
        _balcony(f, level, rng, west=index == 0)


def end_gallery(f, side):
    """Offset corridor landings seen across the courts, with a through passage below."""
    # The inner stair rises in two flights. Keep the terrace above the link clear.
    w = 22.08
    f.tile(0, 0.303, 0, w, 6.25, "#b6a795")
    for x in (-8.8, -3, 3, 8.8):
        f.box(x, 1.78, 1.51, 0.49, 3.39, 0.51, "#dfd1bd")
    f.face(0, 10.78, -1.6, w, 14.76, "#c46e53")
    f.face(0, 10.90, -1.56, w, 14.68, "#ece1cf")
    f.tile(0, 18.32, 0, w, 5.77, "#bab3a6")
    f.tile(0, 17.97, 0, w, 5.77, "#ddd0c3")
    for s in (-1, 1):
        f.face(0, 18.34, s * 2.89, w, 0.84, BRICK)
        f.tile(0, 18.76, s * 2.79, w, 0.22, "#efceb4")
    # Build a single profile for the parapet, slab and handrail.
    runs = [(-11.04, 0), (-5, 0), (-2.6, 0.54), (2.6, 0.54), (5, 1.08), (11.04, 1.08)]
    for level in range(1, 5):
        y = level * FLOOR
        f.face(0, y + 0.2, -2.89, w, 1.14, "#b3604a")
        f.tile(0, y - 0.31, -2.24, w, 1.31, "#bcb5af")
        f.tile(0, y + 0.78, -2.24, w, 1.31, "#cd785f")
        for x in (-7.37, 0, 7.37):
            f.face(x, y + 2.58, -1.63, 4.66, 1.21, "#426170")
            if f.detail:
                f.face(x, y + 2.79, -1.52, 4.66, 0.74, "#304c59")
                f.face(x, y + 2.79, -1.49, 0.069, 0.75, "#bfd1c6")
        if f.detail:
            f.face(-3.69 * side, y + 1.42, -1.53, 1.26, 2.33, FRAME)
            f.face(3.52 * side, y + 1.98, -1.53, 1.18, 2.31, FRAME)
            f.face(0, y + 1.89, -1.5, 4.34, 0.93, "#984f3b")
            f.face(0, y + 1.86, -1.46, 4.21, 0.76, "#efe9dc")
        for (l, a), (r, b) in pairwise(runs):
            l, r = l * side, r * side
            u, v = y + a, y + b
            f.quad((l, u, -1.6), (r, v, -1.6), (r, v, 2.87), (l, u, 2.87), "#d6c9b6")
            f.quad(
                (l, u - 0.3, 2.87),
                (r, v - 0.3, 2.87),
                (r, v + 0.95, 2.87),
                (l, u + 0.95, 2.87),
                BRICK,
            )
            if f.detail:
                f.quad(
                    (l, u - 0.3, -1.6),
                    (r, v - 0.3, -1.6),
                    (r, v - 0.3, 2.87),
                    (l, u - 0.3, 2.87),
                    "#e3d9c9",
                )
                f.quad(
                    (l, u + 1.21, 2.77),
                    (r, v + 1.21, 2.77),
                    (r, v + 1.29, 2.77),
                    (l, u + 1.29, 2.77),
                    "#afbbc1",
                )
                f.face(l, u + 1.07, 2.78, 0.062, 0.32, "#afbbc1")
        if f.detail:
            _trailing(f, -7.53 * side, y, Random(662 + level + side))


def _rail(f, start, end, z, height, rise=0):
    """White handrail and pickets, including the sloped rails on the two flights."""
    a, b = height + 1.04, height + 1.04 + rise
    f.quad(
        (start, a - 0.06, z),
        (end, b - 0.06, z),
        (end, b + 0.04, z),
        (start, a + 0.04, z),
        "#f8f4eb",
    )
    f.quad(
        (start, a + 0.04, z - 0.06),
        (end, b + 0.04, z - 0.06),
        (end, b + 0.04, z + 0.06),
        (start, a + 0.04, z + 0.06),
        "#fffcf2",
    )
    n = max(1, round(abs(end - start) / (0.31 if f.detail else 2.0)))
    for j in range(n):
        t = j / n
        f.face(
            start + (end - start) * t,
            height + rise * t + 0.48,
            z,
            0.062,
            1.04,
            "#fffaf2",
        )


def terrace(f, *, wrap):
    """A high path along the middle wing with two flights parallel to the wall."""
    low, high = 0.255, 1.74
    z0, z1 = 8.87, 10.32
    mid, landing, run = (z0 + z1) / 2, 2.82, 3.55
    # The central landing projects in front of a continuous retaining wall.
    f.box(0, high / 2, (11.11 + z1) / 2, 45.8, high, 11.11 - z1, "#8e9ba2")
    f.box(0, high / 2, mid, 2 * landing, high, z1 - z0, "#99a7ab")
    _rail(f, -landing, landing, z0 + 0.06, high)
    for s in (-1, 1):
        _rail(f, landing * s, 22.9 * s, z1 + 0.055, high)
        _rail(f, landing * s, (landing + run) * s, z0 + 0.06, high, low - high)
        if wrap:
            # The white guard turns onto the short side of the courtyard.
            end = f.at(22.9 * s, z1, pi / 2)
            end.box(-2.78, high / 2, -0.72 * s, 5.56, high, 1.44, "#89969c")
            _rail(end, -5.56, 0, -0.05 * s, high)
        n = 10 if f.detail else 3
        depth, rise = run / n, (high - low) / n
        for i in range(n):
            x = (landing + (i + 0.5) * depth) * s
            y = high - i * rise
            f.tile(x, y, mid, depth, z1 - z0, "#d7d5cb")
            off = x + s * depth / 2
            f.quad(
                (off, y - rise, z0),
                (off, y, z0),
                (off, y, z1),
                (off, y - rise, z1),
                "#898d8d",
            )
            f.face(x, (y + low) / 2, z0, depth, y - low, "#99a7ab")
            if f.detail:
                f.tile(off - s * 0.045, y + 0.012, mid, 0.058, z1 - z0, "#faf6ed")
        if f.detail:
            f.face((landing + run) * s, low + 0.51, z0 + 0.06, 0.083, 1.12, "#f9f7f1")
    if f.detail:
        # The grey masonry courses continue across the sloping stair cheeks.
        for j in range(1, 6):
            y = low + (high - low) * j / 6
            half = landing + run * (1 - j / 6)
            f.face(0, y, z1 - 0.02, 45.8, 0.023, "#748288")
            f.face(0, y, z0 - 0.02, 2 * half, 0.023, "#78868c")
            for x in (-1.84, 0, 1.84):
                f.face(
                    x + (-1) ** j * 0.46, y + 0.124, z0 - 0.02, 0.021, 0.225, "#849197"
                )
    # Down from the high walkway to the covered ground-floor passage.
    rise = (high - 0.30) / 8
    for k in range(8):
        y = high - rise * k
        f.tile(0, y, 11.25 + k * 0.28, 44.5, 0.28, "#cec7ba")
        f.face(0, y - rise / 2, 11.39 + k * 0.28, 44.5, rise, "#a7a197")
