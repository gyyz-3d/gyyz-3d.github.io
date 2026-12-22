"""Seated bronze on the Changhong Boya lawn, looking towards local +z.

Profiles use the reference photograph's scale, measured from the boot sole
upwards with x centred on the hands. Depths and unseen surfaces are inferred.
"""

from itertools import pairwise
from math import cos, exp, hypot, sin, tau
from random import Random

from facade import Frame
from mesh import tint

DEEP, SHADE = "#243435", "#394a4b"
GREEN, BRONZE = "#4b6361", "#646e70"
WEAR, LIGHT = "#8b9194", "#b8bcc4"


class _Casting(Frame):
    def p(self, x, y, z):
        return super().p(x * 0.00225, y * 0.00225 + 0.42, z * 0.00225)


def _shell(f, rings):
    for a, b in pairwise(rings):
        for i in range(len(a)):
            corners = a[i - 1], a[i], b[i], b[i - 1]
            f.quad(*(p for p, _ in corners), tuple(c for _, c in corners))
    for end in (rings[0], rings[-1]):
        for i in range(2, len(end)):
            f.tri(end[0][0], end[i - 1][0], end[i][0], end[i][1])


def _carve(f, profile, sides, relief=None):
    """Asymmetric cross-sections with optional grooves and localized patina."""
    rings = []
    for cx, y, cz, w, d, tone in profile:
        row = []
        for j in range(sides):
            a = tau * j / sides
            p = cx + w * sin(a), y, cz + d * cos(a)
            row.append(relief(*p, a, tone) if relief else (p, tone))
        rings.append(row)
    _shell(f, rings)


def _roll(f, path, tone, sides=6):
    """Bend a tapering fold around the model in three dimensions."""
    rings = []
    for j, (x, y, z, r) in enumerate(path):
        before, after = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        dx, dy, dz = (after[k] - before[k] for k in range(3))
        length = hypot(dx, dy, dz)
        xy = hypot(dx, dy)
        u, v = (dx / xy, dy / xy) if xy else (1, 0)
        row = []
        for i in range(sides):
            a = tau * i / sides
            b, c = r * sin(a), r * cos(a) / length
            p = x - v * b - u * c * dz, y + u * b - v * c * dz, z + c * xy
            row.append((p, tint(tone, LIGHT, 0.31 * max(0, cos(a + 0.5)) ** 5)))
        rings.append(row)
    _shell(f, rings)


def _face(f):
    # Head bows over the interlocked fingers. The shadow beneath the brows
    # merges into the sides of the nose above high, worn cheekbones.
    def relief(x, y, z, a, color):
        eye = exp(-(((abs(x) - 22) / 14) ** 2 + ((y - 872) / 9) ** 2))
        cheek = exp(-(((abs(x) - 31) / 13) ** 2 + ((y - 858) / 11) ** 2))
        if cos(a) > 0:
            z += 8 * cheek - 6 * eye
            color = tint(color, DEEP, eye * 0.66)
        return (x + (y - 870) * 0.028, y, z), tint(color, WEAR, 0.24 * cos(3 * a + y / 48) ** 10)

    _carve(
        f,
        [
            (0, 798, 168, 38, 49, SHADE),
            (0, 810, 185, 43, 52, SHADE),
            (0, 820, 192, 42, 60, GREEN),
            (0, 832, 190, 45, 66, GREEN),
            (0, 843, 188, 47, 69, SHADE),
            (0, 850, 187, 49, 70, GREEN),
            (0, 858, 186, 51, 71, GREEN),
            (0, 864, 185, 52, 72, BRONZE),
            (0, 871, 184, 51, 70, GREEN),
            (0, 878, 183, 51, 73, GREEN),
            (0, 884, 181, 52, 78, BRONZE),
            (0, 894, 180, 53, 78, GREEN),
            (0, 903, 178, 54, 78, BRONZE),
            (0, 913, 176, 55, 77, GREEN),
            (0, 925, 174, 56, 75, BRONZE),
            (0, 940, 171, 54, 69, BRONZE),
            (0, 953, 168, 44, 49, BRONZE),
            (0, 967, 166, 24, 29, WEAR),
        ],
        36,
        relief,
    )
    _carve(
        f,
        [
            (0, 839, 257, 6, 4, DEEP),
            (0, 843, 264, 10, 10, SHADE),
            (0, 847, 269, 9, 12, GREEN),
            (0, 852, 268, 8, 12, BRONZE),
            (0, 864, 260, 7, 11, GREEN),
            (0, 878, 255, 7, 8, BRONZE),
            (0, 886, 253, 9, 7, GREEN),
        ],
        14,
    )
    for s in (-1, 1):
        _roll(f, [(6 * s, 848, 261, 4), (10 * s, 845, 261, 6), (14 * s, 842, 256, 3)], GREEN)
        _roll(f, [(6 * s, 842, 267, 1), (10 * s, 842, 266, 2), (14 * s, 842, 260, 1)], DEEP)
        _roll(
            f,
            [
                (6 * s, 880, 257, 4),
                (16 * s, 882, 256, 6),
                (26 * s, 886, 249, 6),
                (35 * s, 886, 237, 5),
                (43 * s, 880, 225, 2),
            ],
            SHADE,
            8,
        )
        for y, z, arch, thickness, tone in (
            (874, 248, 2.8, 2.8, BRONZE),
            (871, 249, 1.4, 2.4, DEEP),
            (869, 249, -1.2, 2.1, GREEN),
            (866, 249, -2.5, 1.5, SHADE),
        ):
            lid = []
            for i in range(-4, 5):
                u = i / 4
                lid.append(
                    (
                        s * (21 + 12 * u),
                        y + arch * (1 - u * u) + 0.7 * u,
                        z - 8 * u - 3 * u * u,
                        thickness * (1 - 0.47 * u * u),
                    )
                )
            _roll(f, lid, tone)
        _roll(
            f,
            [(14 * s, 845, 256, 2), (23 * s, 842, 251, 3.4), (33 * s, 833, 243, 2), (39 * s, 821, 234, 1)],
            SHADE,
        )
    _roll(
        f,
        [(-21, 824, 252, 1), (-13, 827, 258, 3), (0, 829, 261, 3.4), (12, 827, 258, 3), (22, 824, 252, 1)],
        DEEP,
    )
    _roll(f, [(-15, 823, 254, 2), (0, 824, 258, 3), (15, 823, 254, 2)], GREEN)


def _hair(f):
    # Swept crown with two wavy locks framing the temples. Fine ridges share
    # the contours of the casting, so their highlights turn with the head.
    def wave(x, y, z, a, tone):
        strand = sin(13 * a + sin(y / 12) + 0.38 * sin(y / 3))
        return (x + 2 * strand * sin(a), y - 4 * sin(a), z + 3 * strand * cos(a)), tint(
            tone, LIGHT if strand > 0 else DEEP, 0.38 * abs(strand)
        )

    _carve(
        f,
        [
            (-3, 788, 118, 45, 30, DEEP),
            (-6, 811, 127, 65, 41, GREEN),
            (-7, 837, 131, 73, 55, SHADE),
            (-4, 856, 137, 76, 60, GREEN),
            (-1, 891, 145, 68, 74, GREEN),
            (0, 915, 157, 64, 75, BRONZE),
            (2, 931, 166, 65, 88, BRONZE),
            (3, 944, 165, 65, 84, WEAR),
            (0, 954, 165, 59, 74, WEAR),
            (-4, 964, 167, 47, 58, WEAR),
            (-9, 973, 165, 32, 38, LIGHT),
            (-11, 978, 164, 13, 14, WEAR),
        ],
        42,
        wave,
    )
    for s in (-1, 1):
        _carve(
            f,
            [
                (s * 47, 811, 160, 12, 14, SHADE),
                (s * 48, 821, 166, 19, 26, SHADE),
                (s * 58, 843, 176, 21, 35, GREEN),
                (s * 57, 856, 180, 20, 40, BRONZE),
                (s * 53, 873, 182, 16, 42, GREEN),
                (s * 53, 901, 187, 12, 42, GREEN),
                (s * 50, 920, 195, 11, 35, BRONZE),
                (s * 45, 940, 198, 9, 25, WEAR),
            ],
            18,
            wave,
        )
        for i in range(4):
            _roll(
                f,
                [
                    (s * (4 + i), 943 + i * 4, 244 - i * 2, 4),
                    (s * 23, 942 + i * 4, 241 - i * 2, 4),
                    (s * 45, 927 + i * 4, 221 - i * 2, 6),
                    (s * (50 + 2 * i), 902 + 5 * i, 218 - 5 * i, 6),
                    (s * (48 + 4 * i), 881 + 4 * i, 212 - 6 * i, 7),
                    (s * (51 + 5 * i), 860, 211 - 4 * i, 7),
                    (s * (57 + 5 * i), 845, 204 - 5 * i, 6),
                    (s * (46 + 4 * i), 829, 194 - 5 * i, 2),
                ],
                (GREEN, BRONZE, GREEN, WEAR)[i],
            )

    _carve(
        f,
        [
            (-1, 707, 269, 9, 12, SHADE),
            (4, 719, 268, 23, 19, SHADE),
            (4, 733, 269, 33, 27, GREEN),
            (0, 754, 267, 40, 32, GREEN),
            (2, 769, 263, 46, 37, BRONZE),
            (1, 783, 255, 52, 45, GREEN),
            (0, 796, 246, 54, 50, BRONZE),
            (0, 808, 237, 52, 46, BRONZE),
            (0, 819, 223, 49, 40, SHADE),
            (0, 831, 202, 46, 38, GREEN),
            (0, 851, 187, 49, 34, GREEN),
        ],
        44,
        wave,
    )
    for s in (-1, 1):
        for i in range(4):
            _roll(
                f,
                [
                    (s * (1 + i * 4), 838 + i, 259 - i * 2, 4.5),
                    (s * (8 + i * 6), 835, 268 - i * 3, 4.8),
                    (s * (17 + i * 5), 830 - i, 263 - i * 3, 5.2),
                    (s * (24 + i * 5), 818 + i, 256 - i * 3, 6),
                    (s * (31 + i * 5), 806, 261 - i * 5, 6),
                    (s * (35 + i * 3), 794, 264 - i * 7, 2),
                ],
                (GREEN, BRONZE, GREEN, WEAR)[i],
            )
    for i in range(-5, 6):
        width = 1 - (i / 6) ** 2
        _roll(
            f,
            [
                (7 * i, 809 - 2 * abs(i), 281 - 0.78 * i * i, 3),
                (9 * i - 3, 792, 295 - 0.91 * i * i, 6),
                (8 * i + 2, 775, 298 - 0.86 * i * i, 6),
                (7 * i + 4, 759, 296 - 0.73 * i * i, 5),
                (5 * i, 744 + 3 * abs(i), 298 - 0.58 * i * i, 4),
                (4 * i + 3, 742 - 26 * width, 282, 1),
            ],
            (GREEN, BRONZE, WEAR, GREEN)[i % 4],
        )


def _cloth(x, y, z, a, tone):
    pleat = sin(8 * a + cos(y / 36)) + 0.39 * cos(15 * a + y / 28)
    wear = sin(x * 0.23 + y * 0.31 - z * 0.17) * cos(y * 0.033 + x * 0.83)
    color = tint(tone, LIGHT if pleat > 0 else DEEP, 0.21 * abs(pleat))
    return (x + pleat * 2 * sin(a), y, z + pleat * 2 * cos(a)), tint(color, "#b29574", 0.21 * abs(wear))


def _coat(f):
    _carve(
        f,
        [
            (0, 366, 24, 114, 118, DEEP),
            (0, 394, 23, 146, 147, SHADE),
            (0, 442, 22, 136, 148, GREEN),
            (0, 486, 20, 124, 143, GREEN),
            (0, 527, 29, 115, 136, SHADE),
            (0, 568, 42, 111, 137, GREEN),
            (0, 618, 51, 115, 132, BRONZE),
            (0, 655, 58, 122, 123, BRONZE),
            (0, 704, 69, 132, 109, GREEN),
            (0, 738, 79, 138, 103, BRONZE),
            (0, 769, 87, 144, 94, BRONZE),
            (0, 786, 96, 148, 85, WEAR),
            (0, 803, 108, 124, 75, WEAR),
            (0, 819, 122, 96, 68, WEAR),
            (0, 833, 136, 65, 61, BRONZE),
            (0, 840, 148, 54, 51, BRONZE),
        ],
        36,
        _cloth,
    )
    # The long coat tails hang free of the block seat on both sides.
    previous = None
    for y, w, d, tone in [
        (192, 184, 160, SHADE),
        (205, 186, 160, GREEN),
        (230, 184, 158, SHADE),
        (309, 176, 153, GREEN),
        (377, 175, 151, GREEN),
        (432, 165, 150, BRONZE),
        (490, 134, 137, GREEN),
        (530, 116, 133, BRONZE),
    ]:
        row = []
        for i in range(31):
            a = tau * (0.13 + i * 0.74 / 30)
            u = (w + 4 * sin(a * 11)) * sin(a)
            v = 24 + d * cos(a) + 124 * max(0, cos(a)) ** 1.5
            row.append((u, y + 16 * cos(2 * a) + 5 * sin(7 * a), v))
        if previous:
            for i in range(30):
                f.quad(previous[i], previous[i + 1], row[i + 1], row[i], tone)
        previous = row

    for s in (-1, 1):
        # The lapels break at the notches above the waistcoat.
        edge = [
            (8, 516, 168, 51, 511, 155),
            (23, 562, 181, 72, 580, 147),
            (35, 632, 182, 85, 655, 150),
            (43, 682, 178, 94, 710, 151),
            (49, 748, 180, 86, 755, 164),
            (50, 757, 181, 64, 763, 174),
            (51, 768, 181, 88, 765, 162),
            (52, 788, 185, 81, 795, 164),
            (49, 814, 177, 71, 815, 152),
            (44, 830, 163, 56, 833, 142),
        ]
        rows = [((s * x, y, z), (s * u, v, w)) for x, y, z, u, v, w in edge]
        for (a, b), (c, d) in pairwise(rows):
            f.quad(a, b, d, c, (GREEN, BRONZE, WEAR, BRONZE))
        _roll(f, [(*a, 4) for a, b in rows], WEAR)
        _roll(f, [(*b, 2.8) for a, b in rows], BRONZE)
        _roll(f, [(0, 664, 184, 1.7), (18 * s, 682, 184, 2), (39 * s, 731, 174, 2.8)], WEAR)
    _roll(f, [(0, 525, 166, 2), (-3, 574, 184, 2), (-6, 652, 184, 2), (-5, 668, 181, 1)], SHADE)
    for y, z in [(563, 180), (610, 184), (655, 182)]:
        _carve(f, [(4, y - 5, z, 4, 4, GREEN), (4, y, z, 6, 6, WEAR), (4, y + 5, z, 4, 4, BRONZE)], 8)


def _arm(f, s):
    def elbow(x, y, z, a, tone):
        pinch = exp(-(((y - 623) / 45) ** 2))
        y -= pinch * (10 * sin(a) * s + 9 * cos(a))
        return _cloth(x, y, z, a, tone)

    upper = [
        (148, 554, 145, 29, 37, SHADE),
        (153, 573, 144, 39, 61, GREEN),
        (152, 596, 134, 41, 69, BRONZE),
        (150, 608, 128, 37, 63, SHADE),
        (150, 615, 124, 43, 70, WEAR),
        (149, 627, 121, 40, 67, GREEN),
        (148, 634, 118, 41, 65, SHADE),
        (146, 642, 116, 47, 69, BRONZE),
        (143, 655, 110, 45, 63, GREEN),
        (140, 670, 107, 47, 68, BRONZE),
        (138, 704, 100, 45, 69, BRONZE),
        (135, 731, 96, 40, 65, BRONZE),
        (130, 754, 91, 36, 62, WEAR),
        (124, 774, 89, 33, 53, BRONZE),
        (117, 791, 90, 28, 35, WEAR),
        (110, 803, 90, 18, 18, WEAR),
    ]
    _carve(f, [(s * x, *rest) for x, *rest in upper], 22, elbow)
    # The cuff flares across the wrist, opening toward the clasped hands.
    rings = []
    for x, y, z, w, d, tone in [
        (151, 589, 141, 39, 40, GREEN),
        (150, 584, 174, 44, 44, BRONZE),
        (141, 572, 209, 44, 45, BRONZE),
        (128, 560, 237, 45, 42, WEAR),
        (110, 547, 265, 47, 38, BRONZE),
        (96, 540, 286, 49, 34, WEAR),
        (91, 536, 293, 50, 32, BRONZE),
        (88, 534, 296, 51, 33, LIGHT),
        (87, 533, 299, 48, 33, SHADE),
        (94, 536, 279, 41, 27, DEEP),
    ]:
        rim = []
        for i in range(18):
            a = tau * i / 18
            dx, dy = w * cos(a), d * sin(a)
            p = (s * (x + dx * 0.81 - dy * 0.27), y + dx * 0.07 + dy, z + dx * 0.72 + dy * 0.33)
            rim.append((p, tint(tone, DEEP, 0.38 * max(0, -sin(a)))))
        rings.append(rim)
    _shell(f, rings)
    _roll(
        f,
        [
            (s * 89, 531, 290, 26),
            (s * 72, 530, 310, 25),
            (s * 48, 531, 329, 24),
            (s * 31, 533, 341, 27),
            (s * 15, 541, 344, 21),
        ],
        GREEN,
        14,
    )
    for j in range(4):
        # Alternate the fingers vertically with each knuckle turning around
        # the far palm. Keep the thumbs crossed above the index fingers.
        y = 514 + 14 * j + s * 3.4
        z = 357 + 5 * sin(j)
        _roll(
            f,
            [
                (s * 48, y - 2, 336, 6),
                (s * 34, y, 347, 8),
                (s * 24, y + 3, z, 8),
                (s * 7, y + 6, z + 4, 7),
                (-s * 5, y + 5, z + 5, 7),
                (-s * 22, y - 1, z, 6),
                (-s * (28 + j * 2), y - 4, z - 10, 4),
            ],
            GREEN if s == 1 else BRONZE,
            9,
        )
    _roll(
        f,
        [
            (s * 46, 542, 317, 11),
            (s * 36, 553, 326, 12),
            (s * 19, 563, 332 + 6 * s, 10),
            (s * 4, 573, 336 + 8 * s, 9),
            (-s * 13, 577 + s * 4, 339 + 5 * s, 7),
            (-s * 21, 575 + s * 4, 336 + 5 * s, 4),
        ],
        WEAR,
        9,
    )


def _legs(f):
    # One shoe rests flat, the other points forward over the edge of the rock.
    for s in (-1, 1):
        _carve(
            f,
            [
                (s * 66, 361, 51, 52, 84, SHADE),
                (s * 68, 391, 115, 77, 160, GREEN),
                (s * 72, 427, 132, 74, 164, BRONZE),
                (s * 60, 469, 110, 50, 104, SHADE),
            ],
            18,
            _cloth,
        )
    _carve(
        f,
        [
            (40, 79, 302, 46, 55, SHADE),
            (38, 90, 302, 46, 55, BRONZE),
            (40, 111, 299, 40, 45, SHADE),
            (42, 158, 290, 39, 42, GREEN),
            (39, 227, 275, 44, 46, GREEN),
            (39, 299, 268, 49, 55, BRONZE),
            (35, 366, 259, 52, 56, BRONZE),
            (39, 397, 243, 47, 58, GREEN),
            (37, 431, 228, 37, 42, SHADE),
        ],
        22,
        _cloth,
    )
    _carve(
        f,
        [
            (33, 0, 364, 44, 98, DEEP),
            (32, 9, 365, 46, 100, SHADE),
            (30, 14, 368, 47, 99, BRONZE),
            (32, 28, 364, 46, 98, GREEN),
            (36, 40, 364, 41, 95, BRONZE),
            (37, 50, 341, 39, 76, BRONZE),
            (40, 75, 312, 35, 44, SHADE),
            (41, 99, 301, 31, 37, GREEN),
        ],
        22,
    )
    _carve(
        f,
        [
            (111, 244, 354, 38, 46, DEEP),
            (109, 251, 354, 41, 47, BRONZE),
            (106, 270, 350, 43, 47, WEAR),
            (104, 275, 348, 40, 45, GREEN),
            (95, 302, 349, 44, 47, BRONZE),
            (80, 335, 347, 49, 50, BRONZE),
            (65, 365, 345, 52, 54, WEAR),
            (50, 401, 334, 55, 61, BRONZE),
            (32, 437, 316, 56, 76, WEAR),
            (14, 463, 271, 63, 106, WEAR),
            (-12, 478, 244, 73, 106, BRONZE),
            (-25, 492, 224, 56, 79, WEAR),
            (-32, 501, 211, 25, 37, GREEN),
        ],
        22,
        _cloth,
    )
    _carve(
        f,
        [
            (187, 73, 438, 16, 17, SHADE),
            (185, 83, 437, 28, 35, BRONZE),
            (182, 103, 431, 37, 44, GREEN),
            (171, 137, 415, 39, 54, BRONZE),
            (153, 174, 393, 34, 53, GREEN),
            (136, 210, 370, 29, 42, GREEN),
            (122, 240, 359, 27, 34, SHADE),
            (110, 266, 351, 30, 34, DEEP),
        ],
        20,
    )
    # Layered lower edges of the papers curl under the right arm.
    for i in range(4):
        y = 381 + 21 * i
        _roll(
            f,
            [
                (36, y + 20, 279, 7),
                (70, y, 281, 8),
                (118, y - 8, 236, 9),
                (144, y + 7, 185, 8),
                (137, y + 34, 107, 5),
            ],
            (GREEN, SHADE, BRONZE, WEAR)[i],
        )


def _paper(f):
    """A ruled chart folds from the lap over the raised knee and hangs loose."""
    # y, z, left and right margins. The loose edge rolls away from the knee.
    edge = [
        (472, 135, -114, 99),
        (500, 199, -126, 96),
        (507, 255, -127, 79),
        (501, 312, -123, 59),
        (491, 359, -129, 29),
        (477, 391, -137, 7),
        (461, 407, -140, -1),
        (441, 418, -144, -6),
        (421, 424, -148, -10),
        (401, 427, -151, -14),
        (381, 429, -155, -17),
        (361, 430, -160, -20),
        (341, 431, -165, -23),
        (321, 433, -170, -26),
        (301, 438, -176, -30),
        (294, 441, -179, -33),
    ]

    def sheet(i, u, offset=0):
        y, z, a, b = edge[i]
        turn = min(1, i / 7)
        sag = 3 * sin(6 * u) + 1.8 * cos(17 * u + i / 7)
        return (
            a + (b - a) * u,
            y + sag + offset * (1 - turn) - (1 - turn) * 42 * (1 - u) ** 2,
            z - 35 * (1 - u) ** 2 * turn + 4 * sin(u * 11) + offset * turn,
        )

    prev = None
    for i in range(len(edge)):
        row = [(sheet(i, j / 14), tint(BRONZE, LIGHT, 0.54 * cos(j / 4 + i / 19) ** 4)) for j in range(15)]
        row += [(sheet(i, j / 14, -10), SHADE) for j in range(14, -1, -1)]
        if prev:
            for j in range(len(row)):
                strip = prev[j - 1], prev[j], row[j], row[j - 1]
                f.quad(*(p for p, _ in strip), tuple(color for _, color in strip))
        prev = row
    for i in (0, len(edge) - 1):
        for j in range(14):
            a, b = j / 14, (j + 1) / 14
            f.quad(sheet(i, a), sheet(i, b), sheet(i, b, -10), sheet(i, a, -10), GREEN)
    # Grouped grid from the photograph. The tiny markings are indistinct.
    for i in range(4, 15):
        columns = 3 if i < 7 else 6
        for j in range(1, 2 * columns + 1):
            a, b = j / 14, (j + 1) / 14
            p, q = sheet(i, a, 2), sheet(i, b, 2)
            f.quad(p, q, (q[0], q[1] - 1.7, q[2]), (p[0], p[1] - 1.7, p[2]), SHADE)
        if i == 14:
            break
        for j in range(columns + 1):
            u = (2 * j + 1) / 14
            f.quad(
                sheet(i, u, 2), sheet(i, u + 0.011, 2), sheet(i + 1, u + 0.011, 2), sheet(i + 1, u, 2), SHADE
            )


def _stone(f):
    rng = Random(218)

    def crags(x, y, z, a, tone):
        rough = 0.023 if y < 0.382 else 0.006
        shift = rough * 3 * sin(7 * a + 20 * y)
        p = x + shift * sin(a), y + rng.uniform(-rough, rough), z + shift * cos(a)
        return p, tint(tone, rng.choice(("#bd9d84", "#382d31")), rng.random() * 0.63)

    _carve(
        f,
        [
            (0, -0.035, 0.32, 0.92, 1.05, "#413839"),
            (-0.035, 0.09, 0.36, 0.9, 1.02, "#594949"),
            (0, 0.244, 0.34, 0.85, 0.96, "#6b5451"),
            (-0.06, 0.307, 0.33, 0.69, 0.89, "#8a6b60"),
            (0, 0.37, 0.36, 0.64, 0.82, "#735b56"),
            (0.02, 0.423, 0.36, 0.58, 0.76, "#775e58"),
        ],
        32 if f.detail else 7,
        crags,
    )
    f.box(0, 0.82, 0.061, 0.55, 0.81, 0.66, "#666362")
    if f.detail:
        f.box(0, 1.202, 0.049, 0.594, 0.064, 0.694, "#8a837c")
        for i in range(67):
            x, y = rng.uniform(-0.264, 0.206), rng.uniform(0.44, 1.13)
            f.tri(
                (x, y, 0.393),
                (x + 0.015, y + 0.01, 0.393),
                (x + rng.uniform(0.03, 0.065), y - 0.004, 0.393),
                rng.choice(("#8c8377", "#443f41", "#aba18e")),
            )


def _silhouette(f):
    _carve(
        f,
        [
            (0, 205, 0, 170, 133, GREEN),
            (0, 407, 24, 176, 163, SHADE),
            (0, 508, 52, 129, 140, GREEN),
            (0, 700, 85, 162, 116, BRONZE),
            (0, 791, 102, 130, 90, WEAR),
            (0, 840, 132, 52, 64, GREEN),
        ],
        7,
    )
    _carve(
        f,
        [
            (0, 711, 254, 17, 16, SHADE),
            (0, 786, 236, 53, 57, GREEN),
            (0, 842, 190, 78, 93, GREEN),
            (0, 922, 173, 63, 79, BRONZE),
            (0, 978, 168, 27, 37, LIGHT),
        ],
        6,
    )
    for s in (-1, 1):
        _roll(
            f,
            [(145 * s, 694, 94, 35), (152 * s, 580, 168, 50), (54 * s, 540, 314, 34), (0, 542, 342, 26)],
            BRONZE,
            5,
        )
    _roll(f, [(35, 20, 436, 28), (40, 60, 297, 46), (38, 389, 260, 52), (60, 413, 116, 66)], GREEN, 5)
    _roll(f, [(184, 82, 441, 31), (163, 150, 410, 39), (42, 444, 320, 66), (-60, 446, 131, 63)], BRONZE, 5)
    f.quad((-175, 294, 420), (-32, 294, 446), (44, 468, 405), (-131, 468, 377), BRONZE)
    f.quad((-131, 468, 377), (44, 468, 405), (64, 482, 168), (-131, 482, 168), WEAR)


def statue(base):
    _stone(base)
    f = _Casting(base.m, base.detail, base.x, base.z, base.yaw, base.lift)
    if not f.detail:
        _silhouette(f)
        return
    _coat(f)
    _face(f)
    _hair(f)
    _legs(f)
    for s in (-1, 1):
        _arm(f, s)
    _paper(f)
