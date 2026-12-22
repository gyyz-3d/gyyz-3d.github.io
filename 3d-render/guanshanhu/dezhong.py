"""Dezhong's east end from the red bridge. Local +x runs north along the wall."""

from math import pi

from .building_names import court_name

PEACH = "#ffc59d"
CLAY = "#feba91"
CREAM = "#fff6db"
SILVER = "#f5fcff"
FRAME = "#e4f0ee"
RECESS = "#503e36"
# In the photograph the two roof rails step down over the paired ribbon windows.
TOWER, MIDDLE, RETURN = 5.05, 3.4, 4.86


def railing(f, length, base):
    height = 0.66
    count = round(length / (0.155 if f.detail else 0.42))
    for h, w in ((0.025, 0.045), (height, 0.072)):
        f.face(0, base + h, 0, length, w, SILVER)
    for j in range(count + 1):
        x = length * (j / count - 0.5)
        post = j % 10 == 0 or j == count
        f.face(x, base + height / 2, 0, 0.071 if post else 0.034, height, SILVER if post else "#cbdce5")


def stair_window(f, y):
    # The lower lights reflect turquoise, with the stair flight visible behind.
    f.face(0, y, 0.022, 1.42, 2.13, RECESS)
    f.face(0, y - 0.03, 0.045, 1.34, 2.04, ("#34dcef", "#81fcfd", "#308aa1", "#327384"))
    f.face(0, y + 1.14, 0.16, 1.54, 0.19, CREAM)
    if f.detail:
        f.tile(0, y + 1.045, 0.08, 1.54, 0.16, "#c89a76")
        f.tile(0, y + 1.235, 0.08, 1.54, 0.16, CREAM)
        f.face(0, y + 0.56, 0.061, 1.33, 0.86, "#42768c")
        f.tri(
            (-0.665, y - 0.53, 0.065), (-0.665, y - 1.05, 0.065), (0.1, y - 1.05, 0.065), "#226582"
        )
        if y > 9:
            for j in (-4, -3, -2, -1, 1, 2, 3, 4):
                f.face(0.141 * j, y + 0.55, 0.079, 0.025, 0.87, "#729baa")
        f.face(0, y + 0.985, 0.091, 1.34, 0.16, "#254058")
        f.beam(0, y - 1.075, 0, 1.56, 0.093, 0.25, FRAME)
        f.shade(0, y - 1.13, 0.022, 1.56, 0.15, "#cc9470")
        for s in (-1, 1):
            f.face(s * 0.688, y, 0.106, 0.058, 2.08, FRAME)
    f.face(0, y, 0.104, 0.065, 2.1, SILVER)
    f.face(0, y + 0.12, 0.115, 1.36, 0.058, FRAME)


def ribbon(f, x, y, opening):
    # Each of the two separate openings has four lights and a dark open sash.
    f.face(x, y, 0.025, 2.57, 1.12, RECESS)
    f.face(x, y - 0.055, 0.044, 2.43, 0.945, ("#3b94a7", "#58a4b9", "#316988", "#1d5364"))
    u = x + (opening - 1.5) * 0.61
    f.face(u, y - 0.04, 0.059, 0.61, 0.97, ("#162433", "#192633", "#736658", "#615547"))
    for j in range(-2, 3):
        f.face(x + j * 0.61, y - 0.04, 0.08, 0.058, 1, FRAME)
    f.face(x, y - 0.554, 0.1, 2.58, 0.064, SILVER)
    if f.detail:
        f.tile(x, y - 0.52, 0.15, 2.62, 0.23, CREAM)
        f.face(x, y - 0.58, 0.265, 2.62, 0.12, SILVER)
        f.tile(x, y - 0.64, 0.133, 2.62, 0.265, "#c18e6c")
        for s in (-1, 1):
            edge = x + s * 1.31
            f.quad(
                (edge, y - 0.64, 0), (edge, y - 0.64, 0.265),
                (edge, y - 0.52, 0.265), (edge, y - 0.52, 0), CREAM,
            )
        f.shade(x, y - 0.64, 0.024, 2.62, 0.15, "#bf8163")
    if f.detail and y > 9:
        f.face(x, y + 0.434, 0.094, 2.49, 0.088, "#403d38")
        f.face(x + 0.11, y - 0.03, 0.109, 0.065, 0.97, "#c1cec9")
        f.face(x - 0.85, y - 0.08, 0.066, 0.12, 0.85, ("#418b94", "#56a8b8", "#477992", "#396580"))
        if opening == 2:
            f.face(u, y - 0.21, 0.096, 0.52, 0.114, "#b4c6c2")


def downpipe(f, x, z, top):
    f.face(x + 0.075, top / 2, z + 0.025, 0.15, top, "#b97859")
    if f.detail:
        f.m.cyl(*f.p(x, top / 2, z + 0.09), 0.071, top, CREAM, 6)
        for y in (3.9, 7.6, 11.3, 15, top - 0.17):
            f.face(x, y, z + 0.168, 0.176, 0.066, "#d1bea5")
    else:
        f.face(x, top / 2, z + 0.09, 0.13, top, CREAM)


def elevation(f):
    """Replace the standard flat stair roof and cornice with three stepped bays."""
    # Keep the inside edge of the stair in line with the adjacent classroom.
    for x, w, z, top in ((-3.65, 5.8, TOWER, 20.3), (2.9, 7.3, MIDDLE, 19.89)):
        f.box(x, top / 2, (z - 4.215) / 2, w, top, z + 4.215, PEACH if z == TOWER else CLAY)
        f.tile(x, top + 0.013, (z - 4.215) / 2, w - 0.26, z + 3.95, "#b5a899")
        railing(f.at(x, z - 0.09), w, top)
    # The railing turns on a narrow roof ledge before meeting the taller parapet.
    f.box(8.68, 19.89 / 2, (RETURN + 2.76) / 2, 4.26, 19.89, RETURN - 2.76, CLAY)
    f.box(8.88, 20.225, (RETURN + 2.76) / 2, 3.86, 0.67, RETURN - 2.76, CLAY, cap_bottom=False)
    railing(f.at(6.55, (MIDDLE + RETURN) / 2 - 0.09, pi / 2), RETURN - MIDDLE, 19.89)
    railing(f.at(6.75, RETURN - 0.09), 0.4, 19.89)
    railing(f.at(-0.84, (TOWER + MIDDLE) / 2 - 0.09, pi / 2), TOWER - MIDDLE, 20.3)
    # Vertical break in sunlight beside the tower, narrow at the eaves.
    f.quad(
        (-0.75, 19.15, MIDDLE + 0.014), (-0.06, 16.8, MIDDLE + 0.014),
        (-0.06, 0.12, MIDDLE + 0.014), (-0.75, 0.12, MIDDLE + 0.014),
        ("#965538", "#b3724e", "#96553e", "#793f32"),
    )

    court_name(f.at(-1.9, TOWER, lift=0.68), 0)
    downpipe(f, -5.8, TOWER, 20.3)
    if f.detail:
        # Shallow rectangular reveal above the first visible stair window.
        f.face(-3.35, 17.96, TOWER + 0.019, 0.033, 4.61, "#bb8864")
        f.face(-3.94, 15.66, TOWER + 0.019, 1.21, 0.038, "#a16e50")
    for i in range(4):
        stair_window(f.at(-3.7, TOWER), 13.78 - i * 3.82)
    middle = f.at(0, MIDDLE)
    for i in range(5):
        y = 17.62 - i * 3.66
        ribbon(middle, 1.08, y, 2)
        ribbon(middle, 4.09, y, 1)

    # Projecting north return with a rainwater pipe and a hood over the wide windows.
    downpipe(f, 6.86, RETURN, 18.61)
    f.beam(6.97, 18.62, RETURN, 0.84, 0.15, 0.17, CREAM)
    middle.beam(5.94, 18.62, 0, 1.22, 0.12, 0.1, CREAM)
    corner = f.at(6.55, MIDDLE, pi / 2)
    corner.beam((RETURN - MIDDLE) / 2, 18.62, 0, RETURN - MIDDLE, 0.12, 0.1, CREAM)
    for i in range(5):
        y = 17.06 - i * 3.66
        f.face(9.14, y, RETURN + 0.027, 3.23, 2.1, ("#467e87", "#62aab3", "#34677b", "#235065"))
        f.face(9.14, y + 0.44, RETURN + 0.06, 3.23, 0.065, FRAME)
        for x in (8.6, 9.68):
            f.face(x, y, RETURN + 0.076, 0.067, 2.1, FRAME)
        f.face(9.14, y - 1.06, RETURN + 0.1, 3.35, 0.12, CREAM)
        f.shade(9.03, y + 1.05, RETURN + 0.098, 3.23, 0.24, "#30465a")
        f.beam(8.93, y + 1.14, RETURN, 3.76, 0.185, 0.31, CREAM)
