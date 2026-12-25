# Design and trials

How the cutter works, what was tried and dropped, and what is measured. Every value of the default design is in [`Dimensions.md`](Dimensions.md). A statement is `measured` (with a caliper), `observed` (seen on the tool), `stated` (said by the maintainer) or `reasoned` (worked out, not tried).

## How it works
The bottle, bottom cut off, is slid over a long M6 rod, which comes out through the neck: the rod keeps it upright. Its wall goes down between two rollers, `L` (on the rod) and `R`, and meets a utility blade lying flat across both, at a height above the base equal to the width of the strip. The strip leaves towards the front through the slot between the rollers.

- **The base under the cut** is flat at the level of the bottom of the strip and has the outline of the rollers, so that the lower edge of the bottle stays supported where it is cut. `reasoned`
- **Spacers** carry the blade: their height is the width of the strip. The blade sits in a pocket 0.3 mm deep, two layers, and is pinched by the **tops**: it is 0.46 mm thick (`measured`).
- **A narrow slot with parallel faces**: a quarter of each roller is square instead of round, so that the strip cannot twist after the cut. `reasoned`
- **Beyond the blade the spacers are lowered** into a ramp, so that the edge of the bottle, which goes down one strip width per turn, does not catch on them. `reasoned`
- **Turn the bottle clockwise**, seen from above: it then tightens the left knob instead of loosening it. `stated`
- **The cut ends by itself**: the bottle stops going down when the knob jams in its neck. `observed` A disc on the rod to stop it earlier is only a proposal (`StopDisc`, optional): the maintainer has not used it.
- **Coins**: two 5-cent coins under the slot give a hard, smooth face where the bottle rubs.
- **Ears** take countersunk screws into a wooden board; a **riser** of the same outline raises the base if wanted.

## Tried and dropped
| Idea | Why it was dropped |
|---|---|
| The previous version of the tool (round base of 80 mm) | The strip was very irregular, 3 to 8 mm, and sometimes severed; the bottle did not always go down. `stated` |
| Extra rod holes beside the roller, on a tab of the base | Withdrawn by the maintainer before printing. |
| A first print of the base without play | The cones of the ears were too small for the screws; holes, cones and hexagonal pockets now have a clearance on the measured hardware. `observed` |
| The text `v1` on the base | No room for it on the flanks. |

## Measured
| What | Value |
|---|---|
| Blade: width, thickness, length of the bevel | 8.9 mm, 0.46 mm, 1.5 mm (17 degrees) |
| M6 nut: across flats, height; head of the bolt | 9.9 mm, 4.9 mm; 4.1 mm (4.4 with its marking) |
| Head of the wood screw | 7.9 mm |
| 5-cent coin | 21.25 mm |

## Not settled
- **Which face of the blade is ground.** The model draws the bevel on the upper face; by reasoning alone the lower face would help the bottle go down, at the price of a strip 0.46 mm wider. `reasoned`
- The regularity of the width, the pulling force and the other strip widths have not been measured.
- The STL of the base has one edge shared by two walls, where the two coin recesses touch.
