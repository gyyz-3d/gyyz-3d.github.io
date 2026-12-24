"""Zhengben Academy on the upper terrace of Bi Garden, facing the pond."""

from math import cos, pi, sin, tau

from facade import strokes

RED = "#bd3d39"
WOOD = "#da915c"
SLATE = "#43434b"
FLOOR = 4.125
LINTEL = 6.73

# Hand-lettered from the pond-side photograph, in the order seen from the
# water (read from the right). Each knot has x, y and brush pressure.
TABLET = (
    # 院
    (
        ((1.7, 2, 0.5), (1.5, 9.5, 1.2), (1, 14.6, 1.4), (1.3, 15.5, 0.35)),
        ((0.8, 1.9, 0.3), (4.8, 1.3, 1.4), (3.1, 6.3, 0.8), (5, 8.2, 1.4), (4.3, 9.8, 1.3), (2, 9, 0.3)),
        ((9.8, 0, 0.4), (11.4, 1.8, 1.6)),
        ((7.6, 3.1, 0.4), (6.9, 5.3, 1.2)),
        ((7.5, 3.9, 0.65), (14.4, 2.6, 1.3), (13.5, 4.5, 0.3)),
        ((8.3, 6.6, 0.6), (12, 5.4, 1.2)),
        ((5.8, 9.5, 0.45), (10, 8.3, 1.1), (14, 7.5, 1.3)),
        ((9.6, 8.8, 1.2), (7.9, 11.8, 1), (4, 15.2, 0.24)),
        ((11, 9.1, 0.56), (10.7, 13.1, 1.2), (12.4, 14.5, 1.3), (15.6, 14, 1.1), (15.4, 12.2, 0.21)),
    ),
    # 書
    (
        ((5.2, 2.3, 0.47), (12.5, 1.9, 1.1), (11.2, 5.3, 1), (5, 6, 0.44)),
        ((0.4, 4.9, 0.52), (7.4, 3.8, 0.84), (14.6, 3.4, 1.1)),
        ((4.2, 7.8, 0.53), (12, 6.7, 0.99)),
        ((2, 10, 0.57), (8.7, 8.8, 1.05), (14.1, 8.6, 0.93)),
        ((7.5, 0, 1.2), (8, 2, 1.45), (7.6, 10, 0.71)),
        ((4.7, 11, 0.85), (5.3, 15.5, 1.1)),
        ((4.6, 11.5, 0.52), (11.7, 10.4, 1.3), (11, 14.3, 1.07), (5.3, 15.2, 0.65)),
        ((5.4, 13.3, 0.5), (10, 12.5, 0.89)),
    ),
    # 本
    (
        ((1, 5.8, 0.46), (7.3, 4.5, 1.2), (13.2, 3.5, 1.4)),
        ((7.3, 0, 0.5), (8.5, 1.5, 1.52), (8, 11.6, 1.1), (8.4, 15.7, 0.69)),
        ((7.6, 4.4, 1.15), (4.6, 8.5, 1.22), (0, 11.5, 0.36)),
        ((8.6, 4.6, 0.9), (12.7, 8.8, 1.29), (15.5, 9.9, 0.5)),
        ((4.5, 11.9, 0.65), (10.9, 10.5, 1.27)),
    ),
    # 正
    (
        ((2.1, 3.6, 0.33), (7.1, 2.5, 1.3), (13.4, 1.6, 1.55)),
        ((8.5, 2.8, 1.18), (7.7, 8.1, 1.01), (8, 13.7, 0.89)),
        ((3.7, 7.4, 0.52), (3, 11.2, 1.1), (3.6, 14.1, 1.2)),
        ((8.3, 8.3, 0.68), (13.9, 7.1, 1.45)),
        ((0.7, 14.5, 0.55), (5.2, 13.9, 0.98), (12.9, 13.4, 1.55), (15.4, 13.9, 0.58)),
    ),
)


def tablet(f):
    f.box(0, 9.18, 0.37, 4.04, 1.19, 0.18, "#381e22")
    if f.detail:
        f.shade(0, 8.58, 0.064, 4.02, 0.12, "#9b5134")
        f.face(0, 9.18, 0.468, 4.02, 1.15, ("#31191e", "#301b21", "#543036", "#48262c"))
        # A recessed wooden field leaves the gilded strokes proud of the moulding.
        for sign in (-1, 1):
            f.beam(0, 9.18 + sign * 0.556, 0.462, 4.04, 0.066, 0.055, "#713d2c")
            f.beam(sign * 1.985, 9.18, 0.462, 0.07, 1.046, 0.055, "#713d2c")
            f.face(0, 9.18 + sign * 0.53, 0.525, 3.94, 0.019, "#d9985e")
            f.face(sign * 1.96, 9.18, 0.525, 0.018, 1.04, "#c98d5d")
        f.face(-1.84, 8.92, 0.49, 0.146, 0.166, "#d4513f")
        f.face(-1.84, 8.92, 0.506, 0.093, 0.117, "#8a2b2a")
    for i, glyph in enumerate(TABLET):
        strokes(f, glyph, 0.08 + (i - 1.5) * 0.94, 9.18, 0.517, 0.735, 0.764, "#ffdc8a", "#1d1419")


def roof(x):
    return 11.38 - abs(x) * 0.56


def tile_roll(f, x, z):
    """Courses overlap down the pitch. The last roll ends just beyond the fascia."""
    profile = [(-0.113, 0.0), (-0.071, 0.068), (0, 0.093), (0.071, 0.068), (0.113, 0)]
    shades = ("#525258", "#858389", "#a4a2a1", "#696970")
    for i in range(8):
        near, far = x * i / 8, x * (i + 1) / 8
        # The projecting edge casts a narrow dark line across the next tile.
        for j, shade in enumerate(shades):
            a, h = profile[j]
            b, k = profile[j + 1]
            f.quad(
                (near, roof(near) + h, z + a),
                (near, roof(near) + k, z + b),
                (far, roof(far) + k * 1.28, z + b),
                (far, roof(far) + h * 1.28, z + a),
                ("#474651", "#474651", shade, shade),
            )
    rim = [(x, roof(x) + 1.28 * h, z + offset) for offset, h in profile]
    for j in range(1, len(rim) - 1):
        f.tri(rim[0], rim[j], rim[j + 1], "#484755")


def pitched_roof(f):
    """The white verge, tiled slopes and timberwork share a straight pitch."""
    for side in (-1, 1):
        x = side * 5.94
        front, rear = 0.96, -9.3
        a, b = roof(0) - 0.18, roof(x) - 0.18
        for y, color in ((0.18, SLATE), (0, "#422126")):
            f.quad((0, a + y, front), (x, b + y, front), (x, b + y, rear), (0, a + y, rear), color)
        f.quad((x, b, front), (x, b + 0.18, front), (x, b + 0.18, rear), (x, b, rear), SLATE)
        for z, color in ((front, "#f6f1e0"), (rear, SLATE)):
            f.quad((0, a, z), (x, b, z), (x, b + 0.18, z), (0, a + 0.18, z), color)
        if f.detail:
            # A pale verge down each side, edged in the darker wood of the soffit.
            for lift, drop, depth, tone in (
                (0.02, 0.07, 0.056, "#fff8e2"),
                (-0.05, 0.13, 0.03, "#f3dfc5"),
                (-0.18, 0.07, 0.014, "#73362d"),
            ):
                z = front + depth
                f.quad(
                    (0, roof(0) + lift, z),
                    (x, roof(x) + lift, z),
                    (x, roof(x) + lift - drop, z),
                    (0, roof(0) + lift - drop, z),
                    tone,
                )
            for j in range(36):
                tile_roll(f, x, front - (j + 0.5) * 0.285)
    f.box(0, 11.42, -4.17, 0.19, 0.16, 10.44, "#615e62")


def gable(f):
    eave = roof(5) - 0.18
    for z in (0, -8.6):
        f.tri((-5, eave, z), (5, eave, z), (0, roof(0) - 0.18, z), ("#d48a55", "#c47b51", "#673132"))
    if f.detail:
        for i in range(18):
            h = 8.37 + 0.155 * i
            f.face(0, h, 0.02, min(10, 2 * (roof(0) - 0.2 - h) / 0.56), 0.025, "#8d4735")
    for y, w, h in ((8.1, 10.05, 0.46), (9.39, 6, 0.24), (10.16, 3.24, 0.23)):
        f.beam(0, y, 0, w, h, 0.2, RED)
        if f.detail:
            f.shade(0, y - h / 2, 0.045, w - 0.16, 0.14, "#a3563a")
    for i in range(-3, 4):
        x = 1.61 * i
        top = roof(x) - 0.36
        bottom = FLOOR if i in (-3, 0, 3) else 8.19
        if i == 0 and f.detail:
            f.m.cyl(*f.p(0, (8.17 + FLOOR) / 2, 0.09), 0.18, 8.17 - FLOOR, "#ca4940")
            bottom = 8.13
        f.beam(x, (top + bottom) / 2, 0, 0.288, top - bottom, 0.26, RED)
        if f.detail:
            # Round purlins are visible beneath the deep overhang from either side.
            # Chamfer the round ends and recess the painted core under the verge.
            ends = None
            for radius, z, shade in (
                (0.183, 0, None),
                (0.183, 0.85, "#7c2b28"),
                (0.18, 0.9, "#b74933"),
                (0.159, 0.923, "#ee885e"),
                (0.131, 0.923, "#932d25"),
                (0.116, 0.91, "#722523"),
            ):
                rim = [
                    f.p(x + radius * cos(j * tau / 16), top + radius * sin(j * tau / 16), z)
                    for j in range(16)
                ]
                if ends:
                    f.m.band(ends, rim, shade)
                ends = rim
            for j in range(2, len(ends)):
                f.m.tri(ends[0], ends[j - 1], ends[j], "#dc5845")
    tablet(f)


def lantern(f):
    """Dark-framed square pendant seen through the open left doorway."""
    f.box(0, 0.52, 0, 0.035, 0.54, 0.035, "#301b1b")
    for h in (-0.27, 0.27):
        f.box(0, h, 0, 0.47, 0.057, 0.44, "#583428")
    for i in range(4):
        side = f.at(0, 0, i * pi / 2)
        side.face(0, 0, 0.21, 0.42, 0.5, ("#ffd586", "#fffbce", "#fff7c7", "#ffe499"))
        for sign in (-1, 1):
            side.face(sign * 0.191, 0, 0.226, 0.044, 0.49, "#42241c")
            side.face(sign * 0.112, 0, 0.226, 0.017, 0.49, "#85522e")
            side.face(0, sign * 0.188, 0.225, 0.36, 0.019, "#784626")


def doorway(f, lit):
    """A half-open lattice leaf in front of a recessed, shaded vestibule."""
    f.tile(0, FLOOR, -1.945, 2.64, 2.11, "#7b4634")
    f.tile(0, LINTEL, -1.5, 2.64, 3, "#3a2020")
    f.face(0, 5.44, -3, 2.64, 2.68, "#26181d")
    for sign in (-1, 1):
        side = f.at(sign * 1.32, -1.5, sign * pi / 2)
        side.face(0, 5.44, 0, 3, 2.68, "#3d2825")
    f.beam(-0.68, 5.43, -0.21, 1.26, 2.59, 0.13, "#ac2931")
    f.face(-0.68, 5.88, -0.065, 0.95, 1.28, "#28171c")
    if not f.detail:
        return
    for i in range(9):
        f.face(-1.18 + i * 0.296, 5.44, -2.97, 0.065, 2.63, "#4d342e")
        f.face(0, 4.19 + i * 0.304, -2.95, 2.64, 0.065, "#432b27")
    if lit:
        lantern(f.at(0.23, -0.58, 0.26, lift=6.21))
        lantern(f.at(0.83, -0.69, 0.26, lift=6.39))
    # Frame the opening without crossing the two sightlines to the lamps.
    for sign in (-1, 1):
        f.beam(sign * 1.34, 5.43, 0, 0.12, 2.61, 0.1, "#862c25")
        f.face(sign * 1.3, 5.43, 0.11, 0.024, 2.61, "#dc734b")
    f.beam(0, 6.83, 0, 2.87, 0.2, 0.21, "#9f342a")
    f.face(0, 6.88, 0.22, 2.87, 0.036, "#e46542")
    f.shade(0, 6.94, 0.02, 2.82, 0.2, "#8b4432")
    for h in (4.23, 5.23, 6.58):
        f.beam(-0.68, h, -0.14, 1.2, 0.078, 0.15, "#db5240")
    for x in (-1.20, -0.16):
        f.beam(x, 5.43, -0.14, 0.073, 2.53, 0.15, "#c64133")
    f.face(-0.68, 4.69, -0.06, 0.95, 0.73, "#92242b")
    f.face(-0.68, 4.69, -0.04, 0.84, 0.63, "#c33d39")
    f.face(-0.68, 5.15, -0.04, 1.23, 0.067, "#ef6d55")
    for s in (-1, 1):
        x = -0.68 + s * 0.32
        f.face(-0.68 + s * 0.109, 5.88, -0.038, 0.038, 0.91, "#b7352c")
        f.face(-0.68, 5.88 + s * 0.153, -0.012, 0.665, 0.041, "#ca4337")
        f.face(-0.68, 4.69 + s * 0.24, -0.017, 0.73, 0.024, "#e2734d")
        f.face(-0.68 + s * 0.351, 4.69, -0.017, 0.025, 0.455, "#e2734d")
        f.face(x, 5.88, 0, 0.058, 1.29, "#df5a46")
        f.face(-0.68, 5.88 + s * 0.46, 0.021, 0.97, 0.057, "#df5a46")
        for t in (-1, 1):
            f.face(x, 5.88 + t * 0.27, 0.024, 0.32, 0.055, "#dc5243")
            f.face(-0.68 + s * 0.17, 5.88 + t * 0.365, 0, 0.056, 0.23, "#dc5243")
    f.beam(-0.13, 5.21, -0.08, 0.045, 0.23, 0.12, "#dd9851")


def siding(f, x, w, base, top):
    """Shallow grooves and bevels catching the light on horizontal boards."""
    if not f.detail:
        f.face(x, (base + top) / 2, 0, w, top - base, WOOD)
        return
    count = round((top - base) / 0.155)
    pitch = (top - base) / count
    for i in range(count):
        y = base + i * pitch
        shade = ("#da8b56", "#d48b55", "#cc804d", "#cf7e4f", "#da8d52")[i % 5]
        f.face(x, y + 0.01, 0, w, 0.02, "#9c4b37")
        f.face(x, y + pitch / 2 + 0.01, 0, w, pitch - 0.02, (shade, shade, WOOD, "#f2b06e"))


def entrance(f):
    for x, w in ((-4.36, 1.28), (0, 2.16), (4.36, 1.28)):
        siding(f, x, w, FLOOR, LINTEL)
    siding(f, 0, 10, LINTEL, 8.4)
    for sign in (-1, 1):
        doorway(f.at(sign * 2.4, 0), lit=sign < 0)
    if f.detail:
        # Record only the colours and layout of the three unreadable notices.
        f.beam(-4.19, 6.17, 0.02, 0.61, 0.92, 0.057, "#e6bb6e")
        f.beam(-0.7, 5.71, 0.02, 0.74, 0.65, 0.057, "#b52d28")
        f.face(-0.69, 5.71, 0.1, 0.59, 0.49, "#f7efda")
        f.beam(0.7, 6.04, 0.02, 0.73, 1.31, 0.057, "#f1f1de")
        f.face(0.7, 6.04, 0.1, 0.68, 1.21, "#c1dae1")
        for sign in (-1, 1):
            f.face(sign * 4.83, 6.04, 0.28, 0.21, 3.52, "#942032")


def academy_hall(f):
    """The deck remains level with the upper landing of the garden walk."""
    f.box(0, 2, -4.3, 10.12, 4, 9.2, "#a78263")
    f.box(-0.26, 4.03, 0, 12.9, 0.19, 1.78, "#aa5230")
    f.face(0, 6.2, -8.6, 10, 4.4, WOOD)
    for sign in (-1, 1):
        wall = f.at(sign * 5, -4.3, -sign * pi / 2)
        siding(wall, 0, 8.6, 4, 8.4)
        for x in (-3.92, 0, 3.92):
            wall.beam(x, 6.08, 0, 0.22, 4.25, 0.11, RED)
    pitched_roof(f)
    gable(f)
    entrance(f)
