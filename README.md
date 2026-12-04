# SOSO

Editable sources and build tools for the SOSO Study Omnibrary. One repository builds the PDFs, interactive guides and GitHub Pages website; generated documents are not committed.

Use the [2027 build comparisons](docs/2027-backlog.md#build-proposals) to plan trials and the [printing guide](shared/print-lab/README.md) to adapt the workshop models.

Use the [collection packager](docs/standalone.md#rebuild-the-2027-collections) after a normal build to recreate the guide, worksheet, workshop and offline downloads.

## Authoring

`manifests/events.json` selects event/year renderers and outputs; see `docs/series-structure-and-workflow.md` to add an event.

The [2027 open research list](docs/2027-backlog.md) tracks outstanding source searches. Each event’s coverage and production review record its remaining workshop and verification work.

- `events/<event>/2027/source/`: canonical lessons, citations, diagrams/renderer code and event metadata.
- `events/<event>/2027/assets/`: retained source artwork and vector masters. A PDF here can be a diagram input, not a finished manual.
- Thermodynamics and Water Quality interactive HTML/JS/CSS: `source/interactives/runtime/`; Solar reader metadata: `source/reader-metadata/`.
- `shared/`: notation, print styles and common renderers. `scripts/`: contributor commands. `soso/`: asset and site implementation. `tests/`: tooling checks.
- `manifests/`: event registry, asset hashes, and provenance.
- `docs/manual-standard.md`: authoring and reader conventions. `manifests/rights-inventory.json`: item-level publication review status.

Edit the canonical event sources. Rebuild web pages and guide PDFs from those sources.

See [reader navigation and worksheets](docs/manual-standard.md#reader-navigation-and-worksheets) and [2027 verification limits](docs/2027-backlog.md#production-checks-and-limits).

## Build and publish

From this repository, with Make and uv installed and Docker running:

```sh
./scripts/asset_fetch.py --build-only  # First checkout, or when the build manifest changes
make
```

Asset fetch uses the local cache first and verifies every downloaded original.
A fresh checkout needs the configured backup for approved CAD exports and practice fixtures.
See [asset storage](docs/asset-storage.md) for backup setup and public-only fetch. For one event’s web preview use `./scripts/build_web.py EVENT`; see [offline distributions](docs/standalone.md) for standalone HTML and ZIPs.

Independent events build in parallel with at most three workers (also capped by available CPUs and container memory, budgeting 1 GiB per worker). Each event’s steps remain sequential. Use `SOSO_BUILD_JOBS=1 make` for a serial build, or set another positive worker limit. Command timings are recorded in `build/candidates/build-report.json`.

Open `build/site/index.html` directly to preview the website. The [asset library](docs/asset-storage.md#website-asset-library) opens local originals on this computer. Pages visitors open online sources.

`build/candidates/` holds the generated documents and build logs. Docker chooses the host architecture; PDF compilation needs no host TeX or SVG application. Run `make` again to rebuild. It preserves the last successful output until the new build succeeds; a failed attempt leaves diagnostics in `build/.next/`. Existing build directories from older versions must be moved aside once before the new script can manage them. Source and local reference folders are never overwritten. Direct guide and web builds use `build/direct/`; the standalone and ZIP tools default to `build/standalone/` and `build/distributions/`. Authored content and retained source assets stay in `events/`.

For a smaller local installation, run `./scripts/soso build --site-only`.
It keeps the website and verification data, then discards the full-size
candidates. Use `./scripts/soso storage` for a disk breakdown and
`./scripts/soso build --stage-only` to [review a new site before installing it](docs/commands.md#stage-a-site-for-review).
The original asset cache requires separate, explicit cleanup.

The [build and publication commands](docs/commands.md) describe season selection, previews and deployment. Set `published_years` in the [event registry](manifests/events.json) to a list of registered years or `"all"`. The first listed year opens by default. With `"all"`, the newest year opens first. Every full build regenerates the index for the selected years. Try `./scripts/soso plan --all-years` or `./scripts/soso build thermodynamics-b` for an isolated event preview.

Repeat builds reuse an event's verified PDFs and web files from the last successful `build/candidates/` when its inputs match. The build report records each event's input hash and whether it was reused. Use `SOSO_REBUILD_ALL=1 make` to compile every event again. The site export and dependency checks run on every build.

Use `make clean DRY_RUN=1` to preview cleanup. `make clean` removes the local
site, its export report, candidates, product cache and known preview and package
outputs. The asset cache, environment, independent reviewer notes and
`build/interactive-qa/` survive. Only `make clean-assets` clears the asset cache
and its recorded library links. Use `make clean-assets DRY_RUN=1` first and
check that any local-only materials have a backup. Restore available objects
with `./scripts/soso assets fetch`.
The next `make` recompiles all events if you remove the candidates. Use
`./scripts/soso storage` to check disk usage and `./scripts/soso clean --candidates`
to remove just the compiler cache. See [build checks and disk monitoring](docs/commands.md#disk-space-and-recovery).
Keep ongoing reviewer notes in the Git-ignored `private-resources/review-proofs/`
folder by season. Cleanup leaves private resources and cached downloads intact.

GitHub Actions runs source and interactive tests on pull requests without private storage access. Once the S3 variables are configured, pushes to `main` and manual runs on `main` build and deploy `build/site/` to GitHub Pages. Release builds read missing originals from configured private S3 storage. See [first-time setup for a new repository or fork](docs/asset-storage.md#first-setup-in-a-new-repository-or-fork) and the [optional pre-push check](docs/asset-storage.md#github-access-and-asset-sync). In repository **Settings → Pages**, select **GitHub Actions** as the source. The upstream site is [SOSO](https://greghogan.github.io/soso/).

GitLab.com projects can publish the same site through GitLab CI on protected `main`. The [GitLab setup](docs/asset-storage.md#gitlabcom) uses the same asset wizard and S3 backup. The wizard checks Pages automatically for the repository at `origin`. Use `--check-pages` or `--check-storage` to run either check on its own.

The build container uses ordinary official Python/Debian packages, not a custom published builder image. Build-time downloads need network access; document compilation and export run offline. Docker caches unchanged toolchain layers. See `build-container/README.md` for individual build steps and reproducibility limits.

## Checks

```sh
make check                              # source and interactive tests
make check CANDIDATES=build/candidates  # also check generated output and the Docker exporter
```

Tests require Python 3, Node.js, and uv (which manages the storage SDK test environment); once the image cache is populated, the document build itself requires only Docker. GitHub Actions runs the tests and retains build diagnostics separately from the published site. Browser interactions and scientific/copyright review are separate from automated checks.

## Licensing and publication

[LICENSE.md](LICENSE.md) applies Apache-2.0 to original code and CC BY 4.0 to original educational content/artwork, with third-party/public-domain/AI-provenance exceptions. [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt) retains upstream font terms.

Asset provenance and reuse exceptions are recorded in `manifests/rights-inventory.json`. The three raster art-direction references have recovered identities and owner-attested ChatGPT origin; upstream generation inputs remain unverified (see `docs/reference-provenance-2026-11-16.md`). Do not treat our content license as a license to third-party material.

Keep official rules in `private-resources/rules-manuals/` and other downloaded research references under `private-resources/`. Neither is a build input. Downloaded image originals are managed separately by the [asset tools](docs/asset-storage.md) under the ignored root `assets/` directory.
