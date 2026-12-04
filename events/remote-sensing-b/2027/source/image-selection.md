# Selecting the observation examples

Reviewed November 19, 2026. Real images are selected for a specific inference,
not for decorative coverage of every mission. The canonical download, source
rights, credits, dimensions, and hashes are in the project manifests.

| Candidate considered | Decision and teaching job |
| --- | --- |
| [USGS Sacramento Valley, December 2022 and January 2023](https://www.usgs.gov/media/before-after/and-after-landsat-89-images-showing-impacts-recent-storm-events) | Retained both USGS originals. The same footprint and natural-color mapping make the delta-channel color change and the band west of Sacramento easy to locate. Different dates/sensors and two snapshots limit causal and quantitative claims. Print uses a worked comparison; the offline station adds a movable seam, optional map points and independent responses. |
| [USGS Mount Michael in two Landsat composites](https://www.usgs.gov/media/images/false-color-landsat-8-operational-land-imager) | Retained the same-date comparison. The panels make it clear that a different mapping can reveal a feature without a change on Earth. The blue summit feature is small, so the figure caption points to it instead of making identification depend only on color. |
| [NASA southern California wildfire composites](https://earthobservatory.nasa.gov/images/147625/new-fires-scorch-the-hills-of-southern-california) and [USGS EROS Mount Vernon band combinations](https://eros.usgs.gov/earthshots/what-the-colors-mean) | Considered same-date alternatives. Direct source files were not reliably accessible from the working machine. Mount Michael provides a verified, credited source and a clean single-location comparison. The alternatives were not added as decoration. |
| [USGS Hawaiʻi Sentinel-1 interferogram](https://www.usgs.gov/media/images/interferogram-shows-range-change-mauna-loa-and-kilauea) | Retained as a phase example from the permitted Sentinel spacecraft. The map distinguishes circular fringes from coast/terrain; its own key governs interpretation. The lesson teaches qualitative change along the radar viewing direction, not elevation or mandatory fringe arithmetic. |

The coastline cover and contour exercise are original vector diagrams, not
evidence of an actual location. The source JPEGs are kept byte-for-byte in the
asset cache and can be synced to private storage; public derivatives may be
resized or recompressed independently for web and PDF. The station overlays do
not change the source image pixels. Remaining gap: the guide uses authored
scenarios rather than full real datasets for several processes (glaciers,
landslides, and atmospheric effects), and has not yet been tried with students.

## Expanded case set · November 19, 2026

The next set fills specific gaps in the existing lessons. Eleven downloaded
observations make nine new cases. Each has worked interpretation, a separate
student question, and a reasoned answer; the exact acquired source files are in
the local cache. Each pair either shares a mapped footprint or explicitly warns
the reader not to compare pixel positions.

| Decision | Fit for instruction |
| --- | --- |
| Retain two [Columbia Glacier Landsat 5 TM scenes](https://science.nasa.gov/earth/earth-observatory/retreat-of-alaskas-columbia-glacier-77938/) rather than mixing earlier mission generations in the longer archive. | Matching footprint makes the terminus comparison direct. Different spring/summer acquisition dates make this a good lesson about seasonal snow versus the multi-decade change. |
| Add both [Terra MODIS Oregon products](https://science.nasa.gov/earth/earth-observatory/mapping-the-flow-of-smoke-40845/) rather than a single dramatic smoke plume. | True color tells part of the story; the aerosol product covers a wider area and contains no-retrieval gaps. Discuss transport without inferring local ground-level concentration. |
| Use [ECOSTRESS Las Vegas](https://science.nasa.gov/photojournal/nasas-ecostress-sees-las-vegas-streets-turn-up-the-heat/) instead of the [Phoenix fused upscale](https://science.nasa.gov/photojournal/nasas-ecostress-maps-burn-risk-across-phoenix-streets/). | A legible scale and familiar street grid help distinguish surface temperature from air temperature, and hot natural rock is visible in the same product. |
| Use the [ESA Valencia radar flood view](https://www.esa.int/media/flooded-areas-around-valencia-captured-by-sentinel-1), not the NASA Houston example with a separately credited commercial basemap. | Labeled flood patches and standing water are separable; explicit CC BY-SA 3.0 IGO license and OpenStreetMap attribution are retained. No modified or detached road layer is used. |
| Add [Hurricane Maria from NOAA GOES-16](https://www.nesdis.noaa.gov/news/hurricane-maria-now-dangerous-category-5-storm). | A static GeoColor view introduces short-repeat observations and identifies what a single snapshot cannot quantify. The later GOES storm composites considered as alternatives were animated; this static image works offline and in print. |
| Add [SRTM Bolivian Amazon relief](https://science.nasa.gov/earth/earth-observatory/topographic-map-of-the-iturralde-structure-bolivia-2791/) and [Terra ASTER Blackhawk landslide](https://science.nasa.gov/photojournal/blackhawk-landslide-california/). | Distinguish elevation from computed shade, and recognize a deposit without measuring it through perspective. Do not force a diagnostic conclusion about the Bolivian structure’s cause. |
| Add [Sentinel-2A Bolivia forest clearing](https://www.esa.int/media/giving-up-forests) and [USGS Lake Stevens class map](https://www.usgs.gov/media/images/annual-nlcd-land-cover-map-centered-are-around-lake-stevens-wa). | Field geometry and lost connectivity add contextual evidence; the class map teaches product/legend interpretation. The Annual NLCD map is never substituted for the Legacy change index. Print includes an enlarged class legend. |

The evidence set is broader, not exhaustive: it does not add a live data service,
a full radiometric calibration exercise, or evaluated student outcomes. The original
cover remains a stylized comparison, with the elevation panel now visibly labeled
as a separate derived product rather than an infrared spectral band.

### Authentic change-index plate

Added the [USGS/MRLC published Annual NLCD Collection 1.0 CONUS change-index graphic](https://www.mrlc.gov/data/type/land-cover-change-index),
covering 1985–2023. It addresses a different task from the Lake Stevens
single-date land-cover map. Keep the source JPEG unchanged in the asset cache.
The larger legend reproduces the published picture's visible key with code
numbers and short text. Swatches match the graphic rather than assuming
an external dataset's stylesheet is the same; the [official version metadata](https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/metadata/Annual_NLCD_Smy_LndCov_ChgIdx_1985_2023_CU_C1V0.xml)
supports code meanings and documents unrestricted use. Codes 22 and 23
are visually indistinguishable in the published map; use actual raster
values to tell them apart. The map is a national overview, not a basis for
counting individual changed pixels.

## Bukadaban East thermal atlas plate · November 19, 2026

Selected [Kääb et al. (2026), Fig. 3](https://www.nature.com/articles/s43247-025-03125-z/figures/3)
after inspecting the exact full-size publisher PNG. The two ASTER nighttime
acquisitions show where the warm zone sits relative to the detachment and
give a real counterexample to using heat as a failure signature. Retain the
temperature key, geographic grid, original outlines, source credit and
CC BY 4.0 terms. The answer cues describe the key spatial relation in words
because the original ramp and outlines require color for reliable reading.

Considered Fig. 1b of the same paper (Landsat 9, 23 December 2022); the
verified publisher file also contains separately credited commercial panels.
Link to the Landsat locator rather than embedding that composite. The
ESA Climate Change Initiative's separate Sentinel-2 before/after illustration
does not have item-specific open redistribution terms on the page reviewed,
so it was not included. No optical/thermal pixel comparison is claimed.

## Matched spectral views, measured motion and contour transfer · November 30, 2026

- Selected [NASA Photojournal PIA13062](https://science.nasa.gov/photojournal/nasas-aster-instrument-analyzes-ash-plume-of-icelands-eyjafyallajokull-volcano/)
  after comparing it with the separate May 3 ASTER eruption panels. The
  April 19 same-acquisition panels make the difference between the
  visible/NIR plume and TIR spectral signatures easier to see. The image
  has no calibrated temperature key. In grayscale, use the caption and
  product names to reason about the comparison. The source colors are
  needed to identify the published ash and sulfur dioxide classes.
- Selected the upper map on p. 2 of [USGS Fact Sheet 2019–3067](https://pubs.usgs.gov/publication/fs20193067).
  It puts the Sentinel-1A range-change and independent horizontal GPS
  scales together. The authors identify ESA
  Sentinel-1A data. The west and east GPS arrows and their scale produce
  approximately 2.1 cm northwest and 1.6 cm south. A map bar for distance
  between locations cannot replace the GPS arrow scale.
- Selected the [1996 Kellogg West USGS/USFS sheet](https://www.soinc.org/sites/default/files/uploaded_files/Remote%20B%20Notes%20Topo%20Map%20for%20LatLong%20Calculations.pdf)
  from the event page. The excerpt preserves the contour interval, datum
  and original metric bar at matching enlargement. The labels refer to
  published benchmarks or spot elevations. The B–A span is about 2.77 km
  at 5.0% and B–C about 1.65 km at 11.6%, independent of print scaling.
  The map symbol colors help distinguish roads and contours. The three
  labeled measurement endpoints and the bar remain usable in grayscale.

`create-map-excerpts.py` reproduces the two map exhibits from the source
PDFs recorded in the rights inventory. The confirmed PDF SHA-256 digests
are `ebc8fa884b2d90cd17468aff74db88aeb5b2a48067a6dccd3aec5b2de399a33f`
for Napa and `8d3124d8b932cf67b457597b91d95ad0598588702d4c686f6abd8f0524488714`
for Kellogg West. The ASTER JPEG is kept byte-for-byte in the source cache.
