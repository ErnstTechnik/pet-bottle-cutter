# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Spacer: its height is the strip width. Top face with the blade seat (a recess of blade.recess_depth towards -Y, bounded by the shoulder
at Y = -blade.edge_y). The width is engraved on the flat face of the square quarter that looks towards -Y (the XZ face), where it is read
from the front, with the text library of cadlib (DET-Spacer-0002); depth and font are those of all the texts (details.text).
Beyond the blade (Y < -(edge_y + blade width)) the top of the spacer is **lowered**, outside the footprint of the top only (under the top the seat stays flat):
a step, then a ramp, that stay under the edge of the bottle, which goes down one pitch per turn after the cut, so that the bottle never touches the
spacer there (DET-Spacer-0003)."""
import math

import Part

from cadlib import hardware, text
from cadlib.geometry import GeometryError, V, cut_all, moved, require_solid
from cadlib.params import ParameterError
from parts.roller import roller_solid
from parts.top import MARKS


def helix_drop(y, pitch, diameter, edge_y):
    """How far the lower edge of a bottle of the given diameter has gone down, at Y = y (below the blade), since the cut at Y = -edge_y, for a strip
    of width `pitch`: the edge goes down one pitch per turn, along the circle of the bottle, which passes through the slot."""
    radius = diameter / 2.0
    return pitch * (math.asin(abs(y) / radius) - math.asin(edge_y / radius)) / (2.0 * math.pi)


def ramp_levels(p, lay, h):
    """(y_start, z_start, y_end, z_end) of the ramp of a spacer of height h: at the rear edge of the blade, and at the end of the spacer. The
    surface is the straight line between the two points where the edge of the bottle of the reference diameter would be, lowered by the margin
    (a straight line between two points of a curve that bends down stays under it)."""
    dt = p.details.spacer
    y_start = -(p.blade.edge_y + p.blade.width)
    y_end = -lay.radius
    if y_start <= y_end:
        raise ParameterError("the blade (edge at %g, %g wide) reaches the end of the spacer (radius %g): no room for the ramp (details.spacer.ramp_enabled)" % (
            p.blade.edge_y, p.blade.width, lay.radius))
    pitch = dt.positive("ramp_widest").ramp_widest if dt.ramp_common else h
    pitch = max(pitch, h)
    d = dt.positive("ramp_bottle_diameter").ramp_bottle_diameter
    m = dt.positive("ramp_margin").ramp_margin
    z_start = h - helix_drop(y_start, pitch, d, p.blade.edge_y) - m
    z_end = h - helix_drop(y_end, pitch, d, p.blade.edge_y) - m
    if z_end < 1.0:
        raise ParameterError("the ramp leaves %.2f mm of face at the end of a spacer of %g mm: lower details.spacer.ramp_widest or set ramp_common = false" % (z_end, h))
    return y_start, z_start, y_end, z_end


def outer_text(which, height, separator="."):
    """What is engraved on the outer flank: the letter of the roller (L or R) and the width, e.g. "L 8.0"."""
    return "%s %s" % (MARKS[which], label_for(height, separator))


def label_for(height, separator=","):
    """The engraved width, with one decimal ("8,0") unless the height has more of them (8.25 stays "8,25"). `separator` is details.spacer.label_decimal."""
    text = "%.1f" % height if abs(round(height, 1) - height) < 1e-9 else "%g" % height
    return text.replace(".", separator)


def build(p, lay, which, height=None, with_label=None, with_outer_label=None):
    hw, dt = p.hardware, p.details.spacer
    cx, toward = lay.rollers[which]
    h = lay.spacer_height if height is None else height
    if h <= 0:
        raise GeometryError("Spacer_%s: height must be > 0, got %g" % (which, h))
    total = h + lay.recess
    body = roller_solid(cx, lay.radius, 0.0, total, toward)
    tools = []
    # blade seat: from the shoulder at Y = -edge_y towards -Y, over the whole width; with the pocket it stops at the rear edge of the blade (plus the play),
    # which leaves a lip of the height of the recess there (outside the footprint of the top the ramp lowers it again, see below)
    y_seat = -lay.radius - 2
    if dt.blade_pocket:
        y_seat = -(p.blade.edge_y + p.blade.width + dt.positive("blade_pocket_clearance").blade_pocket_clearance)
        if y_seat <= -lay.radius:
            raise ParameterError("the pocket of the blade (rear edge at Y = %g) reaches the end of the spacer (radius %g): details.spacer.blade_pocket" % (y_seat, lay.radius))
    seat = Part.makeBox(2 * lay.radius + 2, -p.blade.edge_y - y_seat, lay.recess + 1.0,
                        V(cx - lay.radius - 1, y_seat, h))
    tools.append(seat)
    # holes: axis and locking pin
    tools.append(moved(hardware.round_hole(hw.m6_diameter, total + 2.0, hw.m6_hole_clearance), cx, 0, -1.0))
    tools.append(moved(hardware.round_hole(hw.m6_diameter, total + 2.0, hw.m6_hole_clearance), cx, p.rollers.pin_offset_y, -1.0))
    # beyond the blade: a step down, then a ramp towards -Y, under the edge of the bottle (the faces of the wedge are straight, across the whole width)
    face_h = h                                              # height of the front face (Y = -radius): the label is placed in it
    if dt.ramp_enabled:
        y0, z0, y1, z1 = ramp_levels(p, lay, h)
        slope = (z1 - z0) / (y1 - y0)
        y_far = -lay.radius - 2.0
        x0 = cx - lay.radius - 1.0
        wedge = Part.Face(Part.makePolygon([V(x0, y0, h + 2.0), V(x0, y0, z0), V(x0, y_far, z0 + slope * (y_far - y0)), V(x0, y_far, h + 2.0), V(x0, y0, h + 2.0)])
                          ).extrude(V(2 * lay.radius + 2.0, 0, 0))
        under_top = roller_solid(cx, lay.radius, -1.0, h + 4.0, toward, straight_len=p.details.top.straight_len, blend_end=p.details.top.blend_end_y, blend_tension=p.details.top.blend_tension)     # the footprint of the top
        tools.append(wedge.cut(under_top))                 # the ramp is only outside it: under the top the seat stays flat
        face_h = z1
    # the engraved width, on the flat XZ face of the square quarter (Y = -radius, from the axis to the flat face towards the slot)
    if dt.label_enabled if with_label is None else with_label:
        margin = dt.positive("label_margin").label_margin
        size = min(dt.label_size_max, dt.label_size_ratio * h)
        tools.append(text.plane_cutter(label_for(h, dt.label_decimal), p.details.text.font, size, p.details.text.positive("depth").depth,
                                       origin=(cx + toward * lay.radius / 2.0, -lay.radius, face_h / 2.0), right=(1.0, 0.0, 0.0), up=(0.0, 0.0, 1.0),
                                       max_width=lay.radius - 2 * margin, max_height=face_h - 2 * margin,
                                       fit_min_size=dt.positive("label_size_min").label_size_min))
    # the letter of the roller and the width on the outer flank, away from the slot: the same side whichever side the blade is on (DET-Spacer-0005)
    if dt.label_outer_enabled if with_outer_label is None else with_outer_label:
        margin = dt.positive("label_margin").label_margin
        size = min(dt.label_size_max, dt.label_size_ratio * h)
        tools.extend(text.cylinder_cutter(outer_text(which, h, dt.label_decimal), p.details.text.font, size, p.details.text.positive("depth").depth,
                                          lay.radius, 180.0 if toward > 0 else 0.0, total / 2.0, cx, 0.0, max_height=total - 2 * margin))
    return require_solid(cut_all(body, tools, "Spacer_%s" % which), "Spacer_%s" % which)
