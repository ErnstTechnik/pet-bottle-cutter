# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The figures of the specification, drawn from the shapes the model builds (sections and measurements), as SVG: change a parameter, build
again, and the figures follow. The output is deterministic (text stays text, no date, no random identifiers) so that a committed figure can be
compared with a regenerated one (tools/gen_docs.sh --check). Run in FreeCAD (matplotlib is shipped with it)."""
import math
import os

import FreeCAD

import measure

V = FreeCAD.Vector
SVG_META = {"Date": None}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": "pet-bottle-cutter", "font.family": "sans-serif", "font.size": 8,
                         "axes.linewidth": 0.6})
    return plt


def _save(fig, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, format="svg", metadata=SVG_META)
    if os.environ.get("BC_FIGURES_PNG"):                      # a PNG next to it, to look at the figure without an SVG viewer (not a deliverable)
        fig.savefig(path[:-4] + ".png", format="png", dpi=110)
    _plt().close(fig)


def _outline(ax, shape, plane, offset, xi, yi, **style):
    """Plot the wires of a section of `shape` by the plane (normal `plane`, at `offset`), using coordinate xi horizontally and yi vertically."""
    style = dict({"color": "black", "lw": 0.9}, **style)
    for wire in shape.slice(plane, offset):
        if wire.Length < 1e-6:                              # a degenerate wire would crash discretize()
            continue
        pts = wire.discretize(240)
        ax.plot([(p.x, p.y, p.z)[xi] for p in pts], [(p.x, p.y, p.z)[yi] for p in pts], **style)


def base_levels(path, p, lay, printed):
    """Plan sections of the base: at half the depth of the coin recess (the outline of the spacers and the coins) and in the lower part (the same outline, and the four lugs of the screws)."""
    plt = _plt()
    t = lay.base_thickness
    z_ped = -p.base.coin_depth / 2.0
    z_plat = (p.base.plateau_top_z - t) / 2.0
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, title, z in zip(axes, ("Upper part: section at Z = %.2f mm" % z_ped, "Lower part, with the lugs: section at Z = %.2f mm" % z_plat), (z_ped, z_plat)):
        _outline(ax, printed["Base"], V(0, 0, 1), z, 0, 1)
        for sy in (+1, -1):
            c = plt.Circle((lay.slot_x, sy * lay.coin_offset_y), lay.coin_diameter / 2.0, fill=False, ls="--", lw=0.6, color="#b35c00")
            ax.add_patch(c)
        ax.axvline(lay.slot_x, color="#999999", lw=0.5, ls=":")
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Y (mm)")
        ax.grid(True, lw=0.25, color="#cccccc")
    fig.suptitle("Base: one outline, plus the lugs of the screws at the lowest level (variant %s, thickness %g mm; dashed: the coin recesses; dotted: the slot)" % (lay.variant, t), fontsize=9)
    fig.tight_layout()
    _save(fig, path)


def slot_section(path, p, lay, printed, bought):
    """Section by the plane of the slot (X = slot_x), seen from +X: the levels of the base, the coins, the blade."""
    plt = _plt()
    t = lay.base_thickness
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    _outline(ax, printed["Base"], V(1, 0, 0), lay.slot_x, 1, 2)
    for name, colour in (("Coin_1", "#b35c00"), ("Coin_2", "#b35c00"), ("Blade", "#7a5a00"), ("Strip", "#0b7a5a")):
        _outline(ax, bought[name], V(1, 0, 0), lay.slot_x, 1, 2, color=colour, lw=1.1)
    ys = (-lay.coin_diameter - 2.0, lay.coin_diameter + 2.0)
    for z, label in ((0.0, "Z = 0: bottom of the strip, faces of the coins"), (p.base.plateau_top_z, "Z = %g: top of the lugs" % p.base.plateau_top_z), (-t, "Z = %g: underside" % -t),
                     (lay.spacer_height, "Z = %g: the blade seat (strip width %g mm)" % (lay.spacer_height, lay.strip_width))):
        ax.axhline(z, color="#999999", lw=0.5, ls=":")
        ax.text(ys[1] + 6.0, z, label, va="center", ha="right", fontsize=7.5, bbox={"fc": "white", "ec": "none", "pad": 0.5})
    ax.annotate("", xy=(-p.blade.edge_y - p.blade.width - 3.0, lay.spacer_height), xytext=(-p.blade.edge_y - p.blade.width - 3.0, 0.0), arrowprops={"arrowstyle": "<->", "lw": 0.7})
    ax.text(-p.blade.edge_y - p.blade.width - 3.6, lay.spacer_height / 2.0, "strip\nwidth", ha="right", va="center", fontsize=7.5)
    ax.set_xlim(ys[0] - 14, ys[1] + 64)
    ax.set_aspect("equal")
    ax.invert_xaxis()
    ax.set_xlabel("Y (mm), seen from +X: -Y is on the right")
    ax.set_ylabel("Z (mm)")
    ax.set_title("Section by the slot (X = %g mm): base levels, coins (orange), blade (brown), strip (green)" % lay.slot_x, fontsize=9)
    ax.grid(True, lw=0.25, color="#cccccc")
    fig.tight_layout()
    _save(fig, path)


def coin_retention(path, p, lay, printed):
    from parts import base as base_part
    """The recess of each coin: where the base supports it (green: a wall of at least coin_support_wall) and where it does not (red), the four quadrants,
    and what the support holds of the diameter along +Y and -Y."""
    plt = _plt()
    from matplotlib.patches import Arc
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.0))
    r = lay.coin_diameter / 2.0
    rules_base = base_part.build(p, lay, with_text=False, with_coin_label=False, with_lugs=False)     # the walls round the coins do not depend on the lugs: far fewer faces to probe
    for ax, sy in zip(axes, (+1, -1)):
        flags = measure.coin_support(rules_base, p, lay, sy)
        s = measure.summary(flags, p, lay)
        step = 360.0 / len(flags)
        k = 0
        while k < len(flags):                                  # draw each run of the same state as one arc
            e = k
            while e + 1 < len(flags) and flags[e + 1] == flags[k]:
                e += 1
            ax.add_patch(Arc((0, 0), 2 * r, 2 * r, theta1=k * step, theta2=(e + 1) * step, color="#1a7f37" if flags[k] else "#c62828", lw=3.5))
            k = e + 1
        ax.plot([-r - 3, r + 3], [0, 0], color="#999999", lw=0.5, ls=":")
        ax.plot([0, 0], [-r - 3, r + 3], color="#999999", lw=0.5, ls=":")
        for label, (x, y) in zip(("Q1", "Q2", "Q3", "Q4"), ((0.55 * r, 0.55 * r), (-0.55 * r, 0.55 * r), (-0.55 * r, -0.55 * r), (0.55 * r, -0.55 * r))):
            q = s["quadrants"][int(label[1]) - 1]
            ax.text(x, y, "%s\n%.1f deg" % (label, q), ha="center", va="center", fontsize=8, color="#1a7f37" if q >= p.checks.coin_min_quadrant else "#c62828")
        ax.set_xlim(-r - 4, r + 4)
        ax.set_ylim(-r - 4, r + 4)
        ax.set_aspect("equal")
        ax.set_title("Coin at Y = %+.2f mm" % (sy * lay.coin_offset_y), fontsize=9)
        ax.text(0, -r - 3.2, "held along +Y over %.0f %% of the diameter, along -Y over %.0f %%\nlargest free arc %.1f deg" % (
            100 * s["push_plus_y"], 100 * s["push_minus_y"], s["largest_gap"]), ha="center", va="top", fontsize=7.5)
        ax.axis("off")
    fig.suptitle("How the coins are held (green: wall of at least %g mm; red: none)\nEach quadrant needs %g deg; along +Y and -Y, %g %% of the diameter must be held" % (
        p.checks.coin_support_wall, p.checks.coin_min_quadrant, 100 * p.checks.coin_min_projection), fontsize=8.5)
    fig.tight_layout(rect=(0, 0.02, 1, 0.9))
    _save(fig, path)


def marks(path, p, lay, printed):
    """The engraved texts, read on sections just inside the front faces (Y = -radius): the width on the spacers, L and R on the tops."""
    plt = _plt()
    r = lay.radius
    fig, axes = plt.subplots(2, 2, figsize=(9, 5.6))
    for ax, name in zip(axes.flat, ("Spacer_C", "Spacer_O", "Top_C", "Top_O")):
        _outline(ax, printed[name], V(0, 1, 0), -r + 0.4, 0, 2)
        ax.set_aspect("equal")
        ax.set_title("%s seen from -Y (right = +X)" % name, fontsize=8.5)
        ax.grid(True, lw=0.25, color="#cccccc")
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Z (mm)")
    fig.suptitle("Engraved texts, %g mm deep: width %g mm on the spacers, L and R on the tops" % (p.details.text.depth, lay.strip_width), fontsize=9)
    fig.tight_layout()
    _save(fig, path)


def base_marks(path, p, lay, printed):
    """The maker text on the outer arcs of the base, seen from outside (the letters as the cutters make them), and the label of the coin in each recess (a plan
    section just under the floor of the recess)."""
    plt = _plt()
    from parts import base as base_part
    fig = plt.figure(figsize=(11, 6.2))
    t = lay.base_thickness
    z_low, z_high = base_part.mark_band(p, lay)
    layout, mark_size = base_part.mark_layout(p, lay, printed["Base"])
    for k, side in enumerate(("-Y", "+Y")):
        ax = fig.add_subplot(2, 2, k + 1)
        strings = [s for s, sd, _ in layout if sd == side]
        solids = [q for s, sd, qs in layout if sd == side for q in qs]
        string = " / ".join(strings)
        sign = +1.0 if side == "+Y" else -1.0
        for solid in solids:
            axis = next(e for e in solid.Edges if abs(e.Length - (p.details.text.depth + 2.0)) < 1e-3)    # the edge along the extrusion: the axis of the cutter
            n = axis.Vertexes[1].Point - axis.Vertexes[0].Point
            n.normalize()
            n = n if sign * n.y > 0 else n * -1.0
            flats = [f for f in solid.Faces if abs(f.normalAt(0, 0).dot(n)) > 0.999]
            outer = max(f.CenterOfMass.dot(n) for f in flats)
            for cap in (f for f in flats if f.CenterOfMass.dot(n) > outer - 0.01):  # every piece of the outer flat (the dot of an i, the two lumps of a colon)
                for edge in cap.Edges:
                    if edge.Length < 1e-6:
                        continue
                    pts = edge.discretize(Number=16)
                    ax.plot([q.x for q in pts], [q.z for q in pts], color="black", lw=0.7)
        ax.axhline(0.0, color="#999999", lw=0.6)
        ax.axhline(-t, color="#999999", lw=0.6)
        ax.axhspan(z_low, z_high, color="#dfe8f3", alpha=0.5)
        ax.set_xlim(-8.0, lay.axis_distance + 8.0)
        ax.set_ylim(-t - 0.5, 0.8)
        ax.set_aspect("equal")
        ax.set_title("%s of the base, seen from %s: '%s' (blue: the band where the text may stand)" % ("Front" if side == "-Y" else "Back", side, string), fontsize=8)
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Z (mm)")
        if side == "+Y":
            ax.invert_xaxis()                                                      # seen from the back, +X is on the left
    ax = fig.add_subplot(2, 1, 2)
    _outline(ax, printed["Base"], V(0, 0, 1), -p.base.coin_depth - p.details.text.depth / 2.0, 0, 1)
    ax.set_xlim(lay.slot_x - 16.0, lay.slot_x + 16.0)
    ax.set_ylim(-lay.coin_offset_y - 13.0, lay.coin_offset_y + 13.0)
    ax.set_aspect("equal")
    ax.set_title("Floor of the recesses, section at Z = %.1f: the label '%s' of the coin" % (-p.base.coin_depth - p.details.text.depth / 2.0, lay.coin_label), fontsize=8)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    fig.suptitle("Maker text on the base and label of the coin", fontsize=9)
    fig.tight_layout()
    _save(fig, path)


def riser_view(path, p, lay, printed):
    """The riser under the base: a plan section (its outline is the base's, with the four passages of the screws) and a section through the screws of one side
    (the lug of the base with its countersink, the riser below it)."""
    plt = _plt()
    from parts import base as base_part
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1.35, 1.0]})
    t = lay.base_thickness
    h = printed["Riser"].BoundBox.ZLength
    ax = axes[0]
    _outline(ax, printed["Riser"], V(0, 0, 1), -t - h / 2.0, 0, 1, color="black", lw=1.1)
    _outline(ax, printed["Base"], V(0, 0, 1), -t + 0.05, 0, 1, color="#2b6cb0", lw=0.6, ls="--")
    ax.set_aspect("equal")
    ax.set_title("Riser, plan section (blue dashed: the base just above its underside; the pockets of the nuts are closed by the riser)", fontsize=8)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.grid(True, lw=0.25, color="#cccccc")
    ax = axes[1]
    ex, ey = base_part.ear_centres(p, lay)[0]
    _outline(ax, printed["Base"], V(0, 1, 0), ey, 0, 2, color="#2b6cb0", lw=1.0)
    _outline(ax, printed["Riser"], V(0, 1, 0), ey, 0, 2, color="black", lw=1.1)
    ax.set_xlim(ex - 14.0, ex + 14.0)
    ax.set_aspect("equal")
    ax.set_title("Section through the two screws of one side (Y = %.1f): lug of the base (blue), riser (black)" % ey, fontsize=8)
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Z (mm)")
    ax.grid(True, lw=0.25, color="#cccccc")
    fig.tight_layout()
    _save(fig, path)


def top_guide(path, p, lay, printed):
    """Plan section of Top_C half way up, where its straight face ends: the face, the curve that takes it back to the circle, and the wall of a bottle
    of each end of the range (the wall passes through the slot at X = slot_x, centre at slot_x - radius of the bottle)."""
    plt = _plt()
    fig, ax = plt.subplots(figsize=(5.6, 6.4))
    z = lay.top_z0 + lay.top_height / 2.0
    _outline(ax, printed["Top_C"], V(0, 0, 1), z, 0, 1, color="black", lw=1.2)
    for diameter, colour in zip(p.checks.bottle_diameters, ("#c62828", "#2b6cb0", "#1a7f37")):
        rb = diameter / 2.0
        ys = [-18.0 + 0.2 * i for i in range(0, 100)]
        ax.plot([lay.slot_x - rb + (rb * rb - y * y) ** 0.5 for y in ys], ys, color=colour, lw=1.0, label="wall of a %g mm bottle" % diameter)
    ax.axvline(lay.slot_x, color="#999999", lw=0.5, ls=":")
    ax.axhline(-p.details.top.straight_len, color="#999999", lw=0.5, ls="--")
    ax.set_xlim(lay.rollers["C"][0] + 8.0, lay.slot_x + 2.0)
    ax.set_ylim(-16.0, 2.0)
    ax.set_aspect("equal")
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Y (mm)")
    ax.grid(True, lw=0.25, color="#cccccc")
    ax.legend(fontsize=7.5, loc="lower left")
    ax.set_title("Top_C, end of the guide (section at Z = %.1f)\nstraight over %g mm (dashed), then a curve tangent to the circle at Y = -%g" % (z, p.details.top.straight_len, p.details.top.blend_end_y), fontsize=8)
    fig.tight_layout()
    _save(fig, path)


def face_marks(path, p, lay, printed):
    """The arrow and the letter on the upper face of the tops (plan sections just under it) and the letter and the width on the outer flank of the spacers (sections just inside it)."""
    plt = _plt()
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 8.0))
    z = lay.top_z0 + lay.top_height - p.details.text.depth / 2.0
    for ax, name in zip(axes[0], ("Top_C", "Top_O")):
        _outline(ax, printed[name], V(0, 0, 1), z, 0, 1)
        ax.axvline(lay.slot_x, color="#999999", lw=0.5, ls=":")
        ax.set_aspect("equal")
        ax.set_title("%s, upper face (section at Z = %.1f)" % (name, z), fontsize=8.5)
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Y (mm)")
        ax.grid(True, lw=0.25, color="#cccccc")
    for ax, name in zip(axes[1], ("Spacer_C", "Spacer_O")):
        cx, toward = lay.rollers[name[-1]]
        from parts import spacer as spacer_part
        engraved = spacer_part.build(p, lay, name[-1], with_outer_label=False).cut(printed[name])     # what the outer engraving removes, seen from the side
        for edge in engraved.Edges:
            if edge.Length < 1e-6:
                continue
            pts = edge.discretize(Number=24)
            ax.plot([q.y for q in pts], [q.z for q in pts], color="black", lw=0.8)
        ax.set_xlim(-12.0, 12.0) if toward > 0 else ax.set_xlim(-12.0, 12.0)
        ax.set_ylim(-0.3, lay.spacer_height + lay.recess + 0.3)
        ax.set_aspect("equal")
        ax.set_title("%s, what is engraved on the outer flank, seen from %s (%g mm)" % (name, "-X" if toward > 0 else "+X", lay.strip_width), fontsize=8.5)
        ax.set_xlabel("Y (mm)")
        ax.set_ylabel("Z (mm)")
        ax.grid(True, lw=0.25, color="#cccccc")
        if toward > 0:
            ax.invert_xaxis()                         # seen from -X, +Y is on the left
        ax.axhline(0.0, color="#999999", lw=0.5)
        ax.axhline(lay.spacer_height + lay.recess, color="#999999", lw=0.5)
    fig.suptitle("Arrow (%g deg, head towards -Y) and letter on the tops; the letter and the width on the outer flank of the spacers" % p.details.top.arrow_angle, fontsize=9)
    fig.tight_layout()
    _save(fig, path)


def strip_plan(path, p, lay, printed, bought):
    """Plan sections of the bottle and the strip at two heights: the lower end of the wall is a helix of the pitch of the cut, so low in the cut
    the wall is there only just before the blade, high in the cut it is nearly all round; the strip goes on straight through the slot."""
    plt = _plt()
    h = lay.spacer_height
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6))
    for ax, frac in zip(axes, (0.25, 0.75)):
        z = frac * h
        for name in ("Spacer_C", "Spacer_O"):
            _outline(ax, printed[name], V(0, 0, 1), z, 0, 1, color="black", lw=0.9)
        _outline(ax, bought["Strip"], V(0, 0, 1), z, 0, 1, color="#0b7a5a", lw=1.4)
        if "BottleWall" in bought:
            _outline(ax, bought["BottleWall"], V(0, 0, 1), z, 0, 1, color="#2b6cb0", lw=1.0)
        ax.axvline(lay.slot_x, color="#999999", lw=0.5, ls=":")
        ax.axhline(-p.blade.edge_y, color="#7a5a00", lw=0.6, ls="--")
        ax.set_aspect("equal")
        ax.set_title("Section at Z = %.1f mm (%d %% of the cut height)" % (z, round(100 * frac)), fontsize=9)
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Y (mm)")
        ax.grid(True, lw=0.25, color="#cccccc")
    fig.suptitle("The bottle wall (blue) ends in a helix of pitch %g mm; the strip (green) leaves straight through the slot (dotted); dashed: the edge of the blade" % h, fontsize=8.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    _save(fig, path)


def spacer_ramp(path, p, lay, printed, bought):
    """Profile of Spacer_C beyond the cut, outside the footprint of the top (X = 16 mm) and under the top (X = 4.5 mm), against the lower edge of the bottle
    for the ends of the range (read on sections of the wall solid, not computed): the surface stays under every edge, by the margin."""
    from assembly import bottle_wall
    plt = _plt()
    fig, ax = plt.subplots(figsize=(10, 4.2))
    cx = lay.rollers["C"][0]
    _outline(ax, printed["Spacer_C"], V(1, 0, 0), cx + 16.0, 1, 2, color="black", lw=1.3)
    _outline(ax, printed["Spacer_C"], V(1, 0, 0), cx + 4.5, 1, 2, color="#888888", lw=0.9, ls="--")
    _outline(ax, bought["Blade"], V(1, 0, 0), cx + 16.0, 1, 2, color="#7a5a00", lw=1.0)
    for diameter, colour in zip(p.checks.bottle_diameters, ("#c62828", "#2b6cb0", "#1a7f37")):
        wall = bottle_wall(p, lay, diameter)
        ys, zs = [], []
        y = -p.blade.edge_y - 0.5
        while y > -lay.radius - 8.0:
            lows = [w.BoundBox.ZMin for w in wall.slice(V(0, 1, 0), y) if w.BoundBox.XMin > -20.0]
            if lows:
                ys.append(y)
                zs.append(min(lows))
            y -= 0.5
        ax.plot(ys, zs, color=colour, lw=1.4, label="lower edge of a %g mm bottle" % diameter)
    ax.axvline(-(p.blade.edge_y + p.blade.width), color="#999999", lw=0.5, ls=":")
    ax.axvline(-p.blade.edge_y, color="#999999", lw=0.5, ls=":")
    ax.set_xlim(-p.blade.edge_y + 4.0, -lay.radius - 8.0)
    ax.set_ylim(lay.spacer_height - 1.4, lay.spacer_height + 0.9)
    ax.set_xlabel("Y (mm), -Y to the right")
    ax.set_ylabel("Z (mm)")
    ax.grid(True, lw=0.25, color="#cccccc")
    ax.legend(fontsize=7.5, loc="lower left")
    ax.set_title("Spacer beyond the blade: outside the top at X = 16 (solid), under the top at X = 4.5 (dashed: no ramp, the rear lip of the blade pocket); blade (brown); dotted: the blade's edges", fontsize=8.5)
    fig.tight_layout()
    _save(fig, path)


def write_all(out_dir, result):
    p, lay, printed, bought = result["p"], result["lay"], result["printed"], result["bought"]
    from parts import base as base_part
    printed = dict(printed)                    # the figures draw the base without its maker text: sections and probes of the thousands of faces of the letters take minutes
    printed["Base"] = base_part.build(p, lay, with_text=False)
    paths = {
        "base_levels.svg": lambda path: base_levels(path, p, lay, printed),
        "slot_section.svg": lambda path: slot_section(path, p, lay, printed, bought),
        "coin_retention.svg": lambda path: coin_retention(path, p, lay, printed),
        "marks.svg": lambda path: marks(path, p, lay, printed),
        "strip_plan.svg": lambda path: strip_plan(path, p, lay, printed, bought),
        "spacer_ramp.svg": lambda path: spacer_ramp(path, p, lay, printed, bought),
        "top_guide.svg": lambda path: top_guide(path, p, lay, printed),
        "base_marks.svg": lambda path: base_marks(path, p, lay, printed),
        "face_marks.svg": lambda path: face_marks(path, p, lay, printed),
    }
    if "Riser" in printed:
        paths["riser.svg"] = lambda path: riser_view(path, p, lay, printed)
    for name, draw in paths.items():
        draw(os.path.join(out_dir, name))
    return sorted(paths)
