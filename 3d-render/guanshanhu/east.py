"""East extension after 吴昊俣 (qualiawu), collection 08, an inferred layout.

The site plan constrains the west return. Bay counts, the two entrances,
roof plant and five-level elevations illustrate the proposal, not a survey.
"""
from math import pi

from facade import FRAME, GLASS, SKY, Frame
from .landscape import BASKETBALL_BOUNDS, EAST_TRACK

STONE, TRIM, METAL = "#d8cabb", "#f7ead3", "#465669"


def elevation(f, length, floors, *, entry=False):
    bays = round(length / 4.35)
    pitch = length / bays
    for level in range(floors):
        y = 2.42 + level * 3.92
        if not f.detail:
            f.face(0, y, 0.06, length - 1.5, 1.9, GLASS)
            continue
        f.beam(0, y + 1.38, 0, length, 0.18, 0.29, TRIM)
        f.shade(0, y + 1.27, 0.024, length - 0.3, 0.27)
        for i in range(bays):
            x = (i + 0.5) * pitch - length / 2
            if entry and abs(x) < pitch * 1.5 - 0.01:
                continue
            glass = SKY if (i + level) % 4 == 0 else GLASS
            w = pitch * 0.78
            f.face(x, y, 0.04, w + 0.34, 2.52, "#653f39")
            f.face(x, y, 0.08, w, 2.18, glass)
            for sign in (-1, 1):
                f.beam(x + sign * (w / 2 + 0.08), y, 0, 0.16, 2.32, 0.26, STONE)
                f.face(x + sign * w / 6, y, 0.13, 0.068, 2.2, FRAME)
            f.face(x, y + 0.48, 0.14, w, 0.08, FRAME)
            f.beam(x, y - 1.14, 0, w + 0.5, 0.16, 0.46, TRIM)
            f.shade(x, y - 1.23, 0.04, w + 0.4, 0.22)
    if not entry:
        return
    width = (3 if bays % 2 else 2) * pitch
    height = 3.92 * floors
    f.beam(0, height / 2, 0, width, height, 0.4, METAL)
    f.face(0, height / 2, 0.45, width - 0.52, height - 0.42, SKY)
    for sign in (-1, 1):
        f.beam(sign * width / 2, height / 2, 0, 0.63, height + 0.84, 0.87, TRIM)
    f.box(0, 4.21, 2.31, width + 1.6, 0.45, 4.62, TRIM)
    if not f.detail:
        return
    for i in range(-3, 4):
        f.beam(i * (width - 0.9) / 6, height / 2 + 2, 0.45, 0.1, height - 4, 0.16, FRAME)
    # Recessed spandrels behind continuous mullions, clear of the doors.
    for level in range(1, floors):
        y = level * 3.92
        f.face(0, y + 1.96, 0.54, width - 0.64, 0.1, FRAME)
        f.beam(0, y, 0.48, width - 0.64, 0.62, 0.08, METAL)
        f.beam(0, y + 0.31, 0.52, width - 0.64, 0.09, 0.26, STONE)
    for i in range(-2, 3):
        f.box(i * (width - 1) / 5, 3.79, 2.58, 0.12, 0.14, 3.96, FRAME)
    f.box(0, 4.22, 4.63, width + 1.64, 0.19, 0.12, "#a96d39")
    for sign in (-1, 1):
        # Anchor the side fins to the glass above the canopy.
        for i in (0.52, 0.96):
            f.beam(sign * (width / 2 - i), height / 2 + 2.26, 0.44,
                   0.12, height - 4.34, 0.7, TRIM)
    f.box(0, 3.92, 2.33, width + 1.52, 0.14, 4.57, METAL)
    for sign in (-1, 1):
        f.box(sign * (width / 2 - 0.24), 2.04, 3.94, 0.44, 3.9, 0.44, TRIM)
        f.beam(sign * 1.23, 2.06, 0.52, 2.42, 3.1, 0.22, FRAME)
        f.face(sign * 1.23, 2.06, 0.78, 2.22, 2.82, GLASS)
        f.face(sign * 0.27, 1.96, 0.82, 0.09, 0.84, TRIM)
    for i in range(3):
        f.box(0, 0.32 - 0.07 * i, 2.51 + i * 0.21, width + 1, 0.46 - 0.14 * i, 5 + i * 0.42, STONE)


def block(f, length, depth, brick, floors=5, *, wing=False, cut=0):
    height = 3.92 * floors + 0.45
    f.box(0, height / 2, 0, length, height, depth, brick, cap_bottom=False)
    f.box(0, height, 0, length + 0.85, 0.52, depth + 0.85, TRIM)
    f.tile(0, height + 0.31, 0, length - 0.45, depth - 0.45, "#78818b")
    f.box(length * 0.26, height + 1.34, 0, 6.2, 2.16, 6.8, STONE)
    f.box(length * 0.26, height + 2.5, 0, 6.8, 0.25, 7.3, METAL)
    for side in (-1, 1):
        long = f.at(0, side * depth / 2, 0 if side > 0 else pi)
        short = f.at(side * length / 2, 0, -side * pi / 2)
        # Do not glaze the seam between the west return and the north block.
        if wing or side < 0:
            elevation(long, length, floors)
        else:
            elevation(long.at(cut / 2, 0), length - cut, floors, entry=True)
        if not wing or side < 0:
            elevation(short, depth, floors)
        if f.detail:
            for face, span in ((long, length), (short, depth)):
                face.box(0, height + 0.57, -0.12, span, 0.66, 0.28, STONE)
                face.box(0, height + 0.94, -0.12, span + 0.12, 0.1, 0.42, TRIM)
                face.beam(0, 0.38, 0, span, 0.6, 0.11, "#957366")
            # Screen the equipment at both long edges of the roof plant.
            vent = f.at(length * 0.26, side * 3.4, 0 if side > 0 else pi)
            vent.face(0, height + 1.38, 0.04, 5.2, 1.42, METAL)
            for j in range(5):
                vent.beam(0, height + 0.8 + j * 0.28, 0.04, 5.2, 0.08, 0.14, FRAME)
            for i in range(4):
                u = -length * 0.24 + 1.22 * i
                f.box(u, height + 0.63, side * 2.35, 1.04, 0.67, 2.48, STONE)
                f.tile(u, height + 0.99, side * 2.35, 0.82, 2.12, METAL)


def build(mesh, detail):
    # Local +z points toward the track on both main elevations.
    block(Frame(mesh, detail, 660, 465, pi / 2), 66, 18, "#bb7051", cut=14)
    block(Frame(mesh, detail, 645, 439, 0), 12, 14, "#bb7051", 4, wing=True)
    block(Frame(mesh, detail, 660, 535, pi / 2), 56, 18, "#ac5946")
    f = Frame(mesh, detail, 0, 0, 0)
    f.tile(653, 0.073, 498, 37, 139, "#d7cdbb")
    for z in (472, 535):
        f.tile(642, 0.11, z, 19, 12, "#e6d9bf")
        if detail:
            for dz in range(-5, 6):
                f.tile(643, 0.145, z + dz, 14, 0.05, "#bba48c")
    for z in (453, 462, 486, 496, 509, 519, 548, 558):
        f.tree(640, z, 6.4 + z % 3, 0.1)
        if detail:
            f.box(640, 0.28, z, 3, 0.42, 3, STONE)
            f.tile(640, 0.51, z, 2.55, 2.55, "#778956")
            # Slatted seats face the courts, leaving both entrance axes clear.
            for dz in (-1.12, 1.12):
                f.box(638.18, 0.34, z + dz, 0.6, 0.46, 0.18, METAL)
            for i in range(3):
                f.box(637.95 + 0.22 * i, 0.6, z, 0.18, 0.1, 2.86, "#a76940")
            f.box(637, 2.64, z, 0.13, 5.14, 0.13, METAL)
            f.box(636.55, 5.14, z, 1.05, 0.15, 0.18, METAL)
            f.box(636.1, 5.02, z, 0.62, 0.16, 0.39, TRIM)
    if detail:
        # Mesh on the eastern rim leaves the stair head and the sightline open.
        _, north, right, south = BASKETBALL_BOUNDS
        rim = Frame(mesh, detail, *EAST_TRACK).at(right + 0.2, (south + north) / 2, pi / 2)
        span = south - north + 0.4
        bays = round(span / 5)
        for i in range(bays + 1):
            rim.box(span * (i / bays - 0.5), 2.47, 0, 0.1, 2.46, 0.1, "#366361")
        for i in range(10):
            rim.face(0, 1.34 + i * 0.26, 0, span, 0.04 if i < 9 else 0.12, "#45746a")
        for i in range(1, bays * 20):
            if i % 20:
                rim.face(span * (i / (bays * 20) - 0.5), 2.48, 0.03, 0.022, 2.35, "#517f78")
