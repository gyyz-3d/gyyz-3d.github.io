"""West sports details retain the gate apron and dining-hall crossings."""

import unittest
from itertools import pairwise

from guanshanhu.history import slope_edges
from guanshanhu.landscape import grade
from mesh import Mesh


class SlopeTests(unittest.TestCase):
    def test_kerbs_follow_slope_and_leave_crossings_open(self):
        mesh = Mesh()
        slope_edges(mesh)
        # Check the upright faces along the road, ignoring horizontal pavers.
        for z, runs in (
            (168.5, [(64, 115.5, 116.5), (123.5, 124.5, 145.5, 146.5)]),
            (175.5, [(64, 149, 150)]),
        ):
            spans = []
            for a, b, c, _ in mesh.triangles:
                if not a[2] == b[2] == c[2] == z:
                    continue
                spans.append((min(a[0], b[0], c[0]), max(a[0], b[0], c[0])))
                for x, y, _ in (a, b, c):
                    top = 0.08 if x in (116.5, 123.5, 146.5, 150) else 0.167
                    self.assertIn(round(y - grade(x, z), 3), (0.045, top))
            # Each uninterrupted segment has two triangles and no duplicates.
            expected = [pair for run in runs for pair in pairwise(run)]
            self.assertCountEqual(spans, expected * 2)
