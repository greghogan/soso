# Remote Sensing C observation selection

Reviewed November 30, 2026. Image credits and transformation records live in
the rights inventory. The exam reference uses a different task or quick lookup
for exhibits also taught in the study guide.

| Evidence | Why this version |
| --- | --- |
| Hurricane Bill, August 19, 2009 | NASA/JPL PIA12179 provides a 1728 × 1108 source. The August 22 Earth Observatory download contains just an unlabeled 85-pixel-high curtain. The smaller Choi-Wan composite includes a similar example. The retained left panels of PIA12179 preserve the Aqua MODIS track and present the CloudSat height and UTC axes and dBZ scale at larger size. The independent AMSR-E/GOES panel was outside the selected comparison. |
| Jason-3, June 6, 2020 | Used the ESA CCI Sea State Level 2P Jason-3 file for one identifiable pass instead of a satellite-merged wave map. Adjusted Ku-band wave heights with quality flag 3 were kept. The image plots these samples and the median in each marked latitude interval. Empty intervals remain empty. |
| OCO-2, November–December 2014 | NASA SVS Figure 5 provides a legible 387–407.25 ppm legend and high-latitude gaps from one observation interval. A model-assimilated video can answer a transport question, but the lesson needs the limitations of an observed column product. |
| Suomi NPP CrIS, July 24, 2016 | The NOAA archive example states the window channel, date, viewing pass and numeric key. It teaches why brightness temperature differs from retrieved air temperature at pressure levels. The separate NOAA-20 NUCAPS plate supplies the actual pressure-level retrieval used for the inversion exercise. |
| Aqua MODIS, July 2023 | Selected a traceable NOAA CoastWatch subset of the R2022 masked monthly product. The map preserves missing retrievals. The two labels point to known native grid cells, rather than assuming a color-bin center is a measured value. |
| Aqua CERES, March 18, 2011 | NASA’s same-day Aqua maps isolate the reflected shortwave and outgoing longwave channels on the same projection. Multi-mission composites were considered. The selected crop retains both scales and removes only black outer framing. These maps alone lack the incoming solar field needed for a matched net calculation. |

The reproducible charts use the original sources recorded in the rights
inventory and `source/create-observation-plates.py`. Input SHA-256
values for the documented derivations follow.

| Original | SHA-256 |
| --- | --- |
| PIA12179 full JPEG | `532897a4e068eb482011215d95262a9074bec8fd8b08fde704eb8d8739f2865e` |
| Jason-3 NetCDF, cycle 159 pass 113 | `54c28e9fa6ccd9aa6c38604d8d016fb1a8d88e716efba2e400dff47e3c01c9df` |
| Aqua MODIS July 2023 ERDDAP CSV | `d41a4058dc7f7d3dde79109d8f4688846d902b87b53d6a5fc4dd7338684d62f5` |
| Aqua CERES reflected shortwave | `9c2e2e8a39171333389578ff4e664c009ec0cef22cba15c904cd2636116ffb2c` |
| Aqua CERES outgoing longwave | `c22c182c08b8a74f679de0b7d802ab11cc68e47c183e43c87d242ffc16e8b2c8` |


## NOAA-20 Arctic sounding

The [NOAA archive record](https://doi.org/10.7289/V52F7KG5) documents the NUCAPS
standard product. The [exact netCDF](https://noaa-nesdis-n20-pds.s3.amazonaws.com/NUCAPS-EDR/2026/11/29/NUCAPS-EDR_v3r2_j01_s202611290400189_e202611290400487_c202611290423400.nc) came from NOAA Open Data
Dissemination. The original SHA-256 is
`71c124413f709b5bfafeb3620553581024747d5962f00a032310ddc1ee2b69f4`.
The teaching chart pairs the file’s temperature in Kelvin and pressure in
millibars, equivalent to hectopascals. It uses A (zero-based row 59,
88.79634°N, 71.78876°W, 04:00:32.783 UTC) and B (row 89, 88.39204°N,
62.37434°W, 04:00:40.783 UTC) on November 29, 2026. Both rows have
`Quality_Flag=0`, which this file marks accepted. Row 55 has flag 1 and is
excluded. The plot drops masked and at-or-below-surface levels. The zoom
repeats the lower portion of the same profiles on a linear pressure axis.
The cached author original preserves the downloaded granule through the
public bucket’s rolling retention. Regenerate the plotted SVG with
`source/plot-nucaps-profile.py GRANULE OUTPUT.svg`.
