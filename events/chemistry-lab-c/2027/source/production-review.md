# Chemistry Lab C author review · November 30, 2026

Checked the local national manual C14–C15 and C73, the complete event FAQ
section and the 2027 corrections. Both topics have equal scoring weight.
Each participant may bring a separate duplex US Letter sheet. Reviewed two
released 2026 invitational tests and keys. The 2027 current-format sample
search remains open. [Rules and evidence](rules-and-coverage.md) ·
[2018–2027 comparison](season-history.md)

| Output | Verified scope |
| --- | --- |
| Study guide | 26 US Letter pages, 28 lesson and answer pairs and 6 interior figures. Pages 19–21 carry self-contained scored activities with room for calculations. The gases activity pairs with the Regional or State/National kinetics activity for a 50-point rehearsal. 205,221 bytes. |
| Exam reference | Four US Letter pages that form separate gases and kinetics duplex sheets. Checked the page menu, bookmarks, and allowable size and side count. 54,795 bytes. |
| Offline ZIP | 23 manifest-verified files, including both exact PDFs and the pressure-and-rate lab. 339,715 bytes. |
| Standalone reader | 4 local pages and 13 embedded assets. Both PDFs included. 796,801 bytes. |

- The two isolated Docker builds produced identical PDFs. Rendered all 30
  pages at 120 dpi in color and grayscale. Inspected each page in the color
  set and reviewed the full exam reference, quantitative exhibits and
  revised answer pages in grayscale. The last round corrected the Celsius
  subscript and kept the activity return links with their answers. Pages
  19–21 reserve the lower portion for written calculations. Page 26 holds
  the remaining bibliography. Final logs have no missing glyphs, overflow
  or unresolved references. Verified fonts, 28 two-way lesson/answer
  links, 13 source URLs and the four exam destinations.
- Verified the selected NOAA Mauna Loa means, NASA 2023–2024 Antarctic
  extrema, and Hutchinson et al. reported activation energies against their
  original sources. Recalculated the 96.04 kPa dry partial pressure,
  44.7 g/mol wet-collection case, and 26.1 kJ/mol rehearsal result.
  The two print sheets supported four author retrievals. Wet-gas pressure
  and the first-order law were on the fronts. Permanganate and Arrhenius
  energy took one flip on their respective sheets.
- Offline Chrome checks at 1200 and 375 pixels covered the lesson reader,
  numbered practice and answers, and the interactive's controls, keyboard
  answer reveal, reset and standalone playback. Doubling headspace lowered
  the 20-second pressure from 111.712 to 105.856 kPa at 298 K while preserving
  the modeled 23.64 µmol/s production rate. Project checks passed.
- Stored the proofs and validation records under `private-resources/review-proofs/2027/chemistry-lab-c/author-review-2026-11-30/`.
  Live bench and team timing are unmeasured. Independent and physical print
  review are deferred. The site preview refresh stays batched.

## Nitrogen pressure measurements · November 30, 2026

Pages 7–8 of the 27-page study guide use all 11 paired readings from John
Eix's nitrogen experiment. Page 23 gives the worked explanation. The first
ten settings give a dead-volume estimate of 4.16 mL, compared with 4.3 ±
0.3 mL measured separately. At 30 mL the observed absolute pressure was
174 kPa and the prediction was 188 kPa. The lesson asks students to check
this difference and choose a follow-up. The source does not establish its
cause. [Source measurements, Fig. 3](https://uwaterloo.ca/centre-advanced-science-education/news/different-way-do-gas-laws-part-1-pressure-volume)

Recalculated every plotted point, both inverse-pressure fits and the final
residual from the published rows. Inspected 26 changed PDF page renderings,
including the plot and table in grayscale. The three separately printable
rehearsals still have dedicated calculation space. The candidate and export
have identical changed renderings. The four exam-reference pages match the
prior rendering. All 28 lesson and answer links remain valid. Font embedding,
source links, page destinations and `make check` passed.

Tested the chart, raw table, MathML, source link and keyboard answer reveal
at 375 and 1200 px with Chrome offline in the preview, extracted ZIP and
standalone HTML. The ZIP's 24 manifest entries verify, and both PDFs match
the preview export. Paper and live student checks remain deferred. The
ignored author archive is `private-resources/review-proofs/2027/chemistry-lab-c/nitrogen-boyle-author-review-2026-11-30`.


Verify the figure and calculations from the repository with
`python3 events/chemistry-lab-c/2027/source/figures/generate-boyle-nitrogen.py`.
Add `--source-html PATH` to compare the transcription with the saved
Waterloo article, or `--output PATH` to regenerate the SVG.
The normal site build uses the checked-in SVG and does not need the saved article.
