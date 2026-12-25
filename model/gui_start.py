# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Start-up script of the project, run by tools/freecad_gui.sh as `freecad model/gui_start.py`.

FreeCAD imports a .py file given on its command line, with its own path known: the repository is found from this file, and no FreeCAD
preference (macro path, user configuration) is read or changed. Once the main window is up it builds the model and starts watching the
sources, exactly as the macro PETBottleCutter_Watch does."""
import os
import sys

_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_model = os.path.join(_repo, "model")
if _model not in sys.path:
    sys.path.insert(0, _model)


def _start():
    import gui_regenerate
    gui_regenerate.toggle_watch(_repo)


from PySide import QtCore                      # noqa: E402

QtCore.QTimer.singleShot(1500, _start)         # after the main window is shown, so that the 3D view exists
