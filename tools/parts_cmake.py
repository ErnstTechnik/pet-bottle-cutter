#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""parts_cmake.py -- what CMake needs to know about the parts, from model/part_deps.toml: the parts, the pieces of the parameter file each one reads, the code that builds it.

Prints CMake code (CMakeLists.txt includes it at configure time): BC_PARTS, BC_PIECES, and for each part BC_PART_<name>_PIECES and BC_PART_<name>_CODE (absolute paths)."""
import argparse
import glob
import os
import sys
import tomllib

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, epilog="Exit status: 0 = done; 1 = a declared code file does not exist.")
    ap.add_argument("--deps", default=os.path.join(REPO, "model", "part_deps.toml"), help="the declarations (default: model/part_deps.toml)")
    args = ap.parse_args(argv)
    with open(args.deps, "rb") as handle:
        data = tomllib.load(handle)
    common = data["common"]["code"]
    out = []
    pieces = set()
    for name, part in sorted(data["part"].items()):
        files = []
        for pattern in common + part["code"]:
            found = sorted(glob.glob(os.path.join(REPO, pattern)))
            if not found:
                print("parts_cmake.py: no file matches '%s' (part %s)" % (pattern, name), file=sys.stderr)
                return 1
            files += found
        pieces.update(part["pieces"])
        out.append("set(BC_PART_%s_PIECES %s)" % (name, ";".join(part["pieces"])))
        out.append("set(BC_PART_%s_CODE \"%s\")" % (name, ";".join(sorted(set(files)))))
    out.insert(0, "set(BC_PARTS %s)" % ";".join(sorted(data["part"])))
    out.insert(1, "set(BC_PIECES %s)" % ";".join(sorted(pieces)))
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
