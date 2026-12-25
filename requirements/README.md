# Requirements index — PET Bottle Cutter

Requirements are split in two:

- **`functional/`** — `REQ-BottleCutter-F-<Domain>-nnnn`. *What* the tool must do, independent of how it is built.
- **`design/`** — `REQ-BottleCutter-D-<Module>-nnnn` (not written yet). *How* it is done: dimensions, fits, parts, assembly. Each design requirement states which functional requirement it realises.

Numbering restarts at `0001` in each domain or module.

Generated from the parameters and the model, never by hand: [`docs/generated/Parameters.md`](../docs/generated/Parameters.md) (every tunable parameter) and [`docs/generated/Figures.md`](../docs/generated/Figures.md) (the figures).
Also: [`Glossary.md`](Glossary.md) (acronyms and terms, with the French words), [`details/`](details/README.md) (the register of **details**: `DET-<Part>-nnnn`, each traced and justified), `Traceability.md`.

## Functional (what)

| Domain | File |
|---|---|
| `Function` | [F-Function.md](functional/REQ-BottleCutter-F-Function.md) |
| `Performance` | [F-Performance.md](functional/REQ-BottleCutter-F-Performance.md) |
| `Safety` | [F-Safety.md](functional/REQ-BottleCutter-F-Safety.md) |
| `Material` | [F-Material.md](functional/REQ-BottleCutter-F-Material.md) |
| `Fabrication` | [F-Fabrication.md](functional/REQ-BottleCutter-F-Fabrication.md) |
| `Variants` | [F-Variants.md](functional/REQ-BottleCutter-F-Variants.md) |
| `Distribution` | [F-Distribution.md](functional/REQ-BottleCutter-F-Distribution.md) |
| `Build` | [F-Build.md](functional/REQ-BottleCutter-F-Build.md) |

## Status legend
- **Confirmed** — stated by the maintainer; ready to design against.
- **Proposed** — written by the assistant, to be confirmed.
- **Open item** (`[TBC]`) — a value or a decision still missing; do not design against it before it is resolved.

## Traceability rule
Every design requirement states the functional requirement(s) it realises. `Traceability.md` links a requirement to the note or the conversation that motivated it. When a design changes, check that the functional requirement still holds; when a functional requirement changes, check every design requirement that claims to realise it.
