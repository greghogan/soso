# Hovercraft C author review · November 30, 2026

Compared the 2027 manuals, national clarification entries, current
checklist and scoring workbook. Division C uses targets from 6–26
seconds. The build guide teaches a dimensioned two-motor deck, guarded
wiring, a removable bag and nickel retention. It uses the historical
Emmons pressure example, original scored practice and two worksheets.
[Rules and coverage](rules-and-coverage.md)

| Reviewed artifact | Verification |
| --- | --- |
| Build guide | 20 US Letter pages, 18 lesson and answer pairs, five diagrams, two worksheets and 119 links, 194,512 bytes |
| Offline ZIP | 22 manifest-verified files including the exact build guide, 268,082 bytes |
| Embedded HTML reader | Four pages, 12 embedded assets and the build guide, 683,226 bytes |

- Compiled in fresh isolated builds and compared the PDF bytes. Verified
  the font embedding, page size, equation glyphs, 18 question and answer
  destinations, return links, two worksheet destinations and source links.
  The final logs show no overfull boxes, missing glyphs, unresolved
  references or font warnings.
- Rendered all 40 pages in color and grayscale at 120 dpi. Reviewed the B
  pages, C cover and the changed C page bodies, checked the running
  division labels on every page and compared identical page bodies by
  raster at 120 dpi. Reviewed the fit, airflow, circuit, score plot and
  worksheet rendering in grayscale.
- Recomputed pressure and scoring cases including an exact target, an
  incomplete run, a ramp, compounded penalties and the mixed-outcome
  third-run rule. Offline Chrome at 1,200 and 375 px exercised keyboard
  input, rule bounds, score and pressure results, answer reveal, and the
  embedded reader for both divisions. The project checks passed.
  [Author walkthrough](competition-walkthrough.md)

The archived local outputs have checksums and review evidence. The new
baseline remains a proposed workshop build. Its loaded clearance, motor
and battery behavior, payload retention, runtime and team rehearsal
remain unmeasured. Physical print and independent review remain deferred.
