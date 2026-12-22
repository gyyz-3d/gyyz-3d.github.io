"""Street-level checks in the international courtyard."""

import unittest
from math import hypot

from facade import Frame
from guanshanhu.international import curved_wing
from guanshanhu.intl_lane import LEVEL, glazing, stair
from mesh import Mesh


class InternationalTests(unittest.TestCase):
    def test_storefronts_face_the_court_under_the_arcade(self):
        for detail in (False, True):
            mesh = Mesh()
            curved_wing(Frame(mesh, detail, 0, 0, 0))
            # The two wide, ground-floor door panels flank the central pier.
            doors = [
                (a, b, c)
                for a, b, c, _ in mesh.triangles
                if abs(a[1] - 0.13) < 1e-6
                and abs(c[1] - 2.71) < 1e-6
                and a[1] == b[1]
            ]
            self.assertEqual(len(doors), 2)
            for a, b, _ in doors:
                self.assertGreater(hypot(a[0] - b[0], a[2] - b[2]), 3.5)
                self.assertLess(max(a[2], b[2]), 8.27)
            self.assertLess(doors[0][1][0], 0)
            self.assertGreater(doors[1][0][0], 0)

    def test_top_tread_landing_and_hall_six_threshold_meet(self):
        for detail in (False, True):
            mesh = Mesh()
            frame = Frame(mesh, detail, 0, 0, 0)
            stair(frame)
            surfaces = [
                (a, b, c)
                for a, b, c, _ in mesh.triangles
                if all(abs(p[1] - LEVEL) < 1e-6 for p in (a, b, c))
            ]
            self.assertEqual(len(surfaces), 4)
            tread, landing = surfaces[:2], surfaces[2:]
            self.assertAlmostEqual(
                min(p[2] for tri in tread for p in tri),
                max(p[2] for tri in landing for p in tri),
            )
            mesh = Mesh()
            glazing(Frame(mesh, detail, 0, 0, 0))
            threshold = {p for *tri, _ in mesh.triangles for p in tri if abs(p[1] - LEVEL) < 1e-6}
            self.assertEqual(len(threshold), 2)
            for axis in (0, 2):
                bounds = [p[axis] for tri in landing for p in tri]
                for p in threshold:
                    self.assertLessEqual(min(bounds), p[axis])
                    self.assertGreaterEqual(max(bounds), p[axis])
