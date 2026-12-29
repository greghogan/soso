# Production review · November 19, 2026

- Verified the 2027 Division B rules and the official October 1 clarification
  permitting laser-cut wood parts within all other applicable rules. Checked
  geometry, pre-sand full-empty-assembly clearance, the treatment of the wall
  fixture, supported load, bonus, tiers, conduct and the safety boundary.
- The independently authored Build Guide includes four original explanatory
  diagrams, two useful printable worksheets and an offline scoring and force
  explorer. No copied official template or promise of build performance.
- The 14-page US Letter build was generated in Docker. Independent review
  inspected all pages of the first complete candidate and rechecked the
  corrected diagrams and sheets. The trial sheet retains four trial rows;
  the decision sheet contains all five prompts. Both are individually
  printable. The last minor revision consolidated the sources onto one page.
- Script-level tests exercised supported-load boundaries, tier ordering, the
  approved fifteen-centimeter bonus logic and the simplified reaction model.
  No student build, destructive-load experiment, physical print, or actual
  competition supervision was performed. The model is not safety approval.

## Author review · November 30, 2026

- Added a dimensioned side and plan view, a worked clearance and cut-layout
  check, a matched-parts assembly procedure, a truss-versus-beam comparison,
  and a worked decision on scoring the base and bonus geometries. The
  [rules and coverage record](rules-and-coverage.md) documents the resources
  and season changes checked for this revision.
- Compiled the 17-page US Letter candidate in Docker through stable
  cross-references. Verified all fonts are embedded, checked the internal
  targets among 94 PDF links, and confirmed all 12 lesson and answer
  destination pairs. The final log had no overflowing boxes, missing
  glyphs, or unresolved references.
- Rendered every page in color and grayscale at 114 dpi and reviewed the
  page flow, calculations, figure labels, and worksheet space on screen.
  Shortened the table cells, combined the scoring and revision material
  on page 12, and moved a bearing label clear of the wall line. The final
  label adjustment changed only page 8 in the rendered comparison. The
  short last page carries the three supporting technical references.
- Checked the comparison table and keyboard answer reveal at desktop and
  390 px mobile widths. Verified three scoring scenarios in Chrome, ran
  the score and force model tests, and checked all 20 offline bundle
  entries against the manifest. Retained the prior preview PDF for the
  independent review, paper proof, and supervised bench test still due.

## Measured build evidence author review · November 30, 2026

- Added a 2027 Division B case using the two results from the national
  build clinic. Recomputed the reported rounded scores and compared
  the visible failure regions to the source. The diagram is an
  original schematic. The clinic's possible causes remain hypotheses.
  [Timestamped source checks](rules-and-coverage.md#national-build-clinic-evidence--november-30-2026)
- Compiled through stable cross-references. Rendered all 18 Letter
  pages in color and grayscale at 114 dpi. Checked 13 lesson and
  answer pairs, both worksheet destinations and all fonts. Left
  scoring and revision together on p. 12. Page 13 keeps the diagram,
  table and independent question together. The last page completes
  the source listings.
- Offline Chrome at 1150 and 390 px loaded the new diagram and its
  table. Verified keyboard answer reveal and three scoring cases.
  Verified the 21-member ZIP and generated a separate embedded
  offline edition with the reviewed PDF. Project tests passed.
- Archived under `private-resources/review-proofs/2027/boomilever-b/build-evidence-review-2026-11-30/`. The earlier proof and preview remain
  available. Our baseline's supervised load test, physical print and
  independent review remain deferred.

## Engineering revision · December 11, 2026

The staged build under `build/engineering` produced 18 US Letter pages
after two TeX passes without warnings. I checked the changed pages
8 and 9 at native size in the 92 dpi proofs. The page count was unchanged.
I checked embedded fonts, all 38 named PDF link destinations and the
web guide’s local anchors. Grayscale renders were checked programmatically
for dark marks on each changed page. I also inspected the diagram on page
8 in grayscale. No paper proof was printed.

The event’s Node checks passed. Chromium at 390 and 1280 CSS pixels
supported keyboard submission of the new exercise with no page overflow.
The five-trial model returned 1,260 at four full holds and 1,186.7 at three. Node checks include a threshold of 17/22 and both extreme cases. No loading or physical fit test was performed. This is an author check. It does not measure student outcomes.

## Visual, language, layout, and DfAM pilot · December 19, 2026

- Adopted the shared breakable monochrome-safe card components in
  `shared/guide-style.tex` and `shared/thermo-style.css` (`workedbox`,
  `thinkbox`, and labeled `calloutbox` cards for safety, rule checks,
  engineering models, and 3D-printing notes) and added square-root glyph
  mapping in `soso/guides/print_text.py`.
- Generated and registered two new conceptual illustrations with provenance
  recorded in `source/image-provenance.json`, `manifests/rights-inventory.json`,
  and `manifests/raster-masters.json`: full-bleed cover `boomilever-cover.png`
  (864 × 1152, grayscale contrast 20.1:1 top / 19.7:1 bottom against white
  typography) and wood/joinery study `boomilever-joints.png` (1344 × 756).
- Upgraded all five technical SVGs (`geometry-check.svg`, `force-path.svg`,
  `failure-signs.svg`, `baseline-datums.svg`, `boom-template-failures.svg`),
  adding explicit free-body member-force labels and clearing all text and
  leader collisions.
- Rewrote all 13 canonical lessons in clear student-facing language while
  preserving canonical IDs, worksheets (`boom-trial`, `boom-decision`),
  sources, 2027 Division B rules, and division-neutral compatibility for the
  four lessons imported by Boomilever C (`boom-fixture`, `boom-stability`,
  `boom-test`, `boom-revise`). Added explicit statics moment-balance and
  Euler column-buckling derivations with worked 15 kg calculations, balsa vs.
  basswood selection and bench-deflection stiffness testing, CA vs. PVA
  adhesive and lap/gusset joinery guidance, and shop-only PLA jig DfAM
  guidance linked to Print Lab models (`boom-pad-locator`,
  `boomilever-seat-spacer`).
- Compiled an isolated 23-page US Letter preview in Docker under
  `build/pilot-final/` (also compiling Boomilever C to verify the four
  imported lessons) with zero TeX diagnostics and passing link/pixel-hash
  checks; visually inspected every rendered page. Note: `boom-template-evidence`'s
  `Think it through` box currently lands at the top of page 18 right before
  the worksheets (candidate for a small spacing trim on the next pass).
  Previously approved `build/site/` outputs remain intact pending independent
  review, browser/keyboard QA, paper proofs, and supervised bench testing.
