# Rocks and Minerals binder

General tables and reference methods come first, followed by the A–Z index,
diagnostic comparisons, and color photo finder. Print US Letter at actual
size, double-sided on the long edge. Keep the front matter together and file
the specimen sheets by name under Minerals and Rocks. Each named sheet has a
front and back and can be replaced without renumbering the binder. Use color
to shortlist possible names, not to identify a specimen by itself.

`specimen-properties/` stores the structured entries keyed to stable IDs
from `../specimens.json`. Refer to primary sources for each entry. Keep an
explicit null when a property is not recorded or not applicable; don't
substitute a guessed value. An observed appearance is distinct from a
reported test result.

Keep new sheet photos separate from the comparison stations. Add their
provenance and verified originals through the project image workflow, then
map the specimen ID to a list of records with a `source_id` and a short
`visible_clue` in `specimen-photo-sources.json`. Add its photographed
representative appearance to `color-index.json`; don't send every supplement
photo to the finder. Cover meaningful changes in habit,
color, texture and broken or weathered surfaces with no fixed photo count.
Set `"lead": true` when an added photo should precede the shared study-guide photos
in the binder. Leading photos keep their declared order.
Put a representative example on the front and the most useful alternative
on the back. Additional photos generate named duplex supplements directly
behind the specimen sheet. Print the core and supplements together if you
want both. Describe what is visible; don't add redundant views or substitute
an unverified image. When a source supports it, add an optional
`appearance_frequency` object with `label` (`common`, `uncommon` or
`rare`) and `source_url`. This describes the pictured form, not how
often it appears on tests.

An optional `crop_px` selects a panel from the decoded original in
`[left, top, right, bottom]` pixel bounds, measured from the upper left.
The last two numbers are coordinates, not width and height. Inspect the
actual crop and the rendered page; keep any needed scale bar or original
labels, and record the crop in provenance.

Print derivatives are generated before XeLaTeX. All uses of a photo share a
derivative sized to meet the largest pixel requirement across its fitted
placements. Ordinary placements target 220 ppi and comparison plates and
supplements target 280 ppi, with JPEG qualities 82 and 86 and 4:4:4 color
sampling. Oversampled authored crops use a 330 ppi target and lossless PNG
encoding after resizing. Crop coordinates apply to the stored pixel grid
before any EXIF display rotation. The builder retains applicable color profiles
and leaves verified originals in the cache. It merges identical PDF streams
after typesetting.
