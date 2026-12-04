# Build and publication commands

Run commands from the checkout root. `make` builds the local website, `make check`
runs the source tests, `make clean` removes the local site, and `make sync-assets`
runs the asset sync tool. See the [setup instructions](../README.md) for Docker,
original images and dependencies.

For finer control use `./scripts/soso` or `python3 -m soso`. Neither requires
installation of the project as a package. Try `./scripts/soso --help` or
`./scripts/soso build --help`.

## Which seasons appear on Pages?

The [event registry](../manifests/events.json) contains the authored editions.
Each edition has a unique event slug and competition year. A season history
in a lesson does not create a publishable edition. Keep old entries and their
authored sources when adding a new competition year.

- `"published_years": [2027]` publishes just 2027.
- `"published_years": [2027, 2028]` publishes both seasons and opens 2027 first.
- `"published_years": "all"` publishes every registered year and opens the newest.

List the default year first in the manifest or a command-line override.
The `current` override selects only the manifest’s default year.

A full build regenerates the top-level index from exactly the selected
editions. Old output directories never add years to it. A single year keeps
the existing catalog layout. Multiple years show year links and division
controls. Search applies to the selected year and division.
Changing years retains the division when available. All sections remain readable
without JavaScript. Event URLs keep the form `events/SLUG/YEAR/index.html`.
The year in the breadcrumb remains a link on event and guide pages even when
only one year is published. It opens the matching section of the index, such
as `#year-2027`. A link to `#year-2027-c` also selects Division C.

A normal push to main uses the committed configuration. To override that
selection for one deployment, run **Build and publish SOSO** on main in
GitHub Actions. The optional years input accepts a comma-separated list,
`current` or `all`. Leaving it blank uses the manifest. Each deployment
replaces the whole Pages site. Include every year you want to keep online.
A one-time override expires with the next configured deployment.

The build checks the staged file inventory, hashes, local links and anchors
before replacing the previous outputs. If a move fails, it tries to restore
the previous candidates, website and export report. A hard interruption or
failed rollback can leave `.previous` in place. Further builds stop so the
backup can be recovered.

## Local examples

```sh
./scripts/soso status
./scripts/soso plan --all-years --json
./scripts/soso build --year 2027
./scripts/soso build --all-years --preview
./scripts/soso build thermodynamics-b thermodynamics-c
./scripts/soso build --division B --exam
./scripts/soso build roller-coaster-b --web
./scripts/soso check
./scripts/soso verify --links --pdf
./scripts/soso clean --dry-run
```

Use repeated `--year` options or a comma-separated list for several seasons.
`SOSO_BUILD_YEAR=all make` also works. Unknown years and unmatched event
slugs fail before compilation. The plan reports the selected editions,
destination and cache availability. Compilation determines actual cache hits.

| Operation | Index and outputs |
| --- | --- |
| `make` or `soso build` | Replaces the local `build/site/index.html` and associated outputs for the selected seasons on success |
| Event, division, `--preview`, `--pdf` or `--exam` | Writes a separate `build/preview/site/index.html` with only the selected editions |
| `--web` | Builds interactive pages in `build/preview/web/` with the local Docker builder image. Links to earlier PDFs require matching source and file hashes. New or changed forms need a full build |
| `check`, `verify`, `plan`, `status`, `package` | Leaves the main index in place |

The PDF options build complete event editions and print paths to the requested
PDFs. `--exam` selects editions with a separate exam reference. Use `--force`
to bypass reuse or `--output PATH` to choose a separate build root. Use a new
directory or a prior SOSO output directory. Disk scratch is automatic for
catalogs. The builder can use its 4 GiB memory workspace for an explicit
single event and single year. Set SOSO_BUILD_WORK_DISK to 1 to force disk,
0 for memory, or auto for automatic selection.

`check` runs the shared source suite. Selectors narrow the event-specific
interactive tests. Add `--candidates build/candidates` for integration checks.
`verify` checks the exported file inventory and hashes. Add `--links` for
local HTML links and anchors, `--pdf` for compiled citations, or
`--visual BASELINE_DIRECTORY` to compare the exported pages with a prior site.
Check the resulting `comparison.json` and inspect changed pages individually.
Use `--root build/preview` to inspect a separate complete build.

Use `soso package offline` for all selected editions or add an event slug
to package only that event. The ordinary and single-file readers include
the year in each filename. The curated `guides`, `workshop` and `worksheets`
collections use an authored profile in `shared/print-lab/seasons.json` and
a worksheet template per season. Only 2027 has this material so far. Several
selected profiles produce separate year folders. Offline readers work for
any registered edition. See [distribution details](standalone.md).
`soso assets setup`, `fetch`, `sync` and `verify` delegate to the existing
[storage tools](asset-storage.md).

## Explicit deployment

```sh
./scripts/soso publish --all-years --dry-run
./scripts/soso publish --year 2027 --dry-run
```

Remove `--dry-run` to dispatch the remote main workflow through the authenticated
GitHub CLI. This requires the workflow with the years input to be on main.
It builds the remote commit. Local edits and generated files stay on this
computer. Normal build commands never dispatch a workflow. The Pages size
check applies to the combined export for every selected year.

## Disk space and recovery

`./scripts/soso storage` measures each build directory, the asset cache, the
Python environment and free space on the selected output volume. Directory
sizes are logical totals. Hard links, filesystem clones and Docker's storage
can make the change in free space different. `./scripts/soso doctor` checks
the local commands and the project lock. PrusaSlicer is optional.

The build monitor reports available space before a phase, once a minute
during long operations and on exit. There is no disk reserve or low-space
cutoff. The plan estimates peak additional space from previous outputs, or
from staged input size on a first build. The storage report estimates
reclaimable allocation, counting hard links only when all names are selected.
APFS clones, snapshots and Docker storage can affect the actual outcome.

```sh
./scripts/soso storage --json
./scripts/soso plan --year 2027
./scripts/soso explain roller-coaster-b --json
./scripts/soso clean --candidates --dry-run
./scripts/soso clean --previews --dry-run
./scripts/soso clean --packages --dry-run
```

Planning resolves the local platform image. A missing image or changed build recipe makes the prediction uncertain. The planner validates candidate
hashes, lists rebuild reasons, and reports the selected files' share of the
prior site. Shared files count once. A different compiler or source can
change the final size. The actual export checks its byte budget again after
adding the asset library. Use `--output` to inspect a particular build root.
An event plan targets a preview by default. An explanation targets the main cache.

Remove `--dry-run` to perform the selected cleanup. Removing the virtual
environment is separate, via `clean --venv`. Default cleanup includes `build/site`, its report, candidates and known disposable
folders. It never selects private research, the asset cache, interactive QA or
the environment. Use `make clean-assets DRY_RUN=1` to preview a separate
asset eviction, then `make clean-assets` to remove cached objects and recorded
library aliases. Other files in the private library stay intact. Check for
local-only originals before eviction. `./scripts/soso assets fetch` restores
available build inputs, approved generated products and recoverable research.
Refresh local site links with `./scripts/soso assets library` if needed.

The product cache keeps up to 512 MiB of superseded edition outputs. Set
`SOSO_PRODUCT_CACHE_MIB=0` to disable retention. This is a cap on reusable
output data. It has no effect on whether compilation starts. Use
`SOSO_KEEP_LOGS=1 make` for raw compiler logs on a successful build. Failed
builds retain diagnostic files.

For an interrupted promotion, check that the old build process has exited.
If it left an empty `.soso-build.lock` after a hard stop, remove that empty lock
only after confirming no other operation holds it. Run `./scripts/soso recover`
for a recognized `.previous/installing` record. Pass `--root` for another
build directory. Recovery restores the previous generation and leaves the
interrupted files under `.next/` for inspection. The next attempt archives logs and reports
in build/failures. Use ./scripts/soso clean --failures to clear that archive.

## Verification and local evidence

```sh
./scripts/soso verify --links --pdf --worksheets --workshop
./scripts/soso verify --browser
./scripts/soso compare /path/to/approved/site --root build/preview
./scripts/soso review-index --year 2027
```

Use the same edition selection on both sides of a visual comparison.
The report lists added, removed and moved pages as well as differences
in text, pictures, page sizes, links, fonts, bookmarks and destinations.
Open `comparison.html` and inspect each changed page. A successful run
does not confer visual approval. The review index links files under
`private-resources/review-proofs/YEAR/` without copying their contents.
It replaces only a previously generated index.

The worksheet check compares each detached handout against its named PDF
destination at 144 dpi and verifies an empty footer and a separate browser
tab. The workshop check reads model and profile hashes and estimate changes.
The optional browser command uses Playwright and Chromium. The release
workflow exercises the catalog, mobile and desktop readers and both package
formats. See [implementation and verification notes](refactoring.md).

## Workshop candidates and verification

```sh
./scripts/soso workshop build/workshop-trial --slice --price-per-kg 22
./scripts/soso verify --workshop
./scripts/soso verify --links --local-assets
./scripts/soso assets verify-links --max-age-hours 24
./scripts/check-browser.sh build
```

Choose a new output folder. Docker builds the CAD environment from
`build-container/Workshop.Dockerfile` using Linux x86-64 to accommodate
the pinned OpenCascade wheel. Docker Desktop may use emulation on ARM.
Only the workshop input folder and output folder are mounted during
generation. The generation container has no network. The approved models,
slicer profile and verification baseline stay in place.

Inspect `candidate/geometry.json`, `dimensions/`, `materials.json`,
`generated-assets.json` and `versions.json` inside the trial. Surface
comparison samples vertices and triangle centers in both directions.
Circular annotations use model XY coordinates in mm. The companion JSON
lists all detected horizontal circular edges, including edges omitted from
the abbreviated drawing legend. A circular edge can be a boss, bore or recess.
Use the actual design and measured hardware for fit decisions.

The illustrative price is in the currency you use for a kilogram of filament.
Each plan compares zero prints, the first trial print and the full proposed
set. Purchased hardware, assembly time without a measured value and cost
without a supplied price remain unknown. Without `--slice`, material estimates
come from the existing slicing baseline. With it, PrusaSlicer runs inside
the container. Printer instructions are temporary. New files enter the cache
and remain separate from approved workshop assets.

Public link checks contact external sources only on request. A local report
resumes after interruption. Set the age to zero for a fresh check. HTTP
failures can reflect an origin's handling of HEAD requests. Review them
before changing source links.

## Working with editions

~~~sh
./scripts/soso season validate 2027
./scripts/soso season create 2028 --from 2027
./scripts/soso season diff 2028 --from 2027
python3 -m soso.guides render thermodynamics-b 2027 --web-only
~~~

Creation writes an unpublished draft to manifests/drafts. It carries forward
identity and source pointers. Eligibility, trial status, reference limits
and workshop assignments require a new review. Supply the new authored
sources, review each entry in the draft, and register the reviewed entries
in manifests/events.json with the matching season and lesson profiles in
shared/print-lab. Diff and validate operate on registered editions. Change
published_years separately. A single configured year retains its navigation.

The direct guide command writes under build/direct and uses the local Python
environment. The normal build and isolated web preview use Docker. The
registry continues to run event-specific scripts where needed. The separate
exam reference has its own compiler and source text.

## Output ownership and reuse

Use BUILD_DIR with make clean, or pass --root to the clean subcommand. A
custom build directory must carry the build marker. Preview the action
with DRY_RUN=1 or --dry-run. Clean preflights every selected group before
removing anything. Resolve a recorded interruption with the recover command.

The compiler fingerprints shared and edition-specific inputs using
manifests/product-inputs.json. Unknown source files invalidate all products.
The candidate tree stores unmodified reader inputs, worksheet masters,
diagrams and a release snapshot under build-logs. Keep those together with
the output manifest. The packager verifies the site and candidates, runs
from the captured source in the offline browser container, and writes
checksums beside the collections. Build a fresh candidate tree for an
older site that lacks a snapshot.

## Reviewing workshop changes

~~~sh
./scripts/soso workshop build/fit-trial --slice
./scripts/soso assets promote build/fit-trial/candidate
~~~

Use --full on the workshop command for independent regeneration. Unchanged
jobs otherwise reuse their verified outputs. Estimates distinguish a single
fit trial from the hybrid quantities and the complete print set. Unmeasured
waste and purchased materials have no cost assigned. Review the generated
drawings, geometry, slicer differences, assemblies and trial report before
using --reviewed on the promotion command. The default command only reports
the proposed changes. Promotion updates local approval metadata. A separate
assets sync --generated backs up newly approved objects.

## Individual documents and reproducibility

Use a single registered event and document to check a PDF without replacing
the site, its catalog, or approved files. These commands produce a new
directory with a PDF, logs and an inventory. Choose a new output directory
for another attempt. Keep the exam reference separate from the lesson guides.

```sh
./scripts/soso build thermodynamics-b --document build --output build/documents/thermo-test
./scripts/soso build anatomy-and-physiology-b --document exam --output build/documents/anatomy-test
./scripts/soso build chemistry-lab-c --document study --output build/documents/chemistry-test
```

Web previews reuse a printable form when its content record and exported
file checksum still match. A new or edited form needs a full build to
produce its current printable PDF.

Use `./scripts/soso storage` to see available space, cleanup estimates,
Docker's system-wide storage report when available, and the most recent
build's observed free space by phase. The monitor samples every four seconds.
Other activity on the volume can affect those readings. Volumes with file
cloning or snapshots can reclaim fewer bytes than the file totals suggest.
These observations impose no free-space reserve. The normal build cleanup
removes the local site and these observations. Asset eviction remains explicit.

Use `./scripts/check-reproducibility.py FIRST_ROOT SECOND_ROOT` on two build
directories from the same source, toolchain and selection. Each needs a
candidates directory. For a release check include the same kind of site
in both directories. It verifies the inventories, compiler identity, selected
editions, deliverables and frozen package inputs. Run logs and timing reports
are expected to vary. The comparison does not grant visual approval.

## Preserving a workshop when a season changes

`./scripts/soso season snapshot 2027` prepares a review draft under
`build/revisions/2027`. It leaves the active design and the approved asset
inventory unchanged. Review the draft before cleaning the build directory.
To activate a reviewed draft, add its revision directory under
`shared/print-lab/revisions/`, merge its generated asset rows into
`manifests/generated-assets.json`, and update the corresponding year's
profile in `shared/print-lab/seasons.json` with the proposed revision.
Keep the existing records for all other years and working designs.
The new paths reference existing cache objects by digest. No new copy of a
mesh, solid or preview is needed. Check each affected season with
`./scripts/soso season validate YEAR` and build it before publication.
The live CAD tools operate on the current designs. The historical catalog,
packages and lesson panels read the selected revision.

## Stage a site for review

A normal `make` still builds, checks and installs the selected editions. To
inspect them before installation, use the following sequence.

```sh
./scripts/soso build --stage-only
./scripts/soso verify --root build/.next --links --pdf --worksheets --visual build/site
./scripts/soso install
```

Open `build/.next/site/index.html` before installing. The comparison is at
`build/staged-review/comparison.html`. Store notes outside generated
directories. To check recorded observations, copy the generated
`page-review/review-template.json` to a private review folder, enter the
reviewer and observations for each listed page, then repeat verification
with `--review-record PATH`. Each entry binds the observations to both
versions of the PDF. Equal rendering with antialiasing disabled is a clue
for inspection. A changed page still needs review.

The installer checks the source fingerprint, export, candidates and links.
It leaves the last installed site available on failure. To discard a
pending stage, use `./scripts/soso clean --staged`. For an alternate output,
pass the build directory to `build --output` and to `install --root`.

Use `./scripts/soso build --site-only` to keep the site and its adjacent
report after verification and installation. This also works with
`--stage-only`. Removing candidates saves local storage and gives up
their future reuse and offline packaging. The separate asset cache stays
available. Use `make clean` to remove local website outputs and
`make clean-assets` only for intentional cache eviction.

`build`, `install`, `plan`, `explain` and `verify` accept `--json`.
For verification, `--evidence PATH` writes a new file containing per-check
outcomes even when a check fails. Use a path outside the staged products.
`./scripts/verify-release.sh` runs the public release checks, stores
`release-verification.json` and prepares a hash inventory for Pages.
The export audit includes the root `.nojekyll` configuration file. The
deployment check skips that marker and checks every public file.
Set `SOSO_COMPARE_BUILD` to another complete build from the same inputs
to add an exact reproducibility check. A deployment can also be checked
with `python3 scripts/verify-deployment.py build/deployment-files.json --url URL`.
This reads the public files over the network.

## Repeat a workshop trial

```sh
./scripts/soso workshop build/fit-first --slice
./scripts/soso workshop build/fit-second --slice --previous build/fit-first/candidate
```

Open the second candidate's `review.html` for paired previews, geometry
and material comparisons. The `kits` directory holds trial packages by plan.
`review-jobs.json` and `delivery.json` identify reused files and their
dependencies. An unsliced trial labels estimates as coming from the
approved baseline. Use `--full` to bypass reuse.

A geometry change requires a separate review record. Copy
`review-template.json` to a private location, name the reviewer, give a
reason for each change and record any actual physical tests. Pass the
record to `assets promote CANDIDATE --approval PATH` to check the trial.
Only the additional `--reviewed` flag applies the reviewed updates.
Keep the record and trial together until the review is complete.
