"""Dining-hall walk along the raised northern edge of the main track."""

from math import cos, pi, sin, tau

from facade import Frame
from mesh import ring

from . import mofan
from .landscape import grade, patch

STONE = "#dbceaf"
CLAY = "#a7583d"
METAL = "#58605e"


def relief(m, x, y, scene):
    """Low-relief silhouettes of pupils and school buildings. The six
    compositions suggest the periods without assigning dates or inscriptions.
    Local +u faces right when looking from the dining halls.
    """

    def cast(points, depth, color, sides=True):
        def contour(d):
            return [(x - u, y + v, 179.92 - d) for u, v in points]

        face = contour(depth)
        if sides:
            m.band(contour(-0.03), face, "#82402f")
        for i in range(2, len(face)):
            m.tri(face[0], face[i - 1], face[i], color)

    def slab(u, v, w, h, d, color, sides=True):
        cast([(u, v), (u + w, v), (u + w, v + h), (u, v + h)], d, color, sides)

    # Vary the outline from eaves to taller classroom wings.
    for j in range(3):
        u = j * 2.15 - 5.75 + (5.28 if scene % 2 else 0)
        h = 1.08 + 0.16 * (scene // 2) + (0.37 if j == 1 else 0)
        slab(u, 0.27, 2.08, h, 0.066, "#ba6945")
        if scene < 3:
            cast(
                [
                    (u - 0.14, h + 0.27),
                    (u + 0.29, h + 0.52),
                    (u + 1.81, h + 0.52),
                    (u + 2.2, h + 0.27),
                ],
                0.093,
                "#d18b59",
            )
        else:
            slab(u - 0.07, h + 0.27, 2.22, 0.11, 0.093, "#d18b59")
        for i in range(4):
            for row in range(2):
                slab(
                    u + 0.16 + i * 0.47,
                    0.38 + row * h / 2,
                    0.32,
                    h * 0.33,
                    0.078,
                    "#88412b",
                    False,
                )
    for j in range(5):
        u = j * 0.91 + (-5.3 if scene % 2 else 1.6)
        h = 1.19 + 0.37 * sin(j * 3.7 + scene) ** 2
        tone = ("#da8d5b", "#cb774b", "#b66240")[(j + scene) % 3]
        cast(
            [(u + 0.17 * cos(i * pi / 3), h + 0.26 + 0.2 * sin(i * pi / 3)) for i in range(6)],
            0.146,
            tone,
        )
        cast(
            [
                (u - 0.22, 0.16),
                (u - 0.31, h - 0.09),
                (u, h + 0.1),
                (u + 0.29, h - 0.05),
                (u + 0.25, 0.18),
            ],
            0.12,
            tone,
        )
        # Folded arms and an open book.
        cast(
            [
                (u - 0.28, h - 0.17),
                (u - 0.22, h - 0.58),
                (u + 0.12, h - 0.66),
                (u + 0.16, h - 0.51),
            ],
            0.155,
            "#e19c66",
        )
        cast(
            [
                (u + 0.09, h - 0.55),
                (u + 0.38, h - 0.45),
                (u + 0.41, h - 0.19),
                (u + 0.05, h - 0.27),
            ],
            0.18,
            "#e19c66",
            False,
        )


def street_tree(m, x, y, z, j, detail, *, lift=0):
    """Whitewashed trunks and high crowns leave a clear view of the relief."""
    tone = ("#548052", "#95a344", "#799536", "#738849", "#66914f")[j % 5]
    h = 10.13 + 1.35 * sin(x + z)
    m.crown(x, y + h * 0.80 + lift, z, 4.57, 6.52, tone, 5 if detail else 4, x)
    bark = "#654934"
    if not detail:
        for u, v in ((0.18, 0), (0, 0.18)):
            m.tri((x + u, y, z + v), (x - u, y, z - v), (x, y + 6.3 + lift, z), bark)
        return
    foot = ring(x, y, z, 0.25, 5)
    mid = ring(x, y + 1.34, z, 0.20, 5)
    bend = 0.23 * sin(z + x)
    fork_y = y + 3.55 + 0.53 * sin(j * 7.7) + lift
    fork = ring(x + bend, fork_y, z + bend, 0.16, 5)
    m.band(foot, mid, "#eee7d5")
    m.band(mid, fork, bark)
    # Stagger the smaller crowns above the whitewashed trunks. Keep the
    # street-side approach to the soffit clear.
    if x >= 69:
        for k in (-1, 1):
            m.crown(x + k * 2.53, y + h * 0.74 + 0.67 * k, z + 1.21 * sin(x + k),
                    2.61, 4.8, ("#8da14a", "#54783e", "#799536")[(j + k) % 3], 5, x + k)
    # Fork across the footpath. Each branch finishes inside its own low crown.
    for side in (-1, 1):
        a = pi / 2 + 0.86 * cos(x + side) + (pi if side < 0 else 0)
        u, v = x + 2.31 * cos(a), z + 2.31 * sin(a)
        b = y + 6.63 + 0.7 * sin(a + x) + lift
        m.band(ring(x + bend, fork_y - 0.13, z + bend, 0.17, 3), ring(u, b, v, 0.065, 3), bark)
        m.crown(u, b + 0.28, v, 2.79, 4.13, tone if side == 1 else "#547d43", 3, a)


def gate_furniture(m, ground):
    """Paired lamps by the street and the stack of traffic signs inside."""
    x, z = 54.32, 167.04
    metal = "#413d37"
    m.cyl(x, ground + 2.35, z, 0.056, 4.6, metal, 5)
    m.cyl(x, ground + 0.41, z, 0.17, 0.67, "#959792", 6)
    for sign in (-1, 1):
        tip = z + sign * 0.63
        m.band(ring(x, ground + 4.00, z, 0.049, 4), ring(x, ground + 4.37, tip, 0.043, 4), metal)
        m.band(ring(x, ground + 4.37, tip, 0.052, 4), ring(x, ground + 4.58, tip, 0.068, 4), metal)
        m.crown(x, ground + 4.77, tip, 0.158, 0.48, "#fff2d4", 6)

    # A separate signpost on the raised pavement, clear of the gate leaf.
    f = Frame(m, True, 66.9, 175.94, pi / 2)
    y = grade(f.x, f.z)
    m.cyl(f.x, y + 1.87, f.z, 0.047, 3.66, "#767a76", 6)
    f.box(0, y + 2.91, 0.075, 0.75, 0.75, 0.065, "#f3f2de")
    f.face(0, y + 2.91, 0.12, 0.68, 0.68, "#185197")
    for u, v, w, h in (
        (-0.12, -0.01, 0.087, 0.5),
        (0, 0.2, 0.27, 0.08),
        (0.13, 0.085, 0.083, 0.25),
        (0, -0.028, 0.27, 0.08),
    ):
        f.face(u, y + 2.91 + v, 0.134, w, h, "#fffdef")
    for scale, depth, color in ((0.377, 0.08, "#c04637"), (0.31, 0.10, "#215b9f")):
        pts = [
            (scale * cos(i * tau / 14), y + 2.09 + scale * sin(i * tau / 14), depth) for i in range(14)
        ]
        for i in range(2, len(pts)):
            f.tri(pts[0], pts[i - 1], pts[i], color)
    for s in (-1, 1):
        f.quad(
            *[
                (a, y + 2.09 + b * s, 0.122)
                for a, b in ((-0.25, -0.19), (-0.19, -0.25), (0.25, 0.19), (0.19, 0.25))
            ],
            "#c04637",
        )


def gate_walk(m, detail):
    """The view from Jinyang South Road into the existing tree-lined lane."""
    ground = grade(58, 172)
    # The apron at the bottom of the grade is level. Retain the original
    # asphalt through the portal and join both footpaths at the grade break.
    for z, width in ((166.75, 3.5), (177.75, 4.5)):
        patch(m, 53.75, z, 20.5, width, "#c39d82", y=0.082)
    for z in (168.76, 175.24):
        patch(m, 53.75, z, 20.5, 0.15, "#e5b855", y=0.094)
    patch(m, 49.75, 172, 12.5, 0.105, "#e9e6d9", y=0.097)
    patch(m, 49.69, 165.52, 12.38, 0.94, "#619ab0", y=0.104)
    # Close the gap from the south pier to the first relief. The track
    # remains above the lane, with the same fence continuing behind the hut.
    m.box(64.58, ground + 1.62, 179.8, 8.86, 3.26, 1.1, "#a25741")
    m.box(64.58, ground + 3.28, 179.8, 8.86, 0.13, 1.21, "#c87e55")
    for x in (60.3, 64.52, 68.8):
        m.box(x, ground + 3.84, 179.8, 0.33, 1.28, 0.39, STONE)
    m.box(64.58, ground + 4.34, 179.8, 8.86, 0.067, 0.07, METAL)
    # Clear the overhead lettering from the street-side approach.
    street_tree(m, 53.32, ground + 0.06, 167.64, 2, detail, lift=1.41)
    for i, (x, z) in enumerate(((53, 182), (62.6, 167.45), (64.7, 176.8), (58, 162.3), (61.3, 182.7))):
        y = grade(x, z)
        street_tree(m, x, y + 0.06, z, i + 3, detail)
    if not detail:
        return
    gate_furniture(m, ground)
    # Overlapping crowns behind the stone lintel belong to the two inner rows.
    for i in range(6):
        m.crown(
            63 + sin(i),
            4.76 + 1.34 * cos(i * 3.7),
            164.2 + 2.66 * i + (2.55 if i >= 3 else 0),
            3.35,
            5.21,
            ("#809045", "#527649", "#64804d")[i % 3],
            5,
            i,
        )
    for i in range(1, 40):
        x = 60.15 + i * 0.22
        bottom = ground + 3.28
        top = ground + 4.34
        m.quad(
            (x, bottom, 179.8),
            (x + 0.034, bottom, 179.8),
            (x + 0.034, top, 179.8),
            (x, top, 179.8),
            METAL,
        )

    # Stone kerb and inset iron drain. Joints sit just above the pavers
    # and stop short of the blue strip running along the outside edge.
    for z in (168.4, 175.6):
        m.box(53.75, ground + 0.105, z, 20.5, 0.124, 0.2, "#aaa397")
    for i in range(23):
        patch(m, 44 + i * 0.52, 167.14, 0.024, 2.3, "#997f69", y=0.097)
        patch(m, 44 + i * 0.52, 177.74, 0.024, 4.04, "#997f69", y=0.097)
    for i in range(7):
        patch(m, 49.6, 166.06 + i * 0.35, 12.2, 0.017, "#927966", y=0.102)
    for i in range(11):
        patch(m, 49.6, 175.89 + i * 0.35, 12.2, 0.017, "#927966", y=0.102)
    # Set the street tree into a smaller version of the uphill grates.
    # The lamp base and the kerb cut down the available paving here.
    patch(m, 53.32, 167.64, 1.44, 1.18, "#d4bda0", y=0.117)
    patch(m, 53.32, 167.64, 1.24, 0.98, "#51483e", y=0.126)
    for sign in (-1, 1):
        for j in range(3):
            patch(m, 53.32 + sign * (0.32 + 0.11 * j), 167.64, 0.052, 0.93, METAL, y=0.138)
        patch(m, 53.32, 167.64 + sign * 0.36, 0.58, 0.06, METAL, y=0.138)
    patch(m, 50.95, 168.96, 0.89, 0.54, "#737775", y=0.112)
    for i in range(7):
        patch(m, 50.65 + i * 0.1, 168.96, 0.045, 0.425, "#3d4647", y=0.122)
    # Yellow segments across the raised strip immediately before the gates.
    for i in range(14):
        z = 168.64 + i * 0.48
        m.quad(
            (56.12, ground + 0.086, z),
            (56.12, ground + 0.086, z + 0.48),
            (56.85, ground + 0.175, z + 0.48),
            (56.85, ground + 0.175, z),
            "#edb650" if i % 2 else "#555654",
        )
    m.quad(
        (56.85, ground + 0.175, 168.64),
        (56.85, ground + 0.175, 175.36),
        (57.19, ground + 0.086, 175.36),
        (57.19, ground + 0.086, 168.64),
        "#5c5751",
    )


def slope_edges(m):
    """Continue the gate kerbs uphill. Leave both north-side junctions open."""
    def section(x, height, z, side):
        y = grade(x, z)
        return [
            (x, y + h, z + side * d)
            for d, h in ((0, 0.045), (0, height), (0.2, height), (0.2, 0.045))
        ]

    for side, spans in ((-1, ((64, 116.5), (123.5, 146.5))), (1, ((64, 150),))):
        z = 172 + side * 3.5
        for a, b in spans:
            # Meet the level apron at full height, taper down at junctions.
            start = [(a, 0.167)] if a == 64 else [(a, 0.08), (a + 1, 0.167)]
            first = section(*start[0], z, side)
            for x, height in [*start[1:], (b - 1, 0.167), (b, 0.08)]:
                last = section(x, height, z, side)
                for k, color in enumerate(("#897963", "#c7b69e", "#958777")):
                    m.quad(first[k], last[k], last[k + 1], first[k + 1], color)
                first = last
            # Set back the paving seams from the tree grates and the wall.
            for j in range(round((b - a) / 1.625)):
                x = a + (j + 0.5) * 1.625
                patch(m, x, z + side * 2.35, 0.035, 1.1, "#b4a084", y=0.069)
                if a + 1 < x < b - 1:
                    patch(m, x, z + side * 0.1, 0.044, 0.2, "#887562", y=0.184)
            patch(m, (a + b) / 2, z + side * 2.94, b - a, 0.065, "#b29778", y=0.07)


def build(m, detail):
    if detail:
        slope_edges(m)
    gate_walk(m, detail)
    mofan.build(m, detail)
    # The long wall retains the bank. Its plinth follows the road and the
    # stepped coping gradually approaches the road toward the uphill end.
    for i in range(6):
        a, b = 69 + 13 * i, 82 + 13 * i
        x = (a + b) / 2
        bottom = grade(x, 180)
        top = 0.82 + i * 0.36
        m.box(x, (bottom + top) / 2, 180.46, 13, top - bottom, 1.04, CLAY)
        m.box(x, top, 180.46, 13.05, 0.14, 1.18, "#c47950")
        m.box(x, top + 1.18, 180.41, 13, 0.075, 0.08, METAL)
        if detail:
            relief(m, x, bottom + 0.52, i)
            # Dressed stone below the relief runs with the grade. Keep the
            # narrow top band behind the figures and above the drain.
            patch(m, x, 179.83, 13, 0.14, "#f0ddbc", y=0.45)
            for j in range(10):
                u = a + 1.3 * j
                low = grade(u, 180)
                m.quad((u, low + 0.09, 179.81), (u + 0.04, low + 0.09, 179.81),
                       (u + 0.04, low + 0.44, 179.81), (u, low + 0.44, 179.81), "#aa947d")
            m.box(x, top - 0.17, 179.92, 13, 0.09, 0.12, "#823c2a")
            for u in (a + 0.14, b - 0.14):
                base = grade(u, 180) + 0.44
                m.box(u, (base + top) / 2, 179.92, 0.12, top - base, 0.11, "#cb8055")
            # Sloping curb joints and a grated channel below the relief.
            for j in range(13):
                u = a + j + 0.5
                patch(m, u, 179.63, 0.97, 0.3, "#86786a", y=0.107)
                for slot in (-0.32, -0.16, 0, 0.16, 0.32):
                    patch(m, u + slot, 179.63, 0.065, 0.21, "#484c48", y=0.13)
            for h in (0.21, 0.98):
                m.box(x, top + h, 180.41, 13, 0.04, 0.045, METAL)
            for j in range(1, 64):
                if j % 16:
                    u = a + j * 13 / 64
                    m.quad(
                        (u - 0.018, top, 180.41),
                        (u + 0.018, top, 180.41),
                        (u + 0.018, top + 1.19, 180.41),
                        (u - 0.018, top + 1.19, 180.41),
                        METAL,
                    )
        for j in range(0, 5 if i == 5 else 4, 1 if detail else 2):
            u = a + 3.25 * j
            m.box(u, top + 0.57, 180.41, 0.3, 1.51, 0.36, STONE)
            if detail:
                m.box(u, top + 1.35, 180.41, 0.37, 0.092, 0.44, "#f2e7cb")
    # Solid sloping plinth, with exposed returns at both ends.
    ends = [
        [
            (x, grade(x, 180) + h, z)
            for h, z in (
                (-0.24, 179.83),
                (0.44, 179.83),
                (0.44, 181.02),
                (-0.24, 181.02),
            )
        ]
        for x in (69, 147)
    ]
    m.band(*ends, STONE)
    for end in ends:
        m.quad(*end, STONE)

    if detail:
        for x in (79, 105, 131):
            y = grade(x, 177)
            m.cyl(x, y + 2.45, 177.2, 0.073, 4.9, "#a5a99f", 6)
            m.box(x, y + 4.92, 177.2, 0.52, 0.34, 0.52, "#f1e8cb")
            m.box(x, y + 5.11, 177.2, 0.62, 0.085, 0.62, METAL)

    for side in (-1, 1):
        z = 172 + side * 4.55
        for j in range(13):
            x = 69.5 + j * 6.5
            if side < 0 and (abs(x - 120) < 5 or x > 146):
                continue
            y = grade(x, z)
            # Flush tree grates follow the grade. Two inset surfaces avoid
            # four overlapping solid beams per pit, most of which were buried.
            patch(m, x, z, 1.75, 1.75, "#ac9e88", y=0.083)
            if detail:
                patch(m, x, z, 1.51, 1.51, "#665c4e", y=0.098)
                # A light stone border surrounds the split cast-iron grate.
                for sign in (-1, 1):
                    patch(m, x, z + sign * 0.824, 1.81, 0.14, "#d4bda0", y=0.122)
                    patch(m, x + sign * 0.826, z, 0.14, 1.5, "#d4bda0", y=0.122)
                    for step in (3, 4, 5):
                        patch(m, x, z + sign * step * 0.13, 0.67, 0.052, METAL, y=0.12)
                for step in (-5, -4, -3, 3, 4, 5):
                    patch(m, x + step * 0.13, z, 0.052, 1.42, METAL, y=0.12)
            street_tree(m, x, y + 0.078, z, j + side, detail)
