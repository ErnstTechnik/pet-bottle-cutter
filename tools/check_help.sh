#!/bin/bash
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# check_help.sh -- the convention: EVERY tool in tools/ answers -h / --help with a usage text and exit status 0.
case "$1" in
  -h|--help) cat <<'USAGE'
usage: check_help.sh [-h|--help]

Runs every tool listed in TOOLS below with -h and checks that it prints something and exits 0, and that every script of tools/
is in the list. Add a tool to TOOLS (and to tools/README.md) when you add it. Exit status: the number of problems found.
USAGE
  exit 0;;
  "") ;;
  *) echo "check_help.sh: unknown option '$1' (try -h)" >&2; exit 2;;
esac
cd "$(dirname "$0")" || exit 2
TOOLS=(export_public.py make_package.py check_outputs.py render_picture.py report_dimensions.py draw_dimensions.py build_model.sh build_part.py canary.py colour_fcstd.py check_help.sh mutate.py parts_cmake.py split_params.py check_details.py check_privacy.sh gen_docs.sh gen_docs.py freecad_gui.sh prototypes/test_base_002/gen_test_base.sh)
bad=0
for t in "${TOOLS[@]}"; do
  [ -e "$t" ] || { case "$t" in prototypes/*) continue;; esac; }     # the superseded prototype is not in the public copy
  case "$t" in *.py) out=$(python3 "$t" -h 2>&1); rc=$?;; *) out=$(bash "$t" -h 2>&1); rc=$?;; esac
  if [ $rc -eq 0 ] && [ -n "$out" ]; then printf "ok    %s\n" "$t"; else printf "FAIL  %s (exit %d)\n" "$t" $rc; bad=$((bad+1)); fi
done
for f in $(ls *.sh *.py prototypes/*/*.sh prototypes/*/*.py 2>/dev/null | grep -v 'gen_test_base.py'); do
  printf '%s\n' "${TOOLS[@]}" | grep -qx "$f" || { echo "MISSING from TOOLS: $f"; bad=$((bad+1)); }
done
exit $bad
