# Functional Requirements — Materials and hardware

Sub-function: **Material** — what the tool is made of and what it is bought as.

Status: Draft (2026-10-31).

## REQ-BottleCutter-F-Material-0001 — Printed parts
<a id="REQ-BottleCutter-F-Material-0001"></a>
**Confirmed 2026-10-31.** The non-standard parts shall be printable in PET (the maintainer recycles his own strips into filament), and also in PLA.
Open item `[TBC]`: a part that behaves differently in the two materials (shrinkage, stiffness) is recorded in the bench log with the material used.

## REQ-BottleCutter-F-Material-0002 — Hardware
<a id="REQ-BottleCutter-F-Material-0002"></a>
**Confirmed 2026-10-31.** The hardware shall be the one the maintainer already holds, with the sizes of the previous design: M6 threaded rod and M6 hexagon-head bolts and nuts (10 mm across flats, bolt head 4 mm), and M4 countersunk screws (8 mm head) to fix the tool to its board. Any other hardware needs a requirement that says why.

## REQ-BottleCutter-F-Material-0003 — Wear surface
<a id="REQ-BottleCutter-F-Material-0003"></a>
**Confirmed 2026-10-31.** The bottle rests on the base and rubs on it (`REQ-BottleCutter-F-Function-0006`). The base shall carry a wear surface where it rubs, and shall be stiffened by it: six 5-cent euro coins (21.25 mm, 1.67 mm) recessed into the base, as in the previous design. The number, the position and the depth of the recesses are design decisions, to be justified by a measurement or a calculation.
Stated 2026-11-01: where the bottle and the strip slide, the surface at Z = 0 shall be the coin and nothing else of the base: the base around the coins is lower (the pedestal stops at the coins and the spacers, `DET-Base-0007`), because a base that reached beyond the coin would be worn by the plastic.

## REQ-BottleCutter-F-Material-0004 — Blade is a consumable
<a id="REQ-BottleCutter-F-Material-0004"></a>
**Confirmed 2026-10-31.** The blade is a bought consumable and is not part of the printed parts or of the model's tolerances other than through `REQ-BottleCutter-F-Function-0004`.

## REQ-BottleCutter-F-Material-0005 — Length of the locking pins
<a id="REQ-BottleCutter-F-Material-0005"></a>
**Confirmed 2026-11-01.** The length of the locking pins shall not be critical: the holes that take them go through the whole base, so that the room for a pin is as large as the thickness of the base allows, and any standard M6 bolt up to that length can be used.
The model reports the longest standard length that fits for the width selected (20 mm for an 8 mm strip with the first model; the list of standard lengths is `[assumed]`).

## REQ-BottleCutter-F-Material-0006 — The coins are held by their recess
<a id="REQ-BottleCutter-F-Material-0006"></a>
**Confirmed 2026-11-01** (constraint; it replaces a first wording, "more than 180° in all", withdrawn the same day). A coin shall be held mechanically, without glue, by a *support*: the base round the recess, as a wall of at least **1 mm** thick (thinner, it breaks), counted in the lower half of the height of the coin.
- **R1 — per quadrant.** Each quadrant of the recess (axes through the centre of the coin, parallel to X and Y) shall have at least **30°** of support. This leaves no free arc of more than 120°, so the coin cannot slide out in any direction.
- **R2 — in the direction of the push.** Along +Y and along −Y (the plastic pushes along Y, and the machine can be inverted), the support of the half circle that the coin is pushed against shall hold at least **30 %** of the diameter, projected on X (an empirical rule of the maintainer). Support collected at the ends of the diameter, where the wall is almost parallel to the push, counts little: 30 % asks for 45.6° on each side there; 30° per quadrant alone would give 13 % in the worst case.
- **Means.** A low ring all round each coin, 1 mm wide and half the thickness of the coin high from the floor of the recess, outside the zones the spacers already cover (`DET-Base-0008`): the coin is held all round on half its height, and the plastic, which slides at Z = 0, does not touch the ring. It is always made (`force`); `auto` makes it only if R1 or R2 fail without it.
- **Reports.** The build measures and reports, for each coin, the support of each quadrant, the share of the diameter held along +Y and along −Y, the largest free arc, and whether the ring is there (`checks.coin_min_quadrant`, `checks.coin_min_projection`, `checks.coin_support_wall`).
With the first model: quadrants 90.0° / 90.0° / 74.0° / 73.5°, held over 100 % of the diameter on the outer side and 72 % on the side of the slot, largest free arc 32.5°; without the ring the outer side holds 21.5 % and fails R2.

![How the coins are held](../../docs/generated/figures/coin_retention.svg)

*Figure generated from the model, with the angles and shares measured by the build.*
