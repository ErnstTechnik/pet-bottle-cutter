# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The numbers of the base, the riser and the texts, in pure Python: what goes where, how deep, how long. No FreeCAD here, and no parameter object: plain numbers
in, plain numbers out, so that the tests (tests/test_plan.py) run in milliseconds and the parts (model/parts) only build the solids from these numbers.
Every function says in its first line what it answers."""
import math


def ear_centres(rollers, reach, angle_deg):
    """Centres of the four ears: off the outward side of each roller (`rollers` is [(X of the axis, side the flat looks to)]), `reach` from its axis, +/- `angle_deg`
    from the line of the axes. Order: each roller, +Y then -Y."""
    angle = math.radians(angle_deg)
    centres = []
    for cx, toward in rollers:
        outward = -toward
        for side in (+1, -1):
            centres.append((cx + outward * reach * math.cos(angle), side * reach * math.sin(angle)))
    return centres


def lug_band(axis_x, centre, r_out, half_width):
    """The four corners (x, y) of the band that joins an ear to the inside of the roller outline: from just inside the circle of radius `r_out` to the centre
    of the ear, `2 * half_width` wide. The inner corners are inside the outline."""
    ex, ey = centre
    ux, uy = ex - axis_x, ey
    norm = math.hypot(ux, uy)
    ux, uy = ux / norm, uy / norm
    nx, ny = -uy, ux
    inner = math.sqrt(r_out ** 2 - half_width ** 2) - 0.5
    a = (axis_x + ux * inner, uy * inner)
    w = half_width
    return [(a[0] + nx * w, a[1] + ny * w), (ex + nx * w, ey + ny * w), (ex - nx * w, ey - ny * w), (a[0] - nx * w, a[1] - ny * w)]


def junction_points(axis_x, centre, r_out, half_width):
    """The two points where the sides of the band of a lug meet the circle of the outline of its roller (the vertical edges that need a fillet)."""
    ux, uy = centre[0] - axis_x, centre[1]
    norm = math.hypot(ux, uy)
    ux, uy = ux / norm, uy / norm
    nx, ny = -uy, ux
    along = math.sqrt(r_out ** 2 - half_width ** 2)
    return [(axis_x + ux * along + side * nx * half_width, uy * along + side * ny * half_width) for side in (+1, -1)]


def countersink(thread, thread_clearance, head, head_clearance, angle_deg):
    """(passage of the thread, top of the cone, depth of the cone) for a countersunk screw: the thread and the head as measured, each with its tolerance, the cone at
    the angle of the head. Raises ValueError if the angle is not between 0 and 180 or the cone is not wider than the passage."""
    hole = thread + thread_clearance
    top = head + head_clearance
    if not 0 < angle_deg < 180 or top <= hole:
        raise ValueError("the angle (%g) must be between 0 and 180 and the cone (%g) wider than the passage of the thread (%g)" % (angle_deg, top, hole))
    return hole, top, (top - hole) / 2.0 / math.tan(math.radians(angle_deg) / 2.0)


def axis_holes(rollers):
    """Where the axes go through the base: on the line of the axes, at each roller."""
    return [(cx, 0.0) for cx, _ in rollers]


def pin_holes(rollers, pin_offset_y, both_sides):
    """Where the locking pins go through the base: at +Y and -Y of each axis, or at +Y only."""
    ys = [pin_offset_y, -pin_offset_y] if both_sides else [pin_offset_y]
    return [(cx, y) for cx, _ in rollers for y in ys]


def mark_band(base_thickness, margin, coin_depth, ring_height_ratio, coin_thickness):
    """(z_low, z_high) of the band of the flank where the maker text stands: from `margin` above the underside to `margin` under the top of the low ring round the
    coins (above it the wall steps in)."""
    ring_top = -coin_depth + ring_height_ratio * coin_thickness
    return -base_thickness + margin, ring_top - margin


def riser_height(height, height_min):
    """The height of the riser, or 0 if there is none. A height between 0 and the minimum is refused (ValueError), not changed."""
    if height == 0:
        return 0.0
    if height < height_min:
        raise ValueError("riser.height (%g) must be 0 (no riser) or at least riser.height_min (%g mm, the least that prints reasonably)" % (height, height_min))
    return float(height)


def screw_length(ear_thickness, riser, wood):
    """The least length of a fixing screw: through the ear, the riser, and `wood` mm into the wood."""
    return ear_thickness + riser + wood


def stl_deviation(mesh_volume, solid_volume):
    """The difference (%) between the volume of an exported mesh and the volume of the solid."""
    return abs(mesh_volume - solid_volume) / solid_volume * 100.0
