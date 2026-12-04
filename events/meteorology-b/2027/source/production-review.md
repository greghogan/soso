# Meteorology B candidate review · November 29, 2026

The November 29 candidate adds the Newton radar exhibit and links it to
the index and Lincoln sounding case. The earlier local site was the
comparison baseline. The exact candidate, baseline and audit are retained
locally under `private-resources/review-proofs/2027/meteorology-b/`.

- The index points to the sounding on p. 11 and the radar on p. 12. Both
  case pages link to each other and back to the index. Checked the exported
  PDF's internal destinations and the NOAA/NWS and USGS source links.
- The KVWX Level II volume begins at 21:08:38 UTC. The two selected sweeps
  share the same nominal tilt; the gates used in the readback were sampled
  about 21 seconds apart. Checked approximately −12 and +24 m/s in the
  marked velocity gates and 0.86 in the nearby low-correlation patch against
  the decoded original. Regenerated the SVG and verified byte equality.
  See the [coverage record](rules-and-coverage.md) for source and reproduction
  details.
- The PDF compiled in two passes. Checked 12 US Letter pages, embedded
  fonts, and the build logs for overflowing lines, missing glyphs and
  unresolved references. Inspected exported pp. 1, 11 and 12 in color and
  grayscale, including a 300 dpi radar proof. Radar-patch contrast, numeric
  legends, distance bars and sign markers were readable. The sign markers
  identify the two velocity gates in grayscale.
- Compared all 31 PDFs against the existing preview at 144 dpi and checked
  their extracted text. In the 11 previously present Meteorology pages,
  only pp. 1 and 11 changed. Page 12 is new. The other 30 PDFs matched.
- The full candidate build and `make check CANDIDATES=build/review-next/candidates`
  passed. The site export contains 21 event pages and 430 files totaling
  179,319,021 bytes, up 73,171 bytes. The raw Level II volume is in the
  content-addressed cache and absent from the site export.

This was an author screen review. Physical printing, independent document
review, a timed student trial and backup storage verification remain open.

## Study guide and reference revision · November 30, 2026

Author-reviewed outputs include a 28-page study guide, separate 12-page
binder reference, offline ZIP and single-file HTML. The 26 lessons include
recorded Stüve and winds aloft, an observed paired winter sounding and
surface reports, a State/National Skew-T and rainfall-frequency graph, a
storm-cloud comparison, the Newton three-product radar case and Hurricane
Helene’s infrared image and water levels. The coverage and season-history
records distinguish current rules, historical topics and examples.

- The study PDF built in at least two XeLaTeX passes. Both PDFs are US
  Letter, with embedded fonts and clean final logs for missing characters,
  overflow and unresolved references. Verified 26 lesson and 26 answer
  locations, plus 183 study links. The final print layout keeps the Newton
  chart on its lesson opening and the four circuit answers together.
- The reference keeps all 12 pages with 85 links. Only pp. 1, 7 and 12
  changed from the previous candidate at 126 dpi. The quick-lookup index
  names the quantities students will compare, the front case links to the
  state map on p. 10, and the radar credit sits directly below the plate.
  Four author lookups reached the correct page in one transition and
  returned 998.7 hPa, 1.2 in, category 4 and 939 mb, and 36 m/s. The
  walkthrough used an on-screen PDF and familiar prompts. Its logged
  times include tool interaction and are unsuitable as student timings.
- Rendered all 40 pages at 120 dpi in color and grayscale. Inspected the
  page layouts and answer transitions on contact sheets and reviewed the
  weather figures, disputed credit positions, graph labels and changed
  binder pages at reading size. The authentic front sheet has tightly
  packed reports in parts of the source. The student prompt directs
  readers to the more legible center stations. The Newton case begins on
  its own page to keep the heading and plate together. The final practice
  page leaves writing space.
- Used the existing export profile on only the two cloud photographs.
  Their 300 ppi PDF derivatives reduced the study guide from 21,539,622
  to 1,728,710 bytes. Only p. 16 changed in the render comparison; the
  PDF retained the same extracted text and destinations. Checked the
  optimized cloud pair and individual credits at 140 dpi in color and
  grayscale. The two originals remain byte-identical in the asset cache.
- Checked the offline reader in Chrome at 1200 and 375 px, including
  the cloud comparison, image loading, reading order, caption credits,
  keyboard answer reveal and reset, and embedded study-guide navigation.
  The offline ZIP contains 24 validated members and both reviewed PDFs.
  `make check` and `git diff --check` passed.

The local proofs are under
`private-resources/review-proofs/2027/meteorology-b/study-review-2026-11-30/`.
Independent and physical-print review follow the project’s deferred review
schedule. The new photo objects have local checksum evidence. Verification of
their configured remote backup remains pending. The site refresh is batched
with the other author-reviewed guides.
