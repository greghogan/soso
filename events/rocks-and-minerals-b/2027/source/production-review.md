# Production review · November 19, 2026

- Checked the current Division B manual (B41–B45), official clarification and correction pages. Independently compared all 127 diagnostic entries, 35 State/National-only flags and seven individually marked supplied-clue entries to the private manual. See [rules and coverage](rules-and-coverage.md).
- Built the candidate in Docker: 19-page US Letter study guide, eight-page US Letter binder reference, interactive study guide and specimen practice. Independent reviewers inspected all 27 PDF pages individually at 120 dpi, including the paired specimen views and the larger-type index, then rechecked the six pages changed by final spacing and alignment refinements. Confirmed 18 lesson and 18 answer destinations in the study PDF, with eight binder section/index destinations. The binder's hazard flags point readers to its safety instructions on the first page.
- Verified 18 interactive lessons, 127 searchable entries, 12 answer reveals and 15 local credited photographs. The interactive test exercises name/clue search, rock and scope filters, aliases, no-match feedback and reset without requiring network access. Answers and credits can open without JavaScript; all entries remain available as static HTML.
- Reviewed photo identity, teaching value, usage and credited rights separately. See [image selection](image-selection.md). Preserve the exact source renditions, and sync the 15 externally hosted source images to private asset storage before a clean CI rebuild. Published photos retain their per-item licensing.
- No physical print, final browser interaction or student learning outcomes were tested in this review.

## Expanded study edition · November 19, 2026

- Added ten lessons, including quantitative test interpretation, two scales of field evidence, named specimen comparisons, and a three-case transfer exercise. The US Letter study guide now has 32 pages with 28 lesson and 28 answer destinations, and 27 credited real photographs. The binder's event scope and specimen data did not change.
- Added 14 exact-source photographs. The interactive edition contains 16 photo stations and five evidence-only stations. The 127-entry specimen index now includes 25 illustrated entries and a photo filter that combines with scope, specimen type and keyword filters. Verified the filters and reset with the Node test, and checked the generated HTML for lazy images, accessible descriptions and local links.
- Compiled the targeted guide with the project Docker builder; confirmed embedded fonts, no reported compilation warnings or missing inputs, and checked printed-size comparison details in grayscale, including calcite cleavage, feldspar striations and bedding structures. Independent visual review inspected the 33-page pre-correction draft; identified a misleading batholith definition and a prompt that implied missing pictures, both corrected in the later 32-page build. Independent recheck of the 32-page target confirmed the corrected wording, legible diagnostic photo details and compact credits with author, source and license intact.
- No physical print, browser interaction or student trial was performed for this revision.

## Illustrated exam binder · November 19, 2026

- Preserved the 127-entry diagnostic core on pp. 1–8 and added nine visual comparison plates on pp. 9–17. The plates show the same 29 source photographs already cleared in the study/practice work. The binder gives a new comparative lookup task, including comparisons not visible at a single specimen index entry. Prints use the complete image frame without cropping or overlays. The existing final PDF export may resample and re-encode; creator, source link, and item-specific license travel with every photo.
- Recorded six direct lookup checks on final PDF annotations: metallic minerals, pale granular rocks, vesicular igneous rocks, aligned mica vs. gneissic banding, Clear quartz, and Graywacke. Main mineral/rock pages now name the type-specific evidence ranges and relevant photo plate numbers, and alternate names link to the actual entries. The visual plates never substitute appearance for a physical test.
- Local Docker candidate completed two XeLaTeX passes; 17 US Letter nonempty pages; navigation targets and all plate photo/source/license annotations verified; no overflow, missing glyphs, or undefined reference diagnostics. Rendered all pages in color and the atlas in grayscale; review included the final navigation, corrected decision headings, and photos from the original set. No physical print or timed student trial was performed in this pass.

## Full first-photo binder coverage · November 20, 2026

- Added 23 exact-source photos for the last 22 uncovered entries. The
  binder now has a real embedded photo on the front of all 127 sheets
  (84 minerals and related silica entries, 43 rocks). Sixteen entries
  have more than one photograph. This does not establish full coverage
  of the appearances a student could encounter.
- In the final export, checked new image credits and source links,
  placement by specimen name, and all front/back destinations. Reviewed
  44 affected specimen faces in color and grayscale, confirmed them
  pixel-identical after the finder layout change, and inspected all 12
  compact finder pages and the duplex setup page in both modes. The
  finder keeps the previous tile size and puts the UV comparison in
  its own lighting category. The 290-page US Letter export preserves
  double-sided specimen pairing.
- No physical print or timed student trial in this pass. Next photo
  needs are ordinary forms that differ meaningfully from the images
  already present and new examples for the hardest lookalike pairs.

### Five diagnostic specimen variants · 21 November 2026

Compared six downloadable candidates with the existing specimen photos in color and grayscale. Added pale common opal, well-defined siderite rhombs, black schorl, dark flint and massive soapstone to the backs of their individual sheets. The finer embedded grains in GeoDIL rutile 1574 did not add a useful contrast, and the intended museum zircon download was unavailable. No frequency claims or extra finder entries were added. The binder still has 290 pages and all 127 specimen fronts have photographs; 21 specimens now have multiple photographs. The 12 finder pages and duplex setup page are pixel-equivalent to the previous build. Verified all specimen link destinations, newly linked credits, updated duplex sheets in color and grayscale, and the full repository checks. No physical print or student test.

### Dark iron minerals · 21 November 2026

Added James St. John's earthy hematite and weathered Magnet Cove magnetite to the two specimen backs. The previous shiny rounded hematite and sharply shaped magnetite remain on the fronts and in the color finder. The interactive dark iron station now adds Rob Lavinsky's documented Utah martite and uses supplied streak and magnetic response to distinguish two similar shapes. Questions do not imply that the pictured specimens were tested. The accompanying printed study question explains preserved crystal outlines and mixed specimens. Verified original hashes and credits, PDF color/grayscale rendering, the three-image station's markup and delayed key, and all specimen navigation. The finder is pixel-identical. The binder remains 290 pages, with all 127 fronts photographed and 23 specimens now showing alternates; the study guide remains 32 pages. The full check passed after retrying a stalled, unrelated thermodynamics XML subprocess. No physical-print, student or browser interaction test.

## Rutile and zircon specimen backs · November 21, 2026

Compared the existing granular fronts with candidate views in color and
grayscale. Used Rob Lavinsky's exposed striated rutile prism at 287 effective
ppi, and Géry Parent's zircon-in-matrix photo at 300 effective ppi, in which
the projecting crystal remains visible in grayscale. Retained source
dimensions and checksums for the exact originals; the reader derivatives
carry separate CC BY-SA 3.0 credits. The GeoDIL rutile was already on the
front; it was not duplicated. Bahia needles and a smaller isolated zircon
were screened but not added. Show the contrast in habit without implying
color or a single photo suffices for identification.

Inspected rutile pp. 155–156 and zircon pp. 203–204. The 290-page binder
retains all named destinations and two-sided placement; 25 specimen fronts
now link to an alternate on the back. No color finder entry was added.
No physical print or student trial in this pass.

## Fibrous lookalikes: ulexite and satin-spar gypsum · November 21, 2026

The study guide (p. 7, explanation p. 27) contrasts image relay in a
suitably cut ulexite specimen with the reflected sheen of fibrous gypsum.
The prompt asks for an independent observation. It does not treat image
relay or sheen as proof, and expects supplied hardness or density rather
than an unsupervised test. The scanning electron micrograph explains what
the fibers look like on a prepared edge, not what students must see at a
station.

Compared two polished ulexite photographs and chose Dr Zoe Laughlin’s UCL
image because the large letters remain recognizable at the rendered
size, including in grayscale. The exact 600 × 600 JPEG remains under
CC BY-SA 4.0. Wang, Schrank and Jones’s two-panel gypsum figure is CC BY
4.0; the exact PMC JPEG matches the primary figure recovered from the
Europe PMC supplementary archive. It preserves both scale bars. The
larger Commons ulexite photo was not needed. Image credits and source
links are present in the study guide and on the named binder sheets.

The 290-page binder retains the same named destinations, duplex pairing,
and finder entries. Gypsum pp. 103–104 and ulexite pp. 193–194 give quick
discriminating properties on the front and a different appearance on the
back. That brings the alternate-photo count to 27; all 127 fronts retain
a lead photo. Checked the four specimen faces and the new lesson/answer
in color and grayscale. Scanned the 34-page study guide and verified the
study reader’s asset links, named PDF destinations, and stable binder
pagination. The study guide adds one lesson page and one short sources
continuation. No physical printing, browser interaction or student
trial in this pass.

### November 22: distinguish fluorite growth from breakage

The cubic lead is still the representative finder thumbnail. Compare the
Smithsonian's in-place fluorite octahedron on quartz (NMNH 137592) against
Darla Sondrol's documented GeoDIL 179 cleavage fragment. The source files
are the 6144 × 4096 collection original and 3040 × 2016 GeoDIL original
(the latter matched the catalog's published SHA-1), not guessed labels on
an isolated mineral or low-resolution previews. Both are individually
credited CC0. The paired examples teach why an octahedral outline alone
does not establish how the faces formed. The transfer question separates
halite's three perpendicular cleavage directions from fluorite's four
octahedral directions using supplied observations.

The new pair sits on the same reverse as the fluorite properties, not a
loose supplement. Calcite and halite also fit their two alternatives on
the reverse; images remain available without the four previously used
supplement pages. The binder is 286 pages with all 127 named duplex pairs.
Rendered visual review at reading size included both new photographs,
calcite and halite comparisons, and the lesson and answer. Verified in
color and grayscale on screen; not a physical print or student trial.

## Print file-size candidate · November 29, 2026

The 310-page export baseline is 75.0 MB. Two separate binder builds with
full-size input crops produced 58.3 MB at 220/280 ppi and 50.5 MB at
200/260 ppi before site export. The lower-density proof softened some fine
texture in the finder. The selected candidate retains 220 ppi for ordinary
placements and 280 ppi for comparisons and supplements. After resizing
three oversized crops with lossless PNG encoding and merging repeated PDF
streams, it is 52.6 MB before export and 49.7 MB after export. The
usual site exporter resizes one retained Oolitic Limestone image, which
still shows the concentric coatings and scale bar on p. 272.

Rendered all 310 pages for baseline comparison. Reviewed the photos on the
290 changed pages in color and compared diagnostic and high-difference
examples side by side at the same printed dimensions in color and
grayscale. Albite striations (p. 40), the historical Augite blades (p. 54)
and Labradorite's change in flash (p. 128) remain legible in their new
versions. Also checked sandstone and quartzite grain boundaries, garnet
schist foliation, tuff breccia clasts and the contrast between dark
hornblende surfaces.

The selected binder compiled twice. Its 310 US Letter pages contain the
same extracted text, 127 duplex specimen sheets, 12 supplement sheets,
785 named destinations and 2,434 link annotations. The largest photo-box
shift is under 0.3 pt. Verified embedded fonts and checked the second-pass
log for overflows, missing glyphs and unresolved references. The offline
site export contains 430 files and totals 154,022,663 bytes. The full
project checks passed against the staged candidate. The exact binder, its
prior preview baseline and the audits are retained locally under
`private-resources/review-proofs/2027/rocks-and-minerals-b/` for
independent review and a physical print proof.

## Author review · November 30, 2026

- Reviewed the Division B 2027 rules, full event FAQ block, corrections,
  supervisor workbook, current event links, 2026 sample activity and the
  Berkeley Invitational test and key. The [coverage record](rules-and-coverage.md)
  and [season history](season-history.md) identify current scope and older
  rules that no longer apply. The practice circuit awards 6 of 20 points
  for identification and gives each station a separate scoring explanation.
- The 42-page study guide now has 35 lesson and answer pairs. It adds the
  scaled Greywacke and Arkose comparison from IODP, metamorphic grade and
  protolith interpretation, and a scored four-station practice circuit with
  a vector cross-section. The enlarged companion activity has 26 stations,
  39 photo views and 127 searchable entries. Figure captions show creator
  and license before the practice answers open. Source links disclose the
  figures’ full identification and provenance when followed.
- The 310-page Letter binder has 32 front-matter pages, 127 duplex specimen
  sheets and 12 duplex photo supplements. All 785 named destinations still
  point to the same page as the local preview. Five new lead placements
  favor readable habit or hand-scale texture. Nessa Eull’s scaled Echo Lake
  Quartzite adds a checked example of misleading color spots. See the
  [127-entry photo review](specimen-photo-review.md) and [photo coverage](photo-coverage.md).
- Two XeLaTeX passes resolved cross-references. The study guide embeds 14
  fonts and exports 313 links. The binder embeds five fonts and exports
  2,436 links. Checked Letter paper, every lesson/answer link and named
  specimen position, adjacent image credits, width and grayscale. Rendered
  all 352 pages at 112 dpi for comparison. The 293 unchanged binder pages
  match the current local preview pixel for pixel. Viewed all 59 changed
  pages in color and grayscale and checked the scale bars, guide diagrams,
  cases and binder close-ups at readable size. Some method pages end
  earlier to keep the next comparison together. The last sources page ends
  after the last citation. No missing glyph, undefined reference or
  overfull-box diagnostic was found.
- Rebuilt the event web output and both offline packages. Chrome checked
  1200 px and 375 px viewports while offline, keyboard answer reveals and
  reset, name and alias filtering and embedded image loading. The
  ZIP (68 payload files plus its checksum manifest) contains byte-identical copies of the two reviewed PDFs.
  The PDFs are 8.51 MB and 50.03 MB after export. Repository checks passed.
- Timed author walkthrough using the finished PDF, starting at the printed
  section index or a plausible open page. Station D took 7 seconds and one
  turn from p. 1 to p. 5 to combine the 4.50 g/mL calculation with the
  tabular habit clue. The alternate name Clear quartz took 7 seconds and
  one turn from p. 1 to the named Rock Crystal sheet (PDF p. 163) to confirm
  Mohs 7 and curved fracture. The ambiguous pale quartz-rich rock took 10
  seconds and two turns from p. 2 through the rock index (p. 10) to the
  Quartzite sheet (PDF p. 285). The p. 10 comparison was sufficient for the
  first decision, and the sheet corroborated it. The author already knew
  the binder. These are screen-navigation timings.
- Physical print, independent review and student trials are deferred.

## CENIEH texture comparison (November 30, 2026)

Binder page 18 adds two registered CENIEH interior views with matching 1 mm
bars. The atlas index on page 2 links to the plate. The companion asks how
students would distinguish grain texture from the path of a fresh break.
The photographed specimens differ in grain size, and the records do not trace
their crack paths. The [source collection](https://doi.org/10.5281/zenodo.11198773)
and image-specific rights records identify each panel.

Compared all 310 candidate pages against the prior compilation at 120 ppi.
Only pages 2 and 18 changed. Inspected those pages in color and the new plate
in grayscale. Both diagnostic images are embedded at 330 ppi with lossless
compression. The candidate retains the prior destination names, links each
new image to its report panel and license, and retains all specimen sheets.
The source checks passed. The local site export matches the reviewed pages.
Offline Chrome checks at 1200 and 375 px loaded both comparison views,
verified the credits and opened the answer by keyboard. The Division C
landing page links to this binder and the separate supplement.
  Continue the photo search for a reusable fresh Bornite break and a matched
  scaled Quartz Sandstone/Quartzite fracture comparison. The reviewed PDFs
  and distribution packages are archived under the ignored review-proof
  directory. The existing preview is retained for the batched site refresh.

## Carbonate lookalikes (November 30, 2026)

The new plate on p. 20 pairs two composition-verified carbonates with
fine-grained limestone and dolostone from FHWA. The comparison distinguishes
roughness from visible crystals and explains why two fine-grained rocks can
require composition or a supplied reaction to separate them. The companion
adds one station with measured composition and one with illustrative acid
observations. The sources do not specify when the pictured faces were broken
or prepared. Individual image rights, rulers or scale bars, and provenance
stay with each photo. [Photo coverage](photo-coverage.md)

Two XeLaTeX passes produced a 312-page Letter binder. The plate takes the
front-matter slot previously used for personal tabs. Color finder pages
move by one page and the 127 named specimen starts stay on the same odd
pages. The author inspected pp. 2 and 20 in color and grayscale. The PDF audit
compared all 312 pages by content, checked p. 2's jump to the plate and both
source and license links for each image, and verified that the four embedded
images retain the source RGB pixels. The exported binder is 53.6 MB.

Both stations opened offline in Chrome at 1200 and 375 px in the site,
extracted ZIP, and standalone HTML. All four images loaded at their original
dimensions, and keyboard answer reveals and credits worked. The ZIP contains
the reviewed export PDFs. `make check` passed. Paper and student checks are
deferred. The archive for this review is
`private-resources/review-proofs/2027/rocks-and-minerals-b/carbonate-lookalikes-2026-11-30`.

