# Hydraulics B author review · November 30, 2026

- Reviewed the full 2027 Division B trial rules, national correction and
  clarification listings, the trial resource page, the national score-sheet
  index and Virginia's local device-only notice. Checked the B and C rule
  texts line by line. Device rules match across divisions. The national
  farthest-battery bonus wording lacks a separate amount in the scoring
  formula. The coverage record distinguishes it from the defined bonuses
  and documents the resources that were inaccessible or unlocated.
- The 15-page study guide has 13 lessons and a timed eight-problem set.
  It uses real NIST water-density reference values and original applications
  for pressure, gas laws, buoyancy, hydraulic losses and flow. The
  14-page build guide has 10 lessons, a trial worksheet, field and
  actuator drawings, a two-control baseline and a hydraulic lift
  alternative. It explains construction, set-up, bench checks and scoring.
- The geometry calculation puts the carriage pin about 14–336 mm from
  the midpoint, with 58 mm of reach-actuator pin-span change and 49 mm
  at the sweep actuator. It checks monotonic travel and nominal working
  clearance. It assumes rigid components and ideal geometry. Actual
  loaded stroke, base stability, leaks, pin play, and ability to move and
  keep batteries upright require a physical prototype. No bench
  performance was measured.
- Verified three US Letter PDFs, embedded fonts, stable XeLaTeX references,
  83 study, 72 build and 13 reference links, all question/answer targets,
  and the one-page build worksheet. Rendered all 32 pages in color and
  grayscale at 126 dpi. Reviewed figures, tables, mathematical labels,
  page starts, writing areas and source pages. Rechecked build page 7
  after separating sweep callouts. The three reference pages remained
  pixel-identical to the previous preview at 130 dpi.
- A timed author readback began at the printed PDF index with fresh
  gas heating, syringe stroke, close finish and buoyancy prompts. It
  reached the needed topic with zero or one page turn and returned all
  four answers in about 7–12 seconds per prompt. The lookup record
  contains the answers and times. This was an on-screen author timing,
  with no physical run or student results.
- Verified study and build navigation, figure loading, keyboard answer
  reveal and reset, MathML, worksheet width and standalone navigation in
  offline Chrome at 1200 and 375 pixels. Verified all 26 payload
  files in the ZIP and compared its three embedded PDFs to the reviewed
  candidates. Repository tests passed.
- Archived the proof PDFs, offline files, review records and the previous
  preview reference under `private-resources/review-proofs/2027/hydraulics-b/`.
  The existing site preview remains available for the batched refresh.
  Paper and independent review are deferred until the author pass across
  the full set is complete.

## Build guide proof · December 11, 2026

The isolated candidate retained 16 pages. Inspected every changed page at full 92 dpi rendering size, pages 5–8 and 10–12. Checked heading and figure placement, question and answer references, internal PDF page ranges and font embedding. The page 5 side view was also checked in grayscale. The Virginia comparison ends before the standalone worksheet.

No apparatus was built, loaded or tested for leaks. Verify clearances with a full-size pattern. This author review covers the staged build guide. Release checks and independent review are separate.

A second reviewer checked the final changed pages, calculations and model tests. No unresolved issue was reported.

## Visual, language, layout, and DfAM pilot · December 19, 2026

- Adopted the shared breakable monochrome-safe card components (`workedbox`,
  `thinkbox`, `calloutbox`) and upgraded `hyd-build-cover.svg` to a
  rule-accurate full-bleed 612 × 792 isometric vector cover (`image_led_covers`)
  placing all four 9 V batteries strictly outside the 25 × 25 cm device box
  along the start tape. Generated and registered conceptual mechanism close-up
  `assets/illustrations/hydraulics-mechanism.png` (1344 × 756) with provenance
  recorded in `source/image-provenance.json`, `manifests/rights-inventory.json`,
  and `manifests/raster-masters.json`. (Rejected initial generated cover
  candidates that placed a battery inside the device box rather than using
  flawed artwork.)
- Repaired geometry and label issues across `hyd-field.svg`, `hyd-deck.svg`
  (correcting the overhanging top deck and vertical pivot alignment over the
  front edge), `hyd-reach.svg`, and `hyd-sweep.svg`.
- Rewrote all 11 canonical build lessons (9 shared with Hydraulics C) in
  clear student-facing language while preserving all canonical IDs,
  worksheets, sources, and 2027 national/Virginia scoring rules; added
  battery overturning-moment derivation ($\mu_s h_{\text{contact}} < w/2$),
  slotted-lever nonlinear velocity/force kinematics, crank toggle-lock
  limits, Boyle’s-law air-bubble compliance and stick-slip stiction analysis,
  numbered vertical-purge bleeding steps, and PETG/PLA DfAM rules linked to
  all six Print Lab models (`hyd-rail-gauge`, `hyd-end-block`, `hyd-carriage`,
  `hyd-finger`, `hyd-barrel-saddle`, `hyd-barrel-cap`), explicitly warning
  against 3D-printing pressurized water chambers or clamping cylindrical
  syringe barrels.
- Compiled an isolated 20-page US Letter preview in Docker under
  `build/pilot-preview/` with zero TeX diagnostics and passing local link
  checks; visually inspected rendered pages before and after SVG/bullet
  polish. Previously approved `build/site/` outputs remain preserved pending
  independent review, browser/keyboard QA, paper proofs, and prototype bench
  leak/repeatability tests.
