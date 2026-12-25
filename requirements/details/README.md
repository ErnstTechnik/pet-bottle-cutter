# Register of details

A **detail** is a local feature that no function asks for by itself: a fillet, a chamfer, a flat, a relief, an ear, an engraved text. Each one is recorded here so that nobody has to guess why it is there, and so that it can be removed in one edit.

## Rules
1. **One parameter, one entry.** Each detail is driven by one or more parameters in the section `[details.<part>]` of `model/parameters.toml` (a switch or a value). `tools/check_details.py` fails if a parameter has no entry here, if an entry names a parameter that does not exist, if a functional entry cites a requirement that does not exist, or if an economic entry gives no figure.
2. **A kind of justification** (see the [glossary](../Glossary.md)): functional, safety, manufacturing, assembly, ergonomic, economic, aesthetic. A *functional* detail names the F requirement it realises. An *economic* one gives the saving (volume, mass or print time; the build can compute it by switching the detail off). An *aesthetic* one says so: that is enough.
3. **Traced:** who asked for it and when, so that `Traceability.md` can point to it.
4. **A status:** Confirmed, Proposed, Provisional, Rejected. A rejected detail is not deleted.
5. **Verified by** a named check of `model/checks.py`, or "visual" (and then it says what to look at).
6. A change to a detail is made in the same commit as its parameter and its entry.

## Entry format (the lines are read by the checker)
```
## DET-<Part>-nnnn — Title
<a id="DET-<Part>-nnnn"></a>
- **Parameters:** `details.<part>.<name>`, …
- **Kind:** functional | safety | manufacturing | assembly | ergonomic | economic | aesthetic  (a second kind may follow after a comma)
- **Realises:** REQ-BottleCutter-F-…  (for a functional detail)
- **Why:** one or two lines.
- **Requested by:** who, when.
- **Status:** Confirmed | Proposed | Provisional | Rejected
- **Verified by:** a check, or visual.
```

## Files
[DET-Base](DET-Base.md) · [DET-Spacer](DET-Spacer.md) · [DET-Top](DET-Top.md) · [DET-Knob](DET-Knob.md) · [DET-Text](DET-Text.md)
The details that were already in the first model (2026-11-01) are entered as **Provisional**, to be confirmed or removed by the maintainer.
