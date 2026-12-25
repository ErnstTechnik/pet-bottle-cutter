# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The printed parts and the bought parts (for the eye and the interference checks) in assembly coordinates."""
import math
from collections import OrderedDict

import Part

from cadlib import hardware
from cadlib.geometry import V, cut_all, moved, require_solid
from cadlib.params import ParameterError
from parts import base, knob, riser, spacer, stop_disc, top


def printed_parts(p, lay):
    """name -> solid. One base (and its riser, if there is one), a spacer, a top and a knob per roller (the two sides are mirror images), the stop disc."""
    parts = OrderedDict()
    parts["Base"] = base.build(p, lay)
    if riser.height(p) > 0:
        parts["Riser"] = riser.build(p, lay)
    for which in ("C", "O"):
        parts["Spacer_" + which] = spacer.build(p, lay, which)
        parts["Top_" + which] = top.build(p, lay, which)
        parts["Knob_" + which] = knob.build(p, lay, which)
    parts["StopDisc"] = stop_disc.build(p, lay, lay.rollers["C"][0])
    return parts


def blade_solid(p, lay, x0, x1):
    """The blade: a plate across both rollers (X x0 .. x1), the cutting edge at Y = -edge_y facing +Y, ground on one face (blade.bevel_side) over blade.bevel_length
    (the angle follows from it and the thickness), so the edge is sharp and lies on the other face."""
    b = p.blade
    side = b.one_of("bevel_side", ("upper", "lower", "none"))
    z0 = lay.spacer_height
    y_edge, y_rear = -b.edge_y, -b.edge_y - b.width
    if side == "none":
        profile = [(y_rear, z0), (y_edge, z0), (y_edge, z0 + b.thickness), (y_rear, z0 + b.thickness)]
    else:
        length = b.positive("bevel_length").bevel_length
        if length >= b.width:
            raise ParameterError("the bevel (%.2f mm long) is longer than the blade is wide (%g mm): blade.bevel_length" % (length, b.width))
        if side == "upper":      # the upper face slopes down to the edge, which lies on the lower face
            profile = [(y_rear, z0), (y_edge, z0), (y_edge - length, z0 + b.thickness), (y_rear, z0 + b.thickness)]
        else:                    # the lower face slopes up to the edge, which lies on the upper face
            profile = [(y_rear, z0), (y_edge - length, z0), (y_edge, z0 + b.thickness), (y_rear, z0 + b.thickness)]
    pts = [V(x0, y, z) for y, z in profile]
    return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(x1 - x0, 0, 0))


def bottle_geometry(p, lay, diameter):
    """Where the bottle is, for the picture and the checks (it is not a driving dimension). The bottle turns clockwise seen from above, its wall
    passes through the middle of the slot at Y = 0, and is cut at the blade, at Y = -blade.edge_y. Returns the centre X of the bottle, its mean
    radius and the angle (rad, from +X seen from the centre) of the cut."""
    radius = diameter / 2.0
    if p.blade.edge_y >= radius:
        raise ValueError("blade.edge_y (%g) must be less than the radius of the bottle (%g)" % (p.blade.edge_y, radius))
    return lay.slot_x - radius, radius, -math.asin(p.blade.edge_y / radius)


def bottle_wall(p, lay, diameter):
    """The bottle above and round the cut: a thin cylinder whose lower end is an exact **helix** of pitch the height of the cut (the strip width).
    One solid, made by sweeping the section of the wall (radial thickness by height) along a helix of one turn, then one flat cut at the top:
    after the blade, in the way the bottle turns, the lower edge is at the height of the cut; it comes down one pitch per turn to the plate,
    just before the blade. A gap of `assembly.cut_gap` mm of arc is left where the sweep starts and ends: that is the cut itself."""
    a = p.assembly
    cx, radius, theta_cut = bottle_geometry(p, lay, diameter)
    h = lay.spacer_height
    z_top = h + a.positive("bottle_height").bottle_height
    gap_deg = math.degrees(a.positive("cut_gap").cut_gap / radius)
    t = a.positive("bottle_wall").bottle_wall
    helix = Part.makeHelix(h, h * (360.0 - gap_deg) / 360.0, radius)      # right-handed: it rises as the angle grows, from +X
    profile = Part.makePolygon([V(radius - t / 2.0, 0, 0), V(radius + t / 2.0, 0, 0), V(radius + t / 2.0, z_top, 0), V(radius - t / 2.0, z_top, 0), V(radius - t / 2.0, 0, 0)])
    profile.rotate(V(0, 0, 0), V(1, 0, 0), 90)                           # the section lies in the radial-axial plane
    wall = Part.Wire(helix).makePipeShell([profile], True, True)
    size = 4.0 * diameter
    wall = wall.cut(Part.makeBox(size, size, z_top + h + 10.0, V(-size / 2.0, -size / 2.0, z_top)))    # the top is flat: the sweep rises by one pitch
    wall.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(theta_cut))
    wall.translate(V(cx, 0, 0))
    return require_solid(wall, "Bottle wall of %g mm" % diameter)


def strip(p, lay, diameter):
    """The strip: the lower band of the wall, from the plate (Z = 0) to the height of the cut, going on straight through the slot, along -Y, for
    `assembly.strip_length` mm from the blade, in one piece with the bottle at the cut."""
    a = p.assembly
    cx, radius, theta_cut = bottle_geometry(p, lay, diameter)
    x = cx + radius * math.cos(theta_cut)                  # where the wall is at the blade
    return Part.makeBox(a.bottle_wall, a.positive("strip_length").strip_length, lay.spacer_height,
                        V(x - a.bottle_wall / 2.0, -p.blade.edge_y - a.strip_length, 0))


def bought_parts(p, lay):
    """name -> solid for the hardware, the blade, the coins and the bottle wall."""
    hw, a, b = p.hardware, p.assembly, p.base
    t = lay.base_thickness
    out = OrderedDict()
    # blade, between the seat and the underside of the top, across both rollers
    x0, x1 = -lay.radius, lay.axis_distance + lay.radius
    out["Blade"] = blade_solid(p, lay, x0, x1)
    # coins
    for i, sy in enumerate((+1, -1), start=1):
        out["Coin_%d" % i] = Part.makeCylinder(lay.coin.diameter / 2.0, lay.coin_thickness, V(lay.slot_x, sy * lay.coin_offset_y, -b.coin_depth))
    # axes: the rod stands on the axis of the central roller (C); the other roller has its own short bolt
    nut_h, key = hw.m6_nut_height, hw.m6_hex_key
    rod_x = lay.rollers["C"][0]
    bolt_len_top = lay.stack_top + 6.0
    for cx, _ in lay.rollers.values():
        if cx == rod_x:
            continue
        bolt = hardware.hex_bolt(hw.m6_diameter, bolt_len_top + t - hw.m6_head_height, key, hw.m6_head_height)
        out["Bolt_%g" % cx] = moved(bolt, cx, 0, -t)
    out["Rod"] = moved(hardware.rod(hw.m6_diameter, a.rod_length), rod_x, 0, -t)
    out["Nut_under_%g" % rod_x] = moved(hardware.nut(key, nut_h, hw.m6_diameter), rod_x, 0, -t)
    for cx, _ in lay.rollers.values():
        out["Nut_top_%g" % cx] = moved(hardware.nut(key, nut_h, hw.m6_diameter), cx, 0, lay.stack_top - p.knob.nut_pocket_depth)
    # locking pins: head up in the top, shank down into the blind hole of the base
    z_surface = lay.top_z0 + lay.top_height
    pin_floor = -t if p.details.base.pin_holes_through else -b.pin_hole_depth
    shank = (z_surface - hw.m6_head_height) - (pin_floor + b.pin_end_margin)
    for cx, _ in lay.rollers.values():
        pin = hardware.hex_bolt(hw.m6_diameter, shank, key, hw.m6_head_height)
        pin.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        out["Pin_%g" % cx] = moved(pin, cx, p.rollers.pin_offset_y, z_surface)
    if a.show_bottle:
        out["BottleWall"] = bottle_wall(p, lay, a.bottle_diameter)
        out["Strip"] = strip(p, lay, a.bottle_diameter)
    return out
