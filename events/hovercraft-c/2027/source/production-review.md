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

## December 11, 2026 candidate review

Compared the staged build PDF with the prior edition. Inspected every changed page at 92 dpi, pages 4, 6, 8, 9, 11, 12, 16, 17, 20, including margins, text flow, labels and references. Pagination held. The deck on B p. 6 and the circuit on C p. 8 also remained legible in grayscale.

Ran the shared Division B test-targets.cjs Node checks and exercised the offline tool in Chromium at 320, 390, 820 and 1360 px. Checked guide fragment targets and interactive form sizing. Regional half seconds failed validation. State accepted 12.5 s and National accepted 26 s but rejected 26.5 s. Reset restored whole seconds and 89.80 points.

This review covers digital proofs and constructed cases. No powered tests, guard probes, battery load tests or loaded crossings were performed.

An independent reader flagged the dotted start beam touching the lane width on page 4. Shifted the dimension and its arrow to the left and centered the label vertically. Rebuilt both divisions and reinspected both corrected pages. The shared track also passed a grayscale check in B. Only page 4 changed in each rebuild. All 49 internal PDF links per guide resolved. The independent reader verified the fix.
