# Remote Sensing B (Observable Earth): rules and scope check

**Checked 2026-11-19:** 2027 Division B rules manual, printed pages B39–B40, §§1–4; [official event page](https://www.soinc.org/remote-sensing-b); [Division B clarification entries](https://www.soinc.org/book/export/html/222), including the entries directly below “Remote Sensing - Div B”; [official corrections](https://www.soinc.org/events/rules-corrections). No posted clarification entry in that event section or correction naming this event was found on this date. The private rules PDF is not a build input or distributed source. Recheck before competition.

- The event is for up to two students; about 50 minutes; exam, timed stations or both. The points are 25–35% concepts and 65–75% interpretation/analysis. Scoring emphasizes quality and accuracy; predetermined questions break ties.
- A team can bring writing utensils, up to two Class II calculators, two protractors, two rulers, and one three-ring binder of any size. Attach information with the rings. Protectors, lamination, tabs, and labels are allowed. Do not remove pages during a rotation involving laboratory stations with samples, specimens, or displays. The US Letter retrieval reference is an optional binder insert. Its length, page breaks, and color scheme are design choices, not rules.
- Only the wave equation, Wien's displacement law, and radar altimetry range are prepared as quantitative physics here. Snell, inverse-square irradiance, Stefan–Boltzmann, and Kepler's third law are qualitative. Map measurement and interpreting provided data are separately required.
- Source missions for interpretation: Landsat 5–9 as written (5 TM, 7 ETM+, 8/9 OLI; Landsat 6 failed to reach orbit), Sentinel-1A/1B, Sentinel-2A/2B, Terra MODIS/ASTER only, SRTM, ECOSTRESS and GOES. Citations to general technical documentation are not extra platform scope. Treat radiometric resolution as sensitivity and signal-to-noise, not a bit-depth conversion syllabus. InSAR preparation is interpretive, not phase unwrapping or geodetic inversion.

| Scope | Canonical lesson IDs | Retrieval page |
|---|---|---|
| §3.a.i electromagnetic spectrum, light interactions, polarization, irradiance/radiance and scope of equations | rs-light, rs-direction, rs-passive | 1 |
| §3.a.ii active and passive sensors, radar/altimetry/InSAR and derived elevation | rs-passive, rs-radar, rs-phase | 1, 2 |
| §3.a.iii orbit altitude, inclination, synchronous and stationary orbits, Kepler | rs-orbits | 3 |
| §3.a.iv–v resolution, instruments and derived products | rs-resolution, rs-instruments | 2, 3 |
| §3.b permitted instrument/platform pairings | rs-instruments, rs-color, rs-phase, rs-california | 3 |
| §3.b.i map margin, visual displays, distance/perimeter/area/altitude/elevation/slope | rs-metadata, rs-color, rs-distance, rs-contours | 4 |
| §3.b.ii(1) aerosols, surfaces, vegetation, geohazards, elevation change and earth processes | rs-surface, rs-california, rs-hazards, rs-phase | 2, 5 |
| §3.b.ii(2) supervised/unsupervised, NLCD/CONUS Land Cover Change Index | rs-classify | 6 |
| §3.b.ii(3) habitat, land cover, urbanization, deforestation, damage/monitoring | rs-california, rs-hazards, rs-classify | 5, 6 |
| Transfer, timed mixed interpretation, checks with explanations | rs-station-mixed, rs-station-disagreement; offline image station | Study only |

All scenarios and explanations are independently authored. The three kinds of imagery used in the guide have separate purposes: the same-date Mount Michael band comparison teaches interpreting the legend; the two-date Sacramento Valley comparison teaches separating observation from causation; the Hawaiʻi interferogram teaches phase and line-of-sight range change. Sacramento appears both in the print explanation and interactive station so the interactive adds toggling and independent feedback, not a second decorative repeat. Figure source/rights records are separate from the educational prose.

## Expanded interpretation practice

No rule scope or binder allowance changed. The following additions connect the
existing concepts to real allowed-platform observations:

| New lesson | Reinforces |
|---|---|
| rs-vegas-thermal | §3.a.ii thermal radiance and §3.b.ii(1) surface temperature/materials; ECOSTRESS |
| rs-valencia-flood | §3.a.ii active radar and §3.b.ii(1,3) inundation/damage limits; Sentinel-1 |
| rs-goes-storm | §3.a.iii–iv geostationary/temporal characteristics, §3.b.i date and product interpretation; GOES-16 |
| rs-srtm-relief | §3.b.i shaded relief versus heights and slope; SRTM |
| rs-terra-smoke | §3.b.ii(1) aerosol scattering and absorption; Terra MODIS |
| rs-columbia-glacier | §3.b.ii(1) ice movement versus changing terminus; Landsat 5 TM |
| rs-blackhawk-landslide | §3.b.i–ii image orientation, scale and geohazards; Terra ASTER |
| rs-forest-pattern | §3.b.ii(1,3) vegetation change, deforestation and habitat connectivity; Sentinel-2A |
| rs-nlcd-map | §3.b.ii(2,3) class labels versus change products and urbanization claims; USGS Annual NLCD |
| rs-mamore-cutoff | §3.b.ii(1) fluvial change, matched optical scenes, channel geometry versus water-level/display effects; Landsat 8 OLI |

The observation captions, calculation scaffolds and questions are independently
authored; no official test items or private rule-manual pages ship in the guide.

## Indexed binder plates

The quick-lookup pages remain at the front. The page 1 index points from
station clues to these plates, each of which separates the visible evidence
from its interpretation and the next check:

| Plate | Page |
| --- | ---: |
| Same-scene band mapping, visible versus SWIR | 7 |
| SAR flood contrast versus InSAR phase | 8 |
| ECOSTRESS surface heat versus GOES cloud imagery | 9 |
| SRTM hillshade versus ASTER perspective | 10 |
| MODIS natural color versus an aerosol product | 11 |
| Two-date Landsat storm comparison | 12 |
| Landsat glacier retreat | 13 |
| Sentinel-2 patterns versus the Annual NLCD class map | 14 |

## Binder gap pass · November 19, 2026

The 2027 B39–B40 scope controls. The [2026 Division B sample](https://www.soinc.org/sites/default/files/uploaded_files/Remote_Sensing_B.pdf)
was checked for task style, not current rule limits; nothing from that test
is copied. Page 1 now gives the full electromagnetic sequence and points to
five additional indexed pages:

| Page | Student task and evidence |
| ---: | --- |
| 15 | Decode the authentic USGS Annual NLCD Collection 1.0, 1985–2023 CONUS change-index graphic using its enlarged, edition-specific printed legend. Distinguish no mapped change, a theme, direction, and count. |
| 16 | Distinguish the real ASTER nighttime surface-temperature anomaly at Bukadaban East from the glacier detachment site; choose independent evidence that could test a causal claim. |
| 17 | Recognize dendritic, rectangular, trellis and radial networks, then distinguish erosion and deposition at an annotated original river bend. |
| 18 | Use one original gridded contour map to work distance, partial-cell area, perimeter, elevation, altitude, relief and percent grade. |
| 19 | Combine optical, thermal and elevation evidence in an original hypothetical landslide case; check alternative causes before interpreting heat as motion. |

The river bend and map are authored diagrams, not geospatial observations;
the landslide table deliberately supplies hypothetical paired evidence and
references real but unpaired images in the atlas. The new thermal plate
keeps acquisition dates separate and links to a Landsat locator; it does
not present an optical/thermal before–after pair. No claim of a physical
print trial or a student station trial is made.

## Preview check · November 29, 2026

Rechecked B39–B40 alongside C50–C51, the full [clarification export](https://www.soinc.org/book/export/html/222)
and [corrections](https://www.soinc.org/events/rules-corrections). There was
no Remote Sensing B entry in either. The [event page](https://www.soinc.org/remote-sensing-b)
had not posted its 2027 resource guide by this review. Its linked 2026 sample activity
asks for explanation from optical/thermal and paired land-use evidence.
The 2027 binder covers those task formats in the landslide and change
stations. The logistics workbook remains outside this review.

In the current preview, pp. 15–16 hold the NLCD change index and the ASTER
nighttime anomaly. Page 17 is the matched Landsat river-cutoff observation.
Pages 18–20 hold the drainage diagram, map-measurement exercise and
landslide synthesis, respectively. Use those current locators when comparing
with the earlier 19-page review above.

Prioritize a co-located optical/thermal station with independently verified
observation dates and a measured movement or elevation-change comparison.
Pages 8, 16 and 20 distinguish radar phase, a real thermal anomaly and
hypothetical corroborating evidence. Page 19 teaches map measurements with
an authored contour map. An actual scaled map would test transfer. Share
general sensor reasoning with Division C and select interpretation exhibits
from each division's own instrument and product list.

## Author coverage pass · November 30, 2026

Checked 2027 B39–B40 §§1–4, the complete official Division B clarification
block, rules corrections and central score-sheet list. No Remote Sensing B
entry was posted in the last three. The national event page had not yet posted its 2027 resource guide. The [season history](season-history.md)
records the changes since the event appeared as a trial.

The older official [sample activity](https://www.soinc.org/sites/default/files/uploaded_files/Remote_Sensing_B.pdf)
asks about the spectrum, active and passive instruments, a paired land-use
observation and a proposed optical/thermal landslide investigation. The
[contour notes](https://www.soinc.org/sites/default/files/uploaded_files/Remote%20B%20Notes-%20Elevations%20and%20Contours%20.pdf)
demonstrate spot elevations, benchmarks and contour reading. The
[supplied Kellogg West map](https://www.soinc.org/sites/default/files/uploaded_files/Remote%20B%20Notes%20Topo%20Map%20for%20LatLong%20Calculations.pdf)
supports a new ruler-scale and grade task based on the 2027 map scope.

Read the test and accompanying key from the [January 2026 BullSO release](https://drive.google.com/drive/folders/1KYbaoQLv7TfwlK1wOJD8oawS04n435o8).
The test cover names both B and C. The key labels itself Division C and
the quantitative final sections reflect that overlap. The useful comparison
here is the short definitions followed by numbered image interpretation.
The key is not a 2027 Division B scoring authority. The
[supervisor logistics workbook](https://drive.google.com/file/d/1hEm1Edn2m_0c5-hAFRr8PufZR1N6PDGr/view?usp=sharing)
recommends space for pairs to spread out maps and color printing when
images require it. These are organizer recommendations. Store items and
other invitationals were outside this author pass.

| Evidence and skill | Canonical study lesson | Exam reference |
| --- | --- | ---: |
| Same Terra ASTER observation in visible/NIR and TIR, April 19, 2010. Explain why a change in displayed contrast does not imply a change during the eruption. | rs-aster-plume | 18 |
| Sentinel-1A afterslip and measured horizontal GPS motion. Read the 0.6 cm arrow key and separate horizontal displacement from relative radar range. | rs-napa-motion | 19 |
| Published Kellogg West topographic map. Measure two straight spans from the bar and calculate percent grade from spot elevations. | rs-kellogg-topo | 20 |

The three guide cases include worked interpretations and fresh questions
with their own answers. Binder pages 21–23 retain the original drainage
schematic, worked measurements and hypothetical landslide synthesis. The
plates use each exhibit's own legend and scale.

## December 10, 2026 · national resources and Rickards practice

National now links both the [Student & Coach Resource Guide](https://www.soinc.org/sites/d
efault/files/uploaded_files/Remote_Sensing_2027_DivB_Student_Coach_ResourceGuide.pdf) and
the [Curated Website
List](https://www.soinc.org/sites/default/files/uploaded_files/Curated.WebsiteList.pdf).
The first is a teaching and exhibit-selection aid, not a correction: coordinate formats
and native grids are useful when reading printed metadata, but do not add a coordinate-
conversion or quantitative Kepler requirement. The study guide adds a cross-grid
interpretation example. The website list is for sourcing, not an expanded platform roster.

Test pp. 6–11 and accompanying answers: montage date windows, imagery interpretation,
map/landform matching and classification. The test also uses SMAP and quantitative
orbital-period work; treat these as enrichment, not a change to the Division B syllabus.
