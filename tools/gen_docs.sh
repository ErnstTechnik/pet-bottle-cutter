#!/bin/bash
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# gen_docs.sh -- the generated documentation: the figures drawn by the model and the pages written from the real parameters.
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
OUT="$REPO/docs/generated"
CHECK=0; SETS=""
usage() { cat <<'USAGE'
usage: gen_docs.sh [-h|--help] [--check] [--out DIR] [--set SECTION.KEY=VALUE]...

Writes docs/generated/: figures/*.svg (sections and measurements of the model, drawn by FreeCAD without its interface: the levels of the base,
the section by the slot, how the coins are held, the engraved texts), Parameters.md (every tunable parameter, its status, its meaning, the
detail that traces it, and the derived values) and Figures.md. Nothing there is written by hand: change model/parameters.toml and run this.

  --check          write nothing in docs/generated: regenerate into out/gen_check/ and compare. Exit 1 if a committed file differs, i.e.
                   if the documentation no longer matches the parameters (or the model).
  --out DIR        where to write (default: docs/generated)
  --set K=V        override one parameter for the figures (a try; the pages then describe the file, not the override)
  FREECAD_CMD      environment: the headless FreeCAD (default: freecad.cmd). A snap FreeCAD cannot read /tmp or hidden folders.
Exit status: 0 = written (or identical with --check); 1 = a difference (--check) or a failure; 2 = usage error.
Example:  tools/gen_docs.sh        tools/gen_docs.sh --check
USAGE
}
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0;;
    --check) CHECK=1; shift;;
    --out) OUT="$2"; shift 2;;
    --set) SETS="$SETS$2"$'\n'; shift 2;;
    *) echo "gen_docs.sh: unknown option '$1' (try -h)" >&2; exit 2;;
  esac
done
FC="${FREECAD_CMD:-freecad.cmd}"
command -v "$FC" >/dev/null || { echo "gen_docs.sh: '$FC' not found (set FREECAD_CMD)" >&2; exit 1; }
TARGET="$OUT"
[ $CHECK -eq 1 ] && TARGET="$REPO/out/gen_check"
rm -rf "$TARGET"; mkdir -p "$TARGET/figures" || exit 1
TARGET="$(cd "$TARGET" && pwd)"
LOG="$(BC_REPO="$REPO" BC_FIGURES="$TARGET/figures" BC_SETS="$SETS" PYTHONDONTWRITEBYTECODE=1 "$FC" -c "exec(open('$REPO/model/build_model.py').read()); run_figures_cli()" 2>&1)"
printf '%s\n' "$LOG" | grep -E '^(FIGURES|RESULT|Traceback|  File|[A-Za-z.]*(Error|Exception))'
printf '%s\n' "$LOG" | grep -q '^RESULT: OK$' || { echo "gen_docs.sh: the figures failed" >&2; exit 1; }
PYTHONDONTWRITEBYTECODE=1 python3 "$HERE/gen_docs.py" --root "$REPO" --out "$TARGET" || exit 1
if [ $CHECK -eq 1 ]; then
  if LC_ALL=C diff -r "$TARGET" "$REPO/docs/generated" > "$REPO/out/gen_check.diff" 2>&1; then
    echo "gen_docs.sh --check: docs/generated matches the parameters and the model"; rm -rf "$TARGET" "$REPO/out/gen_check.diff"; exit 0
  fi
  echo "gen_docs.sh --check: docs/generated is out of date; run tools/gen_docs.sh. Differing files:" >&2
  grep -E '^(Only in|Files )' "$REPO/out/gen_check.diff" | sed 's/^/  /' >&2
  exit 1
fi
