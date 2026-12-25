# Functional Requirements — Function

Sub-function: **Function** — what the PET Bottle Cutter does.

Status: Draft (2026-10-31). Each requirement is marked **Confirmed** (stated by the maintainer) or **Proposed** (to be confirmed); a value in `[TBC]` is an open item: do not design against it before it is resolved.
See also: the design requirements, not written yet.

## REQ-BottleCutter-F-Function-0001 — Cut a bottle into one strip
<a id="REQ-BottleCutter-F-Function-0001"></a>
**Confirmed 2026-10-31.** The tool shall cut the cylindrical wall of a PET bottle into one continuous strip of constant width.
The strip is the input of a separate machine (the Petamentor v2, which melts and spins it into filament); the tool does not depend on that machine to work (see `REQ-BottleCutter-F-Variants-0001`).

## REQ-BottleCutter-F-Function-0002 — Strip width
<a id="REQ-BottleCutter-F-Function-0002"></a>
**Confirmed 2026-10-31** (revised). The strip width shall be selectable in steps of 0.5 mm by exchanging parts, without machining. The range is not fixed: the widest useful strip is set by the bore of the extruder that melts it (1.5 mm for the maintainer's Petamentor v2) and by the wall thickness of the bottle. For the maintainer's setup the widest strip is 8 to 9 mm (stated); wider, the nozzle cannot take the plastic and the filament breaks.
The repository shall therefore provide the set of printable spacers for a given bore and wall thickness (`REQ-BottleCutter-F-Function-0007`), the STL files being published so that others with other bottles or nozzles can print theirs. The default published set and its range are `[TBC]`.

## REQ-BottleCutter-F-Function-0003 — Bottle diameter
<a id="REQ-BottleCutter-F-Function-0003"></a>
**Confirmed 2026-10-31.** The tool shall cut bottles whose cylindrical section has a diameter from 70 mm to 100 mm. The reference bottle has a diameter of 80 mm (the maintainer holds a large stock of them).
Verification: cutting a bottle of each end of the range and of the reference diameter (bench log). The bottle diameter is not a driving dimension of the design (stated 2026-10-31: the old `bottle_min_diam` is left over from an earlier, different design): no parameter shall depend on it.

## REQ-BottleCutter-F-Function-0004 — Blade
<a id="REQ-BottleCutter-F-Function-0004"></a>
**Confirmed 2026-10-31.** The cutting element shall be a standard 9 mm utility-knife blade, clamped between the parts of the tool (no adhesive, no permanent fixing), and replaceable by the user.
There is a single blade. It lies along X, on the negative-Y side of the axes, with its cutting edge towards positive Y, and sits in a recess of the spacer (the shoulder locates it) under the top. The depth of the recess (0.3 mm in the previous design) is empirical: it shall be a named parameter, to be set from measurements.
The edge is ground on one face (`blade.bevel_side`: upper face by default; `blade.bevel_length`: 1.5 mm measured, which is 17.0° on the 0.46 mm thickness; 2026-11-01); the side to use is open, see `docs/design-notes/DN-005-bevel-of-the-blade.md`, and the notice says which side is up.
**Measured 2026-11-01 (the maintainer's blade):** thickness 0.46 mm, width 8.9 mm, bevel 1.5 mm long. Every dimension that depends on them must cite this requirement and be recomputed from these values (`blade.thickness`, `blade.width`, `blade.bevel_length`). The recess of the blade stays **0.3 mm = two layers of 0.15 mm** (stated 2026-11-01): the blade (0.46 mm) is pinched by 0.16 mm between the spacer and the top. A recess of 0.45 mm (three layers) would pinch it by 0.01 mm only, judged too little for the clamping; the build checks that the recess is a whole number of layers and that the pinch is at least `checks.min_blade_squeeze` (0.1 mm). The width of a blade varies from one make to another: the pocket has a play (`details.spacer.blade_pocket_clearance`, DET-Spacer-0004).

## REQ-BottleCutter-F-Function-0005 — Selected width is readable
<a id="REQ-BottleCutter-F-Function-0005"></a>
**Proposed.** The width a set of parts selects shall be legible on the parts without measuring them, so that a wrong spacer is noticed at assembly. The mark may be on the flank of the spacer as well as on a face (confirmed 2026-10-31); it shall not lie on the surface that bears the blade, and its size shall shrink with the height of the spacer so that it fits the smallest ones. On the spacers it is engraved on the flat face of the square quarter that looks towards -Y, where it is read from the front (confirmed 2026-11-01).

## REQ-BottleCutter-F-Function-0006 — Principle of operation
<a id="REQ-BottleCutter-F-Function-0006"></a>
**Under review.** Previous design (2026-10-31): the bottle hangs on a 300 mm rod, the axis of the bottle, that goes through its neck. It turns clockwise seen from above, going down under its own weight as the blade cuts it. It is not straight (the cut is 19 mm from the rod, the wall of the bottle is 35 to 50 mm from its axis), rests on the base and rubs on it; the operator pulls the strip by hand. See `docs/design-notes/DN-001-raised-contact-and-parallel-slot.md`.
**Observed failure of this principle (stated 2026-10-31):** when the strip is pulled, the bottle does not always go down, and the pull is not straight. The strip comes out irregular, from 3 to 8 mm, and is sometimes severed because the bottle rises. The principle must be replaced or corrected; see `REQ-BottleCutter-F-Performance-0004`. A requirement on the mechanism is written only after the maintainer has chosen a design.
**Geometry of the cut (stated 2026-11-01).** The lower, cylindrical part of the bottle ends in a **helix** whose pitch is the height of the cut (the strip width). The strip leaves tangentially between the spacers, over a few centimetres, in one piece with the bottle: it is the band of the wall under the blade, which goes on straight through the slot while the rest of the wall follows the circle. The model draws it (`assembly.strip_length`, illustration) and checks that it passes the slot clear of the spacers (REQ-BottleCutter-F-Function-0001).
After the blade, the top of each spacer steps down and slopes towards −Y so that the edge of the bottle, which goes down after the cut, never touches it (`DET-Spacer-0003`, DN-004); the blade stays horizontal and the residual error goes into the tolerances.

![The bottle and the strip](../../docs/generated/figures/strip_plan.svg)

*Figure generated from the model.*

## REQ-BottleCutter-F-Function-0007 — Choosing the width
<a id="REQ-BottleCutter-F-Function-0007"></a>
**Confirmed 2026-10-31.** The repository shall provide a calculation tool (a script, and an abacus in the documentation) that gives, from the extruder bore and the wall thickness of the bottle, the widest strip the extruder accepts, the recommended width with a margin, and the height of the spacer that selects it. The factors that are not known in advance (how much of the bore the strip can fill, the offset between the spacer height and the real width) are parameters, set from measurements recorded in the bench log. A parameter's value is never assumed.

## REQ-BottleCutter-F-Function-0008 — Direction of rotation
<a id="REQ-BottleCutter-F-Function-0008"></a>
**Confirmed 2026-11-01** (advice of use stated by the maintainer). The bottle shall be turned **clockwise**, seen from above. In that direction the wall of the bottle, rubbing on the left knob (the one of the central roller, C), turns it in the direction that tightens it (M6 nut, right-hand thread: assumed, not checked); turned the other way it would loosen it.
The model is built for this direction only: the bottle wall goes towards −Y in the slot, the helical edge goes down in that direction, the blade is on the −Y side and the ramp is on the same side (`REQ-BottleCutter-F-Function-0006`, `DET-Spacer-0003`). The direction must be written in the instructions of use (`TODO.md`). Not measured: the friction torque on the knob, and whether it is enough to loosen a nut turned the wrong way.

