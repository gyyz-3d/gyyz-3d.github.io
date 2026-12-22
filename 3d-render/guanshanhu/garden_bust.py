"""Li Duanfen in Bi Garden. Local +z faces the lawn."""

from itertools import pairwise
from math import cos, exp, hypot, sin, tau
from random import Random

from facade import Frame, strokes
from mesh import tint

DARK, BRONZE = "#211f24", "#615453"
PATINA, SHADE = "#4c4346", "#352f36"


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


class _Portrait(Frame):
    """Fit the earlier close-up study to the proportions of the full statue."""

    def p(self, x, y, z):
        return super().p(x * 0.86, 4.34 + (y - 4.34) * 0.88, z * 0.9)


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
        rim = exp(-(((y - 4.265) / 0.073) ** 2))
        tone = tint(tone, "#dce4f9", rim * (0.4 - 0.29 * sin(a + 0.18)))
        return (x, y, z), tint(tone, "#b3bbc7", 0.79 * shine)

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
        (3.91, 0.003, 0.403, 0.023, "#453d3d"),
        (3.93, 0.018, 0.411, 0.012, SHADE),
        (3.922, 0.014, 0.409, 0.013, "#85776e"),
        (3.915, 0.012, 0.416, 0.007, DARK),
        (3.90, -0.009, 0.417, 0.013, "#766962"),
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
        [
            (s * 0.134, 3.898, 0.417, 0.009),
            (s * 0.134, 3.911, 0.417, 0.019),
            (s * 0.134, 3.924, 0.417, 0.013),
        ],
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
                (0.27, 3.944, 0.242, 0.006),
            ]
        ],
        SHADE,
        8,
    )
    # Taper the crow's feet into the curve of the cheek.
    for i in range(2):
        _cord(
            f,
            [
                (s * 0.19, 3.896 - 0.018 * i, 0.343, 0.004),
                (s * 0.225, 3.892 - 0.027 * i, 0.307, 0.006),
                (s * 0.266, 3.91 - 0.039 * i, 0.219, 0.002),
            ],
            PATINA,
            4,
        )


def _beard(f):
    def grooved(x, y, z, a, tone):
        ridge = cos(12 * a + 0.5 * sin(16 * y))
        edge = 1 + 0.08 * ridge
        patina = tint(tone, "#817469" if ridge > 0 else DARK, 0.68 * abs(ridge))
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
        # Ridged bronze catches the sky at the shoulder and the warm lawn
        # at the foot. Draw the folds diagonally toward the bent arm.
        bent = 0.43 * cos(4.5 * y) + 0.12 * sin(13.1 * y)
        drape = sin(11 * a - 2.0 * y + bent) + 0.41 * cos(17 * a - 5 * y)
        cross = sin(8 * a - 21.2 * y) * exp(-(((y - 2.28) / 0.38) ** 2))
        pleat = drape * (0.006 + 0.016 * abs(sin(a))) + cross * 0.014
        x += pleat * sin(a)
        z += pleat * cos(a)
        y += min(0.065, y - 1.42) * sin(3 * a + y * 4) * min(1, (3.35 - y) * 2)
        # Uneven patination breaks up the long vertical highlights.
        wear = cos(a * 38 + y * 51) * sin(a * 13 - y * 17)
        glint = 0.083 * drape + 0.134 * cross + 0.17 * wear
        color = tint(tone, "#c2a68f" if glint > 0 else DARK, abs(glint))
        rim = exp(-(((y - 3.18) / 0.14) ** 2)) * (0.58 + 0.3 * cos(12 * a + y))
        return (x, y, z), tint(color, "#acb7ce", rim * abs(sin(a)))

    _loft(
        f,
        [
            (0, 1.42, 0, 0.77, 0.51, DARK),
            (0, 1.49, 0, 0.77, 0.53, SHADE),
            (0, 1.62, 0, 0.74, 0.54, PATINA),
            (0, 1.787, -0.018, 0.712, 0.546, SHADE),
            (0, 1.88, -0.026, 0.696, 0.558, SHADE),
            (0, 2.03, -0.022, 0.681, 0.57, PATINA),
            (0, 2.121, -0.018, 0.674, 0.57, "#564b4d"),
            (0, 2.22, -0.012, 0.663, 0.57, PATINA),
            (0, 2.307, -0.008, 0.666, 0.565, "#544949"),
            (0, 2.388, -0.004, 0.672, 0.557, PATINA),
            (0, 2.48, 0, 0.678, 0.553, "#504a49"),
            (0, 2.563, 0, 0.684, 0.549, BRONZE),
            (0, 2.657, 0, 0.688, 0.545, "#584f50"),
            (0, 2.74, 0, 0.694, 0.541, "#5e5353"),
            (0, 2.824, -0.003, 0.705, 0.528, BRONZE),
            (0, 2.897, -0.007, 0.715, 0.501, "#615759"),
            (0, 2.96, -0.012, 0.721, 0.486, "#595455"),
            (0, 3.062, -0.018, 0.735, 0.428, "#6e686a"),
            (0, 3.152, -0.019, 0.712, 0.399, "#706b70"),
            (0, 3.212, -0.019, 0.59, 0.374, BRONZE),
            (0, 3.29, -0.018, 0.363, 0.314, PATINA),
            (0, 3.336, -0.018, 0.243, 0.263, SHADE),
        ],
        58 if f.detail else 8,
        silk,
    )

    # High standing collar, its front lip lower under the beard.
    def neck(x, y, z, a, tone):
        return (x, y - 0.061 * cos(a), z), tint(tone, "#a6a9ba", 0.32 * cos(a * 4) ** 8)

    _loft(
        f,
        [
            (0, 3.231, 0, 0.346, 0.378, SHADE),
            (0, 3.303, 0, 0.321, 0.353, "#514f50"),
            (0, 3.327, 0, 0.313, 0.347, "#665e5a"),
            (0, 3.415, 0.01, 0.276, 0.313, SHADE),
            (0, 3.449, 0.01, 0.267, 0.3, PATINA),
            (0, 3.516, 0.017, 0.254, 0.284, "#726966"),
            (0, 3.558, 0.014, 0.251, 0.278, "#9d9993"),
            (0, 3.562, 0.011, 0.228, 0.257, PATINA),
            (0, 3.535, 0.011, 0.171, 0.189, DARK),
        ],
        24 if f.detail else 6,
        neck,
    )
    if not f.detail:
        return
    # Overlapping flap extends to the sitter's right. Piping follows the seam.
    seam = [
        (0.008, 3.447, 0.308, 0.01),
        (0.01, 3.317, 0.341, 0.014),
        (0, 3.198, 0.378, 0.021),
        (-0.18, 3.173, 0.37, 0.019),
        (-0.375, 3.124, 0.343, 0.018),
        (-0.476, 3.046, 0.324, 0.021),
        (-0.53, 2.92, 0.317, 0.02),
        (-0.57, 2.774, 0.311, 0.019),
        (-0.613, 2.545, 0.259, 0.017),
        (-0.626, 2.324, 0.182, 0.012),
    ]
    _cord(f, seam, DARK)
    _cord(f, [(x - 0.021, y + 0.01, z, r * 0.7) for x, y, z, r in seam], "#796d6c")
    for x, y, z, angle in ((0, 3.198, 0.382, 0.02), (-0.475, 3.05, 0.321, -0.63)):
        # Two cord loops with a ball knot in the middle.
        for sign in (-1, 1):
            loop = []
            for j in range(9):
                a = j * tau / 8
                u, v = sign * 0.064 * (1 - cos(a)), 0.015 * sin(a)
                loop.append(
                    (
                        x + u * cos(angle) - v * sin(angle),
                        y + v * cos(angle) + u * sin(angle),
                        z + (0.18 * sign - 0.06) * abs(u),
                        0.012,
                    )
                )
            _cord(f, loop, SHADE)
        _loft(
            f,
            [
                (x, y - 0.034, z + 0.018, 0.023, 0.024, DARK),
                (x, y - 0.009, z + 0.022, 0.043, 0.033, PATINA),
                (x, y + 0.024, z + 0.021, 0.034, 0.031, "#948379"),
                (x, y + 0.039, z + 0.02, 0.019, 0.018, BRONZE),
            ],
            9,
        )


def _sleeve(f, side):
    # Right forearm bends across the front. Left sleeve narrows and
    # disappears behind the coat, with the elbow just clear of the waist.
    front = side == -1

    def folds(x, y, z, a, tone):
        pleat = 0.021 * sin(5 * a + y * 6) * min(1, (3.21 - y) * 2)
        rim = max(0, side * sin(a + 0.24 * sin(y * 11))) ** 5
        tone = tint(tone, "#adb0be", rim * (0.17 + 0.58 * max(0, y - 2.35)))
        gather = min(1, (y - 1.62) * 3, (3.21 - y) * 2)
        y += (0.06 * sin(a * 2 + y) + 0.078 * cos(a)) * gather
        return (x + pleat * sin(a), y, z + pleat * cos(a)), tone

    elbow = (
        [
            (-0.624, 1.765, 0.304, 0.17, 0.213, SHADE),
            (-0.741, 1.893, 0.304, 0.21, 0.298, PATINA),
            (-0.792, 2.041, 0.259, 0.219, 0.333, BRONZE),
            (-0.802, 2.146, 0.153, 0.21, 0.321, PATINA),
        ]
        if front
        else [
            (0.321, 1.659, -0.419, 0.18, 0.101, SHADE),
            (0.422, 1.744, -0.419, 0.221, 0.186, PATINA),
            (0.561, 1.882, -0.367, 0.224, 0.234, SHADE),
            (0.638, 2.065, -0.266, 0.218, 0.278, PATINA),
        ]
    )
    _loft(
        f,
        [
            *elbow,
            (side * 0.741, 2.22, side * -0.135, 0.202, 0.292, SHADE),
            (side * 0.747, 2.292, side * -0.114, 0.212, 0.331, BRONZE),
            (side * 0.737, 2.385, side * -0.098, 0.181, 0.289, SHADE),
            (side * 0.719, 2.481, side * -0.084, 0.219, 0.315, "#6a5e59"),
            (side * 0.709, 2.579, side * -0.064, 0.183, 0.283, SHADE),
            (side * 0.689, 2.71, side * -0.06, 0.192, 0.302, PATINA),
            (side * 0.68, 2.899, side * -0.036, 0.21, 0.294, PATINA),
            (side * 0.659, 3.043, -0.013, 0.187, 0.269, BRONZE),
            (side * 0.612, 3.132, -0.015, 0.161, 0.217, "#807b7c"),
            (side * 0.557, 3.199, -0.019, 0.098, 0.145, BRONZE),
        ],
        18 if f.detail else 6,
        folds,
    )
    if not front:
        return
    # A wide folded cuff wraps the wrist diagonally.
    rings = []
    cuff = [
        (-0.84, 2.128, 0.231, 0.104, 0.104, SHADE),
        (-0.8, 2.112, 0.355, 0.21, 0.204, PATINA),
        (-0.746, 2.087, 0.427, 0.221, 0.208, "#7d7475"),
        (-0.67, 2.052, 0.494, 0.2, 0.192, PATINA),
        (-0.59, 2.013, 0.538, 0.231, 0.21, "#736863"),
        (-0.548, 1.987, 0.574, 0.249, 0.19, BRONZE),
        (-0.5, 1.959, 0.591, 0.225, 0.172, SHADE),
        (-0.474, 1.941, 0.602, 0.229, 0.178, "#958583"),
        (-0.458, 1.93, 0.606, 0.211, 0.165, DARK),
        (-0.483, 1.944, 0.582, 0.174, 0.138, DARK),
    ]
    sides = 16 if f.detail else 6
    for x, y, z, r, d, color in cuff if f.detail else cuff[::2]:
        row = []
        for i in range(sides):
            a = i * tau / sides
            v = r * cos(a) * (1.27 if cos(a) < 0 else 0.87)
            v += 0.016 * sin(a * 4 + x * 9)
            row.append(((x + v * 0.62, y + v * 0.78, z + d * sin(a)), color))
        rings.append(row)
    _surface(f, rings)


def _scroll(f):
    """The sitter's right hand grips the rolled edge of a partly open scroll."""

    # u follows the roll, v runs across the open sheet towards his left.
    def point(u, v, z):
        return (-0.312 + 0.647 * u + 0.762 * v, 1.925 + 0.762 * u - 0.647 * v, z)

    rings = []
    sides = 16 if f.detail else 6
    for u, z, radius in [(-0.392, 0.696, 0.084), (0.594, 0.662, 0.115)]:
        row = []
        for j in range(sides):
            a = tau * j / sides
            color = tint("#403638", "#b69d85", max(0, cos(a + 0.77)) ** 6)
            row.append((point(u, radius * sin(a), z + radius * cos(a)), color))
        rings.append(row)
    _surface(f, rings)

    # The lower corner of the sheet merges into the bronze above the name.
    edge, prev_color = None, None
    intervals = 16 if f.detail else 5
    for i in range(intervals + 1):
        v = 0.724 * i / intervals
        lo = max(-0.39, (0.647 * v - 0.465) / 0.762)
        fold = exp(-(((v - 0.308) / 0.143) ** 2))
        z = 0.617 + 0.061 * fold - 0.263 * (v / 0.724) ** 3
        color = tint("#322b2c", "#74615b", fold)
        # Fold the loose edge back against the coat, with thickness at the top.
        row = [point(lo, v, z), point(0.594, v, z), point(0.594, v, z - 0.041), point(lo, v, z - 0.041)]
        if edge:
            for j, shade in enumerate((DARK, (prev_color, color, color, prev_color), "#a28c7b", SHADE)):
                f.quad(edge[j - 1], row[j - 1], row[j], edge[j], shade)
        edge, prev_color = row, color
    f.quad(*edge, BRONZE)

    if not f.detail:
        _cord(
            f,
            [(-0.49, 1.962, 0.61, 0.093), (-0.314, 1.933, 0.73, 0.152), (-0.24, 1.883, 0.73, 0.082)],
            BRONZE,
            5,
        )
        return

    # Dark concentric recesses inside the two projecting ends.
    for u, z, r in [(-0.395, 0.696, 0.084), (0.597, 0.662, 0.115)]:
        for i in range(sides):
            a, b = tau * i / sides, tau * (i + 1) / sides
            f.tri(
                point(u, 0, z),
                point(u, 0.76 * r * sin(a), z + 0.76 * r * cos(a)),
                point(u, 0.76 * r * sin(b), z + 0.76 * r * cos(b)),
                DARK,
            )

    _cord(
        f,
        [
            (-0.55, 1.999, 0.595, 0.116),
            (-0.403, 1.981, 0.69, 0.15),
            (-0.337, 1.953, 0.722, 0.149),
            (-0.263, 1.913, 0.733, 0.102),
        ],
        BRONZE,
        12,
    )
    # Knuckles fan out across the roll. Shorten the little finger nearest
    # the lower end and tuck the thumb behind the top index knuckle.
    for i in range(4):
        u = (i - 1.5) * 0.069
        _cord(
            f,
            [
                (*point(u, -0.164, 0.705), 0.039),
                (*point(u, -0.128, 0.78), 0.041),
                (*point(u, -0.085, 0.831), 0.045),
                (*point(u, -0.047, 0.848), 0.036),
                (*point(u, -0.021, 0.855), 0.041),
                (*point(u, 0.032, 0.849), 0.035),
                (*point(u, 0.068, 0.838), 0.041),
                (*point(u + 0.014, 0.119 if i else 0.098, 0.789), 0.033),
                (*point(u + 0.023, 0.122 if i else 0.1, 0.757), 0.021),
            ],
            ("#605858", "#6a5e58", "#78695e", "#8d7a6b")[i],
            8,
        )
        # Pair of ridges either side of each finger joint.
        for v, z in ((-0.042, 0.883), (0.03, 0.882)):
            _cord(
                f,
                [
                    (*point(u - 0.026, v, z - 0.01), 0.002),
                    (*point(u, v + 0.004, z), 0.004),
                    (*point(u + 0.028, v, z - 0.01), 0.002),
                ],
                PATINA,
                4,
            )
    _cord(
        f,
        [
            (*point(0.072, -0.175, 0.638), 0.047),
            (*point(0.135, -0.15, 0.675), 0.058),
            (*point(0.176, -0.1, 0.716), 0.054),
            (*point(0.184, -0.051, 0.755), 0.039),
            (*point(0.174, -0.022, 0.766), 0.027),
        ],
        "#88766a",
        8,
    )


# Name and dates legible on the recessed panel. The lower dedication
# is indistinct in the photograph. Keep that part of the casting plain.
_INSCRIPTION = {
    "李": "13 72 E2,80 87,72 45 07,92 C5 F6,48 B7 89,79 8B 8E 6F 4E,1C 6B EA",
    "端": "20 42,03 63,15 29,55 4A,0C 6A,71 75 E4 E1,B0 B4,66 F6,B6 98,79 7F,79 E9 EF DF,99 9E,C9 CE",
    "棻": "02 F1,50 53,B0 A3,54 35 07,94 C6 F6,46 B6 AA 8A,76 59 2A,1B EA,89 8F,7B 4D 0E,9B CD FE",
    "1": "36 80 8F,3F DF",
    "8": "36 33 60 A0 C2 C4 B6 48 2A 2D 4F AF DD DA A8 36",
    "3": "22 50 A0 C2 C5 A7 67,A7 D9 DC BF 5F 2D",
    "–": "18 E8",
    "9": "4E 8F CD D9 D3 B0 60 33 36 58 A8 D6",
    "0": "33 60 A0 D3 DC AF 6F 3C 33",
    "7": "11 E0 88 5F",
}


def _inscription(f):
    for line, y, spacing, w, h, pressure in [
        ("李端棻", 1.133, 0.37, 0.328, 0.281, 1.11),
        ("1833–1907", 0.833, 0.11, 0.095, 0.112, 2.13),
    ]:
        for i, char in enumerate(line):
            glyph = [
                [(int(a, 16), int(b, 16), pressure) for a, b in path.split()]
                for path in _INSCRIPTION[char].split(",")
            ]
            x = (i - (len(line) - 1) / 2) * spacing
            strokes(f, glyph, x, y, 0.675, w, h, "#1b161b", "#bf9f80")


def _plinth(f):
    """Rough cast shoulders flare into the stepped foot around a flat name panel."""
    rng = Random(207)
    f.box(0, 0.143, 0, 2.29, 0.189, 1.78, "#352e33")
    if not f.detail:
        f.box(0, 0.44, 0, 1.991, 0.416, 1.47, PATINA)
        f.box(0, 1.06, 0, 1.64, 0.844, 1.27, SHADE)
        return
    # Break up the corners but leave straight edges where the bevels meet.
    rings = []
    for y, w, d, tone in [
        (0.221, 1.04, 0.762, SHADE),
        (0.317, 1.022, 0.762, PATINA),
        (0.526, 0.979, 0.752, BRONZE),
        (0.613, 0.966, 0.752, "#6a5850"),
        (0.68, 0.859, 0.708, "#7c6760"),
        (0.873, 0.818, 0.708, BRONZE),
        (1.094, 0.778, 0.708, "#796762"),
        (1.325, 0.767, 0.708, "#645253"),
        (1.426, 0.775, 0.708, PATINA),
        (1.536, 0.756, 0.541, BRONZE),
        (1.675, 0.71, 0.344, SHADE),
    ]:
        row = []
        for side in (-1, 1):
            flank = []
            for x, z in [
                (0.607, d),
                (0.687, d),
                (w - 0.06, d - 0.033),
                (w, d - 0.141),
                (w, d * 0.48),
                (w, 0.037),
                (w, -0.426),
                (w - 0.116, -0.589),
                (w - 0.346, -0.594),
            ]:
                if not flank:
                    flank.append(((side * x, y, z), tone))
                    continue
                rock = tint(tone, rng.choice((DARK, "#b19c89")), rng.random() * 0.53)
                flank.append(
                    (
                        (
                            side * x + rng.uniform(-0.035, 0.035),
                            y + rng.uniform(-0.046, 0.046),
                            z + rng.uniform(-0.051, 0.045),
                        ),
                        rock,
                    )
                )
            row.extend(flank if side == -1 else reversed(flank))
        rings.append(row)
    # Bridge all but the recessed frame on the front.
    for i, (lo, hi) in enumerate(pairwise(rings)):
        for j in range(len(lo)):
            if j == 0 and 4 <= i < 8:
                continue
            a, b, c, d = lo[j - 1], lo[j], hi[j], hi[j - 1]
            if j and j != len(lo) // 2:
                # Broken edges and short chisel cuts around the smooth panel.
                center = tuple(
                    (u + v + w + t) * 0.25 + rng.uniform(-0.031, 0.028)
                    for u, v, w, t in zip(a[0], b[0], c[0], d[0])
                )
                for first, second in pairwise((a, b, c, d, a)):
                    tone = tint(first[1], rng.choice(("#c1b19d", DARK)), rng.uniform(0.18, 0.56))
                    f.tri(first[0], second[0], center, (first[1], second[1], tone))
            else:
                f.quad(a[0], b[0], c[0], d[0], (a[1], b[1], c[1], d[1]))
    for j in range(len(rings[-1])):
        f.tri(rings[-1][j - 1][0], rings[-1][j][0], (0, 1.64, 0), SHADE)
    outer = [(-0.607, 0.68, 0.708), (0.607, 0.68, 0.708), (0.607, 1.426, 0.708), (-0.607, 1.426, 0.708)]
    inner = [(-0.575, 0.712, 0.636), (0.575, 0.712, 0.636), (0.575, 1.372, 0.636), (-0.575, 1.372, 0.636)]
    for i, shade in enumerate((SHADE, "#978473", "#645450", DARK)):
        f.quad(outer[i - 1], outer[i], inner[i], inner[i - 1], shade)
    f.quad(*inner, ("#7c6559", "#614d45", "#705a51", "#8d7567"))
    # Worn horizontal tool marks in the lower register, below the dates.
    for _ in range(74):
        x, y = rng.uniform(-0.59, 0.59), rng.uniform(0.33, 0.58)
        z = 0.756 + 0.01 * max(0, (0.53 - y) / 0.21)
        dx, dy = rng.uniform(0.027, 0.093), rng.uniform(-0.036, 0.023)
        d = x + dx * 0.27, y + dy * 0.26 - rng.uniform(0.009, 0.028), z + 0.003
        color = rng.choice(("#665553", "#433a3d", "#6e5c56", "#504548"))
        f.tri((x, y, z), (x + dx, y + dy, z), d, color)
    _inscription(f)


def garden_bust(f):
    """The bronze, scroll and carved plinth share the same local +z front."""
    _plinth(f)
    _coat(f)
    for side in (-1, 1):
        _sleeve(f, side)
    _scroll(f)
    portrait = _Portrait(f.m, f.detail, f.x, f.z, f.yaw, f.lift)
    if f.detail:
        _head(portrait)
        _beard(portrait)
        return
    _loft(
        portrait,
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
        portrait,
        [
            (0, 3.28, 0.462, 0.013, 0.018, SHADE),
            (0, 3.54, 0.422, 0.102, 0.111, BRONZE),
            (0, 3.641, 0.404, 0.08, 0.056, PATINA),
        ],
        6,
    )
