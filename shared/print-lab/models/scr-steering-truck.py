"""Steerable front truck with twin fixed-shaft seats. Dimensions in mm."""
import cadquery as cq

WEB = 6.0
SHAFT = 6.0
SEAT_BORE = SHAFT + 0.1    # Diameter across opposing open half seats
AXIS_HEIGHT = 18.0         # Measured from the underside of the vehicle deck
TOWER_X, TOWER_Y = 30.0, 16.0
SUPPORT_SPAN = 74.0
SCREW_SPAN = 18.0
SCREW_CLEAR = 3.5
PIVOT_BORE = 10.3          # Takes scr-pivot-bush
ARM = 45.0                 # Center of transverse adjustment slot
SLOT_LENGTH = 12.0
CLAMP_CLEAR = 4.6
p = SUPPORT_SPAN / 2
x = TOWER_X / 2
y = p + TOWER_Y / 2
assert AXIS_HEIGHT - WEB > SEAT_BORE/2 + 3
assert SEAT_BORE + SCREW_CLEAR + 4 < SCREW_SPAN < TOWER_X - SCREW_CLEAR - 4
assert ARM > x + 14 and SLOT_LENGTH > CLAMP_CLEAR

# Positive X points toward the egg. Install with the bed face against the deck.
outline = [(-x, -y), (x, -y), (x, -21), (ARM-8, -11), (ARM+9, -11),
           (ARM+9, 11), (ARM-8, 11), (x, 21), (x, y), (-x, y)]
part = cq.Workplane("XY").polyline(outline).close().extrude(WEB).edges("|Z").fillet(2)
for sy in (-p, p):
    tower = (cq.Workplane("XY", origin=(0, sy, WEB))
             .box(TOWER_X, TOWER_Y, AXIS_HEIGHT-WEB, centered=(True, True, False))
             .edges("|Z").fillet(2))
    part = part.union(tower)
groove = cq.Solid.makeCylinder(SEAT_BORE/2, 2*y+2, (0, -y-1, AXIS_HEIGHT), (0, 1, 0))
part = part.cut(groove)
holes = [(i*SCREW_SPAN/2, j*p) for i in (-1, 1) for j in (-1, 1)]
part = part.cut(cq.Workplane("XY").pushPoints(holes).circle(SCREW_CLEAR/2).extrude(AXIS_HEIGHT+1))
# Recess the screw head below the flat sliding face. Size from measured hardware.
HEAD_RECESS = 8.0
HEAD_DEPTH = 4.5
assert HEAD_RECESS < SCREW_SPAN - SEAT_BORE and HEAD_DEPTH < WEB
part = part.cut(cq.Workplane("XY").pushPoints(holes).circle(HEAD_RECESS/2).extrude(HEAD_DEPTH))
part = part.cut(cq.Workplane("XY").circle(PIVOT_BORE/2).extrude(WEB))
part = part.cut(cq.Workplane("XY", origin=(ARM, 0, 0))
                .slot2D(SLOT_LENGTH, CLAMP_CLEAR, 90).extrude(WEB))
