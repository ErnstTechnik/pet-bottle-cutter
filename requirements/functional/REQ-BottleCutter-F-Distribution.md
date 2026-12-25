# Functional Requirements — Distribution

Sub-function: **Distribution** — how the design reaches other people.

Status: Draft (2026-10-31).

## REQ-BottleCutter-F-Distribution-0001 — Publication on Thingiverse
<a id="REQ-BottleCutter-F-Distribution-0001"></a>
**Confirmed 2026-10-31.** Each release shall be publishable on Thingiverse: the repository shall produce, by a command, the archive to upload (printable STL/3MF files for both variants and every spacer, the bill of materials, the assembly instructions, the images, the licence).
The upload itself is done by the maintainer. Open item `[TBC]`: what Thingiverse accepts (file formats, size limits, licences it offers), to be checked on the site before the first release.

## REQ-BottleCutter-F-Distribution-0002 — Two repositories
<a id="REQ-BottleCutter-F-Distribution-0002"></a>
**Confirmed 2026-10-31.** The work is done in a private *playground* repository; a public repository carries the releases. The public one is fed from the private one by a repository tool, not by hand.

## REQ-BottleCutter-F-Distribution-0003 — Licence and attribution
<a id="REQ-BottleCutter-F-Distribution-0003"></a>
**Confirmed 2026-10-31** for the principle: the design is original (it does not derive from the Petamentor v2 or its extras), so no upstream licence constrains it. The licence recommended by the assistant was accepted on 2026-10-31: CC BY-SA 4.0 for the models and the documentation, GPL-3.0-or-later for the scripts and tools, copyright held by `ErnstTechnik`. Open item `[TBC]`: check that Thingiverse offers CC BY-SA 4.0 (from memory it does) before the first release. Commercial use by others is allowed by these licences.

## REQ-BottleCutter-F-Distribution-0004 — No personal data
<a id="REQ-BottleCutter-F-Distribution-0004"></a>
**Confirmed 2026-10-31.** No personal name, e-mail address or home-directory path shall appear in a file of either repository or in a file published on Thingiverse, including text engraved on a part. The maker mark engraved on the base is `ErnstTechnik`.

## REQ-BottleCutter-F-Distribution-0005 — Say what was built
<a id="REQ-BottleCutter-F-Distribution-0005"></a>
**Confirmed 2026-10-31.** Each release shall state which parts have been printed and tried on a machine, and which are only generated. (Previous design: of the nineteen generated spacers, only the 8 mm one was made.) The STL set published for other bottles and nozzles is marked as generated, not verified.
