# Document builder

The `make` command builds the toolchain image, compiles the PDFs and interactive readers, and exports the public site. GitHub Actions uses the same command. The build needs Make and Docker, not host Python or XeLaTeX.

The image uses the official Python/Debian base plus XeLaTeX, fonts, librsvg and pinned Python packages installed by uv. The uv binary is pinned to an official multi-architecture image digest; the existing requirements file remains the single dependency list. uv installs into the isolated image, so no host uv installation or extra virtual environment is required. Docker chooses the native architecture: arm64 on Apple Silicon, amd64 on typical Intel/AMD hosts. Unchanged layers are cached. The recipe deliberately favors ordinary packages over a custom minimal toolchain.

## Individual steps

When a document fails, the builder reports its event, command and the end of the failing log. Open the named file under `candidates/build-logs/` for the full event output. The same directory's `tex/` tree retains the native TeX transcript and individual compiler passes under the event's path. Exam references run two passes before their event-specific validators. Study and build guides run two to five passes to resolve page references and bookmarks.

The build prints its workspace capacity, worker count, and the start and duration of each command. Commands that run for more than 30 seconds report that they are still active and show the latest available XeLaTeX pass. The export reports file and image progress. On Pages, the diagnostic artifact includes the command reports and the export size report.

`make check` prints the start, result and elapsed time for each test group. Long tests report every 30 seconds while they run. Catalog and offline guide tests also print their individual test names.

From the repository root:

```sh
./build-container/build-image.sh
./build-container/run.sh "$PWD" ../soso-candidates-new
```

Both default to `soso-builder:development`. `run.sh` accepts a third argument to select an image and an optional fourth argument for the previous candidate tree. It requires a new output directory. `make` safely manages repeat builds in its own output directory, preserving the last successful output if a build fails. The default site preview is `build/site/`. Compilation mounts the source and any previous candidates read-only and runs offline, with temporary writable storage. Allow at least 2 GB for temporary build files, plus image storage.

`export_site.py` exports only reader-facing files selected by the build report: PDFs, HTML, supporting assets and license notices. Rules manuals, downloaded resources, source, logs and Git history are not exported. `make` runs the exporter inside Docker and uses host Python 3 for disk reporting and final asset links. The exporter mounts both `build-container/` and `soso/` read-only. The public workflow builds the link library from tracked records.

The export puts web images in `shared/images/`, using a descriptive stem and
the SHA-256 of the served image. Identical images share one URL. Links stay
relative so the preview works from disk and under the Pages repository URL.
Standalone and ZIP editions retain their own assets. The basalt thin section
and CERES map use one compact reading figure each, without shipping originals.
Basalt includes a boxed groundmass close-up; CERES retains both full maps and
legends.
For print, an explicit `print_max_edge_px` can request a separate full-field
derivative before PDF embedding; retain the original and proof the displayed
field and legend at final size.

The builder's pinned esbuild minifies release CSS and JavaScript without
bundling. The source and offline editions stay unchanged. GitHub Pages handles
HTTP gzip compression, so the export does not add `.gz` or `.br` copies.

The container builds the manifest’s `published_years`. Set `SOSO_BUILD_YEAR` to a year, a comma-separated list, `current` or `all` to override that selection. The first year in a list opens by default. With `all`, the newest year opens first. The build and export reports record the selected years, and the exporter checks them against the catalog.

On a Docker Desktop installation with around 4 GB of RAM, a cold build can
run out of memory while compiling the Rocks & Minerals binder. This command
uses a single worker and puts temporary work on disk.

```sh
SOSO_BUILD_JOBS=1 SOSO_BUILD_WORK_DISK=1 make
```

The temporary disk directory is removed when the runner exits. Build
diagnostics remain in the candidate output.

## What is rebuilt

`manifests/events.json` selects the event renderers. The runner builds PDFs/readers, the exam reference, catalogs and navigation; it also checks local dependencies and records logs, page counts, hashes and installed package versions under `candidates/`.

An event's input SHA-256 covers its registry entry, source files, referenced
originals and asset metadata, declared cross-event inputs, shared code and
styles, and the Docker platform image ID. BuildKit can update its
attestations without changing that platform image. The runner reuses output only when
the input key matches and the previous output files match their recorded
checksums. It still builds the catalog and checks the assembled site.
`SOSO_REBUILD_ALL=1 make` forces a cold event build. Fresh CI checkouts
build every event.

`build/candidates` is a disposable local cache. The source files and archived
review copies are stored separately. An existing cache can recreate a deleted
`build/site` through the exporter. Deleting the cache saves disk space and
makes the next `make` recompile all events. Temporary review builds can be
removed once the approved products and evidence are archived.

Export also reuses verified PDF and image derivatives from the previous
`build/site` and its adjacent `build/site-export.json`. Reuse requires
the same source bytes, encoder image and exporter code, and the same
photo treatment for the pixels used by that file. The exporter checks
the copied derivative against its previous digest and regenerates
missing or mismatched files. It always refreshes reader links, generated
manifests and the total site size. A missing previous site or cache report,
a changed encoder or exporter, and `SOSO_REBUILD_ALL=1` trigger a full
export. Cache records live in the adjacent export report.

This rebuilds documents from retained assets, not every asset from scratch. Keep canonical lessons, authored interactive runtime files, reader metadata, fonts, artwork and diagram masters. Compilation is not a substitute for scientific, rules, copyright or every-page visual review.

## Repeatability

Default builds use the moving `python:3.12-slim-trixie` tag and current Debian packages. They are not byte-reproducible: tooling, fonts and PDF metadata can change. Record and reuse the printed immutable image ID when comparing a release.

For a toolchain rebuild with fixed base inputs, resolve a real base-image digest and Debian snapshot timestamp, then run:

```sh
BASE_IMAGE='python:3.12-slim-trixie@sha256:ACTUAL_64_HEX_DIGEST' \
DEBIAN_SNAPSHOT='YYYYMMDDTHHMMSSZ' IMAGE_TAG='soso-builder:reviewed' \
./build-container/build-image.sh locked
```

The wrapper rejects these literal placeholders. This fixes the base and Debian repository date, but Python wheel hashes are not locked. Do not claim a byte-identical rebuild; compare rendered pages and text as well as hashes. Refresh dependencies deliberately and review the resulting documents.

## Publication images

The site exporter keeps canonical source images unchanged. Opaque photo/art assets explicitly selected by each event’s `photo_asset_globs` in `manifests/events.json` use WebP quality 90, method 6, only when smaller; PNG and transparent assets stay lossless. A 1600-pixel long-edge target serves typical high-density reading views; resizing must save at least 10%. PDF photographic raster streams are identified by decoded-pixel hashes of those source assets in the private build report. They use JPEG quality 90 with 4:4:4 color sampling; existing JPEGs remain unchanged unless oversampled. Selected photo/art images above 360 ppi can be resized to 300 ppi at their largest placement. Text, vectors, transparency and unselected raster art retain their original resolution and lossless encoding. PDF color-space references are retained; unusual sample depths and decode maps are left untouched. PDF derivatives come from the full-quality candidate, never the lossy web derivative. Both lossy compression and resizing discard detail: review identification features and enlargement-critical images at intended sizes. Published manifests describe resulting files, not source masters.

Use `make check CANDIDATES=build/candidates` to check the generated output and run the image/PDF regression fixtures inside the builder.

The adjacent `site-export.json` report records the exported byte count for each file, the total PDF bytes and the total site bytes. The exporter retains the report and fails before promoting a site above the [GitHub Pages site size limit](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). The report stays outside the published site.

Canonical photographic raster masters use lossless JPEG XL. `manifests/raster-masters.json` retains original hashes and decoded-pixel hashes; existing JPEGs are reversibly archived. `djxl` decodes only into disposable build caches and verifies the retained identities. Artwork uses distance 0 / effort 8; JPEG reconstruction uses effort 7. Web/PDF derivatives are generated independently. SVG and technical PNG sources remain unchanged.
