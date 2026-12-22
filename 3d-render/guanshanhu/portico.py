"""Science entrance lettering and reliefs drawn from the two facade photographs."""

from math import cos, sin, tau

from facade import Frame, strokes

# Stroke paths in the same hexadecimal 16 × 16 grid as the large sign.
GLYPHS = {
    "周": "21 2A 0F,21 E1 EF CF,44 C4,81 87,47 C7,59 5D BD B9 59",
    "光": "32 55,80 87,D2 B5,17 E7,67 5C 1F,97 9E EE EB",
    "召": "21 D1 C7 97,71 56 18,39 3F CF C9 39",
    "宜": "70 82,13 16,13 E3 E6,45 4D,45 B5 BD,48 B8,4B BB,1E EE",
    "有": "13 E3,70 56 1A,56 5F,56 C6 CF AF,59 C9,5C CC",
    "寻": "31 C1 C7,34 C4,37 C7,09 F9,A7 AF 8F,4B 6D",
    "求": "13 E3,80 8F 6F,26 48,1D 6A,86 BD EF,D6 AB,B0 D2",
    "真": "12 E2,80 84,44 4C,44 B4 BC,46 B6,48 B8,4A BA,0C FC,5D 2F,AD DF",
    "理": "11 61,31 3C,16 66,0D 6B,81 88 E8 E1 81,84 E4,B1 BE,8B EB,7E FE",
    "之": "60 92,24 D4 A8 5C,1E 5B 9E FE",
    "精": "11 23,40 4F,71 63,05 75,46 1C,48 6B,82 F2,B0 B6,84 E4,76 F6,88 8F,88 E8 EF CF,8A EA,8C EC",
    "神": "20 42,04 64 39 0B,38 3F,48 6A,83 8C EC E3 83,87 E7,B0 BF",
    "，": "7C 8D 6F",
    "国": "11 1F EF E1 11,44 C4,84 8C,47 C7,A9 BA,3C DC",
    "是": "31 37 C7 C1 31,34 C4,09 F9,89 8D,8B DB,4A 3D 1F,4C 8E FE",
    "乃": "21 B1 96 E6 CF 9F,61 58 4C 1F",
    "能": "30 14 64,52 74,16 1F,16 66 6F 4F,19 69,1C 6C,90 96 E6 F4,93 E1,98 9E EE FB,9B EA",
    "进": "10 33,06 36 3C 1E,4C 8E FE,53 F3,58 F8,70 79 6C,C0 CD",
    "步": "80 86,83 D3,32 36,06 F6,87 8B 6B,48 1B,C8 EB,CA 8E 3F",
    "。": "6C 6E 8E 8C 6C",
    "—": "08 F8",
    "任": "50 36 09,36 3F,D1 63,A2 AE,57 F7,6E EE",
    "可": "11 F1,C1 CF 9F,35 3B 9B 95 35",
    "澄": "10 32,05 26,1E 3A,51 81 76 47,43 65,90 B4 F7,C1 A3,E3 C5,76 C6,68 6B DB D8 68,7C 8E,CC BE,4F FF",
}


def inscription(f):
    # One layer for the small strokes. The portal title has a separate shadow.
    ink = Frame(f.m, False, f.x, f.z, f.yaw, f.lift)
    for line, x, y, z, size, color in (
        ("周光召", 4.31, 16.41, 9.72, 0.48, "#ffe6a1"),
        ("宜有寻求真理之精神，", -1.86, 8.48, 14.76, 0.36, "#916628"),
        ("国是乃能进步。——任可澄", -2.27, 8.01, 14.76, 0.36, "#724921"),
    ):
        for i, letter in enumerate(line):
            glyph = [
                [(int(a, 16), int(b, 16), 1.36) for a, b in path.split()]
                for path in GLYPHS[letter].split(",")
            ]
            strokes(ink, glyph, x + i * size * 1.14, y, z, size, size, color, color)


def reliefs(f, side):
    """Interpret the bridge, orbit and fan diagrams on the pale pier bands."""
    ink = "#687780"

    def arc(y, rx, ry, start=0, end=tau, tilt=0, dashed=False):
        def point(t, dr):
            a = start + (end - start) * t / 20
            u, v = (rx + dr) * cos(a), (ry + dr) * sin(a)
            return u * cos(tilt) - v * sin(tilt), y + v * cos(tilt) + u * sin(tilt), 0.669

        for j in range(20):
            k = j + (0.64 if dashed else 1)
            f.quad(point(j, 0), point(k, 0), point(k, 0.04), point(j, 0.04), ink)

    for i in range(3):
        y = 4.43 + 1.09 * i
        f.box(0, y, 0, 1.38, 0.98, 1.27, "#d4d5cf")
        if i == 0:
            for r in (0.17, 0.29, 0.41):
                arc(y, r, r, -tau / 3, tau / 3, dashed=True)
        elif i == 1:
            for angle in (-0.73, 0, 0.73):
                arc(y, 0.48, 0.16, tilt=angle)
            f.face(0, y, 0.68, 0.11, 0.11, ink)
        elif side < 0:
            f.face(0, y - 0.16, 0.67, 1.26, 0.053, ink)
            for x in (-0.29, 0.29):
                f.face(x, y, 0.67, 0.054, 0.45, ink)
                for dx in (-0.29, 0.29):
                    f.quad(
                        (x, y + 0.21, 0.67),
                        (x, y + 0.15, 0.67),
                        (x + dx, y - 0.19, 0.67),
                        (x + dx, y - 0.13, 0.67),
                        ink,
                    )
        else:
            for k in range(9):
                f.face(0, y + 0.32 - k * 0.08, 0.67, 0.09 + k * 0.089, 0.045, ink)
            f.face(0, y, 0.67, 0.05, 0.81, ink)


def build(f):
    """The two piers straddle the stair, carrying a shallow gable with a flat soffit."""
    f.tile(0, 7.51, 12.17, 12.46, 5.12, "#b8b2a5")
    for side in (-1, 1):
        edge = side * 6.23
        f.quad((0, 7.51, 14.73), (edge, 7.51, 14.73), (edge, 8.24, 14.73), (0, 9.61, 14.73), "#eee4cf")
        f.quad((edge, 7.51, 9.6), (edge, 7.51, 14.73), (edge, 8.24, 14.73), (edge, 8.24, 9.6), "#c2b7a1")
        f.quad((0, 9.61, 9.6), (0, 9.61, 14.73), (edge, 8.24, 14.73), (edge, 8.24, 9.6), "#b3b8b6")
        pier = f.at(side * 5.53, 14.27)
        pier.box(0, 3.07, 0, 1.47, 0.54, 1.43, "#c6bba3")
        pier.box(0, 6.11, 0, 1.28, 5.56, 1.17, "#a9573e")
        if f.detail:
            reliefs(pier, side)
            pier.tile(0, 8.92, 0, 1.33, 1.22, "#edede8")
            f.quad((0, 9.61, 14.76), (edge, 8.24, 14.76), (edge, 8.3, 14.76), (0, 9.67, 14.76), "#f8f6eb")
    if f.detail:
        inscription(f)
        for i in range(-5, 6):
            f.tile(i * 0.87, 7.48, 14.12, 0.12, 0.14, "#fff9cf")
