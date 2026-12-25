# PET Bottle Cutter (strip cutter for filament)

A small tool that cuts a PET bottle into one continuous strip of constant width: two rollers, a narrow slot and one ordinary 9 mm utility blade. The strip is the raw material for making filament.

- **The spacers set the width** of the strip: 8 mm by default, 4 to 9 mm in the files.
- Screwed on a wooden board; an optional riser raises it.
- Since the maintainer built it, everything they have printed is PET made from strips cut with it.

**It holds a bare blade: handle with care.**

## Use
Remove the cap and cut off the bottom of the bottle. Start the strip with scissors over 5 cm or more, counter-clockwise seen from above. Slide the bottle over the rod, slip the strip between the rollers under the blade, and pull, pressing lightly on the bottle.

## Hardware
M6 threaded rod (300 mm), one M6 bolt of 35 or 40 mm, two of 20 mm, three M6 nuts (two more for the optional stop disc), four 4 mm countersunk wood screws, two 5-euro-cent coins, one 9 mm utility blade.

## Print
The STL files already lie on their printing face; do not scale them. Settings used:

| Setting | Value |
|---|---|
| Printer, nozzle | Prusa MK3S+, 0.4 mm |
| Layer height | 0.15 mm, first layer 0.2 mm |
| Material | PET recycled from water bottles, 1.75 mm filament |
| Perimeters | 6 |
| Top and bottom layers | 6 and 6 |
| Infill | 20 %, gyroid |
| Supports | only in the hexagonal pockets under the base |
| Nozzle temperature | 265 °C first layer, then 260 °C |
| Retraction | 1.5 mm at 35 mm/s, Z lift 0.2 mm |

The assembly notice is in the archive (`docs/Assembly.md`).

## Make your own
Every part is generated with FreeCAD from one parameter file: strip width, blade, coin, screws. Sources: https://github.com/ErnstTechnik/pet-bottle-cutter

Designed by ErnstTechnik, made with the assistance of Claude. Models: CC BY-SA 4.0. Scripts: GPL-3.0-or-later.
