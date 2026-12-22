"""Run with pixi run python -B -m unittest discover -s 3d-render."""

import unittest
from math import pi

from facade import Frame
from guanshanhu.solids import SolidMesh


class OcclusionTests(unittest.TestCase):
    def test_interior_only(self):
        mesh = SolidMesh()
        f = Frame(mesh, True, -6, 12, pi / 3)
        f.box(0, 1, 0, 8, 2, 1, "#654321")
        f.face(0, 1, 0, 4, 1, "#111111")
        f.face(0, 1, 0.5, 4, 1, "#222222")
        f.face(3.8, 1, 0, 1, 1, "#333333")
        f.face(0, 1, 0.49, 4, 1, "#444444")
        expected = mesh.triangles[:12] + mesh.triangles[14:]
        mesh.prune()
        self.assertEqual(mesh.triangles, expected)

    def test_open_box_cannot_hide_geometry(self):
        mesh = SolidMesh()
        mesh.box(0, 2, 0, 8, 4, 4, "#555555", cap_top=False)
        mesh.tri((0, 1, 0), (1, 1, 0), (0, 1, 1), "#ffffff")
        mesh.prune()
        self.assertEqual(len(mesh.triangles), 11)
