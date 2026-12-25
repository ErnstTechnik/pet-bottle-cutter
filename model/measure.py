# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Measurements made on the shapes built, shared by the checks, the figures and the base itself (its "auto" ring) so that all say the same thing.

How a coin is held (REQ-BottleCutter-F-Material-0006). Round the recess of a coin, in the lower half of the coin's height, the base is a *support*
where it is a wall of at least `checks.coin_support_wall` mm (material at 0.1 mm, half way and at the full thickness outside the recess).
  R1  each quadrant of the recess (axes through the coin's centre, parallel to X and Y) has at least `checks.coin_min_quadrant` degrees of support;
  R2  for a push along +Y, and along -Y, the support of the half circle the coin is pushed against covers at least `checks.coin_min_projection` of the
      diameter, projected on X.
Angles are in degrees from the +X axis of the coin, counter-clockwise; quadrant 1 is 0..90, 2 is 90..180, 3 is 180..270, 4 is 270..360."""
import math

from cadlib.geometry import V

STEP = 0.5


def coin_support(base, p, lay, sy, step=STEP):
    """flags[k] is True if the direction k * step degrees has a support wall, for the coin at Y = sy * coin_offset_y."""
    r = lay.coin_diameter / 2.0
    wall = p.checks.coin_support_wall
    cy = sy * lay.coin_offset_y
    z = -0.75 * p.base.coin_depth                          # in the lower half of the coin's height, under the top of the low ring
    radii = (0.1, wall / 2.0, wall)
    return [all(base.isInside(V(lay.slot_x + (r + d) * math.cos(math.radians(k * step)), cy + (r + d) * math.sin(math.radians(k * step)), z), 1e-6, True)
                for d in radii) for k in range(int(360 / step))]


def summary(flags, p, lay, step=STEP):
    """Quadrants, total, largest free arc, and the projections (fraction of the diameter) for a push along +Y and along -Y."""
    n = len(flags)
    per = n // 4
    quadrants = [sum(step for k in range(i * per, (i + 1) * per) if flags[k]) for i in range(4)]
    best = cur = 0.0
    for f in flags + flags:
        if not f:
            cur += step
            best = min(max(best, cur), 360.0)
        else:
            cur = 0.0
    r = lay.coin_diameter / 2.0

    def projection(ks):
        total = 0.0
        for k in ks:
            if flags[k]:
                total += r * abs(math.cos(math.radians(k * step)) - math.cos(math.radians((k + 1) * step)))
        return total / (2.0 * r)
    return {"quadrants": quadrants, "total": sum(quadrants), "largest_gap": best,
            "push_plus_y": projection(range(0, n // 2)),          # pushed towards +Y: the support is in the upper half
            "push_minus_y": projection(range(n // 2, n))}


def rules(base, p, lay):
    """(ok, details): both coins against R1 and R2. details: for each coin its summary and the failing rules as text."""
    out, ok = [], True
    for sy in (+1, -1):
        s = summary(coin_support(base, p, lay, sy), p, lay)
        problems = []
        if min(s["quadrants"]) < p.checks.coin_min_quadrant:
            problems.append("a quadrant has %.1f degrees of support (< %g)" % (min(s["quadrants"]), p.checks.coin_min_quadrant))
        for name in ("push_plus_y", "push_minus_y"):
            if s[name] < p.checks.coin_min_projection:
                problems.append("%s: %.1f %% of the diameter held (< %g %%)" % (name.replace("push_plus_y", "push along +Y").replace("push_minus_y", "push along -Y"),
                                                                         100 * s[name], 100 * p.checks.coin_min_projection))
        ok = ok and not problems
        out.append((sy, s, problems))
    return ok, out
