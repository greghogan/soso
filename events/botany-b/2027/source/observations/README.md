# Measured black mustard leaf optics

Retta and colleagues, *High photosynthesis rates in Brassiceae species are
mediated by leaf anatomy enabling high biochemical capacity, rapid CO₂
diffusion and efficient light use*, version 2. Data under CC BY 4.0.
[Zenodo dataset and creator list](https://doi.org/10.5281/zenodo.11166971) ·
[Associated article](https://pubmed.ncbi.nlm.nih.gov/39294895/) ·
[License](https://creativecommons.org/licenses/by/4.0/)

Downloaded the optical archive and matched MD5
`8898e26844a12635a29112b8a7264a59` to v2. Its SHA-256 is
`e3d25a23f5284f09cf8f19c4fcf88b32be82c1b0d8cc629db629748e5437d659`.
Use the 51 entries at 5 nm intervals from 450 to 700 nm in
`absorptance_reflac_data_355_750.xlsx`, tab `ave_355-770`, filtering
`Species=B.Nigra` and `Treatment=LL`. These are the workbook's reported
means from the low-light growth condition. The four output columns relabel
`WL_abs`, `Mean absorbance`, `Mean reflectance`, and `Mean transmission`.
Values remain fractions on 0–1 scales, and the three fractions sum to 1
within 0.001 in all 51 rows. Here the workbook's “absorbance” column gives
the fraction absorbed by a leaf disc. Optical absorbance defined as
the negative logarithm of transmittance is a different quantity.

At 550 nm the leaf absorbs 0.614 and reflects 0.187. At 680 nm it absorbs
0.921 and reflects 0.061. The strongest sampled absorption in this extract
is 0.928 at 450 nm, the lower boundary. The original experiment covers a
particular specimen and instrument context. The apparent response of a
whole leaf combines pigments and tissue optics. Net photosynthesis at an
equal incident photon flux would address a different question about the
effect of wavelength.

`black-mustard-leaf-optics.csv` SHA-256
`ceed5f0dbf28cdcedf464c6192d40224de3fe94773f222324b94a517230941ec`.
Added a header and selected and reordered columns and rows. The
source workbook contains additional wavelengths and groups.
