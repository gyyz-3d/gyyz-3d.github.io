"""Check the shared school name and both flag platforms at both levels of detail."""

import unittest

from facade import Frame
from guanshanhu.building_names import SCHOOL_GLYPHS, SCHOOL_NAME, roof_name
from guanshanhu.school_flag import (
    ENGLISH,
    INK,
    RED,
    WHITE,
    crest,
    print_faces,
)
from guanshanhu.sports import Frame as TrackFrame
from guanshanhu.sports import track_flag
from guanshanhu.square import flag_platform
from mesh import Mesh


class SchoolFlagTests(unittest.TestCase):
    def test_flag_and_roof_share_the_simplified_final_character(self):
        self.assertEqual(SCHOOL_NAME, "貴陽第一中学")
        self.assertEqual(len(SCHOOL_GLYPHS[SCHOOL_NAME[-1]]), 8)

    def test_roof_preserves_six_separate_letters_and_two_smaller_marks(self):
        for detail in (False, True):
            mesh = Mesh()
            roof_name(Frame(mesh, detail, 0, 0, 0))
            # Only count gaps wider than a post and the space around it.
            # The overview omits the crossbars connecting individual posts.
            spans = []
            for a, b, c, _ in mesh.triangles:
                left, _, right = sorted((a[0], b[0], c[0]))
                spans.append((left, right, max(a[1], b[1], c[1])))
            tops = []
            end = float("-inf")
            for left, right, top in sorted(spans):
                if left - end > 0.25:
                    tops.append(top)
                else:
                    tops[-1] = max(tops[-1], top)
                end = max(end, right)
            self.assertEqual(len(tops), 8)
            self.assertEqual(tops[0], max(tops))
            self.assertEqual(tops[3], min(tops[:6]))
            self.assertLess(max(tops[6:]), tops[3])

    def test_crest_and_bilingual_wordmark_fit_the_white_panel(self):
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
