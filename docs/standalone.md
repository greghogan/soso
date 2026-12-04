# Optional offline distributions

Git is the editable source of truth. These tools package generated reader files only; they never create an editable-source ZIP or scan the working tree for source files.

First build from the repository root:

```sh
./scripts/asset_fetch.py --build-only
make
```

The individual event commands use `build/candidates` by default. If you built elsewhere, pass `--project-root /path/to/build/candidates`. A clean source checkout is not a generated runtime tree.

For a [multi-year site](commands.md), use `./scripts/soso package offline --all-years`
to package all registered editions or `./scripts/soso package offline thermodynamics-b --year 2027`
for one. Output filenames include both slug and year. Offline packages require
the matching candidates and site. The combined workshop, guide and worksheet
collections are authored for 2027. Use `--year 2027` to select them on a
multi-year site.

## Rebuild the 2027 collections

Run `make` first. The [collection packager](../scripts/package_collections.py) checks the exported site against its candidate inventory and reads the workshop, templates and licenses captured during that build. Docker supplies Chromium and Python dependencies. The packaging container runs offline. It does not publish the results.

```sh
./scripts/soso package guides
```

The default command creates `build/collections/`. Open `worksheets/index.html` there to find an individual form, or use `2027-build-guides.zip` for the complete build collection. The command stages results and refuses to replace an existing output directory. To repeat a run, choose a fresh destination, for example `./scripts/package_collections.py guides --output-directory build/collections-review`.

| Mode | Contents |
| --- | --- |
| `guides` (default) | Build guides, two companion study guides, two CAD practice archives, the worksheet ZIP, the illustrated workshop PDF, the model ZIP and a separate bench log |
| `worksheets` | Searchable worksheet directory and ZIP, with the status, title and page taken from current interactive guides and named PDF destinations |
| `workshop` | Workshop model ZIP, practice log and illustrated comparison booklet for 2027 |
| `offline` | One single-file reader and one ordinary offline ZIP per event, with both batch manifests |
| `all` | The guide collection and both offline formats for every event |

Pass a mode as the first argument. `--site` and `--candidates` override `build/site` and `build/candidates`. Use the same season and build for both.

The 2027 index template lives in [worksheets-2027.html](../soso/site/catalog/worksheets-2027.html). Review the tournament guidance there when changing seasons. [The workshop catalog generator](../shared/print-lab/catalog.py) remains the source for the gallery, plans, bench log and models. Rendering the booklet uses the portable gallery assets. A browser or font change can affect pagination, so inspect the rendered pages before release.

### Workshop previews

Run `python3 shared/print-lab/catalog.py` to build the local gallery, plans,
bench log and model ZIP under `build/build-review/`. The preview and
download use identical model files. The local pages link to the extracted
`gallery/` beside them. Run `./scripts/soso assets fetch --generated` to
restore any missing approved exports before generating the preview. In
[plans.json](../shared/print-lab/plans.json), assign the same `preview_id`
only when the parts shown, positions, exploded offsets, colors and camera
match. The two protein events share the bench card illustration. Keep each
event's STEP file and download names separate. After editing a design, run
`./scripts/soso workshop build/fit-trial --slice` and check both views in
the trial before promoting any changes.

## Single HTML file

HTML files default to `build/standalone/`:

```sh
./scripts/build_standalone.py solar-system-b
./scripts/build_standalone.py thermodynamics-b --include-pdfs
```

Use `--year YEAR` to select an edition (required when a slug occurs in several years), choose a new path under `build/` or outside the repository with `--output` (its parent must already exist), or use `--stdout` to stream HTML bytes. Measurements and SHA-256 go to stderr. Existing outputs are never overwritten.

Full guide and exam PDFs are excluded unless `--include-pdfs` is supplied. Single-page worksheet PDFs are included in both modes. The single file embeds local pages, scripts, images and optional PDFs without resampling or lossy recompression. The reader needs JavaScript and modern support for Blob/object URLs, iframe.srcdoc, URLSearchParams and browser history. No server or network asset is required; external citations can optionally use the internet.

`soso/site/standalone/` contains the editable shell and route bridge. These tools produce distribution copies, not new authoring inputs. Identical inputs and tools produce identical bytes.

## Ordinary offline ZIPs

```sh
./scripts/package_distributions.py
```

This creates one ZIP per built event under `build/distributions/` (override with `--output-directory`), containing its reader pages, assets, declared PDFs and licensing notices. Extract a ZIP and open `index.html`. Each archive has a byte inventory. Existing archive files are never overwritten. Review the generated guides before sharing; packaging is not scientific or rights approval.

Editable source archives are no longer generated. Use the Git repository for source sharing and history; ignored manuals, downloaded resources, local settings and backups must remain private.

## Tests and limits

Python 3.9 or later is required. Node.js is needed for the JavaScript regression tests, not for packaging or reading.

```sh
make check CANDIDATES=build/candidates
SO_PROJECT_ROOT=build/candidates python3 -m unittest tests.test_standalone
```

Tests check page text, IDs, disclosures, assets and local targets; deterministic bytes; default, explicit, and no-clobber output; PDF inclusion; and missing or network dependencies. JavaScript tests exercise models and reader state using DOM/history doubles. They do not replace actual browser, device, mobile-layout or offline-interaction testing.
