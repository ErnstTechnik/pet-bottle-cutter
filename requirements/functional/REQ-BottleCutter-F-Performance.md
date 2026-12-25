# Functional Requirements — Performance

Sub-function: **Performance** — how well the tool does what `REQ-BottleCutter-F-Function-*` asks. Every figure here is checked by a measurement, never by assertion.

Status: Draft (2026-10-31).

## REQ-BottleCutter-F-Performance-0001 — Strip width accuracy
<a id="REQ-BottleCutter-F-Performance-0001"></a>
**Proposed.** The measured width of the strip shall be within ±0.2 mm of the selected width (`REQ-BottleCutter-F-Function-0002`), over a whole bottle.
Open item `[TBC]`: the tolerance (±0.2 mm is a starting value, not derived from a need). Check: caliper measurement of the strip at several points, recorded in the bench log.
What the Petamentor v2 limits is the quantity of plastic the nozzle takes, that is the cross-section of the strip (width × wall thickness), not the width alone (`REQ-BottleCutter-F-Function-0002`). The bench log shall therefore record the wall thickness of the bottle used and the widths at which the filament broke. The tolerance may be one-sided at the top of the range (never wider than selected); this is to be decided from those records.

## REQ-BottleCutter-F-Performance-0002 — Repeatability of the selection
<a id="REQ-BottleCutter-F-Performance-0002"></a>
**Proposed.** Replacing the parts that select the width, then selecting the same width again, shall give the same strip width within the tolerance of `-0001`.

## REQ-BottleCutter-F-Performance-0003 — Blade life
<a id="REQ-BottleCutter-F-Performance-0003"></a>
**Open item.** No target is set. The bench log shall record how many bottles are cut with one blade before the cut degrades, so that a target can be written from a measurement.

## REQ-BottleCutter-F-Performance-0004 — Width does not depend on the pull
<a id="REQ-BottleCutter-F-Performance-0004"></a>
**Confirmed 2026-10-31** as the problem to solve. The strip width shall stay within the tolerance of `-0001` whatever the operator does within a stated range: a pull that is not straight, a variation of the pulling force, a bottle that is not held. The bottle shall not rise off its reference under the pull. The strip shall never be severed by a movement of the bottle.
Observed with the previous design: 3 to 8 mm, and a severed strip. The range of pull directions and forces accepted is `[TBC]`; it is measured on the bench, with the conditions recorded in the bench log (mass of the bottle, pulling force, direction).
