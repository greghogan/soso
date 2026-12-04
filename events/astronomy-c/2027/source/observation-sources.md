# Astronomy C study guide observations

Source and rights checks recorded November 29, 2026. The study guide
distinguishes measured quantities, simplified models, and practice values.
Lesson IDs and citations are in `astronomy-study.json` and
`source-registry.json`. The right to reuse each reproduced image is
recorded in the project rights inventory.

## Andromeda V1 photometry

The release illustration shows AAVSO observations and selected Hubble visits
in its time-domain plot. The phase-folding exercise uses a separate series of
152 Cousins R measurements, distinguished by the filled circular marks in
Figure 1 of Templeton et al. The other filter and unfiltered observations
have different mark shapes. The article reports both the 152 R observations
and the zero-point adjustments used in its analysis. The exercise retains
the plotted positions before those adjustments.
[Release illustration](https://esahubble.org/images/opo1115e/) ·
[Research preprint](https://arxiv.org/abs/1111.0262)

For reproduction, convert PDF page 11 with `pdftocairo -f 11 -l 11 -svg`.
Read the centers of the black filled four-curve circles in the two plot
areas. In the resulting 612 × 792 page coordinates the horizontal axis runs
from 149.582 to 490.863 in both panels. The upper panel covers
JD − 2455000 from 360 to 470 and the lower covers 470 to 580. In the upper
panel the magnitude 17.0 and 20.5 ticks are at y = 131.320 and 231.820.
In the lower panel they are at y = 256.570 and 361.770. Round the readback
to 0.1 day and 0.01 magnitude. The browser activity and printable plot
fold the identical rows using JD 2455430.5 as phase zero. These increments
describe plot sampling, and the original observations have larger errors.

## Andromeda rotation

The authored rotation plot reproduces selected radii, fitted speeds, and
errors from columns 2, 9, and 10 of Table 5. SVG point titles retain the
tabulated values. The dashed comparison starts at the measured
264.4 km/s at 11.80 kpc and applies circular point-mass scaling out to
30 kpc. The observational errors are the authors' estimates for the
tilted-ring analysis. The lesson compares the measurements at 11.80 and
23.98 kpc, and explains the spherical approximation used in the example.
[Chemin, Carignan and Foster, 2009](https://arxiv.org/abs/0909.3846)

## Terzan 5 color–magnitude diagram

The two panels are Figure 8 of Zullo et al. The paper uses proper-motion
selection, photometric quality cuts, and differential reddening corrections.
The selected stars lie 10–40 arcseconds from the system center. The graphic
retains the measurements, fitting regions and model curves. The lesson
distinguishes the clearly separated principal turnoffs from the additional
components investigated in the paper. It provides a reading cue based on
position for grayscale readers.

The retained PNG is the first image extracted from PDF page 11 with
`pdfimages -f 11 -l 11 -png`. Its SHA-256 is
`9112896b8b9b5daec38358414087d681e48e9b2397275679c3de52984c04a582`.
The publisher PDF declares CC BY 4.0 on its first page.
[Article](https://doi.org/10.1051/0004-6361/202659349) ·
[Publisher PDF hosted by NASA](https://assets.science.nasa.gov/content/dam/science/missions/webb/science/2026/06/STScI-01KTKPS0EDRBVM3KS1KF59PYGX.pdf)

## Additional image fields

The published Andromeda halo image supplies a small, deep field with
known angular coverage. The ground-based Antennae image covers both tails
well outside the main Hubble close-up. Each release is credited in the
figure caption and source index.
[Andromeda halo field](https://esahubble.org/images/opo0315a/) ·
[Antennae wide field](https://esahubble.org/images/heic0615c/)
