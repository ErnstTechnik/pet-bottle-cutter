#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""render_picture.py -- the picture of the assembled tool (docs/images/model.png), drawn from a .FCStd of the build with a depth buffer.

usage: render_picture.py [-h] [--out FILE] FCSTD
The bottle, the strip and the stop disc are left out and the rod is cut short. Build the .FCStd with --set riser.height=0 for the tool without its riser.
Environment: FREECAD_CMD, the headless FreeCAD (default freecad.cmd).
Exit status: 0; 1 = FreeCAD failed.
Example:  tools/build_model.sh --set riser.height=0 --out out/pics && tools/render_picture.py out/pics/PETBottleCutter.FCStd
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Draws the assembled tool from a .FCStd of the build.", epilog="Exit status: 0 done, 1 failed.\nExample:  tools/render_picture.py out/model/PETBottleCutter.FCStd", formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fcstd", help="the .FCStd written by the build")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "model.png"), metavar="FILE")
    args = ap.parse_args(argv)
    env = dict(os.environ, PIC_IN=os.path.abspath(args.fcstd), PIC_OUT=os.path.abspath(args.out), PYTHONDONTWRITEBYTECODE="1")
    os.makedirs(os.path.dirname(env["PIC_OUT"]), exist_ok=True)
    run = subprocess.run([os.environ.get("FREECAD_CMD", "freecad.cmd"), os.path.join(ROOT, "model", "fc_picture.py")], env=env, capture_output=True, text=True, timeout=600)
    if "RESULT: OK" not in run.stdout:
        print("render_picture.py: failed\n" + run.stdout[-1500:] + run.stderr[-1500:], file=sys.stderr)
        return 1
    print(env["PIC_OUT"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
