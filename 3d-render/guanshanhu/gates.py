"""Illustrative secondary gates. Local +z faces the street.

Only the approaches are located on the site plan. Keep the existing opening
and guardhouse footprint in both LODs, without inventing any inscriptions.
"""

from math import pi

from facade import GLASS, SKY, Frame

from .landscape import grade

LOCATIONS = {
    "east-sport": (500, 586, 0.05),
    "services": (54, 44, pi / 2),
    "sport": (50, 475, pi / 2),
}

BRICK = "#bd7053"
TRIM = "#e8ddc9"
STONE = "#696866"
EAVE = "#485563"


def guardhouse(f):
    f.box(0, 1.46, 0, 4.2, 2.92, 4.7, BRICK)
    f.box(0, 1.97, 0, 4.24, 1.42, 4.74, "#41637a")
    f.box(0, 3.07, 0, 5.4, 0.42, 5.6, EAVE)
    if not f.detail:
        return
    f.box(0, 0.26, 0, 4.38, 0.52, 4.87, STONE)
    f.box(0, 1.21, 0, 4.41, 0.13, 4.93, TRIM)
    f.box(0, 2.88, 0, 5.46, 0.1, 5.66, TRIM)
    f.box(0, 3.29, 0, 5.21, 0.06, 5.41, "#68798a")
    for i in range(4):
        side = f.at(0, 0, i * pi / 2)
        w, d = (4.24, 2.37) if i % 2 == 0 else (4.74, 2.12)
        for j in (-1, 0, 1):
            side.face(j * w / 3, 1.97, d + 0.018, w / 3, 1.42, SKY if j else GLASS)
        for j in range(4):
            side.beam((j / 3 - 0.5) * (w - 0.09), 1.97, d, 0.095, 1.42, 0.055, TRIM)
        side.face(0, 2.36, d + 0.045, w, 0.065, TRIM)
        side.shade(0, 2.68, d + 0.03, w, 0.15, "#354c61")
    # Door faces the campus. Leave the roadside glazing uninterrupted.
    back = f.at(0, -2.5, pi)
    back.box(0, 1.28, 0, 1.26, 2.55, 0.14, TRIM)
    back.face(0, 1.28, 0.09, 1.1, 2.38, EAVE)
    back.face(0, 1.59, 0.12, 0.97, 1.59, GLASS)
    back.box(0.38, 1.16, 0.15, 0.05, 0.32, 0.07, TRIM)


def build(m, zone, detail):
    x, z, yaw = LOCATIONS[zone]
    f = Frame(m, detail, x, z, yaw, lift=grade(x, z))
    guardhouse(f.at(9, 0))
    for side in (-1, 1):
        pier = f.at(6 * side, 0)
        pier.box(0, 2.82, 0, 1.39, 5.49, 1.39, BRICK)
        pier.box(0, 0.48, 0, 1.57, 0.96, 1.57, STONE)
        if detail:
            pier.box(0, 0.99, 0, 1.64, 0.12, 1.64, TRIM)
            pier.box(0, 5.1, 0, 1.68, 0.28, 1.68, TRIM)
            for j in range(1, 10):
                pier.box(0, 1.05 + j * 0.39, 0, 1.42, 0.024, 1.42, "#985441")
            for j in range(3):
                m.cyl(*f.p((0.9 + j * 1.75) * side, 5.21, 0), 0.21, 0.08, "#fff1ba", 10)
    f.box(0, 5.98, 0, 13.86, 1.49, 1.87, BRICK)
    f.box(0, 6.79, 0, 14.41, 0.21, 2.16, TRIM)
    if not detail:
        return
    f.box(0, 6.94, 0, 14.65, 0.11, 2.33, EAVE)
    f.box(0, 5.32, 0, 14, 0.14, 2.06, TRIM)
    for face in (f, f.at(0, 0, pi)):
        face.shade(0, 6.68, 0.955, 13.78, 0.18, "#954f40")
        for j in range(-6, 7):
            face.face(j, 5.95, 0.97, 0.026, 1.12, "#a15d4a")
        for side in (-1, 1):
            face.beam(6 * side, 5.99, 0.94, 0.94, 1.17, 0.08, "#a65b46")
            face.beam(6 * side, 5.99, 1.02, 0.72, 0.95, 0.08, BRICK)

    # The road is seven units wide. Short islands and edge lines leave the
    # full drive open and end before the crossing or the street junction.
    for side in (-1, 1):
        f.tile(3.19 * side, 0.09, 0, 0.12, 7.5, "#f7e5b7")
        f.box(4.35 * side, 0.11, 0, 1.46, 0.19, 5.8, "#c2b7a5")
        f.box(4.35 * side, 0.22, 0, 1.25, 0.06, 5.54, "#776149")
        for i in range(-3, 4):
            m.crown(*f.p(4.35 * side, 0.51, i * 0.75), 0.55, 0.74, ("#597744", "#76934d")[i % 2], 6)
    if zone != "services":
        for i in range(-3, 4):
            f.tile(i * 0.85, 0.082, -5.15, 0.42, 1.86, "#fff2d8")
