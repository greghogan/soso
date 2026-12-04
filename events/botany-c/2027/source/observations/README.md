# Measured cordgrass biomass

Granse, Wendt, Suchrow, Hanelt, Fromm, Milin, Lima, Salmon, Ainouche and
Jensen (2025), *Cytotype-level responses ... of Spartina plants to drought
and elevated atmospheric CO₂ concentration*, PANGAEA. The measured study
compared a hybrid and its genome-duplicated descendant in a greenhouse.
[Dataset and full citation](https://doi.org/10.1594/PANGAEA.973270) ·
[Research paper](https://doi.org/10.1002/ece3.71022) ·
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The repository's tab-delimited download has SHA-256
`c03c981780b9a867b9fe287b0c31239ae32c8703cdc06096a0ae1fe57291243e`.
The extract retains all 130 rows and eight columns for the teaching
comparison. Original headers were Sample no, Individual code, Repl, T:CO2,
T:H2O, Cytotype, Biom tot [g] and Root/shoot. Empty measurements remain empty.
The water and CO₂ codes are the published labels. CO2 amb corresponds to
about 400 ppm. CO2 high corresponds to 950 ppm. The hybrid is *Spartina ×
townsendii*, and the allopolyploid is *Spartina anglica*. The archive also
records their names in *Sporobolus*.

For each condition and cytotype, first average nonmissing total biomass
for the ramets of each donor. Then take the mean of the three donor means.
The arrangement distinguishes repeated measurements of the same genotype
from independent donors. These summaries are an original teaching
calculation. Use individual points or ranges and the parent study for
inference about biological variability and interactions.

| CO₂ | Water | Hybrid, g | Allopolyploid, g |
| --- | --- | ---: | ---: |
| Ambient | Well watered | 13.98 | 9.25 |
| Ambient | Drought | 5.09 | 4.06 |
| Elevated | Well watered | 12.84 | 8.79 |
| Elevated | Drought | 6.73 | 5.70 |

`cordgrass-biomass.csv` SHA-256
`8a5f79ae691d84ca29f18f53008b7784c3fa5c975a3a54e2f05171fe952d7dfc`.
Renamed headers and omitted unrelated trait and collection fields. No
measurements were simulated or imputed.
