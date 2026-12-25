import importlib.util
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "model"))
import colours  # noqa: E402

spec = importlib.util.spec_from_file_location("colour_fcstd", os.path.join(REPO, "tools", "colour_fcstd.py"))
colour_fcstd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(colour_fcstd)


class ColourTests(unittest.TestCase):
    def test_a_part_is_found_by_the_start_of_its_name(self):
        self.assertEqual(colours.colour_of("Spacer_C"), colours.COLOURS["Spacer"])
        self.assertEqual(colours.colour_of("Riser"), colours.COLOURS["Riser"])        # the riser has its own colour, not the hardware's
        self.assertNotEqual(colours.colour_of("Riser"), colours.HARDWARE)

    def test_the_hardware(self):
        for name in ("Rod", "Nut_top_0", "Pin_38", "Bolt_38"):
            self.assertEqual(colours.colour_of(name), colours.HARDWARE)

    def test_every_printed_part_has_a_colour_of_its_own(self):
        printed = ["Base", "Riser", "Spacer_C", "Top_C", "Knob_C", "StopDisc"]
        self.assertEqual(len({colours.colour_of(n) for n in printed}), len(printed))


class VerifyTests(unittest.TestCase):
    good = {"groups": ["Printed_parts", "Hardware_and_illustration"], "spreadsheet": ["Parameters"],
            "colours": {"Base": [0.75, 0.75, 0.78], "BottleWall": [0.6, 0.85, 0.95]}, "transparency": {"BottleWall": 70}}

    def test_a_good_file(self):
        self.assertEqual(colour_fcstd.judge(self.good), [])

    def test_a_wrong_colour(self):
        bad = dict(self.good, colours={"Base": [0.0, 0.0, 0.0]})
        self.assertTrue(any("Base" in p for p in colour_fcstd.judge(bad)))

    def test_no_groups_or_no_table(self):
        self.assertTrue(colour_fcstd.judge(dict(self.good, groups=[])))
        self.assertTrue(colour_fcstd.judge(dict(self.good, spreadsheet=[])))

    def test_the_bottle_wall_must_be_transparent(self):
        self.assertTrue(colour_fcstd.judge(dict(self.good, transparency={})))

    def test_no_object(self):
        self.assertTrue(colour_fcstd.judge(dict(self.good, colours={})))


class InterfaceTests(unittest.TestCase):
    def test_the_interface_runs_with_qt_warnings_silenced(self):
        with mock.patch.object(colour_fcstd.subprocess, "run", side_effect=FileNotFoundError) as run:
            colour_fcstd.run("unused.FCStd", "verify", [], 1)
        env = run.call_args.kwargs["env"]
        self.assertEqual(env["QT_LOGGING_RULES"], "*.warning=false")          # without it the interface can deadlock (F-025)
        self.assertEqual(env["QT_QPA_PLATFORM"], "offscreen")


if __name__ == "__main__":
    unittest.main()
