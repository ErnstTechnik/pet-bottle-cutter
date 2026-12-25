# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The table of the dimensions and the drawing: their numbers, and the committed documents against the parameters."""
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [os.path.join(ROOT, "lib"), os.path.join(ROOT, "model"), os.path.join(ROOT, "tools")]
import report                      # noqa: E402
import report_dimensions           # noqa: E402
from cadlib import params as cparams   # noqa: E402

PARAMS = os.path.join(ROOT, "model", "parameters.toml")


class Report(unittest.TestCase):
    def test_overall_sizes_are_those_measured_on_the_built_model(self):
        v = report.values(cparams.load(PARAMS))
        # measured on the solids by tools/build_model.sh: Base 92.84 x 48.43 mm, knobs 12.0, spacers 8.3, tops 8.0
        self.assertAlmostEqual(v["base_length"], 92.84, delta=0.05)
        self.assertAlmostEqual(v["base_width"], 48.43, delta=0.05)
        self.assertAlmostEqual(v["height"], 38.3, places=6)
        self.assertAlmostEqual(v["screw_length"], 32.0, places=6)

    def test_an_override_changes_the_derived_values(self):
        v = report.values(cparams.load(PARAMS, {"strip.width": "6.0", "riser.height": "0"}))
        self.assertAlmostEqual(v["height"], 36.3, places=6)
        self.assertAlmostEqual(v["screw_length"], 22.0, places=6)

    def test_every_tagged_configured_row_says_its_tag(self):
        tables = report.dimensions(cparams.load(PARAMS), report.tags(PARAMS))
        missing = [row[0] for _, rows in tables for row in rows if row[2] == "configured" and "[" not in row[3]]
        self.assertEqual(missing, [])

    def test_the_committed_documents_match_the_parameters(self):
        for name, text in report_dimensions.documents(PARAMS, {}).items():
            with open(os.path.join(ROOT, "docs", name), encoding="utf-8") as handle:
                self.assertEqual(handle.read(), text, "docs/%s is out of date: run tools/report_dimensions.py" % name)


if __name__ == "__main__":
    unittest.main()
