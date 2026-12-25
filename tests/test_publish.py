# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The publication tools: what is left out of the public copy, what becomes of the links, and what is refused in a published file."""
import os
import struct
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_outputs              # noqa: E402
import export_public              # noqa: E402


class Publish(unittest.TestCase):
    def test_the_internal_notes_are_left_out(self):
        for name in ("CLAUDE.md", "TODO.md", "docs/bench/Bench-Status.md", "docs/design-notes/DN-001.md", "requirements/Traceability.md"):
            self.assertTrue(export_public.internal(name), name)
        for name in ("README.md", "docs/Design.md", "requirements/details/DET-Base.md", "model/parameters.toml"):
            self.assertFalse(export_public.internal(name), name)

    def test_a_link_to_an_internal_note_becomes_its_label(self):
        text = "see [DN-005](../../docs/design-notes/DN-005.md#x), [`TODO.md`](../../TODO.md) and [the glossary](../Glossary.md), [web](https://example.org/TODO.md)"
        self.assertEqual(export_public.unlink_internal(text, "requirements/details/DET-Base.md"),
                         "see DN-005, `TODO.md` and [the glossary](../Glossary.md), [web](https://example.org/TODO.md)")

    def test_a_home_path_and_a_picture_with_text_are_refused(self):
        path = "/" + "home/somebody/x"
        self.assertTrue(check_outputs.scan_data("a.stl", path.encode(), ["/" + "home/"]))
        chunk = struct.pack(">I", 3) + b"tEXt" + b"a\x00b" + b"\x00\x00\x00\x00"
        self.assertEqual(check_outputs.picture_metadata(b"\x89PNG\r\n\x1a\n" + chunk), ["PNG chunk tEXt"])


if __name__ == "__main__":
    unittest.main()
