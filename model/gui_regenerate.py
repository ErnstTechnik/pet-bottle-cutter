# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Regenerates the model in the FreeCAD interface, and optionally keeps it up to date while you edit the sources.

Called by the macros of ../macros/ (do not run it by hand):
    regenerate(repo)   rebuild every part from model/parameters.toml and the part scripts, check them, and replace the objects of the
                       document 'PETBottleCutter' (created on the first call). If the build fails, the error is written to the Report view
                       and the document keeps the last good model.
    toggle_watch(repo) start or stop watching model/, lib/ and parameters.toml: any saved change regenerates the model (about 3 s).

Every run reloads the scripts from disk, so a change to a part, to the library or to the parameters takes effect without restarting FreeCAD
(except a change to this very file). The checks run each time; failures and warnings are listed in the Report view."""
import os
import sys
import time

import FreeCAD

DOC_NAME = "PETBottleCutter"
WATCH_ATTR = "_pet_bottle_cutter_watch"          # kept on the FreeCAD module so that it survives a reload of this file


def _folders(repo):
    return [os.path.join(repo, "lib"), os.path.join(repo, "model")]


def _purge(repo):
    """Forget the modules loaded from the repository, so that the next import reads the files again."""
    roots = tuple(os.path.abspath(f) + os.sep for f in _folders(repo))
    for name, module in list(sys.modules.items()):
        path = getattr(module, "__file__", None)
        if path and name != __name__ and os.path.abspath(path).startswith(roots):
            del sys.modules[name]


def _say(text):
    FreeCAD.Console.PrintMessage(text + "\n")


def _document():
    if DOC_NAME in FreeCAD.listDocuments():
        return FreeCAD.getDocument(DOC_NAME), False
    return FreeCAD.newDocument(DOC_NAME), True


def regenerate(repo, sets=None):
    """Returns the build result (a dict) or None if the build failed."""
    repo = os.path.abspath(repo)
    _purge(repo)
    for folder in _folders(repo):
        if folder not in sys.path:
            sys.path.insert(0, folder)
    started = time.time()
    try:
        import build_model
        import colours
        result = build_model.build(repo, sets or {}, with_checks=True)
    except Exception as exc:                     # the cause is shown; the document is left as it was
        FreeCAD.Console.PrintError("PET Bottle Cutter: the build failed, the document is unchanged: %s: %s\n" % (type(exc).__name__, exc))
        return None

    doc, first = _document()
    for obj in list(doc.Objects):
        doc.removeObject(obj.Name)
    printed_group = doc.addObject("App::DocumentObjectGroup", "Printed_parts")
    hardware_group = doc.addObject("App::DocumentObjectGroup", "Hardware_and_illustration")
    for group, shapes in ((printed_group, result["printed"]), (hardware_group, result["bought"])):
        for name, shape in shapes.items():
            obj = doc.addObject("Part::Feature", name)
            obj.Shape = shape
            group.addObject(obj)
            if FreeCAD.GuiUp:
                obj.ViewObject.ShapeColor = build_model.colour_of(name)
                if name in colours.TRANSPARENT:
                    obj.ViewObject.Transparency = colours.TRANSPARENT[name]
    doc.recompute()
    if FreeCAD.GuiUp:
        import FreeCADGui
        if first:
            FreeCAD.setActiveDocument(doc.Name)
            FreeCADGui.SendMsgToActiveView("ViewFit")         # only the first time: later runs keep your view

    report = result["report"]
    for status, name, detail in report.rows:
        if status == "FAIL":
            FreeCAD.Console.PrintError("  FAIL  %s  %s\n" % (name, detail))
        elif status == "WARN":
            FreeCAD.Console.PrintWarning("  WARN  %s  %s\n" % (name, detail))
    _say("PET Bottle Cutter: model regenerated in %.1f s, variant %s, %d checks, %d FAIL, %d WARN"
         % (time.time() - started, result["lay"].variant, len(report.rows), report.failures(), report.warnings()))
    return result


def _newest(repo):
    """Latest modification time of the sources and the parameters."""
    newest = 0.0
    for folder in _folders(repo):
        for root, _dirs, files in os.walk(folder):
            for name in files:
                if name.endswith((".py", ".toml")):
                    newest = max(newest, os.path.getmtime(os.path.join(root, name)))
    return newest


class Watch:
    def __init__(self, repo, interval_ms=1000):
        self.repo = os.path.abspath(repo)
        self.stamp = _newest(self.repo)
        self.busy = False
        self.timer = None
        self.interval_ms = interval_ms

    def check(self):
        """Regenerate if a source changed since the last look. Returns True if it did. Called by the timer."""
        if self.busy:
            return False
        stamp = _newest(self.repo)
        if stamp == self.stamp:
            return False
        self.stamp = stamp                         # one attempt per change: a failing build is reported once, not every second
        self.busy = True
        try:
            regenerate(self.repo)
        finally:
            self.busy = False
        return True

    def start(self):
        from PySide import QtCore
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.check)
        self.timer.start(self.interval_ms)

    def stop(self):
        if self.timer is not None:
            self.timer.stop()
            self.timer = None


def toggle_watch(repo):
    """Start watching (and regenerate now), or stop if already watching."""
    current = getattr(FreeCAD, WATCH_ATTR, None)
    if current is not None and current.timer is not None:
        current.stop()
        _say("PET Bottle Cutter: watching stopped")
        return False
    watch = Watch(repo)
    setattr(FreeCAD, WATCH_ATTR, watch)
    regenerate(repo)
    watch.start()
    _say("PET Bottle Cutter: watching %s and %s; save a file and the model is regenerated (run the macro again to stop)" % tuple(
        os.path.relpath(f, repo) for f in _folders(repo)))
    return True
