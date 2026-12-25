# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Knob: a base disc and a lobed hand-wheel (the previous design's spinner), the nut held in a hexagonal pocket on top."""
import Part

from cadlib import hardware
from cadlib.geometry import GeometryError, V, cut_all, fuse_all, moved, require_solid
from cadlib.params import ParameterError
from cadlib.profiles import spinner_solid


def round_top(p, lay, body, which):
    """Tangent fillet (details.knob.top_fillet) on the edges of the top face of the grip, before the nut pocket is cut."""
    r = p.details.knob.top_fillet
    if r < 0:
        raise ParameterError("details.knob.top_fillet must be >= 0")
    if r == 0:
        return body
    top = lay.stack_top
    edges = [e for e in body.Edges if all(abs(v.Point.z - top) < 1e-6 for v in e.Vertexes) and abs(e.BoundBox.ZMin - top) < 1e-6 and abs(e.BoundBox.ZMax - top) < 1e-6]
    if not edges:
        raise GeometryError("Knob_%s: no edge found at the top (Z = %g) for the fillet" % (which, top))
    try:
        return body.makeFillet(r, edges)
    except Exception as exc:
        raise GeometryError("Knob_%s: the fillet of the top (radius %g) could not be made: %s" % (which, r, exc))


def build(p, lay, which):
    k, hw = p.knob, p.hardware
    cx, _ = lay.rollers[which]
    base = Part.makeCylinder(p.rollers.diameter / 2.0, k.base_height, V(cx, 0, lay.knob_z0))
    grip = moved(spinner_solid(p.rollers.diameter, p.details.knob.lobes, k.grip_height), cx, 0, lay.knob_z0 + k.base_height)
    body = fuse_all([base, grip], "Knob_%s" % which)
    body = round_top(p, lay, body, which)
    tools = [
        moved(hardware.round_hole(hw.m6_diameter, lay.knob_height + 2.0, hw.m6_hole_clearance), cx, 0, lay.knob_z0 - 1.0),
        moved(hardware.hex_pocket(hw.m6_hex_key, hw.m6_hex_tolerance, k.nut_pocket_depth + 1.0), cx, 0, lay.stack_top - k.nut_pocket_depth),
    ]
    return require_solid(cut_all(body, tools, "Knob_%s" % which), "Knob_%s" % which)
