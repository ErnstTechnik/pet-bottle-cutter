import importlib.util
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(REPO, "lib"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(REPO, path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


split = load("split_params", "tools/split_params.py")
build_part = load("build_part", "tools/build_part.py")


class PieceTests(unittest.TestCase):
    def test_a_section_is_a_piece_and_details_are_split(self):
        pieces = split.pieces_of({"base": {"a": 1}, "details": {"base": {"b": 2}, "top": {"c": 3}}, "coins": {"eur_5c": {"d": 4}}})
        self.assertEqual(sorted(pieces), ["base", "coins", "details.base", "details.top"])
        self.assertEqual(pieces["details.base"], {"b": 2})

    def test_a_piece_file_is_written_only_when_it_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "x.json")
            self.assertTrue(split.write_if_changed(path, "1\n"))
            self.assertFalse(split.write_if_changed(path, "1\n"))
            self.assertTrue(split.write_if_changed(path, "2\n"))

    def test_the_real_file_splits_into_the_pieces_the_parts_declare(self):
        common, parts = build_part.deps()
        from cadlib import params
        data = params.load(os.path.join(REPO, "model", "parameters.toml")).as_dict()
        have = set(split.pieces_of(data))
        for name, part in parts.items():
            self.assertTrue(set(part["pieces"]) <= have, "part %s declares a piece that does not exist: %s" % (name, sorted(set(part["pieces"]) - have)))


class DependencyFileTests(unittest.TestCase):
    def test_every_declared_code_file_exists(self):
        common, parts = build_part.deps()
        for name, part in parts.items():
            for pattern in common + part["code"]:
                self.assertTrue(build_part.glob.glob(os.path.join(REPO, pattern)), "part %s: no file matches %s" % (name, pattern))

    def test_the_nine_parts(self):
        _, parts = build_part.deps()
        self.assertEqual(sorted(parts), ["Base", "Knob_C", "Knob_O", "Riser", "Spacer_C", "Spacer_O", "StopDisc", "Top_C", "Top_O"])


class SignatureTests(unittest.TestCase):
    files = []

    def test_value_of(self):
        data = {"a": {"b": {"c": 3}}}
        self.assertEqual(build_part.value_of(data, "a.b.c"), 3)
        self.assertEqual(build_part.value_of(data, "a.b"), "<table>")
        self.assertEqual(build_part.value_of(data, "a.x"), "<missing>")

    def test_the_signature_follows_the_values_it_reads_only(self):
        reads = ["strip.width", "base.coin"]
        s0 = build_part.signature(self.files, reads, {})
        self.assertEqual(s0, build_part.signature(self.files, reads, {}))                                     # deterministic
        self.assertNotEqual(s0, build_part.signature(self.files, reads, {"strip.width": "6"}))                # a value read changes it
        self.assertEqual(s0, build_part.signature(self.files, reads, {"base.nut_pocket_depth": "5.4"}))       # a value not read does not

    def test_the_signature_follows_the_code(self):
        with tempfile.TemporaryDirectory() as folder:
            f = os.path.join(folder, "code.py")
            open(f, "w").write("x = 1\n")
            s1 = build_part.signature([f], [], {})
            open(f, "w").write("x = 2\n")
            self.assertNotEqual(s1, build_part.signature([f], [], {}))


if __name__ == "__main__":
    unittest.main()
