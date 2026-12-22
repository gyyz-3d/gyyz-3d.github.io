"""Li Duanfen in Bi Garden. Local +z faces the lawn."""

from itertools import pairwise
from math import cos, exp, hypot, sin, tau
from random import Random

from mesh import tint

DARK, BRONZE = "#27262b", "#575450"
PATINA, SHADE = "#45464a", "#363338"


def _surface(f, rings):
    """Join coloured rings. Keep the highlights continuous across triangle edges."""
    for lo, hi in pairwise(rings):
        for i in range(len(lo)):
            a, b, c, d = lo[i - 1], lo[i], hi[i], hi[i - 1]
            f.quad(a[0], b[0], c[0], d[0], (a[1], b[1], c[1], d[1]))
    # Cap both ends where a relief tapers away from the casting.
    for cap in (rings[0], rings[-1]):
        for i in range(2, len(cap)):
            f.tri(cap[0][0], cap[i - 1][0], cap[i][0], cap[i][1])


def _loft(f, profile, sides, shape=None):
    """Sections are centre, half width and depth, bronze tone at this height."""
    rings = []
    if not f.detail and len(profile) > 6:
        profile = [*profile[:-1:2], profile[-1]]
    for x, y, z, w, d, tone in profile:
        ring = []
        for j in range(sides):
            a = tau * j / sides
            u, v = x + w * sin(a), z + d * cos(a)
            if shape:
                ring.append(shape(u, y, v, a, tone))
            else:
                ring.append(((u, y, v), tone))
        rings.append(ring)
    _surface(f, rings)


def _cord(f, path, color=BRONZE, sides=6):
    """Relief following a stroke in the front plane, with variable radius."""
    rings = []
    for j, (x, y, z, r) in enumerate(path):
        a = path[max(0, j - 1)]
        b = path[min(len(path) - 1, j + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        scale = r / hypot(dx, dy)
        ring = []
        for k in range(sides):
            angle = tau * k / sides
            u = scale * sin(angle)
            ring.append(((x - dy * u, y + dx * u, z + r * cos(angle)), color))
        rings.append(ring)
    _surface(f, rings)


def _head(f):
    def contour(x, y, z, a, tone):
        # Eye sockets below a prominent brow, cheekbones flanking the nose.
        if cos(a) > 0:
            cheeks = exp(-(((abs(x) - 0.17) / 0.097) ** 2))
            hollow = exp(-(((y - 3.916) / 0.055) ** 2))
            z += cheeks * (0.052 * exp(-(((y - 3.81) / 0.088) ** 2)) - 0.018 * hollow)
            z += 0.044 * cheeks * exp(-(((y - 3.996) / 0.043) ** 2))
            tone = tint(tone, DARK, 0.58 * cheeks * hollow)
        # Slightly burnished temples and a cool rim on the crown.
        shine = max(0, sin(a + 0.56 + 0.43 * sin(y * 7))) ** 14
        return (x, y, z), tint(tone, "#b3bbc7", 0.71 * shine)

    _loft(
        f,
        [
            (0, 3.34, 0, 0.18, 0.2, DARK),
            (0, 3.43, 0.042, 0.205, 0.223, SHADE),
            (0, 3.48, 0.133, 0.2, 0.25, SHADE),
            (0, 3.54, 0.135, 0.239, 0.29, PATINA),
            (0, 3.6, 0.096, 0.265, 0.342, BRONZE),
            (0, 3.65, 0.065, 0.277, 0.373, BRONZE),
            (0, 3.7, 0.058, 0.288, 0.379, BRONZE),
            (0, 3.765, 0.042, 0.302, 0.38, BRONZE),
            (0, 3.81, 0.03, 0.312, 0.389, "#635f5b"),
            (0, 3.854, 0.021, 0.308, 0.403, BRONZE),
            (0, 3.89, 0.019, 0.302, 0.406, BRONZE),
            (0, 3.921, 0.015, 0.304, 0.411, BRONZE),
            (0, 3.96, 0.012, 0.308, 0.419, BRONZE),
            (0, 3.996, 0.01, 0.312, 0.435, BRONZE),
            (0, 4.025, 0.008, 0.318, 0.44, "#625f5d"),
            (0, 4.062, 0.002, 0.326, 0.428, BRONZE),
            (0, 4.116, -0.002, 0.328, 0.419, "#635f5a"),
            (0, 4.176, -0.008, 0.31, 0.394, "#696866"),
            (0, 4.226, -0.014, 0.278, 0.359, "#717072"),
            (0, 4.27, -0.017, 0.238, 0.303, "#76767b"),
            (0, 4.308, -0.022, 0.181, 0.226, "#838288"),
            (0, 4.331, -0.026, 0.115, 0.139, "#8c8b90"),
            (0, 4.34, -0.03, 0.049, 0.061, "#86868c"),
        ],
        42,
        contour,
    )

    # The forehead furrows fade towards the temples.
    for y, depth in ((4.086, 0.428), (4.133, 0.411)):
        _cord(
            f,
            [
                (i * 0.035, y - 0.004 * cos(i), depth - 0.0027 * i * i, 0.0045 - 0.00065 * abs(i))
                for i in range(-5, 6)
            ],
            PATINA,
            4,
        )

    # Bridge, tip and columella.
    _loft(
        f,
        [
            (0, 3.724, 0.413, 0.023, 0.03, DARK),
            (0, 3.743, 0.454, 0.038, 0.052, SHADE),
            (0, 3.767, 0.47, 0.054, 0.069, BRONZE),
            (0, 3.787, 0.474, 0.057, 0.075, "#797169"),
            (0, 3.811, 0.471, 0.049, 0.065, "#716b66"),
            (0, 3.87, 0.435, 0.041, 0.061, "#6d6662"),
            (0, 3.935, 0.422, 0.037, 0.042, BRONZE),
            (0, 3.98, 0.419, 0.046, 0.034, BRONZE),
            (0, 4.02, 0.415, 0.049, 0.023, BRONZE),
        ],
        14,
    )
    for s in (-1, 1):
        _loft(
            f,
            [
                (s * 0.054, 3.733, 0.423, 0.017, 0.031, DARK),
                (s * 0.054, 3.749, 0.444, 0.032, 0.049, PATINA),
                (s * 0.052, 3.772, 0.445, 0.035, 0.052, "#655f56"),
                (s * 0.041, 3.797, 0.439, 0.024, 0.033, BRONZE),
            ],
            10,
        )
        _cord(
            f,
            [
                (s * 0.031, 3.746, 0.48, 0.007),
                (s * 0.054, 3.75, 0.492, 0.012),
                (s * 0.076, 3.743, 0.472, 0.004),
            ],
            DARK,
        )
        _cord(
            f,
            [
                (s * 0.064, 3.783, 0.416, 0.008),
                (s * 0.104, 3.748, 0.425, 0.012),
                (s * 0.15, 3.711, 0.389, 0.013),
                (s * 0.181, 3.66, 0.353, 0.009),
                (s * 0.184, 3.61, 0.334, 0.004),
            ],
            PATINA,
        )
        _ear(f, s)
        _eye(f, s)

    # Thin lips under the moustache.
    for y, color, r in ((3.67, SHADE, 0.018), (3.653, DARK, 0.012), (3.632, BRONZE, 0.019)):
        _cord(
            f,
            [
                (i * 0.025, y - 0.009 * abs(i) / 4, 0.453 - 0.003 * i * i, r * (1.0 - abs(i) / 5))
                for i in range(-4, 5)
            ],
            color,
        )


def _ear(f, s):
    _loft(
        f,
        [
            (s * 0.29, 3.681, 0.078, 0.02, 0.022, PATINA),
            (s * 0.305, 3.72, 0.081, 0.036, 0.045, BRONZE),
            (s * 0.318, 3.79, 0.063, 0.047, 0.056, SHADE),
            (s * 0.331, 3.84, 0.043, 0.046, 0.054, DARK),
            (s * 0.333, 3.89, 0.038, 0.038, 0.04, PATINA),
            (s * 0.325, 3.912, 0.044, 0.022, 0.016, BRONZE),
        ],
        10,
    )
    _cord(
        f,
        [
            (s * x, y, z, r)
            for x, y, z, r in [
                (0.302, 3.85, 0.114, 0.013),
                (0.309, 3.884, 0.102, 0.019),
                (0.336, 3.899, 0.084, 0.023),
                (0.363, 3.883, 0.07, 0.02),
                (0.371, 3.837, 0.073, 0.018),
                (0.354, 3.786, 0.095, 0.014),
                (0.333, 3.742, 0.107, 0.013),
                (0.311, 3.722, 0.109, 0.009),
            ]
        ],
        "#65615b",
    )
    _cord(
        f,
        [
            (s * 0.319, 3.751, 0.125, 0.009),
            (s * 0.336, 3.798, 0.116, 0.014),
            (s * 0.332, 3.836, 0.1, 0.014),
            (s * 0.316, 3.859, 0.108, 0.008),
        ],
        BRONZE,
    )


def _eye(f, s):
    # Upper and lower lids wrap around the same narrow, slightly smiling eye.
    for height, arch, depth, radius, color in [
        (3.91, 0.003, 0.403, 0.023, "#242328"),
        (3.93, 0.018, 0.411, 0.012, SHADE),
        (3.922, 0.012, 0.409, 0.013, "#736a63"),
        (3.91, 0.008, 0.416, 0.007, DARK),
        (3.901, -0.009, 0.413, 0.014, "#676058"),
        (3.877, -0.012, 0.419, 0.007, SHADE),
        (3.871, -0.017, 0.419, 0.008, BRONZE),
    ]:
        row = []
        curvature = 0.019 if height < 3.9 else 0.029
        for j in range(-4, 5):
            u = j / 4
            x = 0.138 + 0.082 * u
            y = height + 0.007 * u + arch * (1 - u * u)
            z = depth - 0.012 - 0.056 * u - curvature * u * u
            row.append((s * x, y, z, radius * (1 - 0.64 * u * u)))
        _cord(f, row, color)
    _cord(
        f,
        [(s * 0.13, 3.903, 0.408, 0.011), (s * 0.13, 3.914, 0.408, 0.014), (s * 0.13, 3.922, 0.408, 0.009)],
        "#1f1c20",
    )
    _cord(
        f,
        [
            (s * x, y, z, r)
            for x, y, z, r in [
                (0.038, 3.979, 0.427, 0.01),
                (0.067, 3.998, 0.425, 0.026),
                (0.114, 4.012, 0.432, 0.028),
                (0.155, 4.014, 0.416, 0.029),
                (0.206, 4.004, 0.373, 0.024),
                (0.24, 3.975, 0.32, 0.019),
                (0.27, 3.944, 0.246, 0.006),
            ]
        ],
        PATINA,
        8,
    )


def _beard(f):
    def grooved(x, y, z, a, tone):
        ridge = cos(12 * a + 0.5 * sin(16 * y))
        edge = 1 + 0.08 * ridge
        patina = tint(tone, "#817469" if ridge > 0 else DARK, 0.59 * abs(ridge))
        return (x * edge, y, z + 0.011 * ridge), patina

    _loft(
        f,
        [
            (-0.009, 3.282, 0.474, 0.007, 0.022, SHADE),
            (-0.006, 3.322, 0.468, 0.033, 0.041, PATINA),
            (0, 3.4, 0.454, 0.064, 0.069, PATINA),
            (0, 3.475, 0.44, 0.096, 0.097, BRONZE),
            (0, 3.53, 0.435, 0.105, 0.092, BRONZE),
            (0, 3.58, 0.434, 0.094, 0.067, PATINA),
            (0, 3.614, 0.427, 0.061, 0.04, SHADE),
        ],
        40,
        grooved,
    )
    for s in (-1, 1):
        # Sweep the two halves away from the philtrum and down past the lips.
        for i in range(5):
            _cord(
                f,
                [
                    (s * (x + i * dx), y, z - i * dz, r)
                    for x, y, z, r, dx, dz in [
                        (0.001, 3.732, 0.447, 0.012, 0.018, 0.003),
                        (0.012, 3.707, 0.468, 0.017, 0.023, 0.006),
                        (0.023, 3.687, 0.474, 0.018, 0.029, 0.013),
                        (0.077, 3.664, 0.458, 0.019, 0.019, 0.013),
                        (0.104, 3.624, 0.445, 0.02, 0.015, 0.017),
                        (0.122, 3.573, 0.426, 0.017, 0.009, 0.013),
                        (0.128, 3.53, 0.406, 0.013, 0.004, 0.009),
                        (0.12, 3.49, 0.386, 0.004, 0.002, 0.004),
                    ]
                ],
                ("#685f58", PATINA, "#70665a", BRONZE, PATINA)[i],
            )


def _coat(f):
    def silk(x, y, z, a, tone):
        # Folds fan out from the collar, then gather above the bent elbows.
        wave = sin(12 * a + 3.3 * y) + 0.7 * cos(21 * a - 2.8 * y)
        pleat = wave * (0.013 + 0.016 * abs(sin(a)))
        z += pleat * cos(a)
        x += pleat * sin(a)
        color = tint(tone, "#94846f" if wave > 0 else DARK, abs(wave) * 0.23)
        # Cool sky reflection along the shoulder, warm ridges on the folds.
        rim = exp(-(((y - 3.12) / 0.17) ** 2)) * (0.45 + 0.28 * cos(12 * a + y))
        return (x, y, z), tint(color, "#a5b5cc", rim * abs(sin(a)))

    _loft(
        f,
        [
            (0, 1.63, 0, 0.83, 0.51, DARK),
            (0, 1.75, 0, 0.84, 0.51, SHADE),
            (0, 1.92, 0, 0.82, 0.54, PATINA),
            (0, 2.1, -0.026, 0.806, 0.558, SHADE),
            (0, 2.19, -0.022, 0.8, 0.57, PATINA),
            (0, 2.29, -0.012, 0.801, 0.57, PATINA),
            (0, 2.5, 0, 0.815, 0.553, "#504e4c"),
            (0, 2.74, 0, 0.853, 0.541, "#575354"),
            (0, 2.94, -0.012, 0.891, 0.486, "#595655"),
            (0, 3.067, -0.018, 0.883, 0.428, "#656161"),
            (0, 3.137, -0.019, 0.754, 0.399, "#686666"),
            (0, 3.192, -0.019, 0.588, 0.374, "#696663"),
            (0, 3.251, -0.018, 0.363, 0.314, PATINA),
            (0, 3.28, -0.018, 0.243, 0.263, SHADE),
        ],
        48 if f.detail else 8,
        silk,
    )

    # High standing collar, its front lip lower under the beard.
    def neck(x, y, z, a, tone):
        return (x, y - 0.061 * cos(a), z), tone

    _loft(
        f,
        [
            (0, 3.197, 0, 0.381, 0.391, SHADE),
            (0, 3.27, 0, 0.35, 0.366, "#514f50"),
            (0, 3.39, 0.01, 0.291, 0.334, PATINA),
            (0, 3.48, 0.017, 0.281, 0.318, "#615e59"),
            (0, 3.512, 0.014, 0.275, 0.311, "#85837d"),
            (0, 3.516, 0.011, 0.255, 0.293, PATINA),
            (0, 3.49, 0.011, 0.191, 0.21, DARK),
        ],
        24 if f.detail else 8,
        neck,
    )
    if not f.detail:
        return
    # Overlapping flap extends to the sitter's right. Piping follows the seam.
    seam = [
        (0.008, 3.38, 0.333, 0.01),
        (0.01, 3.28, 0.358, 0.014),
        (0, 3.155, 0.383, 0.021),
        (-0.18, 3.122, 0.382, 0.019),
        (-0.37, 3.057, 0.367, 0.018),
        (-0.535, 2.978, 0.356, 0.021),
        (-0.645, 2.843, 0.358, 0.02),
        (-0.726, 2.664, 0.327, 0.019),
        (-0.756, 2.474, 0.29, 0.017),
        (-0.791, 2.324, 0.182, 0.012),
    ]
    _cord(f, seam, DARK)
    _cord(f, [(x - 0.025, y + 0.01, z, r * 0.7) for x, y, z, r in seam], "#686466")
    for x, y, z, angle in ((0, 3.157, 0.392, 0.02), (-0.532, 2.975, 0.36, -0.61)):
        # Two cord loops with a ball knot in the middle.
        for sign in (-1, 1):
            loop = []
            for j in range(9):
                a = j * tau / 8
                u, v = sign * 0.077 * (1 - cos(a)), 0.016 * sin(a)
                loop.append(
                    (
                        x + u * cos(angle) - v * sin(angle),
                        y + v * cos(angle) + u * sin(angle),
                        z + (0.11 * sign - 0.04) * abs(u),
                        0.012,
                    )
                )
            _cord(f, loop, SHADE)
        _loft(
            f,
            [
                (x, y - 0.034, z + 0.018, 0.023, 0.024, DARK),
                (x, y - 0.009, z + 0.022, 0.043, 0.033, PATINA),
                (x, y + 0.024, z + 0.021, 0.034, 0.031, "#76726c"),
                (x, y + 0.039, z + 0.02, 0.019, 0.018, BRONZE),
            ],
            9,
        )


def _sleeve(f, s):
    def folds(x, y, z, a, tone):
        pleat = 0.024 * sin(5 * a + y * 6) * min(1, (3.15 - y) * 2)
        y += 0.047 * sin(a * 2 + y) * min(1, (y - 1.62) * 4, (3.14 - y) * 2)
        rim = max(0, s * sin(a + 0.24 * sin(y * 11))) ** 5
        tone = tint(tone, "#9b9da9", rim * (0.15 + 0.52 * max(0, y - 2.35)))
        return (x + pleat * sin(a), y, z + pleat * cos(a)), tone

    _loft(
        f,
        [
            (s * 0.63, 1.638, 0.177, 0.253, 0.302, SHADE),
            (s * 0.703, 1.73, 0.212, 0.328, 0.383, PATINA),
            (s * 0.76, 1.88, 0.197, 0.343, 0.434, BRONZE),
            (s * 0.831, 2.05, 0.132, 0.311, 0.383, PATINA),
            (s * 0.867, 2.154, 0.089, 0.286, 0.362, SHADE),
            (s * 0.88, 2.212, 0.067, 0.292, 0.391, BRONZE),
            (s * 0.885, 2.284, 0.05, 0.258, 0.342, SHADE),
            (s * 0.869, 2.364, 0.051, 0.278, 0.358, "#5e5956"),
            (s * 0.852, 2.454, 0.048, 0.245, 0.324, SHADE),
            (s * 0.829, 2.58, 0.02, 0.258, 0.343, PATINA),
            (s * 0.796, 2.784, 0.008, 0.268, 0.34, PATINA),
            (s * 0.768, 2.942, -0.016, 0.236, 0.311, BRONZE),
            (s * 0.718, 3.052, -0.017, 0.184, 0.26, "#656262"),
            (s * 0.628, 3.123, -0.019, 0.107, 0.152, BRONZE),
        ],
        18 if f.detail else 6,
        folds,
    )
    # The turned cuff lies across the waist.
    _loft(
        f,
        [
            (s * 0.479, 1.64, 0.434, 0.245, 0.221, DARK),
            (s * 0.546, 1.694, 0.468, 0.311, 0.257, PATINA),
            (s * 0.605, 1.758, 0.491, 0.352, 0.287, BRONZE),
            (s * 0.622, 1.859, 0.492, 0.339, 0.293, PATINA),
            (s * 0.617, 1.966, 0.477, 0.34, 0.272, BRONZE),
            (s * 0.625, 2.038, 0.471, 0.312, 0.232, "#68635f"),
            (s * 0.723, 2.102, 0.428, 0.202, 0.167, BRONZE),
            (s * 0.782, 2.138, 0.339, 0.109, 0.108, PATINA),
        ],
        16 if f.detail else 6,
        folds,
    )
    if f.detail:
        for x, color in ((0.369, SHADE), (0.407, BRONZE)):
            _cord(
                f,
                [
                    (s * x, 1.678, 0.664, 0.012),
                    (s * x, 1.765, 0.751, 0.019),
                    (s * (x + 0.038), 1.867, 0.754, 0.019),
                    (s * (x + 0.069), 1.97, 0.729, 0.024),
                    (s * (x + 0.131), 2.049, 0.633, 0.011),
                ],
                color,
            )


def _book(f):
    """Retain the book and folded hands of the earlier garden model."""
    # A narrow rim of polished bronze around the fore-edge.
    book = f.at(0.066, 0.653, 0.16)
    book.box(0, 2.024, 0, 0.521, 0.698, 0.103, "#61584d")
    for z in (-0.063, 0.063):
        book.box(0, 2.024, z, 0.55, 0.728, 0.024, SHADE)
    book.box(-0.265, 2.024, 0, 0.045, 0.727, 0.149, PATINA)
    for s in (-1, 1):
        hand = book.at(s * 0.285, 0.036)
        _loft(
            hand,
            [
                (0, 1.743, 0, 0.072, 0.068, SHADE),
                (0, 1.78, 0, 0.124, 0.099, PATINA),
                (s * 0.028, 1.856, 0, 0.148, 0.124, BRONZE),
                (s * 0.041, 1.931, 0.023, 0.139, 0.113, "#665f59"),
                (s * 0.043, 1.987, 0.02, 0.089, 0.082, BRONZE),
                (s * 0.035, 2.008, 0.018, 0.058, 0.045, PATINA),
            ],
            12,
        )
        for i in range(4):
            y = 1.78 + 0.049 * i
            _cord(
                hand,
                [
                    (s * 0.102, y + 0.021, 0.06, 0.022),
                    (s * 0.034, y + 0.005, 0.11, 0.032),
                    (-s * 0.052, y, 0.118, 0.03),
                    (-s * (0.118 + 0.012 * i), y + 0.013, 0.087, 0.026),
                    (-s * (0.142 + 0.012 * i), y + 0.033, 0.052, 0.017),
                ],
                BRONZE,
                7,
            )
        _cord(
            hand,
            [
                (s * 0.104, 1.921, 0.01, 0.049),
                (s * 0.048, 1.953, 0.054, 0.054),
                (-s * 0.043, 1.989, 0.082, 0.042),
                (-s * 0.094, 2.028, 0.076, 0.036),
                (-s * 0.12, 2.036, 0.06, 0.021),
            ],
            "#69615b",
            8,
        )


def garden_bust(f):
    """Rectangular granite plinth and flower bed retain their pond-side footprint."""
    f.box(0, 0.185, 0, 2.29, 0.27, 1.78, "#484645")
    f.box(0, 0.89, 0, 1.62, 1.29, 1.21, "#303438")
    f.box(0, 1.57, 0, 1.82, 0.17, 1.37, "#414445")
    _coat(f)
    for s in (-1, 1):
        _sleeve(f, s)
    if not f.detail:
        _loft(
            f,
            [
                (0, 3.39, 0.065, 0.19, 0.234, SHADE),
                (0, 3.58, 0.107, 0.27, 0.342, PATINA),
                (0, 3.83, 0.03, 0.31, 0.404, BRONZE),
                (0, 4.082, 0, 0.328, 0.427, BRONZE),
                (0, 4.258, -0.014, 0.266, 0.324, "#706f70"),
                (0, 4.34, -0.03, 0.083, 0.09, "#838288"),
            ],
            8,
        )
        _loft(
            f,
            [
                (0, 3.28, 0.462, 0.013, 0.018, SHADE),
                (0, 3.54, 0.422, 0.102, 0.111, BRONZE),
                (0, 3.641, 0.404, 0.08, 0.056, PATINA),
            ],
            6,
        )
        return
    _head(f)
    _beard(f)
    _book(f)
    f.box(0, 0.34, 0, 1.73, 0.066, 1.32, "#595556")
    f.box(0, 1.477, 0, 1.71, 0.071, 1.303, "#272729")
    rng = Random(191)
    for i in range(13):
        a = tau * i / 13
        x, z = 1.61 * cos(a), 1.11 * sin(a)
        f.m.crown(*f.p(x, 0.32, z), 0.56, 0.67, rng.choice(("#547341", "#698d52", "#3e6c42")), 4)
        for j in range(6):
            shoot = f.at(x + 0.22 * cos(j * 2.4), z + 0.22 * sin(j * 2.4), a + j, lift=rng.uniform(0.56, 0.7))
            color = rng.choice(("#d32847", "#ec6571", "#ae2738", "#f59792"))
            for k in range(6):
                petal = shoot.at(0, 0, tau * k / 6)
                petal.quad(
                    (0, 0, 0),
                    (0.084, 0.044, 0.052),
                    (0.145, 0.07, 0),
                    (0.084, 0.044, -0.052),
                    ("#9c2e32", color, tint(color, "#ffe3aa", 0.42), color),
                )
            f.m.crown(*shoot.p(0, 0.024, 0), 0.036, 0.046, "#f2af45", 4)
