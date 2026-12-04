# Roller Coaster B author review · November 30, 2026

- The 30-page Letter build guide has 19 lessons with 19 explanatory answers,
  12 original instructional figures and two printable worksheets. The
  three-pass baseline specifies the base, lane and turn coordinates,
  rolling floor heights, assembly order, supported seams and catcher
  clearance. The lift and bypass log has eight run rows plus setup and
  first-run decision fields. The guide uses the existing lesson, answer and
  worksheet identifiers. See [rules and coverage](rules-and-coverage.md).
- Checked the full event rules, all nine published event clarifications, the
  current checklist and scoring workbook, and the season comparison. Viewed
  the national 2027 guide, the 2016 preview and Andrew Gatt’s 2024 prototype
  footage at the recorded timestamps. The guide includes one build document
  because the event is a device test. It does not have a separate written test.
- Confirmed the organizer’s workbook rounds to six decimal places before
  counting whole seconds or loop centimetres. The activity now matches
  both operations. Checked the threshold just below 13 cm, timing at 44.9,
  45.1 and 46.0 s, partial crossing, a later loop pass, and timeout after
  completed features. Recomputed the calibration averages and the lift
  decision example separately. All seven event tests passed. The repository
  checks also passed.
- Compiled to stable references, rendered all 30 pages at 120 dpi, and
  reviewed the print layout in color and grayscale. Rechecked the enlarged
  plan, the scoring and feature comparison tables, the loop and lift
  diagrams, and the writing areas at reading size. Page 24 closes the
  preparation chapter before the separate printable worksheets. Page 30
  finishes the source list. Validated 38 embedded font resources, 154
  link annotations, 96 named destinations, and all 19 lesson/answer
  round trips. No overflowing box, missing glyph or unresolved reference
  was reported in the final compile.
- Tested the offline guide and scoring lab in Chrome at 1200 px and 375 px.
  Keyboard checks covered revealing and resetting an answer, selecting
  scenarios, entering elapsed time, calculating and resetting. The three
  cases returned 234, 289 and 118 raw points. The standalone activity ran
  offline. The 27-member ZIP contains the same reviewed PDF. The PDF is
  412,138 bytes. The previous PDF is still in the site's local preview.
- Author checks cover the written build, worked scoring and on-screen
  readers. A workshop run still needs to measure reset time, finish rate
  and achievable time range on the baseline and timing variants. The
  optional lifts also need loaded travel and repeatable handoffs. The
  Type 2 setup illustrates a hand-driven pulley comparison and still
  needs an automatic drive verified in the device. Physical print and
  independent review are deferred.

The PDF, offline ZIP, standalone reader and checks are archived in
`private-resources/review-proofs/2027/roller-coaster-b/author-review-2026-11-30/`.

## Engineering revision · December 11, 2026

The staged build under `build/engineering` produced 29 US Letter pages
after two TeX passes without warnings. I checked the changed pages
6 and 9–16 at native size in the 92 dpi proofs. The page count was unchanged.
I checked embedded fonts, all 52 named PDF link destinations and the
web guide’s local anchors. Grayscale renders were checked programmatically
for dark marks on each changed page. I also inspected the diagram on page
11 in grayscale. No paper proof was printed.

The event’s Node checks passed. Chromium at 390 and 1280 CSS pixels
supported keyboard submission of the new exercise with no page overflow.
The run lab gave 7.0 and 3.5 cm/s at the end targets and 3.9 s on the straightened ideal slope. Node checks cover the baseline, invalid dimensions, resets, scoring and the loop model. No physical delay, clip fit or completion rate has been established. This is an author check. It does not measure student outcomes.
