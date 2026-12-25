# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Top: clamps the blade against the spacer. Its flat face towards the slot is short (details.top.straight_len) and joins the circle, so that the
bottle wall that remains above the blade can pass (DN-001 section 4.1). Pin head pocket on the upper face. A letter, L (left) or R (right), is engraved on the
edge on the -Y side (DET-Top-0003): the two tops are two pieces."""
import math

from cadlib import hardware, text
from cadlib.geometry import V, cut_all, moved, require_solid
from cadlib.profiles import arc_arrow
from cadlib.params import ParameterError
from parts.roller import roller_solid


MARKS = {"C": "L", "O": "R"}        # the central roller is the left one, seen from the front (from -Y)


def pin_pocket(p, lay, which):
    """The pocket of the head of the locking pin, from the upper face down, and the hole of its shank."""
    tp, hw = p.top, p.hardware
    cx, _ = lay.rollers[which]
    pin = hardware.hex_bolt_hole(hw.m6_diameter, hw.m6_hole_clearance, hw.m6_hex_key, hw.m6_hex_tolerance, tp.positive("pin_head_pocket_depth").pin_head_pocket_depth, lay.top_height + 2.0)
    pin.rotate(V(0, 0, 0), V(1, 0, 0), 180)        # head pocket downwards from the upper face, shank through
    return moved(pin, cx, p.rollers.pin_offset_y, lay.top_z0 + lay.top_height)


def build(p, lay, which, with_mark=None, with_arrow=None, with_top_mark=None):
    tp, hw, dt = p.top, p.hardware, p.details.top
    cx, toward = lay.rollers[which]
    body = roller_solid(cx, lay.radius, lay.top_z0, lay.top_height, toward, straight_len=p.details.top.straight_len, blend_end=p.details.top.blend_end_y, blend_tension=p.details.top.blend_tension)
    z_surface = lay.top_z0 + lay.top_height
    tools = [moved(hardware.round_hole(hw.m6_diameter, lay.top_height + 2.0, hw.m6_hole_clearance), cx, 0, lay.top_z0 - 1.0)]
    tools.append(pin_pocket(p, lay, which))
    if dt.mark_enabled if with_mark is None else with_mark:
        margin = dt.positive("mark_margin").mark_margin
        tools.extend(text.cylinder_cutter(MARKS[which], p.details.text.font, dt.positive("mark_size").mark_size, p.details.text.positive("depth").depth,
                                          lay.radius, 270.0, lay.top_z0 + lay.top_height / 2.0, cx, 0.0, max_height=lay.top_height - 2 * margin))
    depth = p.details.text.positive("depth").depth
    r_art = lay.radius * (1.0 - dt.arrow_inset)                  # arrow and letter stand on this circle of the upper face
    if not 0 < dt.arrow_inset < 1:
        raise ParameterError("details.top.arrow_inset must be between 0 and 1, got %g" % dt.arrow_inset)
    if dt.arrow_enabled if with_arrow is None else with_arrow:
        # the strip leaves towards -Y between the tops: the arrow sits on the side of the slot, its head towards -Y
        tools.append(arc_arrow(cx, 0.0, r_art, 0.0 if toward > 0 else 180.0, dt.positive("arrow_angle").arrow_angle, clockwise=toward > 0,
                               width=dt.arrow_width, head_length=dt.arrow_head_length, head_width=dt.arrow_head_width, z0=z_surface - depth, depth=depth))
    if dt.mark_top_enabled if with_top_mark is None else with_top_mark:
        angle = math.radians((180.0 if toward > 0 else 0.0) - toward * dt.mark_top_angle)       # from the outward axis (away from the slot), towards +Y
        tools.append(text.plane_cutter(MARKS[which], p.details.text.font, dt.positive("mark_size").mark_size, depth,
                                       origin=(cx + r_art * math.cos(angle), r_art * math.sin(angle), z_surface), right=(1.0, 0.0, 0.0), up=(0.0, 1.0, 0.0)))
    return require_solid(cut_all(body, tools, "Top_%s" % which), "Top_%s" % which)
