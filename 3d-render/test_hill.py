"""Continuity of the interchangeable trail, terrace flights and entrance canopy."""

import unittest

from facade import Frame
from guanshanhu import arts, landscape, portico
from guanshanhu.sports import Frame as SiteFrame
from mesh import Mesh


def vertices(mesh, color=None):
    return {
        tuple(round(v, 6) for v in point)
        for a, b, c, shade in mesh.triangles
        if color is None or color == shade
        for point in (a, b, c)
    }


class HillTests(unittest.TestCase):
    def test_path_meets_every_curb_at_both_levels(self):
        base = Mesh()
        landscape.mountain(base)
        for detail in (False, True):
            path = Mesh()
            landscape.forest_path(path, detail)
            points = vertices(path)
            # Shoulders are permanent. The detailed stairs replace the sloping strip.
            curbs = vertices(base, "#aa9375")
            self.assertGreater(len(curbs & points), 70)
            for row in landscape.TRACKS:
                for index in (landscape.TRAIL_ROW, landscape.TRAIL_ROW + 1):
                    point = tuple(round(v, 6) for v in row[index])
                    if point[1] > 0:
                        self.assertIn(point, curbs)
                        self.assertIn(point, points)

    def test_stairs_cover_rise_in_either_direction(self):
        for start, end in ((294, 304), (515, 505)):
            a, b = (landscape.ridge_section(x)[landscape.TRAIL_ROW] for x in (start, end))
            mesh = Mesh()
            landscape.trail_steps(mesh, a, b)
            treads = vertices(mesh, landscape.WALK)
            risers = vertices(mesh, "#a48d71")
            levels = sorted({y for _, y, _ in risers})
            self.assertAlmostEqual(levels[0], a[1], places=5)
            self.assertAlmostEqual(levels[-1], b[1], places=5)
            self.assertEqual({y for _, y, _ in treads}, set(levels[1:]))
            for y in levels[1:-1]:
                self.assertEqual(len([p for p in treads & risers if p[1] == y]), 4)

    def test_plaza_steps_reach_the_lower_apron(self):
        for detail in (False, True):
            mesh = Mesh()
            arts.stairs(SiteFrame(mesh, 0, 0), 6, 9, detail)
            tops = vertices(mesh, "#cecac0")
            fronts = vertices(mesh, "#857e79")
            for x in (-3, 3):
                self.assertIn((x, arts.TERRACE, 0), tops)
                self.assertIn((x, arts.APRON, 9), fronts)
            self.assertTrue(all(p in fronts for p in tops if p[2] > 0))

    def test_gable_spans_both_piers_and_clears_entrance(self):
        for detail in (False, True):
            mesh = Mesh()
            portico.build(Frame(mesh, detail, 0, 0, 0))
            gable = vertices(mesh, "#eee4cf")
            self.assertEqual(max(y for _, y, _ in gable), 9.61)
            for sign in (-1, 1):
                self.assertIn((sign * 6.23, 8.24, 14.73), gable)
                pier = [(abs(x), y) for x, y, _ in vertices(mesh) if sign * x > 0 and y < 7.4]
                self.assertGreater(min(x for x, _ in pier), 4.7)
                self.assertEqual(min(y for _, y in pier), arts.TERRACE)
            for ink in ("#916628", "#724921"):
                lettering = vertices(mesh, ink)
                self.assertEqual(bool(lettering), detail)
                for x, y, z in lettering:
                    self.assertGreater(z, 14.73)
                    self.assertTrue(7.51 < y < 9.61 - abs(x) * 1.37 / 6.23)
