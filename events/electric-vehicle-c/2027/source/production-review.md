# Electric Vehicle C author review · November 30, 2026

Checked C26–C31, all nine national clarifications, the corrections listing,
the event page, team checklist, workbook formulas and kit paperwork.
Compared Division C rules for 2018–2027. Viewed the 2027 supervisor's
setup and route animation and the 2026 can-gap and front measurement
demonstration. The coverage record identifies the clip times and scope.
[Rules coverage](rules-and-coverage.md) · [Season comparison](season-history.md)

| Output | Verified scope |
| --- | --- |
| Build guide | 22 US Letter pages, 15 lessons and matching answers, eight instructional diagrams, three worksheets and 123 PDF links. 202,587 bytes. |
| Offline ZIP | 25 manifest-verified files, including the exact PDF. 285,557 bytes. |
| Embedded reader | 4 HTML pages, one PDF, 15 unique embedded assets and the interactive route and score planner. 715,492 bytes. |

- Matched both official scoring examples and checked the 400 cm bottle
  substitute, failed-run time, zero unsuccessful bonuses, flat pusher
  default, per-category penalties and National time. Recomputed route
  coordinates, wheel and belt geometry, encoder calibration and yaw.
- Compiled the corrected PDF twice in isolated Docker builds. The PDF
  bytes match. Rendered all pages at 120 dpi in color and grayscale.
  Inspected every page in color, with a grayscale review of the cover,
  diagrams and worksheets. Compared the first and final proofs by page
  raster and reinspected all six changed pages. Verified figure placement,
  the corrected route equation, worksheet writing space, readable table
  headings, 16 embedded fonts and lesson, answer and worksheet
  destinations. The TeX logs show no overflow, missing glyphs or unresolved
  references.
- Exercised the offline activity in Chrome at 1200 and 375 px using
  keyboard controls. Checked the official score examples, wide-open and
  missed-bottle outcomes, absent and penalized runs, level-dependent route
  inputs, National timing, resets, answer reveal and embedded playback.
  Project checks passed.
- Archived the verified candidate and audits in `private-resources/review-proofs/2027/electric-vehicle-c/author-review-2026-11-30/`.
  The shared site refresh remains batched. The proposed vehicle still
  needs a physical build and loaded checks for straightness, electrical
  headroom, capture and release, reverse repeatability and a full timed
  rehearsal. Paper proof and independent review remain deferred.

## Engineering revision · December 11, 2026

The staged build under `build/engineering` produced 22 US Letter pages
after two TeX passes without warnings. I checked the changed pages
6–8, 11, 13 and 22 at native size in the 92 dpi proofs. The page count was unchanged.
I checked embedded fonts, all 47 named PDF link destinations and the
web guide’s local anchors. Grayscale renders were checked programmatically
for dark marks on each changed page. I also inspected the diagram on page
6 in grayscale. No paper proof was printed.

The event’s Node checks passed. Chromium at 390 and 1280 CSS pixels
supported keyboard submission of the new exercise with no page overflow.
The long example gave 14.036 m and 1.705 m/s outside slow travel. Reserving the entire run time produced feedback. The Node check balanced two extra seconds against 5 mm. No motor, battery, bottle or carrier was tried physically. This is an author check. It does not measure student outcomes.
