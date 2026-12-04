# Circuit Lab B · 2027 coverage

Checked November 30, 2026 against the 2027 Division B manual, B12–B13,
§§1–4. Two participants have about 50 minutes. The written test accounts for
50–75% of the score and at least one hands-on task accounts for the rest.
Answer in metric units with appropriate significant figures unless the
question requests otherwise. Teams may use two Class III calculators and
paper notes of any size, including removable pages. Supervisors supply
station equipment. A team's basic multimeter substitutes only at the
supervisor's discretion. Station practice uses low-voltage DC. The complete
Circuit Lab B clarification topic includes an October 28 answer excluding
the proposed magnetic-field-around-a-conductor question from AC/DC
characteristics and citing the inductance exclusion. The separate list
contained no Circuit Lab correction.
[2027 rules](https://www.soinc.org/rules-2027) ·
[Division B clarifications](https://www.soinc.org/book/export/html/222) ·
[Rules corrections](https://www.soinc.org/events/rules-corrections)

The national event page's 2027 resources section still said “Coming soon.”
The central score-sheet list had no Circuit Lab entry. The historical
breadboard handout shows common five-hole strips, a center gap and one
particular rail layout. Map the actual board before relying on a rail
connection. The store packets and kits were excluded from this review.
[National resources](https://www.soinc.org/circuit-lab-b) ·
[Score sheets](https://www.soinc.org/scoresheets) ·
[Breadboard handout](https://www.soinc.org/sites/default/files/uploaded_files/Circuit_Board_Resistors.pdf)

| Written skill | Study lessons | Exam reference |
| --- | --- | --- |
| Seven named historical discoveries | `cl-history` | 4, Charge, fields and history |
| Charge, fields, static hazards and Coulomb’s law | `cl-fields` | 4, Charge, fields and history |
| Sources, uses and hazards of AC and DC | `cl-current`, `cl-charger` | 2, Power and devices |
| Current, energy, power, voltage and resistance | `cl-current`, `cl-charger`, `cl-load`, `cl-led` | 1, Meter and topology · 2, Power and devices |
| Resistive DC networks, schematic faults and meter use | `cl-nodes`, `cl-meter`, `cl-meter-loading`, `cl-load`, `cl-divider`, `cl-fault`, `cl-loaded-divider-diagnosis`, `cl-mixed-bench` | 1, Meter and topology |
| Switches, relays, fuses, breakers and ground-fault protection | `cl-protection`, `cl-fuse-windows`, `cl-relay`, `cl-travelers` | 2, Power and devices |
| Silicon junctions, diodes and LEDs | `cl-junction`, `cl-led`, `cl-led-operating-point` | 2, Power and devices |
| Combinational logic, binary addition and De Morgan’s laws | `cl-logic`, `cl-nand`, `cl-full-adder`, `cl-travelers` | 3, Logic |
| State/National Kirchhoff networks with at most two equation unknowns | `cl-bridge` | 5, Network analysis |

| Example hands-on skill in §3, Part II | Existing practice |
| --- | --- |
| Find unknown resistance using voltage only | `cl-divider` |
| Calculate power from the source | `cl-current`, `cl-load` |
| Match two LEDs' brightness | `cl-led`, `cl-led-operating-point` |
| Interpret a charger label and estimate charge time | `cl-charger` |
| Build from a truth table | `cl-logic`, `cl-nand`, `cl-full-adder` |
| Find a circuit fault | `cl-fault`, `cl-loaded-divider-diagnosis`, `cl-mixed-bench` and the offline Divider fault station |
| Wire two SPDT switches | `cl-travelers` |
| Build a target equivalent resistance | `cl-load`, `cl-mixed-bench` and its printable record |

## Released tests and keys

| Released packet | What students actually do | Use for the 2027 guide |
| --- | --- | --- |
| 2026 BullSO Invitational | The 100-point paper uses 41 points of multiple choice, 30 of short answers and 29 of bench work. The tester must also sign off the equivalent-resistance build. | Practice a labeled sketch, intermediate resistance reductions and a physical check. The student sheet asks for 100 Ω from 100, 200, 50 and 50 Ω. An independently checked solution places 100 + 50 + 50 Ω in parallel with 200 Ω. The supplied key retains a different parts set and target. Its second loop example also writes 25 V after collecting a 15 V source term. Use neither key line for grading. Omit RMS calculations and op-amp questions. |
| 2026 Science Olympiad at Berkeley Invitational | The written and hands-on tasks share 50 minutes. The 40-point bench task, one quarter of the score, asks for two similarly dim LEDs, one brighter LED and a connected unlit blue LED. It also asks for the circuit and the reason for the design choices. | Practice predicting branch current, comparing brightness under fixed viewing conditions and explaining a current-limiting design. The released key repeats the bench prompt without a numerical rubric. Leave transformer ratios, reactive components and magnetic-direction calculations out of a 2027 mock. |
| 2026 Pembroke Hill Invitational | Four bench items carry 15 listed points. Two involve building LED and resistor topologies. Two ask for recorded voltage and current measurements. The released key ends before the bench tasks. | Practice converting a named pair of nodes into a parallel voltage measurement and a specified branch into a series current measurement. A resistor's actual voltage error depends on the rest of the circuit. Use the stated meter model and topology to predict it. |

- [BullSO student test](https://drive.google.com/file/d/1A8GmRQ3hSQxHqeEP7MojoFbFVKyQk3Gc/view)
  · [BullSO key](https://drive.google.com/file/d/1NjDeJDet-eVBZ1SCOw_f071xpnbihuas/view)
- [Berkeley student test](https://drive.google.com/file/d/1Zg4sGL0pdmkEbZYaN5tNP4HYWQ0VUXg9/view)
  · [Berkeley key](https://drive.google.com/file/d/1Z2TPIIgxI8RuyaBiKZi0z-rOE2aG2jAO/view)
- [Pembroke Hill student test](https://drive.google.com/file/d/1RNo_6XmJkP-MrcS-DI-W6cFbw3PvZ3AN/view)
  · [Pembroke Hill key](https://drive.google.com/file/d/1H_twN7PyW7zcIocU0t9zBiBhTLmmzLxH/view)

The released tests justify practicing node identification, topology before
algebra, units, meter setup and evidence for a design. Their scores and
formats describe those tournaments. Use original questions at the 2027
scope, then check reference retrieval under time pressure.

## New exercises and evidence

- The 12-minute, 14-point bench exercise combines two faults with a
  four-resistor build. It specifies materials, probe labels, the coach’s
  setup, scoring and a printable evidence record. Its paper readings and
  companion meter station are modeled.
- The LED chart plots four approximate readings from rev. V.14A, p. 3,
  with a calculated series-resistor line. Page 2 separates typical and
  maximum voltage at the specified current. The fuse exercise uses the
  217 and 218 minimum and maximum opening times for the same current.
  [Kingbright WP7113ID](https://www.kingbrightusa.com/images/catalog/SPEC/WP7113ID.pdf)
  · [Littelfuse 217](https://www.littelfuse.com/assetdocs/littelfuse_fuse_217_datasheet?assetguid=af55be94-c42e-41b1-ad43-e070e09443fe)
  · [Littelfuse 218](https://www.littelfuse.com/assetdocs/littelfuse_fuse_218_datasheet.pdf?assetguid=a96d72b7-5296-4815-88b4-98b2f6738874)
