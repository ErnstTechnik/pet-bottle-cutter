import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mutate", os.path.join(HERE, "..", "tools", "mutate.py"))
mutate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mutate)

OUTPUT = """CHECK PASS Base is one valid solid                                                              solids=1
CHECK WARN Base is not symmetric about the slot plane X = 19                                     asymmetry 970 mm3
CHECK FAIL Riser has the outline of the base                                                     3400 mm2 against 3367 mm2
CHECK PASS Coin recess 1 is open
RESULT: FAIL 1 check(s)
"""


class ParseTests(unittest.TestCase):
    def test_parse_checks(self):
        c = mutate.parse_checks(OUTPUT)
        self.assertEqual(c["Riser has the outline of the base"], "FAIL")
        self.assertEqual(c["Coin recess 1 is open"], "PASS")                 # a check with no detail
        self.assertEqual(len(c), 4)

    def test_refusal(self):
        self.assertEqual(mutate.refusal("x\nRESULT: FAIL ParameterError: riser.height (1) must be 0\n"), "ParameterError: riser.height (1) must be 0")
        self.assertIsNone(mutate.refusal(OUTPUT))


class JudgeTests(unittest.TestCase):
    base = {"Riser has the outline of the base": "PASS"}

    def test_noticed(self):
        status, _ = mutate.judge({"check": "Riser has the outline", "why": "x"}, OUTPUT, self.base)
        self.assertEqual(status, "NOTICED")

    def test_missed_when_the_check_does_not_change(self):
        status, _ = mutate.judge({"check": "Base is one valid", "why": "x"}, OUTPUT, {"Base is one valid solid": "PASS"})
        self.assertEqual(status, "MISSED")

    def test_a_check_that_already_failed_does_not_count(self):
        status, _ = mutate.judge({"check": "Riser has the outline", "why": "x"}, OUTPUT, {"Riser has the outline of the base": "FAIL"})
        self.assertEqual(status, "MISSED")

    def test_bad_when_no_check_matches(self):
        status, _ = mutate.judge({"check": "no such check", "why": "x"}, OUTPUT, self.base)
        self.assertEqual(status, "BAD")

    def test_bad_when_the_build_stopped_before_the_checks(self):
        status, _ = mutate.judge({"check": "Riser", "why": "x"}, "RESULT: FAIL GeometryError: boom\n", self.base)
        self.assertEqual(status, "BAD")

    def test_warn_expected(self):
        status, _ = mutate.judge({"check": "not symmetric", "expect": "WARN", "why": "x"}, OUTPUT, {})
        self.assertEqual(status, "NOTICED")

    def test_refused_expected(self):
        out = "RESULT: FAIL ParameterError: riser.height (1) must be 0 (no riser)\n"
        self.assertEqual(mutate.judge({"check": "riser.height", "expect": "REFUSED", "why": "x"}, out, {})[0], "NOTICED")
        self.assertEqual(mutate.judge({"check": "riser.height", "expect": "REFUSED", "why": "x"}, OUTPUT, {})[0], "MISSED")


if __name__ == "__main__":
    unittest.main()
