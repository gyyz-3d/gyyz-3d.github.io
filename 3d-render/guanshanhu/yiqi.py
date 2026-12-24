"""Yiqi Pavilion in its own wooded clearing. The entry looks towards local +z.

The number of bays, dimensions and planting are estimates from the lawn view.
"""

from itertools import pairwise
from math import cos, pi, sin, sqrt, tau
from random import Random

from facade import Frame
from mesh import ring, tint

from .garden_gate import branch

TIMBER = "#65321e"
RAIL = "#8a4828"
SHADOW = "#402421"
GREY = "#645f63"
STONE = "#ada692"
BAY = 2.16
APOTHEM = BAY * sqrt(3) / 2


def _turned(f, profile, count):
    """Joined mouldings on a round post or finial."""
    previous = None
    for y, radius, color in profile:
        rim = ring(*f.p(0, y, 0), radius, count)
        if previous:
            f.m.band(previous, rim, color)
        previous = rim


def _roof_point(u, r, lift=0):
    # Each section runs from the centre to one of the six eave lines.
    y = 4.87 - 1.78 * r + 0.56 * r * r + 0.24 * u**6 * r**3
    return 1.54 * u * r, y + lift, 1.54 * sqrt(3) * r


def _tile(f, low, high, rng):
    """Round cover tiles over grey pans. Broken highlights pick out each lap."""
    mid = (low + high) / 2
    width = high - low

    def cross(r):
        return [
            _roof_point(mid + s * width, r, y * r**0.67)
            for s, y in (
                (-0.5, 0),
                (-0.26, 0.01),
                (-0.17, 0.056),
                (0, 0.074),
                (0.17, 0.056),
                (0.26, 0.01),
                (0.5, 0),
            )
        ]

    row = cross(0.04)
    for i in range(9):
        end = cross(0.04 + 0.109 * (i + 1))
        tone = rng.choice(("#a5a19c", "#9a9996", "#aba8a1", "#999692"))
        for j, amount in enumerate((0.34, 0.21, 0, 0.08, 0.38, 0.34)):
            shade = tint(tone, "#353744", amount)
            dark = tint(shade, "#2d2b30", 0.39)
            f.quad(row[j], end[j], end[j + 1], row[j + 1], (dark, shade, shade, dark))
        row = end
    nose = _roof_point(mid, 1.026, -0.047)
    for a, b in pairwise(row):
        f.tri(a, b, nose, ("#979693", "#949493", "#4c4c54"))
    f.tri(row[0], row[-1], _roof_point(mid, 1.018, -0.104), "#78777a")


def _roof(f):
    rng = Random(1912)
    count = 16 if f.detail else 4
    for i in range(6):
        side = f.at(0, 0, i * tau / 6)
        for j in range(count):
            u, v = 2 * j / count - 1, 2 * (j + 1) / count - 1
            a, b = _roof_point(u, 1), _roof_point(v, 1)
            c, d = _roof_point(u, 1, -0.158), _roof_point(v, 1, -0.158)
            side.quad(a, b, d, c, TIMBER)
            if not f.detail:
                side.tri((0, 4.87, 0), a, b, "#888584")
                continue
            _tile(side, u, v, rng)
            side.quad(_roof_point(u, 1.002, -0.13), _roof_point(v, 1.002, -0.13), d, c, RAIL)
            # Timber soffit with a narrow projecting rafter under every other course.
            side.tri((0, 4.55, 0), c, d, "#5a3026" if j % 2 else "#713c28")
            if j % 2 == 0:
                side.quad(
                    _roof_point(u, 1, -0.2),
                    _roof_point(u + 0.042, 1, -0.2),
                    _roof_point(u + 0.042, 0.68, -0.11),
                    _roof_point(u, 0.68, -0.11),
                    SHADOW,
                )
        if not f.detail:
            continue
        # Sweep the hip cap upwards and beyond the outermost drip tile.
        hip = side.at(0, 0, tau / 6)
        last = None
        for j in range(15):
            r = 0.054 + 0.076 * j
            y = _roof_point(1, r)[1] + 0.1 + 0.28 * max(0, (r - 0.965) / 0.153) ** 2
            w = 0.099 if r < 1 else 0.099 - 0.61 * (r - 1)
            row = [
                hip.p(3.08 * r, y + dy * w, z * w)
                for z, dy in ((-1, -1.15), (-1, 0.15), (-0.57, 0.71), (0.57, 0.71), (1, 0.15), (1, -1.15))
            ]
            if last:
                for k, color in enumerate((GREY, "#8f8a83", "#bbb9aa", "#969593", GREY, "#474249")):
                    f.m.quad(last[k - 1], row[k - 1], row[k], last[k], color)
            last = row
        for k in range(1, len(last) - 1):
            f.m.tri(last[0], last[k], last[k + 1], GREY)
    if f.detail:
        _turned(
            f,
            [
                (4.72, 0.26, GREY),
                (4.87, 0.245, GREY),
                (4.92, 0.264, "#918c82"),
                (5.01, 0.128, GREY),
                (5.06, 0.12, "#918c82"),
                (5.09, 0.163, "#595659"),
                (5.19, 0.152, GREY),
                (5.26, 0.077, "#8c867b"),
                (5.43, 0.009, GREY),
            ],
            14,
        )
    else:
        f.m.cyl(*f.p(0, 5.01, 0), 0.113, 0.6, GREY, 5)


def _bench(f):
    """Five linked benches with curved backrest spindles and an open lower rail."""
    f.box(0, 0.862, 0, 1.99, 0.12, 0.41, TIMBER)
    f.box(0, 1.505, 0.211, 2.23, 0.095, 0.135, RAIL)
    if not f.detail:
        return
    for x in (-0.74, 0, 0.74):
        f.box(x, 0.617, 0, 0.101, 0.39, 0.18, SHADOW)
        f.box(x, 0.785, 0, 0.19, 0.09, 0.36, RAIL)
    f.box(0, 0.757, -0.16, 1.96, 0.059, 0.059, "#844328")
    for j in range(4):
        f.box(0, 0.932, (j - 1.5) * 0.102, 1.985, 0.035, 0.097, RAIL if j % 2 else "#995638")
    for i in range(-5, 6):
        x = i * 0.181
        last = None
        for y, z, w in [
            (0.94, 0.114, 0.031),
            (1.06, 0.115, 0.025),
            (1.25, 0.223, 0.024),
            (1.38, 0.244, 0.021),
            (1.475, 0.21, 0.032),
        ]:
            row = [f.p(x + a * w, y, z + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if last:
                f.m.band(last, row, RAIL if i % 2 else TIMBER)
            last = row
    f.box(0, 1.556, 0.211, 2.25, 0.026, 0.108, "#ae6743")


def _hexagon(f, radius, low, high, color):
    bottom, top = [
        [f.p(radius * cos(i * tau / 6), y, radius * sin(i * tau / 6)) for i in range(6)]
        for y in (low, high)
    ]
    f.m.band(bottom, top, color)
    for j in range(2, 6):
        f.m.tri(top[0], top[j], top[j - 1], color)


def _pavilion(f):
    # The regular hexagon has a side parallel to the first tread.
    _hexagon(f, 2.493, -0.011, 0.413, STONE)
    for i in range(6):
        side = f.at(0, 0, i * tau / 6)
        post = side.at(BAY / 2, APOTHEM)
        side.box(0, 3.346, APOTHEM, 2.25, 0.232, 0.212, TIMBER)
        if i:
            _bench(side.at(0, APOTHEM - 0.088))
        if not f.detail:
            post.box(0, 1.932, 0, 0.22, 3.04, 0.22, TIMBER, cap_bottom=False, cap_top=False)
            continue
        _turned(
            post,
            [
                (0.406, 0.187, GREY),
                (0.472, 0.188, GREY),
                (0.501, 0.164, "#c2b19c"),
                (0.55, 0.169, "#837568"),
                (0.596, 0.139, "#bfa890"),
                (0.612, 0.146, SHADOW),
                (0.68, 0.145, TIMBER),
                (0.704, 0.125, "#9c5434"),
                (0.746, 0.115, TIMBER),
                (3.031, 0.113, "#804127"),
                (3.086, 0.13, RAIL),
                (3.122, 0.162, TIMBER),
                (3.231, 0.17, SHADOW),
                (3.411, 0.143, TIMBER),
            ],
            14,
        )
        # Paired corbels carry the eaves out beyond the posts.
        side.box(0, 3.211, APOTHEM, 2.17, 0.053, 0.243, RAIL)
        side.box(0, 3.484, APOTHEM, 2.23, 0.082, 0.284, RAIL)
        for sign in (-1, 1):
            for j in range(3):
                w = 0.197 + j * 0.124
                side.box(sign * (1.03 - w / 2), 3.005 + j * 0.07, APOTHEM, w, 0.077, 0.13, TIMBER)
        arm = post.at(0, 0, tau / 6)
        for j, w in enumerate((0.33, 0.57, 0.82)):
            arm.box(0.22 * w, 3.407 + 0.11 * j, 0, w, 0.119, 0.199, RAIL if j == 1 else TIMBER)
        # Limestone cap and joints in the raised foundation.
        side.box(0, 0.38, 2.133, 2.493, 0.071, 0.113, "#c9bdac")
        for j in range(-2, 3):
            side.face(0.488 * j, 0.192, 2.163, 0.482, 0.298, "#ab9f8c" if j % 2 else "#b9ab97")
    if f.detail:
        _hexagon(f, 2.369, 0.407, 0.435, "#856449")
        for j in range(-10, 11):
            z = j * 0.19
            half = 2.36 - (abs(z) + 0.094) / sqrt(3)
            f.tile(0, 0.44, z, half * 2, 0.184, "#a27854" if j % 3 else "#987256")
        # Only the frame and colour of the tablet can be made out.
        f.box(0, 3.229, 2.016, 1.41, 0.399, 0.068, "#a96c37")
        f.face(0, 3.229, 2.055, 1.35, 0.353, "#622b1a")
        f.face(0, 3.229, 2.06, 1.295, 0.305, "#76371e")
    for i in range(2):
        y = 0.288 - i * 0.122
        f.box(0, y / 2, 2.325 + 0.331 * i, 1.748, y, 0.332, STONE)
        if f.detail:
            f.box(0, y, 2.338 + 0.331 * i, 1.81, 0.03, 0.351, "#c9bdab")
    _roof(f)


def _path_x(t):
    return -1.65 * sin(tau * t) * sin(tau * t / 2) - t**2


def _path_point(t, offset, y):
    # Offset along the normal to keep both margins continuous on the bends.
    slope = (_path_x(t + 0.001) - _path_x(t - 0.001)) / 0.022
    dx = offset / sqrt(1 + slope * slope)
    return _path_x(t) + dx, y, 2.8 + 11 * t - slope * dx


def _pebble(f, rng, t, offset):
    x, y, z = _path_point(t, offset, 0.056)
    size = rng.uniform(0.022, 0.035)
    a = rng.random() * tau
    color = rng.choice(("#f1ead9", "#cbbda7", "#ffead3", "#b8b1a4", "#7c7469"))
    edge = ring(*f.p(x, y, z), size, 5, a)
    for j in range(5):
        f.m.tri(edge[j], edge[j - 1], f.p(x + 0.006, y + 0.02, z), (color, color, "#f6efdf"))


def _path(f):
    rng = Random(1057)
    count = 25 if f.detail else 13
    for i in range(count):
        a, b = i / count, (i + 1) / count
        f.quad(
            _path_point(a, -0.705, 0.05),
            _path_point(b, -0.705, 0.05),
            _path_point(b, 0.705, 0.05),
            _path_point(a, 0.705, 0.05),
            "#a69886" if f.detail else "#b4ae9f",
        )
        if f.detail:
            for edge in (-0.705, 0.705):
                f.quad(
                    _path_point(a, edge, -0.015),
                    _path_point(b, edge, -0.015),
                    _path_point(b, edge, 0.05),
                    _path_point(a, edge, 0.05),
                    "#867a66",
                )
        if not f.detail:
            continue
        # Slabs have a pale chamfer above the darker, irregular aggregate.
        shade = rng.choice(("#696770", "#636468", "#77787a", "#676775", "#797572"))
        base, top = [
            [
                f.p(*_path_point(t, x, y))
                for t, x in ((a + inset, -w), (a + inset, w), (b - inset, w), (b - inset, -w))
            ]
            for inset, w, y in ((0.0026, 0.564, 0.045), (0.0034, 0.553, 0.076))
        ]
        f.m.band(base, top, "#817d7b")
        shine = tint(shade, "#bddafa", rng.uniform(0.1, 0.28))
        f.m.quad(*reversed(top), (shade, shine, shine, shade))
        for j in range(8):
            for side in (-1, 1):
                for row in (0.601, 0.665):
                    t = a + (j + rng.uniform(0.39, 0.62)) / (8 * count)
                    _pebble(f, rng, t, side * (row + rng.uniform(-0.007, 0.007)))
        for j in range(19):
            _pebble(f, rng, b - 0.0007, (j - 9) * 0.059 + rng.uniform(-0.007, 0.007))
    f.quad(
        _path_point(1, -0.705, -0.024),
        _path_point(1, 0.705, -0.024),
        _path_point(1, 0.705, 0.05),
        _path_point(1, -0.705, 0.05),
        "#867a66",
    )


def _shade(f, w, d, color):
    edge = [(w * cos(i * tau / 15), 0.019, d * sin(i * tau / 15)) for i in range(15)]
    for i, point in enumerate(edge):
        f.tri(point, edge[i - 1], (0, 0.021, 0), ("#a4c574", "#a4c574", color))


def _table(f):
    """Weathered stone slab and low seats to the left of the approach."""
    f.box(0, 0.815, 0, 1.33, 0.14, 0.98, "#9b8c75")
    if not f.detail:
        f.box(0, 0.382, 0, 0.68, 0.76, 0.51, "#79674d")
    else:
        _shade(f, 1.76, 1.43, "#5b513a")
        f.tile(0, 0.889, 0, 1.304, 0.95, "#cbb799")
        for side in (-1, 1):
            f.box(0.38 * side, 0.38, 0, 0.19, 0.744, 0.664, "#877560")
            f.box(0.38 * side, 0.697, 0, 0.28, 0.1, 0.806, "#75634c")
            f.box(0.38 * side, 0.083, 0, 0.343, 0.156, 0.854, "#96846a")
    for j in range(4):
        seat = f.at(0, 0, j * tau / 4).at(0, 0.963 if j % 2 == 0 else 1.19)
        seat.box(0, 0.408, 0, 0.54, 0.099, 0.41, "#ad9b7d")
        if f.detail:
            seat.box(0, 0.18, 0, 0.326, 0.36, 0.283, "#807158")
            seat.box(0, 0.087, 0, 0.372, 0.116, 0.326, "#938167")
            seat.tile(0, 0.46, 0, 0.51, 0.39, "#bfad8f")


def _tree(f, h, spread, seed):
    """Whitewashed bases, dark tapering trunks and tiers of spreading foliage."""
    rng = Random(seed)
    if not f.detail:
        f.m.cyl(*f.p(0, 0.29 * h, 0), 0.144, 0.58 * h, "#47382e", 4)
        for j in range(2):
            f.m.crown(
                *f.p(0, (0.58 + 0.234 * j) * h, 0),
                spread * (1 - 0.35 * j),
                0.36 * h,
                "#235441" if j == 0 else "#477047",
                4,
                seed,
            )
        return
    _shade(f, 0.88, 0.65, "#453b29")
    lean = rng.uniform(-0.27, 0.29)
    scale = h / 9
    last = None
    for y, r, tone in [
        (-0.05, 0.29, "#c2b698"),
        (0.23, 0.211, "#dfd8bf"),
        (1.34, 0.167, "#ede9d9"),
        (1.42, 0.17, "#e6dfce"),
        (2.6, 0.16, "#493327"),
        (0.68 * h, 0.131, "#48342a"),
        (0.98 * h, 0.035, "#69503a"),
    ]:
        x = lean * y / h
        rim = [
            f.p(x + r * scale * cos(a), y + (0.045 * sin(7 * a) if y == 1.42 else 0), r * scale * sin(a))
            for a in [i * tau / 10 for i in range(10)]
        ]
        if last:
            f.m.band(last, rim, tone)
        last = rim
    for j in range(18):
        yaw = j * 2.4 + rng.uniform(-0.12, 0.12)
        t = 0.41 + 0.031 * j
        arm = f.at(lean * t, 0, yaw, lift=t * h)
        w = spread * (0.79 - 0.029 * j)
        drop = w * rng.uniform(0.04, 0.31)
        branch(
            arm,
            [
                (0, 0, 0, 0.067),
                (0.38 * w, -drop, 0.04, 0.042),
                (0.78 * w, -drop * 0.62, 0.025, 0.027),
                (w, 0.11, 0, 0.009),
            ],
            5,
        )
        for k in range(4):
            x = w * (0.38 + 0.154 * k)
            z = (1 if k % 2 else -1) * 0.18 * w
            y = -drop * (1 - 0.26 * k)
            green = rng.choice(("#20483d", "#2c6245", "#3c6548", "#2f5942", "#51804c"))
            tip = tint(green, "#eada75", 0.38)
            arm.m.crown(*arm.p(x, y, z), w * 0.31, 0.51 * w, green, 5, j)
            for n in range(5):
                sprig = arm.at(x, z, n * 2.4, lift=y)
                end = w * rng.uniform(0.31, 0.47)
                for side in (-1, 1):
                    sprig.tri(
                        (0, 0, 0), (end * 0.62, 0.06, side * 0.146), (end, -0.146, 0), (green, tip, green)
                    )
                    sprig.tri(
                        (end * 0.46, 0, 0),
                        (end * 0.71, 0.036, side * 0.08),
                        (end * 1.13, -0.23, side * 0.13),
                        (green, green, tip),
                    )
    f.m.crown(*f.p(lean, h * 0.93, 0), spread * 0.36, 0.18 * h, "#466d43", 6)


def _grove(f):
    # Feather the raised grass into the shared campus ground around the clearing.
    rim = [
        (-8.71, -3.64),
        (-5.72, -4.79),
        (3.43, -4.79),
        (5.76, -2.75),
        (5.76, 9.3),
        (3.37, 13.97),
        (-5.84, 13.97),
        (-8.71, 11.46),
    ]
    top = [f.p(x, 0, z) for x, z in rim]
    low = [f.p(x + (0.21 if x > 0 else -0.21), -0.12, z if z > 12 else z - 0.19) for x, z in rim]
    f.m.band(low, top, "#a4c574")
    for i, point in enumerate(top):
        f.m.tri(point, top[i - 1], f.p(-1.3, 0, 4.78), ("#a4c574", "#a4c574", "#a5ad54"))
    # Frame the approach without putting a foreground trunk across the entrance.
    for i, (x, z, h, spread) in enumerate(
        [
            (-6.29, -1.42, 9.24, 1.98),
            (-3.66, -2.47, 7.61, 1.74),
            (2.97, -2.52, 8.69, 1.75),
            (4.32, 1.88, 7.53, 1.25),
            (-4.41, 2.85, 8.71, 2.03),
            (-7.32, 8.23, 8.3, 1.17),
            (-3.31, 8.79, 10.06, 2.23),
            (3.18, 6.56, 9.68, 2.18),
            (-1.86, -5.62, 10.15, 3.63),
            (2.36, -6.13, 11.46, 3.86),
            (-5.75, -7.4, 11.05, 3.51),
        ]
    ):
        _tree(f.at(x, z), h, spread, 683 + i)
    if not f.detail:
        return
    rng = Random(795)
    for x, z in [
        (-7.67, 0.63),
        (-5.36, -2.16),
        (-3.85, -1.3),
        (3.98, -0.68),
        (4.76, 2.84),
        (4.73, 3.53),
        (4.53, 4.41),
    ]:
        shrub = f.at(x, z)
        _shade(shrub, 0.98, 0.71, "#52662c")
        for j in range(24):
            r, a = 0.78 * (1 - j / 25), j * 2.4
            shrub.m.crown(
                *shrub.p(r * cos(a), 0.73 - 0.49 * r, r * sin(a)),
                0.346,
                0.57,
                rng.choice(("#5c7e39", "#5d8149", "#3e612b", "#70953f")),
                4,
                a,
            )
    for _ in range(670):
        x, z = rng.uniform(-8.6, 5.68), rng.uniform(-4.56, 13.65)
        if x * x + z * z < 6.45 or (z > 2.35 and abs(x - _path_x((z - 2.8) / 11)) < 1.11):
            continue
        tuft = f.at(x, z, rng.uniform(0, tau))
        for j in range(4):
            blade = tuft.at(0, 0, 2.4 * j)
            blade.tri(
                (-0.015, 0, 0),
                (0.015, 0, 0),
                (0.036, rng.uniform(0.059, 0.117), 0.055),
                ("#668345", "#829244", rng.choice(("#b7be68", "#ded175", "#9bb34d"))),
            )
        if rng.random() < 0.6:
            tuft.tri(
                (0, 0.017, 0),
                (0.081, 0.034, 0.042),
                (0.146, 0.016, -0.028),
                rng.choice(("#c79c56", "#b6773b", "#efbb4f", "#dfba73")),
            )


def build(m, detail):
    # Approximate position in the woodland between the library and Dezhong.
    f = Frame(m, detail, 205, 318, pi / 2, lift=0.09)
    _pavilion(f)
    _path(f)
    _table(f.at(-6.13, 5.29, -0.195))
    _grove(f)
