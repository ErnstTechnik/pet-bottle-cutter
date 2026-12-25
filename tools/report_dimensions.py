#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""report_dimensions.py -- writes the table of the dimensions and their drawing, without FreeCAD.

usage: report_dimensions.py [-h] [--params FILE] [--set SECTION.KEY=VALUE ...] [--out DIR] [--check]
Writes Dimensions.md and images/dimensions.svg in DIR (default: docs, the committed ones). --check writes nothing and fails if they differ.
Exit status: 0; 1 = --check found a difference; 2 = a bad parameter file or an unbuildable combination.
Example:  tools/report_dimensions.py --set strip.width=6 --out out/width6
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [os.path.join(ROOT, "lib"), os.path.join(ROOT, "model"), os.path.join(ROOT, "tools")]
import draw_dimensions            # noqa: E402
import report                     # noqa: E402
from cadlib import params as cparams   # noqa: E402


def documents(path, overrides):
    """{relative name: text} of the documents for the parameter file `path`."""
    p = cparams.load(path, overrides)
    return {"Dimensions.md": report.markdown(report.dimensions(p, report.tags(path))), os.path.join("images", "dimensions.svg"): draw_dimensions.svg(p)}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Writes the table of the dimensions and their drawing.", epilog="Exit status: 0 done, 1 differs, 2 bad input.\nExample:  tools/report_dimensions.py --set strip.width=6 --out out/width6", formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--params", default=os.path.join(ROOT, "model", "parameters.toml"), metavar="FILE")
    ap.add_argument("--set", action="append", default=[], metavar="SECTION.KEY=VALUE", help="override a parameter (a TOML value)")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs"), help="where Dimensions.md and images/dimensions.svg go (default: docs)")
    ap.add_argument("--check", action="store_true", help="write nothing; fail if the files in --out differ")
    args = ap.parse_args(argv)
    try:
        docs = documents(args.params, dict(item.split("=", 1) for item in args.set if "=" in item))
    except (cparams.ParameterError, ValueError, OSError) as exc:
        print("report_dimensions.py: %s" % exc, file=sys.stderr)
        return 2
    differ = []
    for name, text in docs.items():
        target = os.path.join(args.out, name)
        if args.check:
            old = open(target, encoding="utf-8").read() if os.path.exists(target) else None
            if old != text:
                differ.append(target)
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(text)
        print(target)
    for target in differ:
        print("report_dimensions.py: %s does not match the parameters: run tools/report_dimensions.py" % target, file=sys.stderr)
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main())
