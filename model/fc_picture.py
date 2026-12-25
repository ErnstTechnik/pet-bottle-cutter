# Copyright (C) 2026 ErnstTechnik and the PET Bottle Cutter contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run by tools/render_picture.py in freecad.cmd: draws the assembly of a .FCStd to a PNG with its own depth buffer (no screen, no OpenGL, no matplotlib).
Environment: PIC_IN (the .FCStd), PIC_OUT (the .png). The bottle and the strip (illustrations) and the stop disc are left out, the rod is cut short."""
import math
import os
import struct
import sys
import zlib

import FreeCAD
import MeshPart
import Part

WIDTH, HEIGHT, SS = 1200, 900, 2                       # drawn at twice the size, then averaged (smooth edges)
COLOURS = (("Base", (185, 185, 190)), ("Riser", (130, 165, 130)), ("Spacer", (80, 110, 200)), ("Top", (200, 85, 70)), ("Knob", (235, 195, 55)),
           ("StopDisc", (60, 170, 140)), ("Blade", (55, 120, 95)), ("Coin", (195, 120, 70)))
HARDWARE = (150, 150, 165)
Z_CUT = 45.0                                           # the rod is cut above this height (mm), so that the tool fills the picture


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def triangles(doc):
    """[(three points, colour)] of every solid of the document that is not an illustration."""
    found = []
    for obj in doc.Objects:
        shape = getattr(obj, "Shape", None)
        if shape is None or shape.isNull() or not shape.Solids or obj.TypeId.startswith("App::DocumentObjectGroup"):
            continue
        if "Bottle" in obj.Label or "Strip" in obj.Label or obj.Label.startswith("StopDisc"):
            continue
        if shape.BoundBox.ZMax > Z_CUT:
            box = shape.BoundBox
            shape = shape.common(Part.makeBox(box.XLength + 2, box.YLength + 2, Z_CUT - box.ZMin, FreeCAD.Vector(box.XMin - 1, box.YMin - 1, box.ZMin)))
        colour = next((c for key, c in COLOURS if obj.Label.startswith(key)), HARDWARE)
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.3)          # as the STL: Shape.tessellate leaves faces of the knobs out (F-009)
        points, faces = mesh.Topology
        found += [(tuple((points[i].x, points[i].y, points[i].z) for i in f), colour) for f in faces]
    return found


def render(tris):
    eye = unit((-0.45, -1.0, 0.85))                    # from the front (-Y, the strip side), a little to the left, above
    right = unit(cross((0.0, 0.0, 1.0), eye))
    up = cross(eye, right)
    light = unit((-0.3, -0.6, 0.75))
    projected = [([(dot(p, right), dot(p, up), dot(p, eye)) for p in pts], pts, c) for pts, c in tris]
    xs = [v[0] for t, _, _ in projected for v in t]
    ys = [v[1] for t, _, _ in projected for v in t]
    w, h = WIDTH * SS, HEIGHT * SS
    scale = 0.9 * min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys)))
    cx, cy = (max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0
    depth = [-1e18] * (w * h)
    image = bytearray(b"\xff" * (w * h * 3))
    for verts, pts, colour in projected:
        a, b, c = [(w / 2.0 + (v[0] - cx) * scale, h / 2.0 - (v[1] - cy) * scale, v[2]) for v in verts]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-9:
            continue
        e1, e2 = [tuple(pts[i][k] - pts[0][k] for k in range(3)) for i in (1, 2)]
        normal = cross(e1, e2)
        length = math.sqrt(dot(normal, normal)) or 1.0
        shade = 0.45 + 0.55 * abs(dot(normal, light)) / length
        rgb = bytes(min(255, int(k * shade)) for k in colour)
        for y in range(max(0, int(min(a[1], b[1], c[1]))), min(h - 1, int(max(a[1], b[1], c[1])) + 1) + 1):
            for x in range(max(0, int(min(a[0], b[0], c[0]))), min(w - 1, int(max(a[0], b[0], c[0])) + 1) + 1):
                px, py = x + 0.5, y + 0.5
                l0 = ((b[0] - px) * (c[1] - py) - (c[0] - px) * (b[1] - py)) / area
                l1 = ((c[0] - px) * (a[1] - py) - (a[0] - px) * (c[1] - py)) / area
                l2 = 1.0 - l0 - l1
                if l0 < -1e-6 or l1 < -1e-6 or l2 < -1e-6:
                    continue
                z = l0 * a[2] + l1 * b[2] + l2 * c[2]
                i = y * w + x
                if z > depth[i]:
                    depth[i] = z
                    image[3 * i:3 * i + 3] = rgb
    return image


def write_png(path, image):
    """Averages SS x SS pixels and writes an RGB PNG with no metadata."""
    w = WIDTH * SS
    rows = bytearray()
    for y in range(HEIGHT):
        rows.append(0)
        for x in range(WIDTH):
            for k in range(3):
                rows.append(sum(image[3 * ((y * SS + dy) * w + x * SS + dx) + k] for dy in range(SS) for dx in range(SS)) // (SS * SS))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    with open(path, "wb") as handle:
        handle.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


try:
    doc = FreeCAD.openDocument(os.environ["PIC_IN"])
    found = triangles(doc)
    write_png(os.environ["PIC_OUT"], render(found))
    print("RESULT: OK %d triangles" % len(found))
except Exception as exc:
    print("RESULT: FAIL %s" % exc)
sys.stdout.flush()
