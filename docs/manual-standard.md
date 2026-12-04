# Manual production standard

Applies to all SOSO study/build manuals. The exam reference is a separate retrieval aid, with its own page limits; do not silently restyle or expand it.

## Audience and depth

Write for highly motivated Division B and C students and teams preparing to
compete for medals. Assume curiosity and ambition. Teach the prerequisites
explicitly, then develop the actual vocabulary, mechanisms, mathematics,
evidence, and exceptions. Define unfamiliar terms in context.
Show how an equation arises when that helps a student use or question it, and
walk through how real observations support (or fail to support) a conclusion.

A study guide is a coherent body of knowledge, not an abbreviated exam sheet.
Start with foundations, then develop the ideas with substantial explanations,
worked examples, real data or specimens, and progressively harder application.
Include useful depth even when it is not expressly listed in the competition
rules. Mark State/National scope and beyond-the-event enrichment accurately so
students know what is expected without hiding the interesting science. Let
the material determine the length; use navigation and good page layout, not
omissions or tiny type, to make a substantial guide usable. The exam reference
remains a compact retrieval tool within the verified allowance.

Name the quantity, observation, or decision in headings and prompts. Use
instructions that change how a student handles the specific task. Omit
generic reminders such as “start with the evidence” when the diagram,
question, or index already tells the reader what to examine.

Make lessons engaging through the work students get to do. Ask them to
predict a result, compare explanations, examine a real specimen or data set,
and defend a decision. Follow worked examples with unfamiliar cases that
require the same reasoning. Include demanding practice at the relevant
competition level and teach students to diagnose and correct the errors
that cost them time or points.

## Authoring contract

1. Keep scientific content in canonical lesson JSON; render print and web from that content. Retain stable lesson and answer IDs.
2. Each lesson needs a clear question or purpose, necessary prerequisite explanation, a concise mechanism or evidence account, and an independent question with explanatory feedback. Include worked examples where a procedure or quantitative relationship is being taught.
3. Prefer this adaptable sequence: purpose → explanation with relevant visual → modeled reasoning → independent attempt → separate explanatory answer. Revisit prior ideas through mixed questions later. Do not mechanically add every component to every lesson.
4. Questions should include recall, explanation, prediction, evidence interpretation and transfer, not only recognition. A wrong-answer explanation should address the likely misconception. Do not infer mastery from reading or a correct guess.
5. Scientific claims and uncertainty belong in captions when they change interpretation. Omit obvious disclaimers such as “not a photograph” or “not a map” for plainly schematic art. Retain scale, orientation, alternative-model and unmeasured-feature warnings when scientifically useful.
6. Every visual must have a teaching purpose. Insert a shared comparison figure once and refer back by stable link and printed page number. Repeat only when the second rendering adds a new annotation, scale, task or comparison, and document why.
7. Author review identifies rules coverage and sources. Read the actual current-year manual, the event’s complete official clarification entries and official corrections; a landing page or empty search result is not enough. Record checked dates and distinguish mandatory requirements, supervisor discretion, recommendations and our design choices. Search all active lesson, answer and interactive copies for superseded interpretations before release. Do not silently alter rules scope, safety constraints, or uncertain findings for cosmetic reasons.

## Build guide decisions

Show the device in a strong opening image, then use labeled mechanism and assembly views at the point of use. Show connections, clearances, the path a hand or cup must take, and which parts stay fixed. Keep cover art distinct from the drawings used to build or measure. Put the visual comparison close to the choice the student has to make.

Give serious alternatives the same treatment: what problem each solves, what can go wrong, how difficult it is to make and operate, what the rules actually disallow, and the smallest comparison that would justify keeping or rejecting it. Distinguish legal options from a preferred baseline. Use a compact side-by-side matrix for real tradeoffs and at least one worked test or team decision. A pictured device or simulation is not measured-performance evidence; explain specific limits where they affect a decision instead of repeating a blanket “untested” warning.

Give teams enough detail to reproduce the baseline and improve it. Include
materials, dimensions and tolerances, assembly sequence, calibration,
repeatable test procedures, and likely failure modes where they affect the
result. Give promising alternatives enough drawings, measurements, and
testing guidance for teams to compare them. Report bench results with test
conditions and observed variation when available. Identify the tests still
needed before teams can rely on a performance claim.

## Visual language

Use shared/guide-style.tex for print typography and semantic cues. Keep a small, labeled, monochrome-safe cue set: lightbulb for Think it through (reasoning), connected steps for Worked example (modeled steps), pencil for Try it (independent application), and open book with a return arrow for Review (retrieval across earlier material). Use only where the content performs that function. The canonical geometry in shared/learning-icons/generate.py generates genuine SVG artwork for web and matching native vector paths for print; do not substitute text characters or unrelated icon fonts. Retain the words, and inspect icons at their actual reading size. Do not decorate every paragraph.

Use a serif reading face and sans-serif navigation/captions. Body prose, narrow cells and captions are left-aligned with a ragged right edge. Avoid forced justification, stretched word spacing and discretionary splits like “s-pace.” Tables are for genuine comparisons or recording data, not narrative cards. A worksheet must be usable: put constant setup conditions in a form header, use a manageable set of labeled/unit-bearing columns for trial data, and allow real writing space. Decision logs need distinct before-test, after-test and decision areas. Pipes in prose and tiny inline underscores are not printable worksheets.

Generated artwork should match the polish of the strongest existing guide: coherent lighting and depth, credible anatomy and environmental relationships, purposeful composition, and no garbled labels or distracting empty framing. Inspect the actual pixels at source and final printed size. Regenerate weak artwork rather than disguising flaws with layout. Use generated scenes to explain context and mechanisms, never as evidence for organism identification. Recognition lessons need correctly identified, individually credited real photographs; where an event category spans species or appearances, show meaningful variation and explain which features persist and where a photograph cannot support certainty.

Follow [image-selection.md](image-selection.md) for comparative sourcing, diagnostic selection, provenance and final-size review of identification photographs.

For identification and interpretation, use enough examples and views to
teach the range students may encounter. Include orientation views,
diagnostic close-ups, scale, and likely look-alikes where they matter.
Explain what to compare and why the evidence supports the conclusion.
Give students a fresh example to identify or interpret on their own.

Cover text may sit directly on suitably dark image regions. Verify contrast at actual size and in grayscale; do not restore opaque panels by default. Reposition or simplify text before adding effects. Do not obscure scientifically important imagery. Do not stretch artwork differently in its two dimensions. Preserve source pixels. Decorative empty framing may be cropped through explicit reusable viewport metadata; inspect the full source and the cropped result so no explanatory feature is lost.

Keep headings with enough following content to establish the idea. Keep a question with its prompt and a figure with its caption. Avoid oversized keep-together blocks that leave excessive empty pages. Figure labels must be comfortably readable at 100% print size. Prefer measured block sizes or short heading-and-first-paragraph reservations over large fixed keep-together allowances. Audit unusually large empty page tails and explain intentional exceptions; never solve excess whitespace by shrinking readable type or cramming unrelated topics. Contact sheets locate outliers, but actual-size page inspection decides whether a layout works.

Use the printable area well. Give explanations, figures, comparisons, and
worked examples room to read, and preserve writing space where students
need it. Reflow awkward blank stretches so related material fits together.
In interactive guides, use wide screens for useful side-by-side comparisons
and reflow the same material in reading order on narrow screens. Keep
controls, visual evidence, and feedback near the question they help answer.
Check layout at desktop and mobile widths and test the activities with a
keyboard.

Scientific typography is semantic: chemistry indices must visibly sit below the baseline and powers above it, using explicit subscript/superscript layout rather than relying on a font’s Unicode appearance. Preserve element capitalization (CO is not Co). Validate both rendered appearance and extracted/searchable meaning; correct pasted Unicode alone does not establish correct visual positioning. Display multi-term scoring equations and substantial worked calculations on separate lines; use true fractions, absolute-value delimiters and named subscripts consistently. Do not invent missing rule definitions or denominator-zero behavior while reformatting.

Answers come after independent attempts. Place “Return to the lesson” after the explanation, with a functioning link and printed page reference. Keep navigation visually subordinate to content. Number each practice question and each answer separately using structural list items, not a run-on paragraph containing multiple numbers. Table-of-contents entries must distinguish destinations with repeated chapter names. Where a lesson intentionally continues after a page break, retain a useful continuation heading or running context rather than beginning with an unexplained fragment.

Keep atomic notation intact. Use an inline cipher token for a short symbol group; it renders as fixed-width, nonbreaking text in both web and PDF. Use aligned blocks for longer ciphertext and arithmetic columns, and wrap between complete groups rather than within them. Keep a number with its unit, intact band triplets or model IDs, and indexed chemical or mathematical labels together where they must be read as one. Use semantic math markup for whole expressions and allow deliberate breaks at meaningful operators. Do not make entire sentences nonbreaking or replace ordinary hyphens and spaces globally. Include a narrow-web and print proof with the token deliberately near a line edge.

## Reader orientation

Use the linked SOSO › year › event breadcrumb in guide and event headers. Each
segment points to the main catalog, the relevant catalog year, or the event page.
PDFs link to the public site; event-only offline editions keep their event link
local. Keep full-bleed PDF covers free of running navigation.

Keep project attribution (“Science Olympiad Study Omnibrary”), licensing
exceptions, and trademark independence in the project licensing notice.
Include project attribution and licensing in PDF properties, not in page text
or guide footers. Retain asset-specific credits and source notices.

Place the creator and rights credit for each borrowed photograph or figure
with its caption or immediately below the grouped plate in print and web.
Name the data source beside an original plot that uses external observations.
Inspect these placements in the rendered guide.

Include the shared “How to learn with this guide” introduction, explaining cue meanings, attempt-before-answer, self-explanation, later retrieval and mixed review. A study manual teaches; the exam reference helps retrieve already-understood material. Do not present either as a substitute for current official rules.

Follow [provenance.md](provenance.md) for canonical source records, generated attributions and text citations.

## Reader navigation and worksheets

Keep the catalog focused on division selection, search and direct resource
links. Check event names and lesson titles in search, and keep both lists
readable without scripts. Event pages lead with the available guides and
references. Place illustrations, comparisons and activities in the guides.

Use the shared viewer and reserve image dimensions before lazy loading.
Keep navigation controls in place as captions change. Fit the complete
figure within the available width and height, zoom its overlays with it,
and keep its caption and credit attached. Stack comparison panes on narrow
screens. Link each figure to its lesson. Use `field_comparisons` for paired
observations and give students enough evidence to recognize uncertainty.
Retain the original image alongside annotated views. Require independent
scale evidence before comparing physical sizes.

Put each record on a writable page with a named destination. Distinguish
required records, optional bonuses, practice sheets and drafts. Link official
forms where required. Keep the worksheet link near its label and let it wrap
below on narrow screens. Open the single-page PDF in a new tab, preserving
the reader's location. Remove the page number only on the extracted sheet.
Check units, writing space and cut lines at actual size. Test links from
the site, extracted ZIP and single-file reader without a network connection.

## Event resource coverage

Use the current rules, corrections, and clarifications for the guide's
division and season as the coverage baseline. Then work through the
current national event page and central score-sheet listings. Examine the
event handouts, templates, sample activities, worked demonstrations, and
scoring materials themselves. Trace technical claims to primary sources and
check important calculations against worked examples or measurements. Check
older resources and representative past tests for additional skills,
misconceptions, and useful examples without importing outdated rules. Treat
shop, career, inaccessible, or not-yet-published items separately rather than
implying they were reviewed.

### Design around the student's task

Start from representative released questions and answer keys, plus the current
rules and scoring guidance. Note the format, time budget when known, what is
in front of the student, what they must decide or produce, and where the
points are. Include both routine tasks and tasks that demand transfer or
discrimination. Don't assume one supervisor's format is universal or claim
that a question separates top teams without evidence.

Use the study guide to teach the reasoning and practice it on unfamiliar
examples. Use the exam reference to answer a particular question fast: put
high-value comparisons and decision aids together, then link to deeper facts.
Before release, run a timed walkthrough with the same materials and format
students would have. Record whether the page helped finish the answer, not
just whether the fact was findable. If students are not available, label it
an author walkthrough and use later student feedback to revise.

For build events, also search YouTube by event, division, and prior season.
Look for complete builds, design comparisons, and load tests or failed runs,
not just showcase results. Record the creator, season, division, and useful
timestamps once verified. Note what the video demonstrates versus what the
builder claims. Carry forward durable techniques, mechanisms, and test ideas.
Before recommending an adaptation, compare current and historical fixture
geometry, dimensions and tolerances, allowed materials, procedures, safety,
and scoring. Label old designs as historical; link and credit them instead
of copying plans or footage without permission.

Make the baseline design buildable and repeatable with ordinary hand tools.
Show the order of operations, simple jigs or alignment checks, which
dimensions need precision and which can vary, and when to check before glue
sets or parts become hard to adjust. At the relevant assembly step, offer a
printed alternative when a small part, jig, or track segment improves fit,
repeatability, or time. Keep a hand-built route to the same function. Compare
actual material, machine time, and hands-on work rather than assuming one
method costs less. Identify whether the part is a removable shop aid or stays
on the entry, and check the current event and tournament restrictions before
suggesting the latter. Specify fit checks, material and the reason for it;
give orientation, tolerances, and a small fit test when they matter. When
including CAD, provide editable examples and dimensions for student-designed
adaptation. Walk through cutting, assembly, adjustment, and test setup. Write
the guide before bench testing if needed, but distinguish a modeled proposal
from a physically constructed and tested build.

Keep a short dated coverage record for each event: the rule topic or resource,
where it is taught or practiced, where it is indexed for exam retrieval when
appropriate, and what is missing, superseded, or unverified. A topic name in a
table of contents is not enough: check whether the guide explains the idea
and gives the student a way to apply it. Check sample answers against primary
science before adapting them. Cite original sources and write original
lessons and practice rather than copying protected handouts or exams.

## Season comparisons

Compare event rules from the 2018 competition season onward. In each study
or build guide, briefly orient returning students to material changes since
the last verified season the event ran in that division. Put detailed,
sourced changes in a separate event history. Distinguish an event not running
from a missing source and record pandemic-format modifications separately
from national rules. Summarize changes in original prose, cite the relevant
seasons and sections, and keep the manuals in ignored private resources.

## Required production checks

Batch related research, lesson, figure, and layout changes before building a
candidate. Use individual-event builds for review where available.

- Validate canonical IDs, questions, answer anchors, sources and figure paths.
- Compile every changed PDF twice or until cross-references stabilize.
- Confirm embedded fonts, intended page size, link targets, no missing glyphs, no undefined references and no overflowing text.
- Render every page. Review covers, narrow tables, side-by-side explanations, page breaks, captions, questions, answer links, figure reuse and blank-space outliers. Review each page at readable size; contact sheets only locate patterns. Check graph-label collisions, equation baselines, continuation context and whether a student can actually write in worksheets.
- After implementation is frozen, obtain an independent review of all revised documents. Log findings and re-review changed pages after corrections; do not substitute the implementer’s compile check for that review.
- Check grayscale legibility and print at 100%; never rely on hue alone.
- Preserve original PDFs until the replacement passes. Record page counts, tested outputs and remaining limitations in a dated review.
- Regenerate affected web output and distribution bundles, then refresh the manifest and run project tests.
- Before claiming improved learning outcomes, test representative lessons with students. Record confusing questions, explanation quality and delayed recall. These design principles support learning; this manual's effectiveness is not experimentally established.

Evidence informing the learning sequence: Institute of Education Sciences, Organizing Instruction and Study to Improve Student Learning, https://ies.ed.gov/ncee/WWC/PracticeGuide/1 .

## Repository and publication boundary
Canonical content, editable assets, build tools and standards belong in the single `soso` repository. Generated static documents and reader-facing web outputs are build artifacts, not committed source. GitHub Actions deploys the generated site to Pages. Keep downloaded rules and other private references ignored and excluded from the build. Preserve prior history and backups; repository organization does not authorize their deletion. See series-structure-and-workflow.md.

## Canonical structured components
Thermodynamics worksheet records use `kind`, stable `id`, `title`, `purpose`, and `sections`. A section is `fields` or `table`; a field has a label and writing-line count, while a table specifies columns, proportional widths, row count and row height. Keep trial setup and decision logs reusable and linked from the lesson. The print renderer and accessible web output must represent the same fields.

Authored `display_equations` provide panel placement plus TeX and MathML representations of the same formula. Shared `math_notation.py` owns boundary-aware index notation; figures use explicit vertical positioning from that registry. Test both appearance and meaning. Practice questions and answers are arrays of distinct items. Do not reintroduce numeral-delimited prose.

For paired observations, assign both figures to the same `after_panel` and give
the lesson a `compare_figures` label. The print and web layouts show them
together; the learner should be told what feature to match. A print figure
can carry an explicit `detail` crop with normalized image bounds and a short
inset label. Keep the full view alongside the inset, record the modification
in provenance, and use `source_id` for the credited asset. Crops never change
the cached original.

For a competition binder, record its verified allocation, binding and
station-removal constraints in the event registry. A chosen print size or
page count for readability is a design decision, not a limit in the rules.

Covers share a hierarchy (event, year, manual kind and short learning purpose) without requiring identical artwork. Solar System uses atmospheric art; Thermodynamics study uses a conceptual calorimetry cutaway, while its build cover and exact teaching diagrams retain vector apparatus/process art. Cover apparatus must not imply a permitted competition design unless checked against that event’s rules. Cover treatment must not hide artwork or compete with the title.

## Exam references

Use `shared/exam-reference-style.tex`, based on the Solar System reference, for the
event masthead, page title and short orientation line, section rules, sans-serif
type, PDF license metadata, and numbered PDF page menu. The heading creates the
page destination. Retain event-specific topic links and mathematical or
identification conventions. Use left-aligned content in narrow columns and
never use accent color alone to mark a rule, hazard, or diagnostic distinction.

Keep paper dimensions, column layout, type size, and leading appropriate for
the verified event allowance. A one-sheet duplex reference should be compact;
a binder may use larger type and topic-specific pages. The printed titles,
page numbers and orientation cues must work without clicking. Compile and
check the actual allowance and clickable page destinations, then render and
review every page, including a grayscale pass. Do not spend reference space on
nonessential competition reminders.

For an open-length binder, maximize useful coverage without slowing station
lookup. Start with high-frequency formulas, distinctions and decision keys;
put deeper tables and diagnostic visual plates behind clear section labels.
Give each station task a predictable entry point (e.g., product or sensor,
specimen name or observable property) and a printed locator. For modular
binder inserts, use stable specimen names or tab labels instead of position
in the full document.
Keep the evidence and the cues needed to interpret it together on the page.
Use real images where recognition or interpretation is tested, with source,
date, scale, band mapping or orientation where material. Group lookalikes to
show the difference rather than adding photos for decoration. Make color
labels explicit; check both intended print color and grayscale.
Put image-specific source and license credits beside the corresponding
figure or immediately below a grouped plate.

Audit with a small set of representative station prompts. Start from the
printed index or a plausible open page and record the page turns, elapsed
lookup time and any detour before starting the problem. Test for both obvious
and ambiguous entry words. Use the observed bottlenecks to improve the
index or layout, not to remove useful indexed depth. Do not claim student
performance unless it was tested with students.

For the Rocks and Minerals binder, put methods and general knowledge first,
including hardness and how to interpret rock-forming processes. Follow with a
photo index grouped by the appearance shown. Color suggests candidates;
diagnostic properties decide between them. Print the exact roster name beside
each photo, link to that name digitally, and provide a complete name index
including entries without photographs. Do not substitute a lookalike photo or
infer test results from an image. Use as many exemplary photos as needed to
cover the forms, colors, textures and surfaces students could plausibly see
at a station. Choose the count from the visual properties, not a quota.
Captions say what changes and what still helps identify the specimen. Two
angles of one sample can explain a feature, but do not show variation across
specimens. Track missing appearances instead of filling gaps with weak or
misidentified examples.

Keep the photo finder selective: show representative appearances that are
useful as entry points, not a thumbnail of every photo. Use a second entry
only when its distinct appearance materially improves lookup. On specimen
sheets, distinguish typical and unusual appearances where a source supports
the judgment. State the scope: an appearance can be unusual even when the
specimen is common, and a collection photograph doesn't establish the odds
of seeing it at a tournament. Don't assign a rarity label without evidence.

Keep each specimen's core property reference on one duplex sheet. A lead photo
can be followed by a pair of readable comparison photos on the reverse. When
more photos or a larger view are needed, file clearly named duplex photo
supplements immediately behind that sheet. Don't shrink tables or diagnostic images to
fit a fixed count. Identify each side by specimen name and category, without
a season or binder page number that breaks when the sheet is moved. Use
stable specimen IDs for digital destinations. Front-load the best
clue and common lookalike, then use a consistent property-table order for
minerals and a class-appropriate order for rocks. Use actual tables for
individual binder entries: one property per row, with thin horizontal
rules and a vertical divider between the left-aligned labels and values.
Keep the grid readable in black and white. Leave spare space blank for
student notes instead of adding headings or ruled writing lines.
Keep source citations and
photo-specific credits on the sheet. Put season-specific eligibility and
competition instructions in the front matter so sheets can be reused when a
new roster is issued. Check that front matter takes an even number of pages,
every specimen starts on the front of a sheet, and every printed index name
can be found after inserting or removing other sheets.
