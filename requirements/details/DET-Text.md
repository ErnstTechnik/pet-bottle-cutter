# Details — Text

Register rules: [README](README.md). Parameters: `[details.text]` in `model/parameters.toml`. They apply to every engraved text (the width on the spacers, the L and R marks on the tops).

## DET-Text-0001 — Depth of the engraved texts
<a id="DET-Text-0001"></a>
- **Parameters:** `details.text.depth`
- **Kind:** manufacturing
- **Why:** 0.8 mm by default, "to be sure of the rendering" once printed (0.4 mm nozzle, 0.15 mm layers): an engraving of 0.5 mm, the first value, risked being lost in the printing. One value for all the texts.
- **Requested by:** the maintainer, 2026-11-01.
- **Status:** Confirmed
- **Verified by:** "Spacer_C carries its engraved width" and "Top_C carries its mark" report the volume removed at this depth; the rendering on the printed part is not verified.

## DET-Text-0002 — Font of the engraved texts
<a id="DET-Text-0002"></a>
- **Parameters:** `details.text.font`
- **Kind:** aesthetic
- **Why:** DejaVu Sans, as in the previous design, for every text. The path is that of a Linux installation: another machine (the CI) must have the font or set another path; a missing font is an error, not a missing text.
- **Requested by:** kept from the previous design, 2026-10-31.
- **Status:** Provisional
- **Verified by:** the build fails with the font path when it is missing.
