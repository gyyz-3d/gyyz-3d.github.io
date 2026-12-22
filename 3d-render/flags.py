"""Flag cloth and markings for the Xingtan forecourt."""

from math import atan2, cos, pi, sin


def flag(f, school, *, scale=1, top=None, show_emblem=False):
    """Cut the red borders into the waving cloth so they cannot flicker."""
    n = 18 if f.detail else 4
    w, h = (1.98, 1.32) if school else (2.46, 1.64)
    w, h = w * scale, h * scale
    if top is None:
        top = 15.83 if school else 17.08

    def point(x, y, dz=0):
        t = x / 30
        return (
            -0.048 - t * w,
            top - h * y / 20 - scale * t * (0.36 + 0.06 * cos(7 * t)),
            0.152 * scale * t * sin(7.2 * t) + dz,
        )

    bands = [(0, 20, "#de2523")]
    if school:
        bands = (
            [(0, 2, "#c7313c"), (2, 18, "#fffaf1"), (18, 20, "#c7313c")] if f.detail else [(0, 20, "#fffaf1")]
        )
    for i in range(n):
        a, b = 30 * i / n, 30 * (i + 1) / n
        for y, v, color in bands:
            f.quad(point(a, v), point(b, v), point(b, y), point(a, y), color)
    if not f.detail and not show_emblem:
        return
    for dz in (-0.024, 0.024):
        if school:
            # The white book and inner ring distinguish the school seal at small sizes.
            for i in range(18):
                a, b = i * pi / 9, (i + 1) * pi / 9

                def mark(t, r, *, dz=dz):
                    return point(15 + r * cos(t), 9.4 + r * sin(t), dz)

                f.quad(mark(a, 5.05), mark(b, 5.05), mark(b, 3.56), mark(a, 3.56), "#a82a38")
                f.tri(point(15, 9.4, dz), mark(a, 2.73), mark(b, 2.73), "#b93240")
            for s in (-1, 1):
                f.quad(
                    point(15, 13.9, dz * 1.7),
                    point(15 + 5.6 * s, 11.83, dz * 1.7),
                    point(15 + 6.1 * s, 13.55, dz * 1.7),
                    point(15, 15.1, dz * 1.7),
                    "#8f2632",
                )
                f.quad(
                    point(15, 12.9, dz * 2.3),
                    point(15 + 4 * s, 11.2, dz * 2.3),
                    point(15 + 4.7 * s, 12.68, dz * 2.3),
                    point(15, 14.09, dz * 2.3),
                    "#fffaf1",
                )
            continue
        for x, y, r in ((5, 5, 3), (10, 2, 1), (12, 4, 1), (12, 7, 1), (10, 9, 1)):
            angle = -pi / 2 if r == 3 else atan2(5 - y, 5 - x)
            tips = []
            for j in range(10):
                a = angle - j * pi / 5
                d = r * (0.382 if j % 2 else 1)
                tips.append(point(x + d * cos(a), y + d * sin(a), dz))
            for j, tip in enumerate(tips):
                f.tri(point(x, y, dz), tips[j - 1], tip, "#ffde4d")
