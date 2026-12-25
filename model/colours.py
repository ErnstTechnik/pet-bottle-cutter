# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The colour of each object of the model, in pure Python (no FreeCAD): the live model in the interface (model/gui_regenerate.py), the .FCStd (model/fc_colour.py), the
pictures and the checks of the colours (tools/colour_fcstd.py --verify) all read it here."""

COLOURS = {"Base": (0.75, 0.75, 0.78), "Spacer": (0.85, 0.35, 0.30), "Top": (0.30, 0.45, 0.85), "Knob": (0.95, 0.80, 0.25), "StopDisc": (0.40, 0.75, 0.50),
           "Riser": (0.62, 0.72, 0.66), "Blade": (0.55, 0.55, 0.60), "Coin": (0.85, 0.55, 0.30), "BottleWall": (0.60, 0.85, 0.95), "Strip": (0.25, 0.75, 0.60)}
HARDWARE = (0.95, 0.60, 0.80)
TRANSPARENT = {"BottleWall": 70}          # percent


def colour_of(name):
    """The colour of an object by the start of its name; the hardware (rod, nuts, bolts, pins) has its own."""
    for key, rgb in COLOURS.items():
        if name.startswith(key):
            return rgb
    return HARDWARE
