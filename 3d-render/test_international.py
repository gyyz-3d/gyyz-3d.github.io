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
            # Measure along the three chords, not the foreshortened street view.
            signs = sorted(
                (a[0], color, hypot(b[0] - a[0], b[2] - a[2]))
                for a, b, c, color in mesh.triangles
                if color in ("#267589", "#ac493c") and a[1] == b[1] and c[1] - a[1] > 0.6
            )
            self.assertEqual([color for _, color, _ in signs], ["#267589", "#ac493c", "#ac493c"])
            self.assertAlmostEqual(signs[1][2] + signs[2][2], 2 * signs[0][2])
            panels = [
                (a, b)
                for a, b, c, _ in mesh.triangles
                if abs(a[1] - 0.13) < 1e-6
                and abs(c[1] - 2.71) < 1e-6
                and a[1] == b[1]
            ]
            self.assertEqual(len(panels), 3)
            for a, b in panels:
                self.assertGreater(hypot(a[0] - b[0], a[2] - b[2]), 3.5)
                self.assertLess(max(a[2], b[2]), 8.27)
            if detail:
                # Door handles occur in pairs only in the first two bays.
                handles = sorted(
                    a[0] for a, b, c, _ in mesh.triangles
                    if a[1] == b[1] and abs(a[1] - 0.98) < 1e-6
                    and abs(c[1] - 1.50) < 1e-6
                )
                self.assertEqual(len(handles), 4)
                for i, x in enumerate(handles):
                    left, right = panels[i // 2]
                    self.assertLess(left[0], x)
                    self.assertLess(x, right[0])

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
