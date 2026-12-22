"""Sports grounds and shared local drawing helpers. Coordinates follow references.md.

Visible outlines, colours and relative positions follow the aerial image.
Fittings, openings, storeys and roof sections are illustrative.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin, sqrt, tau

from court import (
    STEEL,
    WHITE,
    arc,
    basket,
    goal,
    join,
    layer,
    outline,
    panel,
    rect,
    strip,
)

from .landscape import BASKETBALL_BOUNDS, EAST_TRACK
from .school_flag import school_flag

BRICK = "#bb6750"
LIGHT = "#f6e2bf"
GLASS = "#466175"
SLATE = "#596879"
PAVING = "#d7cbb5"
SHADOW = "#9c9383"
COURT_DROP = 2.4


class Frame:
    """Place a drawing with its own axes on the slightly skewed campus plan."""

    def __init__(self, mesh, x, z, yaw=0, elevation=0):
        self.elevation = elevation
        self.mesh = mesh
        self.x, self.z, self.yaw = x, z, yaw
        self.c, self.s = cos(yaw), sin(yaw)

    def pos(self, x, y, z):
        return self.x + self.c * x - self.s * z, y + self.elevation, self.z + self.s * x + self.c * z

    def box(self, x, y, z, w, h, d, color, yaw=0):
        self.mesh.box(*self.pos(x, y, z), w, h, d, color, yaw + self.yaw)

    def quad(self, a, b, c, d, color):
        self.mesh.quad(self.pos(*a), self.pos(*b), self.pos(*c), self.pos(*d), color)

    def tri(self, a, b, c, color):
        self.mesh.tri(self.pos(*a), self.pos(*b), self.pos(*c), color)


def practice_goals(m, detail):
    """Portable goals across the striped eastern pitch (08:51–08:59)."""
    for sign in (-1, 1):
        x = sign * 23.5
        back = x + sign * 1.29
        for z in (-17.5, 17.5):
            m.box(x, 2.32, z, 0.09, 0.084, 4.25, WHITE)
            for side in (-1, 1):
                edge = z + side * 2.08
                m.box(x, 1.34, edge, 0.088, 2.04, 0.088, WHITE)
                if detail:
                    m.box((x + back) / 2, 0.398, edge, 1.33, 0.072, 0.085, WHITE)
                    m.quad((x, 2.31, edge), (x, 2.17, edge), (back, 0.35, edge), (back, 0.49, edge), WHITE)
            if detail:
                m.box(back, 0.39, z, 0.08, 0.08, 4.25, WHITE)
                # Open netting follows the sloping rear stays.
                for j in range(1, 9):
                    t = j / 9
                    panel_x = x + (back - x) * t
                    y = 2.32 - 1.93 * t
                    m.quad((panel_x, y, z - 2.08), (panel_x, y, z + 2.08),
                           (panel_x, y - 0.032, z + 2.08), (panel_x, y - 0.032, z - 2.08), WHITE)
                for j in range(-8, 9):
                    edge = z + j * 0.23
                    m.quad((x, 2.32, edge), (back, 0.39, edge),
                           (back, 0.39, edge + 0.03), (x, 2.32, edge + 0.03), WHITE)
                for side in (-1, 1):
                    rect(m, x - sign * 3.12, 0.38, z + side * 6.1, 6.24, 0.065, WHITE)
                rect(m, x - sign * 6.24, 0.38, z, 0.067, 12.21, WHITE)


def track(m, east, detail):
    if east:
        radius, half, lanes, w, d = 25, 29, 6, 47, 70
        base, alt, line = "#4b83b4", "#5593bd", "#dcebf3"
        pitch = ("#407236", "#83a847")
    else:
        radius, half, lanes, w, d = 34.6, 38, 8, 64, 95
        base, alt, line = "#c65746", "#d4614f", "#ffd7bb"
        pitch = ("#428558", "#55945c")
    step, n = 1.21, 48 if detail else 20
    outer = radius + lanes * step
    rect(m, 0, 0.10, 0, outer * 2 + 2, 2 * (half + outer) + 2, "#788862")

    def oval(r):
        return [
            (s * r * cos(i * pi / n), s * (half + r * sin(i * pi / n))) for s in (1, -1) for i in range(n + 1)
        ]

    layer(m, oval(outer + 0.65), 0.17, base)
    if east:
        layer(m, oval(radius - 0.22), 0.20, "#438e68")
    if detail:
        join(m, outline(oval(outer + 0.25), 0.25), outline(oval(outer + 0.57), 0.25), STEEL)
        join(m, outline(oval(radius - 0.32), 0.25), outline(oval(radius - 0.12), 0.25), WHITE)
    for i in range(lanes + 1):
        r = radius + i * step
        if i % 2 and detail:
            join(m, outline(oval(r - step), 0.21), outline(oval(r), 0.21), alt)
        if detail or not i % 2:
            lw = 0.12 if detail else 0.24
            join(m, outline(oval(r - lw / 2), 0.26), outline(oval(r + lw / 2), 0.26), line)
        if detail and i < lanes:
            for s in (-1, 1):
                rect(m, s * (r + step / 2), 0.29, s * half, step - 0.1, 0.18, WHITE)
                # Staggered starts on the two bends.
                a = pi * i * step / r
                strip(
                    m,
                    [(s * b * cos(a), 0.29, s * (half + b * sin(a))) for b in (r + 0.03, r + step - 0.03)],
                    0.19,
                    "#ffe09a",
                )
                for dz in (3, 6, 9, 12):
                    rect(m, s * (r + 0.24), 0.31, s * (half - dz), 0.43, 0.105, line)
    count = 16 if east else 20
    rect(m, 0, 0.24, 0, w + 1.1, d + 1.1, "#396f51")
    for i in range(count):
        rect(m, 0, 0.29, d * ((i + 0.5) / count - 0.5), w, d / count, pitch[i % 2])
    lw = 0.19 if detail else 0.32
    size = d / 100
    rect(m, 0, 0.35, 0, w, lw, WHITE)
    arc(m, 0, 0.35, 0, 9 * size, lw, WHITE, 48 if detail else 20)
    rect(m, 0, 0.36, 0, 0.54, 0.54, WHITE)
    for s in (-1, 1):
        rect(m, s * w / 2, 0.35, 0, lw, d, WHITE)
        rect(m, 0, 0.35, s * d / 2, w, lw, WHITE)
        goal(m, s, d / 2, size, detail)
        for width, depth in ((40 * size, 16.5 * size), (18 * size, 5.5 * size)):
            rect(m, 0, 0.36, s * (d / 2 - depth), width, lw, WHITE)
            for side in (-1, 1):
                rect(m, side * width / 2, 0.36, s * (d - depth) / 2, lw, depth, WHITE)
        spot = s * (d / 2 - 11 * size)
        rect(m, 0, 0.36, spot, 0.4, 0.4, WHITE)
        arc(m, 0, 0.36, spot, 9 * size, lw, WHITE, 16 if detail else 6, -s * 2.48, -s * 0.66)
        if detail:
            for side in (-1, 1):
                x, z = side * w / 2, s * d / 2
                a = atan2(-s, -side)
                arc(m, x, 0.36, z, 1.2, 0.14, WHITE, 6, a - pi / 4, a + pi / 4)
                m.box(x, 1.13, z, 0.11, 1.6, 0.11, WHITE)
                m.tri((x, 1.94, z), (x + 0.84, 1.67, z), (x, 1.4, z), "#ffb548")
    if east:
        practice_goals(m, detail)
    else:
        for x, z in ((0, -59), (19, -54), (-19, 52)):
            m.box(x, 0.73, z, 6, 1.1, 3.5, "#77818b")
            m.box(x, 1.31, z, 6.1, 0.2, 3.6, "#e2dac8")


def aisle_step(m, s, x, z, low, high):
    """Fit two walking steps to each seat row, leaving a full landing at the back."""
    mid = (low + high) / 2
    left, right = z - 0.58, z + 0.58
    front, back = x - 0.52 * s, x - 0.02 * s
    for face, bottom, top in ((front, low, mid), (back, mid, high)):
        # The inset step projects over the previous row. Stay clear of the
        # original riser and pick out the tread nose in pale stone.
        m.quad((face, bottom, left), (face, top, left),
               (face, top, right), (face, bottom, right), SHADOW)
        rect(m, face + 0.05 * s, top, z, 0.1, 1.16, "#fff0cd")
        rect(m, face + 0.3 * s, top, z, 0.4, 1.16, PAVING)
    for side in (left, right):
        m.quad((front, low, side), (front, mid, side), (back, mid, side), (back, low, side), SHADOW)


def bleachers(m, s, detail):
    """Two stepped banks flank a level centre deck on each long side."""
    east = s > 0
    end, gap = (54, 12) if east else (51, 12.75)
    front, rear = 45.8 * s, 53.8 * s
    deck = 3.6 if east else 2.6
    tread, face = ("#2753c2", "#203e96") if east else ("#c67043", "#9e5033")
    rect(m, 50 * s, 0.16, 0, 10.5, 2 * end + 2, "#70804d")
    m.box(49.8 * s, deck / 2, 0, 8, deck, 2 * gap, "#a79988")
    rect(m, 49.8 * s, deck + 0.03, 0, 8, 2 * gap, PAVING)
    for sign in (-1, 1):
        a, b = gap * sign, end * sign
        height = 0.16
        for i in range(8):
            x = front + i * s
            y = height + 0.43
            m.quad((x, height, a), (x, y, a), (x, y, b), (x, height, b), face)
            rect(m, x + 0.5 * s, y, (a + b) / 2, 1, end - gap, tread)
            m.quad((x, 0, b), (x, y, b), (x + s, y, b), (x + s, 0, b), SHADOW)
            if y > deck + 0.03:
                m.quad((x, deck, a), (x, y, a), (x + s, y, a), (x + s, deck, a), SHADOW)
            if detail:
                # Two seating blocks, separated by the original three aisles.
                # Fold each run into a seat and back with individual joints.
                for side in (-1, 1):
                    center = (a + b) / 2 + side * (end - gap) / 4
                    length = (end - gap) / 2 - 2.5
                    seats = round(length / 0.74)
                    for k in range(seats):
                        z = center + (k + 0.5 - seats / 2) * length / seats
                        half = length / seats * 0.46
                        rim = x + 0.71 * s
                        color = ("#538ccb" if east else "#ec9658") if k % 5 else tread
                        rect(m, x + 0.46 * s, y + 0.045, z, 0.5, 2 * half, color)
                        m.quad(
                            (rim, y + 0.045, z - half), (rim, y + 0.045, z + half),
                            (rim + 0.1*s, y + 0.38, z + half), (rim + 0.1*s, y + 0.38, z - half),
                            (face, face, color, color),
                        )
                for z in (a + 0.6 * sign, (a + b) / 2, b - 0.6 * sign):
                    aisle_step(m, s, x, z, height + 0.02 if i else height, y + 0.02)
                    if i == 7:
                        rect(m, x + 0.74 * s, y + 0.02, z, 0.52, 1.16, PAVING)
            height = y
        m.quad((rear, 0, a), (rear, height, a), (rear, height, b), (rear, 0, b), SHADOW)
    if detail:
        if not east:
            west_deck(m, front, deck, gap)
        for x, h, span in ((front, deck, gap), (rear, height, end)):
            if not east and x == front:
                continue
            for y in (h + 0.5, h + 1.02):
                m.box(x, y, 0, 0.09, 0.08, span * 2, SLATE)
            for j in range(-int(span), int(span) + 1, 2):
                floor = deck if abs(j) <= gap else h
                picket(m, x, (floor + h + 1) / 2, j, 0.09, h + 1 - floor, STEEL)


def west_deck(m, front, deck, gap):
    """Orange fascia and bowed white guardrail visible in the 2017 parade."""
    # Run the orange apron into a darker recessed toe above the turf.
    for lo, hi, a, b, shade in (
        (0.18, 0.62, 0.02, 0.4, "#994524"),
        (0.62, 1.24, 0.4, 0.78, "#c76b27"),
        (1.24, deck, 0.78, 0.86, "#ed933a"),
    ):
        m.quad((front + a, lo, -gap), (front + a, lo, gap),
               (front + b, hi, gap), (front + b, hi, -gap), shade)
        for z in (-gap, gap):
            m.quad((front, lo, z), (front + a, lo, z), (front + b, hi, z), (front, hi, z), shade)
    rect(m, front + 0.43, deck + 0.028, 0, 0.86, gap * 2, PAVING)
    # Follow the folds with a narrow reveal and a rolled orange lip.
    for x, y, color in ((0.41, 0.62, "#ad5426"), (0.79, 1.24, "#df7e2e"), (0.86, deck - 0.07, "#ffbf68")):
        m.box(front + x, y, 0, 0.11, 0.09, 2 * gap, color)
    # Return the guardrail along each raised edge, stopping before the
    # adjacent stairs reach the deck.
    for z in (-gap, gap):
        for j in range(4):
            m.box(front - 0.55 - 1.38 * j, deck + 0.57, z, 0.1, 1.14, 0.1, WHITE)
        for h in (0.16, 0.42, 0.68, 0.92, 1.14):
            m.box(front - 1.9, deck + h, z, 5.68, 0.086, 0.095, WHITE)
    for i in range(17):
        z = gap * (i / 8 - 1)
        for h, x, lift, dx in ((0, 0.79, 0.58, 0.18), (0.58, 0.97, 0.56, -0.1)):
            m.quad((front + x, deck + h, z - 0.063), (front + x, deck + h, z + 0.063),
                   (front + x + dx, deck + h + lift, z + 0.063),
                   (front + x + dx, deck + h + lift, z - 0.063), WHITE)
    for x, h in ((0.83, 0.16), (0.92, 0.42), (0.95, 0.68), (0.91, 0.92), (0.87, 1.14)):
        m.box(front + x, deck + h, 0, 0.095, 0.086, 2 * gap, WHITE)


def truss(m, line, depth, color):
    """Two chords and an open zigzag web following a canopy edge."""

    def bar(a, b, width):
        x, y, z = a
        u, v, w = b
        m.quad(a, b, (u, v - width, w), (x, y - width, z), color)

    lower = [(x, y - depth, z) for x, y, z in line]
    strip(m, lower, 0.1, color)
    for i in range(len(line) - 1):
        bar(line[i], line[i + 1], 0.1)
        bar(lower[i], lower[i + 1], 0.09)
        if i % 2:
            bar(lower[i], line[i + 1], 0.085)
        else:
            bar(line[i], lower[i + 1], 0.085)


def library_shelter(m, detail):
    """Scalloped fabric roof. Each peak sits between two stayed ribs."""
    white, frame = "#fffdf5", "#e8edef"
    n = 6 if detail else 2

    def rib(z, t):
        return 44.9 + 9.6 * t, 7.45 + 0.36 * t + 2.2 * t * (1 - t), z

    def edge(z, t, back):
        bow = 4 * t * (1 - t)
        if back:
            return 54.5 - 0.23 * bow, 7.81 + 0.14 * bow, z + 6 * t
        return 44.9 + 0.32 * bow, 7.45 + 0.39 * bow, z + 6 * t

    for z in range(-54, 55, 6):
        # The inclined stay ties the cantilever back to the tall rear mast.
        if detail:
            m.box(54.5, 5.65, z, 0.29, 11.3, 0.29, frame)
            truss(m, [rib(z, i / n) for i in range(n + 1)], 0.44, STEEL)
        else:
            picket(m, 54.5, 5.65, z, 0.35, 11.3, frame)
        a = rib(z, 1 / 3 if detail else 0.5)
        x, y, _ = a
        tip = 54.5, 11.3, z
        m.quad(a, tip, (54.5, 11.12, z), (x, y - 0.18, z), frame)
        if detail:
            strip(m, [a, tip], 0.11, white)
        if z == 54:
            break

        front = [edge(z, i / n, False) for i in range(n + 1)]
        rear = [edge(z, i / n, True) for i in range(n + 1)]
        if detail:
            truss(m, front, 0.35, frame)
            truss(m, rear, 0.54, frame)
        rim = (
            front
            + [rib(z + 6, i / n) for i in range(1, n)]
            + rear[::-1]
            + [rib(z, i / n) for i in range(n - 1, 0, -1)]
        )
        peak = (51.1, 10.82, z + 3)
        if detail:
            # A dropped inner ring gives each panel its concave tension curve.
            ring = [
                (51.1 + 0.4 * (x - 51.1), 10.17 + 0.4 * (y - 10.82), z + 3 + 0.4 * (w - z - 3))
                for x, y, w in rim
            ]
            join(m, ring, rim, white)
            rim = ring
            picket(m, 51.1, 10.96, z + 3, 0.13, 0.36, STEEL)
        for a, b in zip(rim, rim[1:] + rim[:1]):
            m.tri(peak, a, b, white)


def west_shelter(m, detail):
    """Low gold wings interrupted by a taller silver roof with blue returns."""
    n = 8 if detail else 2

    def arch(z, height, rise):
        return [
            (-49.9 + 4.65 * t, height + rise * (1 - t * t), z) for t in (2 * i / n - 1 for i in range(n + 1))
        ]

    for sign in (-1, 0, 1):
        if sign:
            a, b, h, rise, color = 12.75 * sign, 51 * sign, 6.38, 0.48, "#eda84e"
        else:
            a, b, h, rise, color = -12.75, 12.75, 6.98, 0.94, "#d0d7d5"
        trim = "#af7133" if sign else "#415f8b"
        left, right = arch(a, h, rise), arch(b, h, rise)
        for i in range(n):
            m.quad(left[i], right[i], right[i + 1], left[i + 1], color)
        for x in (-54.55, -45.25):
            m.quad((x, h, a), (x, h, b), (x, h - 0.24, b), (x, h - 0.24, a), trim)
        count = 6 if sign else 4
        for i in range(count + 1):
            z = a + (b - a) * i / count
            if sign and not i:
                continue
            if detail:
                m.box(-54, (h + 0.1) / 2, z, 0.29, h + 0.1, 0.29, SLATE)
                m.box(-54, h - 0.4, z, 0.42, 0.38, 0.43, trim)
                if i and i < count:
                    truss(m, arch(z, h, rise), 0.29, trim)
                y = h + 0.92 * rise
                m.quad((-54, h - 2.3, z), (-51, y, z), (-51, y - 0.26, z), (-54, h - 2.56, z), SLATE)
            else:
                picket(m, -54, (h + 0.1) / 2, z, 0.29, h + 0.1, SLATE)
        if detail:
            # Long purlins underneath the arches. Keep the central bay blue.
            for x, y, _ in arch(0, h, rise)[1:-1:2]:
                m.box(x, y - 0.18, (a + b) / 2, 0.12, 0.16, abs(b - a), trim)
            if not sign:
                for j in range(n):
                    x, y, _ = left[j]
                    u, v, _ = left[j + 1]
                    m.quad((x, y - 0.05, a), (x, y - 0.05, b),
                           (u, v - 0.05, b), (u, v - 0.05, a), "#2c4f82")
        for edge in (left, right):
            for (x, y, z), (u, v, _) in pairwise(edge):
                m.quad((x, y, z), (u, v, z), (u, v - 0.34, z), (x, y - 0.34, z), trim)


def picket(m, x, y, z, width, height, color):
    """Cross two double-sided strips for narrow posts visible from all azimuths."""
    panel(m, x, y, z, width, height, color)
    a, b = z - width / 2, z + width / 2
    low, high = y - height / 2, y + height / 2
    m.quad((x, low, a), (x, low, b), (x, high, b), (x, high, a), color)


def tennis_net(m, detail):
    """Dark open mesh suspended from a dipped white headband."""
    edge, cord = 5.75, "#244254"
    if not detail:
        panel(m, 0, 0.74, 0, 2 * edge, 0.92, cord)
        panel(m, 0, 1.26, 0, 2 * edge, 0.14, WHITE)
        for s in (-1, 1):
            panel(m, s * edge, 0.76, 0, 0.19, 1.28, GLASS)
        return
    rows, columns = 8, 36  # per half, between the strap and each post
    for s in (-1, 1):
        end = s * edge
        m.box(end, 0.73, 0, 0.16, 1.22, 0.16, "#19615a")
        m.box(end, 1.38, 0, 0.19, 0.1, 0.19, STEEL)
        for j in range(rows + 1):
            y = 0.32 + 0.84 * j / rows
            lift = 0.15 * j / rows
            h, color = (0.095, WHITE) if j == rows else (0.023, cord)
            m.quad((0, y, 0), (end, y + lift, 0), (end, y + lift + h, 0), (0, y + h, 0), color)
        for j in range(1, columns):
            h = 0.84 + 0.15 * j / columns
            panel(m, end * j / columns, 0.32 + h / 2, 0, 0.026, h, cord)
        rect(m, 0, 0.26, s * 10.27, 0.13, 0.44, WHITE)
        panel(m, 0, 0.71, s * 0.02, 0.096, 0.96, WHITE)


def court(m, tennis, detail):
    """Painted playing surface in local coordinates, long axis along z."""
    w, d = (10, 21) if tennis else (12, 24)
    rect(m, 0, 0.23, 0, w, d, "#4e76a4" if tennis else "#515883")
    line = "#d3ece9" if tennis else "#bdc9e2"
    lw = 0.11 if detail else 0.22
    for s in (-1, 1):
        rect(m, s * w / 2, 0.29, 0, lw, d, line)
        rect(m, 0, 0.29, s * d / 2, w, lw, line)
    if tennis:
        for s in (-1, 1):
            rect(m, s * 3.8, 0.26, 0, lw, d, line)
            rect(m, 0, 0.26, s * 5.8, 7.6, lw, line)
        rect(m, 0, 0.26, 0, lw, 11.6, line)
        tennis_net(m, detail)
    else:
        rect(m, 0, 0.32, 0, w, lw, line)
        n = 18 if detail else 6
        arc(m, 0, 0.32, 0, 1.55, lw, line, n)
        for s in (-1, 1):
            rect(m, 0, 0.26, s * 9.6, 4.2, 4.8, "#856d95")
            arc(m, 0, 0.32, s * 7.2, 1.53, lw, line, n)
            arc(m, 0, 0.32, s * 10.4, 5.38, lw, line, 12 if detail else 5, -pi * s, 0)
            if detail:
                rect(m, 0, 0.32, s * 7.2, 4.2, lw, line)
                for side in (-1, 1):
                    rect(m, side * 2.1, 0.32, s * 9.6, lw, 4.8, line)
                    rect(m, side * 5.38, 0.32, s * 11.2, lw, 1.6, line)
                    for mark in (8.4, 9.2, 10.4):
                        rect(m, side * 2.24, 0.32, s * mark, 0.28, lw, line)
            hoop = Frame(m, 0, s * 11, pi if s > 0 else 0)
            basket(hoop, detail)
            if detail:
                arc(hoop, 0, 0.32, 0.49, 1.08, 0.085, line, 16, 0, pi)
                for side in (-1, 1):
                    rect(hoop, side * 1.08, 0.32, 0.22, 0.085, 0.54, line)
                    # Paired diagonal stays on the rear of the backboard.
                    a, b = side * 0.06, side * 0.65
                    hoop.quad((a, 3.5, -1.04), (a, 3.39, -1.04),
                              (b, 3.69, -0.04), (b, 3.8, -0.04), STEEL)
                    hoop.box(side * 0.22, 1.37, -1.54, 0.09, 1.68, 0.53, "#20575c")
                for y in (0.65, 2.05):
                    panel(hoop, 0, y, -1.26, 0.5, 0.055, STEEL)
                hoop.box(0, 3.21, 0.08, 1.96, 0.13, 0.12, "#245876")


def basketball_terrace(m, detail):
    """Recess below the track. The height and stair dimensions are illustrative."""
    left, north, right, south = BASKETBALL_BOUNDS
    top = 0.11
    bottom = top - COURT_DROP
    stone = "#80898c"
    rim = [(left, north), (right, north), (right, south), (left, south)]
    join(m, outline(rim, bottom), outline(rim, top), "#b69b84")
    rect(m, (left + right) / 2, bottom, (north + south) / 2, right - left, south - north, "#444c6b")

    # Descend from the teaching side. The western cheek is the track wall.
    end = left + 13
    run, steps = 4.68, 14
    start = north + 0.32
    z = start
    for i in range(steps):
        y = top + (bottom - top) * i / steps
        low = top + (bottom - top) * (i + 1) / steps
        m.quad((left, y, z), (end, y, z), (end, low, z), (left, low, z), SHADOW)
        if i < steps - 1:
            dz = run / (steps - 1)
            rect(m, (left + end) / 2, low, z + dz / 2, end - left, dz, PAVING)
            m.quad((end, low, z), (end, low, z + dz), (end, bottom, z + dz), (end, bottom, z), stone)
            z += dz
    m.quad((left, top, start - 6), (left, top, start), (end, top, start), (end, top, start - 6), PAVING)
    for x in (left, end):
        m.quad((x, top, start - 6), (x, top, start), (x, 0, start), (x, 0, start - 6), SHADOW)
    m.quad((left, 0, start - 6), (end, 0, start - 6), (end, top, start - 6), (left, top, start - 6), SHADOW)

    # Set the stone piers outside the playing surface. Keep the long rails
    # continuous across bays and leave the stair entrance open at the north.
    def parapet(x, z, yaw, length):
        a, _, b = m.pos(x, 0, z)
        f = Frame(m.mesh, a, b, m.yaw + yaw)
        if not detail:
            f.quad((0, 0, 0), (length, 0, 0), (length, 0.42, 0), (0, 0.42, 0), stone)
            f.quad((0, 1, 0), (length, 1, 0), (length, 1.22, 0), (0, 1.22, 0), STEEL)
        else:
            f.box(length / 2, 0.11, 0, length, 0.32, 0.48, stone)
            for y in (0.55, 0.82, 1.14):
                tube = [(y + 0.073 * cos(t * pi / 3), 0.073 * sin(t * pi / 3)) for t in range(6)]
                join(f, [(0, h, v) for h, v in tube], [(length, h, v) for h, v in tube], STEEL)
        count = round(length / (5 if detail else 10))
        for i in range(count):
            u = i * length / count
            if detail:
                f.box(u, 0.73, 0, 0.55, 1.04, 0.55, stone)
            else:
                f.quad((u, 0, 0), (u + 0.7, 0, 0), (u + 0.7, 1.26, 0), (u, 1.26, 0), stone)

    parapet(end, north - 0.2, 0, right - end + 0.2)
    parapet(right + 0.2, north - 0.2, pi / 2, south - north + 0.4)
    parapet(right + 0.2, south + 0.2, pi, right - left + 0.4)
    parapet(left - 0.2, south + 0.2, -pi / 2, south - north + 0.4)
    m.box(left - 0.2, 0.62, north - 0.2, 0.56, 1.26, 0.56, stone)

    if detail:
        for x in (left + 0.28, end - 0.08):
            for i in range(4):
                m.box(x, top + 0.43 - COURT_DROP * i / 3, start + run * i / 3, 0.12, 1.08, 0.12, GLASS)
            section = [(x + u * 0.07, 0.94 + v * 0.07) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            join(
                m,
                [(u, top + y, start) for u, y in section],
                [(u, bottom + y, start + run) for u, y in section],
                STEEL,
            )
        # Follow the parapet bays along both walls, inside the run-off.
        span = south - north
        bays = round((span + 0.4) / 5)
        for x, inward in ((left, 1), (right, -1)):
            for y, h, color in ((bottom + 0.12, 0.25, "#816f64"), (top - 0.16, 0.22, stone)):
                m.box(x + inward * 0.06, y, (south + north) / 2, 0.14, h, span, color)
            for i in range(1, bays):
                z = north - 0.2 + (span + 0.4) * i / bays
                m.box(x + inward * 0.05, (top + bottom) / 2, z, 0.12, 2.16, 0.32, "#998879")
                for dz in (-0.6, 0.6):
                    m.box(x + inward * 0.04, bottom + 0.44, z + dz, 0.1, 0.12, 0.18, SLATE)
        for i in range(steps - 1):
            y = top - COURT_DROP * (i + 1) / steps
            rect(m, (left + end) / 2, y + 0.025, start + run * (i + 1) / (steps - 1) - 0.05,
                 end - left, 0.09, LIGHT)


def east_grounds(mesh, detail):
    m = Frame(mesh, *EAST_TRACK)
    track(m, True, detail)
    basketball_terrace(m, detail)
    for x in (42, 56):
        for i in range(4):
            a, _, b = m.pos(x, 0, -36.5 + 28 * i)
            court(Frame(mesh, a, b, m.yaw, -COURT_DROP), False, detail)
    rect(m, 18, 0.12, 76.4, 99, 24.8, "#89babe")
    for x in (-22, -7, 17, 52):
        a, _, b = m.pos(x, 0, 76.4)
        court(Frame(mesh, a, b, m.yaw + (pi / 2 if x > 0 else 0)), True, detail)
    for x in (-31, 1, 35, 67):
        fence = Frame(m, x, 76.4, pi / 2)
        if detail:
            for j in range(-3, 4):
                picket(fence, j * 4, 1.36, 0, 0.16, 2.48, GLASS)
            for y in (0.26, 1.42, 2.55):
                panel(fence, 0, y, 0, 24.15, 0.12, GLASS)
        else:
            panel(fence, 0, 1.28, 0, 24.15, 0.38, GLASS)
    for i in (-1, 1):
        rect(m, 81, 0.12, 76.5 + i * 5.6, 14, 10, "#c87b62")
        rect(m, 81, 0.19, 76.5 + i * 5.6, 12, 7, "#525580")
    for z in range(-45, 61, 10):
        x, _, b = m.pos(68, 0, z)
        mesh.tree(x, b, 5.5 + (z % 4), 0, detail)


def track_flag(m, detail):
    """Three masts on the red infield, looking back at the north facade."""
    m.box(0, 0.265, 0, 8.6, 0.22, 2.17, "#923c32")
    m.box(0, 0.41, 0, 8.23, 0.1, 1.87, "#bd5948")
    n = 10 if detail else 5
    ring = [(cos(tau * j / n), sin(tau * j / n)) for j in range(n)]

    def section(x, y, r):
        return [(x + a * r, y, b * r) for a, b in ring]

    for i in (-1, 0, 1):
        x, top = 3.1 * i, 16.37 if i else 17.5
        join(m, section(x, 0.45, 0.094), section(x, top, 0.063), "#f6fafb")
        join(m, section(x, top, 0.105), section(x, top + 0.13, 0.047), SLATE)
        if detail:
            join(m, section(x, 0.45, 0.23), section(x, 0.77, 0.157), SLATE)
            join(m, section(x, 0.77, 0.157), section(x, 0.81, 0.093), STEEL)
            panel(m, x + 0.132, top / 2 + 0.3, 0, 0.025, top - 0.82, STEEL)
        school_flag(m, detail, x + 0.06, top - 0.16, 2.29 if i else 2.73, i)


def floodlight(f, detail):
    """Paired banks of round lamps on a tapered mast facing the field."""
    if not detail:
        f.box(0, 8.65, 0, 0.2, 17.22, 0.2, STEEL)
        f.box(0, 17.2, 0, 2.04, 1.16, 0.16, SLATE)
        return

    def mast(y, r):
        return [(r * cos(i * pi / 3), y, r * sin(i * pi / 3)) for i in range(6)]

    join(f, mast(0.1, 0.19), mast(17.64, 0.085), STEEL)
    f.box(0, 0.36, 0, 0.64, 0.56, 0.64, "#a39f92")
    for y in (16.86, 17.52):
        f.box(0, y, 0, 1.84, 0.13, 0.14, SLATE)
        for x in (-0.74, 0, 0.74):
            rim = [(x + 0.31 * cos(tau * i / 8), y + 0.31 * sin(tau * i / 8), 0.41) for i in range(8)]
            join(f, [(a, b, 0.06) for a, b, _ in rim], rim, "#647583")
            for i in range(2, 8):
                f.tri(rim[0], rim[i - 1], rim[i], "#f5ebce")
                f.tri(*[(a, b, 0.06) for a, b, _ in (rim[0], rim[i], rim[i - 1])], SLATE)


def daxia_north(m, detail):
    """Track photograph. Repeat the visible window rhythm across the centre."""
    brick, white, frame = "#bd4b32", "#fffbf5", "#192b3f"
    m.box(0, 8.84, 22.41, 84.1, 17.42, 0.69, brick)
    panel(m, 0, 16.38, 22.83, 68.45, 2.04, white)
    panel(m, 0, 1.5, 22.84, 36, 1.82, STEEL)
    for x, width, ribs in (
        (-16.35, 3.45, 3),
        (-9.6, 8.94, 5),
        (0, 8.94, 5),
        (9.6, 8.94, 5),
        (16.35, 3.45, 3),
    ):
        for y, h, glass in ((3.54, 2.78, "#3e5871"), (8.26, 5.12, "#3d6288"), (13.1, 2.92, "#2c4d78")):
            panel(m, x, y, 22.88, width, h, glass)
            if detail:
                panel(m, x, y + 0.14, 22.93, width, 0.11, frame)
                for j in range(1, ribs * 2):
                    panel(m, x + width * (j / (ribs * 2) - 0.5), y, 22.94, 0.088, h, frame)
        for i in range(ribs):
            cx = x + width * ((i + 0.5) / ribs - 0.5)
            if detail:
                m.box(cx, 10.1, 23.03, 0.3, 9.87, 0.31, white)
            else:
                panel(m, cx, 10.1, 23.18, 0.38, 9.87, white)
    for s in (-1, 1):
        for x in (19.75, 23.41):
            for y, h in ((2.79, 4.22), (10.13, 8.81)):
                panel(m, s * x, y, 22.86, 0.61, h, "#213649")
        # Two columns of paired square openings recessed into the brickwork.
        for x in (26.41 * s, 27.55 * s):
            rows = (2.48, 3.59, 6.03, 7.14, 9.84, 10.95)
            for y in rows:
                panel(m, x, y, 22.79, 0.58, 0.58, "#301618")
                if detail:
                    rim = [
                        (x + i, y + j)
                        for i, j in ((-0.29, -0.29), (0.29, -0.29), (0.29, 0.29), (-0.29, 0.29))
                    ]
                    join(m, [(a, b, 22.79) for a, b in rim], [(a, b, 23.04) for a, b in rim], "#713424")
            if detail:
                for a, b in pairwise((rows[0] - 1, *rows, rows[-1] + 1)):
                    panel(m, x, (a + b) / 2, 23.04, 0.58, b - a - 0.58, brick)
        if detail:
            for x in (25.84, 26.98, 28.12):
                panel(m, s * x, 6.715, 23.04, 0.56, 9.89, brick)
        x = 31.42 * s
        panel(m, x, 8.72, 22.86, 5.63, 17.21, white)
        panel(m, x, 9.72, 22.92, 5.63, 8.12, "#456b90")
        panel(m, x, 2.8, 22.92, 5.63, 4.18, "#405979")
        if detail:
            for dx in (-2.09, -0.7, 0.7, 2.09):
                for y, h in ((9.72, 8.12), (2.8, 4.18)):
                    panel(m, x + dx, y, 22.98, 0.13, h, frame)
            for y in (2.5, 3.84, 6.74, 8.89, 9.89, 10.76, 12.94):
                panel(m, x, y, 22.97, 5.63, 0.12, frame)

    # Low railing between Daxia and the outer lane, clear of the oval.
    if detail:
        for y in (0.34, 1.49):
            m.box(0, y, 26, 86, 0.1, 0.12, SLATE)
        for i in range(-10, 11):
            m.box(4.3 * i, 0.9, 26, 0.35, 1.57, 0.36, "#b9b5af")
        for i in range(-160, 161):
            if i % 16:
                panel(m, 4.3 * i / 16, 0.91, 26, 0.06, 1.16, SLATE)
        # Sills, recessed window heads and the top reveal in the flagpole view.
        for y in (5.06, 11.22, 15.16):
            m.box(0, y, 22.91, 36.4, 0.14, 0.32, "#933723")
        m.box(0, 17.44, 22.83, 68.65, 0.15, 0.38, "#863825")
        for i in range(-8, 9):
            panel(m, i * 3.95, 16.38, 22.865, 0.047, 1.98, "#baafa1")
        for sign in (-1, 1):
            for x in (19.75, 23.41):
                for y in (2.14, 3.62, 7.1, 9.3, 11.4, 13.58):
                    panel(m, sign * x, y, 22.91, 0.62, 0.085, frame)
            for x in (18.44, 28.47):
                m.box(sign * x, 8.04, 22.96, 0.13, 15.13, 0.18, "#923c29")
            m.box(sign * 31.42, 13.89, 23, 5.75, 0.18, 0.34, white)
            for i in range(1, 5):
                panel(m, sign * 31.42, 13.89 + 0.28 * i, 22.91, 5.55, 0.035, "#b9b4ac")
    for s in (-1, 1):
        floodlight(Frame(m, s * 38, 32, s * pi / 4), detail)


def daxia_south(m, detail):
    """Five central bays and paired narrow lights visible on the new campus guide."""
    frame = "#9e513f"
    dark = "#4b4648"
    silver = "#dce1de"
    m.box(0, 8.75, 22.45, 40.5, 15.49, 0.89, frame)
    panel(m, 0, 16.96, 22.14, 55, 0.65, silver)
    panel(m, 0, 8.16, 22.94, 39.2, 14.47, dark)
    for i in range(-2, 3):
        x = i * 7.8
        panel(m, x, 10.7, 23, 7.31, 8.97, ("#5d6065", "#544f50")[i % 2])
        for k in (-1, 0, 1):
            panel(m, x + 2.26 * k, 10.73, 23.06, 0.23, 9.47, "#cdac95")
        if detail:
            m.box(x, 5.66, 23.16, 7.74, 0.48, 0.65, BRICK)
            for y in (2.5, 4.61, 6.81, 9.23, 11.56, 13.97):
                m.box(x, y, 23.04, 7.6, 0.106, 0.21, "#b28a77")
            for k in (-3, -2, -1, 0, 1, 2, 3):
                if k % 2:
                    m.box(x + k * 1.13, 10.57, 23.09, 0.086, 9.51, 0.13, dark)
                else:
                    m.box(x + k * 1.13, 10.7, 23.07, 0.23, 9.34, 0.34, "#cdac95")
                m.box(x + k * 1.13, 3.26, 23.08, 0.11, 4.29, 0.24, frame)
            m.box(x, 16.14, 22.88, 7.7, 0.41, 0.24, frame)
    for i in range(6):
        x = (i - 2.5) * 7.8
        m.box(x, 8.21, 23.23, 0.54, 14.87, 0.62, "#ae624c")
        if detail:
            m.box(x, 16.92, 22.24, 0.44, 0.78, 0.31, "#a85745")
            m.box(x - 0.14, 8.22, 23.58, 0.19, 14.85, 0.14, "#d29273")
    for y in (2.52, 5.54, 15.34):
        m.box(0, y, 23.1, 39.55, 0.25, 0.29, BRICK)
    for sign in (-1, 1):
        x = 31.4 * sign
        m.box(x, 8.54, 22.09, 5.8, 15.95, 0.43, silver)
        panel(m, x, 7.72, 22.38, 4.87, 14.09, GLASS)
        for y in (4.64, 11.92):
            panel(m, x, y, 22.44, 0.2, 6.82, STEEL)
        panel(m, x, 7.96, 22.48, 4.96, 0.33, silver)
        if detail:
            for y in (3.15, 5.63, 10.44, 12.83):
                m.box(x, y, 22.46, 4.99, 0.13, 0.21, SLATE)
            for dx in (-1.22, 1.22):
                m.box(x + dx, 7.7, 22.46, 0.12, 14.25, 0.23, "#303f50")
            for k in range(3):
                for j in range(6):
                    panel(m, sign * (22.3 + k * 1.43), 3.05 + 2.17 * j, 22.13, 0.37, 0.86, "#834433")
            for i in range(4):
                panel(m, sign * 38, 4.28 + i * 3.35, 22.14, 6.62, 0.09, "#a95b46")
    for i in range(5):
        m.box(0, 0.48 - i * 0.076, 23.53 + i * 0.69, 16.45 + i * 0.56, 0.88 - i * 0.152, 0.71, PAVING)
    m.box(0, 4.94, 24.08, 16.12, 0.32, 2.37, SLATE)
    if detail:
        m.box(0, 4.92, 25.27, 16.19, 0.21, 0.15, STEEL)
        for x in (-7.72, 7.72):
            m.box(x, 2.87, 24.95, 0.27, 3.99, 0.27, STEEL)
        for x in (-5, -2.5, 0, 2.5, 5):
            m.box(x, 2.68, 23.51, 2.43, 3.42, 0.24, "#3e5e70")
            for dx in (-1.19, 0, 1.19):
                m.box(x + dx, 2.7, 23.67, 0.073, 3.41, 0.11, STEEL)
            m.box(x, 3.72, 23.67, 2.45, 0.13, 0.12, STEEL)


def daxia_stair(m, detail, long_face):
    """Stair tower wraps two faces of a projecting silver frame."""
    m.box(0, 9, 0, 8.41, 17.82, 8.39, "#d9dbd7")
    m.box(0, 17.98, 0, 8.67, 0.33, 8.66, "#e9ece8")
    rect(m, 0, 18.16, 0, 7.66, 7.6, "#bfc6c5")
    for yaw in (0, pi / 2):
        f = Frame(m, 0, 0, yaw)
        if yaw == long_face:
            panel(f, 0, 8.94, 4.25, 6.67, 16.36, "#446382")
            if detail:
                for x in (-1.67, 0, 1.67):
                    panel(f, x, 8.94, 4.31, 0.12, 16.36, "#203448")
                for y in (2.89, 6, 7.34, 8.06, 10.76, 12.67, 15.45):
                    panel(f, 0, y, 4.33, 6.68, 0.12, "#203448")
            for y in (5, 14.02):
                if detail:
                    f.box(0, y, 4.35, 6.85, 0.74, 0.4, "#f8fbff")
                else:
                    panel(f, 0, y, 4.36, 6.85, 0.74, "#f8fbff")
            continue
        panel(f, 0, 9, 4.25, 7.17, 16.91, "#546574")
        for i in range(8):
            y = 1.55 + 2.09 * i
            panel(f, 0, y, 4.32, 7.28, 0.33, STEEL)
            if detail:
                f.box(0, y + 0.04, 4.37, 7.35, 0.18, 0.47, "#e0e4df")
                f.box(0, y + 0.97, 4.33, 7.24, 0.09, 0.17, "#b7c6cb")
        if detail:
            for x in (-3.57, -1.78, 0, 1.78, 3.57):
                f.box(x, 8.98, 4.34, 0.14, 16.88, 0.19, "#b7c4c5")
            for x in (-3.88, 3.88):
                f.box(x, 9, 4.26, 0.46, 17.61, 0.35, "#e9ece5")


def daxia_corner(m, detail):
    """Glass canopy and ramp by the southeast entrance."""
    frame = "#263a45"
    panel(m, 45.78, 2.15, 23.15, 4.66, 3.36, frame)
    m.box(45.78, 3.97, 23.98, 5.23, 0.11, 2.18, "#7e9fab")
    m.box(45.6, 0.36, 23.84, 5.46, 0.46, 1.96, PAVING)
    m.box(42.53, 1.55, 25.15, 0.46, 3.1, 4.74, "#dfdfd5")
    if not detail:
        return
    for i in range(4):
        x = 44.1 + i * 1.12
        panel(m, x, 2.16, 23.18, 1.03, 3.13, "#416275")
    for i in range(5):
        m.box(43.54 + i * 1.12, 3.91, 23.98, 0.1, 0.14, 2.19, frame)
    m.box(45.78, 3.96, 25.08, 5.28, 0.14, 0.1, frame)
    for i in range(2):
        m.box(45.6, 0.34 - i * 0.07, 25.04 + 0.42 * i, 5.46, 0.24 - i * 0.14, 0.45, PAVING)
    a, b = 48.33, 49.99
    m.quad((a, 0.59, 22.98), (a, 0.12, 27.47), (b, 0.12, 27.47), (b, 0.59, 22.98), PAVING)
    for x in (a, b):
        m.tri((x, 0.59, 22.98), (x, 0.12, 22.98), (x, 0.12, 27.47), SHADOW)
        for y in (0.56, 0.97):
            m.quad(
                (x, y + 0.59, 22.98),
                (x, y + 0.12, 27.47),
                (x, y + 0.21, 27.47),
                (x, y + 0.68, 22.98),
                SLATE,
            )
        for i in range(4):
            picket(m, x, 1.1 - 0.157 * i, 22.98 + 1.49 * i, 0.08, 1.04, SLATE)


def field_house(mesh, detail):
    """Daxia Gymnasium on the site of former outdoor courts."""
    m = Frame(mesh, 122, 384, -0.028)
    rect(m, 0, 0.115, 0, 106, 52, "#acaa94")
    rect(m, 0, 0.16, 0, 104.7, 50, "#878578")
    m.box(0, 8.8, 0, 100, 17.48, 44.15, BRICK)
    m.box(0, 0.41, 0, 101, 0.62, 45.31, "#b39d89")
    m.box(0, 17.61, 0, 101, 0.39, 45, "#8f5043")
    daxia_south(m, detail)
    daxia_north(Frame(m, 0, 0, pi), detail)
    daxia_corner(m, detail)
    for s in (-1, 1):
        for t in (-1, 1):
            angle = {(1, 1): -pi / 2, (-1, 1): 0, (-1, -1): pi / 2, (1, -1): pi}[s, t]
            long_face = pi / 2 if s == t else 0
            daxia_stair(Frame(m, 46.18 * s, 18.72 * t, angle), detail, long_face)
        side = Frame(m, 0, 0, -pi / 2 * s)
        for x, width in ((-10.7, 2.62), (0, 11.65), (10.7, 2.62)):
            panel(side, x, 8.46, 50.17, width, 12.62, "#344e5c")
            for y in (5, 14.02):
                panel(side, x, y, 50.24, width, 0.69, "#e6e6df" if x == 0 else BRICK)
            if detail:
                for i in range(-4, 5) if x == 0 else (0,):
                    panel(side, x + i * 1.16, 8.47, 50.2, 0.11, 12.7, SLATE)
                for y in (3.1, 7.96, 11.91):
                    panel(side, x, y, 50.22, width, 0.14, STEEL)
        if s > 0:
            # Planted verge on the walk north from the entrance.
            rect(side, 0, 0.13, 54.25, 46, 6.5, "#cbc5b3")
            side.box(0, 0.42, 51.96, 44.6, 0.59, 1.46, "#587638")
            for j in range(-3, 4):
                x, _, z = side.pos(6.58 * j, 0, 55.6)
                mesh.tree(x, z, 8.9 + j % 3, 0.13, False)
            if detail:
                for i in range(-34, 35):
                    colour = ("#cf4132", "#eb6844", "#f69446")[i % 3]
                    rect(side, i * 0.64, 0.74, 51.96 + 0.3 * (-1) ** i, 0.56, 0.75, colour)
                for y in (1.04, 1.58):
                    side.box(0, y, 51.09, 44, 0.083, 0.094, SLATE)
                for i in range(-11, 12):
                    side.box(2 * i, 0.85, 51.09, 0.3, 1.52, 0.32, "#a89e94")
    # Shallow silvery span. A ridge line and fine raised seams remain visible
    # even at an oblique angle, without a second canopy below the roof.
    n = 16 if detail else 6

    def roof(x, t, bias=0):
        return x, 17.83 + 1.83 * (1 - t * t) + bias, 22 * t

    for i in range(n):
        a, b = 2 * i / n - 1, 2 * (i + 1) / n - 1
        m.quad(roof(-50, a), roof(-50, b), roof(50, b), roof(50, a), ("#dbe2e6", "#dde4e7")[i % 2])
        for x in (-50, 50):
            m.quad(roof(x, a), roof(x, b), (x, 17.59, 22 * b), (x, 17.59, 22 * a), "#acb8bf")
    m.box(0, 19.71, 0, 100.11, 0.13, 0.46, "#c7ced4")
    for i in range(-24, 25, 1 if detail else 4):
        strip(m, [roof(2 * i, 2 * j / n - 1, 0.05) for j in range(n + 1)], 0.094, "#c0c9cf")
    if detail:
        # Folded metal verges follow Daxia's shallow barrel profile.
        for x in (-50, 50):
            strip(m, [roof(x, 2 * i / n - 1, 0.11) for i in range(n + 1)], 0.42, WHITE)
        for x in (-0.5, 0.5):
            for t in (-1, 1):
                m.box(x * 86, 11.66, 22 * t, 0.16, 14.61, 0.23, STEEL)
        m.box(0, 17.69, 22, 100, 0.21, 0.54, "#e1e2de")
        for x in (-28.16, 28.16):
            m.box(x, 9.14, 22.24, 0.16, 16.87, 0.29, "#865246")
    m.box(45.66, 19.07, -17.44, 5.5, 2.09, 4.7, "#d2d7d9")
    m.box(45.66, 20.17, -17.44, 5.83, 0.29, 4.99, "#e7e8e3")
    panel(m, 45.66, 19.39, -15.02, 4.56, 1.21, SLATE)


def oval_roof(m, detail):
    """Two silver shells separated by a saddle of glazing, on one elliptic rim."""
    n = 48 if detail else 20
    silver = ("#e5eaeb", "#e0e6e8", "#dae2e6", "#d6dfe3", "#d2dce1", "#ced9df",
              "#cbd6dd", "#c6d2da", "#c3cfd8", "#bfcbd5", "#bac7d1", "#b6c4ce")
    depth = len(silver) - 1 if detail else 4

    def point(u, v, bias=0):
        # At v=±1 the glass and cladding share the same curved edge.
        x = sin(u * pi / 2)
        belt = 0.059 + 0.176 * x * x
        if abs(v) <= 1:
            z = belt * v
            x *= sqrt(1 - z * z)
        else:
            x *= sqrt(1 - belt * belt)
            z = (belt + (abs(v) - 1) * (sqrt(1 - x * x) - belt)) * (1 if v > 0 else -1)
        return 33 * x, 17.55 + 7.75 * (1 - x * x - z * z) + bias, 41 * z

    def row(t, bias=0):
        return [point(2 * j / n - 1, t, bias) for j in range(n + 1)]

    glass_steps = 8 if detail else 4
    for i in range(glass_steps):
        a, b = 2 * i / glass_steps - 1, 2 * (i + 1) / glass_steps - 1
        for j in range(n):
            u, w = 2 * j / n - 1, 2 * (j + 1) / n - 1
            m.quad(
                point(u, a),
                point(u, b),
                point(w, b),
                point(w, a),
                ("#236385", "#327fa2", "#4895b7")[(j // 3 + i // 3) % 3] if detail
                else ("#4386a8", "#4f99ba", "#64a2bc")[(j // 3 + i // 3) % 3],
            )
        if detail and i:
            strip(m, row(a, 0.056), 0.11, "#a6c5ce")
    for j in range(1, n, 2):
        u = 2 * j / n - 1
        strip(
            m,
            [point(u, 2 * i / glass_steps - 1, 0.083) for i in range(glass_steps + 1)],
            0.15 if detail else 0.25,
            STEEL,
        )
    rim = []
    for s in (-1, 1):
        for i in range(depth):
            a, b = row(s * (1 + i / depth)), row(s * (1 + (i + 1) / depth))
            for j in range(n):
                color = ("#dae0e3", "#d3dadd", "#dbe2e5")[j % 3]
                if detail:
                    # Let the silver cladding darken towards the eaves.
                    color = silver[i]
                if j == 0:
                    m.tri(a[0], b[1], a[1], color)
                elif j == n - 1:
                    m.tri(a[j], b[j], a[n], color)
                else:
                    if detail:
                        color = (silver[i], silver[i + 1], silver[i + 1], silver[i])
                    m.quad(a[j], b[j], b[j + 1], a[j + 1], color)
        strip(m, row(s, 0.12), 0.87, SLATE)
        strip(m, row(s, 0.18), 0.26, WHITE)
        if detail:
            for j in range(1, n):
                u = 2 * j / n - 1
                strip(m, [point(u, s * (1 + i / depth), 0.055) for i in range(depth + 1)], 0.11, "#bdc4c2")
            for i in range(3, depth, 4):
                strip(m, row(s * (1 + i / depth), 0.065), 0.086, "#b3bcc1")
        rim.extend(row(s * 2)[::-s][:-1])
        rim.extend(point(-s, s * (1 - 2 * i / glass_steps)) for i in range(glass_steps))
    # Flared aluminium fascia and shaded soffit around the inset glazing.
    skirt = [(x * 0.97, 14.73, z * 0.97) for x, _, z in rim]
    join(m, skirt, rim, "#d6d9d7")
    if detail:
        # Raise the glazing caps over the curved saddle, with dark returns.
        for sign in (-1, 1):
            edge = row(sign, 0.22)
            for a, b in pairwise(edge):
                m.quad(a, b, (b[0], b[1] + 0.15, b[2]), (a[0], a[1] + 0.15, a[2]), SLATE)
            strip(m, row(sign, 0.38), 0.23, WHITE)
        # Fold the edges of the cladding over the two curved roof lobes.
        def seam(edge, at, top):
            (x, _, z), (u, _, v) = edge
            scale, y = (1.001, 17.55) if top else (0.971, 14.73)
            return scale * (x + at * (u - x)), y, scale * (z + at * (v - z))

        for edge in zip(rim, rim[1:] + rim[:1]):
            for a in (0, 0.5):
                b = a + 0.027
                m.quad(
                    seam(edge, a, False),
                    seam(edge, b, False),
                    seam(edge, b, True),
                    seam(edge, a, True),
                    "#a9b3b6",
                )
        join(
            m,
            [(x * 0.999, 17.34, z * 0.999) for x, _, z in rim],
            [(x * 1.002, 17.56, z * 1.002) for x, _, z in rim],
            "#e9edeb",
        )
    join(m, [(x * 0.89, 14.68, z * 0.89) for x, _, z in rim], skirt, "#61646a")


def oval_south_entry(m):
    w = 15
    # Bridge the rounded plinth and the straight top tread at one level.
    threshold, stair = 38.58, 43 - 0.69 / 2
    m.box(0, 0.61, (threshold + stair) / 2, 16, 0.83, stair - threshold, PAVING)
    for j in range(6):
        rect(m, 0, 1.04 - j * 0.13, 43.26 + j * 0.65, 15.8 + j * 0.7, 0.12, LIGHT)
    m.box(0, 2.95, 37.49, w, 4.05, 2.19, "#365669")
    m.box(0, 4.96, 38.58, w + 0.4, 0.28, 0.74, STEEL)
    for i in range(11):
        x = w * (i / 10 - 0.5)
        m.box(x, 2.97, 38.63, 0.14, 4.03, 0.19, STEEL)
        if i < 10:
            m.box(x + w / 20, 3.44, 38.64, w / 10, 0.12, 0.21, STEEL)
            if i in (2, 3, 6, 7):
                m.box(x + w / 20, 2.11, 38.78, 0.08, 0.74, 0.11, LIGHT)
    for x in (-w / 2, w / 2):
        for j in range(6):
            m.box(x, 1.51 - 0.132 * j, 43.13 + 0.64 * j, 0.11, 1.02, 0.11, STEEL)
        m.quad((x, 2, 43), (x, 2.13, 43), (x, 1.44, 46.53), (x, 1.31, 46.53), SLATE)


def stair_run(m, a, b, detail, *, open_back=False, tile="#bb7650"):
    """Across runs from the outer parapet (0) to the inner one (1)."""

    def pt(t, across, lift=0, level=None):
        x, y, z, dx, dz = (u + (v - u) * t for u, v in zip(a, b))
        return x + dx * across, (y if level is None else level) + lift, z + dz * across

    rise = b[1] - a[1]
    if not detail or not rise:
        m.quad(pt(0, 0), pt(0, 1), pt(1, 1), pt(1, 0), PAVING)
    else:
        steps = round(abs(rise) / 0.174)
        for i in range(steps):
            t, u = i / steps, (i + 1) / steps
            low, high = sorted((a[1] + rise * t, a[1] + rise * u))
            edge = t if rise > 0 else u
            inset = edge + (u - t if rise > 0 else t - u) * 0.22
            m.quad(pt(edge, 0.07, 0.018, high), pt(edge, 0.93, 0.018, high),
                   pt(inset, 0.93, 0.018, high), pt(inset, 0.07, 0.018, high), "#f7e2b6")
            m.quad(
                pt(t, 0, level=high), pt(t, 1, level=high), pt(u, 1, level=high), pt(u, 0, level=high), PAVING
            )
            m.quad(
                pt(edge, 0, level=low),
                pt(edge, 1, level=low),
                pt(edge, 1, level=high),
                pt(edge, 0, level=high),
                SHADOW,
            )
    m.quad(pt(0, 0, -0.34), pt(1, 0, -0.34), pt(1, 1, -0.34), pt(0, 1, -0.34), STEEL)
    # Leave the back of the central landing open for the run to the gallery.
    for edge in (0,) if open_back else (0, 1):
        cap = "#fff2dc"
        for low, high, color in ((-0.34, -0.08, cap), (-0.08, 1.04, tile), (1.04, 1.23, cap)):
            m.quad(pt(0, edge, low), pt(1, edge, low), pt(1, edge, high), pt(0, edge, high), color)
        if detail:
            # Tile joints on the exposed brick parapet follow the stair slope.
            if tile == "#bb7650":
                count = max(2, round(sqrt((a[0]-b[0])**2 + (a[2]-b[2])**2) / 1.5))
                outer = -0.008 if edge == 0 else 1.008
                for j in range(1, count):
                    u, v = (j - 0.02) / count, (j + 0.02) / count
                    m.quad(pt(u, outer, -0.08), pt(v, outer, -0.08),
                           pt(v, outer, 1.04), pt(u, outer, 1.04), "#914830")
            inside = 0.065 if edge == 0 else 0.935
            m.quad(pt(0, inside), pt(0, inside, 1.23), pt(1, inside, 1.23), pt(1, inside), tile)
            m.quad(pt(0, edge, 1.23), pt(0, inside, 1.23), pt(1, inside, 1.23), pt(1, edge, 1.23), cap)
            for t in (0, 1):
                if (a, b)[t][1] < 1:
                    m.quad(pt(t, edge), pt(t, inside), pt(t, inside, 1.23), pt(t, edge, 1.23), cap)


def pool_stairs(m, detail):
    """Mirrored flights on the oval's north side, as seen from the track.

    Each station records a point on the outer edge and the width vector
    towards the hall. Both turn with the curve of the stadium.
    """
    for sign in (-1, 1):
        pool_stair_side(m, detail, sign)


def pool_stair_side(m, detail, sign):
    def station(x, y, z, dx, dz):
        return sign * x, y, z, sign * dx, dz

    stations = [
        station(6.3, 0.21, 48.7, 0, -3.8),
        station(14.5, 3.26, 45.2, -0.6, -3.8),
        station(16.3, 3.26, 44.9, -0.7, -3.8),
        station(24.5, 6.14, 42.6, -1.4, -3.8),
        station(30.7, 6.14, 38.9, -2.5, -3.25),
        station(34.7, 3.14, 30.1, -3.3, -2.28),
        station(35.6, 3.14, 28.3, -3.42, -2.03),
        station(38.4, 0.17, 19, -3.7, -1.2),
    ]
    for i, (a, b) in enumerate(pairwise(stations)):
        stair_run(m, a, b, detail, open_back=i == 3)
    for i in (1, 3, 4, 6):
        x, y, z, dx, dz = stations[i]
        px, pz = x + dx / 2, z + dz / 2
        m.box(px, y / 2 - 0.09, pz, 1, y - 0.28, 1, STEEL)
        if detail:
            m.box(px, 0.37, pz, 1.36, 0.58, 1.36, "#a7a299")
            m.box(px, y - 0.51, pz, 1.38, 0.38, 1.38, "#d6d6cf")
    # The shared edge follows the two inner corners of the landing.
    x, y, z, dx, dz = stations[3]
    u, _, v, du, dv = stations[4]
    bend = (x + dx, y, z + dz, u + du - x - dx, v + dv - z - dz)
    landing = station(16.9, 10.85, 34.6, 4.2, -3.6)
    door = station(14.9, 10.85, 31.95, 4.0, -3.35)
    stair_run(m, bend, landing, detail, tile="#dedfd6")
    stair_run(m, landing, door, detail, tile="#dedfd6")
    if detail:
        portal = Frame(m, sign * 17.43, 30.93, -sign * 0.715)
        portal.box(0, 12.65, 0, 4.18, 3.62, 0.86, "#1b3441")
        for dx in (-2, -1, 0, 1, 2):
            portal.box(dx, 12.65, 0.46, 0.086, 3.6, 0.11, STEEL)
        for h in (13.54, 14.42):
            portal.box(0, h, 0.49, 4.18, 0.097, 0.13, STEEL)


def oval_hall(mesh, detail):
    m = Frame(mesh, 117, 477, 0.036)
    n = 64 if detail else 24

    def ellipse(offset):
        return [((33 + offset) * cos(tau * i / n), (41 + offset) * sin(tau * i / n)) for i in range(n)]

    layer(m, ellipse(12), 0.12, PAVING)
    if detail:
        for r, y in ((6.6, 0.202), (10.8, 0.163)):
            join(m, outline(ellipse(r), y), outline(ellipse(r + 0.32), y), "#ad9f8d")
        for i in range(n):
            t = tau * i / n
            strip(m, [((33 + r) * cos(t), 0.197, (41 + r) * sin(t)) for r in (5.05, 10.76)], 0.072, "#baad99")
    rect(m, 46, 0.076, 0, 25, 13, PAVING)
    rect(m, 28, 0.087, 46, 10, 25, PAVING)
    layer(m, ellipse(7), 0.17, "#c9b999")
    layer(m, ellipse(5), 0.21, SHADOW)
    profile = [
        (4, 0.22, 3, 0.62, "#baad96"),
        (3, 0.62, 2, 0.97, LIGHT),
        (2, 0.97, -4, 1, "#b9ad99"),
        (-4, 1, -4, 8.62, ("#193444", "#537f8a", "#537f8a", "#193444") if detail else "#284451"),
        (-4, 8.62, -1.2, 8.84, "#474d51"),
        (-1.2, 8.84, -0.54, 9.77, "#899296"),
        (-0.54, 9.77, -1.4, 10.78, "#c6cfd1"),
        (-1.4, 10.78, -2.82, 10.84, STEEL),
        (-2.82, 10.84, -2.82, 14.83, "#264857"),
    ]
    for off, y, d, h, color in profile:
        join(m, outline(ellipse(off), y), outline(ellipse(d), h), color)

    # Short, dark upper ribbon and a deeper lower curtain wall. At the north
    # end, pale cladding panels span the bays above the ground-floor glazing.
    def pt(t, y, r):
        return (33 + r) * cos(t), y, (41 + r) * sin(t)

    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n
        c, s = cos(a), sin(a)
        yaw = atan2(41 * c, -33 * s)
        if not i % (4 if detail else 2):
            m.box(29.38 * c, 4.77, 37.38 * s, 0.93, 7.74, 0.98, "#abb2b1", yaw)
            if detail:
                for y in (1.25, 8.37):
                    m.box(29.38 * c, y, 37.38 * s, 1.14, 0.54, 1.19, "#c6cecb", yaw)

        if sin((a + b) / 2) < -0.7:
            m.quad(pt(a, 4.89, -3.8), pt(b, 4.89, -3.8), pt(b, 8.48, -3.8), pt(a, 8.48, -3.8), "#d5d6cf")
            if detail:
                # Recesses between the pale panels and a continuous
                # projecting sill above the lower glass seen from the stairs.
                m.quad(pt(a, 4.89, -3.77), pt(a + 0.002, 4.89, -3.77),
                       pt(a + 0.002, 8.48, -3.77), pt(a, 8.48, -3.77), "#99a4a5")
                for y, r, h, d, shade in (
                    (4.71, -4, 4.82, -3.62, SLATE),
                    (4.82, -3.62, 4.96, -3.62, "#eef0e6"),
                    (4.96, -3.62, 4.96, -3.82, STEEL),
                ):
                    m.quad(pt(a, y, r), pt(b, y, r), pt(b, h, d), pt(a, h, d), shade)
                for y in (6.06, 7.28):
                    m.quad(
                        pt(a, y, -3.76),
                        pt(b, y, -3.76),
                        pt(b, y + 0.046, -3.76),
                        pt(a, y + 0.046, -3.76),
                        "#acb7b5",
                    )
                for y in (5.45, 6.66, 7.87):
                    for t in (a + (b - a) / 4, b - (b - a) / 4):
                        m.quad(
                            pt(t - 0.003, y, -3.68),
                            pt(t + 0.003, y, -3.68),
                            pt(t + 0.003, y + 0.13, -3.68),
                            pt(t - 0.003, y + 0.13, -3.68),
                            SLATE,
                        )
        if detail:
            # The inset upper gallery alternates blue and slate tinted panes.
            shade = ("#315566", "#365969", "#305366", "#274859", "#2a5060")[i % 5]
            m.quad(pt(a, 10.87, -2.79), pt(b, 10.87, -2.79), pt(b, 14.7, -2.79), pt(a, 14.7, -2.79),
                   ("#162d40", "#1c3848", shade, shade))
            # Continuous folded metal lip above the upper ribbon windows.
            m.quad(pt(a, 14.56, -1.11), pt(b, 14.56, -1.11),
                   pt(b, 14.83, -0.89), pt(a, 14.83, -0.89), "#e1e8e6")
            m.quad(pt(a, 14.56, -1.11), pt(b, 14.56, -1.11),
                   pt(b, 14.66, -2.8), pt(a, 14.66, -2.8), "#63737f")
            for t in (a, (a + b) / 2):
                m.quad(
                    pt(t - 0.001, 8.88, -1.15),
                    pt(t + 0.001, 8.88, -1.15),
                    pt(t + 0.001, 9.74, -0.49),
                    pt(t - 0.001, 9.74, -0.49),
                    "#75858c",
                )
                for r, y, h, shade in ((-2.72, 12.78, 3.94, "#172f38"), (-3.9, 4.75, 7.6, "#657784")):
                    m.quad(
                        pt(t - 0.002, y - h / 2, r),
                        pt(t + 0.002, y - h / 2, r),
                        pt(t + 0.002, y + h / 2, r),
                        pt(t - 0.002, y + h / 2, r),
                        shade,
                    )
            for y, r in ((2.0, -3.92), (3.12, -3.92), (4.26, -3.92), (7.2, -3.92), (13, -2.74)):
                m.quad(pt(a, y, r), pt(b, y, r), pt(b, y + 0.092, r), pt(a, y + 0.092, r), "#71858c")
            m.quad(pt(a, 9.74, -0.51), pt(b, 9.74, -0.51), pt(b, 9.81, -0.51), pt(a, 9.81, -0.51), "#edf1ef")

    pool_stairs(Frame(m, 0, 0, pi), detail)
    for s in (-1, 1):
        m.box(33.8 * s, 4.6, 0, 8.2, 0.6, 15, SLATE)
        if detail:
            m.box(33.8 * s, 0.56, 0, 4.25, 0.9, 14, PAVING)
            m.box(37.9 * s, 4.6, 0, 0.17, 0.24, 15.1, LIGHT)
        for z in (-6.5, 6.5):
            m.box(37 * s, 2.42, z, 0.66, 4.42, 0.66, LIGHT)
        count, tread = (7, 0.65) if detail else (5, 0.69)
        for i in range(count):
            m.box((36.25 + i * 0.65) * s, 0.56 - i * 0.055, 0, tread, 0.9 - i * 0.11, 14, PAVING)
            if detail:
                rect(m, (36.5 + i * 0.65) * s, 1.025 - i * 0.11, 0, 0.12, 13.9, LIGHT)
    # Broad southern entrance and short returns at the foot of the steps.
    m.box(0, 5.64, 40.78, 16.6, 0.43, 6.77, SLATE)
    m.box(0, 5.64, 44.14, 16.7, 0.24, 0.25, LIGHT)
    for x in (-7.6, 7.6):
        m.box(x, 3.21, 43.1, 0.52, 4.8, 0.57, LIGHT)
    for i in range(6):
        m.box(0, 0.56 - 0.065 * i, 43 + i * 0.65, 16 + 0.7 * i, 0.93 - 0.13 * i, 0.69, PAVING)
    if detail:
        oval_south_entry(m)
    oval_roof(m, detail)
    for x, z, a in ((73, 532, 0.74), (92, 545, 0.38)):
        mesh.box(x, 2.5, z, 21, 5, 9, GLASS, a)
        mesh.box(x, 5.21, z, 21.5, 0.55, 9.6, STEEL, a)
        if detail:
            frame = Frame(mesh, x, z, a)
            for pos in range(-10, 11, 2):
                frame.box(pos, 2.5, 4.53, 0.22, 5, 0.23, LIGHT)
    for i in range(26):
        a = tau * i / 26
        if abs(sin(a)) < 0.24 or sin(a) < -0.65 or (sin(a) > 0.7 and cos(a) < 0):
            continue
        mesh.tree(117 + 47 * cos(a), 477 + 54 * sin(a), 6 + i % 4, 0.09 if cos(a) > 0 else 0, detail)


def west_forecourt(mesh, detail):
    """Connect Daxia's south steps to the oval and the west gate approach."""
    # Keep the apron beneath the plinths and above the through road.
    court = [(69, 407), (177, 404), (179, 418), (147, 422), (145, 432), (97, 440), (82, 437), (72, 423)]
    layer(mesh, court, 0.086, "#d4c6b2")
    strip(mesh, [(70, 0.096, 478), (74, 0.096, 453), (81, 0.096, 434), (93, 0.096, 419)], 11, PAVING)
    # Widen the curve under both landings, including their corner piers.
    layer(mesh, [(75, 445), (83, 430), (100, 428), (97, 447)], 0.104, PAVING)
    layer(mesh, [(134, 431), (145, 430), (157, 447), (153, 463), (136, 446)], 0.104, PAVING)
    # Paved crescent along the eastern side of the old hall.
    layer(
        mesh,
        [(144, 456), (153, 451), (167, 451), (171, 460), (170, 495), (155, 524), (137, 526)],
        0.093,
        PAVING,
    )
    forecourt = Frame(mesh, 122, 384, -0.028)
    for sign in (-1, 1):
        # Rounded returns visible just outside the new hall.
        start = 0 if sign > 0 else pi / 2
        arc(forecourt, sign * 24, 0.183, 25, 7.4, 3.8, "#eadfcd", 12 if detail else 4, start, start + pi / 2)
        rect(forecourt, sign * 16.5, 0.183, 32.4, 15, 3.8, "#eadfcd")
    rect(forecourt, 0, 0.187, 30.3, 18, 9, "#eadfcd")
    if detail:
        # Keep the east entrance and the path opposite it free of parking.
        for z in (455, 488):
            for i in range(5):
                rect(mesh, 163, 0.14, z + 2.6 * i, 5.5, 0.11, "#efe6d8")
            rect(mesh, 165.75, 0.144, z + 5.2, 0.12, 10.5, "#efe6d8")
        # Stone joints, drain bands and low planting around the walking route.
        for x in range(-42, 50, 3):
            rect(forecourt, x, 0.204, 30, 0.045, 9.1, "#bdaf9c")
        for z in (27, 30, 33, 35.7):
            rect(forecourt, 0, 0.212, z, 90, 0.066, "#b9ab97")
        for sign in (-1, 1):
            for x in range(11, 22, 2):
                for z in (27.8, 29.4):
                    a, _, b = forecourt.pos(sign * x, 0, z)
                    mesh.crown(a, 0.72, b, 1.25, 1.36, "#71904b" if x % 4 == 1 else "#628054")
            forecourt.box(16 * sign, 0.32, 28.55, 12.8, 0.47, 3.8, "#baaa95")
        for x, z in ((80, 422), (73, 444), (151, 423), (166, 457), (157, 508), (69, 492)):
            mesh.cyl(x, 2.53, z, 0.1, 4.96, "#51616a", 6)
            mesh.cyl(x, 0.48, z, 0.25, 0.88, "#70818a", 6)
            mesh.cyl(x, 5.01, z, 0.59, 0.22, WHITE, 8)
            mesh.cyl(x, 5.2, z, 0.68, 0.18, SLATE, 8)

    # Keep the inner passage open. Concentrate trees along the two edges.
    for x, z in (
        (54, 412),
        (61, 421),
        (67, 430),
        (54, 436),
        (59, 448),
        (63, 460),
        (62, 485),
        (65, 499),
        (149, 430),
        (158, 426),
        (167, 429),
        (158, 437),
        (167, 445),
    ):
        mesh.tree(x, z, 8 + z % 4, 0, detail)
    if detail:
        for x, z in (
            (65, 411),
            (51, 423),
            (59, 430),
            (66, 442),
            (50, 449),
            (54, 461),
            (55, 493),
            (59, 504),
            (149, 424),
            (153, 434),
            (164, 437),
            (168, 485),
        ):
            mesh.tree(x, z, 8 + x % 5, 0, True)


def build(mesh, detail):
    west = Frame(mesh, 116.5, 273, -0.033)
    track(west, False, detail)
    track_flag(Frame(west, 0, 67, pi), detail)
    for side in (-1, 1):
        bleachers(west, side, detail)
        # The northern pair follows qualiawu's four-corner layout. Set them
        # beyond the ends of the stands, outside lane eight and the tree row.
        floodlight(Frame(west, side * 43, -59, side * pi / 4), detail)
    # Pale wall against the tree belt behind the flags in the 2025 photo.
    # Length and setback are illustrative. End it before the Daxia approach.
    wall = Frame(mesh, 61, 344, -pi / 2)
    wall.box(0, 1.42, 0, 30, 2.84, 0.42, "#d8d3bd")
    if detail:
        for i in range(-5, 6):
            wall.box(2.94 * i, 1.45, 0, 0.29, 2.9, 0.58, "#e1ddcb")
        for i in range(-3, 4):
            mesh.tree(58.9, 344 + i * 4.3, 7.6 + i % 3, 0, True)
        wall.box(0, 2.86, 0, 30.05, 0.13, 0.53, LIGHT)
        for y in (0.39, 1.12, 1.85, 2.58):
            panel(wall, 0, y, 0.23, 30, 0.04, "#bdb69d")
    library_shelter(west, detail)
    west_shelter(west, detail)
    field_house(mesh, detail)
    oval_hall(mesh, detail)
    west_forecourt(mesh, detail)
    for z in range(363, 412, 7):
        mesh.tree(64, z, 7 + z % 3, 0, detail)
