# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Outline shared by the base plateau, the spacers and the tops: three quarters of a circle and one quarter of a square.
The square quarter faces the other roller and the negative-Y side, so that the two flat faces make a slot with parallel walls
from the blade to the exit of the strip (DN-001)."""
import math

import Part

from cadlib.geometry import GeometryError, V, fuse_all


def _blended_face(cx, radius, z0, straight_len, toward, blend_end, tension):
    """The flat face of length straight_len (from the point of the circle at Y = 0), then a cubic Bezier tangent to the face at its end and tangent to the
    circle at Y = -blend_end; closed by a chord inside the disc. The curve stays outside the circle (checked), so that it only adds material."""
    if not straight_len < blend_end < radius:
        raise GeometryError("roller_solid: blend_end must be between straight_len (%g) and the radius (%g), got %g" % (straight_len, radius, blend_end))
    angle = math.asin(blend_end / radius)
    p2 = (radius * math.cos(angle), -radius * math.sin(angle))
    tangent = (-math.sin(angle), -math.cos(angle))               # direction of the circle at p2, going down (Y decreasing)
    chord = math.hypot(p2[0] - radius, p2[1] + straight_len)
    q1 = (radius, -straight_len - tension * chord / 3.0)           # tension < 1: the curve leaves the face sooner, so it bulges less towards the bottle
    q2 = (p2[0] - tangent[0] * chord / 3.0, p2[1] - tangent[1] * chord / 3.0)
    def pt(x, y):
        return V(cx + toward * x, y, z0)
    curve = Part.BezierCurve()
    curve.setPoles([pt(radius, -straight_len), pt(*q1), pt(*q2), pt(*p2)])
    for i in range(21):
        x, y = curve.value(i / 20.0).x - cx, curve.value(i / 20.0).y
        if math.hypot(x, y) < radius - 1e-6:
            raise GeometryError("roller_solid: the blend curve goes inside the circle at Y = %.2f (blend_end %g)" % (y, blend_end))
    wire = Part.Wire([Part.makeLine(pt(radius, 0.0), pt(radius, -straight_len)), curve.toShape(), Part.makeLine(pt(*p2), pt(radius, 0.0))])
    return Part.Face(wire)


def roller_solid(cx, radius, z0, height, toward, straight_len=None, squares_both=False, blend_end=0.0, blend_tension=0.5):
    """Disc of the given radius centred on X = cx, plus the square quarter on the side `toward` (+1: +X, -1: -X), towards -Y.
    With straight_len, the quarter is cut back to a triangle: the flat face is straight over straight_len, then joins the circle.
    With blend_end (> straight_len, < radius), the end of the straight face does not stop abruptly: a smooth curve (cubic Bezier, tangent to the face and
    tangent to the circle) takes it back to the circle at Y = -blend_end. 0 means no blend.
    With squares_both, the square is on both Y sides (half a square instead of a quarter): the outline of a base that can be turned, so that
    the square quarter of a spacer is supported whichever side the blade is on.
    """
    disc = Part.makeCylinder(radius, height, V(cx, 0, z0))
    if straight_len is None:
        x0 = cx if toward > 0 else cx - radius
        extra = Part.makeBox(radius, 2 * radius if squares_both else radius, height, V(x0, -radius, z0))
    else:
        if not 0 < straight_len < radius:
            raise GeometryError("roller_solid: straight_len must be between 0 and the radius %g, got %g" % (radius, straight_len))
        x_join = math.sqrt(radius * radius - straight_len * straight_len)
        pts = [V(cx + toward * radius, 0, z0), V(cx + toward * radius, -straight_len, z0), V(cx + toward * x_join, -straight_len, z0), V(cx + toward * radius, 0, z0)]
        if blend_end:
            extra = _blended_face(cx, radius, z0, straight_len, toward, blend_end, blend_tension).extrude(V(0, 0, height))
        else:
            extra = Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, height))
    return fuse_all([disc, extra], "roller outline")
