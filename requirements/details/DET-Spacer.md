# Details — Spacer

Register rules: [README](README.md). Parameters: `[details.spacer]` in `model/parameters.toml`.

## DET-Spacer-0001 — Flat on the outer flank
<a id="DET-Spacer-0001"></a>
- **Parameters:** none (the parameter label_flat_depth was removed on 2026-11-01)
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Function-0005
- **Why:** it was a flat of 1.0 mm depth cut on the round flank to give the engraved width a plane (10.83 mm wide). Replaced by the flat XZ face that the square quarter already has (DET-Spacer-0002): no extra cut, and a face 18 mm wide instead of 10.83 mm.
- **Requested by:** the maintainer (the text may go on the flank), 2026-10-31; withdrawn at his request, 2026-11-01.
- **Status:** Rejected
- **Verified by:** not applicable (removed).

## DET-Spacer-0002 — Engraved width on the flat XZ face
<a id="DET-Spacer-0002"></a>
- **Parameters:** `details.spacer.label_enabled`, `details.spacer.label_decimal`, `details.spacer.label_size_max`, `details.spacer.label_size_ratio`, `details.spacer.label_margin`, `details.spacer.label_size_min`
- **Kind:** functional, aesthetic
- **Realises:** REQ-BottleCutter-F-Function-0005
- **Why:** the width (`8,0`, `8,5`; one decimal always since 2026-11-01, separator `label_decimal`) is engraved on the flat face of the square quarter that looks towards −Y (the XZ face), centred on it and readable from the front, with the text library of `cadlib` (depth and font: `details.text`, DET-Text-0001 and DET-Text-0002) (`plane_cutter`; the cylinder version `cylinder_cutter`, recoded from the previous design, is in the library for round faces and is not used by the spacers). The text height is `min(label_size_max, label_size_ratio × height)` and stays `label_margin` from the edges, so it shrinks on small spacers; if the ink (a comma goes below the baseline) is still too high for the face, the text is scaled down to fit, down to `label_size_min`; below that it is an error, not a silent omission. Since 2026-11-01 the width always has one decimal (`8.0`, at the maintainer's request, written with a dot as he wrote it; `label_decimal = ","` gives `8,0`, whose comma goes below the baseline and costs height). On the 4 mm spacer, whose front face is lowered by the ramp (DET-Spacer-0003) to 3.24 mm, the text had to shrink below the legible size, so `label_margin` went from 1.0 to 0.9 mm (found by the build of the 4.5 mm spacer, whose `4,5` was 2.60 mm high for 2.50 mm of face).
- **Requested by:** the maintainer, 2026-11-01 (use the text library, and the flat face the square quarter offers); the text itself 2026-10-31.
- **Status:** Confirmed
- **Verified by:** "Spacer_C carries its engraved width" (2.77 mm³ for 8 mm), the library self-tests ("cadlib plane engraving…", "cadlib cylinder engraving…"); the orientation (not mirrored, centred) was checked on a section of the spacer on 2026-11-01, not by an automatic check.

![The engraved texts](../../docs/generated/figures/marks.svg)

*Figure generated from the model (see [Figures](../../docs/generated/Figures.md)).*

## DET-Spacer-0003 — Step and ramp beyond the blade
<a id="DET-Spacer-0003"></a>
- **Parameters:** `details.spacer.ramp_enabled`, `details.spacer.ramp_bottle_diameter`, `details.spacer.ramp_margin`, `details.spacer.ramp_common`, `details.spacer.ramp_widest`
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Function-0006 (geometry of the cut)
- **Why:** after the cut the lower edge of the bottle goes down one pitch per turn (DN-004). The square corner of the spacer, flat at the height of the cut, was in the way of that edge. The spacer therefore keeps a **flat seat under the blade** (the blade is horizontal, not tilted), then **steps down at the rear edge of the blade** and **slopes down towards −Y** under the edge, so that the bottle never touches it beyond the blade. The slope is **common to all widths** (sized for the widest strip, `ramp_widest`, so that a spacer of any width is safe) and for the **reference bottle** `ramp_bottle_diameter` (70 mm: the edge of a larger bottle goes down more slowly and clears the ramp even more); the clearance is `ramp_margin` (one printed layer, 0.15 mm, preferred to doubling the slope, see DN-004). The ramp exists **only outside the footprint of the top**: under the top there is no ramp, since the top holds the blade down there and the bottle does not pass: the surface there is the rear lip of the pocket of the blade (DET-Spacer-0004). Faces of the wedge are straight across the whole width. A ramp that would bring the front face below 1 mm, or would not fit, is an error.
- **Requested by:** the maintainer, 2026-11-01 (option A; common slope; margin of one layer; reference diameter 70 mm and a parameter; no ramp under the tops).
- **Status:** Confirmed
- **Verified by:** "bottle never touches Spacer_C/O beyond the blade" (measured distance ≥ 0.9 × `ramp_margin`: 0.146 mm at the worst, strip 9 mm and bottle 70 mm, for bottles of 70 / 80 / 100 mm and strips 4, 8 and 9 mm); the section figure `spacer_ramp.svg` (not an automatic check); nothing printed.

![The spacer beyond the blade](../../docs/generated/figures/spacer_ramp.svg)

*Figure generated from the model (see [Figures](../../docs/generated/Figures.md)).*

## DET-Spacer-0004 — Pocket of the blade, with a rear lip
<a id="DET-Spacer-0004"></a>
- **Parameters:** `details.spacer.blade_pocket`, `details.spacer.blade_pocket_clearance`
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Function-0004 (the blade is clamped between the spacers and the tops)
- **Why:** the recess of the blade (0.3 mm) was a seat that went on to the front face. It now has the width of the blade (Y = −13 .. −4 mm) plus a play at the rear edge (0.2 mm, the nominal 9 mm varies): the blade is **located** and cannot slide towards −Y if the clamping is weak. Behind it stays a **lip** of the height of the recess (0.3 mm). The lip exists only **under the footprint of the top**, where the bottle does not pass; outside it the ramp of DET-Spacer-0003 removes it, because the helical edge of the bottle would meet a lip there (the bottle goes down by about 0.5 mm at that place). So the rear lip is a stop on the chord of the circle of each roller (about ±12 mm round each axis at Y = −13), and outside it the step of the ramp only marks the rear edge of the blade.
- **Requested by:** the maintainer, 2026-11-01 (an imprint that takes the width of the blade into account, not continued towards −Y); restriction to the footprint of the tops by the assistant, to keep the ramp.
- **Status:** Confirmed
- **Verified by:** "Spacer_C/O: the blade sits in its pocket with the play asked" (the lip exists and its distance to the blade is the play, 0.200 mm), "Bottle wall … never touches Spacer_C/O beyond the blade" (unchanged, 0.196 / 0.247 / 0.316 mm at 8 mm); nothing printed, the real blade not measured.

## DET-Spacer-0005 — Letter and width on the outer flank
<a id="DET-Spacer-0005"></a>
- **Parameters:** `details.spacer.label_outer_enabled`
- **Kind:** functional, assembly
- **Realises:** REQ-BottleCutter-F-Function-0005 (the selected width is readable)
- **Why:** the two spacers are two parts (the blade seat is on one side) and must be told apart as the tops are: the letter of the roller, `L` (central) or `R`, and the width are engraved together (`L 8.0`, `R 8.0`) on the **outer flank**, the round side away from the slot, centred on the roller axis line, reading towards −Y, with the library's cylinder engraving (same size, margin and depth as the width on the front face). The outer side is the same whichever side the blade is on, and the machine can be inverted (REQ-BottleCutter-F-Variants-0007). The first version put the width on the +Y side, which cannot be used: the pin holes are there (maintainer, 2026-11-01).
- **Requested by:** the maintainer, 2026-11-01 (the width opposite to the blade; then on the outer side, with the L and R forgotten before).
- **Status:** Confirmed
- **Verified by:** "Spacer_C/O carries its letter and its width on the outer flank" (10.8 mm³ for `L 8.0`, 12.7 mm³ for `R 8.0`); the figure `face_marks.svg`.
