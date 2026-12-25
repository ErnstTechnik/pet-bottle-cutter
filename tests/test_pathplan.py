import math
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from cadlib import pathplan  # noqa: E402


def arc(cx, cy, r, a0, a1, n=60):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


class PathTests(unittest.TestCase):
    def test_length_and_point(self):
        p = pathplan.Path([(0, 0), (3, 0), (3, 4)])
        self.assertAlmostEqual(p.length, 7.0)
        self.assertEqual(p.at(1.5), (1.5, 0.0))
        self.assertAlmostEqual(p.at(5.0)[1], 2.0)
        self.assertEqual(p.at(-1.0), (0.0, 0.0))          # clamped
        self.assertEqual(p.at(99.0), (3.0, 4.0))

    def test_needs_two_points(self):
        with self.assertRaises(ValueError):
            pathplan.Path([(0, 0)])

    def test_heading(self):
        p = pathplan.Path([(0, 0), (10, 0)])
        self.assertAlmostEqual(p.heading(5.0, 1.0), 0.0)
        q = pathplan.Path([(0, 0), (0, 10)])
        self.assertAlmostEqual(q.heading(5.0, 1.0), math.pi / 2)

    def test_corner_of_an_L(self):
        p = pathplan.Path([(0, 0), (10, 0), (10, 10)])
        corners = p.corners(apart=2.0)                      # a sharp corner is seen over about 1.5 mm: asked once only with apart = 2
        self.assertEqual(len(corners), 1)
        # it is reported where it is first seen, up to 0.75 mm BEFORE the corner (a known inexactness, kept so that the parts do not change; see TODO.md)
        self.assertGreater(corners[0], 9.0)
        self.assertLessEqual(corners[0], 10.0)

    def test_default_apart_reports_a_sharp_corner_twice(self):
        self.assertEqual(len(pathplan.Path([(0, 0), (10, 0), (10, 10)]).corners()), 2)     # the reason why the callers pass apart = 2

    def test_no_corner_on_a_smooth_arc_or_a_line(self):
        self.assertEqual(pathplan.Path(arc(0, 0, 18, 0, 90, 200)).corners(), [])
        self.assertEqual(pathplan.Path([(0, 0), (50, 0)]).corners(), [])

    def test_two_corners_of_the_flank_of_the_base(self):
        # a flat, an arc that rises 4 mm and comes back (the recess of the coin), a flat: two corners of about 50 degrees
        flat1 = [(x, 0.0) for x in range(0, 14)]
        bump = [(14 + 1.0 * i, 0.0) for i in range(0, 1)] + [(14 + 18 * t / 20.0, 4.0 * math.sin(math.pi * t / 20.0)) for t in range(0, 21)]
        flat2 = [(32 + x, 0.0) for x in range(0, 14)]
        p = pathplan.Path(flat1 + bump[1:] + flat2)
        found = p.corners(angle=20.0, apart=2.0)
        self.assertEqual(len(found), 2)

    def test_part_keeps_the_points_between(self):
        p = pathplan.Path([(0, 0), (4, 0), (8, 0), (12, 0)])
        q = pathplan.Path(p.part(3.0, 9.0))
        self.assertAlmostEqual(q.length, 6.0)
        self.assertEqual(q.pts[0], (3.0, 0.0))
        self.assertEqual(q.pts[-1], (9.0, 0.0))
        self.assertEqual(len(q.pts), 4)                    # the two ends and the points at 4 and 8


class PositionTests(unittest.TestCase):
    def test_centred(self):
        c = pathplan.centred_positions([2.0, 2.0, 2.0], 1.0, 20.0)
        self.assertAlmostEqual(c[1], 10.0)                  # the middle letter is on the middle of the path
        self.assertAlmostEqual(c[1] - c[0], 3.0)            # advance + gap
        self.assertAlmostEqual((c[0] - 1.0) + (c[2] + 1.0), 20.0)       # as much room on each side

    def test_too_long(self):
        with self.assertRaises(ValueError):
            pathplan.centred_positions([5.0, 5.0], 1.0, 10.0)

    def test_exactly_fits(self):
        c = pathplan.centred_positions([5.0, 5.0], 1.0, 11.0)
        self.assertAlmostEqual(c[0], 2.5)

    def test_one_letter(self):
        self.assertEqual(pathplan.centred_positions([3.0], 0.5, 9.0), [4.5])


class StretchTests(unittest.TestCase):
    def test_margins_only_at_the_corners(self):
        s = pathplan.stretches(50.0, [14.0, 35.0], 0.5)
        self.assertEqual(s, [(0.0, 13.5), (14.5, 34.5), (35.5, 50.0)])

    def test_no_corner_one_stretch(self):
        self.assertEqual(pathplan.stretches(20.0, [], 0.5), [(0.0, 20.0)])


class SideRunTests(unittest.TestCase):
    # a closed outline: a rectangle 20 x 10 centred on the origin, points every mm, walked counter-clockwise from the middle of the front (-Y) side
    outline = ([(x, -5.0) for x in range(0, 11)] + [(10.0, y) for y in range(-4, 5)] + [(x, 5.0) for x in range(10, -11, -1)] +
               [(-10.0, y) for y in range(4, -5, -1)] + [(x, -5.0) for x in range(-10, 0)])

    def test_front_reads_left_to_right(self):
        run = pathplan.side_run(self.outline, "-Y", -8.0, 8.0, 3.0)
        xs = [x for x, _ in run]
        self.assertEqual(xs, sorted(xs))
        self.assertEqual((min(xs), max(xs)), (-8.0, 8.0))
        self.assertTrue(all(y == -5.0 for _, y in run))
        self.assertEqual(len(run), 17)                       # the run wraps round the start of the list and is whole

    def test_back_reads_right_to_left(self):
        run = pathplan.side_run(self.outline, "+Y", -8.0, 8.0, 3.0)
        xs = [x for x, _ in run]
        self.assertEqual(xs, sorted(xs, reverse=True))
        self.assertTrue(all(y == 5.0 for _, y in run))

    def test_no_flank(self):
        with self.assertRaises(ValueError):
            pathplan.side_run(self.outline, "-Y", 50.0, 60.0, 3.0)

    def test_the_notch_of_the_slot_is_left_out(self):
        front = [(float(x), -5.0) for x in range(-10, -2)] + [(-2.0, -1.0), (0.0, -1.0), (2.0, -1.0)] + [(float(x), -5.0) for x in range(3, 11)]
        closed = front + [(10.0, float(y)) for y in range(-4, 5)] + [(float(x), 5.0) for x in range(10, -11, -1)] + [(-10.0, float(y)) for y in range(4, -5, -1)]
        run = pathplan.side_run(closed, "-Y", -9.0, 9.0, 3.0)
        self.assertTrue(all(y == -5.0 for _, y in run))
        self.assertEqual(len(run), 7)                        # one of the two runs either side of the notch (X -9 .. -3 or 3 .. 9), never both


if __name__ == "__main__":
    unittest.main()
