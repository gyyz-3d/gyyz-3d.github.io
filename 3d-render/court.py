"""Shared court geometry for both campuses."""

from math import cos, hypot, pi, sin, tau

STEEL = "#c7d1ce"
WHITE = "#fffcdf"


def rect(m, x, y, z, w, d, color):
    a, b, c, e = x - w / 2, x + w / 2, z - d / 2, z + d / 2
    m.quad((a, y, c), (a, y, e), (b, y, e), (b, y, c), color)


def strip(m, path, width, color):
    """Stroke an open 3D centreline with horizontal transverse sections."""
    previous = None
    for i, (x, y, z) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(i + 1, len(path) - 1)]
        dx, dz = b[0] - a[0], b[2] - a[2]
        k = width / (2 * hypot(dx, dz))
        left, right = (x - k * dz, y, z + k * dx), (x + k * dz, y, z - k * dx)
        if previous is not None:
            m.quad(previous[0], left, right, previous[1], color)
        previous = left, right


def arc(m, x, y, z, r, width, color, n, start=0, end=tau):
    angles = (start + (end - start) * i / n for i in range(n + 1))
    strip(m, [(x + r * cos(a), y, z + r * sin(a)) for a in angles], width, color)


def layer(m, ring, y, color):
    """Fill a convex footprint."""
    x = sum(p[0] for p in ring) / len(ring)
    z = sum(p[1] for p in ring) / len(ring)
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        m.tri((x, y, z), (bx, y, bz), (ax, y, az), color)


def join(m, bottom, top, color):
    for i, (a, b) in enumerate(zip(bottom, top)):
        m.quad(bottom[i - 1], top[i - 1], b, a, color)


def outline(ring, y):
    return [(x, y, z) for x, z in ring]


def goal(m, s, end, scale, detail):
    w, h, d = 7.5 * scale, 2.6 * scale, 2 * scale
    for x in (-w / 2, w / 2):
        m.box(x, 0.3 + h / 2, s * end, 0.18, h, 0.18, WHITE)
        if detail:
            m.box(x, 0.37, s * (end + d / 2), 0.15, 0.15, d, STEEL)
            m.box(x, 0.3 + h / 2, s * (end + d), 0.11, h, 0.11, STEEL)
            m.box(x, 0.3 + h, s * (end + d / 2), 0.12, 0.12, d, STEEL)
        else:
            rect(m, x, 0.44, s * (end + d / 2), 0.15, d, STEEL)
    m.box(0, 0.3 + h, s * end, w + 0.2, 0.18, 0.18, WHITE)
    if detail:
        rear = s * (end + d)
        for i in range(1, 16):
            x = w * (i / 16 - 0.5)
            m.quad(
                (x, 0.3, rear),
                (x, 0.3 + h, rear),
                (x + 0.043, 0.3 + h, rear),
                (x + 0.043, 0.3, rear),
                STEEL,
            )
        for i in range(7):
            y = 0.3 + h * i / 6
            m.quad(
                (-w / 2, y, rear),
                (-w / 2, y + 0.04, rear),
                (w / 2, y + 0.04, rear),
                (w / 2, y, rear),
                WHITE,
            )


def basket(m, detail):
    """Backboard at z=0, facing into the court. The end line is at z=-1."""
    frame, pad, rim = "#246c66", "#244e68", "#f45523"
    if not detail:
        panel(m, 0, 1.8, -1.54, 0.34, 3.38, frame)
        m.quad((0, 2.85, -1.54), (0, 3.49, -1.54), (0, 3.79, 0), (0, 3.5, 0), frame)
        panel(m, 0, 3.74, 0, 1.94, 1.19, WHITE)
        rect(m, 0, 3.32, 0.41, 0.57, 0.57, rim)
        return

    # Opposing bases have two units of run-off each between adjacent courts.
    m.box(0, 0.27, -1.54, 0.96, 0.32, 0.82, pad)
    m.box(0, 1.34, -1.54, 0.48, 1.86, 0.48, frame)
    panel(m, 0, 1.91, -1.28, 0.48, 0.11, WHITE)
    m.box(0, 2.89, -1.54, 0.25, 1.26, 0.27, pad)

    def section(z, bottom, h):
        return [
            (-0.09, bottom, z),
            (0.09, bottom, z),
            (0.09, bottom + h, z),
            (-0.09, bottom + h, z),
        ]

    for y, h in ((3.32, 0.19), (2.47, 0.12)):
        join(m, section(-1.54, y, h), section(-0.05, 3.6, h), frame)

    m.box(0, 3.74, 0, 1.94, 1.19, 0.12, frame)
    panel(m, 0, 3.74, -0.08, 1.78, 1.03, "#aacbd0")
    panel(m, 0, 3.74, 0.08, 1.79, 1.04, WHITE)
    panel(m, 0, 3.74, 0.1, 1.67, 0.92, "#9dc6ce")
    for s in (-1, 1):
        panel(m, s * 0.32, 3.56, 0.12, 0.06, 0.48, WHITE)
        panel(m, 0, 3.56 + s * 0.21, 0.12, 0.6, 0.06, WHITE)
        panel(m, s * 0.35, 3.74, -0.1, 0.08, 1.04, frame)
    panel(m, 0, 3.68, -0.11, 0.8, 0.18, frame)
    rect(m, 0, 3.32, 0.17, 0.22, 0.22, rim)

    # The horizontal lip and vertical band keep the rim visible at eye level.
    def circle(y, r):
        return [(r * cos(i * tau / 12), y, 0.49 + r * sin(i * tau / 12)) for i in range(12)]

    lip = circle(3.35, 0.31)
    join(m, lip, circle(3.35, 0.245), rim)
    join(m, lip, circle(3.27, 0.31), rim)

    def cord(y, r, angle):
        return [(r * cos(angle + u), y, 0.49 + r * sin(angle + u)) for u in (-0.085, 0.085)]

    # Opposing diagonals meet at the knots and taper to an open throat.
    for i in range(8):
        a = tau * i / 8
        for sign in (-1, 1):
            top = cord(3.3, 0.276, a)
            knot = cord(3.04, 0.185, a + sign * pi / 4)
            foot = cord(2.8, 0.17, a + sign * pi / 2)
            m.quad(*top, *reversed(knot), WHITE)
            m.quad(*knot, *reversed(foot), WHITE)


def panel(m, x, y, z, width, height, color):
    left, right = x - width / 2, x + width / 2
    top, bottom = y + height / 2, y - height / 2
    m.quad((left, bottom, z), (right, bottom, z), (right, top, z), (left, top, z), color)
