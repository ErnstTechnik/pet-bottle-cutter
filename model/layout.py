# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Values derived from the parameters, computed once and used by every part: heights of the stack, positions of the rollers.
Nothing is written twice: a part asks the layout, never recomputes."""
from cadlib.params import ParameterError


class Layout:
    def __init__(self, p):
        self.variant = p.variant.one_of("name", ("standalone", "inline"))
        p.base.positive("thickness_standalone", "thickness_inline")
        self.base_thickness = p.base.thickness_standalone if self.variant == "standalone" else p.base.thickness_inline
        self.radius = p.rollers.positive("diameter", "axis_distance").diameter / 2.0
        self.axis_distance = p.rollers.axis_distance
        self.slot_x = self.axis_distance / 2.0
        self.slot_width = self.axis_distance - p.rollers.diameter
        if p.base.coin not in p.coins:
            raise ParameterError("base.coin = %r is not a coin of [coins.*]: %s" % (p.base.coin, sorted(p.coins.as_dict())))
        self.coin = getattr(p.coins, p.base.coin).positive("diameter", "thickness")
        self.coin_label = self.coin.label
        self.coin_diameter = self.coin.diameter + p.base.coin_clearance          # the recess
        self.coin_thickness = self.coin.thickness
        self.coin_offset_y = self.coin_diameter / 2.0 + p.base.coin_gap / 2.0     # the two coins at Y = +/- this
        if self.slot_width <= 0:
            raise ParameterError("rollers.axis_distance (%g) must exceed rollers.diameter (%g): the slot would have no width" % (self.axis_distance, p.rollers.diameter))
        self.strip_width = p.strip.positive("width").width
        self.spacer_height = self.strip_width + p.strip.height_offset
        if self.spacer_height <= 0:
            raise ParameterError("strip.width + strip.height_offset must be > 0")
        self.recess = p.blade.positive("recess_depth").recess_depth
        self.spacer_total = self.spacer_height + self.recess
        self.top_z0 = self.spacer_total
        self.top_height = p.top.positive("height").height
        self.knob_z0 = self.top_z0 + self.top_height
        self.knob_height = p.knob.positive("base_height", "grip_height").base_height + p.knob.grip_height
        self.stack_top = self.knob_z0 + self.knob_height
        # name -> (X of the axis, side the flat face looks to: +1 towards +X, -1 towards -X)
        self.rollers = {"C": (0.0, +1), "O": (self.axis_distance, -1)}
