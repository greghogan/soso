# Wright Stuff C author review · November 30, 2026

Verified C62–C64, the November national motor-count clarification, the
corrections listing, the official team checklist and scoring workbook, and
the National Free Flight Society handouts for building, simple and advanced
trimming, stability and flight logs. Compared the 2018–2027 national
Division C aviation rules. Watched the cited historical construction
stages and checked the old flight phases against video timestamps.
[Rules coverage](rules-and-coverage.md) · [Season comparison](season-history.md)

| Output | Verified scope |
| --- | --- |
| Build guide | 21 US Letter pages, 15 lessons with feedback, eight engineering diagrams, three printable worksheets and 118 links. 227,704 bytes. |
| Offline ZIP | 25 manifest-verified files and the exact candidate PDF. 305,255 bytes. |
| Embedded reader | 4 HTML pages, one PDF, 15 unique embedded assets and all three calculators. 734,410 bytes. |

- The proposed airframe is a 286 mm projected-span monoplane with
  adjustable incidence, a fixed-pitch propeller and a clear lift-out
  measurement box. The guide compares it with an angled-fit wider
  alternative. Recomputed projected geometry, fit, wing loading,
  bank factors, torque, actual motor turns and score examples.
- Compiled two isolated candidates with identical PDF bytes.
  Rendered all pages at 120 dpi in color and grayscale. Inspected
  every final page in color and checked diagram labels, the equation
  and worksheet lines in grayscale. Verified the ten-row Flight Log
  fits onto one page and the sources onto one page. Checked all
  lesson and answer targets, three worksheet destinations, 22
  embedded fonts and source links. The TeX log showed no overfull
  boxes, missing glyphs or unresolved references.
- Tested the offline calculator at 1200 and 375 px using keyboard controls.
  Confirmed torque-winder counts, airframe and motor mass warnings, median
  device precision, log factors, tier changes, unused attempts, resets,
  answer reveal and replay inside the embedded reader. Repository checks
  passed.
- Archived the candidate and audits in `private-resources/review-proofs/2027/wright-stuff-c/author-review-2026-11-30/`.
  The local site refresh remains batched. Physical box and aircraft fit,
  loaded propeller clearance, low-power trim and a complete measured
  ten-flight log still need a supervised workshop trial. Paper and
  independent review remain deferred while the complete guide set is built.

## December 11, 2026 candidate review

Compared the staged build PDF with the prior edition. Inspected every changed page at 92 dpi, pages 4, 5, 7, 18, including margins, text flow, labels and references. Pagination held.

Ran the test-budget.cjs Node checks and exercised the offline tool in Chromium at 320, 390, 820 and 1360 px. Checked guide fragment targets and interactive form sizing. The default two-stick comparison returned 7.75 and 8.2 g. Changing the rest of the airplane to 6.65 g put the lighter build at the 8 g threshold.

This review covers digital proofs and constructed cases. Neither the assumed wood density nor the stiffness, propeller clearance and climb of a real plane have been measured.
