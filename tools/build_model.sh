#!/bin/bash
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# build_model.sh -- regenerates the model from model/parameters.toml, checks it, exports it (FreeCAD without its interface).
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
OUT="$REPO/out/model"
SETS=""; SPACERS="current"; EXPORT=1; PARAMS=""; RENDER=1; COLOURS=1
usage() { cat <<'USAGE'
usage: build_model.sh [-h|--help] [--out DIR] [--set SECTION.KEY=VALUE]... [--all-spacers] [--check-only] [--no-render] [--no-colours] [--params FILE]

Builds the base, the spacers, the tops, the knobs and the stop disc from model/parameters.toml, runs the checks of model/checks.py
(validity, print volume, levels, interference, slot, wall of the bottle against the tops, hardware) and exports, under out/model/:
PETBottleCutter.FCStd (open it in FreeCAD: the parts in two groups, their colours, a read-only table of the parameters), stl/<part>.stl (each part at the origin, ready to print), report.json, views/{top,front,side}.svg and views/{iso,top,front,under}.png (shaded pictures to look at the model).

  --set K=V        override one existing parameter for this run, V a TOML value: --set strip.width=6  --set variant.name='"inline"'
  --all-spacers    also export both spacers for every width of [release] (spacer_first..spacer_last by spacer_step)
  --check-only     build and check, export nothing
  --no-render      skip the shaded pictures (the slowest step)
  --no-colours     leave the .FCStd without colours (they are added afterwards by tools/colour_fcstd.py: the FreeCAD interface on an offscreen display, 5 s)
  --out DIR        where the files go (default: out/model, git-ignored)
  --params FILE    another parameter file
  FREECAD_GUI      environment: the FreeCAD interface used for the colours (default: freecad; no screen needed)
  FREECAD_CMD      environment: the headless FreeCAD (default: freecad.cmd). A snap FreeCAD cannot read /tmp or hidden folders:
                   keep the repository and --out under a visible folder of your home.
Exit status: 0 = built and every check passed (WARN lines do not count); 1 = a check failed or the build failed; 2 = usage error.
Examples:  tools/build_model.sh        tools/build_model.sh --set variant.name='"inline"' --out out/inline
USAGE
}
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0;;
    --out) OUT="$2"; shift 2;;
    --set) SETS="$SETS$2"$'\n'; shift 2;;
    --all-spacers) SPACERS="all"; shift;;
    --check-only) EXPORT=0; shift;;
    --no-render) RENDER=0; shift;;
    --no-colours) COLOURS=0; shift;;
    --params) PARAMS="$2"; shift 2;;
    *) echo "build_model.sh: unknown option '$1' (try -h)" >&2; exit 2;;
  esac
done
FC="${FREECAD_CMD:-freecad.cmd}"
command -v "$FC" >/dev/null || { echo "build_model.sh: '$FC' not found (set FREECAD_CMD)" >&2; exit 1; }
mkdir -p "$OUT" || exit 1
OUT="$(cd "$OUT" && pwd)"
LOG="$(BC_REPO="$REPO" BC_OUT="$OUT" BC_SETS="$SETS" BC_SPACERS="$SPACERS" BC_EXPORT="$EXPORT" BC_RENDER="$RENDER" BC_PARAMS="$PARAMS" PYTHONDONTWRITEBYTECODE=1 \
      "$FC" -c "exec(open('$REPO/model/build_model.py').read()); run_cli()" 2>&1)"
printf '%s\n' "$LOG" | grep -E '^(CHECK|SUMMARY|EXPORTED|RESULT|Traceback|  File|[A-Za-z.]*(Error|Exception))'
if printf '%s\n' "$LOG" | grep -q '^RESULT: OK$'; then
  # the colours, the groups and the table of the parameters go into the .FCStd by the FreeCAD interface on an offscreen display (freecad.cmd cannot store them);
  # if that fails the file stays without colours and the build says so: it does not fail
  if [ "$EXPORT" = "1" ] && [ -f "$OUT/PETBottleCutter.FCStd" ] && [ "$COLOURS" = "1" ]; then
    CARGS=(); while IFS= read -r line; do [ -n "$line" ] && CARGS+=(--set "$line"); done <<< "$SETS"
    python3 "$HERE/colour_fcstd.py" "$OUT/PETBottleCutter.FCStd" "${CARGS[@]}" || echo "build_model.sh: WARNING: the .FCStd has no colours (see above); the build itself is fine" >&2
  fi
  exit 0
fi
echo "build_model.sh: failed (no 'RESULT: OK' line)" >&2
exit 1
