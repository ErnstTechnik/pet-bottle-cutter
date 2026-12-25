# PET Bottle Cutter

A 3D-printed tool that cuts a PET bottle into **one continuous strip** of constant width, to be turned into filament. Every part is **generated** from one parameter file by scripts that drive FreeCAD without its interface, so you can change the strip width, the coin or the screws and build your own.

- Two rollers, a narrow slot and **one ordinary 9 mm utility blade**, clamped, no screw through it.
- The **spacers set the width** of the strip: 8 mm by default, 4 to 9 mm generated.
- M6 rod, bolts and nuts, four wood screws and two 5-cent coins. Supports only in the hexagonal pockets under the base.

**Version 1.0.0.** It cuts: since it was built, everything its maintainer has printed is PET made from strips cut with it (one maintainer, one printer). Made with the assistance of Claude.

> **It holds a bare blade.** Read the warning in [Printing and assembly](docs/Assembly.md).

<img src="docs/images/photo-1-assembled.jpg" width="80%" alt="The printed tool screwed on a wooden board: green base, two white knobs on their M6 threads, the utility blade across the two rollers">

The same in the model, with a bottle on the rod (`PETBottleCutter.FCStd` opened in FreeCAD):

<img src="docs/images/model-freecad.png" width="80%" alt="Screenshot of FreeCAD: the tree of the parts and the assembled model, the rollers marked L and R, the strip width 8.0 engraved on the base">

## Start here
| You want to | Read |
|---|---|
| print it as it is | the files of the [latest release](https://github.com/ErnstTechnik/pet-bottle-cutter/releases/latest) |
| generate the STL files, with your own values or not | [Quick start](docs/Quick-Start.md) |
| print and assemble it | [Printing and assembly](docs/Assembly.md) |
| know every dimension of the default design | [`docs/Dimensions.md`](docs/Dimensions.md) |
| understand how it works and what was tried | [Design and trials](docs/Design.md) |

## Dimensions
Which parameter is which dimension ([every value](docs/Dimensions.md)):

[![Schematic views with the name of the parameter behind each dimension](docs/images/dimensions.svg)](docs/images/dimensions.svg)

## What has been tried
| | |
|---|---|
| The tool, default 8 mm strip | cuts a bottle; its strips have fed every print since |
| Other strip widths (4 to 9 mm), the riser, the `inline` variant | generated and checked by the build, **not reported as tried** |
| Regularity of the width, pulling force | not measured |
| The cut edge of the strip | **known issue**: the strip, 0.5 mm thick (measured), has a sharp edge that can slip between the coin and the left spacer (wear marks seen); the strip then leaves folded into an L instead of flat. Planned for 1.1.0: a narrower slot and no play between the spacer and the coin. |

A passing check is not a print.

## What is in this repository
| | |
|---|---|
| [`model/parameters.toml`](model/parameters.toml) | every driving dimension, written once, each tagged with where it comes from |
| [`model/`](model/README.md) | the parts, the assembly, the checks, the plan in pure Python |
| [`tools/`](tools/README.md) | build, dimension report, drawings, mutation testing of the checks, release package |
| [`requirements/`](requirements/README.md) | requirements, register of details, glossary |
| `tests/` | unit tests, no FreeCAD needed |
| `lib/cadlib/` | generic FreeCAD helpers |

## Licences
CC BY-SA 4.0 for models and documents, GPL-3.0-or-later for scripts: see [`LICENSE.md`](LICENSE.md). Copyright `ErnstTechnik`. The design is original.
