# Glossary

Words and abbreviations used in the requirements, the design notes, the bench journal and `model/parameters.toml`. The repository is in English; the French terms the maintainer uses are given where they differ.

## Identifiers
| Form | Meaning |
|---|---|
| `REQ-BottleCutter-F-<Domain>-nnnn` | **F**unctional requirement: *what* the tool does (`requirements/functional/`). |
| `REQ-BottleCutter-D-<Module>-nnnn` | **D**esign requirement: *how* (dimensions, fits, parts). Not written yet. Each one names the F requirement it realises. |
| `DET-<Part>-nnnn` | A **det**ail: a local feature (fillet, flat, relief, ear, text…) traced and justified one by one (`requirements/details/`). |
| `DN-nnn` | Design note (`docs/design-notes/`): a proposal and its review, before or alongside a decision. |
| `Bench-Protocol-nnn` | A procedure to measure on the real part (`docs/bench/`); results go to `Bench-Status.md`. |
| `[TBC]` | *To be confirmed*: a value or decision still missing; nothing is designed against it. |

## Status words
| Word | Meaning |
|---|---|
| Confirmed | Stated by the maintainer. |
| Proposed | Written by the assistant, to be confirmed. |
| Provisional | A detail already in the model, recorded before it was reviewed; kept until the maintainer confirms or removes it. |
| Rejected | Decided against; the entry stays for the history. |
| `[stated]` `[kept]` `[assumed]` `[illustration]` | In `parameters.toml`: told by the maintainer; kept from the previous design; chosen by the assistant (to confirm); shown for the eye only, not a driving value. |

## Kinds of justification of a detail
| Kind | The detail is there because… |
|---|---|
| functional | a function needs it: the entry cites the functional requirement it realises. |
| safety | it protects the user (an edge, a guard). |
| manufacturing | printing needs it (bridging, first-layer foot, supports). |
| assembly | it makes assembly or alignment possible or simpler. |
| ergonomic | it makes the tool easier to handle. |
| economic | it saves material, time or parts: the entry gives the figure. |
| aesthetic | it looks better; no other reason is needed, but the entry says so. |

## The tool
| Term | Meaning |
|---|---|
| Z = 0 | The bottom of the strip: the top of the base under the rollers and the faces of the coins. Z is up. |
| X, Y | X along the line of the two roller axes (central roller at 0, other at 38 mm); Y across it. The blade lies on the negative-Y side. |
| central roller (`C`), other roller (`O`) | The two stacks of spacer, top and knob. They are mirror images of each other. |
| slot (fente) | The 2 mm gap between the rollers, at X = 19 mm, through which the bottle wall passes. |
| strip (bande) | The band cut from the bottle; its width equals the height of the spacer. |
| spacer (entretoise) | The disc whose height sets the strip width; carries the blade seat. |
| top | The disc above the spacer that clamps the blade. |
| knob (molette) | The hand-wheel above the top; holds the nut. |
| XZ face | The flat face of the square quarter of a spacer that looks towards -Y (the front, where the width is engraved). |
| blade seat, recess (encoche), shoulder (épaulement) | The shallow step on the spacer where the blade lies, and the edge that locates it (Y = −4 mm). |
| pedestal (socle) | The upper level of the base, from Z = −5 mm to Z = 0: the outline of the spacers (the square on both Y sides) and the two coins with a wall round them. Nothing of the base is at Z = 0 elsewhere. |
| lower part | The part of the base below the pedestal: since 2026-11-01 it has the same outline as the upper part (the continuation of it), plus the ears. (The earlier *plateau*, wider than the spacers and with a web and a rod tab, was withdrawn.) |
| low ring (anneau bas) | A wall 1 mm wide round each coin, half the thickness of the coin high from the floor of the recess, outside the zones the spacers already cover; it holds the coin and the plastic does not touch it. |
| support (of a coin) | The base round the recess of a coin, as a wall of at least 1 mm. It is measured per quadrant (30°) and in the direction of the push (30 % of the diameter). |
| riser (réhausseur) | A plate with the outline of the base that goes under it to raise it (`riser.height`, 10 mm by default, 2 mm at least); it has the passages of the fixing screws. REQ-BottleCutter-F-Variants-0008. |
| ears (oreilles) | The four lugs at the lowest level of the base (top at Z = −3 mm) with the countersunk screws that fix the base to its wooden support. Since 2026-11-11 their top is at Z = −3 mm (7 mm thick). |
| coin recess (empreinte de pièce) | The shallow pocket in which a 5-cent euro coin is set flush as a wear surface. |
| pin (tenon) | The M6 bolt that locks the spacer and the top against rotation, at Y = +10 mm from an axis. |
| rod (tige) | The 300 mm M6 threaded rod that goes through the neck of the bottle. |
| stop disc (butée) | Optional disc on the rod that would stop the neck before it reaches the knob. A proposal, not used: in practice the cut ends by itself when the knob jams in the neck (stated 2026-12-13). |
| neck (goulot), cone | The narrow end of the bottle and the conical part leading to it. |
| standalone, inline | The two variants of the tool; they differ by the base thickness only. |
| Petamentor | The separate machine that melts the strip into filament; the tool has no mechanical link with it. |

## Other terms
| Term | Meaning |
|---|---|
| fillet (congé), chamfer (chanfrein), flat (méplat), pocket (empreinte), countersunk (fraisé) | Common features; a fillet is a rounded edge, a flat a planar cut on a curved face. |
| FDM, rPET, MK3S | Printing by melted filament; recycled PET filament; the maintainer's printer, a Prusa MK3S. |
| `.FCStd`, STL, 3MF, STEP, DXF | FreeCAD document; printing meshes; slicer project; exchange of solids; flat cutting outlines. |
| BOM | Bill of materials: the list of printed and bought parts. |
| headless | FreeCAD run without its window (`freecad.cmd`). |
| mutation test | A deliberate change of the model or of a parameter, made to check that a test fails when it should. |
| CI, pull request (PR), squash | Checks run by GitHub; a proposal to merge a branch into `main`; a merge that turns a branch into one commit. |
| Conventional Commits | The format of commit messages: `type(scope): summary`. |
