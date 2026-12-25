# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Riser: a plate that goes UNDER the base to raise it. It has exactly the plan outline of the base, read on a section of the base just above its underside (so
the lugs, their fillets and the ring round the coins follow the base whatever is changed in it), and the passages of the fixing screws at the lugs and the holes of the axes and of the pins
(REQ-BottleCutter-F-Variants-0008). Height `riser.height`, at least `riser.height_min`; 0 means no riser."""
import Part

from cadlib import hardware
from cadlib.geometry import GeometryError, V, cut_all, moved, require_solid
from cadlib.params import ParameterError
from parts import base as base_part
import plan

SLICE = 0.05          # the section is taken this far above the underside of the base (mm)


def height(p):
    """The height of the riser, or 0 if there is none (planned by model/plan.py: a height between 0 and the minimum is an error)."""
    rs = p.riser
    try:
        return plan.riser_height(rs.height, rs.positive("height_min").height_min)
    except ValueError as exc:
        raise ParameterError(str(exc))


def build(p, lay, base_shape=None):
    """The riser, from the underside of the base (Z = -base thickness) down by its height. `base_shape` is the base whose outline is copied (the plain base is
    built if none is given: the letters of its text have no part in an outline)."""
    h = height(p)
    if h == 0:
        raise GeometryError("riser.height is 0: there is no riser to build")
    t = lay.base_thickness
    shape = base_shape if base_shape is not None else base_part.build(p, lay, with_text=False, with_coin_label=False)
    wires = [w for w in shape.slice(V(0, 0, 1), -t + SLICE) if w.Length > 1.0]
    if not wires:
        raise GeometryError("Riser: the base has no section just above its underside")
    outer = max(wires, key=lambda w: w.Length)                 # the outline; the other wires are the holes and the pockets of the base
    if not outer.isClosed():
        raise GeometryError("Riser: the outline of the base is not closed")
    face = Part.Face(outer)
    face.translate(V(0, 0, -SLICE))                            # to the underside of the base
    plate = face.extrude(V(0, 0, -h))
    screws = [moved(Part.makeCylinder(base_part.ear_hole_diameter(p) / 2.0, h + 2.0), ex, ey, -t - h - 1.0) for ex, ey in base_part.ear_centres(p, lay)]
    # the holes of the axes and of the locking pins, as in the base: the rods and the pins may go on through the riser (threaded rods instead of screws), and
    # the riser is aligned on the base by them
    through = base_part.axis_hole_centres(p, lay) + base_part.pin_hole_centres(p, lay)
    shafts = [moved(Part.makeCylinder((p.hardware.m6_diameter + p.hardware.m6_hole_clearance) / 2.0, h + 2.0), x, y, -t - h - 1.0) for x, y in through]
    return require_solid(cut_all(plate, screws + shafts, "Riser"), "Riser")
