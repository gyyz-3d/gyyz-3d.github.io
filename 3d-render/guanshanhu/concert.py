"""Concert hall. The front follows the photographs, the backstage plan is inferred."""

from itertools import pairwise
from math import atan2, copysign, cos, pi, radians, sin

from court import STEEL, layer, panel, rect, strip

from .sports import PAVING, Frame

CLAY = "#ce805f"
BRICK = "#ae614d"
SILVER = "#f1ebdf"
STONE = "#858d90"
GLASS = "#316a72"
RADIUS = 21


def angle(i):
    """Three 20 degree entrance bays, wider stair bays and narrower side glazing."""
    j = abs(i)
    if j <= 1.5:
        a = 20 * j
    elif j <= 2.5:
        a = 30 + 28 * (j - 1.5)
    else:
        a = 58 + 16 * (j - 2.5)
    return copysign(radians(a), i)


def point(i, y, r):
    """Work in bays counted from the entrance axis, in the semicircle's frame."""
    a = angle(i)
    return r * sin(a), y, r * cos(a)


def band(m, start, end, count, lower, upper, color):
    for j in range(count):
        a = start + (end - start) * j / count
        b = start + (end - start) * (j + 1) / count
        m.quad(point(a, *lower), point(b, *lower), point(b, *upper), point(a, *upper), color)


def facade(m, detail, n):
    """The brick stair bays divide the curved foyer into three glazed sections."""
    for i in range(-4, 5):

        def course(y, r, top, edge, color, i=i):
            band(m, i - 0.5, i + 0.5, n, (y, r), (top, edge), color)

        course(0.15, 21, 1.76, 21, STONE)
        course(1.76, 21, 4.66, 21, GLASS)
        course(4.66, 21, 5, 21, SILVER)
        if abs(i) == 2:
            course(5, 21, 13.8, 21, CLAY)
        else:
            # Dark lower panes, pale metal spandrel and a brighter sky reflection.
            course(5, 21, 8.78, 21, ("#327982", "#31747b")[i % 2])
            course(8.78, 21, 10.14, 21, "#b5c5c6")
            course(10.14, 21, 13.8, 21, ("#44939a", "#438c8f")[i % 2])
            rows = (
                (5.8, 6.54, 7.28, 8.02, 8.78, 9.46, 10.14, 10.86, 11.58, 12.3, 13.02) if detail else (7, 12)
            )
            if detail:
                # Cooler alternating reflections across the individual panes.
                for k in range(n):
                    u, v = i - 0.5 + k / n, i - 0.5 + (k + 1) / n
                    for lo, hi, color in (
                        (5, 8.78, ("#24636b", "#317d7b", "#286e76")),
                        (10.14, 13.8, ("#3d858e", "#539fa2", "#42959b")),
                    ):
                        band(m, u, v, 1, (lo, 21.019), (hi, 21.019), color[(i + k) % 3])
                for y in (8.83, 10.08):
                    course(y - 0.05, 21.09, y + 0.05, 21.09, "#e1e2d9")
            for y in rows:
                course(y - 0.04, 21.04, y + (0.04 if detail else 0.13), 21.04, STEEL)
        course(3.43, 21.04, 3.54, 21.04, STEEL)
        for j in range(1, n):
            f = Frame(m, 0, 0, -angle(i - 0.5 + j / n))
            panel(f, 0, 3.21, 21.08, 0.1, 2.9, STEEL)
            if abs(i) != 2:
                panel(f, 0, 9.4, 21.08, 0.094 if detail else 0.17, 8.8, SILVER)
        course(13.8, 21, 15.3, 20.88, CLAY)
        course(15.3, 20.88, 15.4, 20.86, "#7c5144")
        course(15.4, 20.86, 18.3, 19.95, CLAY)
        if detail:
            # Recessed joints lie on the tapered brick surface above the glass.
            for j in range(1, 6):
                y = 15.4 + 0.48 * j
                r = 20.89 - (y - 15.4) * 0.91 / 2.9
                course(y, r, y + 0.036, r - 0.011, "#ad6750")
            course(14.06, 21.01, 14.16, 21.01, "#a6614b")
        course(18.3, 19.95, 18.3, 19.34, "#f0cbac")
        course(18.3, 19.34, 17.63, 19.34, BRICK)
        # A clear slot between the parapet and the suspended upper ring.
        course(20.01, 19.75, 20.48, 19.75, SILVER)
        course(20.48, 19.75, 20.48, 18.29, "#fcf4df")
        course(20.48, 18.29, 20.01, 18.29, "#afa697")
        if detail:
            course(20.01, 18.29, 20.01, 19.75, "#cdc3b4")
            if abs(i) != 2:
                course(13.68, 21.04, 13.8, 21.04, STEEL)
    for j in range(10):
        rib(Frame(m, 0, 0, angle(j - 4.5)), detail)


def rib(m, detail):
    """Silver outer flanges and shaded returns follow the bend above the curtain wall."""
    profile = [
        (0.18, 21.46),
        (5, 21.46),
        (13.8, 21.46),
        (15.34, 21.3),
        (16.94, 20.94),
        (18.5, 20.4),
        (20.02, 19.58),
    ]
    if not detail:
        profile = [profile[j] for j in (0, 2, 3, 5, 6)]
    for (y, r), (h, t) in pairwise(profile):
        w = 0.35
        m.quad((-w, y, r), (w, y, r), (w, h, t), (-w, h, t), SILVER)
        for s in (-w, w):
            m.quad((s, y, r), (s, h, t), (s, h, t - 0.8), (s, y, r - 0.8), "#c3c2bb")
        if detail and h > 18:
            m.quad((-w, y, r - 0.8), (w, y, r - 0.8), (w, h, t - 0.8), (-w, h, t - 0.8), STEEL)
    if detail:
        m.box(0, 0.98, 21.28, 0.79, 1.57, 0.55, STONE)
        m.box(0, 9.39, 21.55, 0.28, 0.27, 0.32, "#6c797b")


def stair_tower(m, detail):
    """Projecting glazed stair with the landings and flights seen through the panes."""
    m.box(0, 6.89, 21.8, 4.27, 13.54, 4, BRICK)
    panel(m, 0, 0.75, 23.83, 4.28, 1.25, STONE)
    panel(m, 0, 7.31, 23.84, 3.83, 11.65, "#1f888d")
    rect(m, 0, 13.68, 22.35, 3.93, 2.59, "#817875")
    if detail:
        for j in range(4):
            a = 1.58 + 2.86 * j
            x = (-1) ** j * 1.64
            m.quad(
                (-x, a, 23.88),
                (x, a + 2.12, 23.88),
                (x, a + 2.51, 23.88),
                (-x, a + 0.39, 23.88),
                "#64c5bf",
            )
            panel(m, x * 0.7, a + 2.54, 23.89, 1.45, 0.38, "#4bc1c8")
            # Alternating landings and rails behind the fixed glazing grid.
            for k in range(9):
                u = x * (2 * k / 9 - 1)
                y = a + 0.38 + 2.12 * k / 9
                panel(m, u, y + 0.33, 23.901, 0.041, 0.68, "#87c5bf")
            m.quad(
                (-x, a + 1, 23.91),
                (x, a + 3.12, 23.91),
                (x, a + 3.19, 23.91),
                (-x, a + 1.07, 23.91),
                "#bbd6cc",
            )
        for x in (-1.98, 1.98):
            m.box(x, 7.47, 23.83, 0.3, 12.38, 0.32, CLAY)
        m.box(0, 13.59, 23.83, 4.28, 0.17, 0.37, "#dbb398")
    for x in (-1.89, -0.63, 0.63, 1.89):
        panel(m, x, 7.31, 23.96, 0.081, 11.65, STEEL)
    for j in range(0, 17, 1 if detail else 2):
        panel(m, 0, 1.5 + 0.725 * j, 23.93, 3.83, 0.088, SILVER)
    f = Frame(m, 0, 0, radians(15))
    for y, h in ((7, 1.05), (10.8, 1.96)):
        panel(f, 0, y, 21.05, 1.82, h + 0.2, "#e8bd9b")
        panel(f, 0, y, 21.09, 1.65, h, GLASS)
        if detail:
            for x in (-0.28, 0.28):
                panel(f, x, y, 21.15, 0.069, h, STEEL)
            for j in (-1, 0, 1):
                panel(f, 0, y + j * h / 4, 21.13, 1.67, 0.066, STEEL)


def canopy(m, detail, n, start, bays):
    end = start + bays
    band(m, start, end, bays * n, (4.92, 20.96), (4.78, 24), "#9fb6ba")
    band(m, start, end, bays * n, (4.78, 24), (4.46, 24), "#ced0c6")
    if detail:
        # Two rows of panes, a closed fascia and recessed soffit between the ribs.
        band(m, start, end, bays * n, (4.62, 20.96), (4.46, 24), "#617b80")
        for y, r in ((4.86, 22.46), (4.8, 23.86), (4.49, 23.86)):
            band(m, start, end, bays * n, (y, r), (y, r + 0.13), SILVER)
        band(m, start, end, bays * n, (4.51, 24.03), (4.57, 24.03), "#6b777d")
        for j in range(bays * n):
            a = start + (j + 0.5) / n
            f = Frame(m, 0, 0, -angle(a))
            rect(f, 0, 4.486, 22.9, 0.27, 0.43, "#fff1d3")
            panel(f, 0.01, 4.63, 24.04, 0.069, 0.29, "#848c91")
    for j in range(bays * n + 1):
        f = Frame(m, 0, 0, -angle(start + j / n))
        if detail:
            strip(f, [(0, 4.96, 21), (0, 4.82, 24)], 0.103, SILVER)
            f.quad((0, 4.94, 21), (0, 4.8, 24), (0, 4.48, 24), (0, 4.62, 21), STEEL)
        if j % n:
            continue
        for s in (-1, 1):
            if (j == 0 and s < 0) or (j == bays * n and s > 0):
                continue
            u = start + j / n + s * 0.34
            top = (0, 9.4, 21.58)
            delta = angle(u) - angle(start + j / n)
            x, y, z = 24 * sin(delta), 4.8, 24 * cos(delta)
            f.quad(top, (0, 9.22, 21.58), (x, y - 0.18, z), (x, y, z), STEEL)
            if detail:
                strip(f, [top, (x, y, z)], 0.065, SILVER)
                m.box(*point(u, 4.86, 23.98), 0.2, 0.19, 0.2, STONE, -angle(u))


def entrance(m, detail, n):
    """Concentric landing and shallow stone steps, punctuated by planted islands."""
    for i in (-1, 0, 1):
        f = Frame(m, 0, 0, -angle(i))
        panel(f, 0, 2.63, 21.13, 4.56, 3.31, "#284e5c")
        panel(f, 0, 3.97, 21.18, 4.46, 0.51, "#549295")
        for x in range(-2, 3):
            panel(f, x * 1.11, 2.63, 21.21, 0.097, 3.31, STEEL)
            if detail and abs(x) == 1:
                for dx in (-0.12, 0.12):
                    panel(f, x * 1.11 + dx, 2.21, 21.25, 0.05, 0.58, SILVER)
        for y in (1.12, 3.69, 4.28):
            panel(f, 0, y, 21.24, 4.56, 0.1, SILVER)
    # Secondary doors face the path from the science terrace.
    west = Frame(m, 0, 0, -angle(-4))
    panel(west, 0, 1.83, 21.13, 3.36, 3.39, "#244d57")
    for x in (-1.62, 0, 1.62):
        panel(west, x, 1.83, 21.2, 0.11, 3.39, STEEL)
    panel(west, 0, 3.5, 21.24, 3.36, 0.13, SILVER)
    if detail:
        for x in (-0.14, 0.14):
            panel(west, x, 1.54, 21.27, 0.059, 0.6, SILVER)
        rect(west, 0, 0.18, 21.47, 3.54, 1.09, "#d4cabc")
    steps = 5 if detail else 2
    radius = 24.2
    band(m, -1.54, 1.54, 3 * n, (1.04, 20.9), (1.04, radius), "#d2c8ba")
    for j in range(steps):
        y = 1.04 - j * 0.90 / steps
        r = radius + 2.48 * j / steps
        band(m, -1.54, 1.54, 3 * n, (y, r), (y - 0.90 / steps, r), "#99938c")
        if detail:
            band(m, -1.54, 1.54, 3 * n, (y + 0.019, r - 0.095), (y + 0.019, r), "#f5eee0")
            for k in (-1.25, -0.75, -0.25, 0.25, 0.75, 1.25):
                f = Frame(m, 0, 0, -angle(k))
                rect(f, 0, y - 0.9 / steps + 0.018, r + 0.25, 0.052, 0.49, "#998f84")
        band(
            m,
            -1.54,
            1.54,
            3 * n,
            (y - 0.90 / steps, r),
            (y - 0.90 / steps, r + 2.48 / steps),
            "#dfd8ce",
        )
    band(m, -1.54, 1.54, 3 * n, (0.14, 26.68), (0.08, 26.68), "#99938c")
    for i in (-1.54, 1.54):
        f = Frame(m, 0, 0, -angle(i))
        f.quad((0, 0.12, 20.92), (0, 1.04, 20.92), (0, 1.04, radius), (0, 0.12, radius), "#b6ad9f")
    for i in (-1.54, -0.5, 0.5, 1.54):
        f = Frame(m, 0, 0, -angle(i))
        wide = abs(i) > 1
        width = 3.39 if wide else 1.35
        f.box(0, 0.67, 24.79, width, 1.19, 4.64, "#c7b79d")
        rect(f, 0, 1.29, 24.79, width - 0.23, 4.39, "#597041")
        if detail:
            for x in range(-int(wide), int(wide) + 1):
                for j in range(4):
                    m.mesh.crown(
                        *m.pos(*f.pos(x, 1.49, 23.3 + j)), 0.64, 0.69, ("#708e48", "#648551")[j % 2], 4
                    )
        if wide:
            x, _, z = m.pos(*f.pos(0, 0, 24.71))
            m.mesh.tree(x, z, 4.56, 1.32, False)


def roof(m, detail, n):
    """Shallow blue barrel vault over the auditorium and a setback service walk."""
    pts = [(RADIUS, 0), (19.75, -21), (15, -28), (-15, -28), (-19.75, -21), (-RADIUS, 0)]
    for (x, z), (u, v) in pairwise(pts):
        m.quad((x, 0, z), (u, 0, v), (u, 17.63, v), (x, 17.63, z), CLAY)
        m.quad((x, 17.63, z), (u, 17.63, v), (u, 18.3, v), (x, 18.3, z), BRICK)
    for s in (-1, 1):
        m.quad(
            (s * 18.29, 20.01, 0),
            (s * 19.75, 20.01, 0),
            (s * 19.75, 20.48, 0),
            (s * 18.29, 20.48, 0),
            SILVER,
        )
        m.quad((s * 21, 13.8, 0), (s * 21, 18.3, 0), (s * 19.34, 18.3, 0), (s * 19.34, 13.8, 0), BRICK)
    arc = [point(-4.5 + j / n, 0, 19.5) for j in range(1, 9 * n)]
    layer(m, pts + [(x, z) for x, _, z in arc], 17.63, "#8c989c")
    n_arch = 38 if detail else 10

    def arch(j, end):
        a = pi * (j / n_arch - 0.5)
        return 16 * sin(a), 18.51 + 1.88 * cos(a) ** 2, 0.9 + 15.13 * cos(a) if end else -9.8

    for j in range(n_arch):
        a, b = arch(j, True), arch(j + 1, True)
        c, d = arch(j + 1, False), arch(j, False)
        m.quad(a, b, c, d, ("#5ba8da", "#5ca2d1")[j % 2])
        if detail:
            # Fold the leading edge down over the grey roof apron.
            x, y, z = a
            u, v, w = b
            m.quad(
                (x, y + 0.06, z),
                (u, v + 0.06, w),
                (u, v + 0.06, w + 0.31),
                (x, y + 0.06, z + 0.31),
                "#98c8df",
            )
            m.quad(
                (x, y + 0.06, z + 0.31),
                (u, v + 0.06, w + 0.31),
                (u, v - 0.29, w + 0.31),
                (x, y - 0.29, z + 0.31),
                "#396d93",
            )
            # Cross seams follow the increasing length at the crown.
            for t in (0.25, 0.5, 0.75):
                m.quad(
                    *[
                        (x, y + 0.068, -9.8 + (z + 9.8) * t + shift)
                        for (x, y, z), shift in ((a, 0), (b, 0), (b, 0.09), (a, 0.09))
                    ],
                    "#4983ac",
                )
        for p, q in ((a, b), (c, d)):
            x, y, z = p
            u, v, w = q
            m.quad((x, y - 0.22, z), (u, v - 0.22, w), (u, 17.63, w), (x, 17.63, z), "#a0adb4")
            m.quad(p, q, (u, v - 0.22, w), (x, y - 0.22, z), "#3f7ba4")
        if detail and j:
            strip(m, [(a[0], a[1] + 0.04, a[2]), (d[0], d[1] + 0.04, d[2])], 0.093, "#87c7ee")
    for x in (-16, 16):
        m.quad((x, 18.51, 0.9), (x, 18.51, -9.8), (x, 17.63, -9.8), (x, 17.63, 0.9), STEEL)


def backstage(m, detail):
    """Fly tower with a row of six clerestory lights above the blue roof."""
    m.box(0, 21.65, -14.6, 24, 8.1, 12.8, BRICK)
    rect(m, 0, 25.72, -14.6, 23.44, 12.21, "#9da6aa")
    for side in (-1, 1):
        f = Frame(m, 0, -14.6, 0 if side == 1 else pi)
        for j in range(6):
            x = (j - 2.5) * 2.24
            panel(f, x, 23.08, 6.44, 2.01, 0.83, "#9ab2bc")
            if detail:
                panel(f, x, 23.08, 6.49, 0.071, 0.83, STEEL)
                panel(f, x, 23.54, 6.49, 2.03, 0.12, "#804439")
        for x in (-9.52, -1.3, 1.95, 10):
            panel(f, x, 24.91, 6.48, 0.15, 1.42, "#8f5440")
        g = Frame(m, 0, -14.6, -side * pi / 2)
        for y in (22.41, 24.21):
            for z in (-4.68, -3.26, -1.84):
                panel(g, z, y, 12.08, 0.52, 1.07, "#5d5b58")
        m.box(14.5 * side, 18.02, -21.1, 5.85, 2.56, 6.4, BRICK)
        rect(m, 14.5 * side, 19.33, -21.1, 5.53, 5.94, "#a7b0b1")
        wall = Frame(m, 21 * side, 0, -side * (pi / 2 + atan2(1.25, 21)))
        for j in range(4):
            x = (3.42 + 4.25 * j) * side
            for y in (2.78, 7.28, 11.77):
                panel(wall, x, y, 0.06, 3.09, 1.89, GLASS)
                if detail:
                    panel(wall, x, y - 1.05, 0.11, 3.32, 0.23, SILVER)
                    for dx in (-0.54, 0.54):
                        panel(wall, x + dx, y, 0.14, 0.1, 1.89, STEEL)
            if detail:
                wall.box(x + 2.1 * side, 9.21, 0.19, 0.44, 18.3, 0.62, BRICK)
        if detail:
            for j in range(3):
                m.box(17.86 * side, 18.22, -j * 3.1, 1.91, 1.16, 2.33, "#ece5d9")
                rect(m, 17.86 * side, 18.83, -j * 3.1, 1.53, 1.77, STONE)
            for z in (-20.72, -8.48):
                m.box(11.71 * side, 26.39, z, 0.081, 1.68, 0.081, STEEL)
    panel(m, 0, 4.1, -28.08, 7.6, 7.89, STONE)
    if detail:
        for i in range(12):
            panel(m, 0, 0.49 + i * 0.65, -28.13, 7.6, 0.095, STEEL)
        for x in (-10.5, 10.5):
            for y in (3.1, 7.72, 12.34):
                panel(m, x, y, -28.07, 5.76, 2.07, GLASS)
                for j in range(-2, 3):
                    panel(m, x + j, y, -28.14, 0.123, 2.07, STEEL)


def music_hall(mesh, detail):
    # Retain the hall's site datum. The semicircle starts three units forward.
    site = Frame(mesh, 469, 408, -0.593)
    x, _, z = site.pos(0, 0, 3)
    m = Frame(mesh, x, z, site.yaw)
    n = 8 if detail else 3
    for r, y, color in ((29, 0.094, PAVING), (22.4, 0.154, "#bcad9d")):
        pts = [(-r, -25), (-0.71 * r, -1.31 * r), (0.71 * r, -1.31 * r), (r, -25)]
        for j in range(9 * n + 1):
            x, _, z = point(4.5 - j / n, 0, r)
            pts.append((x, z))
        layer(m, pts, y, color)
    if detail:
        # Radial paving follows the same arc as the three sets of entrance steps.
        for r in (27.1, 28.26):
            band(m, -3, 3, 6 * n, (0.136, r), (0.136, r + 0.11), "#9e9082")
        for i in range(-15, 16):
            f = Frame(m, 0, 0, -angle(i / 5))
            rect(f, 0, 0.143, 27.79, 0.055, 2.12, "#b3a08f")
    facade(m, detail, n)
    stair_tower(Frame(m, 0, 0, radians(37)), detail)
    # Only the plain brick flank of the far projection is visible.
    right = Frame(m, 0, 0, -radians(48))
    right.box(0, 6.26, 21.75, 5.62, 12.28, 4.12, BRICK)
    rect(right, 0, 12.43, 22.34, 5.31, 2.59, STONE)
    for start, bays in ((-4.5, 2), (-1.5, 3), (2.5, 2)):
        canopy(m, detail, n, start, bays)
    entrance(m, detail, n)
    roof(m, detail, n)
    backstage(m, detail)
