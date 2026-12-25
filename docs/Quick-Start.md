# Quick start: generate the parts

## What you need
- **FreeCAD** used without its interface. Validated on **FreeCAD 1.1.4** (snap, command `freecad.cmd`) on Linux; `model/freecad-version.toml` records it and `tools/canary.py` says if yours behaves differently.
- **Python 3.11 or newer**, no package to install, and `bash`.
- The fonts **DejaVu Sans** and **DejaVu Sans Bold** (`details.text.font`, `details.base.mark_font`).
- CMake 3.25 or later with Ninja, only to run the tests or the part-by-part build.

If your FreeCAD has another name or place:

```bash
export FREECAD_CMD=/path/to/freecadcmd
```

A snap FreeCAD cannot read `/tmp` or hidden folders: keep the repository, and the output folder, in an ordinary folder.

## Build the default tool
From the root of the repository:

```bash
tools/build_model.sh
```

A few minutes. It ends with `SUMMARY … 0 FAIL` and `RESULT: OK`. **Do not print if a check says `FAIL`.** A `WARN` is information: the bottle drawn for illustration touches the blade, and the two coin recesses are tangent (the STL of the base has one edge shared by two walls).

## What you get, in `out/model/`
| File | What it is |
|---|---|
| `stl/*.stl` | one per printed part, already lying on its printing face: see [Printing and assembly](Assembly.md) |
| `PETBottleCutter.FCStd` | the whole assembly to look at in FreeCAD, parts coloured, with a table of the parameters |
| `report.json` | the result of every check |
| `views/` | projections and pictures |

Every width of spacer at once:

```bash
tools/build_model.sh --all-spacers
```

## Change the design
One value for one run:

```bash
tools/build_model.sh --set strip.width=6
```

Or edit a copy of the parameter file and give it with `--params`:

```bash
cp model/parameters.toml model/parameters_usr.toml
```

```bash
tools/build_model.sh --params model/parameters_usr.toml --out out/mine
```

| Parameter | What it changes | Default |
|---|---|---|
| `strip.width` | width of the strip: the height of the spacers | 8 mm |
| `blade.width`, `blade.thickness` | your blade: measure it | 8.9, 0.46 mm |
| `riser.height` | plate under the base, `0` for none | 10 mm |
| `base.coin` | the coin pressed into the base (a table `[coins.<name>]`) | `eur_5c` |
| `hardware.*` | your screws, nuts and their clearances | see the file |

**Only the default values have been printed.** Others pass through the same checks, which is not the same thing.

## With CMake: parts one by one, and the tests
```bash
cmake --preset default
```

| Command | What it does |
|---|---|
| `cmake --build --preset default` | builds, checks and exports into `build/model/` |
| `cmake --build --preset default --target parts` | every printed part alone, in parallel, only the ones that changed (`--target part_Base` for one) |
| `cmake --build --preset default --target docs` | regenerates `docs/generated/` |
| `ctest --preset unit` | unit tests, no FreeCAD, under a second |
| `ctest --preset fast` | quick tests, about a minute |
| `ctest --preset full` | everything but the mutations, a few minutes |
| `ctest --preset mutation` | breaks the model on purpose, in a copy, and requires the checks to notice (long) |

`-DSTRIP_WIDTH=6`, `-DVARIANT=inline` and `-DBC_OVERRIDES='blade.bevel_side="lower"'` try other values.

## The release package
```bash
tools/make_package.py
```

It builds from `model/parameters.toml` and writes in `out/package/` the ZIP of a release, the assembly file and the files for Thingiverse.
