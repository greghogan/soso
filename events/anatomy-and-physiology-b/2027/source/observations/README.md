# NHANES spirometry comparison

The 2011–2012 NHANES statistical comparison uses the public NCHS
[spirometry summary](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/SPX_G.htm)
and the [raw-curve documentation](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/SPXRAW_G.htm).
The exact ZIP release contains a SAS data file.

| Original | SHA-256 |
| --- | --- |
| `SPX_G.xpt` | `58177b07ad94a2c005b0c9494cddb82fc94ec8f5c6c13a91b83da035f20770d9` |
| `SPXRAW_G.zip` | `e10fda23ead8cb7efcbc6169b03f4ecc1b952de7c2cf380f84cadcc290f7b3ae` |

Select records whose baseline FEV1 and FVC summary quality attributes both
equal A and whose baseline FVC lies from 3.500 to 3.630 L. Group by the
published ratio, using 0.56–0.69 for A and 0.82–0.93 for B. For each record,
require a standing baseline maneuver with an acceptable flag, effort grade
A, at least 680 recorded intervals and a documented plateau. Keep one
maneuver per record. Choose the maneuver that minimizes the sum of the
absolute differences from the matched summary FEV1 and FVC values, comparing
the graph at one second for FEV1 and using the median of the last 30
interval-end volumes for FVC in this selection. Break a tie by choosing the
lower maneuver number.

Find the first five consecutive positive increments within the first 80
increments and use the start of that run as the plot origin. This simple
origin is intended for the comparison graph. It differs from clinical
back extrapolation. Use the first 600 increments after that origin,
including all observed signed change. Sum consecutive increments in mL
and multiply by the recorded BTPS factor. Average the resulting volumes
pointwise within each group. The published summary values and the mean
individual ratios in `spirometry-examples.json` come from matched baseline
summary records, not from dividing two coordinates on the mean curves.
The six-second display can end before a maneuver's full measured FVC.

The two CSVs contain only group means. The groups were deliberately selected,
so the resulting contrast is an illustration of these measurements and
supports no population estimate. No additional personal attributes were
used or published. [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html)
