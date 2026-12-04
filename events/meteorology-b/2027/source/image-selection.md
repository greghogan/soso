# Meteorology B observation and image selection

Reviewed November 30, 2026 against the current severe-weather topics.

| Selected image | Observation and rights | Print use |
| --- | --- | --- |
| Iowa and Illinois surface analysis | [NWS Quad Cities, Fig. 11](https://www.weather.gov/dvn/summary_03312023), analysis by NOAA/NWS Chicago. Exact first-party PNG through the archived master manifest. | Keeps the full March 31, 2023 sheet and its UTC marking. The warm-front semicircles and several lower-center station barbs are visible in grayscale. Station clusters elsewhere are dense. |
| Aberdeen shelf cloud | [NWS Aberdeen, 8:35 a.m. photo](https://www.weather.gov/abr/20190719_SevereWind). The case page identifies the forecast office as creator. Public domain. | Panoramic outflow edge and parent cloud explain the feature’s horizontal extent. The next 8:38 office image and Mina Lake image were alternatives from the same archive. Personal bylines on other archive images require separate rights. |
| Palmer Divide wall cloud | [Stefan Klein’s original photo](https://commons.wikimedia.org/wiki/File:Well_Defined_Wall_Cloud.jpg), CC BY-SA 4.0. | Parent cloud and localized lowering remain visible without cropping. The NOAA training slides and short-caption look-alike galleries helped check the distinction. An isolated frame establishes shape and context. Time-separated views would be needed to establish rotation. |
| Helene infrared at 02 UTC | [NHC report cover](https://www.nhc.noaa.gov/data/tcr/AL092024_Helene.pdf), February 17, 2026 revision. NOAA/NESDIS/STAR credit printed below the report image. The guide uses the exact embedded JPEG stream. | Shows the eye, surrounding cloud ring and outer band. The [03:25 UTC GeoColor alternative](https://www.nesdis.noaa.gov/news/hurricane-helene-makes-landfall-florida) depicts a different time and product. The source IR plate has no quantitative temperature scale. |
| Newton multi-product radar | [NOAA/NWS Level II volume](https://unidata-nexrad-level2.s3.amazonaws.com/2026/06/21/KVWX/KVWX20260621_210838_V06) and USGS reference location. | Shared plate uses identical bounds and gives gates a legible sign in grayscale. The study cross-check uses the time-offset profile. The closely sampled radar products retain their actual timestamp separation. |

The temperature and dew-point plots and the hodograph use selected original
radiosonde records retained as CSV. The IDF lesson labels its example as
synthetic. Recreate the authored figures from the event's source directory
with `python3 observations/render-profiles.py`. The NHC image can be extracted
from the source report with `pdfimages -f 1 -l 1 -j` and compared with
`85b549869f333038cf25f31307f05c6e4c5e3031aa345b310ad76d10ca2cb471`.
Image-specific creator and rights information appears beside the images
and in the source list. The two unaltered cloud masters have separate
reader-sized derivatives. Downloaded originals and decoded pixel checks
are recorded under their individual IDs.

Additional evidence for a later expansion includes an observed frontal
meteogram, an independently sourced radar depiction of straight-line
winds, and an in-basin tropical radar/satellite pair with matched times.
The authentic shelf/wall pair and tornado radar case establish distinct
diagnostic tasks for this edition.
