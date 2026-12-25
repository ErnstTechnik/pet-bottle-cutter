#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""build_part.py -- builds one printed part (or all of them) in FreeCAD, only if what it reads has changed.

Runs model/fc_part.py in FreeCAD without its interface: the solid (BREP), the STL, and a JSON report with the guards of the part and the parameters it READ. Before running FreeCAD, the
tool compares a signature (the code that builds the part, and the VALUES of the parameters read the last time) with the one stored in the last report: if they are the same, nothing is
rebuilt. So a change of a parameter that a part does not read costs nothing, to the precision of the parameter and not of its section. The pieces and the code of each part are declared in
model/part_deps.toml; the build fails if a part reads a piece that is not declared there."""
import argparse
import concurrent.futures
import glob
import hashlib
import json
import os
import subprocess
import sys
import time
import tomllib

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(REPO, "lib"))
from cadlib import params  # noqa: E402


def deps():
    with open(os.path.join(REPO, "model", "part_deps.toml"), "rb") as handle:
        data = tomllib.load(handle)
    return data["common"]["code"], data["part"]


def code_files(common, part):
    files = []
    for pattern in common + part["code"]:
        files += sorted(glob.glob(os.path.join(REPO, pattern)))
    return sorted(set(files))


def value_of(data, key):
    node = data
    for name in key.split("."):
        if not isinstance(node, dict) or name not in node:
            return "<missing>"
        node = node[name]
    return "<table>" if isinstance(node, dict) else node


def signature(files, reads, overrides):
    """A hash of the code and of the values of the parameters in `reads`, for the parameter file with its overrides."""
    h = hashlib.sha256()
    for f in files:
        h.update(os.path.relpath(f, REPO).encode())
        with open(f, "rb") as handle:
            h.update(handle.read())
    data = params.load(os.path.join(REPO, "model", "parameters.toml"), overrides).as_dict()
    for key in sorted(reads):
        h.update(("%s=%r\n" % (key, value_of(data, key))).encode())
    return h.hexdigest()


def build_one(name, out, sets, force=False):
    """(status, seconds, detail): status 'built', 'up to date' or 'FAILED'."""
    common, parts = deps()
    if name not in parts:
        return "FAILED", 0.0, "no part '%s' in model/part_deps.toml" % name
    part = parts[name]
    overrides = {k: v for k, v in ((s.partition("=")[0].strip(), s.partition("=")[2].strip()) for s in sets)}
    files = code_files(common, part)
    report_path = os.path.join(out, name + ".json")
    outputs = [os.path.join(out, name + ext) for ext in (".json", ".stl", ".brep")]
    if not force and all(os.path.exists(f) for f in outputs):
        try:
            with open(report_path) as handle:
                last = json.load(handle)
            if last.get("ok") and last.get("signature") == signature(files, last.get("reads", []), overrides):
                os.utime(report_path, None)                        # up to date: the build system sees the report as fresh
                return "up to date", 0.0, "what it reads is unchanged"
        except (ValueError, KeyError, params.ParameterError):
            pass
    os.makedirs(out, exist_ok=True)
    if os.path.exists(report_path):
        os.remove(report_path)                                      # a stale report must never pass for a new one
    env = dict(os.environ, BC_REPO=REPO, BC_PART=name, BC_OUT=out, BC_SETS="\n".join(sets), BC_DECLARED=json.dumps(part["pieces"]), PYTHONDONTWRITEBYTECODE="1")
    freecad = os.environ.get("FREECAD_CMD", "freecad.cmd")
    started = time.time()
    try:
        run = subprocess.run([freecad, "-c", "exec(open(%r).read())" % os.path.join(REPO, "model", "fc_part.py")], env=env, capture_output=True, text=True, timeout=900)
    except FileNotFoundError:
        return "FAILED", 0.0, "'%s' not found (set FREECAD_CMD)" % freecad
    seconds = time.time() - started
    if not os.path.exists(report_path):
        return "FAILED", seconds, "FreeCAD wrote no report:\n%s" % (run.stdout + run.stderr)[-1200:]
    with open(report_path) as handle:
        report = json.load(handle)
    if not report.get("ok"):
        bad = [c for c in report.get("checks", []) if c["status"] == "FAIL"]
        why = report.get("error") or ("reads pieces that model/part_deps.toml does not declare: %s" % report["undeclared"] if report.get("undeclared") else "; ".join("%s: %s" % (c["name"], c["detail"]) for c in bad))
        return "FAILED", seconds, why
    report["signature"] = signature(files, report["reads"], overrides)
    with open(report_path, "w") as handle:
        json.dump(report, handle, indent=1)
    return "built", seconds, "%d parameters read, volume %.1f mm3, %d faces" % (len(report["reads"]), report["volume"], report["faces"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit status: 0 = built or up to date; 1 = a part failed (its guards, or an undeclared read); 2 = usage error.\n"
                                        "Example:  tools/build_part.py Spacer_C        tools/build_part.py --all --jobs 5        tools/build_part.py Base --set strip.width=6\n"
                                        "Environment: FREECAD_CMD, the headless FreeCAD (default freecad.cmd). A snap FreeCAD cannot read /tmp or hidden folders.")
    ap.add_argument("part", nargs="?", help="Base, Riser, Spacer_C, Spacer_O, Top_C, Top_O, Knob_C, Knob_O or StopDisc")
    ap.add_argument("--all", action="store_true", help="every part, --jobs at a time")
    ap.add_argument("--jobs", type=int, default=4, help="parts built in parallel with --all (default 4)")
    ap.add_argument("--out", default=os.path.join(REPO, "out", "parts"), help="where the files go (default: out/parts, git-ignored)")
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="K=V", help="an override, as for build_model.sh")
    ap.add_argument("--force", action="store_true", help="rebuild even if nothing it reads has changed")
    args = ap.parse_args(argv)
    _, parts = deps()
    names = sorted(parts) if args.all else [args.part]
    if not args.all and (not args.part or args.part not in parts):
        print("build_part.py: give a part (%s) or --all" % ", ".join(sorted(parts)), file=sys.stderr)
        return 2
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for name, (status, seconds, detail) in zip(names, pool.map(lambda n: build_one(n, args.out, args.sets, args.force), names)):
            print("%-11s %-9s %5.1f s  %s" % (status, name, seconds, detail))
            failed += status == "FAILED"
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
