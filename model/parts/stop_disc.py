# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Stop disc: stands on the rod between two M6 nuts; the neck of the bottle stops on it (DN-002 section 4). Its diameter must exceed the
inner diameter of the neck, which is to be measured (stop_disc.diameter is [TBC])."""
import Part

from cadlib.geometry import V, cut_all, require_solid


def build(p, lay, rod_x):
    d = p.stop_disc
    d.positive("diameter", "thickness", "height")
    disc = Part.makeCylinder(d.diameter / 2.0, d.thickness, V(rod_x, 0, d.height - d.thickness))
    hole = Part.makeCylinder((p.hardware.m6_diameter + p.hardware.m6_hole_clearance) / 2.0, d.thickness + 2.0, V(rod_x, 0, d.height - d.thickness - 1.0))
    return require_solid(cut_all(disc, [hole], "StopDisc"), "StopDisc")
