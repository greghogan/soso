# Hydraulics C author review · November 30, 2026

- Verified C67–C69 and compared the device rules with Division B. Reviewed
  the national trial and score-sheet listings, the entire trial clarification
  page, corrections, 2018–2027 national rule history and current local
  notices. The coverage record lists the missing workbook and unresolved
  farthest-battery term separately from the published scoring formula.
- The 21-page study guide has 19 lessons and an eight-question written
  rehearsal. It shares 11 foundational lessons with Division B and adds
  quantitative continuity, Bernoulli, Reynolds, straight-tube losses and
  settling. The worked case uses two actual settling experiments from
  Ashley et al. Table 5. Independently recomputed the example and rehearsal
  answers, including the apparent viscosity and its wall-only correction.
- The 16-page build guide uses nine shared device lessons and adds
  Division C field orientation, a quantified tube-route comparison,
  and a marked-battery dry rehearsal. The original calibration sheet
  is a separate printable page. The modeled mechanism and tube losses
  support test selection. Loaded motion, fit, leaks, battery trajectories,
  and field repeatability still require a prototype. Neither a bench trial
  nor student performance was measured.
- Updated page 4 of the four-page exam reference with a model-selection
  table and the terminal-speed and particle Reynolds equations. The first
  three pages match the previous preview at 130 dpi. From the index, four
  on-screen author cases reached the relevant page in one jump and produced
  the expected calculation or scoring decision in 4.0–31.5 seconds.
- Rendered 41 US Letter pages at 126 dpi in color and grayscale. Checked
  diagrams, table labels, the separate worksheet, answer destinations
  and printed return links. Selected scientific diagrams and dense pages
  were inspected close up. The final figure and data-table comparison
  changed only study pages 15–16. The shorter ending pages contain
  citations. Verified embedded fonts, 117 study links, 84 build links and
  18 exam reference links. XeLaTeX logs showed no overflow, missing glyph
  or unresolved reference diagnostics.
- Exercised both guides and the tube comparison in offline Chrome at
  1200 and 375 pixels with keyboard navigation. Verified fixed-flow and
  fixed-drop cases, high-Reynolds handling, reset, answer reveal, and
  standalone activity loading. Checked the three PDFs against the ZIP and
  verified its 32 payload files. Repository tests passed.
- The PDFs, offline ZIP, standalone HTML and audit records are archived
  under `private-resources/review-proofs/2027/hydraulics-c/`. The earlier
  preview reference is preserved separately. Site refresh remains batched.
  Paper and independent review remain deferred until the author pass across
  the full set is complete.

## Build guide proof · December 11, 2026

The isolated candidate retained 17 pages. Inspected every changed page at full 92 dpi rendering size, pages 5–10 and 12–13. Checked heading and figure placement, question and answer references, internal PDF page ranges and font embedding. The page 6 lever diagram was also checked in grayscale. The tube tests passed. Chromium at 320 and 1280 px gave the example pressure ratio of 3.54 and a modeled 0.19 N difference. The Virginia comparison ends before the standalone worksheet.

No apparatus was built, loaded or tested for leaks. Verify clearances with a full-size pattern. This author review covers the staged build guide. Release checks and independent review are separate.

A second reviewer checked the final changed pages, calculations and model tests. No unresolved issue was reported.

## Visual, language, layout, and DfAM pilot · December 19, 2026

- Inherited the upgraded shared semantic card layout, rule-accurate
  full-bleed isometric cover (`hyd-build-cover.svg`), conceptual mechanism
  close-up (`hydraulics-mechanism.png`), repaired technical SVGs, and 9
  rewritten shared build lessons from Hydraulics B, and rewrote the
  Division C build overrides (`hyd-fixture`, `hydc-routing`, `hydc-dry-run`)
  preserving all 13 canonical lesson IDs and source references.
- Added displayed Hagen–Poiseuille scaling ($\Delta p = 128 \mu L Q / \pi D^4$),
  hydrodynamic entrance-length ($L_e \approx 0.06\,\mathrm{Re}\,D$), and
  narrow Luer-barb minor-loss caveats alongside tubing wall-expansion
  trade-offs in `hydc-routing`.
- Compiled an isolated 22-page US Letter build-guide preview in Docker under
  `build/pilot-preview/` with zero missing glyphs or undefined references and
  passing link/pixel-hash checks; visually inspected all 22 rendered pages
  and re-verified every corrected SVG and bulleted card. Previously approved
  `build/site/` outputs remain intact pending independent review, browser QA,
  paper proofs, and physical bench testing.
