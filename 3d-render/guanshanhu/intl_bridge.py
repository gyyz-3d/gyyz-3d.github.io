"""The brick sign is the south parapet of a walk between two second-floor openings."""

from math import cos, pi, sin

from .intl_lane import BRICK, LEVEL, STONE, TRIM

# The halls and the span use the same yaw. Work in the frame of the drive.
YAW = 0.06
ENTRY = (590, 378)
WALK_Z = -0.18
OPENING = 2.26
LINTEL = LEVEL + 2.42
DECK_BOTTOM = 3.34
BACK, FRONT = -1.63, 1.27


def portal_end(f, width, depth, height, side, masonry):
    """Leave a real opening in the end wall, backed by a short shaded vestibule."""
    a, b = width / 2, depth / 2
    for s in (-1, 1):
        f.face(0, height / 2, s * b, width, height, masonry)
    f.tile(0, height, 0, width, depth, masonry)
    f.at(-side * a, 0, side * pi / 2).face(0, height / 2, 0, depth, height, masonry)
    end = f.at(side * a, 0, -side * pi / 2)
    dx, dz = end.x - ENTRY[0], end.z - ENTRY[1]
    station = dx * cos(YAW) + dz * sin(YAW)
    center = side * (dz * cos(YAW) - dx * sin(YAW) - WALK_Z)
    half = OPENING / 2
    for left, right in ((-b, center - half), (center + half, b)):
        end.face((left + right) / 2, height / 2, 0, right - left, height, masonry)
    mouth = end.at(center, 0)
    mouth.face(0, LEVEL / 2, 0, OPENING, LEVEL, masonry)
    mouth.face(0, (height + LINTEL) / 2, 0, OPENING, height - LINTEL, masonry)
    mouth.tile(0, LEVEL, -1.08, OPENING, 2.16, STONE)
    mouth.face(0, (LEVEL + LINTEL) / 2, -2.16, OPENING, LINTEL - LEVEL, "#25343b")
    mouth.tile(0, LINTEL, -1.08, OPENING, 2.16, "#644838")
    for s in (-1, 1):
        mouth.at(s * half, -1.08, pi / 2).face(0, (LEVEL + LINTEL) / 2, 0, 2.16, LINTEL - LEVEL, "#754c40")
        if f.detail:
            mouth.face(s * (half + 0.065), (LEVEL + LINTEL) / 2, 0.082, 0.13, LINTEL - LEVEL, TRIM)
            mouth.face(s * 0.52, LEVEL + 1.58, -2.14, 0.91, 1.26, "#3b5961")
            mouth.face(s * 0.12, LEVEL + 1.12, -2.10, 0.04, 0.53, TRIM)
    if f.detail:
        mouth.face(0, LEVEL + 1.13, -2.12, 0.045, 2.26, "#899791")
        mouth.beam(0, LINTEL + 0.12, 0, OPENING + 0.31, 0.24, 0.51, TRIM)
    return station


def deck(f, west, east):
    """Open sky above a clear walking strip, low rail to the north."""
    x = (west + east) / 2
    width = east - west
    mid = (BACK + FRONT) / 2
    # Recess the slab behind a single masonry face so the light soffit
    # cannot shimmer through the brickwork behind the English lettering.
    f.box(x, (DECK_BOTTOM + LEVEL) / 2, mid - 0.045, width, LEVEL - DECK_BOTTOM, FRONT - BACK - 0.09, TRIM)
    f.tile(x, LEVEL + 0.008, mid, width, FRONT - BACK - 0.34, "#c7b49c")
    f.box(x, 4.30, 1.14, width, 1.7, 0.26, "#b66a50")
    f.box(x, 5.21, 1.14, width, 0.12, 0.34, "#a46958")
    f.box(x, 4.12, BACK + 0.1, width, 0.76, 0.2, BRICK)
    f.box(x, 4.88, BACK + 0.1, width, 0.08, 0.09, "#6d7374")
    posts = 28 if f.detail else 9
    for i in range(posts):
        f.face(west + (i + 0.5) * width / posts, 4.68, BACK + 0.1, 0.048, 0.39, "#73787c")
    if f.detail:
        f.tile(x, 4.51, BACK + 0.1, width, 0.23, TRIM)
        # Recessed soffit lights run over the drive, behind the inscription.
        for i in range(-3, 4):
            u = x + i * width / 8
            f.tile(u, DECK_BOTTOM - 0.022, mid, 0.54, 1.48, "#636868")
            f.tile(u, DECK_BOTTOM - 0.046, mid, 0.38, 1.31, "#fff0c9")
        for side in (-1, 1):
            f.box(x, DECK_BOTTOM - 0.045, mid + side * 0.98, width, 0.10, 0.18, STONE)
        for i in range(1, 17):
            f.tile(west + i * width / 17, LEVEL + 0.02, mid, 0.023, FRONT - BACK - 0.48, "#a39886")
    return x, width
