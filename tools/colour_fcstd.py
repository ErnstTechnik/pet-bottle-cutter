#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""colour_fcstd.py -- gives the colours, the groups and a table of the parameters to the .FCStd that the headless build wrote.

FreeCAD without its interface (freecad.cmd) cannot store the colours of the objects in a .FCStd; only the interface can. This tool runs the interface on an OFFSCREEN display
(QT_QPA_PLATFORM=offscreen: no window, no screen needed) with model/fc_colour.py: the parts in two groups (Printed_parts, Hardware_and_illustration), each object in its
colour, the bottle wall transparent, and a read-only spreadsheet `Parameters` (the values of this build and where each comes from). `--verify` opens the file the same way and
reads the colours back."""
import argparse
import json
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "model"))
import colours  # noqa: E402  (pure Python)


def run(fcstd, mode, sets, timeout):
    report = fcstd + ".colour.json"
    if os.path.exists(report):
        os.remove(report)                                   # a stale report must never pass for a new one
    env = dict(os.environ, BC_REPO=REPO, BC_FCSTD=fcstd, BC_MODE=mode, BC_SETS="\n".join(sets), BC_REPORT=report, QT_QPA_PLATFORM="offscreen", PYTHONDONTWRITEBYTECODE="1",
               QT_LOGGING_RULES="*.warning=false")            # a Qt warning while FreeCAD shows a notification deadlocks it (docs/Findings.md F-025)
    gui = os.environ.get("FREECAD_GUI", "freecad")
    try:
        proc = subprocess.run([gui, os.path.join(REPO, "model", "fc_colour.py")], env=env, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        return None, "'%s' not found (set FREECAD_GUI: the FreeCAD interface, not freecad.cmd)" % gui
    except subprocess.TimeoutExpired:
        return None, "the FreeCAD interface did not finish within %d s" % timeout
    if not os.path.exists(report):
        return None, "the FreeCAD interface wrote no report (exit %s):\n%s" % (proc.returncode, (proc.stdout + proc.stderr)[-800:])
    with open(report) as handle:
        data = json.load(handle)
    os.remove(report)
    return data, data.get("error")


def judge(data):
    """The problems found by reading the colours back (a list of texts; empty = the file is as it must be)."""
    problems = []
    if sorted(data.get("groups", [])) != ["Hardware_and_illustration", "Printed_parts"]:
        problems.append("the groups are %s" % data.get("groups"))
    if data.get("spreadsheet") != ["Parameters"]:
        problems.append("the table of the parameters is missing (%s)" % data.get("spreadsheet"))
    if not data.get("colours"):
        problems.append("no object found")
    for name, rgb in data.get("colours", {}).items():
        want = [round(c, 3) for c in colours.colour_of(name)]
        if any(abs(a - b) > 0.003 for a, b in zip(rgb, want)):
            problems.append("%s is %s, it must be %s" % (name, rgb, want))
    for name, percent in colours.TRANSPARENT.items():
        if name in data.get("colours", {}) and data.get("transparency", {}).get(name) != percent:
            problems.append("%s is %s %% transparent, it must be %d %%" % (name, data.get("transparency", {}).get(name, 0), percent))
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit status: 0 = done; 1 = failed (the file is left as it was, without colours); 2 = usage error.\n"
                                        "Example:  tools/colour_fcstd.py out/model/PETBottleCutter.FCStd        tools/colour_fcstd.py --verify out/model/PETBottleCutter.FCStd\n"
                                        "Environment: FREECAD_GUI, the FreeCAD interface (default: freecad). It needs no screen.")
    ap.add_argument("fcstd", help="the .FCStd file written by the build")
    ap.add_argument("--verify", action="store_true", help="read the colours back instead of writing them")
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="K=V", help="the overrides of the build, so that the table shows the values of this build")
    ap.add_argument("--timeout", type=int, default=180, help="seconds before giving up (default 180)")
    args = ap.parse_args(argv)
    if not os.path.exists(args.fcstd):
        print("colour_fcstd.py: %s not found" % args.fcstd, file=sys.stderr)
        return 2
    data, error = run(os.path.abspath(args.fcstd), "verify" if args.verify else "colour", args.sets, args.timeout)
    if error:
        print("colour_fcstd.py: %s" % error, file=sys.stderr)
        return 1
    if args.verify:
        print("groups: %s; spreadsheet: %s" % (", ".join(data["groups"]), ", ".join(data["spreadsheet"])))
        for name, rgb in sorted(data["colours"].items()):
            print("%-14s %s%s" % (name, rgb, "  transparency %d %%" % data["transparency"][name] if name in data["transparency"] else ""))
        problems = judge(data)
        for text in problems:
            print("PROBLEM %s" % text, file=sys.stderr)
        if problems:
            return 1
        print("the colours, the groups and the table of the parameters are as they must be")
    else:
        print("colour_fcstd: %d objects coloured and grouped, %d parameters in the table" % (data["objects"], data["parameters"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
