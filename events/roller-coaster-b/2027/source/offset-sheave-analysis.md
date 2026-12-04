# Type 2 offset-sheave design review

Internal candidate only. Keep the no-elevator baseline and the hand-driven teaching example. This calculation explores whether the directly hanging weight can lower the sheave and still lift the carrier with one sheave and no reversing idler. It is not a build recommendation or an interpretation of the official scoring treatment.

## Geometry and assumptions

In side view, use centimetres and y increasing upward. Put the fulcrum at (−15, 39), the initial sheave centre at (0, 39), its effective radius at 0.5, the fixed overhead anchor at (−0.4, 55), and the vertically guided carrier's initial attachment at (58, 10). The effort point is 18 cm from the pivot. The straight lever stops 0.31 radians below horizontal. This places the sheave axle between the fulcrum and effort.

As the sheave drops, the near-vertical strand to the anchor lengthens. For the specified wrap, the offset carrier must rise to take up that length; its strand slopes upward toward the wheel. Calculate the cord length from two straight tangents and the wrap between them. For distances a and b from the wheel centre to the endpoints, radius r and angle α between the endpoint vectors, that wrap is r × [π − α + asin(r/a) + asin(r/b)]. Solve for the carrier height that keeps length constant at each lever angle. A taut inextensible cord, rigid parts and a lossless guide are assumed. A fixed cradle with a constant vertical offset would give the ball the same predicted rise as the attachment.

## Independent numerical check

| Lever angle below horizontal | Carrier rise | Tangential axle travel / carrier rise, instantaneous |
|---|---:|---:|
| 0.00 rad | 0.00 cm | 0.787 |
| 0.10 rad | 2.27 cm | 0.560 |
| 0.20 rad | 5.52 cm | 0.379 |
| 0.31 rad | 11.45 cm | 0.195 |

Across the full stroke the axle travels 4.65 cm and the ideal travel ratio is 0.406. This ratio excludes the lever. The predicted rise crosses 10 cm at about 0.290 rad, leaving only about 1.18° of angular margin at the proposed stop. With the initial carrier position held at its datum before release, roughly 3.2 mm of excess cord length would consume that height margin in the ideal model. At the stop, the upward component is about 21% of strand tension. The side load is about 4.7 times the vertical lift force from the strand, and the lossless force required at the outer effort point is about 4.5 times the loaded carrier weight, excluding the lever and moving hardware. The guide can bind precisely where the model claims its largest lift per degree.

## Decision before student-facing use

If prototyped later, first hand-drive the real assembly and measure the trajectory, travel and side loading; do not count cord payout as ball rise. Check the guide for binding, repeatability above the minimum, cord retention and actual footprint. Only then evaluate automatic ball-triggered actuation, handoff, reset and scorer visibility. Verify that the scoring interpretation accepts the guide and the pulley-alone ratio with a curved input path and changing ratio. No hardware, actual trigger, handoff, or event eligibility has been verified.
