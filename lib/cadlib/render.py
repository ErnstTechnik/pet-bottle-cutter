# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Shaded pictures of shapes with matplotlib (shipped with FreeCAD): a quick way to look at the model without the interface.
Painter's-algorithm drawing: good for a check by eye, not a rendering of record."""
import os

import numpy as np


def render(path, items, elev, azim, size=(9.0, 6.0), dpi=110, tolerance=0.3):
    """items: list of (name, shape, (r, g, b), alpha). Writes a PNG."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, projection="3d")
    ax.set_proj_type("ortho")
    light = np.array([0.35, -0.5, 0.8])
    light /= np.linalg.norm(light)
    lo = np.array([1e9, 1e9, 1e9])
    hi = -lo
    for _name, shape, rgb, alpha in items:
        points, triangles = shape.tessellate(tolerance)
        if not triangles:
            continue
        v = np.array([[p.x, p.y, p.z] for p in points])
        t = np.array(triangles)
        polys = v[t]
        normals = np.cross(polys[:, 1] - polys[:, 0], polys[:, 2] - polys[:, 0])
        length = np.linalg.norm(normals, axis=1)
        length[length == 0] = 1.0
        normals = normals / length[:, None]
        shade = 0.45 + 0.55 * np.abs(normals @ light)
        colours = np.clip(np.array(rgb)[None, :] * shade[:, None], 0, 1)
        colours = np.hstack([colours, np.full((len(colours), 1), alpha)])
        collection = Poly3DCollection(polys, facecolors=colours, edgecolors="none", linewidths=0)
        ax.add_collection3d(collection)
        lo = np.minimum(lo, v.min(axis=0))
        hi = np.maximum(hi, v.max(axis=0))
    centre = (lo + hi) / 2.0
    half = (hi - lo).max() / 2.0
    ax.set_xlim(centre[0] - half, centre[0] + half)
    ax.set_ylim(centre[1] - half, centre[1] + half)
    ax.set_zlim(centre[2] - half, centre[2] + half)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=dpi, transparent=False, facecolor="white")
    plt.close(fig)
