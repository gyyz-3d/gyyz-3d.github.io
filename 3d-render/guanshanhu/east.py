"""East extension after 吴昊俣 (qualiawu), collection 08, an inferred layout.

The site plan constrains the west return. Bay counts, the two entrances,
roof plant and five-level elevations illustrate the proposal, not a survey.
"""
from itertools import pairwise
from math import pi

from facade import FRAME, GLASS, SKY, Frame, contact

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
            # A few tilted transoms break the repeated reflection on the
            # court side. The top hinge stays behind the projecting lintel.
            if entry and (3 * i + level) % 5 == 1:
                a, b = x - w / 6 + 0.03, x + w / 6 - 0.03
                f.face(x, y + 0.79, 0.11, b - a, 0.53, "#213947")
                f.quad((a, y + 0.59, 0.39), (b, y + 0.59, 0.39),
                       (b, y + 1.06, 0.14), (a, y + 1.06, 0.14), "#8fc5cc")
                f.face(x, y + 0.59, 0.39, b - a, 0.07, FRAME)
            f.beam(x, y - 1.14, 0, w + 0.5, 0.16, 0.46, TRIM)
            f.shade(x, y - 1.23, 0.04, w + 0.4, 0.22)
    if not entry:
        return
    width = (3 if bays % 2 else 2) * pitch
    height = 3.92 * floors
    f.beam(0, height / 2, 0, width, height, 0.4, METAL)
    if not f.detail:
        f.face(0, height / 2, 0.45, width - 0.52, height - 0.42, SKY)
    for sign in (-1, 1):
        f.beam(sign * width / 2, height / 2, 0, 0.63, height + 0.84, 0.87, TRIM)
    f.box(0, 4.21, 2.31, width + 1.6, 0.45, 4.62, TRIM)
    if not f.detail:
        return
    # Divide the curtain wall into storeys. A darker band at the foot
    # of each pane reflects the trees and roof of the canopy below.
    f.face(0, 2.06, 0.45, width - 0.52, 3.7, GLASS)
    pitch = (width - 0.9) / 6
    for i in range(-3, 4):
        f.beam(i * pitch, height / 2 + 2, 0.4, 0.1, height - 4, 0.21, FRAME)
    # Recessed spandrels behind continuous mullions, clear of the doors.
    for level in range(1, floors):
        y = level * 3.92
        for i in range(6):
            reflection = ("#27485b", "#34586b", "#84b8c8", "#91c8d3")
            if i in (0, 5):
                reflection = ("#1b3849", "#234456", "#6596a2", "#72a6b7")
            f.face((i - 2.5) * pitch, y + 1.96, 0.45, pitch, 3.4, reflection)
        f.face(0, y + 1.96, 0.54, width - 0.64, 0.1, FRAME)
        f.beam(0, y, 0.48, width - 0.64, 0.62, 0.08, METAL)
        f.beam(0, y + 0.31, 0.52, width - 0.64, 0.09, 0.26, STONE)
        f.beam(0, y - 0.28, 0.5, width - 0.64, 0.06, 0.13, "#c18b55")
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
        f.box(sign * (width / 2 - 0.24), 0.79, 3.94, 0.62, 0.51, 0.62, METAL)
        f.beam(sign * 1.23, 2.06, 0.52, 2.42, 3.1, 0.22, FRAME)
        f.face(sign * 1.23, 2.06, 0.78, 2.22, 2.82, GLASS)
        f.face(sign * 1.23, 3.04, 0.8, 2.23, 0.07, FRAME)
        f.face(sign * 1.23, 1.62, 0.8, 2.23, 0.06, "#cc9a59")
        f.beam(sign * 0.27, 1.96, 0.78, 0.09, 0.84, 0.09, TRIM)
    for i in range(3):
        f.box(0, 0.32 - 0.07 * i, 2.51 + i * 0.21, width + 1, 0.46 - 0.14 * i, 5 + i * 0.42, STONE)
        f.tile(0, 0.56 - 0.14 * i, 4.95 + i * 0.42, width + 0.98, 0.11, TRIM)


def block(f, length, depth, brick, floors=5, *, wing=False, cut=0):
    height = 3.92 * floors + 0.45
    f.box(0, height / 2, 0, length, height, depth, brick, cap_bottom=False)
    f.box(0, height, 0, length + 0.85, 0.52, depth + 0.85, TRIM)
    f.tile(0, height + 0.31, 0, length - 0.45, depth - 0.45, "#78818b")
    # Leave a gap between the plant room, vents and taller north wall.
    plant = min(length * 0.26, length / 2 - 4)
    f.box(plant, height + 1.34, 0, 6.2, 2.16, 6.8, STONE)
    f.box(plant, height + 2.5, 0, 6.8, 0.25, 7.3, METAL)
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
            vent = f.at(plant, side * 3.4, 0 if side > 0 else pi)
            vent.face(0, height + 1.38, 0.04, 5.2, 1.42, METAL)
            for j in range(5):
                vent.beam(0, height + 0.8 + j * 0.28, 0.04, 5.2, 0.08, 0.14, FRAME)
            for i in range(2 if wing else 4):
                u = (-4.48 if wing else -length * 0.24) + 1.22 * i
                f.box(u, height + 0.63, side * 2.35, 1.04, 0.67, 2.48, STONE)
                f.tile(u, height + 0.99, side * 2.35, 0.82, 2.12, METAL)


def forecourt(f):
    # Follow the east edge of the seven-unit road in landscape.roads.
    # The road bends towards the block just south of the second entry.
    edge = ((634, 428.5), (632.2, 536.7), (644, 555.8), (644, 567.5))
    for (x, z), (u, v) in pairwise(edge):
        f.quad((x, 0.073, z), (u, 0.073, v), (671.5, 0.073, v), (671.5, 0.073, z), "#d7cdbb")
        if f.detail:
            f.quad((x, 0.09, z), (u, 0.09, v), (u + 0.26, 0.09, v),
                   (x + 0.26, 0.09, z), "#ad9d87")
    for z, start in ((472, 633), (535, 634.9)):
        f.tile((start + 651) / 2, 0.11, z, 651 - start, 12, "#e6d9bf")
        if f.detail:
            for dz in range(-5, 6):
                f.tile(640, 0.145, z + dz, 10, 0.05, "#bba48c")
            for x in range(635, 646, 2):
                f.tile(x, 0.145, z, 0.04, 12, "#bba48c")
            f.tile(644.7, 0.15, z, 0.22, 12, METAL)
            for i in range(48):
                f.tile(644.7, 0.16, z - 5.87 + 0.25 * i, 0.22, 0.052, FRAME)
    for z in (453, 462, 486, 496, 509, 519, 548, 558):
        x = {548: 645, 558: 648}.get(z, 640)
        tree = f.at(x, z)
        tree.tree(0, 0, 6.4 + z % 3, 0.1)
        if not f.detail:
            continue
        contact(tree, 0, 0, 3, 3, 0.09)
        tree.box(0, 0.28, 0, 3, 0.42, 3, STONE)
        tree.tile(0, 0.51, 0, 2.55, 2.55, "#778956")
        # Slatted seats face the courts, leaving both entrance axes clear.
        for dz in (-1.12, 1.12):
            tree.box(-1.82, 0.34, dz, 0.6, 0.46, 0.18, METAL)
        for i in range(3):
            tree.box(-2.05 + 0.22 * i, 0.6, 0, 0.18, 0.1, 2.86, "#a76940")
        tree.box(-3, 2.64, 0, 0.13, 5.14, 0.13, METAL)
        tree.box(-3.45, 5.14, 0, 1.05, 0.15, 0.18, METAL)
        tree.box(-3.9, 5.02, 0, 0.62, 0.16, 0.39, TRIM)

    if f.detail:
        for z, count in ((455, 12), (488, 11), (517, 13), (548, 5)):
            contact(f, 649, z, 1.8, count, 0.09)
            f.box(649, 0.25, z, 1.8, 0.36, count, STONE)
            f.tile(649, 0.45, z, 1.5, count - 0.3, "#5b6540")
            for i in range(count):
                color = ("#629056", "#799845", "#608346")[i % 3]
                f.m.crown(649, 0.77, z + i + 0.5 - count / 2, 0.77, 0.96, color)


def build(mesh, detail):
    # Local +z points toward the track on both main elevations.
    block(Frame(mesh, detail, 660, 465, pi / 2), 66, 18, "#bb7051", cut=14)
    block(Frame(mesh, detail, 645, 439, 0), 12, 14, "#bb7051", 4, wing=True)
    block(Frame(mesh, detail, 660, 535, pi / 2), 56, 18, "#ac5946")
    forecourt(Frame(mesh, detail, 0, 0, 0))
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
