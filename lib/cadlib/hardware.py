# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Standard hardware as solids: pockets to cut ("negative") and parts to show ("positive"). All along +Z from z = 0, centred on X = Y = 0."""
import math

import FreeCAD
import Part

from cadlib.geometry import V, hexagon_face


def hex_pocket(across_flats, tol, depth):
    """Prism that leaves a hexagonal pocket of the given depth (a bolt head or a nut), tolerance added to the across-flats size."""
    return hexagon_face(across_flats + tol).extrude(V(0, 0, depth))


def round_hole(diameter, length, clearance=0.0):
    return Part.makeCylinder((diameter + clearance) / 2.0, length)


def hex_bolt_hole(shank_diameter, shank_clearance, across_flats, hex_tol, head_depth, length):
    """Head pocket (z 0..head_depth) and shank hole (z 0..length) of a hex bolt entered from z = 0."""
    return hex_pocket(across_flats, hex_tol, head_depth).fuse(round_hole(shank_diameter, length, shank_clearance))


def countersunk_hole(shank_diameter, head_diameter, head_height, depth_below, clear_above=10.0):
    """Hole for a countersunk screw whose head surface is at z = 0 (open upwards by clear_above); the shank goes down depth_below."""
    shank = Part.makeCylinder(shank_diameter / 2.0, depth_below + head_height)
    shank.translate(V(0, 0, -depth_below))
    cone = Part.makeCone(shank_diameter / 2.0, head_diameter / 2.0, head_height)
    cone.translate(V(0, 0, -head_height))
    cap = Part.makeCylinder(head_diameter / 2.0, clear_above)
    return shank.fuse(cone).fuse(cap)


def nut(across_flats, height, thread_diameter):
    body = hexagon_face(across_flats).extrude(V(0, 0, height))
    return body.cut(Part.makeCylinder(thread_diameter / 2.0, height))


def hex_bolt(shank_diameter, shank_length, across_flats, head_height):
    """Head at z 0..head_height, shank above it (z head_height..head_height+shank_length)."""
    head = hexagon_face(across_flats).extrude(V(0, 0, head_height))
    shank = Part.makeCylinder(shank_diameter / 2.0, shank_length)
    shank.translate(V(0, 0, head_height))
    return head.fuse(shank)


def rod(diameter, length):
    return Part.makeCylinder(diameter / 2.0, length)
