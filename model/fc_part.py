# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Builds ONE printed part in FreeCAD without its interface and writes what the other targets need: the solid (BREP), the STL, and a JSON report with its own
guards (one valid solid, fits the printer, the STL read back) and the list of the parameters that were READ. Run by tools/build_part.py, which reads the report.

The part is chosen by BC_PART, the folder of the files by BC_OUT, the overrides by BC_SETS (one 'section.key=value' per line), the pieces of the parameter file
that its target declares by BC_DECLARED (JSON). The build fails if the part read a piece that is not declared: a target that does not know what it reads would
not be rebuilt when that piece changes."""
import json
import os
import sys
import traceback

sys.dont_write_bytecode = True
exec(open(os.path.join(os.environ["BC_REPO"], "model", "build_model.py")).read())          # the modules and the helpers of the build (REPO, params_lib, write_stl ...)

PARTS = {
    "Base": lambda p, lay: assembly.base.build(p, lay),
    "Riser": lambda p, lay: assembly.riser.build(p, lay),
    "Spacer_C": lambda p, lay: assembly.spacer.build(p, lay, "C"),
    "Spacer_O": lambda p, lay: assembly.spacer.build(p, lay, "O"),
    "Top_C": lambda p, lay: assembly.top.build(p, lay, "C"),
    "Top_O": lambda p, lay: assembly.top.build(p, lay, "O"),
    "Knob_C": lambda p, lay: assembly.knob.build(p, lay, "C"),
    "Knob_O": lambda p, lay: assembly.knob.build(p, lay, "O"),
    "StopDisc": lambda p, lay: assembly.stop_disc.build(p, lay, lay.rollers["C"][0]),
}


def main():
    name = os.environ["BC_PART"]
    out = os.environ["BC_OUT"]
    declared = json.loads(os.environ.get("BC_DECLARED", "null"))
    report_path = os.path.join(out, name + ".json")
    result = {"part": name, "ok": False}
    try:
        os.makedirs(out, exist_ok=True)
        stop = params_lib.record_reads()
        p = params_lib.load(os.path.join(REPO, "model", "parameters.toml"), parse_sets(os.environ.get("BC_SETS")))
        lay = Layout(p)
        shape = PARTS[name](p, lay)
        report = checks_lib.Report()
        checks_lib.solid(report, name, shape)
        checks_lib.bbox_within(report, name, shape, (p.printer.bed_x, p.printer.bed_y, p.printer.bed_z))
        write_stl(name, shape, os.path.join(out, name + ".stl"), p, report)
        shape.exportBrep(os.path.join(out, name + ".brep"))
        reads = stop()                                       # the guards read parameters too (the printer, the tolerance of the STL)
        pieces = sorted({params_lib.piece_of(k) for k in reads})
        undeclared = [x for x in pieces if declared is not None and x not in declared]
        result.update({"reads": reads, "pieces": pieces, "undeclared": undeclared, "volume": round(shape.Volume, 6), "faces": len(shape.Faces),
                       "checks": report.as_list(), "failures": report.failures(), "warnings": report.warnings()})
        result["ok"] = report.failures() == 0 and not undeclared
    except Exception as exc:
        traceback.print_exc()
        result["error"] = "%s: %s" % (type(exc).__name__, exc)
    with open(report_path, "w") as handle:
        json.dump(result, handle, indent=1)
    print("PART %s %s" % (name, "OK" if result["ok"] else "FAIL"))


main()
