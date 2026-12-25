#!/usr/bin/env python3
# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""draw_dimensions.py -- the schematic drawing of the tool with the name of the parameter behind each dimension (SVG, pure Python).

usage: draw_dimensions.py [-h] [--params FILE] [--out FILE]
tools/report_dimensions.py writes the same drawing with the table. A schematic: circles and rectangles at scale, without the fillets and engravings.
Exit status: 0; 2 for a bad parameter file.
Example:  tools/draw_dimensions.py --out out/dimensions.svg
"""
import argparse
import os
import sys
from xml.sax.saxutils import escape

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path[:0] = [os.path.join(ROOT, "lib"), os.path.join(ROOT, "model")]
import plan                       # noqa: E402
import report                     # noqa: E402
from layout import Layout         # noqa: E402
from cadlib import params as cparams   # noqa: E402

SCALE = 6.0            # pixels per mm


class Sheet:
    def __init__(self):
        self.body = []

    def add(self, text):
        self.body.append(text)

    def rect(self, x, y, w, h, cls):
        self.add('<rect class="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (cls, x, y, w, h))

    def circle(self, x, y, r, cls):
        self.add('<circle class="%s" cx="%.1f" cy="%.1f" r="%.1f"/>' % (cls, x, y, r))

    def line(self, x1, y1, x2, y2, cls="d"):
        self.add('<line class="%s" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (cls, x1, y1, x2, y2))

    def text(self, x, y, s, anchor="start", cls="t"):
        self.add('<text class="%s" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (cls, x, y, anchor, escape(s)))

    def hdim(self, x1, x2, y, label, ref_y):
        """A horizontal dimension at height y, with extension lines from ref_y."""
        for x in (x1, x2):
            self.line(x, ref_y, x, y + (4 if y > ref_y else -4), "e")
        self.line(x1, y, x2, y)
        self.line(x1, y - 4, x1, y + 4)
        self.line(x2, y - 4, x2, y + 4)
        self.text((x1 + x2) / 2.0, y - 5, label, "middle")

    def vdim(self, y1, y2, x, label, ref_x, side=1):
        """A vertical dimension at abscissa x, the label on the right (side = 1) or on the left (-1)."""
        for y in (y1, y2):
            self.line(ref_x, y, x + 4 * side, y, "e")
        self.line(x, y1, x, y2)
        self.line(x - 4, y1, x + 4, y1)
        self.line(x - 4, y2, x + 4, y2)
        self.text(x + 8 * side, (y1 + y2) / 2.0 + 4, label, "start" if side > 0 else "end")


def plan_view(s, p, lay, v, ox, oy):
    """The base and the rollers seen from above; (ox, oy) is the central axis, +Y up."""
    n = report.number
    X = lambda x: ox + x * SCALE
    Y = lambda y: oy - y * SCALE
    ears = p.details.base
    r = lay.radius * SCALE
    centres = plan.ear_centres(list(lay.rollers.values()), lay.radius + ears.ear_reach, ears.ear_angle)
    for ex, ey in centres:
        s.circle(X(ex), Y(ey), ears.ear_radius * SCALE, "base")
        s.circle(X(ex), Y(ey), v["screw_cone"] / 2.0 * SCALE, "hole")
        s.circle(X(ex), Y(ey), v["screw_hole"] / 2.0 * SCALE, "hole")
    for cx, _ in lay.rollers.values():
        s.circle(X(cx), Y(0), r, "base")
        s.circle(X(cx), Y(0), r, "roller")
        s.circle(X(cx), Y(0), v["axis_hole"] / 2.0 * SCALE, "hole")
        s.circle(X(cx), Y(v["pin_offset"]), v["axis_hole"] / 2.0 * SCALE, "hole")
    xs, ys = [c[0] for c in centres], [c[1] for c in centres]
    x_min, x_max = min(xs) - ears.ear_radius, max(xs) + ears.ear_radius
    y_min, y_max = min(ys) - ears.ear_radius, max(ys) + ears.ear_radius
    blade_y0, blade_y1 = -p.blade.edge_y, -(p.blade.edge_y + p.blade.width)
    s.rect(X(-lay.radius), Y(blade_y0), (lay.axis_distance + 2 * lay.radius) * SCALE, p.blade.width * SCALE, "blade")
    s.text(X(lay.slot_x), Y((blade_y0 + blade_y1) / 2.0) + 4, "blade %s x %s (blade.width, blade.thickness)" % (n(p.blade.width), n(p.blade.thickness)), "middle")
    s.hdim(X(0), X(lay.axis_distance), Y(y_max) - 22, "rollers.axis_distance %s" % n(lay.axis_distance), Y(0))
    s.hdim(X(x_min), X(x_max), Y(y_max) - 48, "length %s (derived)" % n(v["base_length"]), Y(y_max))
    s.hdim(X(-lay.radius), X(lay.radius), Y(y_min) + 28, "rollers.diameter %s" % n(v["diameter"]), Y(0))
    s.vdim(Y(y_max), Y(y_min), X(x_max) + 26, "width %s" % n(v["base_width"]), X(x_max))
    s.vdim(Y(v["pin_offset"]), Y(0), X(x_min) - 14, "rollers.pin_offset_y %s" % n(v["pin_offset"]), X(0), -1)
    s.vdim(Y(0), Y(blade_y0), X(x_min) - 14, "blade.edge_y %s" % n(p.blade.edge_y), X(0), -1)
    s.line(X(lay.slot_x), Y(6), X(lay.slot_x), Y(y_max) - 6, "e")
    s.text(X(lay.slot_x), Y(y_max) - 8, "slot %s" % n(v["slot"]), "middle")


def side_view(s, p, lay, v, ox, oy):
    """The two stacks seen from the front; (ox, oy) is the central axis at the underside of the base."""
    n = report.number
    X = lambda x: ox + x * SCALE
    Z = lambda z: oy - z * SCALE
    centres = plan.ear_centres(list(lay.rollers.values()), lay.radius + p.details.base.ear_reach, p.details.base.ear_angle)
    x_min = min(c[0] for c in centres) - p.details.base.ear_radius
    x_max = max(c[0] for c in centres) + p.details.base.ear_radius
    base, riser = v["base_thickness"], v["riser"]
    s.rect(X(-lay.radius), Z(base), (lay.axis_distance + 2 * lay.radius) * SCALE, base * SCALE, "base")
    for x0, x1 in ((x_min, -lay.radius), (lay.axis_distance + lay.radius, x_max)):
        s.rect(X(x0), Z(v["ear_thickness"]), (x1 - x0) * SCALE, v["ear_thickness"] * SCALE, "base")
    if riser:
        s.rect(X(x_min), Z(0), (x_max - x_min) * SCALE, riser * SCALE, "riser")
    levels = (("spacer", base, base + v["spacer_total"]), ("top", base + v["spacer_total"], base + v["spacer_total"] + v["top"]),
              ("knob", base + v["spacer_total"] + v["top"], base + v["stack"]))
    for cx, _ in lay.rollers.values():
        for cls, z0, z1 in levels:
            s.rect(X(cx - lay.radius), Z(z1), 2 * lay.radius * SCALE, (z1 - z0) * SCALE, cls)
    right = X(x_max)
    for label, z0, z1, column in (("spacer %s" % n(v["spacer_total"]), levels[0][1], levels[0][2], 24),
                                  ("top.height %s" % n(v["top"]), levels[1][1], levels[1][2], 24),
                                  ("knob %s" % n(v["knob"]), levels[2][1], levels[2][2], 24),
                                  ("base %s" % n(base), 0.0, base, 24), ("height %s" % n(v["height"]), 0.0, base + v["stack"], 150)):
        s.vdim(Z(z1), Z(z0), right + column, label, right)
    s.vdim(Z(v["ear_thickness"]), Z(0), X(x_min) - 14, "ears %s" % n(v["ear_thickness"]), X(x_min), -1)
    if riser:
        s.vdim(Z(0), Z(-riser), X(x_min) - 14, "riser.height %s" % n(riser), X(x_min), -1)
    s.text(X(lay.slot_x), Z(base + v["stack"]) - 10, "strip.width %s: the spacer seat" % n(p.strip.width), "middle")


def svg(p):
    """The drawing, as text."""
    lay, v = Layout(p), report.values(p)
    s = Sheet()
    width, ox = 1010, 320.0
    half = v["base_width"] / 2.0 * SCALE
    plan_y = 100 + half
    side_y = plan_y + half + 90 + (v["base_thickness"] + v["stack"]) * SCALE + 40
    height = side_y + v["riser"] * SCALE + 50
    s.text(20, 24, "From above (schematic, millimetres): the parameter behind each dimension", cls="h")
    plan_view(s, p, lay, v, ox, plan_y)
    s.text(20, plan_y + half + 75, "From the front", cls="h")
    side_view(s, p, lay, v, ox, side_y)
    style = ("svg{font-family:sans-serif} .bg{fill:#ffffff} .t{font-size:13px;fill:#111} .h{font-size:15px;font-weight:bold;fill:#111} .d{stroke:#c0392b;stroke-width:1}"
             " .e{stroke:#c0392b;stroke-width:0.5;stroke-dasharray:3 3} .base{fill:#d9d9d9;stroke:#555;stroke-width:1} .riser{fill:#c4d7c4;stroke:#555}"
             " .roller{fill:none;stroke:#2c3e90;stroke-width:1.5} .spacer{fill:#aebfe8;stroke:#2c3e90} .top{fill:#e8b9ae;stroke:#8a3324} .knob{fill:#f0d27a;stroke:#8a6d1a}"
             " .hole{fill:#ffffff;stroke:#555} .blade{fill:#4a9c7c;fill-opacity:0.35;stroke:#2a6b52}")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">\n<style>%s</style>\n'
            '<rect class="bg" width="100%%" height="100%%"/>\n%s\n</svg>\n' % (width, height, width, height, style, "\n".join(s.body)))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Draws the schematic of the dimensions (SVG).", epilog="Exit status: 0 done, 2 bad input.\nExample:  tools/draw_dimensions.py --out out/dimensions.svg", formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--params", default=os.path.join(ROOT, "model", "parameters.toml"), metavar="FILE")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "dimensions.svg"), metavar="FILE")
    args = ap.parse_args(argv)
    try:
        drawing = svg(cparams.load(args.params))
    except (cparams.ParameterError, ValueError, OSError) as exc:
        print("draw_dimensions.py: %s" % exc, file=sys.stderr)
        return 2
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(drawing)
    print(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
