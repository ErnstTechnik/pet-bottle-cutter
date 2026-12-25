# Changelog

## 1.0.0 (2026-12)

First release.

- A tool that cuts a PET bottle into one continuous strip: base, two spacers, two tops, two knobs, and, both optional, a stop disc for the rod and a riser, generated from `model/parameters.toml`.
- Strip width set by the spacers (8 mm by default).
- One utility blade, clamped between the spacers and the tops, no screw through it.
- Release package (STL, notices) and the assembly as a FreeCAD file.

### Known issue
The cut edge of the strip (0.5 mm thick, measured on the maintainer's bottles) can slip under the left spacer, between the coin and the spacer, and the strip comes out folded into an L. The slot between the rollers is 2.0 mm wide, the strip has 1.5 mm of play in it. A correction is planned for 1.1.0.
