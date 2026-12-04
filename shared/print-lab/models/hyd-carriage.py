"""Sleeve on two rails. X across the boom, Y up, Z toward the tip. Units mm."""
from math import sqrt
import cadquery as cq
from workshop_geometry import plate

ROD_OD = 6.0
ROD_PITCH = 20.0
RUNNING_EXTRA = 0.3           # Across diameter.
BODY_WIDTH = 34.0
BODY_HEIGHT = 22.0
BEARING_LENGTH = 16.0
PIN_OD = 4.0
PIN_EXTRA = 0.3
MOUNT_SPACING = 10.8           # Match hyd-finger.
MOUNT_Y = -7.0
MOUNT_BORE = 3.4

rail = (ROD_OD + RUNNING_EXTRA) / 2
pin = (PIN_OD + PIN_EXTRA) / 2
assert MOUNT_SPACING / 2 - MOUNT_BORE / 2 - pin >= 1
assert BODY_HEIGHT / 2 + MOUNT_Y - MOUNT_BORE / 2 >= 2
assert 2 * rail + ROD_PITCH + 4 < BODY_WIDTH
part = (plate(BODY_WIDTH, BODY_HEIGHT, BEARING_LENGTH)
        .edges("|Z").fillet(2.5))
for span, level, r in [(ROD_PITCH, 0, rail), (MOUNT_SPACING, MOUNT_Y, MOUNT_BORE / 2)]:
    bores = cq.Workplane("XY").pushPoints([(s * span / 2, level) for s in (-1, 1)])
    part = part.cut(bores.circle(r).extrude(BEARING_LENGTH))
# A 45 degree roof preserves shaft clearance in a horizontal printed bore.
z = BEARING_LENGTH / 2
v = pin / sqrt(2)
tool = (cq.Workplane("XZ", origin=(0, BODY_HEIGHT / 2, z))
        .moveTo(-v, v).threePointArc((0, -pin), (v, v)).lineTo(0, 2 * v)
        .close().extrude(BODY_HEIGHT))
part = part.cut(tool)
