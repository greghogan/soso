# Elastic Launched Glider B author review · November 30, 2026

Read the 2027 national rules B22–B24, the September 22 six-minute
correction and the complete Division B clarifications. The November 5
FAQ requires the three best legal flights when available. The October
workbook ranks the times it is given and has no per-flight competition
penalty control. The guide and offline practice use the FAQ. The unused
penalized tiebreak case remains a supervisor question.
[Rules and resource coverage](rules-and-coverage.md) · [2018–2027 comparison](season-history.md)

| Output | Verified scope |
| --- | --- |
| Build guide | 18 US Letter pages, 16 lesson and answer pairs, five instructional diagrams, two worksheets and 111 PDF links. 178,494 bytes. |
| Offline ZIP | 22 manifest-verified files, including the exact build guide. 254,470 bytes. |
| Embedded reader | Four pages, 12 embedded assets, one PDF and the flight activity. 655,962 bytes. |

- The original dimensioned fixed-wing baseline covers stock, mass budget,
  alignment, cap and box checks, hook assembly and repeatable trim.
  Cross-checked projected span, incidence, trim moment, energy, clock and
  scoring arithmetic. The fixture-launched manufacturer demonstration
  supplies an observed release-to-floor interval of about 23 seconds.
  Its moving camera and uncalibrated height exclude a measured sink rate.
- Built the PDF twice in isolated Docker runs with identical bytes.
  Rendered all 18 pages in color and grayscale at 120 dpi. Checked the
  opening illustration, box rim and cap cues, dimension and tip labels,
  dashed versus solid flight paths, equation baselines, two writable
  worksheets, and printed answer and return locators. The last redraw
  changed only page 9 in both render comparisons. Verified 16 embedded
  fonts, all lesson and answer destinations, 16 source links and both
  worksheet links. The TeX log had no overflow, missing glyph or unresolved
  reference diagnostics.
- Tested scoring, timer median, sink estimate, invalid inputs, reset,
  and keyboard answer reveal in offline Chrome at 1200 and 375 pixels.
  Confirmed the embedded reader replays the scoring calculation offline.
  Repository checks passed.
- Archived the outputs and audits under
  `private-resources/review-proofs/2027/elastic-launched-glider-b/author-review-2026-11-30/`. The site refresh stays batched.
  Flight performance and inspection fit await a supervised prototype.
  Physical printing and independent review remain deferred to the full
  author-reviewed set.

## December 11, 2026 candidate review

Compared the staged build PDF with the prior edition. Inspected every changed page at 92 dpi, pages 5, 9, 13, 15–17, including margins, text flow, labels and references. Pagination held.

Ran the test-blocks.cjs Node checks and exercised the offline tool in Chromium at 320, 390, 820 and 1360 px. Checked guide fragment targets and interactive form sizing. The standalone guide still needs the site’s table scrolling at 320 px. The two legal five-flight examples returned 57.60 and 63.60 points. A mandatory third penalized flight put the mixed short set in Tier 2.

This review covers digital proofs and constructed cases. The model still needs full six-minute practice sessions, transition measurements and an overhead clearance check.
