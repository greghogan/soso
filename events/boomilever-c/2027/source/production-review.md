# Boomilever C author review · November 30, 2026

Reviewed the Division C rules, the October laser-cutting clarification, the
official checklist and the scoring workbook. The guide covers the outboard
contacts, the initial loading block height, and the separate scoring tier
and depth bonus. It uses an original dimensioned base layout and shallower
bonus candidate, with a published bench result and the 2026 Nationals
results for practice interpreting load, structure mass and visible failure.
[Rules and coverage](rules-and-coverage.md) · [Season history](season-history.md)

| Reviewed artifact | Verification |
| --- | --- |
| Build guide | 20 US Letter pages, 14 lesson/answer pairs, 5 lesson figures, 3 worksheets, 114 links, 195,470 bytes |
| Offline ZIP | 21 manifest-verified files with the exact reviewed PDF, 268,180 bytes |
| Embedded HTML reader | Four pages, 11 embedded assets and the build PDF, 664,215 bytes |

- Two isolated builds produced byte-identical PDFs and reported zero
  warnings. Verified embedded fonts, lesson and answer destinations,
  internal link targets, and all lesson source IDs against their registries.
- Rendered every page at 120 dpi in color and grayscale. Inspected the
  final 20-page sequence in grayscale and the revised engineering
  diagrams in both modes. The revision cleared three label collisions
  and removed two mostly empty pages. Each worksheet occupies one page.
- Checked the nominal fit, load model, source measurements and score
  interpretation against the guide and calculator.
  [Author walkthrough](competition-walkthrough.md)
- Ran the source suite and both Division B and C scoring tests. In offline
  Chrome at 1,200 and 375 px, checked keyboard submission, input feedback,
  eligibility thresholds, tiers, reaction calculations and answer
  disclosure. Also checked the embedded C reader and B's 5,000 g default.

The reviewed files, checksums and evidence are in
`private-resources/review-proofs/2027/boomilever-c/author-review-2026-11-30/`.
The practice designs still need supervised dry-fit and load measurements.
A student team rehearsal, paper proof and independent review are deferred.

## Engineering revision · December 11, 2026

The staged build under `build/engineering` produced 20 US Letter pages
after two TeX passes without warnings. I checked the changed pages
2, 8–14, 18 and 19 at native size in the 92 dpi proofs. The page count was unchanged.
I checked embedded fonts, all 45 named PDF link destinations and the
web guide’s local anchors. Grayscale renders were checked programmatically
for dark marks on each changed page. I also inspected the diagram on page
9 in grayscale. No paper proof was printed.

The event’s Node checks passed. Chromium at 390 and 1280 CSS pixels
supported keyboard submission of the new exercise with no page overflow.
The nose model gave 2.50 N·m at 408 mm and zero at 425 mm. Node checks include the sign on the other side of the chain, member length and break-even mass. It assumes two symmetric supports. No new loading or fit test was performed. This is an author check. It does not measure student outcomes.
