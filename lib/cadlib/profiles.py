# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""2D profiles extruded to solids."""
import math

import FreeCAD
import Part

from cadlib.geometry import GeometryError, V


def spinner_solid(diameter, lobes, height):
    """A hand-wheel with `lobes` rounded lobes: alternating convex and concave arcs between tangent points, inscribed in `diameter`."""
    if lobes < 3:
        raise GeometryError("spinner_solid: at least 3 lobes, got %d" % lobes)
    segments = 2 * lobes
    r_outer = diameter / 2.0
    step = 2.0 * math.pi / segments
    half = step / 2.0
    d_center = r_outer / (1.0 + math.sin(half))
    r_circle = r_outer - d_center
    d_tangent = d_center * math.cos(half)
    edges = []
    p_start = V(d_tangent * math.cos(-half), d_tangent * math.sin(-half), 0)
    for i in range(segments):
        theta = i * step
        p_next = V(d_tangent * math.cos(theta + half), d_tangent * math.sin(theta + half), 0)
        radius = r_outer if i % 2 == 0 else d_center - r_circle
        apex = V(radius * math.cos(theta), radius * math.sin(theta), 0)
        try:
            edges.append(Part.Arc(p_start, apex, p_next).toShape())
        except Part.OCCError as exc:
            raise GeometryError("spinner_solid: arc %d of %d could not be built (%s)" % (i, segments, exc)) from None
        p_start = p_next
    wire = Part.Wire(edges)
    if not wire.isClosed():
        raise GeometryError("spinner_solid: the profile is not closed")
    return Part.Face(wire).extrude(V(0, 0, height))


def arc_arrow(cx, cy, radius, centre_angle, span, clockwise, width, head_length, head_width, z0, depth):
    """Solid of an arrow that follows the circle of the given radius round (cx, cy): a band of `width` over `span` degrees centred on `centre_angle`
    (degrees, 0 = +X, counter-clockwise seen from above), ending in a triangular head (`head_length` along the circle, `head_width` across it). It points
    clockwise or counter-clockwise. The solid goes from z0 up `depth` + 1 mm (to be subtracted from a face at z0 + depth)."""
    if not (width > 0 and head_length > 0 and head_width > width):
        raise GeometryError("arc_arrow: needs width > 0, head_length > 0 and head_width > width, got %g, %g, %g" % (width, head_length, head_width))
    head_angle = math.degrees(head_length / radius)
    if not head_angle < span < 270.0 or head_width / 2.0 >= radius:
        raise GeometryError("arc_arrow: the span (%g deg) must exceed the head (%g deg) and stay under 270, the head must fit in the radius %g" % (span, head_angle, radius))
    sign = -1.0 if clockwise else 1.0
    tail = centre_angle - sign * span / 2.0
    tip = centre_angle + sign * span / 2.0
    base = tip - sign * head_angle

    def pt(angle, r):
        a = math.radians(angle)
        return V(cx + r * math.cos(a), cy + r * math.sin(a), z0)

    r_out, r_in = radius + width / 2.0, radius - width / 2.0
    mid = (tail + base) / 2.0
    shaft = Part.Wire([Part.Arc(pt(tail, r_out), pt(mid, r_out), pt(base, r_out)).toShape(), Part.makeLine(pt(base, r_out), pt(base, r_in)),
                       Part.Arc(pt(base, r_in), pt(mid, r_in), pt(tail, r_in)).toShape(), Part.makeLine(pt(tail, r_in), pt(tail, r_out))])
    head = Part.makePolygon([pt(base, radius + head_width / 2.0), pt(tip, radius), pt(base, radius - head_width / 2.0), pt(base, radius + head_width / 2.0)])
    solids = [Part.Face(w).extrude(V(0, 0, depth + 1.0)) for w in (shaft, head)]
    return solids[0].fuse(solids[1])

