# Functional Requirements — Variants

Sub-function: **Variants** — the tool exists in two forms that share their cutting parts.

Status: Draft (2026-10-31).

## REQ-BottleCutter-F-Variants-0001 — Standalone variant
<a id="REQ-BottleCutter-F-Variants-0001"></a>
**Confirmed 2026-10-31.** The *standalone* variant shall work on its own: it is screwed to a board, which may or may not be the board of the Petamentor v2. The strip is made first, then fed to the Petamentor v2 by hand.

## REQ-BottleCutter-F-Variants-0002 — No mechanical interface with the Petamentor
<a id="REQ-BottleCutter-F-Variants-0002"></a>
**Confirmed 2026-10-31.** Neither variant shall depend on a fixing pattern or a dimension of the Petamentor v2. The fixing to the board is free (no constraint on the position of the screws). Reference fixing (stated 2026-11-01): four M4 countersunk screws into a wooden board, through the ears of the base; other fixings are to be defined later (`TODO.md`).

## REQ-BottleCutter-F-Variants-0003 — Inline variant
<a id="REQ-BottleCutter-F-Variants-0003"></a>
**Confirmed 2026-10-31.** The *inline* variant (called the *interface* variant in the maintainer's notes) shall cut the bottle progressively, while the Petamentor v2 consumes the strip.
The base height is the only difference with the standalone variant (stated 2026-10-31); `REQ-BottleCutter-F-Variants-0004`.

## REQ-BottleCutter-F-Variants-0004 — Base height
<a id="REQ-BottleCutter-F-Variants-0004"></a>
**Confirmed 2026-10-31** as a key dimension of the inline variant. The height of the base shall be a named driving parameter, different between the two variants, and a test shall fail if the model does not follow it.
The height of the inline variant shall match the height of the extruder of the Petamentor v2 (stated 2026-10-31). Open item `[TBC]`: the two values, and the point of the extruder that is measured. The previous design used 10 mm (15 mm in an earlier state).

## REQ-BottleCutter-F-Variants-0005 — Shared cutting parts
<a id="REQ-BottleCutter-F-Variants-0005"></a>
**Proposed.** The parts that cut (spacers, tops, knobs, blade clamping) shall be the same in both variants; only the base and what it carries differ. A change to a shared part is a change to both variants.

## REQ-BottleCutter-F-Variants-0006 — The base is not tied to one mounting direction
<a id="REQ-BottleCutter-F-Variants-0006"></a>
**Confirmed 2026-11-01** as an intent. The base shall allow the tool to be mounted in another direction: the holes that take the locking pins are placed symmetrically, about the line of the roller axes and about the slot plane, and so is the rest of the base as far as the function allows.
Stated 2026-11-01: a spacer has a single pin hole because the blade lies on the other side; the machine is inverted by swapping the left and right pieces and turning each by 180° (`REQ-BottleCutter-F-Variants-0007`).
Open item `[TBC]`: which directions of the base are wanted (a mirror image, a half-turn, both). The pin pocket of a top is at +Y and the base now has pin holes at ±Y (DET-Base-0006). The first model measures what is and is not symmetric (`model/checks.py`).

## REQ-BottleCutter-F-Variants-0007 — Inverting the machine
<a id="REQ-BottleCutter-F-Variants-0007"></a>
**Confirmed 2026-11-01.** The machine can be inverted, with the blade on the other side, by swapping the left and right pieces and turning each by 180°. The tops are therefore **not** interchangeable: they are a left and a right piece, marked `L` and `R` on their edge (`DET-Top-0003`). (This replaces a first wording, "interchangeable tops", withdrawn the same day.)
The base is made for it: the pedestal has the square of the spacers on both Y sides (`DET-Base-0007`) and the pin holes are on both sides (`DET-Base-0006`).
Open item `[TBC]`: the first model does not check the inverted assembly (the swapped and turned pieces on the base: footprint, pin holes at the other side, blade seat).

## REQ-BottleCutter-F-Variants-0008 — Riser under the base
<a id="REQ-BottleCutter-F-Variants-0008"></a>
**Confirmed 2026-11-11.** A **riser** (*réhausseur*) shall raise the base: a part that goes **under** the base, with **exactly the same outline** (the lugs, their fillets and the ring round the coins included), and a **height set by a parameter**, 10 mm by default (`riser.height`). The least height is **2 mm** (`riser.height_min`, the least that prints reasonably); a height between 0 and 2 mm is an error, and 0 means no riser. **Its purpose is to adjust the height of the base**: for a fixed configuration the base is printed directly at the right thickness (`base.thickness_standalone`), without a riser (stated 2026-11-11).
It has the **passages of the fixing screws** at the four lugs, so that the wood screws go through the lug of the base (the head sinks into its countersink), then through the riser, into the wood: the screws must be at least the lug (7 mm) + the riser + 15 mm of wood long (the build reports the length: 32 mm for 10 mm of riser). The passage is 4.1 mm in the lugs of the base and in the riser, the same tolerance for both (the 4 mm thread + `hardware.m4_hole_clearance`, 0.1 mm, stated 2026-11-11).
It has also the **holes of the axes and of the locking pins**, as the base has them (6.1 mm, the M6 tolerance): the rods and the pins may go on through the riser (threaded rods instead of screws, for example), and they **align the riser on the base**. The nuts and the heads of the bolts stay in their pockets under the base: they must be in place before the base is set on the riser, which closes the pockets.
The outline is read **from the base itself** (a section just above its underside), so that it follows every later change of the base. The riser is built and checked with the other parts (`model/parts/riser.py`), exported as `Riser.stl`, and shown in the assembly under the base.
**Printing (stated 2026-11-11):** the parts printed so far have a 30 % infill; the maintainer plans 15 % for the riser and the next prints. The riser is a solid plate in the model (33 cm³ at 10 mm): the infill is the slicer's, not modelled. Open: whether a designed ribbing would beat the slicer's gyroid (see the answer of 2026-11-11 in TODO.md).
