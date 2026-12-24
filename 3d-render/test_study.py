"""Walkable axes and the retained sculpture in the Guanshanhu teaching area."""

import unittest
from collections import Counter

from facade import Frame
from fruit import sculpture
from guanshanhu.architecture import passage, plaza, spring_fruit
from mesh import Mesh


class StudyTests(unittest.TestCase):
    def test_both_stairs_start_at_the_passage_floor(self):
        for detail in (False, True):
            mesh = Mesh()
            passage(Frame(mesh, detail, 0, 0, 0))
            # Top faces of the two first treads abut the 19.24-unit floor slab.
            for sign in (-1, 1):
                heights = [
                    a[1]
                    for a, b, c, _ in mesh.triangles
                    if a[1] == b[1] == c[1] > 0
                    and min(sign * v[2] for v in (a, b, c)) == 9.62
                    and min(a[0], b[0], c[0]) < 0 < max(a[0], b[0], c[0])
                ]
                self.assertEqual(heights, [1.53, 1.53])

    def test_sculpture_and_pool_leave_the_plaza_at_the_original_anchor(self):
        for detail in (False, True):
            expected, actual = Mesh(), Mesh()
            sculpture(Frame(expected, detail, 291, 458, 0.035).at(0, 76.45))
            spring_fruit(actual, detail)
            square = Mesh()
            plaza(Frame(square, detail, 291, 458, 0.035))
            self.assertFalse(set(actual.triangles) & set(square.triangles))
            self.assertTrue(expected.triangles)
            self.assertTrue(Counter(expected.triangles) <= Counter(actual.triangles))
