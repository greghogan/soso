"""Unloaded rail-spacing and finger-height checks. All dimensions in mm."""
import cadquery as cq

ROD_OD = 6.0
BORE_ALLOWANCE = 0.3       # Diametral clearance.
PITCH = 20.0               # Distance between rod centers.
HIGH = 8.0                 # Full gauge thickness and upper finger check.
LOW = 6.0                  # Reduced thickness at one toe.
WIDTH = 34.0
LENGTH = 38.0
GAP = 8.0                  # Clear slot separates the two measuring surfaces.
SLOT_START = 14.0
HOLE_Y = 7.0
TOE_LENGTH = 14.0
FILLET = 1.5

bore = ROD_OD + BORE_ALLOWANCE
assert 0 < LOW < HIGH and 0 < TOE_LENGTH < LENGTH - SLOT_START
assert PITCH + bore + 4 <= WIDTH and GAP + bore + 4 <= PITCH
assert bore / 2 + 2 <= HOLE_Y <= SLOT_START - bore / 2 - 2
half = WIDTH / 2
slot = GAP / 2
part = (
    cq.Workplane("XY").polyline([
        (-half, 0), (half, 0), (half, LENGTH), (slot, LENGTH),
        (slot, SLOT_START), (-slot, SLOT_START), (-slot, LENGTH), (-half, LENGTH),
    ]).close().extrude(HIGH).edges("|Z").fillet(FILLET)
)
holes = cq.Workplane("XY").pushPoints([(-PITCH / 2, HOLE_Y), (PITCH / 2, HOLE_Y)])
part = part.cut(holes.circle(bore / 2).extrude(HIGH))
# Leave one toe at full height and step the other down from above.
step = cq.Workplane("XY", origin=(0, LENGTH - TOE_LENGTH, LOW)).box(
    half + 1, TOE_LENGTH + 1, HIGH - LOW + 1, centered=(False, False, False)
)
part = part.cut(step)
