# Dimensions

Written by `tools/report_dimensions.py` from `model/parameters.toml`: do not edit. **configured** = read from the parameter file (with its tag); **derived** = computed from the configured ones. The drawing with the parameter names is [`images/dimensions.svg`](images/dimensions.svg).

## Overall

| Dimension | Value | Kind | Source |
|---|---:|---|---|
| Base, length with its ears | 92.83 mm | derived | ears of the two rollers |
| Base, width with its ears | 48.42 mm | derived | ears on both sides |
| Height from the underside of the base to the top of the knobs | 38.3 mm | derived | base + spacer + recess + top + knob |
| Height with the riser | 48.3 mm | derived | the above + riser.height |

## Rollers and strip

| Dimension | Value | Kind | Source |
|---|---:|---|---|
| Diameter of the spacers, tops and knobs | 36 mm | configured | `rollers.diameter` [kept] |
| Distance between the two axes | 38 mm | configured | `rollers.axis_distance` [kept] |
| Slot between the rollers | 2 mm | derived | axis distance - diameter |
| Width of the strip (the spacers set it) | 8 mm | configured | `strip.width` [stated] |
| Height of a spacer at the blade seat | 8 mm | derived | strip.width + strip.height_offset |
| Height of a spacer, total | 8.3 mm | derived | seat + blade.recess_depth |
| Height of a top | 8 mm | configured | `top.height` [kept] |
| Height of a knob | 12 mm | derived | base_height + grip_height |
| Locking pin, from its axis | 10 mm | configured | `rollers.pin_offset_y` [kept] |

## Blade (utility blade, 9 mm)

| Dimension | Value | Kind | Source |
|---|---:|---|---|
| Width | 8.9 mm | configured | `blade.width` [measured] |
| Thickness | 0.46 mm | configured | `blade.thickness` [measured] |
| Recess of its seat | 0.3 mm | configured | `blade.recess_depth` [kept] |
| Pinch of the blade | 0.16 mm | derived | thickness - recess |
| Cutting edge, from the line of the axes | 4 mm | configured | `blade.edge_y` [kept] |
| Length of the bevel | 1.5 mm | configured | `blade.bevel_length` [measured] |
| Angle of the bevel | 17.05 deg | derived | atan(thickness / bevel length) |

## Base and riser

| Dimension | Value | Kind | Source |
|---|---:|---|---|
| Thickness of the base | 10 mm | derived | base.thickness_standalone (or _inline) |
| Thickness of the ears | 7 mm | derived | base thickness + base.plateau_top_z |
| Height of the riser (0: none) | 10 mm | configured | `riser.height` [stated] |
| Holes of the axes and pins | 6.1 mm | derived | m6_diameter + m6_hole_clearance |
| Hexagonal pockets of the nuts and heads, across flats | 10.1 mm | derived | m6_hex_key + m6_hex_tolerance |
| Recess of the coin, diameter | 21.45 mm | derived | coin diameter + base.coin_clearance |
| Screw passage through the ears | 4.1 mm | derived | m4_shank + m4_hole_clearance |
| Countersink, diameter | 8.2 mm | derived | m4_head + m4_head_clearance |
| Countersink, depth | 2.05 mm | derived | from the two diameters and the angle |

## Hardware to buy

| Dimension | Value | Kind | Source |
|---|---:|---|---|
| Fixing screws, least length | 32 mm | derived | ear + riser + 15 in the wood |
| Rod on the central axis, length | 300 mm | configured | `assembly.rod_length` [stated] |
