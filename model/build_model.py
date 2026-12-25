# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Regenerates the model from model/parameters.toml, checks it, and exports it.

Two ways in, one set of functions:
  - tools/build_model.sh (FreeCAD without its interface): `run_cli()`, configured by the environment BC_REPO, BC_OUT, BC_SETS (lines
    'section.key=value'), BC_SPACERS ('current' or 'all'), BC_EXPORT ('1' or '0'), BC_RENDER ('1' or '0'), BC_PARAMS. It prints CHECK lines,
    a SUMMARY and 'RESULT: OK' or 'RESULT: FAIL ...' (the wrapper turns it into the exit status).
  - the FreeCAD interface: model/gui_regenerate.py calls `build()` and puts the parts in the open document.
Importing this module does nothing but define functions."""
import json
import os
import sys
import traceback

sys.dont_write_bytecode = True

def repo_root():
    """The repository: BC_REPO, else the folder above this file."""
    if os.environ.get("BC_REPO"):
        return os.environ["BC_REPO"]
    try:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        raise RuntimeError("cannot find the repository: set the environment variable BC_REPO") from None


REPO = repo_root()
for _folder in (os.path.join(REPO, "lib"), os.path.join(REPO, "model")):
    if _folder not in sys.path:
        sys.path.insert(0, _folder)

import FreeCAD                                  # noqa: E402
import Mesh                                     # noqa: E402
import MeshPart                                 # noqa: E402
import Part                                     # noqa: E402

from cadlib import params as params_lib         # noqa: E402
from cadlib.geometry import at_origin, tight_box           # noqa: E402
from cadlib import checks as checks_lib         # noqa: E402
from layout import Layout                       # noqa: E402
import assembly                                 # noqa: E402
import plan                                     # noqa: E402
import checks                                   # noqa: E402
from parts import spacer                        # noqa: E402

from colours import colour_of                            # noqa: E402  (the colours: model/colours.py, pure Python)


def write_views(out_dir, shapes):
    """Top, front and side projections of the whole assembly as SVG (visual check; not a deliverable)."""
    import TechDraw
    os.makedirs(os.path.join(out_dir, "views"), exist_ok=True)
    whole = Part.makeCompound(shapes)
    box = tight_box(whole)
    for name, direction, bounds in (("top", V3(0, 0, 1), (box.XMin, box.YMin, box.XLength, box.YLength)),
                                    ("front", V3(0, -1, 0), (box.XMin, box.ZMin, box.XLength, box.ZLength)),
                                    ("side", V3(1, 0, 0), (box.YMin, box.ZMin, box.YLength, box.ZLength))):
        body = TechDraw.projectToSVG(whole, direction)
        pad = 4.0
        with open(os.path.join(out_dir, "views", name + ".svg"), "w") as handle:
            handle.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%g %g %g %g" width="%g" height="%g">\n<g fill="none" stroke="black" stroke-width="0.25">\n%s\n</g>\n</svg>\n'
                         % (bounds[0] - pad, -(bounds[1] + bounds[3]) - pad, bounds[2] + 2 * pad, bounds[3] + 2 * pad, 4 * (bounds[2] + 2 * pad), 4 * (bounds[3] + 2 * pad), body))


def write_renders(out_dir, named_shapes, z_max):
    """Shaded pictures (PNG) of the assembly, to look at the model without the FreeCAD interface. What rises above z_max (the long rod,
    the stop disc, the bottle wall) is cut off so that the picture shows the tool and not the rod."""
    from cadlib.render import render
    clip = Part.makeBox(400, 400, z_max + 100, FreeCAD.Vector(-200, -200, -100))
    items = []
    for name, shape in named_shapes:
        cut = shape.common(clip)
        if cut.Volume > 1e-6:
            items.append((name, cut, colour_of(name), 0.28 if name == "BottleWall" else 1.0))
    items_no_bottle = [i for i in items if i[0] != "BottleWall"]
    for name, elev, azim, shown in (("iso", 30, -55, items), ("top", 90, -90, items_no_bottle), ("front", 0, -90, items_no_bottle), ("under", -35, -55, items_no_bottle)):
        render(os.path.join(out_dir, "views", name + ".png"), shown, elev, azim)


def write_levels(out_dir, lay, base):
    """Sections of the base at the two levels (the pedestal and the plateau) and at half the depth of the coin recesses: a plan view of what is
    where. The coins are drawn as circles."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    levels = (("pedestal, Z = %.1f (half depth of the coin recess)" % -0.85, -0.85), ("plateau, Z = %.1f" % ((lay.base_thickness - 5.0) / -2.0 - 5.0 + 0.0), -(5.0 + (lay.base_thickness - 5.0) / 2.0)))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, (title, z) in zip(axes, levels):
        for wire in base.slice(FreeCAD.Vector(0, 0, 1), z):
            pts = wire.discretize(200)
            ax.plot([p.x for p in pts], [p.y for p in pts], "k-", lw=1.0)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9)
        ax.grid(True, lw=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "views", "base_levels.png"), dpi=120)
    plt.close(fig)


def V3(x, y, z):
    return FreeCAD.Vector(x, y, z)


def parse_sets(text):
    sets = {}
    for line in (text or "").splitlines():
        if line.strip():
            key, _, value = line.partition("=")
            sets[key.strip()] = value.strip()
    return sets


def build(repo=None, sets=None, with_checks=True, params_file=None):
    """Builds every part from the parameter file. Returns a dict: p, lay, printed, bought, report (None if with_checks is False).
    Raises ParameterError or GeometryError with the part and the parameter named; nothing is written."""
    repo = repo or REPO
    p = params_lib.load(params_file or os.path.join(repo, "model", "parameters.toml"), sets or {})
    lay = Layout(p)
    printed = assembly.printed_parts(p, lay)
    bought = assembly.bought_parts(p, lay)
    report = checks.run(p, lay, printed, bought) if with_checks else None
    return {"p": p, "lay": lay, "printed": printed, "bought": bought, "report": report}


def write_stl(name, shape, stl, p, report):
    """Meshes the solid (MeshPart: Mesh.export of the document object left the knobs open, 2.6 % of their volume missing, measured), writes the STL and reads it
    back: what is printed is the file, not the solid. A closed solid, no non-manifold edge, the volume of the solid within a tolerance; the report says which."""
    rel = p.release
    mesh = MeshPart.meshFromShape(Shape=at_origin(shape), LinearDeflection=rel.positive("stl_linear_deflection").stl_linear_deflection,
                                  AngularDeflection=rel.positive("stl_angular_deflection").stl_angular_deflection)
    mesh.write(stl)
    mesh = Mesh.Mesh(stl)
    deviation = plan.stl_deviation(mesh.Volume, shape.Volume)
    detail = "closed: %s, non-manifold: %s, %d facets, volume %.1f against %.1f mm3 (%.3f %%, tolerance %g %%)" % (
        mesh.isSolid(), mesh.hasNonManifolds(), mesh.CountFacets, mesh.Volume, shape.Volume, deviation, p.checks.stl_volume_tolerance)
    label = "STL of %s is a closed solid of the right volume" % name
    if mesh.isSolid() and not mesh.hasNonManifolds() and deviation <= p.checks.stl_volume_tolerance:
        report.passed(label, detail)
    elif name == "Base" and p.base.coin_gap <= 0 and deviation <= p.checks.stl_volume_tolerance:
        # known: two tangent recesses leave a wall of no thickness along a line (measured: a gap of 0.05 mm makes the mesh closed); the slicers repair it
        report.warn(label, detail + " -- the two coin recesses are tangent (base.coin_gap = 0): a wall of no thickness; with base.coin_gap = 0.05 the mesh is closed")
    else:
        report.fail(label, detail)


def export_all(result, out_dir, spacers_mode="current", render=True, repo=None):
    """Writes the .FCStd, one STL and one STEP per part, report.json, the SVG projections and (if render) the shaded pictures. Returns the list of
    extra spacers built. Adds their validity to the report."""
    repo = repo or REPO
    p, lay, printed, bought, report = result["p"], result["lay"], result["printed"], result["bought"], result["report"]
    spacers = []
    if spacers_mode == "all":
        rel = p.release.positive("spacer_step")
        w = rel.spacer_first
        while w <= rel.spacer_last + 1e-9:
            for which in ("C", "O"):
                s = spacer.build(p, lay, which, height=w + p.strip.height_offset)
                spacers.append(("Spacer_%s_%smm" % (which, ("%g" % w).replace(".", "_")), s))
                checks_lib.solid(report, spacers[-1][0], s)
            w = round(w + rel.spacer_step, 6)
    os.makedirs(os.path.join(out_dir, "stl"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "step"), exist_ok=True)
    doc = FreeCAD.newDocument("PETBottleCutterExport")
    for name, shape in list(printed.items()) + list(bought.items()):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if FreeCAD.GuiUp:
            obj.ViewObject.ShapeColor = colour_of(name)
    doc.recompute()
    fcstd = os.path.join(out_dir, "PETBottleCutter.FCStd")
    if os.path.exists(fcstd):
        os.remove(fcstd)                         # no .FCBak left behind by each run
    doc.saveAs(fcstd)
    FreeCAD.closeDocument(doc.Name)
    for name, shape in list(printed.items()) + spacers:
        write_stl(name, shape, os.path.join(out_dir, "stl", name + ".stl"), p, report)
        at_origin(shape).exportStep(os.path.join(out_dir, "step", name + ".step"))
    write_views(out_dir, [s for _, s in list(printed.items()) + list(bought.items())])
    if render:
        write_renders(out_dir, list(printed.items()) + list(bought.items()), lay.stack_top + 25.0)
        write_levels(out_dir, lay, printed["Base"])
    info = {"variant": lay.variant,
            "parts": {n: {"volume_mm3": round(s.Volume, 1), "bbox_mm": [round(tight_box(s).XLength, 2), round(tight_box(s).YLength, 2), round(tight_box(s).ZLength, 2)]} for n, s in printed.items()},
            "checks": report.as_list()}
    with open(os.path.join(out_dir, "report.json"), "w") as handle:
        json.dump(info, handle, indent=2)
    return spacers


def run_figures_cli():
    """What tools/gen_docs.sh runs in FreeCAD: build the model and draw the figures of the specification into BC_FIGURES."""
    try:
        import figures
        out = os.environ["BC_FIGURES"]
        result = build(REPO, parse_sets(os.environ.get("BC_SETS")), False, os.environ.get("BC_PARAMS") or None)
        names = figures.write_all(out, result)
        print("FIGURES %s" % " ".join(names))
        print("RESULT: OK")
    except Exception as exc:
        traceback.print_exc()
        print("RESULT: FAIL %s: %s" % (type(exc).__name__, exc))


def run_cli():
    """What tools/build_model.sh runs. Errors are reported with their cause, never swallowed; the wrapper sees the missing 'RESULT: OK'."""
    try:
        out_dir = os.environ.get("BC_OUT") or os.path.join(REPO, "out", "model")
        result = build(REPO, parse_sets(os.environ.get("BC_SETS")), True, os.environ.get("BC_PARAMS") or None)
        if os.environ.get("BC_EXPORT", "1") == "1":
            export_all(result, out_dir, os.environ.get("BC_SPACERS", "current"), os.environ.get("BC_RENDER", "1") == "1")
            print(result["report"].text())
            print("EXPORTED %s" % os.path.relpath(out_dir, REPO))
        else:
            print(result["report"].text())
        print("RESULT: OK" if result["report"].failures() == 0 else "RESULT: FAIL %d check(s)" % result["report"].failures())
    except Exception as exc:
        traceback.print_exc()
        print("RESULT: FAIL %s: %s" % (type(exc).__name__, exc))
