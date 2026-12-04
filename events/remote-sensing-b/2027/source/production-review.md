# Production review · November 19, 2026

- Checked the private 2027 B39–B40 rules, current published clarification block
  and corrections. The lesson-to-rule map is in [rules-and-coverage](rules-and-coverage.md).
  Original materials do not reproduce the manual or official questions.
- A clean Docker build exported the 22-page US Letter study guide, six-page
  US Letter binder reference, interactive guide and offline Sacramento station.
  Source/catalog/runtime and image-export tests passed. Both PDFs compiled
  repeatedly, with embedded fonts and no missing-glyph messages.
- Independent review examined all initial study and binder pages and all
  changed pages after corrections. Rechecked all 19 study-to-answer and 19
  answer-to-lesson destinations. The revised map key, summit inset, and
  aligned Sacramento pair were reviewed at readable size and in grayscale.
  Color values themselves still require the source legend; the practice
  questions can be reasoned about from shape, location and text descriptions.
- Independent subject review checked permitted equations, data sources,
  three-ring binder use, terrain and mapping calculations, land cover product
  version, and limits on causal claims. The station includes same-footprint
  imagery, explicit acquisition dates, creator credit and an accessible
  non-script solution path.
- A desktop browser screenshot was checked on the first station version; the
  final controls and accessibility values passed script-level tests. Final
  mobile interaction, a physical print, and learning outcomes with students
  are not verified. The four new source originals were verified locally;
  sync them to private storage before publishing.

## Expanded case study review · November 19, 2026

- Nine new worked interpretation cases bring the study guide to 28 lessons
  and 15 authentic source observations. The new examples cover ECOSTRESS
  temperature, GOES tracking, Sentinel-1 flood mapping, SRTM terrain,
  Terra MODIS aerosols, Landsat glacier retreat, Terra ASTER landslides,
  Sentinel-2A deforestation, and USGS Annual NLCD classification.
- Checked B39–B40, the complete event-specific clarification section, and the
  official corrections. The concepts, quantitative limits and binder scope
  are unchanged. Compared alternative imagery, viewed each selected original,
  and checked the creator/reuse basis and exact-download hash. See
  [selection notes](image-selection.md) and the shared manifests.
- The 35-page Letter candidate rendered with embedded fonts and no missing
  glyphs, overfull boxes or unresolved references. Independently reviewed the
  full candidate, reorganized key cases to keep titles with their figures, and
  rechecked the affected pages and compact sources. Verified all 28
  lesson/answer destinations and return links with the PDF metadata, plus
  matching HTML IDs and local alt-texted images. The Sacramento station's
  script-level interaction and accessibility checks pass unchanged.
- Color and grayscale samples confirm patterns remain distinguishable where
  the task uses shape/location; hue-only legend classes require the color
  edition. No Chrome or live/mobile workflow was run. Physical printing,
  student trial and measured learning outcomes were not tested. The exact
  downloaded originals must be synced before publication.

## Mamoré River change pair · November 21, 2026

Four USGS EROS Earthshots candidates were compared. The August 2015 and
June 2023 Landsat 8 scenes best separate the continuous old loop, the modern
shortcut and the narrow remnant in color and grayscale. The study lesson asks
for the evidence of cutoff and what dates cannot establish; the binder
repeats the pair as a retrieval aid with a compact interpretation key. Lesson
on PDF p. 20, explanation p. 31, atlas p. 17, drainage cross-link p. 18.
Keep water level separate from a change of channel route; neither image
provides a verified map scale, trigger, or precise change date.

Preserved exact USGS PNGs in the originals cache. Their source density
metadata was invalid for typesetting at natural size. The builder corrects
only the disposable print input without modifying its source or pixel data.
Inspected the key pages full size in color/grayscale and checked the reflow,
named page anchors, source links, and exported study WebP paths. The last
study page is a short continuation of required image credits. No physical
print, student timing, or visual browser trial in this pass.

### November 22: compare estimates from different sensors

The Valencia flood lesson now has a separate quantified station using
Castro-Melgar et al. (2025) Tables 2–3. Students calculate the time gap
and estimated area difference, then explain why those numbers do not
establish an actual increase. The existing ESA derived change map is
retained and is not presented as the input image to this separate study.
The publisher's Figure 4 was inspected and linked, not republished; it
includes separately credited basemap layers. Time, clouds, observation
physics, and classification can all affect the comparison. The station
and its answer were rendered and checked; no student trial or physical
print was performed. The binder radar atlas remains unchanged.

## Matched observations and measured maps · November 30, 2026

- The 44-page US Letter study guide has 35 lessons. New figures and
  questions pair reflected and emitted signals from the same ASTER
  observation, compare radar range with horizontal GPS motion, and
  calculate grade on an official topographic sheet. The 23-page exam
  reference indexes these exhibits on pp. 18–20. The original study
  lesson and answer IDs remain in use.
- Rendered all 67 exported pages in color and grayscale at 112 dpi.
  Inspected the new figure pages and the reflowed Valencia comparison
  at reading size. The figure, credit and practice prompt share a
  page in each new study lesson. The binder places each source and
  terms link immediately after the caption. The grayscale sheets
  retain readable map markers and scales. Use color to identify
  the ASTER product’s ash and gas classes and color-coded land-cover
  classes on other atlas plates. The study leaves room for written
  work on the two station practice pages. Some short concept pages
  in the binder retain their own topic lookup entries.
- Checked all 35 lesson/answer destinations and 17 binder atlas
  destinations, embedded fonts, and outbound credit links for the
  new plates. The author used the printed index to solve all three
  new tasks in about 17 seconds combined on screen, with one page
  turn per task. The author already knew the exhibits. This timing describes the author walkthrough.
- Verified the optimized reader and Sacramento station offline in
  Chrome at 1200 and 375 pixels, including keyboard answer controls,
  the comparison seam, the date buttons and map markers. The 41-member
  ZIP contains the verified PDFs. The standalone HTML opens the same
  offline activity. Repository tests passed.
- The export preserves the pixels of all three new exhibits. The
  exported study and reference are 17.6 MB and 13.5 MB. The author
  PDFs, offline editions and audits are in
  `private-resources/review-proofs/2027/remote-sensing-b/author-review-2026-11-30/`.
  The shared site preview will be refreshed in a batch. The cached
  ASTER original still needs remote storage verification before
  publication. Physical printing and independent review are deferred.
