"""Check both flag platforms at both levels of detail."""

import unittest

from facade import Frame
from guanshanhu.school_flag import (
    ENGLISH,
    INK,
    RED,
    ROOF_NAME,
    WHITE,
    crest,
    print_faces,
)
from guanshanhu.sports import Frame as TrackFrame
from guanshanhu.sports import track_flag
from guanshanhu.square import flag_platform
from mesh import Mesh


class SchoolFlagTests(unittest.TestCase):
    def test_crest_and_bilingual_wordmark_fit_the_white_panel(self):
        self.assertEqual(ROOF_NAME, "貴陽第一中學")
        self.assertEqual(ENGLISH, "Guiyang No. 1 High School")
        left = [p for face in crest() for p in face]
        right = [p for face in print_faces()[len(crest()) :] for p in face]
        self.assertLess(max(x for x, _ in left), min(x for x, _ in right))
        self.assertTrue(all(0 < x < 600 and 68 < y < 342 for x, y in left + right))

    def test_each_mast_has_two_red_borders_and_a_printed_white_field(self):
        for detail in (False, True):
            plaza, track = Mesh(), Mesh()
            flag_platform(Frame(plaza, detail, 0, 0, 0))
            track_flag(TrackFrame(track, 0, 0), detail)
            for mesh, spacing in ((plaza, 2.15), (track, 3.1)):
                for i in (-1, 0, 1):
                    with self.subTest(detail=detail, spacing=spacing, mast=i):
                        start = spacing * i
                        # Cross-section at the hoist, from the lowest stripe up.
                        bands = set()
                        ink_faces = 0
                        for a, b, c, color in mesh.triangles:
                            if not start < a[0] < start + spacing or a[1] < 12:
                                continue
                            if color == INK:
                                ink_faces += 1
                            elif color in (RED, WHITE):
                                self.assertLess(max(a[0], b[0], c[0]), start + spacing - 0.07)
                                edge = [y for x, y, _ in (a, b, c) if x < start + 0.07]
                                if len(edge) == 2:
                                    bands.add((min(edge), color))
                        self.assertEqual([color for _, color in sorted(bands)], [RED, WHITE, RED])
                        self.assertGreater(ink_faces, 0)
                        if detail:
                            self.assertEqual(ink_faces, 2 * sum(len(face) - 2 for face in print_faces()))


if __name__ == "__main__":
    unittest.main()
