import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
sys.path[:0] = [os.path.join(REPO, "lib"), os.path.join(REPO, "model")]
from cadlib import params  # noqa: E402
from layout import Layout  # noqa: E402


class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.p = params.load(os.path.join(REPO, "model", "parameters.toml"))
        self.lay = Layout(self.p)

    def test_the_slot(self):
        self.assertEqual(self.lay.radius, 18.0)
        self.assertEqual(self.lay.slot_x, 19.0)
        self.assertEqual(self.lay.slot_width, 2.0)                       # 38 - 36

    def test_the_stack(self):
        self.assertEqual(self.lay.spacer_height, self.p.strip.width + self.p.strip.height_offset)
        self.assertAlmostEqual(self.lay.top_z0, self.lay.spacer_height + self.lay.recess)
        self.assertGreater(self.lay.stack_top, self.lay.knob_z0)

    def test_the_coin_comes_from_the_catalogue(self):
        self.assertEqual(self.lay.coin_label, "0.05€")
        self.assertAlmostEqual(self.lay.coin_diameter, 21.25 + self.p.base.coin_clearance)
        self.assertAlmostEqual(self.lay.coin_offset_y, self.lay.coin_diameter / 2.0 + self.p.base.coin_gap / 2.0)

    def test_an_unknown_coin_is_refused_with_the_names(self):
        p = params.load(os.path.join(REPO, "model", "parameters.toml"), {"base.coin": '"zloty"'})
        with self.assertRaises(params.ParameterError) as caught:
            Layout(p)
        self.assertIn("eur_5c", str(caught.exception))

    def test_the_inline_variant_changes_the_base_thickness_only(self):
        inline = Layout(params.load(os.path.join(REPO, "model", "parameters.toml"), {"variant.name": '"inline"'}))
        self.assertEqual(inline.variant, "inline")
        self.assertEqual(inline.radius, self.lay.radius)


class ParameterFileTests(unittest.TestCase):
    def test_an_override_of_an_unknown_parameter_is_refused(self):
        with self.assertRaises(params.ParameterError):
            params.load(os.path.join(REPO, "model", "parameters.toml"), {"base.no_such_thing": "1"})

    def test_a_missing_parameter_names_itself(self):
        p = params.load(os.path.join(REPO, "model", "parameters.toml"))
        with self.assertRaises(params.ParameterError) as caught:
            p.base.no_such_thing
        self.assertIn("base.no_such_thing", str(caught.exception))

    def test_positive(self):
        p = params.load(os.path.join(REPO, "model", "parameters.toml"), {"riser.height_min": "0.0"})
        with self.assertRaises(params.ParameterError):
            p.riser.positive("height_min")


class ReadRecorderTests(unittest.TestCase):
    def setUp(self):
        self.p = params.load(os.path.join(REPO, "model", "parameters.toml"))

    def test_records_the_leaves_read(self):
        stop = params.record_reads()
        self.p.base.thickness_standalone
        self.p.details.base.ear_fillet
        reads = stop()
        self.assertEqual(reads, ["base.thickness_standalone", "details.base.ear_fillet"])

    def test_not_recording_by_default_and_stops(self):
        stop = params.record_reads()
        stop()
        self.p.base.thickness_standalone
        stop2 = params.record_reads()
        self.assertEqual(stop2(), [])

    def test_the_names_in_a_section_count(self):
        stop = params.record_reads()
        "eur_5c" in self.p.coins
        self.assertEqual(stop(), ["coins.eur_5c"])

    def test_pieces(self):
        self.assertEqual(params.piece_of("base.thickness_standalone"), "base")
        self.assertEqual(params.piece_of("details.base.ear_fillet"), "details.base")
        self.assertEqual(params.piece_of("coins.eur_5c.diameter"), "coins")


if __name__ == "__main__":
    unittest.main()
