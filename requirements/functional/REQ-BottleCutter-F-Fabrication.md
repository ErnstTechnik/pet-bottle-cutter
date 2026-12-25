# Functional Requirements — Fabrication

Sub-function: **Fabrication** — how the parts are made.

Status: Draft (2026-10-31).

## REQ-BottleCutter-F-Fabrication-0001 — 3D printing only
<a id="REQ-BottleCutter-F-Fabrication-0001"></a>
**Confirmed 2026-10-31.** Every non-standard part shall be made by FDM printing on the maintainer's printer, a Prusa MK3S with a 0.4 mm nozzle (as the previous design's G-code shows). No machining, no sheet metal.

## REQ-BottleCutter-F-Fabrication-0002 — Fits the printer
<a id="REQ-BottleCutter-F-Fabrication-0002"></a>
**Proposed.** Each part shall fit the build volume of the MK3S in its printing orientation. The bounding box of each part is a measured value of the model, checked by a test.

## REQ-BottleCutter-F-Fabrication-0003 — Printing profile
<a id="REQ-BottleCutter-F-Fabrication-0003"></a>
**Proposed.** The repository shall document one reference printing profile (material, layer height, perimeters, infill, supports, first-layer compensation). Dimensions that depend on layer height shall be chosen from it: a height that is not a whole number of layers is printed as the nearest one.
Reason: measured on the previous design's G-code, a 10.0 mm base prints to 9.95 mm at a 0.15 mm layer height (first layer 0.2 mm).
Stated 2026-11-11: the layer height is 0.15 mm; the parts printed so far have a **30 % infill**, and the next ones (the riser first) are planned at **15 %**.

## REQ-BottleCutter-F-Fabrication-0004 — Supports
<a id="REQ-BottleCutter-F-Fabrication-0004"></a>
**Proposed.** Each part shall print without supports in the orientation documented for it, or the documentation shall say which feature needs them and why.
Previous design (stated 2026-10-31, and the G-code: automatic supports, 258 extrusion paths between Z = 0.2 and 7.05 mm): the base was printed with supports because of the engravings on its sides (not needed) and the hexagonal imprints on its underside (needed).

## REQ-BottleCutter-F-Fabrication-0005 — Bill of materials
<a id="REQ-BottleCutter-F-Fabrication-0005"></a>
**Proposed.** The repository shall produce a bill of materials (CSV) listing every printed part (with quantity and file) and every bought part (with its standard size), from the model, not by hand.
