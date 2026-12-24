"""Central Square pool and its two red timber bridges. South is local +z."""

from itertools import pairwise
from math import cos, pi, sin, sqrt, tau
from random import Random

from mesh import tint

WATER = 0.729
NORTH_RISE = 0.8
RED, DARK, GLAZE = "#d73830", "#742325", "#f46450"


def timber(f, x, z, y, end, top, w, h, color, highlight):
    """A continuous beam between two z stations. Ends are buried in the joints."""
    l, r = x - w / 2, x + w / 2
    f.quad((r, y, z), (l, y, z), (l, top, end), (r, top, end), highlight)
    f.quad((l, y - h, z), (r, y - h, z), (r, top - h, end), (l, top - h, end), DARK)
    for u in (l, r):
        f.quad((u, y, z), (u, top, end), (u, top - h, end), (u, y - h, z), color)


def _post_trim(f):
    """Bevel the square post caps and pick out the fasteners at both rail heights."""
    for i in range(4):
        side = f.at(0, 0, i * pi / 2)
        side.quad(
            (-0.115, 1.19, 0.115), (0.115, 1.19, 0.115),
            (0.083, 1.217, 0.083), (-0.083, 1.217, 0.083), "#ed6754",
        )
        side.face(0, 1.037, 0.104, 0.204, 0.044, "#a32d2b")
        side.face(0.088, 0.548, 0.103, 0.021, 0.902, "#e65545")
        side.face(-0.093, 0.548, 0.103, 0.016, 0.902, "#ac332e")
        if i % 2:
            for h in (0.153, 0.851):
                for j in range(8):
                    a, b = j * tau / 8, (j + 1) * tau / 8
                    side.tri(
                        (0, h, 0.119),
                        (0.033 * cos(a), h + 0.033 * sin(a), 0.104),
                        (0.033 * cos(b), h + 0.033 * sin(b), 0.104),
                        "#e9ba7d" if j < 4 else "#a76743",
                    )
    f.tile(0, 1.217, 0, 0.166, 0.166, "#cb4538")


def bridge(f):
    """Low arch with square posts, broad crossed rails and a boarded fascia."""

    def height(z):
        return 1.47 - 0.47 * (z / 3.06) ** 2

    stations = [-3.06, -1.53, 0, 1.53, 3.06]
    for s in (-1, 1):
        x = 1.17 * s
        for z in stations:
            y = height(z)
            f.box(x, y + 0.51, z, 0.204, 1.18, 0.204, RED)
            if f.detail:
                f.box(x, y + 1.1, z, 0.26, 0.08, 0.26, DARK)
                f.box(x, y + 1.16, z, 0.23, 0.06, 0.23, GLAZE)
                _post_trim(f.at(x, z, lift=y))
                for side in (-1, 1):
                    f.face(x, y + 0.91, z + 0.111 * side, 0.062, 0.062, "#e8b875")
                # Continue the post down to the boarded arch, with a dark foot.
                f.box(x, y - 0.166, z, 0.276, 0.29, 0.184, "#902723")
                f.box(x, y + 0.048, z, 0.224, 0.096, 0.224, "#ae302b")
        for a, b in pairwise(stations):
            y, t = height(a), height(b)
            timber(f, x, a, y + 0.926, b, t + 0.926, 0.156, 0.135, RED, GLAZE)
            timber(f, x, a, y + 0.206, b, t + 0.206, 0.128, 0.115, "#b7332d", "#df5140")
            if f.detail:
                for dx in (-0.077, 0.077):
                    u = x + dx
                    f.quad(
                        (u, y + 0.93, a), (u, t + 0.93, b),
                        (u - dx * 0.2, t + 0.93, b), (u - dx * 0.2, y + 0.93, a),
                        "#ff9270",
                    )
            # The braces lap in separate planes and disappear into the posts.
            for sign, u, v in ((1, 0.85, 0.19), (-1, 0.19, 0.85)):
                timber(f, x + sign * 0.032, a, y + u, b, t + v, 0.064, 0.089, RED, GLAZE)

    planks = ("#bb5141", "#be4939", "#c45b48", "#b44a3e")
    count = 36 if f.detail else 8
    for i in range(count):
        a, b = 6.12 * (i / count - 0.5), 6.12 * ((i + 1) / count - 0.5)
        y, t = height(a), height(b)
        if not f.detail:
            timber(f, 0, a, y, b, t, 2.6, 0.31, "#a63731", "#bf5946")
            continue
        timber(f, 0, a, y, b, t, 2.6, 0.086, "#b83c34", planks[i % len(planks)])
        f.tile(0, y + 0.006, a, 2.6, 0.014, "#73332a")
        for s in (-1, 1):
            # Narrow, tapered grain follows the deck boards across the arch.
            u = 0.58 + 0.23 * cos(i * 1.7 + s)
            f.tri(
                (s * 1.11, y + 0.005, a + 0.048), (s * u, y + 0.006, a + 0.062),
                (s * (u - 0.62), y + 0.005, a + 0.05), "#994035",
            )
            # Red vertical boards below the overhanging deck, shadowed at the lip.
            timber(f, s * 1.147, a, y - 0.086, b, t - 0.086, 0.23, 0.236, "#b74338", DARK)
            x = s * 1.27
            f.quad(
                (x, y - 0.086, a), (x, t - 0.086, b),
                (x, t - 0.129, b), (x, y - 0.129, a), DARK,
            )
            f.quad(
                (x, y - 0.129, a), (x, y - 0.129, a + 0.011),
                (x, y - 0.322, a + 0.011), (x, y - 0.322, a), "#852c29",
            )

    # The plaza end lands directly on the high bank. Only the street end has steps.
    f.box(0, 0.958, -3.44, 2.6, 0.084, 0.76, "#a44336")
    if f.detail:
        for i in range(1, 5):
            f.tile(0, 1.006, -3.06 - 0.152 * i, 2.6, 0.014, "#74322c")
    f.box(0, 0.56, 3.44, 2.6, 0.88, 0.76, "#a44336")
    steps = 7 if f.detail else 3
    depth, rise = (6.05 - 3.82) / steps, 0.88 / steps
    for i in range(steps):
        z, y = 3.82 + depth * (i + 1), 1 - rise * i
        f.tile(0, y, z - depth / 2, 2.6, depth, "#c15c48")
        f.face(0, y - rise / 2, z, 2.6, rise, "#9d4034")
        for x in (-1.3, 1.3):
            f.quad((x, 0.12, z), (x, 0.12, z - depth), (x, y, z - depth), (x, y, z), DARK)
        if f.detail:
            f.face(0, y - 0.017, z + 0.006, 2.6, 0.034, "#d87258")
    if f.detail:
        for i in range(1, 5):
            f.tile(0, 1.006, 3.06 + 0.152 * i, 2.6, 0.014, "#74322c")


def north_bank(f):
    """Paving meets the stone coping and gently grades back into the square."""
    y, ground = 0.12 + NORTH_RISE, 0.124
    edge, back, foot = -3.06, -9.25, -17.25
    w, verge = 13, 18.5
    f.tile(0, y, (edge + back) / 2, 2 * w, edge - back, "#dad5c9")
    f.quad((-w, y, back), (w, y, back), (w, ground, foot), (-w, ground, foot), "#ded9ce")
    for s in (-1, 1):
        # Let the sides fall away outside the bridge paths.
        x, end = s * w, s * verge
        f.quad((x, y, edge), (x, y, back), (end, ground, back), (end, ground, edge), "#d7d2c7")
        f.tri((x, y, back), (x, ground, foot), (end, ground, back), "#d9d4c9")
        f.tri((x, y, edge), (x, 0.12, edge), (end, 0.12, edge), "#a7a397")
    if not f.detail:
        return
    # Preserve the square's paired red inlays over the grade break.
    for i in range(-25, 26):
        x = i / 2
        f.tile(x, y + 0.007, (edge + back) / 2, 0.022, edge - back, "#b4aea7")
        f.quad(
            (x, y + 0.007, back),
            (x + 0.021, y + 0.007, back),
            (x + 0.021, ground + 0.007, foot),
            (x, ground + 0.007, foot),
            "#b4aea7",
        )
    for i in range(28):
        z = back + i * 0.5 - 7.74
        level = y - max(0, back - z) * (y - ground) / (back - foot)
        f.tile(0, level + 0.014, z, 2 * w, 0.022, "#b5afa5")
    # Each strip meets the diagonal seam of the side slope at a different z.
    # Continue the paired bands without floating above the triangular returns.
    for s in (-1, 1):
        for x in (12.3, 14.3):
            sides = []
            for u in (x - 0.065, x + 0.065):
                fraction = max(0, u - w) / (verge - w)
                start = foot + fraction * (back - foot)
                top = y - fraction * (y - ground) + 0.029
                sides.append(((s * u, 0.153, start), (s * u, top, back), (s * u, top, -5.95)))
            left, right = sides
            for i in range(2):
                f.quad(left[i], right[i], right[i + 1], left[i + 1], "#b58476")
        for z in (-15.75, -13.75):
            level = y - (back - z) * (y - ground) / (back - foot) + 0.036
            end = w + (verge - w) * (z - foot) / (back - foot)
            f.tile(s * w / 2, level, z, w, 0.13, "#b58476")
            f.quad(
                (s * w, level, z - 0.065), (s * w, level, z + 0.065),
                (s * end, 0.16, z + 0.065), (s * end, 0.16, z - 0.065), "#b58476",
            )


def _water(f):
    """Sky, shelter beneath the basins, and short broken reflections under the rails."""
    nx, nz = 144, 32
    previous = []
    for j in range(nz + 1):
        z = 5.36 * (j / nz - 0.5)
        row = []
        for i in range(nx + 1):
            x = 25.24 * (i / nx - 0.5)
            wave = sin(x * 8 + z * 21) + 0.6 * cos(x * 7 - z * 42)
            tone = tint("#367768", "#aed3a9", 0.15 + 0.35 * (z / 2.68) ** 2 + 0.08 * wave)
            d = min(max(abs(x), abs(z)), max(abs(abs(x) - 2.62), abs(abs(z) - 1.27)))
            shade = min(1, max(0, (1.5 - d) * 0.88 + 0.08 * wave))
            tone = tint(tone, "#163c33", shade)
            bridge_edge = abs(abs(x) - 10.75) + 0.11 * wave
            if bridge_edge < 1.45:
                tone = tint("#21463b", "#446651", 0.2 + 0.11 * wave)
            elif bridge_edge < 1.78:
                tone = tint(tone, "#a05438", 0.35 + 0.16 * wave)
            row.append(((x, WATER, z), tone))
        if previous:
            for i in range(nx):
                points, colors = zip(row[i], row[i + 1], previous[i + 1], previous[i])
                f.quad(*points, colors)
        previous = row


def basin(f):
    f.box(0, 0.418, 0, 26, 0.613, 6.12, "#6a6d6a")
    # Green shallows darken towards the sculpture and beneath each arch.
    if f.detail:
        _water(f)
    else:
        deep, edge = "#427867", "#95b89a"
        f.tile(0, WATER, 1.34, 25.24, 2.68, (edge, deep, deep, edge))
        f.tile(0, WATER, -1.34, 25.24, 2.68, (deep, edge, edge, deep))
    for s in (-1, 1):
        for wall, length in (
            (f.at(0, s * 2.68, pi if s == 1 else 0), 26),
            (f.at(s * 12.62, 0, pi * s / 2), 5.36),
        ):
            wall.box(0, 0.781, -0.19, length, 0.148, 0.38, "#586e64")
            wall.box(0, 0.888, -0.19, length, 0.076, 0.401, "#b7ad9b")
            if f.detail:
                # Turquoise lining under a segmented stone lip, visible from the flags.
                wall.face(0, 0.785, 0.004, length, 0.105, "#319895")
                wall.face(0, 0.837, 0.016, length, 0.027, "#44534c")
                wall.face(0, 0.779, 0.006, length, 0.012, "#9aab99")
                for i in range(1, int(length / 0.2)):
                    wall.face(i * 0.2 - length / 2, 0.788, 0.01, 0.011, 0.124, "#79887c")
                for i in range(1, int(length)):
                    x = i - length / 2
                    wall.tile(x, 0.931, -0.19, 0.019, 0.395, "#948e84")
                    wall.face(x, 0.888, 0.021, 0.019, 0.076, "#877f73")
        if not f.detail:
            f.tile(10.75 * s, 0.733, 0, 2.8, 5.36, "#335a4e")
            continue
        for z in (-2.59, 2.59):
            f.tile(6.38 * s, 0.736, z, 12.45, 0.17, "#587562")
        rng = Random(161 + s)
        for _ in range(132):
            x, z = rng.uniform(0.5, 12.12), rng.uniform(-2.52, 2.52)
            w, d = rng.uniform(0.11, 0.46), rng.uniform(0.012, 0.053)
            if x > 9.33:
                color = rng.choice(("#304e43", "#496851", "#293f3b"))
            elif x > 8.83:
                color = rng.choice(("#a57258", "#476553"))
            else:
                color = rng.choice(("#81a98e", "#577d65", "#c0d8b3", "#759878"))
            x *= s
            f.tri((x - w, 0.743, z), (x + w, 0.743, z + d), (x + w / 4, 0.743, z - d), color)


def spray(f, seed):
    """A spherical manifold of steel spokes and fine falling fans of spray."""
    rng = Random(seed)
    hub = 1.6
    if not f.detail:
        for stem in (f, f.at(0, 0, pi / 2)):
            stem.face(0, 1.16, 0, 0.082, 0.89, "#716f62")
        for i in range(8):
            arm = f.at(0, 0, i * pi / 4)
            y = 1.7 + 0.27 * sin(i * 2.4)
            arm.tri((0, hub, 0), (0.48, y, -0.074), (0.48, y, 0.074), "#b3af9f")
            arm.quad(
                (0.48, y, -0.074), (0.48, y, 0.074), (0.77, WATER, 0.13), (0.77, WATER, -0.13), "#c5e7e4"
            )
        return
    f.m.cyl(*f.p(0, 1.16, 0), 0.035, 0.89, "#878778", 6)
    f.m.crown(*f.p(0, hub, 0), 0.086, 0.165, "#8a7e67", 5)
    # Broken concentric ripples at the foot of the dandelion sprays.
    for i in range(24):
        if (i + seed) % 5:
            a, b = i * pi / 12, (i + 0.86) * pi / 12
            r = 0.84 + 0.04 * sin(3 * a)
            f.quad(*[(q * cos(t), WATER + 0.032, q * sin(t))
                     for q, t in ((r, a), (r, b), (r + 0.05, b), (r + 0.05, a))], "#dbf5ee")
    # Evenly distribute spokes over a sphere, leaving a gap around the stem.
    for i in range(36):
        a = i * 2.39996
        arm = f.at(0, 0, a)
        dy = 1 - (i + 0.5) / 19
        r, y = 0.48 * sqrt(1 - dy * dy), hub + 0.48 * dy
        arm.quad((0, hub, -0.012), (0, hub, 0.012), (r, y, 0.012), (r, y, -0.012), "#938775")
        dx, dh = dy * 0.011, r * 0.023
        arm.quad(
            (-dx, hub + dh, 0), (dx, hub - dh, 0), (r + dx, y - dh, 0), (r - dx, y + dh, 0), "#d0c9b7"
        )
        speed = rng.uniform(0.23, 0.44)
        fall = y + speed * dy - WATER
        x = r
        for j in range(1, 10):
            t = j / 9
            u = r + speed * t
            v = hub + 0.48 * dy + speed * dy * t - fall * t * t
            if j < 7 or rng.random() < 0.72:
                w = 0.015 - t * 0.009
                arm.quad(
                    (x, y, -w),
                    (x, y, w),
                    (u, v, w),
                    (u, v, -w),
                    rng.choice(("#c5e7e4", "#f4fffa", "#96d6d9")),
                )
                # A second, tilted facet keeps the falling strand visible end-on.
                arm.quad(
                    (x, y, w), (x + w, y, 0), (u + w, v, 0), (u, v, w),
                    "#85c4c5" if j < 6 else "#b2dfda",
                )
            x, y = u, v
        for _ in range(4):
            t = rng.random()
            x = r + speed * t + rng.uniform(-0.07, 0.08)
            y = hub + 0.48 * dy + speed * dy * t - fall * t * t
            z = rng.uniform(-0.12, 0.12)
            arm.tri((x, y + 0.035, z), (x, y, z + 0.019), (x + 0.019, y, z - 0.016), "#eefdf7")
    for r in (0.71, 0.86, 1.04):
        for i in range(16):
            a, b = i * tau / 16, (i + rng.uniform(0.4, 1)) * tau / 16
            f.quad(
                (r * cos(a), 0.753, r * sin(a)),
                (r * cos(b), 0.753, r * sin(b)),
                ((r - 0.035) * cos(b), 0.753, (r - 0.035) * sin(b)),
                ((r - 0.02) * cos(a), 0.753, (r - 0.02) * sin(a)),
                "#afe4dd",
            )


def _frond(f, height, length, lift, tone):
    """A gently arched midrib carrying two ranks of tapered leaflets."""
    def spine(t, width=0):
        return length * t, height + (lift - 0.16) * t + 1.49 * t * (1 - t), width

    for j in range(9):
        t, u = j / 9, (j + 1) / 9
        f.quad(spine(t, -0.012), spine(u, -0.008), spine(u, 0.008), spine(t, 0.012), "#94a54c")
        if not j:
            continue
        for sign in (-1, 1):
            x, y, _ = spine(t + 0.08)
            spread = 0.17 * sin(t * pi) ** 0.68
            tip = (x + 0.028, y - 0.47 * spread, sign * spread)
            color = tone if sign > 0 else "#5f8a42"
            f.tri(spine(t - 0.06), spine(t + 0.054), tip, ("#244e37", color, "#89a750"))


def cycad(f, pot, angle, *, pinnate=False):
    base, top = (0.74, 1.5) if pot else (0.51, 1.04)
    if not f.detail:
        f.box(0, (top + base) / 2, 0, 0.23, top - base, 0.23, "#624932")
        if pot:
            f.box(0, 0.43, 0, 0.75, 0.62, 0.75, "#947255")
        for i in range(8):
            leaf = f.at(0, 0, angle + i * 2.4)
            leaf.tri((0, top, 0), (1.08, top + 0.25, 0), (0.45, top + 0.5, -0.34), "#416239")
            leaf.tri((0, top, 0), (0.55, top + 0.66, 0.22), (0.6, top + 0.91, 0), "#668649")
        return

    if pot:
        # Flared glazed planter with a rolled lip and a narrow gold band.
        profile = [(0.12, 0.29), (0.2, 0.36), (0.66, 0.43), (0.69, 0.46), (0.75, 0.46)]
        for i in range(10):
            u, v = tau * i / 10, tau * (i + 1) / 10
            for ((a, r), (b, s)), color in zip(
                pairwise(profile), ("#63503b", "#896048", "#c9a26a", "#694c35")
            ):
                f.quad(
                    (r * cos(u), a, r * sin(u)),
                    (s * cos(u), b, s * sin(u)),
                    (s * cos(v), b, s * sin(v)),
                    (r * cos(v), a, r * sin(v)),
                    color,
                )
            f.tri(
                (0, 0.75, 0),
                (0.46 * cos(v), 0.75, 0.46 * sin(v)),
                (0.46 * cos(u), 0.75, 0.46 * sin(u)),
                "#483827",
            )
    f.m.cyl(*f.p(0, (top + base) / 2, 0), 0.145, top - base, "#60452f", 7)
    f.m.crown(*f.p(0, top - 0.16, 0), 0.217, 0.5, "#785032", 7)
    for i in range(34):
        leaf = f.at(0, 0, angle + i * 2.39996)
        t = i / 34
        length = 1.23 - 0.66 * t * t
        lift = 1.05 * t + 0.05 * sin(i * 1.7)
        if pinnate:
            _frond(leaf, top, length, lift, "#43683a" if i < 25 else "#73923a")
            continue
        mid = (length * 0.52, top + 0.32 + lift * 0.5, 0)
        tip = (length, top - 0.16 + lift, 0)
        for s, color in ((1, "#43683a"), (-1, "#577d3b")):
            edge = (mid[0], mid[1] - 0.071, 0.156 * s)
            leaf.tri((0, top, 0), mid, edge, "#355933")
            leaf.tri(mid, tip, edge, color if i < 25 else "#78933d")


def south_bank(f):
    # Inclined white stone between the planted beds. The inscription is illegible.
    f.quad(
        (-3.15, 0.923, 3.06), (-3.15, 0.235, 6.05), (3.15, 0.235, 6.05), (3.15, 0.923, 3.06), "#f6f3e7"
    )
    f.face(0, 0.1775, 6.05, 6.3, 0.115, "#beb7a4")
    for s in (-1, 1):
        x = 3.15 * s
        f.quad((x, 0.12, 3.06), (x, 0.923, 3.06), (x, 0.235, 6.05), (x, 0.12, 6.05), "#d1cbbd")
        f.box(s * 6.25, 0.32, 4.555, 6.2, 0.41, 2.99, "#928b75")
        f.box(s * 6.25, 0.675, 4.56, 6.16, 0.38, 2.94, "#507733")
        if f.detail:
            rng = Random(91 + s)
            # Clip small sprays to the planted strip on either side of the white panel.
            for i in range(27):
                for j in range(6):
                    x = s * (3.31 + i * 0.226) + rng.uniform(-0.055, 0.055)
                    z = 3.36 + j * 0.48 + rng.uniform(-0.08, 0.08)
                    y = rng.uniform(0.804, 0.865)
                    tone = rng.choice(("#608038", "#70923c", "#538039", "#8c9c38"))
                    f.m.crown(*f.p(x, y, z), 0.22, 0.24, tone, 5, i + j)
            f.face(6.25 * s, 0.497, 6.057, 6.2, 0.048, "#d2c8a8")
            for i in range(1, 4):
                x = s * 1.56 * i / 2
                f.quad(
                    (x, 0.929, 3.06),
                    (x, 0.241, 6.05),
                    (x + 0.014, 0.241, 6.05),
                    (x + 0.014, 0.929, 3.06),
                    "#dad8cd",
                )
            for i in range(13):
                x = s * (3.42 + i * 0.47)
                f.face(x, 0.311, 6.06, 0.45, 0.277, "#aaa591")
                for dz, color in ((-1, "#658143"), (1, "#7a953e")):
                    z = 4.56 + dz * 1.14
                    y = 0.94 + 0.019 * sin(i * 4.3)
                    a, b = x - 0.235, x + 0.235
                    f.quad(
                        (a, 0.867, z - dz * 0.34), (b, 0.867, z - dz * 0.34), (b, y, z), (a, y, z), color
                    )
                    f.quad(
                        (a, y, z),
                        (b, y, z),
                        (b, 0.866, z + dz * 0.324),
                        (a, 0.866, z + dz * 0.324),
                        "#839e4b",
                    )
                    f.tri(
                        (x, y + 0.039, z),
                        (b, y - 0.015, z + dz * 0.19),
                        (a, y - 0.016, z + dz * 0.21),
                        "#8fa94a",
                    )


def fountain(f):
    basin(f)
    north_bank(f)
    south_bank(f)
    for s in (-1, 1):
        bridge(f.at(s * 10.75, 0))
        for x in (5.55, 8):
            spray(f.at(s * x, 0), s * x + 37)
        cycad(f.at(s * 6.8, -4.2, lift=NORTH_RISE), True, s, pinnate=True)
        cycad(f.at(s * 4.4, 4.48), False, s + 0.4, pinnate=True)
