# Wright Stuff C rules and resource coverage

Checked November 30, 2026. Baseline is the 2027 Division C manual, C62–C64,
its single Wright Stuff C clarification, and the national checklist and
workbook. This is a device event with Flight Log inspection and no written
exam. The worksheets support shop work and measured flight records.

| Requirement or source | Guide coverage |
| --- | --- |
| §§1–3 and 7. Flight configuration, box, minimum airframe mass, construction, propeller and rubber limits. | `wsc-envelope`, `wsc-airframe`, `wsc-wing`, `wsc-covering`, `wsc-powertrain` and `wsc-motor`. Measure exterior and actual interior clearance separately. |
| §4. The announced venue, two checked airplanes, inspection and ten-minute Flight Period. | `wsc-lineup` and `wsc-dual-flight`. Clock begins at motor return, declared trims are separate, an official flight begun inside the window can finish later, and a mutual collision may allow a re-flight. |
| §5. Flight Log for ten test flights, three required and at least three optional measurements with units. | `wsc-experiment`, `wsc-flight-log` and the NFFS explanation. Motor dimensions, launch turns, aloft time, peak altitude, remaining turns and incidence are editable practice measurements. |
| §6. Median official time, log factor, highest score, tier and non-scored official tiebreaker. | `wsc-scoring`, `wsc-readiness` and the offline timing and scoring tools. Workbook rows AA9–AI9 confirm the tie and tier logic. |
| NFFS current overview, simple flying, advanced flying, flight log and forces reference. | `wsc-covering`, `wsc-pitch`, `wsc-lift`, `wsc-trim-sequence`, `wsc-wind`, `wsc-experiment`. The data log separates measured observations from the test setting. |
| Historical shop and flight demonstrations. | `wsc-observed` compares traceable flight phases and box verification, without using a historical flight time as current or project performance evidence. |

The [official FAQ](https://www.soinc.org/book/export/html/222) explains that
six motors or sets are allowed **per team**, across the two possible airplanes.
The [correction listing](https://www.soinc.org/events/rules-corrections)
had no Wright Stuff entry on the checked date. The checklist's generic
steering line mentions a helicopter. The Division C manual applies this
rule to airplanes. For ties the workbook takes the second multiplied
official score, substituting zero for an unused slot. It applies the
airplane-specific construction flag only where an airplane is used on an
official attempt. Administrative participation and disqualification cases
remain supervisor decisions.

## Published demonstration and design choices

- The [Brian Turnbull construction video](https://www.youtube.com/watch?v=Mbxba3g1hMU)
  near 3:20 and 16:40 shows plan-based assembly and supported wing joints.
  The description specifically changes dimensions for 2027 and lists a
  roughly 368 mm projected span. That width exceeds the guide's flat
  box interior. Angled fit requires measuring the whole model, while the
  proposed 286 mm monoplane is designed for a flat lift-out. The guide
  gives original dimensions and drawings.
- The companion [gym flight footage](https://www.youtube.com/watch?v=bXUgm4LQn1s)
  shows the model already airborne at 0:01, higher roof-area passes at
  0:06 and 0:18, and a lower path near the court around 1:48–1:54.
  The available file is about 118 s long. Release is outside the measured
  sequence, and camera position changes. Use these frames for ordinal
  phases. Treat the title's duration as a separate author claim.
- The NFFS resources distinguish motor energy and initial launch torque,
  describe stretch winding and backing off, and explain units and size in
  reproducible logs. The build does not prescribe a universal safe
  maximum for rubber batches. The national webinar, wider video playlists
  and vendor kits are linked on the source page for further study.

## Shop follow-up

Build the box and reference airplane, verify fit and weights with two scales,
check film warps and hook/shaft deflection, and record measured wing, tail
and CG. Fly at low power first. Compare two motor sizes and launch torques
with the same geometry, then practice a lower-ceiling recipe. No
workshop flight or competitive duration is claimed for this design.

[National event page](https://www.soinc.org/wright-stuff-c) ·
[Official workbook and checklist](https://www.soinc.org/scoresheets) ·
[National Free Flight Society resources](https://www.freeflight.org/science-olympiad/science-olympiad-resources1/) ·
[2018–2027 season comparison](season-history.md)

## December 11, 2026 design review

The [national clarification](https://www.soinc.org/are-6-motors-total-allowed-be-checked-or-6-airplane-checked) limits the team to six motors in total. The two-stick estimate in `wsc-airframe` and the offline tool concern mass without rubber. Weigh the finished plane and recheck the fit after ballast. The removable wing blocks and matched propeller trials are workshop suggestions.
