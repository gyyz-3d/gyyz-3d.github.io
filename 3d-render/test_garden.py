"""Garden inscriptions must stay on the visible surface and read in order."""

import unittest

from facade import Frame
from guanshanhu.academy_hall import tablet
from guanshanhu.garden import centenary_stone
from guanshanhu.garden_bust import garden_bust
from guanshanhu.garden_gate import plaque
from mesh import Mesh


class GardenTests(unittest.TestCase):
    def test_plaque_and_stone_lettering(self):
        # Local x runs left to right on the tablet. On the stone the column
        # reads from the top down. Projected ranges catch merged/missing lines.
        for build, ink, axis, centers, surface, half_width in (
            (plaque, "#ffc07c", 0, [-0.285, 0.285], 0.35, 0.287),
            (centenary_stone, "#da2719", 1, [2.84, 2.25, 1.66, 1.07], 0.56, 0.287),
            (tablet, "#ffdc8a", 0, [-1.33, -0.39, 0.55, 1.49], 0.46, 0.47),
        ):
            with self.subTest(object=build.__name__):
                mesh = Mesh()
                build(Frame(mesh, True, 0, 0, 0))
                intervals = [[] for _ in centers]
                for a, b, c, color in mesh.triangles:
                    if color != ink:
                        continue
                    for p in (a, b, c):
                        self.assertGreater(p[2], surface)
                        self.assertLess(p[2], surface + 0.06)
                        index = min(range(len(centers)), key=lambda i: abs(p[axis] - centers[i]))
                        intervals[index].append(p[axis])
                for center, values in zip(centers, intervals, strict=True):
                    self.assertTrue(values)
                    self.assertGreater(max(values) - min(values), 0.3)
                    self.assertLess(max(abs(v - center) for v in values), half_width)

    def test_bronze_has_two_lines_in_the_recess(self):
        mesh = Mesh()
        garden_bust(Frame(mesh, True, 0, 0, 0))
        # The name and dates lie between the panel and the raised rim.
        marks = [p for a, b, c, tone in mesh.triangles if tone == "#1b161b" for p in (a, b, c)]
        for x, y, z in marks:
            self.assertLess(abs(x), 0.575)
            self.assertTrue(0.712 < y < 1.372)
            self.assertTrue(0.636 < z < 0.708)
        for y, count, advance in [(1.133, 3, 0.37), (0.833, 9, 0.11)]:
            for i in range(count):
                centre = (i - (count - 1) / 2) * advance
                self.assertTrue(
                    any(abs(u - centre) < advance * 0.45 and abs(v - y) < 0.13 for u, v, _ in marks)
                )
