# Remote Sensing C author review · November 30, 2026

- Built the 37-page US Letter study guide with 35 lessons and a separate
  17-page US Letter binder reference. Kept the 11 earlier binder topics
  and their print and digital destinations. Added six observed exhibits on
  binder pp. 12–17, with different study questions or worked interpretations.
  The [rules and coverage](rules-and-coverage.md) record connects each
  current rule area to specific lessons and binder pages.
- Compiled through stable XeLaTeX passes. Checked all 35 lesson/answer
  destinations, the binder’s printed page numbers and 17 topic targets,
  embedded fonts and the source/terms links on the six added plates.
  Rendered all 54 exported pages in color and grayscale at 112 dpi.
  Rechecked the CloudSat time and height labels, exact wave and temperature
  units, both CERES scales, the greenhouse arrows and formula typography,
  and the adjacent credits at reading size. The final visual iteration
  changed study pp. 9 and 36 and binder p. 12. Some short binder topics
  retain dedicated lookup pages. The study’s station pages leave space
  to work. Color supports reading quantitative values from the original
  OCO-2, CrIS and CERES palettes. Written descriptions preserve the major
  comparisons in grayscale.
- The author finished a solar-flux calculation, a wave-height comparison
  and a CERES net-flux problem in about 17 seconds combined on screen.
  Each took one turn from the index. The author already knew the guide.
  The guide keeps observed window-channel brightness temperature
  distinct from an explicitly modeled pressure-profile practice example.
- Tested the local reader and one-layer model offline in Chrome at
  1200 and 375 px. Keyboard operation verified answer reveal and reset,
  both sliders, 254.6 K at the starting planet, 302.7 K for the opaque
  model at the same albedo, and 255.2 W/m² of absorbed sunlight at albedo
  0.25. Verified the 30-member ZIP contains both reviewed PDFs and the
  standalone reader opens the activity offline. Repository checks passed.
- The exported PDFs are about 10.3 MB each. Archived the author outputs
  and audits under
  `private-resources/review-proofs/2027/remote-sensing-c/author-review-2026-11-30/`.
  The site preview is reserved for the next batched refresh. The two
  newly cached OCO-2 and CrIS originals still need remote storage
  verification before publication. Physical print and independent
  review are deferred until the author pass across the set is complete.

## Observed profile author review · November 30, 2026

- Replaced the practice numbers with accepted NOAA-20 NUCAPS Level 2
  temperature profiles from November 29, 2026. Verified the plotted
  pressure and temperature values, both acquisition times and locations,
  the surface exclusion and the third retrieval's reject flag directly
  from the netCDF. The source record identifies its SHA-256 and the
  screened rows. The exact retrieved granule is kept with the proof since
  the public bucket uses rolling retention. [Image selection](image-selection.md)
- Compiled the 38-page study guide and existing 17-page binder twice in
  an isolated Docker build. Verified lesson and answer IDs, fonts and
  links. The 17 binder pages match the previous author proof in text
  layout at 112 dpi, with the same named destinations. Rendered every
  study page in color and grayscale. Inspected the plot labels,
  grayscale line patterns, nearby credits and practice question
  together on p. 17, the micrometre equation on p. 5, the independent
  answer on p. 32 and the source entry on p. 37. Confirmed the two
  plotted series are distinguishable in grayscale by stroke and
  marker and that the previous CrIS window map remains on p. 18.
- Tested the profile figure, its answer reveal and the existing
  energy-balance model in offline Chrome at 1200 and 375 px. Verified
  both PDFs and all 31 manifest members in the ZIP. The embedded
  offline edition opens the activity. Project tests passed.
- Archived the candidate and data in
  `private-resources/review-proofs/2027/remote-sensing-c/observed-profile-review-2026-11-30/`. The previous review and site preview remain available.
  Physical print and independent review remain deferred.
