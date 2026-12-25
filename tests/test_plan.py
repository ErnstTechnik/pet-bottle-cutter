import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import plan  # noqa: E402

ROLLERS = [(0.0, +1), (38.0, -1)]


class EarTests(unittest.TestCase):
    def test_centres(self):
        c = plan.ear_centres(ROLLERS, 26.0, 40.0)
        self.assertEqual(len(c), 4)
        self.assertAlmostEqual(c[0][0], -26.0 * math.cos(math.radians(40)))          # central roller: the ears are on its outward side, -X
        self.assertAlmostEqual(c[0][1], 26.0 * math.sin(math.radians(40)))
        self.assertAlmostEqual(c[1][1], -c[0][1])                                    # +Y then -Y
        self.assertAlmostEqual(c[2][0], 38.0 + 26.0 * math.cos(math.radians(40)))    # the other roller: +X
        for (x, y), cx in zip(c, (0.0, 0.0, 38.0, 38.0)):
            self.assertAlmostEqual(math.hypot(x - cx, y), 26.0)

    def test_symmetric_about_the_slot_and_the_axes(self):
        c = plan.ear_centres(ROLLERS, 26.0, 40.0)
        for (x, y), (x2, y2) in ((c[0], c[2]), (c[1], c[3])):
            self.assertAlmostEqual(x + x2, 38.0)                                     # mirror images about X = 19
            self.assertAlmostEqual(y, y2)

    def test_lug_band(self):
        corners = plan.lug_band(0.0, (-20.0, 16.0), 18.0, 7.5)
        self.assertEqual(len(corners), 4)
        outer = [corners[1], corners[2]]
        self.assertAlmostEqual(math.hypot(outer[0][0] - outer[1][0], outer[0][1] - outer[1][1]), 15.0)     # as wide as the ear
        for x, y in (corners[0], corners[3]):
            self.assertLess(math.hypot(x, y), 18.0)                                  # the inner corners are inside the outline of the roller
        self.assertAlmostEqual((outer[0][0] + outer[1][0]) / 2.0, -20.0)             # the outer end is centred on the ear
        self.assertAlmostEqual((outer[0][1] + outer[1][1]) / 2.0, 16.0)

    def test_junction_points_are_on_the_circle_and_the_band_sides(self):
        pts = plan.junction_points(0.0, (-20.0, 16.0), 18.0, 7.5)
        for x, y in pts:
            self.assertAlmostEqual(math.hypot(x, y), 18.0)
        self.assertAlmostEqual(math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]), 15.0)


class CountersinkTests(unittest.TestCase):
    def test_the_present_values(self):
        hole, top, depth = plan.countersink(4.0, 0.1, 7.9, 0.3, 90.0)
        self.assertAlmostEqual(hole, 4.1)
        self.assertAlmostEqual(top, 8.2)
        self.assertAlmostEqual(depth, 2.05)

    def test_a_sharper_head_is_deeper(self):
        self.assertAlmostEqual(plan.countersink(4.0, 0.1, 7.9, 0.3, 60.0)[2], 2.05 / math.tan(math.radians(30)))

    def test_refusals(self):
        with self.assertRaises(ValueError):
            plan.countersink(4.0, 0.1, 7.9, 0.3, 0.0)
        with self.assertRaises(ValueError):
            plan.countersink(4.0, 0.1, 7.9, 0.3, 180.0)
        with self.assertRaises(ValueError):
            plan.countersink(8.0, 0.1, 7.9, 0.0, 90.0)             # the cone is not wider than the passage


class HoleTests(unittest.TestCase):
    def test_axes(self):
        self.assertEqual(plan.axis_holes(ROLLERS), [(0.0, 0.0), (38.0, 0.0)])

    def test_pins_on_both_sides(self):
        self.assertEqual(plan.pin_holes(ROLLERS, 10.0, True), [(0.0, 10.0), (0.0, -10.0), (38.0, 10.0), (38.0, -10.0)])

    def test_pins_on_one_side(self):
        self.assertEqual(plan.pin_holes(ROLLERS, 10.0, False), [(0.0, 10.0), (38.0, 10.0)])


class BandTests(unittest.TestCase):
    def test_the_flank_band(self):
        low, high = plan.mark_band(10.0, 1.0, 1.7, 0.5, 1.67)
        self.assertAlmostEqual(low, -9.0)
        self.assertAlmostEqual(high, -1.7 + 0.835 - 1.0)             # under the top of the ring, a margin short of it
        self.assertGreater(high, low)


class RiserTests(unittest.TestCase):
    def test_heights(self):
        self.assertEqual(plan.riser_height(0, 2.0), 0.0)
        self.assertEqual(plan.riser_height(10.0, 2.0), 10.0)
        self.assertEqual(plan.riser_height(2.0, 2.0), 2.0)

    def test_between_zero_and_the_least_is_refused(self):
        for h in (0.5, 1.0, 1.99):
            with self.assertRaises(ValueError):
                plan.riser_height(h, 2.0)

    def test_screw_length(self):
        self.assertEqual(plan.screw_length(7.0, 10.0, 15.0), 32.0)
        self.assertEqual(plan.screw_length(7.0, 0.0, 15.0), 22.0)


class StlTests(unittest.TestCase):
    def test_deviation(self):
        self.assertAlmostEqual(plan.stl_deviation(99.0, 100.0), 1.0)
        self.assertAlmostEqual(plan.stl_deviation(101.0, 100.0), 1.0)


if __name__ == "__main__":
    unittest.main()
