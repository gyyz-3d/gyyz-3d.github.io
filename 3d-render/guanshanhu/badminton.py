"""Blue doubles courts, portable nets and planting inside the teaching blocks."""

from math import cos, pi, sin, tau
from random import Random

from mesh import ring


def mobile_post(f, reach):
    """Local +z points out from the doubles sideline toward the ballast."""
    f.tile(0.03, 0.274, reach / 2, 0.46, reach + 0.06, "#246755")
    f.box(0, 0.33, reach * 0.64, 0.37, 0.15, reach * 0.72, "#ffa920")
    # Open-ended posts run into the ballast. The folded top tape caps them.
    for d in (-0.035, 0.035):
        f.face(0, 1.04, d, 0.07, 1.57, "#f6ad2e")
        f.at(0, 0, pi / 2).face(0, 1.04, d, 0.07, 1.57, "#e89b2e")
    f.tile(0, 0.317, 0, 0.39, 0.081, "#eda42f")
    toe = reach * 0.3
    f.quad((0, 0.29, 0), (0, 0.29, toe), (0, 0.398, toe), (0, 0.48, 0), "#d88219")
    f.quad(
        (0, 0.69, 0),
        (0, 0.407, reach * 0.84),
        (0, 0.407, reach * 0.95),
        (0, 0.73, 0),
        "#ffbe43",
    )
    for s in (-1, 1):
        f.at(s * 0.201, reach * 0.85, pi / 2).face(0, 0.319, 0, 0.115, 0.121, "#443f35")


def net(f, scale, sag):
    # The depth offset keeps the warp and weft distinct after vertex quantization.
    span = 3.05 * scale + 0.048
    divisions = 7 if scale < 1 else 9
    for s in (-1, 1):
        mobile_post(f.at(0, span * s, 0 if s > 0 else pi), 0.28 if scale < 1 else 0.56)
    cloth = f.at(0, 0, pi / 2)
    for sign in (-1, 1):
        cloth.face(sign * (span - 0.06), 1.449, 0.022, 0.052, 0.75, "#f0ede0")
    for j in range(-2, 2):
        a, b = j * span / 2, (j + 1) * span / 2
        u, v = (1.824 - sag * (1 - (x / span) ** 2) for x in (a, b))
        cloth.quad((a, u, 0.03), (b, v, 0.03), (b, v, -0.03), (a, u, -0.03), "#fffbe8")
        cloth.quad(
            (a, u - 0.065, 0), (b, v - 0.065, 0), (b, v, 0), (a, u, 0), "#f9f4e6"
        )
        cloth.quad(
            (a, u - 0.78, 0), (b, v - 0.78, 0), (b, v - 0.75, 0), (a, u - 0.75, 0), "#282c3b"
        )
        for i in range(5):
            y, h = u - 0.75 + 0.164 * i, v - 0.75 + 0.164 * i
            cloth.quad(
                (a, y, 0), (b, h, 0), (b, h + 0.016, 0), (a, y + 0.016, 0), "#383848"
            )
        for k in range(1 if j == -2 else 0, divisions):
            t = k / divisions
            cloth.face(
                a + t * (b - a), u + t * (v - u) - 0.402, 0.017, 0.016, 0.71, "#403948"
            )


def court(f, scale, sag):
    # Butt the white strips together instead of layering parallel decals.
    line = 0.054 if f.detail else 0.133
    length, width = 13.4 * scale, 6.1 * scale
    if f.detail:
        # Adjacent rolls of blue surfacing meet at the same height.
        strips = ("#356dc0", "#366fc2", "#346ec3", "#356dc0")
        rolls = 4 if scale < 1 else 6
        step = 5.18 * scale / rolls
        for j in range(rolls):
            f.tile(0, 0.271, (j + 0.5 - rolls / 2) * step, length, step, strips[j % 4])
        for s in (-1, 1):
            f.tile(0, 0.271, s * 2.82 * scale, length, 0.46 * scale, "#3067b9")
    else:
        f.tile(0, 0.271, 0, length, width, "#326cbe")
    for s in (-1, 1):
        f.tile(0, 0.288, (width - line) * s / 2, length, line, "#f1f3ee")
        f.tile((length - line) * s / 2, 0.288, 0, line, width - 2 * line, "#f1f3ee")
        if f.detail:
            f.tile(0, 0.305, s * 2.59 * scale, length - 2 * line, line, "#dceaf4")
            f.tile(4.34 * s * scale, 0.305, 0, 4.72 * scale - line, line, "#dceaf4")
            for mark in (1.98, 5.94):
                f.tile(s * mark * scale, 0.288, 0, line, width - 2 * line, "#e7eff1")
    if f.detail:
        net(f, scale, sag)
    else:
        f.tile(0, 1.81, 0, 0.14, width + 0.1, "#faf5e3")


def trunk(f, height, radius):
    """Square mossy cut-out and a short whitewashed foot."""
    f.tile(0, 0.272, 0, 1.43, 1.43, "#305747")
    # A shallow, irregular contact shadow is contained within the tree lane.
    rim = ring(*f.p(0.21, 0.263, -0.22), 1.96, 8, f.yaw)
    for j in range(1, 7):
        f.m.tri(rim[0], rim[j + 1], rim[j], "#27876e")
    f.tile(0, 0.289, 0, 1.31, 1.31, "#62763f")
    for i in range(4):
        edge = f.at(0, 0, i * pi / 2)
        edge.tile(0, 0.315, 0.69, 1.38, 0.09, "#c1bfa9")
        edge.face(0, 0.286, 0.735, 1.47, 0.058, "#747772")
    base, paint, top = (
        ring(*f.p(0, y, 0), r, 5)
        for y, r in ((0.28, radius), (1.33, radius * 0.92), (height, 0.05))
    )
    f.m.band(base, paint, "#f1eedb")
    f.m.band(paint, top, "#53433c")


def plum(yard, x, z, rng):
    f = yard.at(x, z)
    h, angle = rng.uniform(4.52, 5.22), rng.random() * tau
    if not f.detail:
        f.face(0, h / 2, 0, 0.24, h, "#614435")
        f.m.crown(*f.p(0, h, 0), 1.86, 2.26, "#884857", 4, angle)
        return
    trunk(f, h, 0.156)
    f.m.crown(*f.p(0, h + 0.48, 0), 1.09, 1.81, "#a35764", 5, angle)
    for i, color in enumerate(("#804255", "#92475b", "#753d4e", "#984c5a")):
        arm = f.at(0, 0, angle + i * pi / 2)
        reach, y = rng.uniform(0.99, 1.26), h + rng.uniform(-0.43, 0.26)
        fork = ring(*arm.p(0.52, y - 1.5, 0), 0.069, 3)
        f.m.band(ring(*arm.p(0, 1.74 + i * 0.18, 0), 0.086, 3), fork, "#4e3936")
        f.m.band(fork, ring(*arm.p(reach, y, 0), 0.036, 3), "#53373a")
        arm.tri((0.5, y - 1.57, 0), (0.57, y - 1.49, 0), (0.87, y, 0.6), "#543838")
        f.m.crown(*arm.p(reach, y, 0), 0.97, 1.8, color, 4, angle + i)
    # Windblown leaves sit above the paint, both on and off the playing area.
    for _ in range(13):
        a, r = rng.random() * tau, rng.uniform(0.86, 3.49)
        dx, dz = r * cos(a), r * sin(a)
        if abs(x + dx) > 19.5 or abs(z + dz) > 8.0:
            continue
        leaf = f.at(dx, dz, rng.random() * pi)
        leaf.tri((-0.061, 0.323, 0), (0, 0.331, 0.052), (0.048, 0.323, 0), "#714039")


def lamp(f):
    """Black courtyard standard with a flared diffuser and square hood."""
    if not f.detail:
        f.face(0, 2.02, 0, 0.11, 3.54, "#313337")
        f.tile(0, 3.9, 0, 1, 1, "#424342")
        return
    f.m.cyl(*f.p(0, 0.56, 0), 0.093, 0.65, "#24262c", 5)
    f.m.cyl(*f.p(0, 2.067, 0), 0.045, 2.4, "#30323a", 5)
    neck = ring(*f.p(0, 3.24, 0), 0.064, 4, pi / 4 + f.yaw)
    for y, r, color in (
        (3.42, 0.21, "#21242a"),
        (3.86, 0.61, "#b5b5a4"),
        (3.94, 0.7, "#24272c"),
    ):
        rim = ring(*f.p(0, y, 0), r, 4, pi / 4 + f.yaw)
        f.m.band(neck, rim, color)
        neck = rim
    f.m.quad(*reversed(rim), "#444647")
    for i in range(4):
        side = f.at(0, 0, i * pi / 2)
        side.quad(
            (0.11, 3.38, 0.14),
            (0.16, 3.38, 0.14),
            (0.47, 3.89, 0.47),
            (0.41, 3.89, 0.47),
            "#26272b",
        )


def cedar(f, rng):
    """Widely spaced whorls of upswept boughs above an exposed central trunk."""
    if not f.detail:
        f.face(0, 7.8, 0, 0.41, 15.16, "#56463b")
        for i in range(4):
            f.m.crown(
                *f.p(0, 6.65 + i * 2.85, 0), 3.28 - i * 0.74, 3.52, "#4a7558", 5, i
            )
        return
    trunk(f, 16.2, 0.245)
    tones = ("#44694f", "#537a56", "#527560", "#66845e")
    for i in range(11):
        y = 5.16 + i * 1.036
        for j in range(6):
            b = f.at(0, 0, i * 2.4 + j * pi / 3)
            length = (3.36 - 0.24 * i) * rng.uniform(0.84, 1.07)
            tip = y + rng.uniform(0.4, 1.1)
            b.quad(
                (0, y, 0),
                (length, tip, 0),
                (length, tip + 0.029, 0),
                (0, y + 0.095, 0),
                "#53453c",
            )
            color = rng.choice(tones)
            for k in range(2):
                x = length * (0.52 + k * 0.35)
                h = y + (tip - y) * x / length
                for s in (-1, 1):
                    edge = (x + 0.09, h + rng.uniform(-0.14, 0.19), s * length * 0.24)
                    peak = (x - 0.08, h + 0.37, 0)
                    b.tri((x - 0.31 * length, h - 0.13, 0), edge, peak, color)
                    b.tri(peak, edge, (x + length * 0.28, h + 0.13, 0), color)
    f.m.crown(*f.p(0, 16.14, 0), 0.59, 1.92, tones[2], 5)


def sports_yard(f, index):
    """Keep the raised walk and diagonal gallery view open in each yard."""
    rng = Random(199 + index)
    # The green apron runs right up to the wall behind the projecting stairs.
    f.box(0, 0.18, 0.39, 45.8, 0.15, 19.86, "#309e80" if index != 1 else "#2c9276")
    if f.detail:
        f.tile(0, 0.272, -9.07, 45.8, 0.19, "#31514b")
        f.tile(0, 0.272, -8.94, 45.8, 0.066, "#79bf99")
        for x in range(-22, 23, 2):
            f.tile(x, 0.297, -9.07, 0.095, 0.19, "#95b5aa")
    if index == 1:
        for x in (-10.7, 10.7):
            for z in (-4.16, 4.16):
                court(f.at(x, z), 1, 0.085)
        cedar(f, rng)
        for x in (-16, -5.53, 5.53, 16):
            lamp(f.at(x, 0))
    elif index == 2:
        # From the opposite gallery three courts run end to end along the wall.
        # The near row and the planting at either end are approximate.
        for x, sag in ((-14.48, 0.13), (0, 0.18), (14.48, 0.15)):
            court(f.at(x, 4.65), 1, sag)
        for side in (-1, 1):
            court(f.at(7.28 * side, -4.53), 1, 0.12)
            for x, z in ((18.9, -6.45), (16.55, -2.74), (19.98, 0.07)):
                plum(f, side * x, z, rng)
            lamp(f.at(12.46 * side, 0))
        plum(f, -5.56, 0, rng)
    else:
        # Three abreast. Scale the painted plan uniformly, retaining post height.
        for x in (-9.2, 9.2):
            for z, sag in ((-5.9, 0.16), (0, 0.28), (5.9, 0.21)):
                court(f.at(x, z), 0.8, sag)
        for x, z in ((-17.5, -5.5), (-17.5, 0), (17.5, -5.4), (17.5, 4.8)):
            plum(f, x, z, rng)
        for z in (-5.93, -1.86, 5.1):
            plum(f, 0.44, z, rng)
