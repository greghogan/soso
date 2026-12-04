"""Removable hydrometer stem guide. Print with the cap seats facing up. Units mm."""
from math import cos, radians, sin

import cadquery as cq

STEM_OD = 7.0              # Actual straight tube.
BORE_ALLOWANCE = 0.3       # Diametral clearance chosen with water-stem-coupon.
GUIDE_LENGTH = 12.0
CAP_OD = 26.0              # Measure the cap itself, including any ribs.
CAP_ALLOWANCE = 0.4        # Additional diameter inside the three locating lips.
LIP_WALL = 2.5
LIP_DEPTH = 4.0            # Straight cap side available below the top face.
SEAT_WIDTH = 3.0           # Radial width on the flat outer rim of the cap.
SEAL_GAP = 5.0             # Axial recess above the cap for the stem joint.
SEAT_ANGLE = 60.0          # Degrees per seat. The other 60 degrees remain open.
WINDOW_DIAMETER = 6.5

bore = (STEM_OD + BORE_ALLOWANCE) / 2
lip = (CAP_OD + CAP_ALLOWANCE) / 2
outer = lip + LIP_WALL
seat = lip - SEAT_WIDTH
seat_top = GUIDE_LENGTH + SEAL_GAP
assert 0 < bore < seat < CAP_OD / 2 < lip < outer
assert outer - bore > WINDOW_DIAMETER + 4
assert 0 < SEAT_ANGLE <= 70

part = cq.Workplane("XY").circle(outer).circle(bore).extrude(GUIDE_LENGTH)
# Each lip is built on a wider seat. Invert after printing to fit the cap.
foot = (
    cq.Workplane("XZ")
    .polyline([
        (seat, GUIDE_LENGTH), (outer, GUIDE_LENGTH),
        (outer, seat_top + LIP_DEPTH), (lip, seat_top + LIP_DEPTH),
        (lip, seat_top), (seat, seat_top),
    ])
    .close().revolve(SEAT_ANGLE, (0, 0), (0, 1))
)
window_radius = (outer + bore) / 2
for angle in (60, 180, 300):
    part = part.union(foot.rotate((0, 0, 0), (0, 0, 1), angle - SEAT_ANGLE / 2))
    a = radians(angle + 60)
    window = cq.Workplane("XY").center(window_radius * cos(a), window_radius * sin(a))
    part = part.cut(window.circle(WINDOW_DIAMETER / 2).extrude(GUIDE_LENGTH))
