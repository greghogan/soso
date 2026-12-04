# Build and reader maintenance

Use the [command reference](commands.md) for normal operation. These notes
describe the scope of the changes and where future work belongs.

## From source to candidate

1. Event keys include declared companion inputs, build assets, compiler image and relevant shared sources. A second signature identifies each guide PDF, exam PDF and web product. Unclassified files stay in scope.
2. `plan` and `explain` resolve the current platform image and verify output hashes. Their size estimate is based on the last export. Only the final export knows its compressed size.
3. `soso/build/staging.py` selects source folders and original image blobs by edition and dependency. It excludes working copies, private material and virtual environments.
4. The container entry point coordinates compilation. Staging, product signatures, document inventories, installation and recovery have separate modules under `soso/build/`.
5. `storage` reports the output volume and directory totals. Build phases report free space. Selective cleanup can remove disposable products independently.
6. Installations keep the previous generation until staged checks pass. A marked interrupted promotion can be rolled back. Never point recovery at an unrelated directory.

## Rendering and reading

7. The edition command creates an isolated guide renderer. Context, content, notation, diagrams, HTML and LaTeX live under `soso/guides/`.
8. The lesson adapter validates required identities and retains event extensions. Authored JSON, references and canonical lesson and answer identifiers remain the editable sources.
9. Presentation rules are shared by output type. Registry labels, guide configuration and model links carry event differences.
10. Circuit Lab and Thermodynamics Division C exam references reuse explicitly named Division B source regions and separate C additions. Keep the division markers paired.
11. Render records supply ordered lesson identifiers, titles, figure descriptions and worksheet data. Catalog generation checks visible titles and order. Legacy renderers still have an HTML fallback.
12. One worksheet definition supplies the guide, interactive form and printable page. The separate worksheet master retains the checked footer guard. A separate TeX typesetting pass for detached sheets remains deferred.
13. Generated readers carry the common navigation shell. Offline compilation uses that shell directly and applies a fallback for raw pages.
14. The lesson parser handles class tokens, headings and insertion locations. Candidate and export checks share URL and responsive image parsing. Some older header transforms still operate on HTML strings.
15. Viewer controls share bounded panes and track image, zoom and comparison state. The regression check covers Roller Coaster B figures 11 and 12.
16. The shared reader script owns lesson search, answer controls, resets and menus. Scientific models keep their event-specific controls and calculation tests.
17. The catalog keeps year, division and search state in the URL. Its year breadcrumb works for a single season. A script-free page exposes every selected division.
18. The catalog, readers and site asset library use shared palette and type variables. The standalone inventory can also render without a linked stylesheet.
19. Browser coverage includes synthetic season transitions, the actual library, mobile and desktop views, and a representative packaged reader in both formats. This is sampled interactive coverage.

## Checks and workshop

20. Visual comparison inventories the full PDF set, including handouts. It aligns pages using destinations and text and generates review images for changed pages.
21. `verify` combines checks for hashes, site inventory, HTML links, citations, handouts, workshop files, reader behavior and public assets. Pick the checks needed for a particular build.
22. Reuse checks cover changed guide inputs, independent exams, damaged outputs and cache misses. Comparing a forced build to a restored build also exercises the generated catalog and offline packages.
23. `review-index` indexes local proofs without inferring approval. Retain independent findings in the ignored season folder. Keep implementation checks separate from reviewer findings.
24. `shared/print-lab/rebuild.py` targets a new directory. It creates STEP and STL candidates, fitted and exploded views, previews, overall dimensions and a version record. Optional slicing requires PrusaSlicer in the execution environment. Use the same version and profile when comparing estimates.
25. Production checks explicitly validate geometry and fits. The generator keeps model checks enabled even under optimized Python.
26. Four parts use the shared stock and clearance helpers. The workshop ZIP includes those helpers inside each dependent part folder.
27. `verified.json` records reviewed inputs and per-part dimensions, mass, quantity and time. Review changes in the model, source hashes, fit checks and slicing results before updating a baseline. Estimates do not demonstrate physical performance.
28. Collection profiles and worksheet instructions are season-specific. A future season needs authored assignments, plans, instructions and worksheets before it can supply curated workshop archives.

## Distribution and tooling

29. Both offline formats use the dependency compiler. ZIP creation streams binary members to disk and verifies member hashes. The self-contained HTML still embeds the required assets in memory.
30. An export records its candidate manifest digest. Packaging checks that identity when present. Older exports without a digest still require matching catalogs.
31. Image exceptions live in `build-container/image-policies.json`. Export cache identity includes the policy and encoder.
32. Asset setup uses a separate storage configuration module. Public and local library data selection are separate from site promotion.
33. The exporter deduplicates reader images and reports bytes saved. Public site accounting includes the library and the combined set of selected years.
34. Make keeps the common tasks short. The repository CLI supplies diagnosis, planning, preview, verification, comparison, recovery and packaging.
35. The event registry resolves season and division selection. Package filenames and catalog paths retain the edition year.
36. Test discovery separates source standards, builder tests, event tests, locked asset tests and generated-site suites. Interactive model checks run from their event directories.
37. The test suite includes failure paths for interrupted promotion, private data, cache corruption and optimized Python. Focused lint checks complement the executable tests.

The public asset library uses a tracked list of research links plus the
existing build inventories. Its [local counterpart](asset-storage.md#website-asset-library)
opens cached originals and shows availability. A public preview never needs
the private research catalog.

## Second pass across seven phases

The numbers below follow the second review. Verification evidence belongs
under `private-resources/review-proofs/<season>/`. Keep the candidate and
the previously approved site separate until review is complete.

### 1. Correctness and recovery

1. The PDF fingerprint includes guide HTML helpers used in shared rendering.
2. Exam builds include guide inputs that can supply diagrams or insets. A study edit can invalidate an exam.
3. Planning and compilation use the same edition and product decisions. Both check actual bytes.
4. A configured renderer must return its lesson manifest. Reuse restores that manifest for catalog finishing.
5. A site records the digest of its candidate inventory. Verification and packaging detect mismatched generations and changed files.
6. PDF comparison stages a fresh set of review images and lists documents needing attention. An unmarked directory is left alone.
7. Normal builds and library refreshes share the installation journal and recovery routine.
8. Default cleanup enumerates disposable outputs including the website. Asset eviction is a separate command.
9. Writers coordinate through the project lock. This includes previews, packages, comparisons, storage tools, workshop rebuilds and review indexing.

### 2. Build inputs, space and reuse

10. Staging starts from a list of public runtime directories and declared event inputs.
11. Checksums are evaluated before copying inputs. A cache hit restores finished files without copying the event source or its original photography.
12. Superseded editions can be recovered by input hash from a bounded local hard-link cache. Every restored output is checked.
13. Successful builds retain compact diagnostics by default. Failed runs retain detailed logs.
14. Per-edition image identities survive a cache hit. The renderer records figure dimensions for the reader.
15. Cached derivatives record the policy applicable to the source image. Policy changes invalidate affected outputs.
16. Large output and PDF inventories use streamed SHA-256 checks.
17. Long-running commands report free space before, during and after the work. There is no reserve threshold.
18. Plans report estimated additional peak space and distinguish earlier output measurements from a cold estimate.
19. Storage reporting accounts for allocated blocks and surviving hard links.

### 3. Guide production

20. A renderer composes content, illustration, HTML and TeX services around one edition context.
21. Guide specifications, chapters, lessons, panels, figures and worksheets have explicit representations.
22. Both renderers use the same chapter, panel and equation ordering helpers.
23. The layout record groups equations by panel and carries the ordered illustrations.
24. The document, introduction and reader header templates live under `soso/guides/templates/`.
25. Shared citation helpers resolve source names and archive URLs before format-specific escaping.
26. Guide specifications, identifiers, equation placement, worksheet grids and section types are validated before rendering.
27. Six specialized editions use the common guide runner and retain their event-specific interactive data steps. Solar System B retains its custom production routine and uses the common catalog finish.
28. A separate TeX job produces footer-free print forms directly from the worksheet definitions. Verification checks every named destination. If anti-aliasing differs, the text and its coordinates, drawing commands and unaliased render must all match.

### 4. Navigation and readers

29. A shared header transformation handles reader and model navigation. The export inserts library links only in the website.
30. HTML parsing locates elements by tag, attributes and class tokens. Edits preserve surrounding source, including nested markup and scripts.
31. A shared offline model script handles reset events, number bounds and control labels.
32. Catalog and asset filters share query normalization and browser-history handling.
33. The navigation stylesheet supplies common keyboard focus styling and small-screen model constraints.
34. Lesson metadata supplies the topic index. The catalog checks visible order and normalized titles, and can still read legacy HTML.
35. Browser tests check viewport overflow, document identity, control names, image alternatives, disclosures and reader focus.
36. The browser suite visits every exported event, guide and model page at phone and desktop sizes. It separately exercises figure navigation, worksheet tabs and packaged readers.

### 5. Assets and storage

37. Build, reading and generated records carry stable identifiers independent of presentation order.
38. Only allowlisted metadata in the tracked public reading selection is published. Repeated identical public records are collapsed. Private records remain separate.
39. Event links include year and slug. Reading records explicitly list their applicable editions.
40. Asset table rendering uses separate style and script sources. Local and public variants share the renderer.
41. The local verifier checks hard-link identity and identifies orphaned files. Cache eviction leaves unrecognized files alone.
42. AWS bucket setup and inspection live in a provider-specific module. The guided entry point coordinates configuration and provider selection.
43. Opt-in online checks checkpoint results in the cache. A freshness setting controls which URLs are revisited.

### 6. Engineering workshop

44. The workshop CLI builds an isolated Linux environment with pinned CAD, slicer and analysis tools. Runtime code has no network.
45. The comparator checks per-part and assembly solid count, area, volume, center and vertex positions. Mesh checks cover bounds, volume and sampled surface distances against the 0.025 mm export deflection. Sampling cannot prove exact equality.
46. The common plate and fit helpers are shipped alongside the 21 models that import the shared geometry module.
47. Workshop candidates include orthographic views, dimension lines and circular edge coordinates. The drawings supplement the STEP files.
48. Mating pins, bores and clearance trials share nominal dimensions and play values. Assembly checks cover fit and interference.
49. Each plan has conventional, first-print and full-set estimates. Prices are supplied by the operator and unknown costs remain empty. Slicing is a calculation only.

### 7. Release checks and review

50. The GitHub and GitLab release jobs invoke `scripts/verify-release.sh` after the public build.
51. Build, output, export, CAD and local review records are versioned. The review index records paths, sizes and digests and leaves approval unset.
52. The release checks run focused Ruff and mypy checks in Docker. Regression tests cover cache invalidation, destructive command boundaries, interrupted installs, HTML structure, integrity and cost calculations.

### Local verification on 2026-12-12

A separate 2027 build compiled 52 editions. Candidate production took 662.1 s
cold and 46.5 s with all 52 inputs reused on this machine. These observations
exclude the website export. The second export reused 584 verified derivatives.
The catalog regenerated without further changes.

The public and local variants passed verification. Chromium visited 219 HTML
pages per variant at both 390 and 1360 pixels. The final local site has 1,419
verified files, 11,663 local links and 621 distinct private library links.
The test runs covered 419 Python cases and 26 interactive model suites, plus
reader state, citation, browser, lint and selected static type checks.

The full comparison covered 2,241 pages across 152 PDFs. All pages matched
except for anti-aliasing in the three Electric Vehicle C print forms. The
signed distance log, bottle and return log and two-run card were rendered
at 144 dpi and visually inspected. Each has a clean footer, readable labels
and room to write. Text with positions, drawing commands and unaliased
renderings match the corresponding guide pages. All 60 worksheet checks and
all edition citation checks passed. The implementation record is separate
from independent reviewer findings.

The isolated workshop run regenerated 59 parts and 14 assemblies. The
largest sampled STL discrepancy was 0.01593 mm on the coaster return.
The mesh threshold uses the generator's 0.025 mm chordal deflection.
The STEP checks remained separate. The Linux slicer estimated 0.01 g
more for the wing rib template. Estimated times differed on 37 parts by
at most 16 seconds. The reviewed exports and published estimates were retained.
No physical print, competitive trial, live storage mutation or Pages deployment
was part of these checks. The comparison and slicing steps were rerun on
the regenerated solids after adjusting the surface comparison.

## Third pass across the production pipeline

### Output ownership and recovery

1. Make and the CLI honor the same build root for cleanup. Custom roots need a matching build marker.
2. The installer checks the full stage before moving any product. An interrupted swap rolls back. A committed swap finishes disposal of the old generation.
3. Candidate verification checks the complete inventory, including extra paths, duplicate rows, symbolic links, sizes and digests.
4. Cleanup and storage estimates share one list of generated products. The web preview carries its own ownership marker.
5. Every selected cleanup group is checked before removal. Unrecognized files outside those groups survive.
6. Site-only refresh and full builds share the installation journal. Site verification checks the exported inventory independently.
7. Visual comparisons, workshop changes, packaging and other writers acquire the project lock. Read-only planning remains available.
8. Cache eviction reports recovery options and keeps verification evidence outside the cache.

### Assets

9. Approved CAD exports and practice fixtures are addressed by checksum. Editable models, generation code and reviewed metadata remain versioned.
10. Both CI providers include approved generated objects in encrypted cache restoration and backup verification.
11. Selective fetch accepts edition, event, research and generated-product selections. It follows declared source dependencies before deduplication.
12. Resource records distinguish the reading, its representations, source locations and stored objects.
13. Local table rows retain distinct identifiers even when different readings share a publisher page or several files support the same reading.
14. Reviewed private selections generate the allowlisted public projection. Project checks detect stale representations.
15. Local trial receipts support a dry-run garbage collector. It protects prior objects, active trials, historical references and independent research.
16. Workshop promotion compares a sliced candidate with its authoring inputs and stored bytes. Approval and remote backup are separate actions.

### Reuse

17. The edition graph expands transitive dependencies once per edition and rejects cycles.
18. Shared consumers and product exclusions live in manifests/product-inputs.json. Unknown inputs remain dependencies.
19. The reuse planner distinguishes guide PDFs, exam references, web files, worksheets and generated diagrams. Event scripts retain responsibility for their own side products.
20. Restored readers start from captured HTML, scripts and styles before catalog navigation and workshop panels are applied.
21. A matching selection, finishing inputs and verified outputs allow reuse of the complete finished catalog.
22. Streaming hashes use a bounded per-process cache with file identity, size and modification checks.
23. PDF and web photo recognition share a pixel identity including the normalized color mode and raster dimensions.

### Manuals

24. The guide command and implementation live under soso/guides. Event-specific wrappers can still add custom readers and exercises.
25. Guide configuration and rendering state belong to one edition. The direct module command resolves an explicit registered slug and year.
26. Read-only mapping adapters retain authored extensions and validate lesson and worksheet identifiers.
27. The layout pass binds normalized figures, equations and panels before the two output renderers use them.
28. Shared templates include the reader contents and introductory controls. Dynamic values are escaped at the renderer boundary.
29. Eight event scripts now use the same exam compiler. Each keeps its own authored reference, page count, font requirements and navigation checks.
30. Worksheet downloads come from the dedicated footer-free typesetting pass. A stray footer or extra page fails the build.

### Season support

31. Edition and season records describe registered documents and workshop participation. Publication remains controlled by published_years and explicit overrides.
32. Rollover creates a draft outside the live registry. It leaves eligibility, trial status and rules allowances unset.
33. Season comparison reports event, document format, companion, reference allowance, workshop profile and lesson assignment differences.
34. Validation checks year labels, workshop coverage, model assignments, plan lessons and companion guides.
35. Packaging selects editions from the built catalog so a later change of publication defaults cannot redirect a collection.

### Workshop

36. Each plan has separate trial, hybrid and full print quantities. Conventional and purchased materials stay visible alongside estimated machine time.
37. The practice gauge and station models, their assembly checks and the guide read common interface dimensions. The neutral files ship with their supporting source.
38. Separate input and output checks govern part, assembly, preview and slicing reuse. The full option bypasses those decisions.
39. The comparator and exporter share a mesh deflection tolerance. The geometry review records solid and mesh differences separately.

### Release

40. Reader packaging shares portable navigation rules. Header edits preserve insertion order at equal offsets.
41. A candidate snapshot retains packaging code, templates, workshop products, metadata and licenses. Collections run in an isolated container and carry file checksums.
42. The release checks cover season validity, static types, browser controls and offline readers at phone and desktop widths. Visual comparison remains a separate review step.

### Verification on 12 December 2026

The 2027 build covered 52 editions. A clean source copy used the asset cache
with all 243 generated products absent from the source folders. Restoring
those products from the configured backup into an empty cache matched every
size and SHA-256. A local encrypted CI cache round trip recovered all 710
required objects. The Git working tree no longer carries the 213 workshop
exports or 30 practice STEP files. Editable source and the approved inventory
remain in the repository. A new checkout needs the configured backup to
restore generated files.

Candidate compilation took 490.4 seconds from scratch and 8.5 seconds on
an unchanged repeat. The output inventories matched except for the invocation
report. These timings exclude site export. A stylesheet-only Thermodynamics B
change took 11.8 seconds after a 52.6-second cold run. It reused three
document PDFs, a worksheet master and 15 diagrams. Updating the CAD packager
rebuilt one edition and reused 51. Both practice ZIPs remained byte-identical.

The full test run passed 443 Python tests, the reader state checks and
26 event scripts. Targeted tests covered the final workshop gallery and
cache reporting changes. Lint passed and static type checks covered 18
modules. Browser checks exercised 219 pages at each of 390 and 1360 pixels.
The release verification checked 1,419 exported files, 11,663 internal
links, 60 worksheets and citations for all 52 editions. The local library
has 623 available entries pointing to 621 distinct files. The public
library has 611 entries. These checks did not test live publisher availability.

The final comparison against the prior site covered 152 PDFs and 2,241
pages. Page order, text, links, dimensions, fonts, destinations and
bookmarks matched. Three Electric Vehicle C worksheets differed by at most
eight levels per color channel. Inspection of the distance log, push log
and two-run card found readable labels, intact rules and clear writing
space. All 16 workshop booklet pages were rendered and inspected after
correcting overflow. Each plan fits one page, including its bench notes.
The final package reproduced all 16 inspected renderings. Both offline
formats were packaged for Roller Coaster B.

The isolated CAD and slicing trial ran 190 jobs for 59 parts and 14
assemblies. No geometry change exceeded the comparison tolerances.
Regeneration changed the bytes of 210 of 213 corresponding exports.
The approved bytes were retained. No physical print, fit, competition
performance or independent rules review was performed. The review evidence
is stored locally under the 2027 implementation proofs. This run did not
publish a release.

## Fourth pass across the production pipeline

### Verification and recovery

1. The pre-push hook checks original and generated objects from the outgoing Git revision.
2. The candidate inventory rejects duplicate, omitted, extra and linked paths. Reuse checks the relevant bytes before copying. Release verification hashes the complete inventory.
3. Local library verification checks the expected digest as well as the recorded filesystem identity.
4. Workshop approval saves a recovery journal before replacing metadata. Recovery checks every old and new digest before rollback or completion.
5. Make and Python share project lock ownership records and report the host, process, operation and start time.
6. Build, cleanup and preview paths use shared marker and directory checks, with additional ownership checks for preview content.

### Builds and storage

7. A shared build plan resolves the products that the compiler and the command-line planner can reuse.
8. Catalog finishing has a separate input key. A packaging-only edit refreshes frozen Python files and the browser recipe on a catalog hit.
9. Product input rules exclude test-only interactive scripts. Event tests still run during verification.
10. Independent products can come from several retained edition revisions. Each source must pass its own checks.
11. Staging, restoration and site refresh prefer independent filesystem clones where available. Ordinary copies remain supported.
12. The monitor records free-space samples and observed peaks by phase. The plan also includes its estimate and the storage report includes Docker totals when available.
13. Single-document builds isolate a study guide, build guide or exam in a new directory and leave the installed site untouched.

### Assets

14. The release inventory parses object identities and combines duplicate hashes for CI and pre-push verification.
15. Private reading selections use content and copy identifiers with a migration path from legacy names.
16. Recovery can select research by year and event. Workshop selection uses the plans and revision for that year.
17. The recovery summary distinguishes recorded verification, source URLs, recipes, local-only entries and unknown cache objects.
18. Alias reconciliation previews obsolete generated links and requires a separate apply action.
19. Storage adapters share download, upload and verification entry points. Downloaded bytes are checked before installation.

### Guides and worksheets

20. Standalone source readers and explicit renderer entry points replace implicit renderer exports.
21. Nested authored guide records are immutable while retaining JSON serialization.
22. Print rendering separates text, figures, lessons and bibliography handling.
23. Web rendering separates elements, interactions, lessons and source presentation.
24. Worksheet records carry an ID, lesson, guide kind, title, status, link, destination and content digest through generation and verification.
25. The common exam compiler serves the compatible references. Custom references retain their separate commands and constraints.

### Readers and seasonal publishing

26. Catalog and event navigation use shared routes for home, year and companion links.
27. Reader edits target parsed elements and keep surrounding scripts and nested labels intact.
28. A web preview can reuse a matching worksheet from a verified local export. A changed definition suppresses the stale link.
29. The standalone writer streams the payload, encodes large binary files in chunks and checks for changes during packaging.
30. Browser tests select representatives for available features in each year. The Roller Coaster B figure regression remains an explicit check.
31. The season context groups editions and resolves the selected default year for catalog and collection generation.
32. A season can pin a reviewed workshop revision. Snapshot drafts reuse cache identities and keep design sources, model metadata and costs together.
33. The two-year fixture exercises catalog generation, export, asset links, offline ZIPs and single-file readers using the same slug in two years.
34. Season validation checks workshop plans, guide assignments, companion studies, practice files, model names and flight-log references.

### Workshop and release checks

35. CAD jobs key their inputs by the relevant tools and source files. Slicing includes the executable digest and package version.
36. Slice results are stored per part before aggregation. A shared assembly preview has a single producing job.
37. One calculation supplies the conventional, first-trial, hybrid and print-intensive estimates. Downloaded plans include the method records.
38. Releases preserve the browser recipe and record the actual packager image. The reproducibility check verifies deliverables and frozen release inputs independently of run diagnostics.

### Verification on 12 December 2026

The 2027 clean build compiled 52 editions. A later run reused all 52.
The cold and cached exports had identical bytes across 1,419 site files.
Two consecutive builds matched for 2,135 candidate and frozen input files
and all 1,419 site files on this toolchain. An isolated snapshot restored a
Thermodynamics B package from the revision's named paths in the cache.

The complete run passed 452 Python tests, the reader state suite and 26
event scripts. Nine focused release tests passed after adding coverage for
the self-referential inventory defect found during the repeat build.
Static checks passed for 26 typed modules. Chromium checked 219 event pages
at each of 390 and 1,360 pixels. The public and installed local sites passed
11,663 internal link checks, 60 worksheet checks and all 52 citation checks.
The public library contains 611 entries. The local library contains 623
entries resolving to 621 distinct local files.

The visual comparison covered 2,241 pages in 152 PDFs. Text, links, fonts,
page sizes, order, bookmarks and destinations matched. Pixel differences
affected all 15 Protein Modeling C study pages and all 22 Wright Stuff C
build pages. All 37 matched with antialiasing disabled. Individual page
inspection found readable labels, intact figures and tables, clear footers
and usable writing areas on the four flight-related worksheets. The 16
workshop booklet pages reproduced the previous inspected renderings at
144 dpi. Three single-document builds matched 58 full-build pages in text,
table of contents and pixels. A Thermodynamics B preview reused three forms.

The isolated workshop trial exercised 190 jobs, 59 parts and 14 assemblies.
Changing one part's slicing input scheduled one slice. No solid comparison
exceeded tolerance. The trial changed 210 of 213 product byte streams.
The approval and recovery tests used disposable copies. Approved products
were retained. Independent reviewer notes remain separate from these checks.
This run did not include physical printing, a new competition-rule review,
live storage transfers, external availability checks or deployment.

The complete run preceded the final use of the copy helper in the container
entry point and event cache. With the rebuilt image, a fresh two-edition
check of Anatomy and Physiology B and Thermodynamics B matched all eight
candidate PDFs across 100 pages in text, contents and 144 dpi rendering.
A subsequent one-edition build reused Thermodynamics B with no compilation
and matched all six PDFs across 62 pages. The full 52-edition run was not
repeated on that last image.

## Build isolation, reuse and release evidence

These follow-up changes preserve the default Make workflow. The detailed
flags and recovery commands are in [the command reference](commands.md).

### Build lifecycle

1. Select disk scratch for catalogs. Keep memory scratch available for a single edition.
2. Fingerprint orchestration scripts separately from the compiler platform image. Build the browser from the resolved compiler.
3. Use the local image and recipe for planning. Mark unknown compiler decisions as uncertain.
4. Freeze authored files and selected, verified objects in a temporary snapshot. Check for source changes before installing.
5. Separate staged production from installation. Preserve the installed generation during review.
6. Archive diagnostic files from failed attempts on the next run. Expose failure cleanup explicitly.
7. Record individual verification outcomes and the limits of the checks.

### Product reuse and storage

8. Narrow the dependencies of study guides, build guides, separate exam references, diagrams and printable sheets.
9. Declare shared consumers, known file roles and event-specific guide dependencies in `manifests/product-inputs.json`. Retain unknown inputs conservatively.
10. Recognize shared exam builders, including invocations with division arguments.
11. Stage generated files for the selected workshop assignments, model fit checks and event dependencies.
12. Retain pristine readers before adding navigation. Reuse verified finished readers with matching inputs and companions while refreshing the catalog.
13. Index archive reports once, then verify file inventories for eligible revisions.
14. Reuse digests across aliases and independent copies within a command. Check file identity and change times.
15. Allow the installer to discard candidates after a successful site installation.
16. Distinguish logical file sizes, allocated blocks, hard links, estimated reclaimable space, scratch usage and Docker totals.

### Code organization

17. Separate CLI parsing, command routing and output formatting.
18. Move event reuse, worker scheduling, progress logging and assembly helpers into the build package.
19. Separate PDF encoding, web image conversion, shared links and derivative caching. Include the encoder code and policies in the cache identity.
20. Use a shared immutable build context for selection and lifecycle options.
21. Provide machine-readable command outcomes and error details.
22. Enforce layer boundaries and check eager imports for cycles in the test suite.

### Asset lifecycle

23. Keep each content identity and its individual uses, including shared research representations.
24. Journal the two-file public projection and recover interrupted edits.
25. Expose provider-specific listing, verification and versioned retrieval capabilities.
26. Bind verification receipts to the destination, checksum and time. Report older receipts separately.
27. Apply the publication selection to encrypted CI caching and original recovery. Keep outgoing Git coverage independent.
28. Filter both website libraries by selected editions while keeping the public field allowlist.

### Readers and seasons

29. Give print and web renderers shared immutable lesson components for prose, lists, tables, questions, answers, sources and worksheets.
30. Apply structural edits to headers, questions, credits, assets and workshop insertions. Put the optional hero question in edition metadata.
31. Verify existing PDF bytes and source signatures before linking them in an isolated web preview.
32. Resolve pinned workshop revisions and allow a general worksheet collection template with seasonal overrides.
33. Test multi-year catalogs, shared slugs, retirements, renames, printed and interactive products, seasonal assets and offline packages.

### Workshop and release checks

34. Reuse verified measurement, dimension, geometry, documentation, material and kit outputs from earlier trials.
35. Retain matching STEP payloads and decoded previews when only metadata changed. Compare geometry independently and require an explicit record for reviewed changes.
36. Tie release checks to source, toolchain and export identities. Compare deliveries, record page review separately and check deployed files against the exported public hashes.

### Verification of the 36 changes on 12 December 2026

The first 2027 run built all 52 editions from a frozen snapshot. The
subsequent run used the same compiler platform and the same 710 asset
objects with updated orchestration. It reused every edition and refreshed
the catalog. Across the two runs, all 1,644 candidate delivery files had
identical hashes. The comparison excluded logs and runtime reports.
The candidate production steps took 697 and 27 seconds respectively.
Those measurements exclude the public export and verification steps.

The public release checks passed for 1,419 files, 11,663 local links,
60 worksheets, the workshop and citations for all 52 editions. The browser
checks exercised 219 pages at both 390 and 1,360 pixels. Both the existing
site and the separate local export passed the 621 asset link checks.
The Thermodynamics B preview matched all six PDF hashes and passed 315 link
checks. Packaging covered the build guides, worksheet collection, workshop
and a Roller Coaster B offline distribution and standalone reader.

The comparison rendered 2,241 pages in 152 PDFs at 144 dpi. Text, fonts,
page dimensions, links, bookmarks and destinations matched the installed
site. The 15 pages of the Protein Modeling C study guide and the 22 pages
of the Wright Stuff C build guide differed in antialiasing. All 37 matched
with antialiasing disabled. Individual inspection found no new clipping or
layout issues. The 16 workshop booklet pages matched the earlier renderings.

A separate CAD and slicing trial compared 73 STEP solids with no differences
outside tolerance. A repeat trial reused all 119 review jobs and all 18
delivery outputs, including the 16 kits. The original workshop assets and
installed site were retained. These checks did not include physical printing,
independent approval, live provider transfers or deployment.

After the release run, the deployment inventory was adjusted to exclude
only the root `.nojekyll` marker from HTTP checks. The export audit still
covers it. The 62 focused tests and lint passed. A loopback server served
the installed site and the verifier matched all 1,418 file hashes on the
first attempt. The public and local inventories had the same paths. The
full build was not repeated after this inventory adjustment.
