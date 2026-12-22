"""Remove triangles completely enclosed by a single opaque box in this mesh."""

from math import cos, floor, sin

from mesh import Mesh


class SolidMesh(Mesh):
    # A coarse horizontal grid bounds the number of boxes tested per face.
    CELL = 6

    def __init__(self):
        super().__init__()
        self.cells = {}

    def box(self, x, y, z, w, h, d, color, yaw=0, *, cap_top=True, cap_bottom=True):
        super().box(x, y, z, w, h, d, color, yaw, cap_top=cap_top, cap_bottom=cap_bottom)
        if not (cap_top and cap_bottom):
            return
        c, s = cos(yaw), sin(yaw)
        dx = (abs(w * c) + abs(d * s)) / 2
        dz = (abs(w * s) + abs(d * c)) / 2
        solid = (x, y, z, c, s, w / 2, h / 2, d / 2)
        for i in range(floor((x - dx) / self.CELL), floor((x + dx) / self.CELL) + 1):
            for j in range(floor((z - dz) / self.CELL), floor((z + dz) / self.CELL) + 1):
                self.cells.setdefault((i, j), []).append(solid)

    def hidden(self, a, b, c):
        # If a convex box contains the triangle it also contains vertex a.
        # Test all vertices in its local axes. Preserve boundary faces and
        # allow for 16-bit position quantization at campus scale.
        cell = floor(a[0] / self.CELL), floor(a[2] / self.CELL)
        for x, y, z, co, si, u, v, w in self.cells.get(cell, ()):
            for px, py, pz in (a, b, c):
                if (
                    abs(py - y) >= v - 0.015
                    or abs((px - x) * co + (pz - z) * si) >= u - 0.015
                    or abs((pz - z) * co - (px - x) * si) >= w - 0.015
                ):
                    break
            else:
                return True
        return False

    def prune(self):
        self.triangles = [face for face in self.triangles if not self.hidden(*face[:3])]
        self.cells.clear()
