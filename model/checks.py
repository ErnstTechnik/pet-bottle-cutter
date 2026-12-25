# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Automatic checks on the model (REQ-BottleCutter-F-Build-0003). Each figure comes from the shapes built, not from the parameters."""
import itertools
import math

import Part

from cadlib import checks as c
from cadlib import text
from cadlib import selftest
from parts import riser as riser_part
from parts import top as top_part
import measure
import plan
from cadlib.geometry import V, tight_box
from assembly import bottle_wall, strip as strip_solid
from parts import base as base_part
from parts import spacer as spacer_part


def run(p, lay, printed, bought):
    r = c.Report()
    printer = (p.printer.bed_x, p.printer.bed_y, p.printer.bed_z)

    # 0. the library, on shapes of its own
    selftest.run(r, p.details.text.font)

    # 1. every printed part: one valid solid that fits the printer
    for name, shape in printed.items():
        if c.solid(r, name, shape):
            c.bbox_within(r, name, shape, printer)

    # the base without its maker text, for what is measured by many probes (isInside is very slow on the thousands of faces of the letters) and for the symmetry,
    # which the text breaks on purpose (a different piece on each end)
    bare_base = base_part.build(p, lay, with_text=False, with_coin_label=False)
    label_only = base_part.build(p, lay, with_text=False, with_coin_label=True) if p.details.base.coin_label_enabled else bare_base
    rules_base = base_part.build(p, lay, with_text=False, with_coin_label=False, with_lugs=False)     # the walls round the coins do not depend on the lugs: far fewer faces to probe
    full_base = printed["Base"]                  # the text only removes material: a check on the bare base (no interference, distances) holds for the engraved one
    printed = dict(printed)
    printed["Base"] = bare_base

    # 2. levels: the base spans Z = -thickness .. 0, the lugs of the screws stop lower
    box = tight_box(printed["Base"])
    r.verdict(abs(box.ZMax) < 1e-6 and abs(box.ZMin + lay.base_thickness) < 1e-6, "Base spans Z = -thickness .. 0 (variant %s)" % lay.variant,
              "Z %.3f .. %.3f, thickness %g" % (box.ZMin, box.ZMax, lay.base_thickness))
    for i, (ex, ey) in enumerate(base_part.ear_centres(p, lay), start=1):
        probe_y = ey + (6.0 if ey > 0 else -6.0)          # 6 mm from the centre: outside the screw head, inside the ear
        top_ear = printed["Base"].isInside(V(ex, probe_y, p.base.plateau_top_z - 0.3), 1e-6, True)
        above = printed["Base"].isInside(V(ex, probe_y, p.base.plateau_top_z + 0.3), 1e-6, True)
        r.verdict(top_ear and not above, "Ear %d top is at Z = %g" % (i, p.base.plateau_top_z), "solid just below: %s, just above: %s" % (top_ear, above))
    for i, (ex, ey) in enumerate(base_part.ear_centres(p, lay), start=1):      # the floor under the countersink of an ear (REQ-BottleCutter-F-Safety-0003)
        x = ex + base_part.ear_hole_diameter(p) / 2.0 + 0.05                    # just outside the passage of the thread, where the cone is deepest
        z = -lay.base_thickness
        while z < p.base.plateau_top_z and printed["Base"].isInside(V(x, ey, z + 0.025), 1e-6, True):
            z += 0.05
        floor = z + lay.base_thickness
        r.verdict(floor >= p.checks.min_ear_floor, "Ear %d keeps a floor under the countersink" % i,
                  "%.2f mm of material under the cone (required >= %g; cone %.2f mm deep in an ear %g mm thick)" % (floor, p.checks.min_ear_floor, base_part.countersink_depth(p), p.base.plateau_top_z + lay.base_thickness))
    if p.details.knob.top_fillet > 0:                                          # the top of the grip is rounded (DET-Knob-0002): none at the sharp corner of a lobe
        for which in ("C", "O"):
            kx = lay.rollers[which][0]
            f = p.details.knob.top_fillet
            sharp = printed["Knob_" + which].isInside(V(kx + lay.radius - 0.2, 0.0, lay.stack_top - 0.2), 1e-6, True)
            below = printed["Knob_" + which].isInside(V(kx + lay.radius - 0.2, 0.0, lay.stack_top - f - 0.5), 1e-6, True)
            r.verdict(not sharp and below, "Knob_%s top is rounded (radius %g)" % (which, f), "corner of a lobe empty: %s, material under the fillet: %s" % (not sharp, below))
    r_fillet = p.details.base.ear_fillet
    if r_fillet > 0:                                                           # the ears are rounded (DET-Base-0003): material at the fillet, none at the sharp corner
        idx = 0
        for cx, _ in lay.rollers.values():
            for k in (0, 1):
                idx += 1
                ex, ey = base_part.ear_centres(p, lay)[idx - 1]
                ux, uy = ex - cx, ey
                norm = math.hypot(ux, uy)
                ux, uy = ux / norm, uy / norm
                rho = p.details.base.ear_radius
                z_mid = (p.base.plateau_top_z - lay.base_thickness) / 2.0
                # top edge: a point just inside the sharp corner of the top, outside the rounded one
                corner = printed["Base"].isInside(V(ex + ux * (rho - 0.2), ey + uy * (rho - 0.2), p.base.plateau_top_z - 0.2), 1e-6, True)
                # junction: on the bisector of the empty wedge between the side of the lug and the outline, at half the depth of the fillet
                (px, py), = [pt for pt in base_part.junction_points(p, lay, cx, (ex, ey))[:1]]
                nx, ny = (px - cx), py
                nn = math.hypot(nx, ny)
                nx, ny = nx / nn, ny / nn
                tx, ty = -ny, nx
                if (tx * (px - ex) + ty * (py - ey)) < 0:
                    tx, ty = -tx, -ty                                           # along the outline, away from the lug
                phi = math.acos(max(-1.0, min(1.0, ux * tx + uy * ty)))
                depth = 0.5 * r_fillet * (1.0 / math.sin(phi / 2.0) - 1.0)
                bx, by = ux + tx, uy + ty
                bn = math.hypot(bx, by)
                filled = printed["Base"].isInside(V(px + bx / bn * depth, py + by / bn * depth, z_mid), 1e-6, True)
                r.verdict(not corner and filled, "Ear %d is rounded (radius %g)" % (idx, r_fillet),
                          "top edge rounded: %s, fillet at the outline filled: %s" % (not corner, filled))
    for i, sy in enumerate((+1, -1), start=1):
        cy = sy * lay.coin_offset_y
        centre = V(lay.slot_x, cy, -p.base.coin_depth / 2.0)
        r.verdict(not printed["Base"].isInside(centre, 1e-6, True), "Coin recess %d is open" % i)
    # how the coins are held (REQ-BottleCutter-F-Material-0006): R1 per quadrant, R2 in the direction of the push, measured on the shape
    ok_rules, details = measure.rules(rules_base, p, lay)
    for sy, s, problems in details:
        label = "Coin at Y %+.2f" % (sy * lay.coin_offset_y)
        r.verdict(min(s["quadrants"]) >= p.checks.coin_min_quadrant, "%s: at least %g degrees of support in each quadrant (R1)" % (label, p.checks.coin_min_quadrant),
                  "quadrants %s degrees (total %.1f, largest free arc %.1f)" % (" / ".join("%.1f" % q for q in s["quadrants"]), s["total"], s["largest_gap"]))
        r.verdict(min(s["push_plus_y"], s["push_minus_y"]) >= p.checks.coin_min_projection,
                  "%s: held over at least %g %% of its diameter along +Y and along -Y (R2)" % (label, 100 * p.checks.coin_min_projection),
                  "push +Y: %.1f %%, push -Y: %.1f %% (wall of at least %g mm)" % (100 * s["push_plus_y"], 100 * s["push_minus_y"], p.checks.coin_support_wall))
    # the low ring: present as asked, half the height of the coin, below the plastic
    probe = V(lay.slot_x, lay.coin_offset_y + lay.coin_diameter / 2.0 + p.details.base.coin_ring_width / 2.0, -p.base.coin_depth / 2.0 - 0.0)
    ring_top = -p.base.coin_depth + p.details.base.coin_ring_height_ratio * lay.coin_thickness
    has_ring = printed["Base"].isInside(V(probe.x, probe.y, ring_top - 0.05), 1e-6, True)
    if p.details.base.coin_ring == "force":
        r.verdict(has_ring and not printed["Base"].isInside(V(probe.x, probe.y, ring_top + 0.05), 1e-6, True),
                  "Low ring round the coins (forced) stops at Z = %.2f, %.2f mm under the coin" % (ring_top, (lay.coin_thickness - p.base.coin_depth) - ring_top),
                  "half the thickness of the coin above the floor of the recess; the plastic at Z = 0 passes %.2f mm above it" % -ring_top)
    else:
        r.passed("Low ring round the coins (auto): %s" % ("present, the rules fail without it" if has_ring else "absent, the spacers alone satisfy the rules"))

    # the engraved width: a spacer with its label must have lost material to the engraving
    if p.details.spacer.label_enabled:
        bare = spacer_part.build(p, lay, "C", with_label=False)
        engraved = bare.Volume - printed["Spacer_C"].Volume
        r.verdict(engraved > 0.1, "Spacer_C carries its engraved width", "engraving removes %.2f mm3 (label '%s', size %.2f mm)" % (
            engraved, spacer_part.label_for(lay.spacer_height, p.details.spacer.label_decimal), min(p.details.spacer.label_size_max, p.details.spacer.label_size_ratio * lay.spacer_height)))

    # the L and R marks on the tops (DET-Top-0003)
    if p.details.top.mark_enabled:
        for which in ("C", "O"):
            bare = top_part.build(p, lay, which, with_mark=False)
            removed = bare.Volume - printed["Top_" + which].Volume
            r.verdict(removed > 0.3, "Top_%s carries its mark '%s' on the -Y edge" % (which, top_part.MARKS[which]),
                      "engraving removes %.2f mm3, %.1f mm deep" % (removed, p.details.text.depth))

    # the arrow and the letter on the upper face of the tops (DET-Top-0004, DET-Top-0005), and the letter and the width on the outer flank of the spacers (DET-Spacer-0005)
    wall_min = p.checks.min_engraving_wall
    for which in ("C", "O"):
        full = printed["Top_" + which]
        voids = {}
        for what, flag, kwargs in (("arrow", p.details.top.arrow_enabled, {"with_arrow": False}), ("letter", p.details.top.mark_top_enabled, {"with_top_mark": False})):
            if not flag:
                continue
            bare = top_part.build(p, lay, which, **kwargs)
            removed = bare.Volume - full.Volume
            r.verdict(removed > 0.1, "Top_%s carries its %s on the upper face" % (which, what), "engraving removes %.2f mm3, %.1f mm deep" % (removed, p.details.text.depth))
            if removed > 0.1:                                    # nothing removed: no void to measure the distance of (it would crash)
                voids[what] = bare.cut(full)
        pocket = top_part.pin_pocket(p, lay, which)
        pairs = [(what, pocket, "the pin pocket") for what in voids] + ([("arrow", voids["letter"], "the letter")] if len(voids) == 2 else [])
        for what, other, other_name in pairs:
            gap = voids[what].distToShape(other)[0]
            r.verdict(gap >= wall_min, "Top_%s: the %s keeps %g mm from %s" % (which, what, wall_min, other_name), "distance %.2f mm" % gap)
    if p.details.spacer.label_outer_enabled:
        for which in ("C", "O"):
            bare = spacer_part.build(p, lay, which, with_outer_label=False)
            removed = bare.Volume - printed["Spacer_" + which].Volume
            r.verdict(removed > 0.1, "Spacer_%s carries its letter and its width on the outer flank" % which, "engraving '%s' removes %.2f mm3" % (spacer_part.outer_text(which, lay.spacer_height, p.details.spacer.label_decimal), removed))

    # the maker text on the outer arcs of the base (DET-Base-0009) and the label of the coin in each recess (DET-Base-0010)
    if p.details.base.mark_enabled:
        removed = label_only.Volume - full_base.Volume                     # what the maker text removes (the label of the coins is in both)
        pieces, mark_size = base_part.mark_layout(p, lay, bare_base)
        r.verdict(removed > 1.0, "The base carries its maker text on the front and the back",
                  "%d pieces at size %.1f: %s; engraving removes %.1f mm3, %.1f mm deep" % (len(pieces), mark_size, " | ".join("%s on %s" % (s, side) for s, side, _ in pieces), removed, p.details.text.depth))
    if p.details.base.coin_label_enabled:
        r.verdict(bare_base.Volume - label_only.Volume > 0.5, "Each coin recess carries its label '%s'" % lay.coin_label, "engraving removes %.1f mm3 (two recesses)" % (bare_base.Volume - label_only.Volume))
    # an engraved stroke thinner than the nozzle is not printed: the stem of every text, at its size
    strokes = [("maker text of the base", p.details.base.mark_font, mark_size if p.details.base.mark_enabled else p.details.base.mark_size, p.details.base.mark_enabled),
               ("label of the coin", p.details.text.font, p.details.base.coin_label_size, p.details.base.coin_label_enabled),
               ("width on the spacers", p.details.text.font, min(p.details.spacer.label_size_max, p.details.spacer.label_size_ratio * lay.spacer_height), p.details.spacer.label_enabled),
               ("letter on the tops", p.details.text.font, p.details.top.mark_size, p.details.top.mark_enabled)]
    for what, font, size, enabled in strokes:
        if enabled:
            stem = text.stroke_width(font, size)
            r.verdict(stem >= p.printer.nozzle, "Engraved stroke of the %s is at least a nozzle wide" % what, "stem %.2f mm at size %.2f (nozzle %g)" % (stem, size, p.printer.nozzle))

    # the riser (REQ-BottleCutter-F-Variants-0008): the outline of the base, under it, with the passages of the fixing screws
    if "Riser" in printed:
        riser = printed["Riser"]
        h = riser_part.height(p)
        t = lay.base_thickness
        box = tight_box(riser)
        r.verdict(abs(box.ZMax + t) < 1e-6 and abs(box.ZMin + t + h) < 1e-6, "Riser is under the base, %g mm high" % h, "Z %.3f .. %.3f, the base underside at Z = %g" % (box.ZMin, box.ZMax, -t))
        def outline_area(shape, z):
            wires = [w for w in shape.slice(V(0, 0, 1), z) if w.Length > 1.0]
            return Part.Face(max(wires, key=lambda w: w.Length)).Area
        a_base, a_riser = outline_area(bare_base, -t + riser_part.SLICE), outline_area(riser, -t - h / 2.0)
        r.verdict(abs(a_base - a_riser) < 0.05, "Riser has the outline of the base", "%.2f mm2 against %.2f mm2 of the section of the base just above its underside" % (a_riser, a_base))
        diameter = base_part.ear_hole_diameter(p)
        open_holes = [(ex, ey) for ex, ey in base_part.ear_centres(p, lay)
                      if all(not riser.isInside(V(ex, ey, -t - h * f), 1e-6, True) for f in (0.1, 0.5, 0.9))
                      and riser.isInside(V(ex + diameter / 2.0 + 0.5, ey, -t - h / 2.0), 1e-6, True)]
        r.verdict(len(open_holes) == len(base_part.ear_centres(p, lay)), "Riser has a passage of %.1f mm for each of the %d fixing screws, at the lugs of the base" % (diameter, len(base_part.ear_centres(p, lay))),
                  "%d open and surrounded by material" % len(open_holes))
        shaft_d = p.hardware.m6_diameter + p.hardware.m6_hole_clearance
        through = base_part.axis_hole_centres(p, lay) + base_part.pin_hole_centres(p, lay)
        open_shafts = [(x, y) for x, y in through if all(not riser.isInside(V(x, y, -t - h * f), 1e-6, True) for f in (0.1, 0.5, 0.9))
                       and riser.isInside(V(x + shaft_d / 2.0 + 0.5, y, -t - h / 2.0), 1e-6, True)]
        r.verdict(len(open_shafts) == len(through), "Riser has a hole of %.1f mm under each of the %d axes and pins of the base" % (shaft_d, len(through)),
                  "%d open: the rods and the pins may go on through the riser" % len(open_shafts))
        ear = p.base.plateau_top_z + t                                       # the thickness of a lug of the base, where the head sinks
        r.passed("Fixing screws through the base and the riser: %.0f mm at least" % plan.screw_length(ear, h, p.checks.min_screw_in_wood),
                 "%g mm of lug + %g mm of riser + %g mm in the wood (the countersunk head sinks into the lug, %.2f mm deep)" % (ear, h, p.checks.min_screw_in_wood, base_part.countersink_depth(p)))

    # the pin holes (DET-Base-0005, DET-Base-0006): through the base, at both sides of each axis
    d = p.details.base
    expected = [(cx, s * p.rollers.pin_offset_y) for cx, _ in lay.rollers.values() for s in ((+1, -1) if d.pin_holes_both_sides else (+1,))]
    absent = [(cx, y) for cx, sy in ((cx, s) for cx, _ in lay.rollers.values() for s in (+1, -1)) for y in [sy * p.rollers.pin_offset_y]
              if (cx, y) not in expected]
    zs = [-lay.base_thickness + 0.3, -lay.base_thickness / 2.0, -0.3]
    def hole_open(x, y, levels):
        return all(not bare_base.isInside(V(x, y, z), 1e-6, True) for z in levels)
    for x, y in expected:
        levels = zs if d.pin_holes_through else zs[1:]
        r.verdict(hole_open(x, y, levels), "Pin hole at (%g, %+g) is %s" % (x, y, "through the base" if d.pin_holes_through else "open"),
                  "probed at Z = %s" % ", ".join("%.1f" % z for z in levels))
    for x, y in absent:
        r.verdict(not hole_open(x, y, [-0.3]), "No pin hole at (%g, %+g) (single-sided pin holes)" % (x, y))
    # the pin length room: what the model leaves for a standard bolt (DET-Base-0005)
    z_surface = lay.top_z0 + lay.top_height
    floor = -lay.base_thickness if d.pin_holes_through else -p.base.pin_hole_depth
    room = (z_surface - p.hardware.m6_head_height) - (floor + p.base.pin_end_margin)
    fitting = [n for n in p.hardware.m6_standard_lengths if n <= room]
    if fitting:
        r.passed("Pin length: the longest standard bolt that fits is M6 x %g" % fitting[-1],
                 "shank room %.1f mm (head %g mm, %s hole)" % (room, p.hardware.m6_head_height, "through" if d.pin_holes_through else "blind"))
    else:
        r.fail("Pin length: no standard M6 bolt fits", "shank room %.1f mm" % room)

    # symmetry of the base, measured: what does not match its mirror image or its half-turn (DET-Base-0006)
    base = bare_base
    half_turn = base.copy()
    half_turn.rotate(V(lay.slot_x, 0, 0), V(0, 0, 1), 180)
    def kept(other):                       # a fuzzy common (0.01 mm): the plain one returns nothing when the two bodies share the faces of the fillets
        return base.common(other, 0.01).Volume
    asymmetry = {
        "about the slot plane X = %g" % lay.slot_x: base.Volume - kept(base.mirror(V(lay.slot_x, 0, 0), V(1, 0, 0))),
        "about the line of the axes Y = 0": base.Volume - kept(base.mirror(V(0, 0, 0), V(0, 1, 0))),
        "under a half-turn about (%g, 0)" % lay.slot_x: base.Volume - kept(half_turn),
    }
    tolerance = p.checks.symmetry_tolerance
    for what, volume in asymmetry.items():
        if volume <= tolerance:
            r.passed("Base is symmetric %s" % what, "asymmetry %.1f mm3 (tolerance %g)" % (volume, tolerance))
        else:
            r.warn("Base is not symmetric %s" % what, "asymmetry %.1f mm3 of %.0f (tolerance %g)" % (volume, base.Volume, tolerance))

    # nothing of the upper part overhangs the lower one, and on the line of the slot (where the plastic slides) the base meets the plastic only at the coins
    base = bare_base
    top = p.base.plateau_top_z
    def slab(z0, z1):
        return base.common(Part.makeBox(400, 400, z1 - z0, V(-200, -200, z0)))
    foot = slab(top + 0.05, top + 0.2)                      # just above the plateau: the pedestal
    ground = slab(top - 0.2, top - 0.05)                    # just below: the plateau
    ground.translate(V(0, 0, 0.25))
    overhang = foot.cut(ground).Volume
    r.verdict(overhang < 1.0, "Nothing of the upper part overhangs the lower part", "material above Z = %g with nothing under it: %.2f mm3" % (top, overhang))
    wall = p.details.base.coin_wall
    coin_r = lay.coin_diameter / 2.0
    bare = []
    for k in range(-180, 181):
        y = k * 0.25
        if base.isInside(V(lay.slot_x, y, -0.05), 1e-6, True):          # base material right under Z = 0 on the line of the slot
            distances = [abs(y - s * lay.coin_offset_y) for s in (+1, -1)]
            if not any(coin_r - 0.01 < dist <= coin_r + wall + 0.3 for dist in distances):
                bare.append(y)
    r.verdict(not bare, "On the line of the slot the base meets the plastic at the coins only",
              "base surface at Z = 0 outside the coins and their wall at Y = %s mm" % (", ".join("%.2f" % y for y in bare[:6]) + (" ..." if len(bare) > 6 else "")) if bare
              else "base at Z = 0 only in the %g mm wall round the coins, Y scanned over +/-45 mm" % wall)

    # 3. printed parts do not interfere with each other
    for (na, a), (nb, b) in itertools.combinations(printed.items(), 2):
        c.no_overlap(r, na, a, nb, b)

    # 4. the slot between the rollers
    c.distance_equals(r, "slot between Spacer_C and Spacer_O", printed["Spacer_C"], printed["Spacer_O"], lay.slot_width)
    if p.details.top.blend_end_y > 0:               # the straight face does not stop abruptly: where the old step was, between the face and the circle, there is material
        for which in ("C", "O"):
            cx, toward = lay.rollers[which]
            y = -p.details.top.straight_len - 0.3
            x_circle = (lay.radius ** 2 - y ** 2) ** 0.5
            probe = V(cx + toward * (x_circle + 0.6 * (lay.radius - x_circle)), y, lay.top_z0 + lay.top_height / 2.0)
            r.verdict(printed["Top_" + which].isInside(probe, 1e-6, True), "Top_%s: the end of the guide is blended, not a step" % which,
                      "material 0.3 mm beyond the old end of the face, between the face and the circle")
    c.distance_equals(r, "slot between Top_C and Top_O", printed["Top_C"], printed["Top_O"], lay.slot_width)

    # 5. the bottle, for the ends of the range: its wall, whose lower end is a helix of the pitch of the cut, and the strip that leaves it through
    # the slot (the strip: in the slot, off the spacers and the base; the wall: off the spacers, the tops and the knobs)
    for diameter in p.checks.bottle_diameters:
        wall = bottle_wall(p, lay, diameter)
        worst = min(wall.distToShape(printed[n])[0] for n in ("Top_C", "Top_O", "Knob_C", "Knob_O"))
        r.verdict(worst >= p.checks.min_wall_clearance, "wall of a %g mm bottle clears the tops and knobs" % diameter,
                  "min distance %.3f mm (required >= %g)" % (worst, p.checks.min_wall_clearance))
        c.no_overlap(r, "Bottle wall (%g mm bottle)" % diameter, wall, "Base", printed["Base"])
        y_rear = -(p.blade.edge_y + p.blade.width)                      # the rear edge of the blade: beyond it the ramp of the spacer (DET-Spacer-0003)
        for n in ("Spacer_C", "Spacer_O"):
            if p.details.spacer.ramp_enabled:
                beyond = wall.common(Part.makeBox(4 * diameter, 4 * diameter, 4 * diameter, V(-2 * diameter, y_rear - 1.0 - 4 * diameter, -2 * diameter)))   # from 1 mm behind the step
                gap = beyond.distToShape(printed[n])[0]
                need = 0.9 * p.details.spacer.ramp_margin                  # the margin is vertical; the ramp is slightly inclined
                r.verdict(gap >= need, "Bottle wall (%g mm bottle) never touches %s beyond the blade" % (diameter, n),
                          "clearance %.3f mm under the edge of the bottle (the margin asked: %g mm, one layer)" % (gap, p.details.spacer.ramp_margin))
                continue
            common = wall.common(printed[n])
            if common.Volume > 1e-3:
                box = tight_box(common)                      # the plain bounding box of a helical surface is much too loose
                r.warn("Bottle wall (%g mm bottle) dips into %s" % (diameter, n),
                       "%.2f mm3: after the cut the helical edge goes down, below the seat plane Z = %g by up to %.2f mm, over the square corner of the spacer (Y %.1f .. %.1f); "
                       "the real edge rests on the spacer there (DN-004)" % (common.Volume, lay.spacer_height, lay.spacer_height - box.ZMin, box.YMin, box.YMax))
            else:
                r.passed("Bottle wall (%g mm bottle) clears %s" % (diameter, n))
        over_blade = wall.common(bought["Blade"]).Volume
        if over_blade > 1e-3:
            r.warn("Bottle wall (%g mm bottle) overlaps the blade plate" % diameter,
                   "%.1f mm3: the cut edge is drawn at the height of the seat (the pitch is the strip width); the real film rides over the blade, %g mm higher (not modelled)" % (over_blade, p.blade.thickness))
        ribbon = strip_solid(p, lay, diameter)
        nearest = min(ribbon.distToShape(printed[n])[0] for n in ("Spacer_C", "Spacer_O"))
        r.verdict(nearest >= p.checks.min_wall_clearance, "strip of a %g mm bottle passes the slot clear of the spacers" % diameter,
                  "min distance %.3f mm (required >= %g); %g mm of strip, %g mm wide" % (nearest, p.checks.min_wall_clearance, p.assembly.strip_length, lay.strip_width))
        for n in ("Base", "Top_C", "Top_O"):
            c.no_overlap(r, "Strip (%g mm bottle)" % diameter, ribbon, n, printed[n])

    # the hexagonal pockets are deeper than what they take (measured heights of the nut and of the head with its marking)
    play = p.checks.min_pocket_play
    hw = p.hardware
    for what, depth, need, given in (("base pocket (nut or head)", p.base.nut_pocket_depth, max(hw.m6_nut_height, hw.m6_head_height), "nut %g / head %g" % (hw.m6_nut_height, hw.m6_head_height)),
                                     ("knob pocket (nut)", p.knob.nut_pocket_depth, hw.m6_nut_height, "nut %g" % hw.m6_nut_height),
                                     ("top pocket (pin head)", p.top.pin_head_pocket_depth, hw.m6_head_height, "head %g" % hw.m6_head_height)):
        r.verdict(depth >= need + play, "The %s is deep enough" % what, "depth %g mm for %s mm (play %.2f mm, required >= %g)" % (depth, given, depth - need, play))
    # 6. the blade
    blade = bought["Blade"]
    squeeze = p.blade.thickness - lay.recess
    layers = lay.recess / p.printer.layer_height
    r.verdict(abs(layers - round(layers)) < 1e-6, "The recess of the blade is a whole number of layers", "%.2f mm = %.2f layers of %g mm" % (lay.recess, layers, p.printer.layer_height))
    if squeeze >= p.checks.min_blade_squeeze:
        r.passed("The blade is pinched between the spacer and the top", "%.2f mm thick in a %.2f mm recess: pinched by %.2f mm, the top rests on the blade (required >= %g, REQ-BottleCutter-F-Function-0004)" % (p.blade.thickness, lay.recess, squeeze, p.checks.min_blade_squeeze))
    elif squeeze >= 0:
        r.warn("The blade is hardly pinched", "pinched by %.2f mm only (required >= %g): the clamping is not reliable (REQ-BottleCutter-F-Function-0004)" % (squeeze, p.checks.min_blade_squeeze))
    else:
        r.fail("The blade is loose in its recess", "%.2f mm thick in a %.2f mm recess (REQ-BottleCutter-F-Function-0004)" % (p.blade.thickness, lay.recess))
    side = p.blade.bevel_side
    full_volume = (p.blade.width * p.blade.thickness) * blade.BoundBox.XLength
    angle = math.degrees(math.atan(p.blade.thickness / p.blade.bevel_length)) if side != "none" else 0.0
    ground = 0.0 if side == "none" else 0.5 * p.blade.thickness * p.blade.bevel_length * blade.BoundBox.XLength
    r.verdict(abs(blade.Volume - (full_volume - ground)) < 0.001 * full_volume, "Blade: bevel %s, %g mm long (%.1f degrees)" % (side, p.blade.bevel_length if side != "none" else 0.0, angle),
              "volume %.1f mm3 = plate %.1f minus the ground part %.1f" % (blade.Volume, full_volume, ground))
    if side != "none":                     # 0.05 mm behind the edge the blade is only as thick as the bevel allows, and it stays on the face opposite to the bevel
        thin = 0.05 * p.blade.thickness / p.blade.bevel_length
        sign = 1.0 if side == "upper" else -1.0
        z_face = lay.spacer_height + (0.0 if side == "upper" else p.blade.thickness)
        y_probe = -p.blade.edge_y - 0.05
        solid_in = blade.isInside(V(lay.slot_x, y_probe, z_face + sign * thin / 2.0), 1e-6, True)
        empty_out = not blade.isInside(V(lay.slot_x, y_probe, z_face + sign * (thin + 0.05)), 1e-6, True)
        r.verdict(solid_in and empty_out, "Blade: the edge lies on the %s face, the bevel is on the %s one" % ("lower" if side == "upper" else "upper", side),
                  "0.05 mm behind the edge the blade is %.3f mm thick (bevel %.2f mm long)" % (thin, p.blade.bevel_length))
    c.no_overlap(r, "Blade", blade, "Spacer_C", printed["Spacer_C"], otherwise="WARN")
    c.no_overlap(r, "Blade", blade, "Spacer_O", printed["Spacer_O"], otherwise="WARN")
    c.no_overlap(r, "Blade", blade, "Top_C", printed["Top_C"], otherwise="WARN")
    c.no_overlap(r, "Blade", blade, "Top_O", printed["Top_O"], otherwise="WARN")
    if p.details.spacer.blade_pocket:                                    # the pocket of the blade: a rear lip, the play measured (DET-Spacer-0004)
        play = p.details.spacer.blade_pocket_clearance
        y_rear = -(p.blade.edge_y + p.blade.width + play)
        for n in ("Spacer_C", "Spacer_O"):
            lip = printed[n].common(Part.makeBox(200, 3.0, lay.recess - 0.01, V(-100, y_rear - 3.0, lay.spacer_height + 0.01)))
            if lip.Volume < 1.0:
                r.verdict(False, "%s has a rear lip to the pocket of the blade" % n, "lip volume %.2f mm3 in the 3 mm behind Y = %.2f" % (lip.Volume, y_rear))
                continue
            gap = lip.distToShape(blade)[0]
            r.verdict(abs(gap - play) < 0.01, "%s: the blade sits in its pocket with the play asked" % n,
                      "play at the rear edge %.3f mm (asked: %g), lip %.1f mm3 in the 3 mm behind it" % (gap, play, lip.Volume))

    # 7. hardware against the printed parts (a bolt or a nut that does not fit is a defect of the model)
    solids_printed = list(printed.items())
    for hname, hshape in bought.items():
        if hname in ("Blade", "BottleWall", "Strip") or hname.startswith("Coin"):
            continue
        for pname, pshape in solids_printed:
            if pname == "StopDisc" and hname.startswith(("Nut", "Pin", "Bolt")):
                continue
            volume = hshape.common(pshape).Volume
            if volume > 0.05:
                r.fail("hardware %s fits %s" % (hname, pname), "overlap %.3f mm3" % volume)
    r.passed("hardware checked against the printed parts", "%d pieces of hardware" % sum(1 for n in bought if n not in ("Blade", "BottleWall", "Strip") and not n.startswith("Coin")))
    return r
