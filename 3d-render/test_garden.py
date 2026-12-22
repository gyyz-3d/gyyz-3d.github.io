"""The two inscriptions must stay on the visible surface and read in order."""

import unittest

from facade import Frame
from guanshanhu.garden import centenary_stone
from guanshanhu.garden_gate import plaque
from mesh import Mesh


class GardenTests(unittest.TestCase):
    def test_plaque_and_stone_lettering(self):
        # Local x runs left to right on the tablet. On the stone the column
        # reads from the top down. Projected ranges catch merged/missing lines.
        for build, ink, axis, centers, surface in (
            (plaque, "#ffc07c", 0, [-0.285, 0.285], 0.35),
            (centenary_stone, "#da2719", 1, [2.84, 2.25, 1.66, 1.07], 0.56),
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
                    self.assertLess(max(abs(v - center) for v in values), 0.287)
