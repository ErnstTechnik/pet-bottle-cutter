# Details — Knob

Register rules: [README](README.md). Parameters: `[details.knob]` in `model/parameters.toml`.

## DET-Knob-0001 — Six-lobe hand-wheel
<a id="DET-Knob-0001"></a>
- **Parameters:** `details.knob.lobes`
- **Kind:** ergonomic
- **Why:** the lobed outline of the previous design (made and used) gives a grip for tightening the nut by hand. Six lobes are kept as they were. The two knobs are 2 mm apart (finger access is untested).
- **Requested by:** the maintainer (the knob of the previous design is kept), 2026-10-31.
- **Status:** Provisional
- **Verified by:** visual (the outline in `out/model/views`); the knob is one valid solid.

## DET-Knob-0002 — Rounded top of the grip
<a id="DET-Knob-0002"></a>
- **Parameters:** `details.knob.top_fillet`
- **Kind:** ergonomic, aesthetic
- **Why:** a tangent fillet of radius 2 mm runs round the top edge of the grip (in the XY plane), so that the fingers do not meet a sharp edge when tightening by hand. It is made before the nut pocket is cut, so the pocket keeps its sharp edge. 0 means no fillet; the radius must stay under the radius of the arcs of the lobes (3.7 mm for the 36 mm knob), otherwise the build reports the error.
- **Requested by:** the maintainer, 2026-11-01 (the same rounding as the ears, on the top of the knob).
- **Status:** Confirmed
- **Verified by:** "Knob_C/O top is rounded (radius 2)" (the corner of a lobe is empty and there is material under the fillet; absent when the radius is 0); the knob is one valid solid. The knob loses 117 mm³ with the fillet (7 793 instead of 7 910 mm³, measured).

