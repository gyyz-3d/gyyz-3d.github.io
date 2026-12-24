"""春华秋实, the split bronze pomegranate and its stepped fountain."""

from itertools import pairwise
from math import cos, hypot, pi, sin, tau
from random import Random

from mesh import tint


def _bowl(f, bottom, top, width, ripples):
    """Square granite stem, splayed basin and brass fascia. Heights include the water."""
    edge = width / 2
    neck = edge * 0.34
    lip = top - 0.17
    shoulder = lip - 0.38 * edge
    sections = [
        (bottom, neck, None),
        (shoulder, neck, "#494647"),
        (lip, edge, "#434543"),
        (top, edge, "#c6a261"),
    ]
    if f.detail:
        sections[1:] = [
            (shoulder - 0.058, neck, "#4e4f4d"),
            (shoulder, neck, "#373737"),
            (lip - 0.032, edge - 0.052, "#444644"),
            (lip, edge, "#796441"),
            (top - 0.039, edge, "#b69760"),
            (top, edge, "#dec384"),
            (top, edge - 0.083, "#eed7a5"),
            (top - 0.057, edge - 0.083, "#967644"),
        ]
    for i in range(4):
        side = f.at(0, 0, i * pi / 2)
        for (lo, a, _), (hi, b, color) in pairwise(sections):
            side.quad((-a, lo, a), (a, lo, a), (b, hi, b), (-b, hi, b), color)
    y, r, _ = sections[-1]
    f.tile(0, y, 0, r * 2, r * 2, "#72aca6")
    if ripples:
        _tray_water(f.at(0, 0, lift=y + 0.007), r, ripples)


def _stand(f, ripples):
    center = f.at(0, 0, pi / 4)
    _bowl(center, 0.64, 2.48, 2.52, ripples)
    _bowl(center, 2.41, 3.29, 1.57, ripples)
    if f.detail:
        for x in (-0.47, 0.47):
            for z in (-0.34, 0.34):
                f.box(x, 3.49, z, 0.098, 0.55, 0.098, "#514536")
        f.m.cyl(*f.p(0, 3.47, 0), 0.18, 0.51, "#594a37", 8)
    else:
        center.box(0, 3.49, 0, 0.6, 0.49, 0.6, "#514536")
    for sx in (-1, 1):
        for sz in (-1, 1):
            side = f.at(sx * 2.62, sz * 1.27)
            _bowl(side, 0.64, 1.74, 2.46, ripples)
            if f.detail:
                # Raised baffle facing the central spillway.
                side.box(-sx * 0.91, 1.8, 0, 0.46, 0.23, 1.06, "#b79868")
                side.tile(-sx * 0.91, 1.922, 0, 0.46, 1.06, "#e2c89c")


# Height, radius, half-angle of the fissure, lateral drift, sky/ground reflection.
# The shoulders pinch in below the little flared metal crowns.
_PROFILE = (
    (3.55, 0.57, 0, 0, "#63523c"),
    (3.63, 1.03, 0, 0, "#736346"),
    (3.78, 1.36, 0, 0, "#7a694b"),
    (3.97, 1.56, 0, -0.045, "#836c47"),
    (4.21, 1.74, 0.119, -0.015, "#8a704a"),
    (4.47, 1.84, 0.216, -0.039, "#8e7045"),
    (4.79, 1.89, 0.313, -0.014, "#8c7049"),
    (5.04, 1.865, 0.358, -0.061, "#90744d"),
    (5.31, 1.79, 0.402, -0.067, "#987f57"),
    (5.55, 1.68, 0.51, -0.056, "#a18a65"),
    (5.75, 1.55, 0.61, -0.019, "#ac956d"),
    (5.92, 1.41, 0.604, -0.031, "#b9a27d"),
    (6.09, 1.22, 0.678, 0.025, "#c1ad86"),
    (6.25, 1.01, 0.746, 0.008, "#c4b28f"),
    (6.39, 0.76, 0.78, 0.012, "#d3bc8f"),
    (6.7, 1.09, 0.706, 0.011, "#a48b5d"),
)
# Three openings inferred from front and oblique views. The far lobe is shorter.
_CUTS = (-2.05, 0, 2.03, tau - 2.05)


def _bronze(k, j, u):
    """Sky above a broken band of dark foliage, with warm glints along the torn edges."""
    tone = _PROFILE[j][4]
    horizon = j + 0.48 * sin(16 * u + k) + 0.19 * sin(39 * u + k)
    shade = max(0, 1 - abs(horizon - 6.3) * 0.68)
    tone = tint(tone, "#453728", shade * 0.68)
    light = max(0, cos(7 * u - 0.24 * j + 1.4 * k))
    tone = tint(tone, "#ffdda1", 0.31 * light ** 4)
    reflection = max(0, 1 - abs(horizon - 8.25) * 0.52)
    tone = tint(tone, "#ffe6be", reflection * (0.32 + 0.41 * light ** 12))
    if j > 3 and (u == 0 or u == 1):
        return "#f7daa1" if j >= 8 else "#cc9f5b"
    return tone


def _petal(f, k, polished):
    a, b = _CUTS[k : k + 2]
    n = 30 if polished else 12 if f.detail else 4
    rows = range(len(_PROFILE)) if f.detail else (0, 3, 6, 10, 14, 15)

    def point(j, i, inset=0):
        y, r, gap, drift, _ = _PROFILE[j]
        t = i / n
        # Ease the bronze back at each lip. Vary each split independently
        # while the uninterrupted lower rings meet at identical vertices.
        left = a + gap + drift + gap * 0.082 * sin(j * 1.77 + a)
        right = b - gap + drift + gap * 0.092 * sin(j * 1.35 + b)
        angle = left + (right - left) * t
        r += 0.045 * cos(3 * angle - pi) + gap * 0.105 * cos(t * tau)
        y += gap * (0.046 * sin(4 * angle + j) - (0.33 if k == 2 else 0))
        if j == 15:
            y += (1 - 2 * t) * (0.107 if k == 1 else -0.107)
        r -= inset
        return (r * sin(angle), y, r * cos(angle))

    if polished:
        paints = [[_bronze(k, j, i / n) for i in range(n + 1)] for j in rows]
    for lo, hi in pairwise(rows):
        for i in range(n):
            tone = _PROFILE[hi][4]
            if polished:
                tone = (paints[lo][i], paints[lo][i + 1], paints[hi][i + 1], paints[hi][i])
            elif f.detail:
                # Broad, slightly warped reflections of tree shade and bright stone.
                u = (i + 0.5) / n
                light = sin(8 * u + k + 0.27 * hi) * 9 + cos(u * 14 - hi * 0.3) * 5
                tone = "#" + bytes(round(c + light) for c in bytes.fromhex(tone[1:])).hex()
            if not polished and hi > 4 and i in (0, n - 1):
                tone = "#b39565" if hi < 10 else "#e2c994"
            f.quad(point(lo, i), point(lo, i + 1), point(hi, i + 1), point(hi, i), tone)
            if f.detail and lo >= 3:
                f.quad(
                    point(lo, i, 0.115),
                    point(hi, i, 0.115),
                    point(hi, i + 1, 0.115),
                    point(lo, i + 1, 0.115),
                    "#5e492f" if hi < 13 else "#81673e",
                )
        if lo >= 3:
            for i in (0, n):
                f.quad(
                    point(lo, i),
                    point(hi, i),
                    point(hi, i, 0.115),
                    point(lo, i, 0.115),
                    "#f1d89d" if (hi + i + k) % 3 else "#c7a15f",
                )
    for i in range(n):
        f.tri((0, 3.58, 0), point(0, i + 1), point(0, i), "#675338")
        if f.detail:
            f.quad(
                point(15, i),
                point(15, i + 1),
                point(15, i + 1, 0.115),
                point(15, i, 0.115),
                "#f6dfa3",
            )


def _seed(f, x, y, z, radius, tone):
    """Staggered latitude rings, with sky glints and darker reflected bronze underneath."""
    if not f.detail:
        for i in range(4):
            a, b = i * pi / 2, (i + 1) * pi / 2
            p = x + radius * sin(a), y, z + radius * cos(a)
            q = x + radius * sin(b), y, z + radius * cos(b)
            f.tri(p, q, (x, y + radius, z), "#f1cb79")
            f.tri(q, p, (x, y - radius, z), "#926231")
        return
    lo = [(x, y - radius, z)] * 8
    for j, color in enumerate(("#543825", "#855528", tone, "#d6ad68", "#eace8e"), 1):
        v = pi * (j / 5 - 0.5)
        r = radius * cos(v)
        hi = []
        for i in range(8):
            a = (i + 0.5 * (j % 2)) * pi / 4
            hi.append((x + r * sin(a), y + radius * sin(v), z + r * cos(a)))
        for i in range(8):
            glint = "#fff2ca" if j == 4 and i == 0 else color
            if j > 1:
                f.tri(lo[i - 1], lo[i], hi[i if j % 2 == 0 else i - 1], color)
            if j < 5:
                f.tri(hi[i], hi[i - 1], lo[i - 1 if j % 2 == 0 else i], glint)
        lo = hi


def _polished_seed(f, x, y, z, radius, tone):
    """Rounded gold arils. Each wedge of fruit catches light from its open side."""
    n = 14
    lower = [(x, y - radius, z)] * n
    colors = ["#573421"] * n
    for j in range(1, 9):
        v = pi * (j / 8 - 0.5)
        upper, paints = [], []
        for i in range(n):
            a = i * tau / n
            dx, dy, dz = cos(v) * sin(a), sin(v), cos(v) * cos(a)
            upper.append((x + radius * dx, y + radius * dy, z + radius * dz))
            glow = max(0, 0.64 * dy + 0.76 * dz - 0.08 * dx)
            specular = max(0, 0.71 * dy + 0.64 * dz - 0.3 * dx)
            color = tint("#573421", tone, min(1, 0.53 + 0.31 * dy + glow))
            color = tint(color, "#ffcf67", 0.8 * glow ** 3)
            paints.append(tint(color, "#fff7d5", min(1, 1.15 * specular ** 20)))
        for i in range(n):
            if j > 1:
                f.tri(lower[i - 1], lower[i], upper[i], (colors[i - 1], colors[i], paints[i]))
            if j < 8:
                f.tri(upper[i], upper[i - 1], lower[i - 1], (paints[i], paints[i - 1], colors[i - 1]))
        lower, colors = upper, paints


def _arils(f, seed):
    rng = Random(162)
    for angle in _CUTS[:-1]:
        side = f.at(0, 0, -angle)
        if not f.detail:
            for x, y, z in ((0, 4.56, 1.41), (-0.34, 5.14, 1.19), (0.34, 5.2, 1.13)):
                seed(side, x, y, z, 0.39, None)
            continue
        for y, depth, xs in (
            (4.28, 1.51, (0,)),
            (4.59, 1.45, (-0.25, 0.14)),
            (4.91, 1.39, (-0.48, -0.09, 0.3)),
            (5.24, 1.23, (-0.68, -0.29, 0.1, 0.49)),
            (5.53, 1.02, (-0.51, -0.11, 0.31, 0.67)),
            (5.8, 0.8, (-0.72, -0.32, 0.41)),
        ):
            for x in xs:
                seed(
                    side,
                    x,
                    y + rng.uniform(-0.064, 0.064),
                    depth - 0.32 * x * x + rng.uniform(-0.058, 0.058),
                    rng.uniform(0.206, 0.239),
                    rng.choice(("#a16f35", "#bd8940", "#927448")),
                )
    if f.detail:
        f.m.crown(*f.p(0, 4.73, 0), 1.42, 1.98, "#604323", 9)
        for i in range(6):
            seed(
                f,
                0.39 * cos(i * tau / 6),
                5.55 + 0.072 * sin(i * 4),
                0.39 * sin(i * tau / 6),
                0.25,
                "#bf8c47",
            )


_WATER = ("#a4cbc8", "#d8edef", "#bcdad6", "#f2f7e9", "#95bdbe")


def _droplet(f, rng, x, y, z, length):
    w = rng.uniform(0.006, 0.021)
    hi, lo = (x, y + length, z), (x, y, z)
    left, right = (x - w, y + length * 0.29, z), (x + w, y + length * 0.29, z)
    mid = (x, y + length * 0.33, z + w)
    f.tri(left, mid, hi, "#f7ffff")
    f.tri(mid, right, hi, rng.choice(_WATER))
    f.tri(left, lo, right, "#8cc6c8")


def _stream(f, arc):
    """Sweep glinting narrow tubes around the tangent of each parabolic jet."""
    x0, _, z0 = arc(0)
    x1, _, z1 = arc(1)
    dx, dz = x1 - x0, z1 - z0
    speed = hypot(dx, dz)
    ux, uz = dx / speed, dz / speed
    last = []
    for k in range(29):
        t = k / 28
        x, y, z = arc(t)
        # A central difference gives the exact slope for this quadratic.
        dy = arc(t + 0.5)[1] - arc(t - 0.5)[1]
        scale = hypot(speed, dy)
        radius = 0.016 + 0.007 * t + 0.002 * sin(k * 3.2)
        edge = []
        for i in range(5):
            a = i * tau / 5
            width, rise = radius * cos(a), radius * sin(a) / scale
            edge.append(
                (
                    x - uz * width - ux * dy * rise,
                    y + speed * rise,
                    z + ux * width - uz * dy * rise,
                )
            )
        if last:
            for i, color in enumerate(("#8dc0c2", "#f1ffff", "#aedbdd", "#71aab2", "#e6faf6")):
                f.quad(last[i - 1], last[i], edge[i], edge[i - 1], color)
        last = edge


def _tray_water(f, radius, rng):
    """Broken reflections of the bronze lip on the shallow trays."""
    for j in range(4):
        side = f.at(0, 0, j * pi / 2)
        for _ in range(14):
            r = radius - rng.uniform(0.03, radius * 0.41)
            x = rng.uniform(-r * 0.78, r * 0.78)
            w = r * rng.uniform(0.08, 0.21)
            side.tri(
                (x - w, 0, r),
                (x, 0, r + 0.019),
                (x + w, 0, r - 0.012),
                rng.choice(("#558f88", "#aad8cb", "#83b9a5", "#c7d9ad")),
            )


def _jet(f, rng, sx, sz, lane):
    """Outer nozzles aim towards the shoulders of the shell."""
    x = 3.56 - 0.13 * lane
    z = 1.24 + lane * 0.48

    def arc(t):
        return (
            sx * (x + (0.93 - x) * t),
            1.94 + 10.2 * t - (5.95 + 0.09 * lane) * t * t,
            sz * (z + (0.62 + lane * 0.19 - z) * t),
        )

    if not f.detail:
        for i in range(6):
            a, b, c = arc(i / 6)
            u, v, w = arc((i + 1) / 6)
            if i == 0:
                b = 1.74
            f.quad(
                (a - 0.026, b, c - 0.026),
                (a + 0.026, b, c + 0.026),
                (u + 0.026, v, w + 0.026),
                (u - 0.026, v, w - 0.026),
                "#c5dfdc",
            )
        return
    f.m.cyl(*f.p(sx * x, 1.81, sz * z), 0.045, 0.26, "#745a37", 10)
    for y, r, h, color in (
        (1.704, 0.088, 0.037, "#6c5735"),
        (1.732, 0.074, 0.025, "#c4a764"),
        (1.913, 0.061, 0.047, "#dfbd7a"),
    ):
        f.m.cyl(*f.p(sx * x, y, sz * z), r, h, color, 10)
    _stream(f, arc)
    for _ in range(52):
        t = 0.33 + rng.random() * 0.67
        a, b, c = arc(t)
        spread = t * t * 0.32
        _droplet(
            f,
            rng,
            a + rng.uniform(-spread, spread),
            b + rng.uniform(-spread, spread),
            c + rng.uniform(-spread, spread),
            rng.uniform(0.017, 0.096),
        )


def _overflow(f, rng, sx, sz):
    """Short falls off the corners of the middle tray and broken wave crests below."""
    x, z = sx * 0.69, sz * 1.61

    def fall(t, offset):
        return sx * (0.51 + 0.18 * t + offset), 2.49 - 1.76 * t * t, sz * (1.27 + 0.34 * t - offset)

    for i in range(9):
        offset = (i - 4) * 0.032
        for j in range(15):
            if j > 9 and rng.random() < 0.16:
                continue
            t, u = j / 15, (j + 1) / 15
            # The thin veil narrows as it accelerates and splits before impact.
            a, b = 0.032 - 0.024 * t, 0.032 - 0.024 * u
            f.quad(
                fall(t, offset),
                fall(t, offset + a),
                fall(u, offset + b),
                fall(u, offset),
                rng.choice(_WATER),
            )
    for _ in range(50):
        _droplet(
            f,
            rng,
            x + rng.uniform(-0.25, 0.25),
            0.743 + 0.24 * rng.random() ** 2,
            z + rng.uniform(-0.23, 0.23),
            rng.uniform(0.02, 0.092),
        )
    for radius in (0.23, 0.42, 0.59):
        for i in range(12):
            if rng.random() < 0.26:
                continue
            a = i * tau / 12 + radius
            b = a + tau / 12
            r = radius + rng.uniform(0.018, 0.044)
            f.quad(
                (x + radius * cos(a), 0.748, z + radius * sin(a)),
                (x + radius * cos(b), 0.748, z + radius * sin(b)),
                (x + r * cos(b), 0.748, z + r * sin(b)),
                (x + r * cos(a), 0.748, z + r * sin(a)),
                rng.choice(("#91c3bc", "#abd5cf", "#d0e5dc")),
            )


def sculpture(f, *, running=True):
    # The old campus uses the dry silver casting at its existing resolution.
    polished = f.detail and running
    _stand(f, Random(1907) if polished else None)
    for k in range(3):
        _petal(f, k, polished)
    _arils(f, _polished_seed if polished else _seed)
    if not running:
        return
    rng = Random(1906)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for lane in (-1, 0, 1) if f.detail else (0,):
                _jet(f, rng, sx, sz, lane)
            if f.detail:
                _overflow(f, rng, sx, sz)
    if f.detail:
        # Fine runoff where the curved shell overhangs the upper bowl.
        for sx in (-1, 1):
            for _ in range(56):
                _droplet(
                    f,
                    rng,
                    sx * rng.uniform(1.05, 1.29),
                    rng.uniform(2.44, 3.66),
                    rng.uniform(-0.32, 0.32),
                    rng.uniform(0.047, 0.17),
                )
