# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Base. One outline from the underside (Z = -thickness) to Z = 0: the outline of the spacers, with the square on BOTH Y sides so that the base can be
turned, and the two 5-cent coins with a low ring round them: the plastic of the bottle and of the strip slides on the coins, never on the base
(DET-Base-0007). The lower part is only the continuation of the upper one (stated 2026-11-01). The one thing that goes beyond it are four lugs
at the lowest level (top at Z = plateau_top_z, -5 mm), each carrying one countersunk screw for the support (DET-Base-0003). Underside at Z = -thickness
(DN-001)."""
import math

import Part

from cadlib import hardware, pathplan, text
from cadlib.params import ParameterError
from cadlib.geometry import GeometryError, V, cut_all, cut_many, fuse_all, moved, require_solid
from parts.roller import roller_solid
import measure
import plan


def ear_centres(p, lay):
    """Centres of the four ears (the numbers are planned by model/plan.py)."""
    d = p.details.base
    return plan.ear_centres(list(lay.rollers.values()), lay.radius + d.pedestal_margin + d.ear_reach, d.ear_angle)


def _lug(p, lay, axis_x, centre, z0, height):
    """An ear and its neck: the disc of the ear and a band of its width from the ear to the inside of the roller outline, so that it is one with the base."""
    d = p.details.base
    pts = [V(x, y, z0) for x, y in plan.lug_band(axis_x, centre, lay.radius + d.pedestal_margin, d.ear_radius)]
    band = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, height))
    return [band, Part.makeCylinder(d.ear_radius, height, V(centre[0], centre[1], z0))]


def ear_hole_diameter(p):
    """The passage of the thread of a fixing screw through an ear (and through the riser): the thread plus the tolerance of a screw."""
    return _countersink(p)[0]


def cone_top_diameter(p):
    """The diameter of the countersink of an ear at its top: the head as measured plus the tolerance (the printed cone is smaller than the drawn one)."""
    return _countersink(p)[1]


def countersink_depth(p):
    """Depth of the cone of a countersunk head, at the angle of the head."""
    return _countersink(p)[2]


def _countersink(p):
    hw = p.hardware
    try:
        return plan.countersink(hw.m4_shank, hw.m4_hole_clearance, hw.m4_head, hw.m4_head_clearance, hw.m4_head_angle)
    except ValueError as exc:
        raise ParameterError("hardware.m4_*: %s" % exc)


def axis_hole_centres(p, lay):
    """Where the axes (rod and bolt) go through the base."""
    return plan.axis_holes(list(lay.rollers.values()))


def pin_hole_centres(p, lay):
    """Where the locking pins go through the base."""
    return plan.pin_holes(list(lay.rollers.values()), p.rollers.pin_offset_y, p.details.base.pin_holes_both_sides)


def junction_points(p, lay, cx, centre):
    """The two points where the sides of the band of a lug meet the circle of the outline of its roller (the vertical edges that need a fillet)."""
    d = p.details.base
    return plan.junction_points(cx, centre, lay.radius + d.pedestal_margin, d.ear_radius)


def round_lugs(p, lay, body):
    """Tangent fillets on the lugs: the vertical edges where a lug meets the outline (axis Z), the horizontal edge along the outline above the lug and
    the horizontal edges of the top of the lug (axes in the XY plane). Edges are picked by position, not by index."""
    d = p.details.base
    r = d.ear_fillet
    if r < 0:
        raise ParameterError("details.base.ear_fillet must be >= 0")
    if r == 0:
        return body
    top = p.base.plateau_top_z
    points = []
    for (cx, _), centres in zip(lay.rollers.values(), (ear_centres(p, lay)[:2], ear_centres(p, lay)[2:])):
        for centre in centres:
            points.extend(junction_points(p, lay, cx, centre))
    def near(v):
        return any(math.hypot(v.x - x, v.y - y) < 0.05 for x, y in points)
    chosen = []
    for e in body.Edges:
        vs = [v.Point for v in e.Vertexes]
        if len(vs) == 2 and all(abs(v.z - top) < 1e-6 for v in vs) or (len(vs) == 1 and abs(vs[0].z - top) < 1e-6 and e.isClosed()):
            chosen.append(e)                                           # the top outline of a lug, and the arc along the outline above it
        elif len(vs) == 2 and abs(vs[0].x - vs[1].x) < 1e-6 and abs(vs[0].y - vs[1].y) < 1e-6 and near(vs[0]) and abs(abs(vs[0].z - vs[1].z) - (top + lay.base_thickness)) < 1e-6:
            chosen.append(e)                                           # a vertical edge where a lug meets the outline
    if not chosen:
        raise GeometryError("Base: no edge found for the fillets of the ears")
    try:
        return body.makeFillet(r, chosen)
    except Exception as exc:
        raise GeometryError("Base: the fillets of the ears (radius %g) could not be made: %s" % (r, exc))


def mark_band(p, lay):
    """(z_low, z_high) of the band of the flank where the maker text stands (planned by model/plan.py)."""
    d = p.details.base
    return plan.mark_band(lay.base_thickness, d.mark_margin, p.base.coin_depth, d.coin_ring_height_ratio, lay.coin_thickness)


def side_path(p, lay, shape, side):
    """The outline of the flank on `side` ("-Y" the front, where the strip leaves, or "+Y" the back), as the points of a section of `shape` at mid height of the
    band, between the two ends of the text (`mark_overhang` beyond each axis), in READING order seen from outside: left to right from the front (X increasing),
    right to left from the back (X decreasing)."""
    d = p.details.base
    z_low, z_high = mark_band(p, lay)
    wires = [w for w in shape.slice(V(0, 0, 1), (z_low + z_high) / 2.0) if w.Length > 1.0]
    wire = max(wires, key=lambda w: w.Length)
    points = wire.discretize(Number=max(200, int(wire.Length / 0.1)))
    x0, x1 = lay.rollers["C"][0] - d.mark_overhang, lay.rollers["O"][0] + d.mark_overhang
    try:
        return pathplan.side_run([(q.x, q.y) for q in points], side, x0, x1, 8.0)                  # the flank, not the notch of the slot (|Y| < 8)
    except ValueError as exc:
        raise GeometryError("Base: %s" % exc)


def mark_layout(p, lay, shape):
    """The maker text as ([(string, side, solids)], size). Each flank is cut at its corners (the flat of the squares, the arc of the recess of the coin, the other
    flat) and carries one piece of the text per stretch: `mark_front` on the front (-Y, where the strip leaves), `mark_back` on the back (+Y). The size is
    `mark_size`, or the largest below it at which every piece fits its stretch (the shortest stretch limits it)."""
    d = p.details.base
    z_low, z_high = mark_band(p, lay)
    zc = (z_low + z_high) / 2.0
    depth = p.details.text.positive("depth").depth
    sides = (("-Y", list(d.mark_front)), ("+Y", list(d.mark_back)))
    paths = {side: side_path(p, lay, shape, side) for side, _ in sides}
    size = d.positive("mark_size").mark_size
    last = None
    while size >= d.positive("mark_size_min").mark_size_min - 1e-9:
        try:
            pieces = []
            for side, strings in sides:
                for string, solids in zip(strings, text.segment_cutters(strings, d.mark_font, size, depth, paths[side], zc, max_height=z_high - z_low)):
                    pieces.append((string, side, solids))
            return pieces, size
        except GeometryError as exc:
            last = exc
            size = round(size - 0.1, 6)
    raise GeometryError("the maker text does not fit its stretches of wall even at size %g (details.base.mark_size_min): %s" % (d.mark_size_min, last))


def mark_cutters(p, lay, shape):
    """Solids to subtract so that the maker text is engraved on the sides of the base; `shape` is the base (or its body) whose outline the text follows."""
    pieces, _ = mark_layout(p, lay, shape)
    return [solid for _, _, solids in pieces for solid in solids]


def build(p, lay, with_text=None, with_coin_label=None, with_lugs=True):
    """The base. The low ring round the coins is always there ("force") or only when the rules R1 and R2 on how a coin is held fail without it
    ("auto"): see measure.rules and DET-Base-0008."""
    mode = p.details.base.one_of("coin_ring", ("force", "auto"))
    if mode == "force":
        return _make(p, lay, True, with_text, with_coin_label, with_lugs)
    bare = _make(p, lay, False, with_text, with_coin_label, with_lugs)
    return bare if measure.rules(bare, p, lay)[0] else _make(p, lay, True, with_text, with_coin_label, with_lugs)


def _make(p, lay, ring, with_text=None, with_coin_label=None, with_lugs=True):
    b, hw, d = p.base, p.hardware, p.details.base
    d.positive("ear_radius", "ear_reach")
    if d.coin_wall < 0 or b.coin_gap < 0:
        raise ParameterError("details.base.coin_wall and base.coin_gap must be >= 0")
    b.positive("coin_depth", "nut_pocket_depth", "pin_hole_depth")
    t = lay.base_thickness
    top = b.plateau_top_z
    if not -t < top < 0:
        raise ParameterError("base.plateau_top_z (%g) must be between -thickness (%g) and 0" % (top, -t))
    if d.pedestal_margin < 0 or 2 * d.pedestal_margin >= lay.slot_width:
        raise ParameterError("details.base.pedestal_margin (%g) must be >= 0 and less than half the slot (%g)" % (d.pedestal_margin, lay.slot_width / 2.0))

    # the body, from the underside to Z = 0: the outline of the spacers, square on both Y sides, and a disc round each coin
    solids = [roller_solid(cx, lay.radius + d.pedestal_margin, -t, t, toward, squares_both=True) for cx, toward in lay.rollers.values()]
    for sy in (+1, -1):
        solids.append(Part.makeCylinder(lay.coin_diameter / 2.0 + d.coin_wall, t, V(lay.slot_x, sy * lay.coin_offset_y, -t)))
    if b.coin_gap <= 0:                                  # two tangent discs touch along a line: join their floors with a small block (below Z = -coin_depth)
        solids.append(Part.makeBox(lay.slot_width + 1.0, 1.0, t - b.coin_depth, V(lay.slot_x - lay.slot_width / 2.0 - 0.5, -0.5, -t)))
    if ring:                                             # a low ring all round each coin: it holds the coin on the lower part of its height, and the plastic does not touch it
        ring_top = -b.coin_depth + d.positive("coin_ring_height_ratio").coin_ring_height_ratio * lay.coin_thickness
        for sy in (+1, -1):
            solids.append(Part.makeCylinder(lay.coin_diameter / 2.0 + d.positive("coin_ring_width").coin_ring_width, ring_top + t, V(lay.slot_x, sy * lay.coin_offset_y, -t)))
    # the lugs of the fixing screws, at the lowest level
    if with_lugs:
        for (cx, _), centres in zip(lay.rollers.values(), (ear_centres(p, lay)[:2], ear_centres(p, lay)[2:])):
            for centre in centres:
                solids.extend(_lug(p, lay, cx, centre, -t, top + t))
    body = fuse_all(solids, "Base body")
    if with_lugs:
        body = round_lugs(p, lay, body)

    tools = []
    pin_ys = [p.rollers.pin_offset_y, -p.rollers.pin_offset_y] if d.pin_holes_both_sides else [p.rollers.pin_offset_y]
    pin_bottom = -(t + 1.0) if d.pin_holes_through else -b.pin_hole_depth      # through: start 1 mm below the underside
    pin_bottom_len = -pin_bottom + 1.0                                         # up to 1 mm above the pedestal
    # two coins, centred on the slot, one each side of the line of the axes
    for sy in (+1, -1):
        coin = Part.makeCylinder(lay.coin_diameter / 2.0, b.coin_depth + 1.0, V(lay.slot_x, sy * lay.coin_offset_y, -b.coin_depth))
        tools.append(coin)
    # axis holes: nut or bolt-head pocket underneath, shank through
    for cx, _ in lay.rollers.values():
        tools.append(moved(hardware.hex_bolt_hole(hw.m6_diameter, hw.m6_hole_clearance, hw.m6_hex_key, hw.m6_hex_tolerance, b.nut_pocket_depth, t + 1.0), cx, 0, -t))
        for y in pin_ys:
            tools.append(moved(hardware.round_hole(hw.m6_diameter, pin_bottom_len, hw.m6_hole_clearance), cx, y, pin_bottom))
    # countersunk screws in the ears
    for ex, ey in (ear_centres(p, lay) if with_lugs else []):
        tools.append(moved(hardware.countersunk_hole(ear_hole_diameter(p), cone_top_diameter(p), countersink_depth(p), top + t), ex, ey, top))
    letters = []                                         # the letters are cut in one go afterwards, they do not overlap each other
    if d.mark_enabled if with_text is None else with_text:
        letters.extend(mark_cutters(p, lay, body))
    if d.coin_label_enabled if with_coin_label is None else with_coin_label:
        # the label of the coin at the centre of each recess, on its floor, reading from above (up = +Y)
        margin = d.positive("coin_label_margin").coin_label_margin
        room = lay.coin_diameter - 2 * margin
        for sy in (+1, -1):
            letters.append(text.plane_cutter(lay.coin_label, p.details.text.font, d.positive("coin_label_size").coin_label_size, p.details.text.positive("depth").depth,
                                           origin=(lay.slot_x, sy * lay.coin_offset_y, -b.coin_depth), right=(1.0, 0.0, 0.0), up=(0.0, 1.0, 0.0),
                                           max_width=room, max_height=room, fit_min_size=p.details.spacer.positive("label_size_min").label_size_min))
    result = cut_all(body, tools, "Base")
    if letters:
        result = cut_many(result, letters, "Base text")
    return require_solid(result, "Base")
