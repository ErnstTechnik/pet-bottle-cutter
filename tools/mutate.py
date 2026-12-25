#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""mutate.py -- can the checks of the model fail?

A check that cannot fail proves nothing. For each mutation of tools/mutations.toml this tool makes a COPY of the sources (never the sources themselves), applies
the mutation -- a parameter changed (`set`) or a piece of code replaced (`patch`) -- builds and checks the model in the copy, and requires that the NAMED check
gives the expected status (FAIL, WARN, or a clear refusal of the build). A mutation that no check notices is reported as MISSED. The unmodified copy is
built first: it must have no FAIL, and a mutation counts only for a check whose status it changed.
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CHECK_LINE = re.compile(r"^CHECK (PASS|WARN|FAIL) (.+?)(?:\s{2,}(.*))?$")


def parse_checks(text):
    """{name: status} of the CHECK lines of the output of build_model.sh."""
    found = {}
    for line in text.splitlines():
        m = CHECK_LINE.match(line.rstrip())
        if m:
            found[m.group(2).strip()] = m.group(1)
    return found


def refusal(text):
    m = re.search(r"^RESULT: FAIL (\S+): (.*)$", text, re.M)
    return None if not m else "%s: %s" % (m.group(1), m.group(2))


def make_copy(dest):
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    for folder in ("model", "lib", "tests", "tools", "docs"):       # the unit tests import tools and compare the committed dimension documents
        shutil.copytree(os.path.join(REPO, folder), os.path.join(dest, folder), ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "prototypes"))


def apply(mutation, dest):
    """Applies the patches in the copy. Returns an error text, or None."""
    for patch in mutation.get("patch", []):
        path = os.path.join(dest, patch["file"])
        with open(path) as handle:
            text = handle.read()
        if text.count(patch["old"]) != 1:
            return "the patch of %s does not apply: the text to replace occurs %d times (it must occur once)" % (patch["file"], text.count(patch["old"]))
        with open(path, "w") as handle:
            handle.write(text.replace(patch["old"], patch["new"]))
    return None


def build(dest, sets, export=False):
    """Builds and checks the model in the copy; with export, also exports it (STL included, without the pictures), for the checks of the files."""
    cmd = ["bash", os.path.join(dest, "tools", "build_model.sh")] + (["--no-render", "--out", os.path.join(dest, "out", "mutant")] if export else ["--check-only"])
    for s in sets:
        cmd += ["--set", s]
    run = subprocess.run(cmd, cwd=dest, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=900)
    return run.stdout + "\n" + run.stderr


def run_tests(dest):
    """The unit tests (pure Python) in the copy: (exit status, output)."""
    run = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=dest, capture_output=True, text=True, timeout=300,
                         env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return run.returncode, run.stdout + "\n" + run.stderr


def build_part_in(dest, part):
    """One part built alone (tools/build_part.py --force) in the copy: the output of the driver."""
    run = subprocess.run([sys.executable, os.path.join(dest, "tools", "build_part.py"), part, "--force", "--out", os.path.join(dest, "out", "parts")], cwd=dest,
                         capture_output=True, text=True, timeout=600, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return run.stdout + "\n" + run.stderr


def verify_colours_in(dest):
    """The .FCStd exported in the copy, read back by tools/colour_fcstd.py --verify: (exit status, output)."""
    run = subprocess.run([sys.executable, os.path.join(dest, "tools", "colour_fcstd.py"), "--verify", os.path.join(dest, "out", "mutant", "PETBottleCutter.FCStd")], cwd=dest,
                         capture_output=True, text=True, timeout=300, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return run.returncode, run.stdout + "\n" + run.stderr


def judge_colours(mutation, status, output):
    """For a mutation of the colour step: reading the file back must find a PROBLEM that matches `check`."""
    problems = [line for line in output.splitlines() if line.startswith("PROBLEM")]
    if status == 0:
        return "MISSED", "the file passes the verification although the colour step is broken"
    if any(re.search(mutation["check"], line) for line in problems):
        return "NOTICED", problems[0][:110]
    return "BAD", "the verification fails, but not with %r: %s" % (mutation["check"], (problems[0] if problems else output.strip()[-100:])[:100])


def judge_part(mutation, output):
    """For a mutation of the declarations of a part: the build of the part alone must be refused, with a message that matches `check`."""
    failed = [line for line in output.splitlines() if line.startswith("FAILED")]
    if not failed:
        return "MISSED", "the part was built although its declarations are wrong"
    if re.search(mutation["check"], output):
        return "NOTICED", failed[0][:110]
    return "BAD", "the build failed, but not with %r: %s" % (mutation["check"], failed[0][:100])


def judge_tests(mutation, status, output):
    """For a mutation of the pure-Python plans: the unit tests must fail, and the named test must be among the failures."""
    if status == 0:
        return "MISSED", "the unit tests all pass with the mutation"
    named = [line for line in output.splitlines() if re.match(r"^(FAIL|ERROR): ", line) and re.search(mutation["check"], line)]
    if named:
        return "NOTICED", named[0][:100]
    return "BAD", "the unit tests fail, but not %r: %s" % (mutation["check"], "; ".join(l for l in output.splitlines() if re.match(r"^(FAIL|ERROR): ", l))[:120])


def judge(mutation, output, baseline):
    """('NOTICED' | 'MISSED' | 'BAD', text)."""
    expect = mutation.get("expect", "FAIL")
    pattern = re.compile(mutation["check"])
    if expect == "REFUSED":
        why = refusal(output)
        if why and pattern.search(why):
            return "NOTICED", "the build refused it: %s" % why[:100]
        return "MISSED", "the build was not refused with a message matching %r%s" % (mutation["check"], " (it said: %s)" % why[:80] if why else "")
    why = refusal(output)
    if why:
        return "BAD", "the mutation stopped the build before the checks (%s): choose a milder one or expect REFUSED" % why[:120]
    now = parse_checks(output)
    hits = [(n, s) for n, s in now.items() if pattern.search(n)]
    if not hits:
        return "BAD", "no check matches %r in the mutated run" % mutation["check"]
    changed = [n for n, s in hits if s == expect and baseline.get(n) != expect]
    if changed:
        others = sorted(n for n, s in now.items() if s == "FAIL" and not pattern.search(n))
        return "NOTICED", "%s: %s%s" % (expect, changed[0][:90], " (+%d other FAIL)" % len(others) if others else "")
    return "MISSED", "%d matching check(s), none became %s: %s" % (len(hits), expect, ", ".join("%s %s" % (s, n[:50]) for n, s in hits[:2]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog="Exit status: 0 = every mutation was noticed; 1 = one was missed, was bad, or the unmodified model has a FAIL; 2 = usage error.\n"
                                        "Example:  tools/mutate.py --list        tools/mutate.py --only blade-loose ear-floor        tools/mutate.py --jobs 6\n"
                                        "Each mutation builds the model once (about a minute): they run in parallel, --jobs at a time. FREECAD_CMD: the headless FreeCAD.")
    ap.add_argument("--mutations", default=os.path.join(REPO, "tools", "mutations.toml"), help="the list of mutations (default: tools/mutations.toml)")
    ap.add_argument("--only", nargs="+", metavar="ID", help="run only these mutations")
    ap.add_argument("--list", action="store_true", help="list the mutations and exit")
    ap.add_argument("--jobs", type=int, default=4, help="builds in parallel (default 4)")
    ap.add_argument("--keep", action="store_true", help="keep the copies (out/mutants/<id>) and their output")
    args = ap.parse_args(argv)
    with open(args.mutations, "rb") as handle:
        mutations = tomllib.load(handle)["mutation"]
    ids = [m["id"] for m in mutations]
    if len(ids) != len(set(ids)):
        print("mutate.py: duplicate ids in %s" % args.mutations, file=sys.stderr)
        return 2
    if args.list:
        for m in mutations:
            print("%-26s expects %-7s %-48s %s" % (m["id"], m.get("expect", "FAIL"), m["check"][:48], m["why"]))
        return 0
    if args.only:
        unknown = [i for i in args.only if i not in ids]
        if unknown:
            print("mutate.py: unknown mutation(s): %s (try --list)" % ", ".join(unknown), file=sys.stderr)
            return 2
        mutations = [m for m in mutations if m["id"] in args.only]
    work = os.path.join(REPO, "out", "mutants")
    os.makedirs(work, exist_ok=True)
    baseline = {}
    if any(not m.get("tests") and not m.get("part") and not m.get("colours") for m in mutations):                       # the model is built only if a mutation needs it
        print("baseline: the unmodified model ...", flush=True)
        make_copy(os.path.join(work, "baseline"))
        base_out = build(os.path.join(work, "baseline"), [])
        baseline = parse_checks(base_out)
        bad = [n for n, s in baseline.items() if s == "FAIL"]
        if not baseline or bad or refusal(base_out):
            print("mutate.py: the unmodified model does not pass (%s): fix it first" % (refusal(base_out) or ", ".join(bad[:3]) or "no check ran"), file=sys.stderr)
            return 1
        print("baseline: %d checks, none failing\n" % len(baseline), flush=True)
    if any(m.get("tests") for m in mutations):
        make_copy(os.path.join(work, "baseline_tests"))
        code, out = run_tests(os.path.join(work, "baseline_tests"))
        if code != 0:
            print("mutate.py: the unit tests do not pass on the unmodified sources: fix them first\n%s" % out[-800:], file=sys.stderr)
            return 1

    def one(mutation):
        dest = os.path.join(work, mutation["id"])
        make_copy(dest)
        err = apply(mutation, dest)
        if err:
            return mutation, "BAD", err, ""
        if mutation.get("colours"):
            build(dest, mutation.get("set", []), True)
            status, out = verify_colours_in(dest)
            code, text = judge_colours(mutation, status, out)
            return mutation, code, text, out
        if mutation.get("part"):
            out = build_part_in(dest, mutation["part"])
            status, text = judge_part(mutation, out)
            return mutation, status, text, out
        if mutation.get("tests"):
            code, out = run_tests(dest)
            status, text = judge_tests(mutation, code, out)
            return mutation, status, text, out
        out = build(dest, mutation.get("set", []), mutation.get("export", False))
        status, text = judge(mutation, out, baseline)
        return mutation, status, text, out

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for mutation, status, text, out in pool.map(one, mutations):
            print("%-8s %-26s %s" % (status, mutation["id"], text), flush=True)
            results.append({"id": mutation["id"], "why": mutation["why"], "status": status, "detail": text})
            if args.keep:
                with open(os.path.join(work, mutation["id"] + ".out.txt"), "w") as handle:
                    handle.write(out)
            shutil.rmtree(os.path.join(work, mutation["id"]), ignore_errors=True) if not args.keep else None
    if not args.keep:
        shutil.rmtree(os.path.join(work, "baseline"), ignore_errors=True)
        shutil.rmtree(os.path.join(work, "baseline_tests"), ignore_errors=True)
    with open(os.path.join(work, "report.json"), "w") as handle:
        json.dump(results, handle, indent=2)
    noticed = sum(1 for r in results if r["status"] == "NOTICED")
    print("\nSUMMARY %d mutations, %d noticed, %d not" % (len(results), noticed, len(results) - noticed))
    return 0 if noticed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
