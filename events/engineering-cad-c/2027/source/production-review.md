# Engineering CAD C author review · November 30, 2026

Verified C32, the full national CAD clarification section, corrections,
the national event and score-sheet pages, Onshape’s historical student
instructions and practice collection, the technical documentation, and
the Division C season history. [Rules coverage](rules-and-coverage.md) ·
[Season history](season-history.md)

| Output | Verified scope |
| --- | --- |
| Study guide | 15 US Letter pages, 14 lessons and feedback, 3 teaching figures and 92 PDF links. 137,256 bytes. |
| Build guide and drawing packets | 14 US Letter pages, 2 dimensioned assemblies and 8 modeled parts, separate numerical answer keys and 51 PDF links. 187,663 bytes. |
| Offline editions | 34 manifest-verified files, 5 standalone HTML pages, both PDFs, and both practice downloads. |

- Rebuilt 10 individual STEP files and 2 assemblies from editable CadQuery
  solids. Confirmed portable geometry by reimport, compared the volume
  and centroid of each solid with independent calculations of first
  moments, and checked pairwise assembly solids for interpenetration.
  The eligible part counts and reference coordinates agree across
  the drawings, keys and offline scorer.
- Compiled each PDF until links stabilized. Rendered all 29 pages at
  128 dpi in color and grayscale. Inspected every color page and checked
  dimension labels, hidden edges, the stepped seating section and the
  quantitative tables in grayscale. The final drawing pass changed study
  pages 7 and 12 and packet pages 4, 6, 8, 10 and 11. All other pages
  matched at 128 dpi. Checked Letter page sizes, embedded fonts, printed
  answer page numbers, return links and source destinations. The TeX logs
  showed no missing glyphs, unresolved references or overfull boxes.
- Replayed both fixture cases in offline Chrome at 1200 and 375 px.
  Verified exact scores, axis penalties, zero floor, incomplete input,
  reset, keyboard answer reveal and the starter link in the standalone
  reader. Both ZIPs survived the isolated Pages export byte for byte.
  The event-only export included 37 files and
  842,009 bytes. Repository checks passed.
- Archived both PDFs, their bundles and the diagnostics in
  \`private-resources/review-proofs/2027/engineering-cad-c/author-review-2026-11-30/\`. A live two-person timed Onshape run and Onshape STEP
  translation are still unmeasured. Physical printing and independent
  review remain deferred. The local site refresh stays batched.

## Engineering review · December 11, 2026

Recomputed all 14 new part volumes and both masses and three-axis centers independently. Checked STEP round trips and interference, compared both new key tables with the station schedule, and reproduced 400, 600, 700 and 900 full practice points. The worksheet and scorer test files run without a CAD dependency. Live two-account Onshape submission remains untested.

- Study guide, 15 pages. Changed pages inspected twice at 92 dpi in separate readings — 2, 11.
- Build guide, 17 pages. Changed pages inspected twice at 92 dpi in separate readings — 1–2, 13–17.

The staged and exported pages agreed at proof resolution. Internal links and embedded fonts passed. No paper print or physical trial was performed. See the [verification summary](../../../../docs/2027-backlog.md#production-checks-and-limits).
