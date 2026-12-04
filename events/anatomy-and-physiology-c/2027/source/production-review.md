# Anatomy & Physiology C author review

Reviewed November 30, 2026. The study contains 72 lesson and station records,
42 specific to Division C and 30 shared with Division B. Five original
stations total 50 points and have a suggested pacing of 46 minutes.
The separate exam reference uses 9.25-point body type on both sides
of one US Letter sheet.

| Local candidate | Verified output |
| --- | --- |
| Study guide | 64 pages, 2,378,363 bytes, 446 links, and destinations for all 72 lessons and all 72 answers |
| Exam reference | 2 pages, 36,862 bytes, 8 links, and destinations for both sides |
| Offline ZIP | 28 members, 4,425,317 bytes |
| Single-file edition | 3 embedded HTML pages, both PDFs, 6,516,491 bytes |

## Evidence and lookup

- Page 8 plots selected NCHS NHANES 2011–2012 exhalation means with group
  sizes and measurement limits in the caption. Page 9 compares original
  modeled volume–time and flow–volume curves with labeled expiration and
  inspiration. Confirmed the model generator reproduces the source SVG
  byte for byte. [Observed data and method](../../../anatomy-and-physiology-b/2027/source/observations/README.md)
- Page 20 compares terminal ileum and colonic mucosa. Each image credit
  appears beneath its photo in the PDF and web study. The collection records
  lack scale bars, so students compare structures qualitatively. The
  original photos carry CC0 designations. Remote backup verification is
  pending with the Division B originals. [Rights inventory](../../../../manifests/rights-inventory.json)
- An author screen walkthrough found the discriminator for low FVC with
  preserved FEV₁/FVC and the secretin/CCK comparison on side 1. On side 2 it
  found the duct location that separates external compression from a stone
  in the common bile duct, the STAT response downstream of receptor binding,
  and the distinction between serial neutrophil troughs and leukemic lineage.
  The walkthrough did not measure time or involve a student team.
- The National lessons teach clinical reasoning with named examples of
  prevention, diagnostic evidence and treatment categories. The study uses
  case-level descriptions of immune enhancement and systemic inflammation.
  The clinical detail is uneven across conditions. A side-by-side clinical
  evidence exercise for each named disorder would extend this coverage.

## Production checks

- Compiled the separate study and reference in an isolated Docker run.
  Their final logs had no overfull boxes, missing glyphs, undefined
  references or font-size substitutions. Confirmed all pages are US Letter,
  all referenced fonts are embedded, and all lesson and answer anchors and
  reportable internal page links resolve.
- Rendered all 66 pages in color and grayscale at 112 dpi. Reviewed every
  study page at readable size and inspected the cover, diagnostic figures
  and tissue images in grayscale. Reviewed both exam sides in both modes.
  Corrected a split across a page turn and clarified two exam lookup labels.
  Raster comparison identified six changed study pages and one changed
  reference side after the last edit. Inspected all seven. The open space on
  p. 47 is for written answers to the final station.
- Headless Chrome checked the offline guide at 1,200 and 375 px. Keyboard
  controls opened and hid answers and opened narrow-screen contents. Local
  images loaded, and the single-file edition displayed both tissue
  photographs offline. The ZIP contains byte-identical reviewed PDFs.
- Repository tests, provenance and Git whitespace checks passed. Physical
  printing, independent review and a timed team attempt remain deferred.
  The reviewed candidates are in the private archive at
  `private-resources/review-proofs/2027/anatomy-and-physiology-c/author-review-2026-11-30/`.
  The site preview was kept in place during this pass.
