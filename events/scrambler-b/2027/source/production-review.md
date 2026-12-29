# Scrambler B author review · November 30, 2026

Verified national B49–B54, all four current FAQs for the event, the October
checklist and scoring workbook, kit modification form and guidance, and
the organizer logistics inventory. The course lesson fixes the outside
can edge at 100.0 cm and measures the adjustable gap edge to edge. The
score tool applies the awarded bonus, one penalty per run category and
the final impound penalty.
[Rules coverage](rules-and-coverage.md) · [2018–2027 comparison](season-history.md)

| Output | Verified scope |
| --- | --- |
| Build guide | 20 US Letter pages, 17 lesson and answer pairs, seven instructional diagrams, two worksheets and 117 links. 204,089 bytes. |
| Offline ZIP | 24 manifest-verified files, including the exact PDF. 283,163 bytes. |
| Embedded reader | Four pages, 14 embedded assets, one PDF and the route, brake and scoring activity. 709,712 bytes. |

- The original fixed launcher uses a padded mass catch and a captive
  two-sided pusher. The cart has a rigid egg mount, an onboard automatic
  nut brake and a separately calibrated steering recipe. Recomputed the
  dowel height, carriage travel allowance, wheel circumference and
  braking gap, the endpoint triangle and arc geometry, and the run-score
  arithmetic. The dated apparatus and motion examples in the national and
  historical videos are identified in coverage. The brief filmed roll
  interval is approximate and supplies no official score.
- Built the PDF twice in isolated Docker runs with identical bytes.
  Rendered every page in color and grayscale at 120 dpi. Checked the
  inspection and launcher diagrams, mounting and axle dimensions, edge
  cues, equation baselines, room to write in the worksheets, and the review
  links. Verified 18 embedded fonts and all lesson, answer and
  worksheet destinations. No missing glyph, overflow or unresolved
  cross-reference showed in the TeX log.
- Used the keyboard in offline Chrome at 1200 and 375 pixels to check
  scored-run selection, missing bonus, failed-run penalties, first-egg
  breakage, distance tiebreak, range checks, resetting both run states,
  plotting the arc and calculating brake travel. Confirmed answer reveal
  and replay of the activity in the embedded reader. Repository checks passed.
- Archived the outputs and audits under `private-resources/review-proofs/2027/scrambler-b/author-review-2026-11-30/`.
  The site refresh stays batched. The proposed mechanism still needs
  a supervised build, mass-catch and brake checks, loaded stop and can
  trials, and a full timed run. Physical print and independent review
  remain deferred until the full set has passed author review.

## Engineering revision · December 11, 2026

The staged build under `build/engineering` produced 20 US Letter pages
after two TeX passes without warnings. I checked the changed pages
11, 12 and 20 at native size in the 92 dpi proofs. The page count was unchanged.
I checked embedded fonts, all 45 named PDF link destinations and the
web guide’s local anchors. Grayscale renders were checked programmatically
for dark marks on each changed page. I also inspected the diagram on page
12 in grayscale. No paper proof was printed.

The event’s Node checks passed. Chromium at 390 and 1280 CSS pixels
supported keyboard submission of the new exercise with no page overflow.
The calculator reproduced the 22.91° launch, 20.96° zero-offset case and 8.177 m rear travel. The Node test reconstructed three tip coordinates in each of 27 cases. No release, brake or tire scrub measurements were made. This is an author check. It does not measure student outcomes.

## Visual, language, layout, and DfAM pilot · December 19, 2026

- Adopted the shared semantic card components in `shared/guide-style.tex`
  and `shared/thermo-style.css` (`workedbox`, `thinkbox`, and labeled
  monochrome-safe `calloutbox` cards for safety, rule checks, engineering
  models, and 3D-printing notes) and added square-root glyph support in
  `soso/guides/print_text.py`.
- Generated and registered two new conceptual illustrations with full
  provenance in `source/image-provenance.json`, `manifests/rights-inventory.json`,
  and `manifests/raster-masters.json`: full-bleed cover `scrambler-cover.png`
  (864 × 1152, grayscale contrast 19.4:1 top / 12.1:1 bottom against white
  title typography) and drivetrain cutaway `scrambler-mechanism.png` (1344 × 756).
- Repaired label and leader collisions across seven technical SVGs
  (`envelope.svg`, `deck.svg`, `egg-seat.svg`, `launcher-drive.svg`,
  `brake-travel.svg`, `off-center.svg`, and `can-plan.svg`).
- Rewrote all 17 canonical lessons in student-facing mentor prose while
  preserving every canonical ID, worksheet, source ID, and verified 2027
  rule boundary; added energy-partition and wheel rotational-inertia
  derivation, Coulomb skid and dynamic forward weight-transfer equations,
  eggshell dome deceleration reasoning, step-by-step curved-arc calculations
  with Ackermann/rear-scrub/aim-sensitivity analysis, and FDM DfAM guidance
  (anisotropy, bore tolerances, PLA vs. PETG creep) connected to Print Lab
  models (`scrambler-axle-square`, `scr-steering-truck`, `scr-shaft-cap`,
  `scr-pivot-bush`).
- Compiled an isolated 26-page US Letter preview in Docker under
  `build/pilot-preview/` with zero missing glyphs, zero undefined references,
  and passing local link checks; visually inspected all 26 rendered pages
  before and after final SVG/bullet polish. Previously approved `build/site/`
  outputs remain untouched pending independent review, browser/keyboard QA,
  paper proofs, and physical bench trials.
