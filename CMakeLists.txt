# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
#
# CMake is only the conductor here: it names the targets and the tests, and rebuilds what a change makes out of date. The work is done by
# the scripts of tools/, which run alone without CMake (tools/build_model.sh, tools/gen_docs.sh...). No logic is written twice.
#
#   cmake --preset default                 once
#   cmake --build --preset default         the model: build, check, export (STL, .FCStd, pictures) into build/model
#   cmake --build --preset default --target parts     every printed part alone (STL, BREP, guards), only the ones what they read has changed; --target part_Base for one
#   cmake --build --preset default --target docs      regenerate docs/generated from the parameters and the model
#   ctest --preset unit                    the unit tests of the pure-Python plans (tests/): a fraction of a second, no FreeCAD
#   ctest --preset fast                    the quick tests (about 60 s): the tools, the register, the privacy, the checks of the model
#   ctest --preset mutation                the mutations (about 12 min): every check must be able to fail (tools/mutate.py)
#   ctest --preset full                    all of them (about 4.5 min): + the documentation up to date, the inline variant, every spacer
#   cmake --preset default -DVARIANT=inline -DSTRIP_WIDTH=6    try other values without editing parameters.toml (not kept in the files)
cmake_minimum_required(VERSION 3.20)
project(pet-bottle-cutter LANGUAGES NONE)

set(VARIANT "" CACHE STRING "Override variant.name: standalone or inline (empty: the value of model/parameters.toml)")
set(STRIP_WIDTH "" CACHE STRING "Override strip.width in mm (empty: the value of model/parameters.toml)")
set(BC_OVERRIDES "" CACHE STRING "More overrides, a ;-list of section.key=value (a TOML value: strip.width=6 or variant.name=\"inline\")")
option(BC_RENDER "Make the shaded pictures of the model (the slowest step of the build)" ON)

find_program(FREECAD_CMD NAMES freecad.cmd FreeCADCmd freecadcmd)
if(NOT FREECAD_CMD)
  message(FATAL_ERROR "FreeCAD without its interface not found (freecad.cmd, FreeCADCmd): install FreeCAD or give -DFREECAD_CMD=<path>")
endif()
find_program(BASH_EXE bash REQUIRED)
find_program(PYTHON_EXE NAMES python3 python REQUIRED)
if(FREECAD_CMD MATCHES "/snap/" AND (CMAKE_BINARY_DIR MATCHES "^/tmp" OR CMAKE_BINARY_DIR MATCHES "/\\."))
  message(WARNING "A snap FreeCAD cannot read /tmp or a hidden folder: put the build folder under a visible folder of your home (the preset uses build/ in the repository)")
endif()

# overrides passed to the scripts as --set options
set(BC_SET_ARGS "")
if(VARIANT)
  list(APPEND BC_SET_ARGS --set "variant.name=\"${VARIANT}\"")
endif()
if(STRIP_WIDTH)
  list(APPEND BC_SET_ARGS --set "strip.width=${STRIP_WIDTH}")
endif()
foreach(o IN LISTS BC_OVERRIDES)
  list(APPEND BC_SET_ARGS --set "${o}")
endforeach()
set(BC_RENDER_ARGS "")
if(NOT BC_RENDER)
  set(BC_RENDER_ARGS --no-render)
endif()

set(TOOLS ${CMAKE_SOURCE_DIR}/tools)
set(RUN ${CMAKE_COMMAND} -E env FREECAD_CMD=${FREECAD_CMD})

# What a change to any of these makes out of date: the parameters, the model, the library, the tools that read them.
file(GLOB_RECURSE BC_MODEL_SOURCES CONFIGURE_DEPENDS ${CMAKE_SOURCE_DIR}/model/*.py ${CMAKE_SOURCE_DIR}/lib/*.py)
file(GLOB BC_DETAILS CONFIGURE_DEPENDS ${CMAKE_SOURCE_DIR}/requirements/details/*.md)
set(BC_INPUTS ${CMAKE_SOURCE_DIR}/model/parameters.toml ${BC_MODEL_SOURCES})

# --- the model: build, check, export ---------------------------------------------------------------------------------------------------
set(BC_MODEL_STAMP ${CMAKE_BINARY_DIR}/model/.built)
add_custom_command(
  OUTPUT ${BC_MODEL_STAMP}
  COMMAND ${RUN} ${BASH_EXE} ${TOOLS}/build_model.sh --out ${CMAKE_BINARY_DIR}/model ${BC_RENDER_ARGS} ${BC_SET_ARGS}
  COMMAND ${CMAKE_COMMAND} -E touch ${BC_MODEL_STAMP}
  DEPENDS ${BC_INPUTS} ${TOOLS}/build_model.sh
  COMMENT "model: build, check and export to build/model"
  VERBATIM)
add_custom_target(model ALL DEPENDS ${BC_MODEL_STAMP})

# --- one target per printed part, rebuilt only when what it reads has changed (REQ-BottleCutter-F-Build-0015) ------------------------------------------------------
# The parameter file is split into pieces (build/params/<piece>.json, rewritten only when a VALUE of the piece changes); each part depends on the pieces it reads
# and on the code that builds it (model/part_deps.toml); the driver tools/build_part.py then compares, to the precision of the parameter, what the part read the last time.
execute_process(COMMAND ${PYTHON_EXE} ${TOOLS}/parts_cmake.py OUTPUT_FILE ${CMAKE_BINARY_DIR}/parts.cmake RESULT_VARIABLE BC_PARTS_RESULT)
if(NOT BC_PARTS_RESULT EQUAL 0)
  message(FATAL_ERROR "tools/parts_cmake.py failed: see model/part_deps.toml")
endif()
include(${CMAKE_BINARY_DIR}/parts.cmake)
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS ${CMAKE_SOURCE_DIR}/model/part_deps.toml)
set(BC_PIECE_FILES "")
foreach(piece IN LISTS BC_PIECES)
  list(APPEND BC_PIECE_FILES ${CMAKE_BINARY_DIR}/params/${piece}.json)
endforeach()
add_custom_command(
  OUTPUT ${BC_PIECE_FILES}
  COMMAND ${PYTHON_EXE} ${TOOLS}/split_params.py --out ${CMAKE_BINARY_DIR}/params ${BC_SET_ARGS}
  DEPENDS ${CMAKE_SOURCE_DIR}/model/parameters.toml ${TOOLS}/split_params.py ${CMAKE_SOURCE_DIR}/lib/cadlib/params.py
  COMMENT "parameters: the pieces that changed"
  VERBATIM)
set(BC_PART_REPORTS "")
foreach(part IN LISTS BC_PARTS)
  set(BC_DEPENDS "")
  foreach(piece IN LISTS BC_PART_${part}_PIECES)
    list(APPEND BC_DEPENDS ${CMAKE_BINARY_DIR}/params/${piece}.json)
  endforeach()
  add_custom_command(
    OUTPUT ${CMAKE_BINARY_DIR}/parts/${part}.json
    BYPRODUCTS ${CMAKE_BINARY_DIR}/parts/${part}.stl ${CMAKE_BINARY_DIR}/parts/${part}.brep
    COMMAND ${RUN} ${PYTHON_EXE} ${TOOLS}/build_part.py ${part} --out ${CMAKE_BINARY_DIR}/parts ${BC_SET_ARGS}
    DEPENDS ${BC_DEPENDS} ${BC_PART_${part}_CODE}
    COMMENT "part ${part}"
    VERBATIM)
  add_custom_target(part_${part} DEPENDS ${CMAKE_BINARY_DIR}/parts/${part}.json)
  list(APPEND BC_PART_REPORTS ${CMAKE_BINARY_DIR}/parts/${part}.json)
endforeach()
add_custom_target(parts DEPENDS ${BC_PART_REPORTS})

# --- the generated documentation (written into docs/generated, which is committed) ----------------------------------------------------
set(BC_DOCS_STAMP ${CMAKE_BINARY_DIR}/docs/.generated)
add_custom_command(
  OUTPUT ${BC_DOCS_STAMP}
  COMMAND ${RUN} ${BASH_EXE} ${TOOLS}/gen_docs.sh
  COMMAND ${CMAKE_COMMAND} -E touch ${BC_DOCS_STAMP}
  DEPENDS ${BC_INPUTS} ${BC_DETAILS} ${TOOLS}/gen_docs.sh ${TOOLS}/gen_docs.py ${TOOLS}/check_details.py
  COMMENT "docs: regenerate docs/generated from the parameters and the model"
  VERBATIM)
add_custom_target(docs DEPENDS ${BC_DOCS_STAMP})

# --- the tests ---------------------------------------------------------------------------------------------------------------------------
enable_testing()
function(bc_test name labels)
  add_test(NAME ${name} COMMAND ${ARGN} WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
  set_tests_properties(${name} PROPERTIES LABELS "${labels}" ENVIRONMENT "FREECAD_CMD=${FREECAD_CMD}")
endfunction()

# unit: pure Python, no FreeCAD (tests/): milliseconds
bc_test(unit_tests              "unit;fast" ${PYTHON_EXE} -m unittest discover -s tests)
# fast: no FreeCAD, or one build without exports
bc_test(tools_answer_help       fast ${BASH_EXE} ${TOOLS}/check_help.sh)
bc_test(details_register        fast ${PYTHON_EXE} ${TOOLS}/check_details.py)
bc_test(no_personal_data        fast ${BASH_EXE} ${TOOLS}/check_privacy.sh)
bc_test(freecad_canary          fast ${PYTHON_EXE} ${TOOLS}/canary.py)
bc_test(model_checks            fast ${BASH_EXE} ${TOOLS}/build_model.sh --check-only ${BC_SET_ARGS})
# full: also the figures, other configurations, every spacer
bc_test(docs_up_to_date         full ${BASH_EXE} ${TOOLS}/gen_docs.sh --check)
bc_test(model_inline_variant    full ${BASH_EXE} ${TOOLS}/build_model.sh --check-only --set "variant.name=\"inline\"")
bc_test(model_all_spacers       full ${BASH_EXE} ${TOOLS}/build_model.sh --all-spacers --no-render --out ${CMAKE_BINARY_DIR}/test_all_spacers)
# the .FCStd of the export has its colours, its groups and the table of the parameters (the FreeCAD interface on an offscreen display, read back)
bc_test(fcstd_colours           full ${PYTHON_EXE} ${TOOLS}/colour_fcstd.py --verify ${CMAKE_BINARY_DIR}/test_all_spacers/PETBottleCutter.FCStd)
set_tests_properties(fcstd_colours PROPERTIES DEPENDS model_all_spacers)
# every part built alone and from scratch, in parallel: the pieces and the code each declares in model/part_deps.toml are the ones it reads
bc_test(parts_declared_dependencies full ${PYTHON_EXE} ${TOOLS}/build_part.py --all --force --jobs 5 --out ${CMAKE_BINARY_DIR}/test_parts)
# mutation: every check must be able to fail (about 12 min): ctest --preset mutation
bc_test(checks_can_fail         mutation ${PYTHON_EXE} ${TOOLS}/mutate.py --jobs 5)
