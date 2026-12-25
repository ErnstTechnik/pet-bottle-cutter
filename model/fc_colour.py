# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run by tools/colour_fcstd.py in the FreeCAD INTERFACE on an offscreen display (QT_QPA_PLATFORM=offscreen), not in freecad.cmd: only the interface can store the colours of
the objects in a .FCStd. Opens the document that the headless build wrote, puts the parts in two groups, gives each object its colour, adds a read-only table of the parameters,
saves, and ends the process itself (the interface does not end by itself when it has no window loop to leave).

BC_FCSTD: the file; BC_MODE: 'colour' (default) or 'verify' (reads the colours back and prints them); BC_SETS: the overrides of the build, one 'section.key=value' per line."""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
_REPO = os.environ["BC_REPO"]
for _folder in (os.path.join(_REPO, "lib"), os.path.join(_REPO, "model")):
    if _folder not in sys.path:
        sys.path.insert(0, _folder)

import FreeCAD  # noqa: E402
import FreeCADGui  # noqa: E402

PRINTED = ("Base", "Riser", "Spacer_", "Top_", "Knob_", "StopDisc")


def tags(path):
    """{'section.key': '[stated]'} from the comments of the parameter file: the provenance of each value."""
    found, section = {}, ""
    for line in open(path, encoding="utf-8"):
        m = re.match(r"^\[([A-Za-z0-9_.]+)\]\s*(#.*)?$", line.strip())
        if m:
            section = m.group(1)
            continue
        m = re.match(r"^([A-Za-z0-9_]+)\s*=\s*.*?#\s*(\[[A-Za-z]+\])", line.strip())
        if m and section:
            found["%s.%s" % (section, m.group(1))] = m.group(2)
    return found


def flatten(data, prefix=""):
    for key, value in data.items():
        if isinstance(value, dict):
            yield from flatten(value, prefix + key + ".")
        else:
            yield prefix + key, value


def colour_document(doc, colours, p, sets_note):
    printed = doc.addObject("App::DocumentObjectGroup", "Printed_parts")
    other = doc.addObject("App::DocumentObjectGroup", "Hardware_and_illustration")
    objects = [o for o in doc.Objects if o.TypeId == "Part::Feature"]
    for obj in objects:
        (printed if obj.Name.startswith(PRINTED) else other).addObject(obj)
        obj.ViewObject.ShapeColor = colours.colour_of(obj.Name)
        if obj.Name in colours.TRANSPARENT:
            obj.ViewObject.Transparency = colours.TRANSPARENT[obj.Name]
    # a read-only table of the parameters of this build: it drives nothing, the model is generated from model/parameters.toml
    sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    sheet.set("A1", "'Parameters of this build (read-only copy of model/parameters.toml%s: editing this table changes nothing, edit the file and build again)" % sets_note)
    sheet.set("A2", "'parameter")
    sheet.set("B2", "'value")
    sheet.set("C2", "'provenance")
    provenance = tags(os.path.join(_REPO, "model", "parameters.toml"))
    row = 3
    for key, value in flatten(p.as_dict()):
        sheet.set("A%d" % row, "'" + key)
        if isinstance(value, bool):
            sheet.set("B%d" % row, "'" + str(value).lower())
        elif isinstance(value, (int, float)):
            sheet.set("B%d" % row, repr(float(value)))
            sheet.setAlias("B%d" % row, re.sub(r"[^A-Za-z0-9_]", "_", key))
        else:
            sheet.set("B%d" % row, "'" + (json.dumps(value) if isinstance(value, list) else str(value)))
        sheet.set("C%d" % row, "'" + provenance.get(key, ""))
        row += 1
    doc.recompute()
    return len(objects), row - 3


def main():
    path = os.environ["BC_FCSTD"]
    mode = os.environ.get("BC_MODE", "colour")
    result = {"mode": mode, "ok": False}
    try:
        doc = FreeCAD.openDocument(path)
        if mode == "verify":
            result["colours"] = {o.Name: [round(c, 3) for c in o.ViewObject.ShapeColor[:3]] for o in doc.Objects if o.TypeId == "Part::Feature"}
            result["groups"] = [o.Name for o in doc.Objects if o.TypeId == "App::DocumentObjectGroup"]
            result["spreadsheet"] = [o.Name for o in doc.Objects if o.TypeId == "Spreadsheet::Sheet"]
            result["transparency"] = {o.Name: o.ViewObject.Transparency for o in doc.Objects if o.TypeId == "Part::Feature" and o.ViewObject.Transparency}
            result["ok"] = True
        else:
            import colours
            from cadlib import params as params_lib
            sets = {}
            for line in (os.environ.get("BC_SETS") or "").splitlines():
                if line.strip():
                    k, _, v = line.partition("=")
                    sets[k.strip()] = v.strip()
            p = params_lib.load(os.path.join(_REPO, "model", "parameters.toml"), sets)
            n_objects, n_params = colour_document(doc, colours, p, " with %d override(s)" % len(sets) if sets else "")
            doc.save()
            result.update({"ok": True, "objects": n_objects, "parameters": n_params})
    except Exception as exc:
        import traceback
        traceback.print_exc()
        result["error"] = "%s: %s" % (type(exc).__name__, exc)
    with open(os.environ["BC_REPORT"], "w") as handle:
        json.dump(result, handle, indent=1)
    sys.stdout.flush()
    os._exit(0 if result["ok"] else 1)          # the interface would otherwise stay up


main()
