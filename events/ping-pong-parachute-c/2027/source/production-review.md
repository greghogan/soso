# Ping Pong Parachute C author review · November 30, 2026

Compared the two 2027 manuals and national clarifications. Both divisions
use the same competition rules. The shared guide has a dimensioned
carrier and two octagonal canopy sizes, a historical flight readback, a
height-estimation exercise, and a worked choice between a reliable
release and a longer best flight. The offline explorer models steady
descent and uses the national workbook's adjusted-score arithmetic.
[Rules and coverage](rules-and-coverage.md)

| Reviewed artifact | Verification |
| --- | --- |
| Build guide | 18 US Letter pages, 14 lesson and answer pairs, four lesson diagrams, two worksheets and 105 PDF links, 169,376 bytes |
| Offline ZIP | 20 manifest-verified files with the exact build PDF, 245,716 bytes |
| Embedded HTML reader | Four pages, 10 embedded assets and the build PDF, 634,719 bytes |

- Repeated the isolated event builds. The PDF bytes matched, and the
  final logs contain no overfull boxes, missing characters, undefined
  references or font warnings. Verified source IDs, fonts, page size,
  lesson and answer destinations, and internal links.
- Rendered all 36 pages in color and grayscale at 120 dpi. Inspected B's
  full color sequence and the geometry, figures and worksheets in
  grayscale. The C cover, rule-source page, running navigation and
  pagination had a separate visual check. The other 16 C page bodies
  matched their reviewed B rendering pixel for pixel.
- Checked the workbook's per-flight factors, tiebreak and no-flight
  behavior, and independently checked the canopy and height examples.
  Offline Chrome at 1,200 and 375 px covered both sets of controls,
  keyboard interaction, output, illustrative equations, lesson answers
  and each embedded reader. The project checks passed.
  [Author walkthrough](competition-walkthrough.md)

The reviewed local outputs and evidence are archived with checksums.
The historical footage supports a separation and inflation comparison.
The project designs and pressure choices still require supervised
physical testing. Paper proof and independent review remain deferred.

## December 11, 2026 candidate review

Compared the staged build PDF with the prior edition. Inspected every changed page at 92 dpi, pages 5, 7, 11, 13–15, 17, including margins, text flow, labels and references. Pagination held.

Ran the shared Division B test-flight.cjs Node checks and exercised the offline tool in Chromium at 320, 390, 820 and 1360 px. Checked guide fragment targets and interactive form sizing. The steady model gave 3.13 m at break-even and a loss of 0.37 m from 3.50 m. A 3.10 m entry fell below that threshold.

This review covers digital proofs and constructed cases. No drops or launches were performed. These examples supply no measured opening heights, pressure settings or site approval.
