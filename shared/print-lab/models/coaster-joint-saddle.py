"""Straight alignment bed for two coaster track coupons. Dimensions in mm."""
import cadquery as cq
from workshop_geometry import plate

ENGAGEMENT = 40.0           # Length of support under each coupon
COUPON_WIDTH = 42.0         # Total across the flanges, not the inside track
FLANGE = 8.0                # Outside each coupon wall
SIDE_CLEARANCE = 0.25       # Each side of a cooled coupon
BASE = 3.2
CHEEK = 2.4
CHEEK_HEIGHT = 3.2          # Above the seat
WITNESS_GAP = 6.0           # Central opening in both cheeks reveals the seam
PIN_FROM_SEAM = 20.0        # Match the slots on the companion coupons
PIN_DIAMETER = 4.0
PIN_HEIGHT = 1.6            # Stays below the 2 mm coupon flange surface
PIN_LEAD = 0.3

inside = COUPON_WIDTH + 2 * SIDE_CLEARANCE
overall = inside + 2 * CHEEK
post_y = (COUPON_WIDTH - FLANGE) / 2
side_length = ENGAGEMENT - WITNESS_GAP / 2
assert side_length > 0 and 0 < PIN_FROM_SEAM < ENGAGEMENT - PIN_DIAMETER / 2
assert 0 < PIN_LEAD < min(PIN_HEIGHT, PIN_DIAMETER / 2)

part = plate(2 * ENGAGEMENT, overall, BASE)
for sx in (-1, 1):
    for sy in (-1, 1):
        cheek = (cq.Workplane("XY", origin=(sx * (ENGAGEMENT - side_length / 2),
                                            sy * (inside + CHEEK) / 2, BASE))
                 .box(side_length, CHEEK, CHEEK_HEIGHT, centered=(True, True, False)))
        post = (cq.Workplane("XY", origin=(sx * PIN_FROM_SEAM, sy * post_y, BASE))
                .circle(PIN_DIAMETER / 2).extrude(PIN_HEIGHT)
                .edges(">Z").chamfer(PIN_LEAD))
        part = part.union(cheek).union(post)

part = part.solids()
