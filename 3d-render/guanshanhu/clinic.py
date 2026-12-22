"""Two-storey medical station at the fork southeast of the dining halls."""

from math import cos, pi, sin

from facade import BRICK, FRAME, GLASS, SKY, Frame

from .architecture import window

LIME = "#f5ead7"
STONE = "#817e79"
TEAL = "#257972"


def terrace(f):
    """White trellis over a brick podium, open over the west terrace."""
    f.box(0, 1.77, 0, 5.5, 3.54, 10.78, BRICK)
    f.box(0, 3.5, 0, 5.94, 0.33, 11.42, LIME)
    f.tile(0, 3.68, 0, 5.76, 11.3, "#b7967c")
    for i in range(7):
        z = (i - 3) * 1.77
        f.box(0, 8, z, 6.4, 0.26, 0.24, LIME)
        f.box(-2.54, 5.77, z, 0.25, 4.58, 0.25, LIME)
        if f.detail:
            f.box(-2.54, 7.79, z, 0.45, 0.2, 0.53, "#d7cbb8")
            f.box(-2.54, 3.79, z, 0.41, 0.25, 0.42, STONE)
            f.tile(0, 3.7, z, 5.74, 0.045, STONE)
    f.box(-2.54, 8.17, 0, 0.29, 0.22, 11.27, LIME)
    f.box(-2.54, 4.73, 0, 0.11, 0.1, 10.8, "#50656a")
    if not f.detail:
        return
    for i in range(5):
        f.box(i * 1.03 - 2.06, 8.19, 0, 0.13, 0.16, 11.64, LIME)
    for i in range(34):
        f.box(-2.55, 4.18, (i - 16.5) * 0.31, 0.062, 0.99, 0.067, FRAME)
    for side in (-1, 1):
        end = f.at(0, side * 5.36, 0 if side > 0 else pi)
        end.box(0, 4.73, 0, 5.36, 0.1, 0.11, "#50656a")
        for i in range(16):
            end.box((i - 7.5) * 0.33, 4.18, 0, 0.061, 1.03, 0.067, FRAME)
        window(end, 0, 1.99, 0.05, 3.64, 1.76, 4, deep=True)
    # Greenery at the ends leaves the centre of the open frame legible.
    for i in range(11):
        z = 4.51 * (-1 if i % 2 else 1) + 0.52 * sin(i * 1.65)
        x = -2.4 + (i * 0.79) % 4
        f.m.crown(*f.p(x, 8.36, z), 0.68, 0.56, "#668343", 7, i)
        for j in range(4):
            f.m.crown(
                *f.p(x - 0.31, 8.18 - j * 0.23, z + 0.45 * cos(j)),
                0.29 - j * 0.043,
                0.4,
                "#517142" if j % 2 else "#85a955",
                5,
                i,
            )


def entry(f):
    # A stylised teal wayfinding symbol, not a reconstruction of a named sign.
    f.box(0, 1.62, 0.17, 5.08, 3.24, 0.37, "#564e47")
    f.face(0, 1.78, 0.38, 4.46, 2.82, GLASS)
    f.box(0, 3.48, 1.04, 6.8, 0.34, 2.62, LIME)
    f.face(0, 3.51, 2.37, 6.82, 0.22, TEAL)
    for i in range(3):
        h = 0.48 - 0.13 * i
        f.box(0, h / 2, 1.04 + i * 0.46, 5.15, h, 1.99, "#b8afa3")
    for side in (-1, 1):
        f.box(2.88 * side, 1.68, 1.98, 0.29, 3.36, 0.29, LIME)
    if not f.detail:
        return
    for i in range(5):
        f.box((i - 2) * 1.1, 1.84, 0.43, 0.084, 2.76, 0.1, FRAME)
    for y in (0.55, 2.79, 3.17):
        f.face(0, y, 0.5, 4.48, 0.083, FRAME)
    for side in (-1, 1):
        f.box(side * 0.14, 1.62, 0.55, 0.06, 0.52, 0.12, "#edd9a9")
        f.box(side * 2.88, 0.43, 1.98, 0.4, 0.86, 0.4, STONE)
        f.m.cyl(*f.p(side * 1.21, 3.28, 1.4), 0.19, 0.08, "#ffe8b4", 12)
        f.box(side * 2.55, 0.81, 1.52, 0.065, 0.07, 2.7, "#45515c")
        for z in (0.54, 2.81):
            f.box(side * 2.55, 0.42, z, 0.079, 0.84, 0.08, "#45515c")
    f.box(0, 3.65, 2.32, 1.18, 1.15, 0.17, TEAL)
    for w, h in ((0.78, 0.23), (0.23, 0.78)):
        f.face(0, 3.66, 2.42, w, h, LIME)


def clinic(m, detail):
    f = Frame(m, detail, 205, 176, -0.43)
    f.tile(-2.8, 0.079, 0, 34.1, 13.4, "#afa598")
    f.tile(-2.8, 0.1, 8.73, 33.5, 5.16, "#d7ccb9")
    f.box(0, 4, 0, 26, 8, 11, BRICK)
    f.box(0, 0.43, 0, 26.1, 0.86, 11.13, STONE)
    f.box(0, 8.06, 0, 27, 0.4, 12.4, LIME)
    f.box(0, 8.33, 0, 25, 0.22, 10.7, "#bdbdb3")
    f.box(-10, 3.89, 0, 6.45, 7.78, 11.2, "#365e71")
    for side in (-1, 1):
        facade = f.at(0, side * 5.5, 0 if side > 0 else pi)
        for y in (2.27, 6.04):
            # Wrap the curtain wall around the corner, with a pale floor band.
            window(facade, -10 * side, y, 0.1, 6.32, 3.28, 5)
            facade.beam(-10 * side, y - 1.68, 0.1, 6.54, 0.18, 0.25, LIME)
            for i in range(3):
                if i == 0 and side > 0 and y < 3:
                    continue
                window(
                    facade,
                    (i * 6.52 - 3.51) * side,
                    y,
                    0,
                    5.83,
                    2.4,
                    5,
                    SKY if i % 2 else "#436c7a",
                    deep=detail,
                )
        facade.box(3 * side, 4.07, 0.1, 20, 0.28, 0.45, LIME)
        end = f.at(13 * side, 0, -side * pi / 2)
        for y in (2.27, 6.04):
            if side < 0:
                window(end, 0, y, 0.23, 10.8, 3.25, 9)
            else:
                for x in (-2.28, 2.28):
                    window(end, x, y, 0, 3.65, 2.4, 3, deep=detail)
        if detail:
            f.box(0, 8.51, side * 5.81, 26.76, 0.51, 0.24, "#d6cdbb")
            f.box(side * 13.23, 8.51, 0, 0.28, 0.51, 11.4, "#d6cdbb")
            m.cyl(*f.p(12.77, 3.94, side * 5.85), 0.115, 7.87, LIME, 9)
    entry(f.at(-3.51, 5.5))
    terrace(f.at(-15.8, 0))
    if detail:
        for i in range(-9, 8):
            f.tile(i * 1.8, 0.12, 8.8, 0.026, 4.99, "#af9d87")
        for j in range(4):
            f.tile(-2.8, 0.12, 6.85 + 1.27 * j, 33.48, 0.024, "#af9d87")
        for x in (-12, 5.8):
            f.box(x, 0.27, 7.7, 8.39, 0.46, 1.83, "#908370")
            f.tile(x, 0.52, 7.7, 8.18, 1.56, "#664b32")
            for i in range(11):
                u = x + 0.69 * (i - 5)
                m.crown(*f.p(u, 0.89, 7.7), 0.78, 1.08, "#587640" if i % 3 else "#74923e", 6, i)
                for j in range(6):
                    m.crown(
                        *f.p(u + 0.3 * cos(j), 1.31, 7.7 + 0.34 * sin(j)),
                        0.12,
                        0.16,
                        "#ffddb1" if i % 2 else "#f38160",
                        4,
                    )
