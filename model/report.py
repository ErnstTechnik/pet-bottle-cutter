# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The table of the dimensions of the tool, configured and derived, in pure Python (no FreeCAD): docs/Dimensions.md is this table for the reference parameter
file, written by tools/report_dimensions.py. A configured row carries the tag of its line in the parameter file; a derived one says how it is computed."""
import math
import re

import plan
from layout import Layout

_SECTION = re.compile(r"^\s*\[([A-Za-z0-9_.]+)\]")
_VALUE = re.compile(r"^\s*([A-Za-z0-9_]+)\s*=.*?#\s*\[(stated|measured|assumed|kept|TBC|illustration)\]")


def tags(path):
    """{'section.key': tag} of every value of the parameter file that carries a tag in its comment."""
    found, section = {}, ""
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            head = _SECTION.match(line)
            if head:
                section = head.group(1)
                continue
            value = _VALUE.match(line)
            if value:
                found["%s.%s" % (section, value.group(1))] = value.group(2)
    return found


def number(value):
    """A length without useless zeros: 8, 8.3, 0.46."""
    return ("%.2f" % value).rstrip("0").rstrip(".")


def values(p):
    """The derived lengths, by name: the single place where the table and the drawing take them from."""
    lay = Layout(p)
    hw, ears = p.hardware, p.details.base
    reach = lay.radius + ears.ear_reach
    centres = plan.ear_centres(list(lay.rollers.values()), reach, ears.ear_angle)
    xs, ys = [c[0] for c in centres], [c[1] for c in centres]
    hole, cone, depth = plan.countersink(hw.m4_shank, hw.m4_hole_clearance, hw.m4_head, hw.m4_head_clearance, hw.m4_head_angle)
    ear = lay.base_thickness + p.base.plateau_top_z
    riser = plan.riser_height(p.riser.height, p.riser.height_min)
    return {
        "base_length": max(xs) - min(xs) + 2 * ears.ear_radius,
        "base_width": max(ys) - min(ys) + 2 * ears.ear_radius,
        "base_thickness": lay.base_thickness,
        "ear_thickness": ear,
        "riser": riser,
        "diameter": 2 * lay.radius,
        "axis_distance": lay.axis_distance,
        "slot": lay.slot_width,
        "spacer": lay.spacer_height,
        "spacer_total": lay.spacer_total,
        "top": lay.top_height,
        "knob": lay.knob_height,
        "stack": lay.stack_top,
        "height": lay.base_thickness + lay.stack_top,
        "axis_hole": hw.m6_diameter + hw.m6_hole_clearance,
        "pin_offset": p.rollers.pin_offset_y,
        "hex_pocket": hw.m6_hex_key + hw.m6_hex_tolerance,
        "coin_recess": lay.coin_diameter,
        "screw_hole": hole,
        "screw_cone": cone,
        "screw_cone_depth": depth,
        "screw_length": plan.screw_length(ear, riser, p.checks.min_screw_in_wood),
        "blade_pinch": p.blade.thickness - lay.recess,
        "bevel_angle": math.degrees(math.atan(p.blade.thickness / p.blade.bevel_length)),
    }


# (heading, [(label, value key or parameter, unit, how)]) -- `how` is None for a configured value (the label of the source is the parameter), else the formula in words
TABLE = (
    ("Overall", [
        ("Base, length with its ears", "base_length", "mm", "ears of the two rollers"),
        ("Base, width with its ears", "base_width", "mm", "ears on both sides"),
        ("Height from the underside of the base to the top of the knobs", "height", "mm", "base + spacer + recess + top + knob"),
        ("Height with the riser", None, "mm", "the above + riser.height"),
    ]),
    ("Rollers and strip", [
        ("Diameter of the spacers, tops and knobs", "rollers.diameter", "mm", None),
        ("Distance between the two axes", "rollers.axis_distance", "mm", None),
        ("Slot between the rollers", "slot", "mm", "axis distance - diameter"),
        ("Width of the strip (the spacers set it)", "strip.width", "mm", None),
        ("Height of a spacer at the blade seat", "spacer", "mm", "strip.width + strip.height_offset"),
        ("Height of a spacer, total", "spacer_total", "mm", "seat + blade.recess_depth"),
        ("Height of a top", "top.height", "mm", None),
        ("Height of a knob", "knob", "mm", "base_height + grip_height"),
        ("Locking pin, from its axis", "rollers.pin_offset_y", "mm", None),
    ]),
    ("Blade (utility blade, 9 mm)", [
        ("Width", "blade.width", "mm", None),
        ("Thickness", "blade.thickness", "mm", None),
        ("Recess of its seat", "blade.recess_depth", "mm", None),
        ("Pinch of the blade", "blade_pinch", "mm", "thickness - recess"),
        ("Cutting edge, from the line of the axes", "blade.edge_y", "mm", None),
        ("Length of the bevel", "blade.bevel_length", "mm", None),
        ("Angle of the bevel", "bevel_angle", "deg", "atan(thickness / bevel length)"),
    ]),
    ("Base and riser", [
        ("Thickness of the base", "base_thickness", "mm", "base.thickness_standalone (or _inline)"),
        ("Thickness of the ears", "ear_thickness", "mm", "base thickness + base.plateau_top_z"),
        ("Height of the riser (0: none)", "riser.height", "mm", None),
        ("Holes of the axes and pins", "axis_hole", "mm", "m6_diameter + m6_hole_clearance"),
        ("Hexagonal pockets of the nuts and heads, across flats", "hex_pocket", "mm", "m6_hex_key + m6_hex_tolerance"),
        ("Recess of the coin, diameter", "coin_recess", "mm", "coin diameter + base.coin_clearance"),
        ("Screw passage through the ears", "screw_hole", "mm", "m4_shank + m4_hole_clearance"),
        ("Countersink, diameter", "screw_cone", "mm", "m4_head + m4_head_clearance"),
        ("Countersink, depth", "screw_cone_depth", "mm", "from the two diameters and the angle"),
    ]),
    ("Hardware to buy", [
        ("Fixing screws, least length", "screw_length", "mm", "ear + riser + %s in the wood"),
        ("Rod on the central axis, length", "assembly.rod_length", "mm", None),
    ]),
)


def dimensions(p, tagged):
    """[(heading, [(label, value text, 'configured' or 'derived', source)])] for the parameters p."""
    derived = values(p)
    result = []
    for heading, rows in TABLE:
        out = []
        for label, key, unit, how in rows:
            if key is None:
                value, how_text = derived["height"] + derived["riser"], how
            elif how is None:
                section, name = key.rsplit(".", 1)
                node = p
                for part in section.split("."):
                    node = getattr(node, part)
                value, how_text = getattr(node, name), "`%s`%s" % (key, " [%s]" % tagged[key] if key in tagged else "")
            else:
                value = derived[key]
                how_text = how % number(p.checks.min_screw_in_wood) if "%s" in how else how
            out.append((label, "%s %s" % (number(value), unit), "configured" if how is None and key is not None else "derived", how_text))
        result.append((heading, out))
    return result


def markdown(tables):
    lines = ["# Dimensions", "",
             "Written by `tools/report_dimensions.py` from `model/parameters.toml`: do not edit. **configured** = read from the parameter file (with its tag); "
             "**derived** = computed from the configured ones. The drawing with the parameter names is [`images/dimensions.svg`](images/dimensions.svg)."]
    for heading, rows in tables:
        lines += ["", "## " + heading, "", "| Dimension | Value | Kind | Source |", "|---|---:|---|---|"]
        lines += ["| %s | %s | %s | %s |" % row for row in rows]
    return "\n".join(lines) + "\n"
