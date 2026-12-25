# Details — Base

Register rules: [README](README.md). Parameters: `[details.base]` in `model/parameters.toml`.

## DET-Base-0001 — Margin of the lower plateau around the rollers
<a id="DET-Base-0001"></a>
- **Parameters:** none (the parameter plateau_margin was removed on 2026-11-01)
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Safety-0003 (the tool does not move under the cutting force)
- **Why:** it made the lower level wider than the spacers by discs 3 mm larger in radius. The maintainer sees no use in keeping this lower part different: it is the continuation of the upper part (DET-Base-0007), except for the lugs of the screws (DET-Base-0003) and where stiffening is needed (none so far: the base is one solid, symmetric, and the floors of the coins join the two halves).
- **Requested by:** the assistant's choice of the 3 mm, 2026-11-01; withdrawn at the maintainer's request, 2026-11-01.
- **Status:** Rejected
- **Verified by:** not applicable (removed).

![The base: the outline and the lugs](../../docs/generated/figures/base_levels.svg)

*Figure generated from the model (see [Figures](../../docs/generated/Figures.md)).*

## DET-Base-0002 — Web across the slot
<a id="DET-Base-0002"></a>
- **Parameters:** none (the parameter bridge_margin was removed on 2026-11-01)
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Material-0003 (the coins are the wear surface and stiffen the base)
- **Why:** it was a web across the slot, 3 mm wider than the coins, that carried the pedestal under both coins because the lower plateau was narrow there. With one outline over the whole height the lower part is under the coins, and a coin is held by the floor of its recess and the low ring (DET-Base-0008).
- **Requested by:** the assistant, 2026-11-01; withdrawn with DET-Base-0001, 2026-11-01.
- **Status:** Rejected
- **Verified by:** not applicable (removed); the coin rules R1 and R2 are checked on the new shape.

## DET-Base-0003 — Four ears for the screws
<a id="DET-Base-0003"></a>
- **Parameters:** `details.base.ear_radius`, `details.base.ear_angle`, `details.base.ear_reach`, `details.base.ear_fillet`
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Safety-0003 (the tool does not move under the cutting force), REQ-BottleCutter-F-Variants-0002 (the fixing to the board is free)
- **Why:** four lugs at the lowest level (top at **Z = −3 mm, so 7 mm thick**, stated 2026-11-11 after the first print; it was Z = −5 and 5 mm: the cones are bigger and need more height) carry the M4 countersunk screws that fix the base to its support, which is a **wooden board** (stated 2026-11-01), so that the screw heads do not stand in the path of the bottle (DN-001, section 2.1). The cone of the countersink follows the **angle of a standard head** (90°, `hardware.m4_head_angle`, assumed): for the head of 7.9 mm measured by the maintainer (2026-11-01, wood screw, thread 4 mm; the angle looks close to 90° but is not measured). **The first print had the measures without tolerance** (the passage 4.0 mm, the top of the cone 7.9 mm, the head as measured), and the maintainer found the cone too small (2026-11-11). Now the passage of the thread is 4.0 + `hardware.m4_hole_clearance` = **4.1 mm** (stated, the same value as the passage of the riser) and the top of the cone is 7.9 + `hardware.m4_head_clearance` = **8.2 mm** (the 0.3 mm was proposed by the assistant and accepted by the maintainer on 2026-11-11; to check on a print); the cone is 2.05 mm deep, which leaves 4.95 mm of floor in the 7 mm of the ear. (The first model had a cone 4.0 mm deep, a steeper cone than any standard head, with 1.10 mm of floor left; found by the maintainer on 2026-11-01.) Each lug is a disc (radius 7.5 mm, centre 8 mm beyond the outline of the roller, ±40° off the axis) and a band of the same width that joins it to the inside of the outline, so that it is one with the base. The ears are **rounded** with tangent fillets of radius `ear_fillet` = 2 mm (stated by the maintainer, 2026-11-01; 0 means none): on the vertical edges where a lug meets the outline (axis Z), and on the horizontal edges along the outline above the lug and round the top of the lug (axes in the XY plane). These sizes are the assistant's choice. Other fixings than countersunk screws in wood are wanted later, to be defined (TODO.md).
- **Requested by:** the maintainer (four ears, lower), 2026-10-31; wooden support and countersunk screws, 2026-11-01.
- **Status:** Provisional
- **Verified by:** "Ear N top is at Z = −3"; "Ear N is rounded (radius 2)" (material at the fillet of the outline and none at the sharp corner of the top, absent when the radius is 0); "Ear N keeps a floor under the countersink" (at least `checks.min_ear_floor` = 2 mm; it fails at 1.10 mm with the former cone; 4.95 mm now); the shape of the lugs (the band, the position) by the figure only. The real head of the screws is not measured.

## DET-Base-0004 — Tab for the extra rod holes
<a id="DET-Base-0004"></a>
- **Parameters:** none (the parameters rod_track, rod_track_half_width, rod_hole_x and assembly.rod_x were removed on 2026-11-01)
- **Kind:** functional
- **Realises:** REQ-BottleCutter-F-Function-0006 (principle under review; DN-002, bench protocol 002)
- **Why:** a lower tab on the −X side carried three more rod holes (X = −22, −26, −31 mm) to compare the position of the rod on the bench. The maintainer finds it useless: the rod stays on the axis of the central roller (C), as the bottle's support. The tab was also what made the base asymmetric (970 mm³).
- **Requested by:** the maintainer (three more holes cost nothing), 2026-10-31; withdrawn by the maintainer, 2026-11-01.
- **Status:** Rejected
- **Verified by:** not applicable (removed); the base is now symmetric about the slot plane and under a half-turn (0.0 mm³).

## DET-Base-0005 — Pin holes through the base
<a id="DET-Base-0005"></a>
- **Parameters:** `details.base.pin_holes_through`
- **Kind:** assembly
- **Why:** the holes that take the locking pins go through the whole base, so that the room left for a pin is the largest possible (the thickness of the base) and its length is not critical: measured by the model: an 8 mm strip leaves a shank room of 21.3 mm, that is a standard M6 × 20 (22.3 mm for 9 mm, M6 × 20; 17.3 mm for 4 mm, M6 × 16). With the previous blind hole of 8.5 mm the room was 19.8 mm for 8 mm, that is M6 × 16: the through hole gives 1.5 mm more and makes the depth of the hole no longer a limit.
- **Requested by:** the maintainer, 2026-11-01 ("les trous des tenons doivent traverser la base").
- **Status:** Confirmed
- **Verified by:** "Pin hole at (X, Y) is through the base" (three heights probed) and "Pin length: the longest standard bolt that fits…".

## DET-Base-0006 — Pin holes on both sides of each axis
<a id="DET-Base-0006"></a>
- **Parameters:** `details.base.pin_holes_both_sides`
- **Kind:** assembly
- **Why:** pin holes at +Y and at −Y of each axis (four in all, the pin of the stack uses one), so that the base is not tied to one side and can be mounted in another direction (REQ-BottleCutter-F-Variants-0006). With the pin holes on one side only, the base differed from its mirror image by 570 mm³ and had no symmetry about the line of the axes; with them on both sides the difference is 23.5 mm³ (the part of the quarter squares that the web does not cover).
- **Requested by:** the maintainer, 2026-11-01 ("ils doivent être placés symétriquement").
- **Status:** Confirmed
- **Verified by:** "Pin hole at (X, Y) is through the base" for the four positions, and "Base is symmetric about the line of the axes Y = 0".

## DET-Base-0007 — Pedestal: the base at Z = 0 only under the spacers and the coins
<a id="DET-Base-0007"></a>
- **Parameters:** `details.base.pedestal_margin`, `details.base.coin_wall`
- **Kind:** functional, economic
- **Realises:** REQ-BottleCutter-F-Material-0003 (the coins are the wear surface)
- **Why:** from the underside to Z = 0 (the lower part is the continuation of the upper one, stated by the maintainer on 2026-11-01) the base has the outline of the spacers and the two 5-cent coins, **tangent** to the base (no wall round a coin where it does not carry a spacer: `coin_wall` = 0) and tangent to each other (`base.coin_gap` = 0), as the maintainer asked on 2026-11-01. The coin must take the friction: if the base reached beyond the coin, the plastic of the bottle and of the strip would wear it. The square of the outline is on **both** Y sides, because the base can be turned (the machine inverted, REQ-BottleCutter-F-Variants-0007), so a spacer is supported whichever side its blade seat is on. Where the pedestal does not carry a spacer, the coin is held by the low ring (`DET-Base-0008`), not by a wall at Z = 0. Economic: with one outline over the whole height (instead of a wider lower plateau with a web) the base is 24 939 mm³, against 27 759 mm³ with the plateau, the web and the rod tab (−10.2 %, measured by the build with the same parameters, on 2026-11-01).
- **Requested by:** the maintainer, 2026-11-01.
- **Status:** Confirmed
- **Verified by:** "Coin at Y …: at least 30 degrees of support in each quadrant (R1)" and "held over at least 30 % … (R2)" (the angles and shares are reported), "On the line of the slot the base meets the plastic at the coins only", "Nothing of the upper part overhangs the lower part", "Base is symmetric about the line of the axes Y = 0" (0.0 mm³ of asymmetry, from 23.5 mm³ before).

![Section by the slot: the levels, the coins, the blade](../../docs/generated/figures/slot_section.svg)

![How the coins are held](../../docs/generated/figures/coin_retention.svg)

*Figures generated from the model (see [Figures](../../docs/generated/Figures.md)).*

## DET-Base-0008 — Low ring all round each coin
<a id="DET-Base-0008"></a>
- **Parameters:** `details.base.coin_ring`, `details.base.coin_ring_width`, `details.base.coin_ring_height_ratio`
- **Kind:** functional, aesthetic
- **Realises:** REQ-BottleCutter-F-Material-0006
- **Why:** the spacers alone support only part of each recess (measured: with a wall of 1 mm, 38.5° and 38.0° in the outer quadrants, so 21.5 % of the diameter held on the outer side, under the 30 % wanted). The base therefore goes all round each coin, outside the zones the spacers already cover, 1 mm wide, on half the height of the coin from the floor of the recess (the coin is a prisoner on half its height). Its top is at Z = −0.865 mm, 0.84 mm under the face of the coin and 0.87 mm under the plastic, which never touches it. `coin_ring = "force"` makes it always, which the maintainer finds nicer; `"auto"` makes it only when R1 or R2 fail without it (measured: with spacers of 36 mm it is made; with spacers of 40 mm it is not). Printing it (0.87 mm high, 1 mm wide) is not tried.
- **Requested by:** the maintainer, 2026-11-01 (the ring, its width, its height, always; `auto` as an option).
- **Status:** Confirmed
- **Verified by:** "Low ring round the coins (forced) stops at Z = …" or "(auto): present/absent", and the rules R1 and R2 above; tried: a ring of 0.5 mm (thinner than a support) makes R2 fail (21.5 %).

## DET-Base-0009 — Maker text in three pieces on each side
<a id="DET-Base-0009"></a>
- **Parameters:** `details.base.mark_enabled`, `details.base.mark_front`, `details.base.mark_back`, `details.base.mark_font`, `details.base.mark_size`, `details.base.mark_size_min`, `details.base.mark_margin`, `details.base.mark_overhang`
- **Kind:** aesthetic, functional
- **Realises:** REQ-BottleCutter-F-Distribution-0004 (the maker mark engraved on the base)
- **Why:** the maker text is engraved on the flanks of the base, **on the planes XZ**, seen from the front (−Y, where the strip leaves) and from the back (+Y), reading left to right from outside, as on the historical version (stated 2026-11-10). Each flank is not flat: a flat of the squares, the arc of the recess of the coin (the rounding under the 5-cent coins), the other flat, which meet at two corners. The maintainer therefore asked for **three pieces per face, one per stretch** (2026-11-11): `PET` / `Bottle` / `Cutter` on the front and `©2026` / `Ernst` / `Technik` on the back (the first order of the text was tried on one side, then split in two; neither fitted the corners). **`v1` is left out: it does not fit** (the maintainer's judgement, 2026-11-11); the version is not engraved on the base for now (TODO.md). The spelling `Ernst` / `Technik` is the name of the maker mark (the request had `Ersnt` / `Technick`, taken as slips). Each piece is centred on its stretch and stays 0.5 mm short of the corners. The flank has no lug: the whole height is usable, from `mark_margin` (1 mm) above the underside to `mark_margin` under the top of the low ring round the coins. The text follows the real outline of the base, read on a section. The size is `mark_size` (2.6 mm cap height) or the largest below it at which every piece fits (down to `mark_size_min`, 2.0 mm): the build chooses **2.4 mm**, limited by `Cutter` and `Technik` on the 13.8 mm flats; the font is bold, so that the stem (0.58 mm) is wider than the nozzle (0.4 mm; the regular font would give 0.29 mm, not printed). It is on a vertical wall, 0.8 mm deep (`details.text.depth`): no support. (A first version, 2026-11-10, put the text on the rounded ends, the planes YZ, at 1.9 mm.)
- **Requested by:** the maintainer, 2026-11-10 (the text, on the planes XZ) and 2026-11-11 (three pieces per face, without `v1`).
- **Status:** Confirmed
- **Verified by:** "The base carries its maker text on the front and the back" (58.1 mm³ removed, 6 pieces at 2.4 mm), "Engraved stroke of the maker text of the base is at least a nozzle wide" (0.58 mm); the figure `base_marks.svg`. Not verified: that a 0.58 mm stroke prints cleanly in the material of the maker.

![Maker text and coin label](../../docs/generated/figures/base_marks.svg)

## DET-Base-0010 — Label of the coin in each recess
<a id="DET-Base-0010"></a>
- **Parameters:** `details.base.coin_label_enabled`, `details.base.coin_label_size`, `details.base.coin_label_margin`
- **Kind:** assembly
- **Why:** the label of the coin (`0.05€`) is engraved at the centre of the floor of each recess, 0.8 mm deep, readable from above (up = +Y), so that whoever assembles the base knows which coin goes there. The label belongs to the coin chosen in the configuration: `base.coin` selects a table `[coins.<name>]` which holds the label, the diameter and the thickness of the coin, and every dimension that depends on the coin is read from it (the earlier `base.coin_diameter` and `base.coin_thickness` are gone, the recess is the diameter of the coin + `base.coin_clearance`). To make the base for another coin (a US cent, ...), add a table and select it. The size is 4 mm (the stem is 0.49 mm), and it shrinks if a longer label does not fit in the recess less `coin_label_margin` on each side.
- **Requested by:** the maintainer, 2026-11-10.
- **Status:** Confirmed
- **Verified by:** "Each coin recess carries its label '0.05€'" (30.7 mm³ removed for the two), "Engraved stroke of the label of the coin is at least a nozzle wide"; the figure `base_marks.svg`.
