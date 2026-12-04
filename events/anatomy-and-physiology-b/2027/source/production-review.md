# Anatomy & Physiology B author review

Reviewed November 30, 2026. The study guide includes 38 lesson or station
records. Four original stations take 30 minutes at their suggested pacing
and offer 34 points. The separate reference uses 10-point body type on
both sides of one US Letter sheet.

| Local candidate | Verified output |
| --- | --- |
| Study guide | 36 pages, 2,243,889 bytes, 244 links and separate destinations for all 38 lesson and answer records |
| Exam reference | 2 US Letter pages, 34,276 bytes, 8 links and a working page menu |
| Offline ZIP | 25 members, 4,255,524 bytes |
| Single-file edition | 3 embedded web pages, both PDFs, 6,147,219 bytes |

## Evidence and lookup

The study guide plots two observed cumulative exhalation means from NCHS
NHANES 2011–2012 on p. 7. Published summary values and graph coordinates
come from different computations. The six-second graph endpoint can be
short of the full forced vital capacity. The groups are intentionally
selected and unweighted. [Data and method](observations/README.md)

The p. 14 micrographs show terminal ileal villi cut across their long axes
and a separate colonic goblet-cell detail. Both source JPEGs match the
published Wikimedia SHA-1 and local SHA-256 records. Source magnification
or a scale bar was unavailable, so the comparison is qualitative. Image
credit appears below each print and web photo. Remote original-backup
verification remains pending. [Image rights inventory](../../../../manifests/rights-inventory.json)

An author screen lookup used the reference to select total lung capacity
as the discriminating measurement for a low-FVC example, distinguish
mucosal crypts from villi, trace chylomicrons to lacteals and classify an
immune-complex example. The first three checks landed on side 1 and the last
on side 2. A separate lookup placed digestive interventions under digestive
patterns. These checks did not measure team timing.

## Production checks

- Both candidates compiled at least twice in isolated Docker. Exam
  navigation, PDF page size and embedded fonts passed. Final logs had no
  overfull boxes, missing glyphs, undefined references or font-size substitutions.
- Rendered all 38 pages in color and grayscale. Inspected the study pages
  at readable size, the cover and diagnostic figures in grayscale, and
  both exam sides in color and grayscale. Corrected diagram-label
  collisions, then kept two complete stations per page on pp. 26–27.
  Rechecked changed pages and the revised answer return on p. 32.
- Headless Chrome checked 1,200 px and 375 px widths with the network
  disabled. Tested keyboard answer disclosure and hiding, the narrow
  contents toggle, local image loading, and the embedded histology images
  in the single-file edition. Verified that the ZIP includes the same PDFs
  as the reviewed candidate.
- `make check`, the provenance check and Git whitespace checks passed.
- Physical printing, independent review and a full timed team attempt stay
  deferred. The reviewed files are in the private proof archive at
  `private-resources/review-proofs/2027/anatomy-and-physiology-b/author-review-2026-11-30/`.
  No preview refresh or publication occurred during this pass.
