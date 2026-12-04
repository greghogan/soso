# Observation extracts

The original data providers are credited beside the figures and in the
source registry. Run `python3 source/observations/generate_figures.py`
from the event directory to regenerate the four observation figures and the
offline station data. The files are checked in so ordinary builds, including
offline ones, need only the shared renderer.

- `meadow-mountain.json` contains USGS National Map large-scale intermediate
  and index contours (layers 26 and 25) and the NHD large-scale perennial
  and intermittent stream polylines (layer 6). The Esri spatial query used
  the WGS 84 envelope `-79.283,39.527,-79.247,39.551`, requested output
  NAD83 / UTM zone 18N (EPSG:26918), and generalized the contours to a
  10 m maximum allowable offset and streams to 5 m. The figure crops the
  geometry to its shown rectangular frame. No elevation was rescaled.
  A and B are teaching marks checked against the 3DEP elevation service.
  Grid north and the grid scale bar use the projected coordinate system.
- `peachtree-discharge.csv` contains the approved USGS readings for station
  02336300, service parameter 00060. The selection runs September 26,
  2024 at 00:00 through September 29 at 12:00 EDT. Values remain in ft³/s.
  Markers show each reading, and curves only connect successive readings
  15 minutes apart. Part of the falling limb was recorded every two hours.
- `deep-creek-profiles.csv` selects all distinct field values of depth,
  water temperature and dissolved oxygen at stations DPR0021 and DPR0056
  on August 7 and October 25, 2018 from Maryland DNR's
  [Water & Habitat Quality Data 2009–2024](https://www.eyesonthebay.dnr.maryland.gov/dcl/DeepCreekLakeReport_2009to2024.cfm).
  The station/date/depth/value combination duplicated at the bridge at
  1.0 m in October is displayed once. Every chart uses the same axes.
  The final samples vary in depth and may not reach the bed.
- `assets/observations/st-louis-dunes.png` is the central sonar-only crop
  from Huizinga (2017), [USGS SIR 2017–5076](https://pubs.usgs.gov/sir/2017/5076/sir20175076.pdf#page=68),
  Fig. 40 (PDF page 68). Poppler rendering was 300 dpi, crop left 1821 px,
  top 693 px, width 879 px and height 537 px. This excludes the riverbanks,
  aerial imagery, legend, bridge section and decorative framing. The
  original scale is about 172 pixels per 500 ft at 100 dpi, so the crop
  spans approximately 260 m. Original survey: May 25, 2016. Caption
  restores the downward flow direction.
