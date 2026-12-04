"""Cold layout square. The open bore receives the three-stop ring. Units mm."""
import cadquery as cq
from workshop_geometry import plate

THROAT = 90.0
LOCATOR_OD = 78.0
BORE_ALLOWANCE = 0.6
THICKNESS = 2.0
MARK_LENGTH = 3.0
MARK_WIDTH = 1.6
CORNER_RADIUS = 1.0
EDGE_OFFSET = 9.0
FINGER_HOLE = 10.0

bore = (LOCATOR_OD + BORE_ALLOWANCE) / 2
half = THROAT / 2
assert half - bore > MARK_LENGTH + 2
assert EDGE_OFFSET > FINGER_HOLE / 2 + 2
assert 2 * (half - EDGE_OFFSET)**2 > (bore + FINGER_HOLE / 2 + 2)**2
part = (plate(THROAT, THROAT, THICKNESS)
        .edges("|Z").fillet(CORNER_RADIUS)
        .cut(cq.Workplane("XY").circle(bore).extrude(THICKNESS)))
# Open sight notches align to two perpendicular lines on the carrier.
mark = (cq.Workplane("XY").center(half - MARK_LENGTH / 2, 0)
        .rect(MARK_LENGTH, MARK_WIDTH).extrude(THICKNESS))
hole = (cq.Workplane("XY").center(half - EDGE_OFFSET, half - EDGE_OFFSET)
        .circle(FINGER_HOLE / 2).extrude(THICKNESS))
for angle in range(0, 360, 90):
    for tool in (mark, hole):
        part = part.cut(tool.rotate((0, 0, 0), (0, 0, 1), angle))
