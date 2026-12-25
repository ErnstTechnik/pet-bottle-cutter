# Printing and assembly

**Status:** written from the model; the order of assembly was checked by the maintainer on 2026-12-13. The tool has cut a bottle. The lengths of the bolts are computed from the model.

> **A bare blade.** The blade is a utility blade with nothing round it. Fit it late, keep fingers clear of its edge, and take it out before changing anything else.

## Print
The parts were designed for FDM with a **0.4 mm nozzle** and **0.15 mm layers**, on a Prusa MK3S+. The settings are the maintainer's usual ones for PET recycled from bottles:

| Setting | Value |
|---|---|
| Printer, nozzle | Prusa MK3S+, 0.4 mm |
| Layer height | 0.15 mm, first layer 0.2 mm |
| Material | PET recycled from water bottles, 1.75 mm filament |
| Perimeters | 6 |
| Top and bottom layers | 6 and 6 |
| Infill | 20 %, gyroid |
| Supports | **only in the hexagonal pockets under the base** (none for the engraved texts) |
| Brim | none |
| Nozzle temperature | 265 °C first layer, then 260 °C (limits stringing) |
| Retraction | 1.5 mm at 35 mm/s, Z lift 0.2 mm |
| Extrusion multiplier | 1.15, **specific to this filament**: use your own |

The temperatures, the retraction and above all the multiplier belong to this home-made filament. With another material, start from your usual profile and keep the perimeters, the layers and the infill.

Load each STL as it is: it already lies on its printing face. Do not scale: the holes and pockets are sized for the hardware.

## Parts to print
| File | Copies | What it is |
|---|---:|---|
| `Base` | 1 | the plate that carries the two rollers |
| `Spacer_C`, `Spacer_O` | 1 each | they set the width of the strip; `C` is the **left** roller (marked `L`), `O` the **right** one (`R`) |
| `Top_C`, `Top_O` | 1 each | they clamp the blade (`L`, `R`) |
| `Knob_C`, `Knob_O` | 1 each | hand nuts |
| `StopDisc` | 0 or 1 | optional, a proposal: a stop for the bottle on the rod |
| `Riser` | 0 or 1 | only to raise the base |

The spacers of other widths are in the `stl` folder under names such as `Spacer_C_6mm.stl`: print a pair of the width you want.

## Hardware
| Item | Quantity |
|---|---:|
| M6 threaded rod, 300 mm (left axis, it also carries the bottle) | 1 |
| M6 hex bolt, 35 or 40 mm (right axis) | 1 |
| M6 hex bolt, 20 mm (locking pins) | 2 |
| M6 nut (2 more for the optional stop disc) | 3 |
| Countersunk wood screw, 4 mm, 90° head of 7.9 mm; at least 22 mm long without the riser, 32 mm with a 10 mm riser | 4 |
| 5-euro-cent coin | 2 |
| 9 mm utility blade (measured: 8.9 mm wide, 0.46 mm thick) | 1 |
| A wooden board to screw the base on | 1 |

![The parts laid out: the threaded rod, the two knobs, the two pin bolts, the two tops, the blade, the two spacers, and the base already screwed on its board with the coins and the right bolt in place](images/photo-2-parts.jpg)

## Assemble
1. **Under the base, before it is fixed to anything** (the board closes the pockets): slide the M6 bolt of 35 or 40 mm up through the **right** hole, its head in the hexagonal pocket; put a nut in the pocket of the **left** hole.
2. Screw the threaded rod into that nut, from above.
3. Press the two coins into their recesses.
4. Fix the base to the board with the four wood screws through the ears, the heads sinking into the cones. With a riser, it goes between the base and the board, both aligned: the axes and pins have their holes in it too.
5. Put the spacers on their axes, `L` on the rod and `R` on the bolt, the pin hole towards the back (+Y), the blade seat towards the front.
6. Lay the blade across the two seats, on the front side, **its edge towards the line of the two axes**, the ground face upwards.
7. Put the tops on their spacers, the arrow on top, towards the slot.
8. Push the two locking pins (M6 × 20) through the tops, heads up: they stop the parts from turning.
9. Put the knobs, a nut in each, and tighten by hand: the blade is pinched between spacer and top.

![The assembled tool, without the stop disc](images/photo-1-assembled.jpg)

**Optional, not tried: the stop disc.** A proposal to stop the bottle before it reaches the knob: the disc goes on the rod between two more nuts, at the height where the neck should stop (80 mm above the base in the model). The maintainer does not use it.

## Prepare the bottle and start the strip
1. Remove the cap, then cut off the bottom of the bottle with a craft knife.
2. With a pair of scissors, start the strip over 5 cm or more, going **counter-clockwise** seen from above (the bottle neck up, as it will sit on the tool).
3. Slide the bottle over the rod, neck upwards.
4. Slip the start of the strip between the two rollers, under the blade.
5. Pull the strip, pressing lightly on the bottle to keep it in contact with the parts.

## While cutting
- The bottle turns **clockwise**, seen from above: that way it tightens the left knob; the other way would loosen it.
- The arrows on the tops show where the strip comes out: towards the front, between the two tops.
- The bottle goes down as the strip is cut, and stops by itself when the knob jams in the neck.

## Take it apart, change the blade
Undo the knobs, pull the two pins, lift the tops, take the blade out. The base stays on its board.
