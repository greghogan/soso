# Electric Vehicle C rules and resource coverage

Checked November 30, 2026. The baseline is the 2027 national Division C
manual, C26–C31. The stable lesson IDs below resolve in the build guide.
This competition has no separate written exam. Papers for the device event
are covered by impound. The worksheets are practice and shop records.

| Rule or source | Guide and practice coverage |
| --- | --- |
| §§1–2, 7 and 8.h–k. Teams, Target, timing and Bottle Line announcements, hard-floor setup and bottle dimensions. | `evc-course`, `evc-pusher`, `evc-route`. The offline planner enforces course increments for the selected tournament level. The line position is measured at its near tape edge. |
| §§3.a–j and 8.b–g. Removable labeled individual AA cells, accessible voltage and source, no cameras, lasers or remote control, fixed rear MP and foremost pusher, maximum envelope and part retention. | `evc-chassis`, `evc-pusher`, `evc-drive`, `evc-power`, `evc-tournament`. Drawings show the rear datum and legal contact in the pusher mouth. |
| §§3.k–l and 4.c.vii. Kit and student software requirements. | `evc-kits` uses the official form and guidance. `evc-motion` offers design and test reasoning for team-authored firmware. |
| §4. Impound, measuring the opening, check-in, alignment, allowed programming windows, triggering, timing pause and reset. | `evc-aim`, `evc-tournament`, `evc-walkthrough`. Rehearse ready notification, retrieval and the setup clock. |
| §§5–6 and 8.l–r. Legal bottle movement, official measurements and scoring. | `evc-measure-score`, `evc-outcomes`, `evc-test`, `evc-walkthrough`. The score calculator covers run classification, distance, timing, both bonuses, all listed penalties and National Event Time. |
| 2027 national checklist and workbook. | The checklist has a separate bottle-past-Target gate and fully-beyond-Line field. Score formulas BC9–BH9 and BN9–BS9 supply the failed-run time, zero unsuccessful bonuses, and pusher clamp. BL9 selects between the runs, and CA9–CB9 supply final adjustments. Participation, disqualification and multi-team ranking are organizer work. |
| Manufacturer measurements and dimensional source. | `evc-drive`, `evc-power`, `evc-calibrate`. Pololu #4862 provides nominal unloaded speed at 6 and 12 V and the gear/encoder conversion. These observations support an initial estimate. The design's loaded speed and current are open. |

## Current written clarifications

Reviewed all nine Electric Vehicle C responses through November 6 in the
[national clarifications](https://www.soinc.org/book/export/html/222) and
checked the [corrections listing](https://www.soinc.org/events/rules-corrections)
for an Electric Vehicle entry. The nine responses address same-school
program contributions, single-point optoelectronics, unmeasurable pusher
openings, the one-pusher rule, supervisor bottle removal while aiming,
moving rear MP, kit-source printed plastics, pusher position over Event
Time, and VEX as a parts source. A flat plate has a 35.0 cm measurement for
scoring when its opening cannot be measured. Actual event eligibility is
determined under the manual and the official interpretations.

Use manual §4.c.vii for the exact AI window. The checklist paraphrases the
restriction broadly and uses some different rule numbers. Use manual
§3.k for the kit requirements even though the kit guidance's introduction
refers to §3.j. Use the workbook's two bottle fields and manual §8.l for
compliance. The checklist's bottle summary omits the prohibition on
contact beyond the measured opening. The workbook takes Event Time left
for the National field. The rehearsal uses Event Time used and gets the
same adjustment from their sum of 480 s.

## Shop follow-up

Build the wooden baseline first. Verify loaded straightness, pusher contact
and separation with several lawful bottles, loaded current and brownout
margin, reversal error and coast. Test a longer 10 s route only after
the slower profile works. Repeat on at least two hard floors and compare
measured full clearances, missed gates, time and Euclidean stopping
error. No project bench results are claimed in the first edition.

[National event page](https://www.soinc.org/electric-vehicle-c) ·
[National workbook and checklist index](https://www.soinc.org/scoresheets) ·
[2018–2027 comparison](season-history.md)

## Demonstrations

- The [2027 Science Olympiad supervisor guide](https://www.youtube.com/watch?v=3kiqHqQvXpA)
  shows the car and fixed bottle-pusher arrangement around 5:57, setup
  around 10:39 and 11:28, and an animated route around 12:52–13:13. The
  setup and animation are used to explain the rear datum and run phases.
  They supply no test result for the guide's baseline.
- The [2026 Science Olympiad supervisor guide](https://www.youtube.com/watch?v=4mWBpyJ_Q7A)
  shows a two-can gap at about 1:48–2:24 and a front-end measurement at
  5:24. The stable start and measurement habits transfer. The old gap
  route, front datum and forward stop are superseded.
- The [2025 Macomb clinic recording](https://www.youtube.com/watch?v=1I3EHkO1rUg)
  is a historical lead. No guide claim depends on its procedure or results.

## Design review · December 11, 2026

Rechecked the [2027 manual](https://www.soinc.org/rules-2027) at C26–31,
the full event section of the [national FAQ](https://www.soinc.org/book/export/html/222)
and [corrections](https://www.soinc.org/events/rules-corrections).
No correction named this event.

`evc-chassis` and `evc-pusher` distinguish the removable shaft supports from retained parts. The [student construction policy](https://www.soinc.org/building-and-tools-policy) and [printed kit FAQ](https://www.soinc.org/where-it-says-does-not-include-parts-are-3d-printed-plastic-parts-does-mean-they-can-use-3d-printed) apply separately. `evc-route` and `evc-motion` pair the time budget with the [PH/EN driver state](https://www.pololu.com/product/4035) and the [unloaded speed estimate](https://www.pololu.com/product/4862/specs).
