#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""split_params.py -- the pieces of model/parameters.toml, as files that change only when a VALUE of their piece changes.

A piece is a section of the parameter file (the sections of `details` are split: details.base, details.spacer ...). Each piece is written to <out>/<piece>.json, in a
fixed form, and only if its content differs from the file already there: editing a comment, the order of the keys or another piece changes no file. The build targets
of the parts depend on the pieces they read, so that a change rebuilds only the parts it concerns (REQ-BottleCutter-F-Build-0015)."""
import argparse
import json
import os
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "lib"))
from cadlib import params  # noqa: E402


def pieces_of(data):
    """{piece: values} from the parsed parameter file."""
    pieces = {}
    for section, value in data.items():
        if section in ("details",) and isinstance(value, dict):
            for sub, values in value.items():
                pieces["%s.%s" % (section, sub)] = values
        else:
            pieces[section] = value
    return pieces


def write_if_changed(path, content):
    if os.path.exists(path):
        with open(path) as handle:
            if handle.read() == content:
                return False
    with open(path, "w") as handle:
        handle.write(content)
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit status: 0 = done; 1 = the parameter file or an override is bad. Example:  tools/split_params.py --out build/params --set strip.width=6")
    ap.add_argument("--out", default=os.path.join(REPO, "build", "params"), help="where the pieces go (default: build/params)")
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="K=V", help="an override, as for build_model.sh (a TOML value); it changes the pieces")
    ap.add_argument("--params", default=os.path.join(REPO, "model", "parameters.toml"), help="the parameter file")
    args = ap.parse_args(argv)
    overrides = {}
    for item in args.sets:
        key, _, value = item.partition("=")
        overrides[key.strip()] = value.strip()
    try:
        p = params.load(args.params, overrides)
    except params.ParameterError as exc:
        print("split_params.py: %s" % exc, file=sys.stderr)
        return 1
    os.makedirs(args.out, exist_ok=True)
    changed = []
    for piece, values in sorted(pieces_of(p.as_dict()).items()):
        if write_if_changed(os.path.join(args.out, piece + ".json"), json.dumps(values, indent=1, sort_keys=True) + "\n"):
            changed.append(piece)
    print("split_params: %d piece(s) changed%s" % (len(changed), ": " + ", ".join(changed) if changed else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
