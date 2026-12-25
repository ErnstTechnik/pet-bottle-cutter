# Details — Top

Register rules: [README](README.md). Parameters: `[details.top]` in `model/parameters.toml`.

## DET-Top-0001 — Short flat face towards the slot
<a id="DET-Top-0001"></a>
- **Parameters:** `details.top.straight_len`, `details.top.blend_end_y`, `details.top.blend_tension`
- **Kind:** functional, aesthetic
- **Realises:** REQ-BottleCutter-F-Function-0006 (the bottle wall must pass above the blade)
- **Why:** the top has the quarter square of the spacer only over 6 mm, then joins the circle: it covers the start of the blade, and the bottle wall that remains above the blade still passes (DN-001, section 4.1). The 6 mm are the assistant's choice. **The end of the face is blended** (option 2 chosen by the maintainer, 2026-11-01): the face used to stop abruptly with a step of 1.03 mm; it is now taken back to the circle by a cubic curve, tangent to the face at Y = −6 and tangent to the circle at Y = −`blend_end_y` (11 mm), so the guide ends in a feather edge instead of a step (`blend_end_y` = 0 gives the old end). `blend_tension` (0.5, the assistant's choice) is the handle of the curve at the end of the face: with 1.0 the curve is rounder but comes within 0.282 mm of the 70 mm wall, under the 0.3 required; with 0.5 it keeps 0.313 mm. The same footprint limits the ramp of the spacers (DET-Spacer-0003). The tip is thinner than the nozzle (0.4 mm) over about 3 mm: the slicer will stop it a little before. Compared with the abrupt end, the guide holds 3.7 mm² more in plan (about 30 mm³ per top).
- **Requested by:** the maintainer (the straight part is only a few mm), 2026-11-01.
- **Status:** Provisional
- **Verified by:** "wall of a N mm bottle clears the tops and knobs" (0.313, 0.382 and 0.479 mm for 70, 80 and 100 mm with the blended end; 0.325, 0.391 and 0.484 mm with the abrupt one; fails with 14 mm); "Top_C/O: the end of the guide is blended, not a step" (absent when `blend_end_y` = 0).

![The end of the guide of the top](../../docs/generated/figures/top_guide.svg)

## DET-Top-0002 — The short flat face on both sides
<a id="DET-Top-0002"></a>
- **Parameters:** none (the parameter both_sides was removed on 2026-11-01)
- **Kind:** assembly
- **Why:** it made the left and right tops one and the same part (measured: 0.0000 mm³ of difference instead of 16.3 mm³), on the understanding that the tops had to be interchangeable. They do not: the left and right pieces stay two parts, swapped and turned by 180° to invert the machine (REQ-BottleCutter-F-Variants-0007), and the face on the far side has no use.
- **Requested by:** the assistant's proposal, 2026-11-01; withdrawn by the maintainer the same day ("inutile").
- **Status:** Rejected
- **Verified by:** not applicable (removed).

## DET-Top-0003 — L and R marks on the edge
<a id="DET-Top-0003"></a>
- **Parameters:** `details.top.mark_enabled`, `details.top.mark_size`, `details.top.mark_margin`
- **Kind:** assembly
- **Why:** the two tops are no longer identical (a left and a right piece, REQ-BottleCutter-F-Variants-0007), so each carries its letter, `L` on the central roller (the left one seen from the front) and `R` on the other, engraved on the round edge on the −Y side (the library's cylinder engraving), so that they are not mixed up, including when the machine is inverted. The letter stays `mark_margin` from the two faces; a letter that does not fit is an error.
- **Requested by:** the maintainer, 2026-11-01.
- **Status:** Confirmed
- **Verified by:** "Top_C carries its mark 'L' on the -Y edge" (and R for the other one); the orientation of the letter on the part is checked on a section (not automatic).

![The engraved texts](../../docs/generated/figures/marks.svg)

*Figure generated from the model (see [Figures](../../docs/generated/Figures.md)).*

## DET-Top-0004 — Arrow of the direction of the strip
<a id="DET-Top-0004"></a>
- **Parameters:** `details.top.arrow_enabled`, `details.top.arrow_angle`, `details.top.arrow_inset`, `details.top.arrow_width`, `details.top.arrow_head_length`, `details.top.arrow_head_width`
- **Kind:** assembly, aesthetic
- **Why:** an arrow engraved on the upper face of each top shows which way the strip goes: it follows an arc of 60° (stated, configurable), centred on the side of the slot, at one third of the radius in from the outer edge (stated, configurable: the radius of the arrow is (1 − `arrow_inset`) × the radius of the top, 12 mm), and its head points towards −Y, where the strip leaves. On the central top it runs clockwise, on the other counter-clockwise (mirror images). It is engraved, as the texts are, 0.8 mm deep (`details.text.depth`), so it needs no support. The band (1.2 mm) and the head (3.0 × 3.6 mm) are the assistant's choice. The upper face is covered by the knob once the machine is assembled: the arrow serves when the part is loose, or with the knob removed.
- **Requested by:** the maintainer, 2026-11-01.
- **Status:** Confirmed
- **Verified by:** "Top_C/O carries its arrow on the upper face" (13.5 mm³ removed), "the arrow keeps 0.8 mm from the pin pocket and from the letter" (5.65 mm, 20 mm); the direction and the place by the figure `face_marks.svg`.

![Arrow, letters and widths](../../docs/generated/figures/face_marks.svg)

## DET-Top-0005 — L and R on the upper face
<a id="DET-Top-0005"></a>
- **Parameters:** `details.top.mark_top_enabled`, `details.top.mark_top_angle`
- **Kind:** assembly
- **Why:** the letter of the top (`L` central, `R` other, DET-Top-0003) is engraved a second time on the upper face, on the **outer side** (away from the slot), readable from above (up = +Y), at the radius of the arrow, on the axis line of the rollers (`mark_top_angle` = 0°, from the outward axis towards +Y). The first version put it on the +Y side, which cannot be used because the pin holes are there (maintainer, 2026-11-01). Same size and depth as the mark on the edge.
- **Requested by:** the maintainer, 2026-11-01.
- **Status:** Confirmed
- **Verified by:** "Top_C/O carries its letter on the upper face" (2.4 mm³ for L, 4.4 mm³ for R), "the letter keeps 0.8 mm from the pin pocket" (9.95 mm for L, 7.99 mm for R).
