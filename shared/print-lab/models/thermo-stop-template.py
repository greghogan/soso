"""Three tangent stop faces for the room-temperature cup locator. Units mm."""
import cadquery as cq

CUP_OD_AT_STOP = 57.0       # Largest diameter measured at 18 mm up the cup.
RADIAL_CLEARANCE = 2.0      # Add once to radius.
FACE_WIDTH = 16.0           # For the guide's 12 mm wide brackets.
THICKNESS = 1.6
HUB_RADIUS = 13.5
CROSS_LENGTH = 16.0
CROSS_WIDTH = 1.4
SIGHT_WIDTH = 3.0

radius = CUP_OD_AT_STOP / 2 + RADIAL_CLEARANCE
sight_length = radius - HUB_RADIUS - 7.0
assert radius > HUB_RADIUS + SIGHT_WIDTH + 7
assert 2 * HUB_RADIUS > CROSS_LENGTH + 4
assert SIGHT_WIDTH + 6 <= FACE_WIDTH < 2 * HUB_RADIUS

part = cq.Workplane("XY").circle(HUB_RADIUS).extrude(THICKNESS)
spoke = cq.Workplane("XY").box(radius, FACE_WIDTH, THICKNESS, centered=(False, True, False))
# Through slots show pencil axes for repeatable orientation on the plate.
sight = (
    cq.Workplane("XY").center((HUB_RADIUS + radius) / 2, 0)
    .slot2D(sight_length, SIGHT_WIDTH).extrude(THICKNESS)
)
spoke = spoke.cut(sight)
for angle in (0, 120, 240):
    part = part.union(spoke.rotate((0, 0, 0), (0, 0, 1), angle))
for angle in (0, 90):
    cross = cq.Workplane("XY").slot2D(CROSS_LENGTH, CROSS_WIDTH, angle).extrude(THICKNESS)
    part = part.cut(cross)
