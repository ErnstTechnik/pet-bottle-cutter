#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""make_package.py -- builds what is attached to a GitHub release and put on Thingiverse (REQ-BottleCutter-F-Distribution-0001).

Builds the tool afresh from model/parameters.toml, every width of spacer included, then writes in DIR:
  pet-bottle-cutter-VERSION.zip             STL, STEP, assembly notice, quick start, dimensions, picture, licences
  pet-bottle-cutter-VERSION-assembly.FCStd  the assembly to look at in FreeCAD
  thingiverse/files/    the STL files, the zip and the assembly
  thingiverse/images/   the picture of the model and the photos of docs/images
  thingiverse/description.md
and looks inside everything for data about this machine (tools/check_outputs.py). Stops at the first failing check.

usage: make_package.py [-h] [--out DIR] [--allow-dirty]
Exit status: 0 = the package is ready; 1 = refused (modified files, a failing build, or personal data found).
Environment: FREECAD_CMD, FREECAD_GUI (the colours of the .FCStd; without it the file has none).
Example:  tools/make_package.py
"""
import argparse
import os
import shutil
import subprocess
import sys
import zipfile

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
NAME = "pet-bottle-cutter"
DOCS = ("docs/Assembly.md", "docs/Quick-Start.md", "docs/Dimensions.md", "docs/images/dimensions.svg", "docs/images/model.png",
        "LICENSE.md", "LICENSES/CC-BY-SA-4.0.txt", "LICENSES/GPL-3.0.txt")


def files_of(folder, suffix):
    return sorted(f for f in os.listdir(folder) if f.endswith(suffix))


def assemble(build, out, version):
    """Writes the zip, the assembly and the thingiverse folder from the files of a finished build; returns the path of the zip."""
    stl, step = os.path.join(build, "stl"), os.path.join(build, "step")
    if not os.path.isdir(stl) or not files_of(stl, ".stl"):
        raise RuntimeError("no STL in %s" % stl)
    top = "%s-%s" % (NAME, version)
    archive_path = os.path.join(out, top + ".zip")
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in files_of(stl, ".stl"):
            archive.write(os.path.join(stl, name), "%s/stl/%s" % (top, name))
        for name in files_of(step, ".step"):
            archive.write(os.path.join(step, name), "%s/step/%s" % (top, name))
        photos = sorted(f for f in os.listdir(os.path.join(REPO, "docs", "images")) if f.startswith("photo-"))
        for source in DOCS + tuple("docs/images/" + f for f in photos):      # docs/Assembly.md shows the photos
            archive.write(os.path.join(REPO, source), "%s/%s" % (top, source))
    model = os.path.join(out, top + "-assembly.FCStd")
    shutil.copy(os.path.join(build, "PETBottleCutter.FCStd"), model)
    files, images = os.path.join(out, "thingiverse", "files"), os.path.join(out, "thingiverse", "images")
    os.makedirs(files)
    os.makedirs(images)
    for name in files_of(stl, ".stl"):
        shutil.copy(os.path.join(stl, name), files)
    shutil.copy(archive_path, files)
    shutil.copy(model, files)
    pictures = os.path.join(REPO, "docs", "images")
    for number, picture in enumerate(photos + ["model.png"], 1):
        shutil.copy(os.path.join(pictures, picture), os.path.join(images, "%d-%s" % (number, picture)))
    shutil.copy(os.path.join(REPO, "docs", "Thingiverse.md"), os.path.join(out, "thingiverse", "description.md"))
    return archive_path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Builds the package for the GitHub release and Thingiverse.", epilog="Exit status: 0 ready, 1 refused.\nExample:  tools/make_package.py", formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(REPO, "out", "package"), help="where the package goes; emptied first (default: out/package)")
    ap.add_argument("--allow-dirty", action="store_true", help="build even if tracked files are modified (a trial, not to be published)")
    args = ap.parse_args(argv)
    if not args.allow_dirty and subprocess.run(["git", "-C", REPO, "diff", "--quiet", "HEAD"]).returncode != 0:
        print("make_package.py: tracked files are modified: commit them first, so that the package is a known version", file=sys.stderr)
        return 1
    out = os.path.abspath(args.out)
    mark = os.path.join(out, ".package")
    if os.path.isdir(out) and os.listdir(out):
        if not os.path.exists(mark):
            print("make_package.py: %s is not empty and was not made by this tool: nothing touched" % out, file=sys.stderr)
            return 1
        shutil.rmtree(out)
    os.makedirs(out, exist_ok=True)
    open(mark, "w").close()
    build = os.path.join(out, "build")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    run = subprocess.run(["bash", os.path.join(REPO, "tools", "build_model.sh"), "--all-spacers", "--no-render", "--out", build], env=env, capture_output=True, text=True)
    print("\n".join(line for line in run.stdout.splitlines() if not line.startswith("CHECK PASS")))
    if run.returncode != 0:
        print(run.stderr, file=sys.stderr)
        print("make_package.py: the build has failures: no package", file=sys.stderr)
        return 1
    with open(os.path.join(REPO, "VERSION")) as handle:
        version = handle.read().strip()
    archive = assemble(build, out, version)
    model = archive[:-len(".zip")] + "-assembly.FCStd"
    published = [archive, model, os.path.join(out, "thingiverse")]
    if subprocess.run([sys.executable, os.path.join(REPO, "tools", "check_outputs.py")] + published).returncode != 0:
        os.remove(archive)
        os.remove(model)
        shutil.rmtree(os.path.join(out, "thingiverse"))
        print("make_package.py: personal data found: the package has been removed", file=sys.stderr)
        return 1
    print("make_package.py: ready in %s (%s and thingiverse/)" % (out, os.path.basename(archive)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
