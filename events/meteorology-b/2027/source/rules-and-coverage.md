# Meteorology B · Severe Weather & Storms · 2027

Checked November 29, 2026 against the Division B rules, B35–B36, §§2–4.
The team may bring one three-ring binder of any size with its contents
attached. The rules call for a U.S. map with state names and keeping the
contents inside the binder during station rotations. The supervisor may use
a written test or timed stations. At least half the questions require
interpreting weather evidence. Skew-T diagrams, lifting condensation level,
CAPE and precipitation intensity–duration–frequency work are State/National.
Stüve diagrams and hodographs apply at all levels.

The [official clarifications](https://www.soinc.org/book/export/html/222)
contained no Meteorology B entry and the [official corrections](https://www.soinc.org/events/rules-corrections)
listed no change for the event. The [event page](https://www.soinc.org/meteorology-b)
listed 2027 resources and current-topic practice tests as forthcoming. The
[2026 sample activity](https://www.soinc.org/sites/default/files/uploaded_files/Updated_Meteorology_B.pdf)
asks students to connect charts, decode station models and METARs, and infer
precipitation type from a sounding. It informs practice format. The current
manual controls topic scope. The logistics workbook and purchased materials
remain outside this review.

| Current rule area | Candidate binder | Evidence still needed |
| --- | --- | --- |
| §3.c.i–iii, observing systems, forecast evidence and storm environment | pp. 2–4, 7, 11–12. Station observations, warm front, sounding and three radar moments. | A meteogram across frontal passage and a plotted all-tier Stüve or hodograph station. |
| §3.c.iv–ix, cloud recognition, precipitation, drought, lightning, convection and wind | pp. 4–6 cover quick distinctions; pp. 7 and 9 supply case context. | Authentic storm-cloud identification, a winter precipitation profile, and observed radar evidence for straight-line winds or a gust front. |
| §3.c.x, tornadoes and waterspouts | pp. 4, 6, 9, 11–12. Newton links a radar interpretation to an independently timed sounding. | A contrasting hook or bow-echo case and a damage-indicator exercise for a supplied survey. |
| §3.c.xi–xv, tropical and winter storms, hazards, warnings, cases | pp. 5–10. Helene track and winds, March 2026 tornado outlook and the required state-name map. | A satellite or radar plate for eye, eyewall and bands, plus a surge or winter-storm evidence case. |

The Newton page uses the [original NOAA/NWS KVWX Level II volume](https://unidata-nexrad-level2.s3.amazonaws.com/2026/06/21/KVWX/KVWX20260621_210838_V06)
and a [USGS city centroid](https://edits.nationalmap.gov/apps/gaz-domestic/public/search/names/2395228).
The [NWS Lincoln case review](https://www.weather.gov/ilx/june212026_storms)
informs interpretation. Its 4:14 p.m. CDT report cites radar, so it supplies no
independent surface confirmation. To reproduce the graphic from the archived
bytes, run the following from the project root.

```sh
event=events/meteorology-b/2027
uv run --no-project --with xradar==0.13.0 --with matplotlib==3.11.2 \
  "$event/source/exam-reference/render-newton-radar.py" \
  assets/cache/sha256/c3/c3ea1cd01af21bd008db949ab8ab5f0e52c39eb4d2ee516d317ceee0d4abf76e \
  "$event/assets/diagrams/newton-radar.svg"
```

## Study-guide author research · November 30, 2026

Re-read the 2027 Meteorology rules, B35–B36, the complete Division B
entries in the national clarification collection, and the 2027 corrections.
The tournament supervisor chooses exam or stations and announces station time.
Teams can revise earlier answers from a later station, and the 50-percent
interpretation minimum applies in both formats. The rules prefer evidence from
2022–2027. The named historic list controls historical case scope and the
exhibits provide the data.

The [national event page](https://www.soinc.org/meteorology-b) showed the new
resources and current-topic tests as forthcoming. The [central score-sheet
listing](https://www.soinc.org/scoresheets) had no Meteorology form. Checked the
listed logistics workbook’s Meteorology rows on the volunteers, space and
supplies tabs. They describe paired work in a classroom, an exam and answer
key, and optional supplies for stations. These are supervisor arrangements.
Store materials and the career talk were outside the worked task review.

The official 2026 sample asks for station/METAR translation and a sounding
inference. The 2026 BullSO invitational
[packet](https://drive.google.com/file/d/14sJuF3TAhXytaand3fvGRMCfoxkcknZu/view)
and [key](https://drive.google.com/file/d/1ot5Sf0uQGchJkGWZBDek94JkqU3Uxefs/view)
also link satellite channel choice, cloud-top temperature and what an IR
image alone can establish. The archived
[2024 regional test](https://scioly.org/wiki/images/f/fd/Meteorology_Test_2024_Regional.pdf)
asks students to use damage indicators, track and surge exhibits and
observing instruments in questions 54–69. Its answer key was unavailable in
this comparison, so the new damage and surge examples use official primary
data and definitions. These examples informed the tasks and exhibit design.

| Current area | Study lesson and evidence | Exam lookup |
| --- | --- | --- |
| §3.c.i–iii Observations, analyses and storm ingredients | Station observations and METARs, observed March 2023 Iowa surface hand analysis, observed KILX Stüve and hodograph, modeled surface LCL and published parcel rows | pp. 2–4, 7, 11–12 |
| §3.c.iv–ix Clouds, cold precipitation, floods, heat, lightning, storms and outflow | Storm-cloud comparison, paired winter profiles and METARs, rainfall intensity/return periods, convection and lightning. July 2024 derecho and Morton survey contrast | pp. 4–6, 9 |
| §3.c.x Tornadoes and waterspouts | Newton three-moment radar case with a separately timed sounding, differential damage and an EF scale exercise | pp. 4, 6, 9, 11–12 |
| §3.c.xi–xv Tropical and winter storms, cases, warnings | September 2024 observed Helene infrared image, same-hour tide gauge pair, winter hazards and watch/warning lead time | pp. 5–10 |
| Station transfer | Four original timed prompts with separate worked answers | Printed topic index with a U.S. state-name map |

The shared Newton plate supports the binder’s lookup and the study guide’s
cross-product exercise. The study uses the same scan to compare reflectivity,
velocity and correlation with a later sounding. The published front map
also appears in both products. The study guide asks students to read actual
station barbs across it and explain what additional observations would
test a case-specific inflow claim.
