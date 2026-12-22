"""Changhong Boya. A flowering lawn and stone pergola by the residences."""

from math import cos, sin, tau
from random import Random

from facade import Frame
from mesh import ring, tint

from .boya_statue import statue
from .garden_gate import branch

STONE, EDGE = "#b8aca0", "#d4c6ba"
BARK, LIME = "#604135", "#f4ecdf"


def _column(f):
    """A round granite shaft with a flared foot and a stepped capital."""
    last = None
    for y, r, shade in [
        (0.17, 0.244, "#918478"),
        (0.22, 0.254, STONE),
        (0.31, 0.238, EDGE),
        (0.39, 0.196, STONE),
        (0.41, 0.181, "#988c7d"),
        (0.45, 0.186, STONE),
        (2.88, 0.166, EDGE),
        (2.9, 0.193, "#8b8078"),
        (2.95, 0.195, STONE),
        (3.01, 0.219, "#9b8876"),
        (3.105, 0.253, EDGE),
    ]:
        rim = [f.p(r * cos(i * tau / 12), y, r * sin(i * tau / 12)) for i in range(12)]
        if last:
            f.m.band(last, rim, shade)
        last = rim
    f.box(0, 3.139, 0, 0.53, 0.084, 0.53, STONE)


def _vine(f, rng, side):
    """Canes spill over the edge of the lintel, climbing one side of a bay."""
    for i in range(5):
        angle = i * 1.1
        length = rng.uniform(1.5, 3.51)
        start = rng.uniform(-1.6, -0.73)
        path = []
        for j in range(12):
            h = 3.72 + 0.19 * sin(angle + j * 0.72) + rng.uniform(-0.1, 0.1)
            z = side * (0.28 + 0.19 * cos(angle + j * 0.61))
            path.append((start + j * length / 11, h, z, 0.035 - j * 0.0023))
        branch(f, path, 3)
        for j in range(1, 11):
            x, y, z, _ = path[j]
            tuft = f.at(x, z, rng.uniform(0, tau), lift=y)
            color = rng.choice(("#374736", "#54653d", "#726240", "#99644c", "#874328"))
            for s in (-1, 1):
                tuft.tri(
                    (0, 0, 0), (0.147, 0.11, 0.097 * s), (0.28, 0, 0), (BARK, tint(color, EDGE, 0.35), color)
                )
        if i in (0, 3):
            x, y, z, _ = path[4]
            branch(
                f,
                [
                    (x, y, z, 0.028),
                    (x + 0.15, 3.42, side * 0.31, 0.022),
                    (x + 0.19, 3.18, side * 0.31, 0.017),
                    (x + 0.43, 2.91, side * 0.35, 0.007),
                ],
                3,
            )


def _pergola(f):
    rng = Random(4026)
    f.box(0, 0.065, 0, 25.1, 0.22, 3.21, "#907f72")
    for side in (-1, 1):
        z = 1.17 * side
        f.box(0, 3.32, z, 25.53, 0.32, 0.38, "#958878")
        if not f.detail:
            for i in range(-4, 4):
                f.box(3.36 * (i + 0.5), 1.66, z, 0.34, 3, 0.34, STONE, cap_top=False, cap_bottom=False)
            for i in [-10.08, 10.08]:
                f.box(i, 0.57, z, 2.36, 0.14, 0.45, EDGE)
            continue
        f.box(0, 3.186, z, 25.54, 0.07, 0.415, "#695448")
        f.box(0, 3.46, z, 25.59, 0.06, 0.43, STONE)
        for i in range(-4, 4):
            post = f.at(3.36 * (i + 0.5), z)
            _column(post)
            if i in (-4, -1, 3):
                branch(
                    post,
                    [
                        (0.08, 0.175, side * 0.2, 0.06),
                        (-0.154, 0.61, side * 0.143, 0.05),
                        (-0.256, 1.47, -0.04, 0.05),
                        (-0.05, 2.06, -side * 0.218, 0.041),
                        (0.25, 2.62, 0, 0.04),
                        (0.3, 3.06, side * 0.24, 0.03),
                        (0, 3.65, side * 0.32, 0.015),
                    ],
                    4,
                )
        for i in range(-3, 4):
            x = i * 3.36
            _vine(f.at(x, z), rng, side)
            if i == 0:
                # The open middle bay meets the path from the dormitories.
                continue
            f.box(x, 0.609, z, 2.64, 0.107, 0.472, "#c8bdb7")
            for dx in (-0.84, 0.84):
                f.box(x + dx, 0.365, z, 0.198, 0.38, 0.38, "#ac9e95")
        f.box(0, 0.199, side * 1.51, 25.12, 0.049, 0.15, "#b5a395")
    # Exposed rafters bridge the two beams. Each projects past both faces.
    for j in range(-20, 21, 1 if f.detail else 2):
        x = j * 0.62
        if f.detail:
            f.box(x, 3.58, 0, 0.17, 0.188, 3.66, rng.choice(("#a49686", "#8b7e70", "#97887c")))
            for s in (-1, 1):
                f.box(x, 3.415, s * 1.465, 0.149, 0.143, 0.188, "#786b59")
        else:
            f.tile(x, 3.49, 0, 0.234, 3.69, "#958878")
    if f.detail:
        for i in range(-12, 13):
            f.tile(i, 0.178, 0, 0.987, 2.87, rng.choice(("#c9bdb0", "#bcb6aa", "#bab2ab")))
        for s in (-1, 1):
            f.box(0, 0.053, s * 1.734, 4.2, 0.112, 0.258, "#b5ab9e")


def _trunk(f, height):
    # The flowering trees fork low. Lime covers the first part of each limb.
    f.m.cyl(*f.p(0, 0.35, 0), 0.247, 0.71, LIME, 8)
    for i in range(4):
        arm = f.at(0, 0, i * 2.4)
        angle = sin(i * 2.1)
        x = 0.31 + 0.064 * angle
        lo = [arm.p(0.08 + 0.158 * cos(j * tau / 7), 0.54, 0.158 * sin(j * tau / 7)) for j in range(7)]
        hi = [arm.p(x + 0.138 * cos(j * tau / 7), 1.34, 0.08 + 0.138 * sin(j * tau / 7)) for j in range(7)]
        arm.m.band(lo, hi, LIME)
        branch(
            arm,
            [
                (x, 1.32, 0.08, 0.137),
                (0.67, 2.1, 0.024, 0.12),
                (0.8, 3.08, 0.17, 0.092),
                (0.95 + angle * 0.31, height * 0.58, -0.06, 0.064),
                (1.25 + angle * 0.55, height * 0.77, 0.24, 0.021),
            ],
            6,
        )


def _flowers(f, rng, radius):
    """Loose five-petalled blossoms among copper-tinted new leaves."""
    angle = rng.uniform(0, tau)
    tilt = rng.uniform(-1.24, 1.24)
    pink = rng.choice(("#ffdbdb", "#fff5e6", "#fcbeb3", "#f6cfce", "#fff3ef"))

    def petal(a, depth):
        x, y = radius * cos(a), radius * sin(a)
        return x, y * cos(tilt) - depth * sin(tilt), y * sin(tilt) + depth * cos(tilt)

    for i in range(5):
        a = angle + tau * i / 5
        f.tri(
            (0, 0, 0), petal(a - 0.45, 0.4 * radius), petal(a + 0.45, 0.47 * radius), ("#d48971", pink, pink)
        )
    f.tri((-radius, 0, 0), (0, 0.03, 0.045), (0.08, -0.09, 0), "#ad643f")


def _blossom_tree(f, rng, spread, h):
    if not f.detail:
        f.box(0, h * 0.23, 0, 0.42, h * 0.46, 0.42, BARK)
        for i in range(5):
            f.m.crown(
                *f.p(spread * 0.55 * cos(i * 2.4), h * (0.52 + i * 0.078), spread * 0.55 * sin(i * 2.4)),
                spread * 0.63,
                h * 0.35,
                "#fbd5c9",
                5,
                i,
            )
        return
    _trunk(f, h)
    for i in range(16):
        angle = (i % 4) * 2.4
        t = (i // 4 + 0.5) / 4
        arm = f.at(0, 0, angle)
        top = h * (0.53 + 0.5 * t) + rng.uniform(-0.4, 0.38)
        depth = spread * (0.97 - 0.79 * t * t)
        bend = rng.uniform(-0.76, 0.76)
        fork = (0.67, 2.1, 0.024)
        knee = (depth * 0.67, top * 0.77, bend * 0.65)
        branch(
            arm,
            [
                (*fork, 0.065),
                (0.96, top * 0.56, bend * 0.2, 0.054),
                (*knee, 0.039),
                (depth, top, bend, 0.019),
            ],
            5,
        )
        for j in (-2, -1, 0, 1, 2):
            dx = depth + rng.uniform(-0.42, 0.43)
            y = top + rng.uniform(-0.39, 0.33) - abs(j) * 0.19
            z = bend + 0.624 * j
            tip = arm.at(dx, z, rng.uniform(0, tau), lift=y)
            branch(arm, [(*knee, 0.034), (dx * 0.94, y - 0.38, z * 0.7, 0.029), (dx, y, z, 0.009)], 3)
            tip.m.crown(*tip.p(0, 0.03, 0), 0.32, 0.38, ("#ddaa92", "#e7bbad", "#e7b9a6")[j % 3], 4)
            for k in range(4):
                twig = tip.at(0, 0, k * 2.4)
                end = rng.uniform(0.32, 0.71), rng.uniform(0.18, 0.61), rng.uniform(-0.23, 0.26)
                twig.tri((0, 0.027, 0), (0, -0.027, 0), end, BARK)
                for t in (0.38, 0.76, 1.0):
                    x, v, u = end
                    _flowers(
                        twig.at(x * t, u * t, rng.uniform(0, tau), lift=v * t), rng, rng.uniform(0.116, 0.197)
                    )


def _groundcover(f, radius):
    """Soften the transition from the trunks and the rock to the level turf."""
    rng = Random(416)
    disk = ring(0, 0.013, 0, radius, 15)
    for i in range(len(disk)):
        f.tri(disk[i], disk[i - 1], (0, 0.013, 0), ("#a4c574", "#a4c574", "#493e28"))
    for i in range(14):
        angle = i * 2.4
        r = radius * rng.uniform(0.54, 0.89)
        tuft = f.at(r * cos(angle), r * sin(angle), angle)
        for j in range(5):
            blade = tuft.at(0, 0, j * 2.4)
            blade.tri(
                (-0.043, 0.009, 0),
                (0.043, 0.009, 0),
                (rng.uniform(-0.07, 0.07), rng.uniform(0.06, 0.22), rng.uniform(0.06, 0.16)),
                ("#526339", "#6c843d", rng.choice(("#a4b74c", "#8fb465", "#d3ba73"))),
            )


def _lawn(f):
    rng = Random(2031)
    for x, z, w, h in [(-4.21, -1.83, 3.28, 8.71), (8.08, -1.97, 2.65, 6.71)]:
        _blossom_tree(f.at(x, z), rng, w, h)
        if f.detail:
            _groundcover(f.at(x, z), 1.52)
    for x, z, h in [(2.65, -1.59, 10.76), (13.92, -1.64, 8.2), (-14.35, -2.11, 9.03)]:
        tree = f.at(x, z)
        if not f.detail:
            tree.box(0, h * 0.28, 0, 0.42, h * 0.56, 0.42, BARK)
            tree.m.crown(*tree.p(0, h * 0.68, 0), h * 0.17, h * 0.63, "#235042")
            continue
        _groundcover(tree, 1.42)
        tree.m.cyl(*tree.p(0, 0.61, 0), 0.23, 1.23, LIME, 9)
        branch(
            tree,
            [(0, 1.21, 0, 0.228), (-0.15, 2.65, 0, 0.21), (0.06, 4.1, 0.1, 0.142), (0, h * 0.92, 0, 0.043)],
            8,
        )
        for j in range(10):
            y = h * (0.45 + 0.055 * j)
            spread = h * (0.18 - 0.016 * j)
            tree.m.crown(
                *tree.p(0, y, 0), spread, h * 0.256, rng.choice(("#1e493d", "#305844", "#375844")), 7, j
            )
            for k in range(6):
                limb = tree.at(0, 0, j * 2.4 + k * tau / 6, lift=y + 0.22 * sin(7 * j + 2 * k))
                branch(
                    limb, [(0, 0, 0, 0.081), (spread * 0.56, -0.24, 0, 0.051), (spread, -0.24, 0, 0.02)], 4
                )
                limb.m.crown(
                    *limb.p(spread * (0.86 + 0.23 * cos(5 * j + 2 * k)), -0.19, 0),
                    spread * 0.52,
                    0.83,
                    rng.choice(("#1e4637", "#2f6247", "#456943")),
                    4,
                )
    if not f.detail:
        return
    _groundcover(f.at(-1, 2.35), 1.29)
    # Stepping stones curve around the statue and back to the ring path.
    for i in range(-29, 31):
        x = i * 0.772
        z = 5.63 - 0.004 * x * x + 0.99 * sin(0.19 * x)
        f.box(
            x,
            0.029,
            z,
            0.68,
            0.09,
            1.16,
            rng.choice(("#c4bab1", "#b3a698", "#b9afa5")),
            -0.008 * x + 0.188 * cos(0.19 * x),
        )
    for i in range(14):
        f.box(
            0.13 + 0.7 * sin(i * 0.16),
            0.024,
            -4.58 + i * 0.702,
            1.14,
            0.081,
            0.61,
            "#c4bbb0",
            -0.159 * cos(i * 0.16),
        )
    for i in range(520):
        x, z = rng.uniform(-15, 15), rng.uniform(-4.8, 8)
        leaf = f.at(x, z, rng.uniform(0, tau))
        leaf.tri(
            (-0.077, 0.014, 0),
            (0, 0.043, 0.047),
            (0.126, 0.018, 0),
            rng.choice(("#ffcfbb", "#c2774a", "#dec69e", "#ffcdbf", "#955134")),
        )


def boya(m, detail):
    lawn = Frame(m, detail, 182, 127, 0)
    _pergola(lawn.at(-1, -6.8))
    _lawn(lawn)
    statue(lawn.at(-1, 2))
